import os
import plistlib
import hashlib
import json
import subprocess
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from iphone4_forensics import backup_inventory, crypto_primitives, device_probe, keybag_parser, synthetic_verifier


class CryptoTests(unittest.TestCase):
    def test_rfc6070(self):
        for rounds, expected in (
            (1, "0c60c80f961f0e71f3a9b524af6012062fe037a6"),
            (2, "ea6c014dc72d6f8ccd1ed92ace1d41f0d8de8957"),
            (4096, "4b007901b765489abead49d926f721d065a429c1"),
        ):
            self.assertEqual(crypto_primitives.pbkdf2(b"password", b"salt", rounds).hex(),
                             expected)

    def test_rfc4231(self):
        self.assertEqual(crypto_primitives.mac(b"\x0b" * 20, b"Hi There").hex(),
                         "b0344c61d8db38535ca8afceaf0bf12b881dc200c9833da726e9376c2e32cff7")


class ParserTests(unittest.TestCase):
    fixture = Path(__file__).resolve().parents[1] / "fixtures/synthetic/backup-keybag.tlv"

    def test_metadata_and_redaction(self):
        result = keybag_parser.inspect(self.fixture)
        self.assertEqual(result["type"], "backup")
        self.assertEqual(next(r for r in result["records"] if r["tag"] == "WPKY"),
                         {"tag": "WPKY", "length": 40})

    def test_plist(self):
        with tempfile.TemporaryDirectory() as temp:
            manifest = Path(temp) / "Manifest.plist"
            for fmt in (plistlib.FMT_XML, plistlib.FMT_BINARY):
                manifest.write_bytes(plistlib.dumps({"BackupKeyBag": self.fixture.read_bytes()},
                                                    fmt=fmt))
                self.assertEqual(keybag_parser.inspect(manifest)["type"], "backup")

    def test_systembag_container(self):
        wrapper = {"_MKBIV": bytes(16), "_MKBWIPEID": 42,
                   "_MKBPAYLOAD": bytes(range(32))}
        data = plistlib.dumps(wrapper, fmt=plistlib.FMT_BINARY)
        result = keybag_parser.inspect_bytes(data)
        self.assertEqual(result["format"], "systembag-plist")
        self.assertEqual(result["payload_bytes"], 32)
        self.assertNotIn("42", str(result))
        wrapper["_MKBIV"] = bytes(15)
        with self.assertRaises(ValueError):
            keybag_parser.inspect_bytes(plistlib.dumps(wrapper))
        wrapper["_MKBIV"] = bytes(16)
        wrapper["_MKBPAYLOAD"] = bytes(15)
        with self.assertRaises(ValueError):
            keybag_parser.inspect_bytes(plistlib.dumps(wrapper))

    def test_malformed(self):
        valid = self.fixture.read_bytes()
        for sample in (b"", valid[:-1], valid + b"BAD!",
                       b"\x00" * (keybag_parser.MAX_BYTES + 1),
                       struct.pack(">4sI", b"VERS", 0), valid + valid):
            with self.subTest(length=len(sample)), self.assertRaises(ValueError):
                keybag_parser.parse(sample)

    def test_decrypted_envelope(self):
        path = self.fixture.with_name("decrypted-keybag-synthetic.plist")
        result = keybag_parser.inspect(path)
        self.assertEqual((result["format"], result["type"]), ("data-sign", "system"))
        self.assertEqual(result["signature"], "present-unverified")
        self.assertEqual(result["data"]["records"][0]["value"], 4)
        blob = plistlib.loads(path.read_bytes())["KeyBagKeys"]
        for invalid in (blob[:-1], blob + b"BAD", blob[:8] + blob[9:]):
            with self.subTest(length=len(invalid)), self.assertRaises(ValueError):
                keybag_parser.parse_data_sign(invalid)


