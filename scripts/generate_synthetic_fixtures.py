"""Regenerate public synthetic fixtures without importing the toolkit."""

import hashlib
import hmac
import json
import plistlib
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "fixtures" / "synthetic"


def tlv(tag, value):
    if isinstance(value, int):
        value = struct.pack(">I", value)
    return struct.pack(">4sI", tag, len(value)) + value


for pin, salt, rounds in (
    ("0000", b"independent-case-0000", 1200),
    ("4827", b"independent-case-4827", 1700),
):
    key = hashlib.pbkdf2_hmac("sha1", pin.encode("ascii"), salt, rounds, 20)
    tag = hmac.new(key, b"synthetic-verifier-only", hashlib.sha256).digest()
    fixture = {"format": "synthetic-v1", "salt_hex": salt.hex(),
               "rounds": rounds, "tag_hex": tag.hex()}
    (ROOT / f"pin-{pin}.json").write_text(json.dumps(fixture, indent=2) + "\n")

inner = b"".join(tlv(tag, value) for tag, value in (
    (b"VERS", 4), (b"TYPE", 0), (b"UUID", bytes(16)),
    (b"HMCK", bytes(40)), (b"WRAP", 3), (b"SALT", bytes(20)),
    (b"ITER", 10000), (b"UUID", bytes(range(16))), (b"CLAS", 1),
    (b"WRAP", 3), (b"KTYP", 0), (b"WPKY", bytes(40)),
))
blob = tlv(b"DATA", inner) + tlv(b"SIGN", bytes(20))
(ROOT / "decrypted-keybag-synthetic.plist").write_bytes(
    plistlib.dumps({"KeyBagKeys": blob}, fmt=plistlib.FMT_BINARY))