class SyntheticTests(unittest.TestCase):
    def test_positions(self):
        for pin in ("0000", "0042", "9999"):
            with self.subTest(pin=pin):
                result = synthetic_verifier.search(pin)
                self.assertEqual((result["pin"], result["checked"]), (pin, int(pin) + 1))

    def test_fixture(self):
        import json
        path = ParserTests.fixture.with_name("protected-demo.json")
        self.assertEqual(json.loads(path.read_text()), synthetic_verifier.protected_fixture("9999"))

    def test_resume_after_interrupt(self):
        real = synthetic_verifier.candidate_tag

        def interrupt(candidate, salt, rounds):
            if candidate == "0002":
                raise KeyboardInterrupt
            return real(candidate, salt, rounds)

        with patch.object(synthetic_verifier, "candidate_tag", side_effect=interrupt):
            first = synthetic_verifier.search("0042")
        self.assertTrue(first["interrupted"])
        self.assertEqual(first["next_candidate"], 2)
        second = synthetic_verifier.search("0042", start=first["next_candidate"])
        self.assertEqual((second["pin"], second["checked"]), ("0042", 41))

    def test_invalid_pin(self):
        with self.assertRaises(ValueError):
            synthetic_verifier.search("１２３４")

    def test_independent_fixtures(self):
        import json
        for pin in ("0000", "4827"):
            with self.subTest(pin=pin):
                path = ParserTests.fixture.with_name(f"pin-{pin}.json")
                fixture = json.loads(path.read_text())
                result = synthetic_verifier.search_fixture(fixture)
                self.assertEqual((result["pin"], result["checked"]),
                                 (pin, int(pin) + 1))
                invalid = dict(fixture, tag_hex="0" * 64)
                self.assertIsNone(synthetic_verifier.search_fixture(invalid, limit=100)["pin"])


class InventoryTests(unittest.TestCase):
    def test_read_only_and_verification(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("a", "b"):
                (root / name).write_bytes(b"abc")
            (root / "symbolic").symlink_to("a")
            os.mkfifo(root / "fifo")
            before = (root / "a").stat()
            first = backup_inventory.inventory(root)
            after = (root / "a").stat()
            self.assertEqual((before.st_mtime_ns, before.st_ctime_ns),
                             (after.st_mtime_ns, after.st_ctime_ns))
            self.assertEqual((root / "a").read_bytes(), b"abc")
            self.assertEqual(first["duplicates"], [["a", "b"]])
            self.assertEqual(first["skipped"], ["fifo", "symbolic"])
            self.assertEqual(first["files"]["a"]["sha256"],
                             "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
            self.assertFalse(any(backup_inventory.compare(first, first).values()))
            (root / "a").write_bytes(b"def")
            (root / "b").unlink()
            (root / "c").touch()
            self.assertEqual(backup_inventory.compare(backup_inventory.inventory(root), first),
                             {"missing": ["b"], "added": ["c"], "changed": ["a"],
                              "skipped_changed": False})

    def test_independent_rehash_command(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "source"
            source.mkdir()
            (source / "a").write_bytes(b"original")
            manifest = base / "manifest.json"
            manifest.write_text(json.dumps({
                "schema": 1,
                "files": {"a": {"size": 8, "sha256": hashlib.sha256(b"original").hexdigest()}},
            }))
            script = Path(__file__).resolve().parents[1] / "scripts/verify_private_manifest.py"
            first = base / "first.json"
            command = [sys.executable, str(script), str(source), str(manifest), str(first)]
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertTrue(json.loads(first.read_text())["all_manifest_files_match"])
            (source / "a").write_bytes(b"modified")
            second = base / "second.json"
            command[-1] = str(second)
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 1)
            self.assertEqual(json.loads(second.read_text())["changed"], ["a"])


class DeviceProbeTests(unittest.TestCase):
    def test_nonsecret_probe_output(self):
        from subprocess import CompletedProcess

        output = "present /dev/disk0\nmount /mnt2 (hfs, local, noatime, protect)\n"
        with patch.object(device_probe.subprocess, "run",
                          return_value=CompletedProcess([], 0, output, "")) as run:
            result = device_probe.inspect()
        self.assertEqual(result["present_paths"], ["/dev/disk0"])
        self.assertEqual(result["mounts"]["/mnt2"], "(hfs, local, noatime, protect)")
        self.assertEqual(result["uid_verifier_access"], "unverified")
        self.assertEqual(run.call_args.args[0][0], "ssh")
