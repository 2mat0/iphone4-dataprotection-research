# iPhone 4 Data Protection Research

A Linux/WSL toolkit for inventorying authorized local backup copies, inspecting
historical keybag metadata, and running an isolated four-digit PIN experiment.
The case study concerns the iPhone 4 CDMA (A1349, iPhone3,3, Apple A4) running
iOS 7.1.2 (11D257). The original device passcode remains unknown.

## Install

Use CPython 3.11 or newer on Linux or WSL. Runtime dependencies are in the
standard library. The packaging backend is pinned in pyproject.toml.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
iphone4-forensics --help
```

For offline use from a checkout, replace the executable in these examples with
`PYTHONPATH=src python3 -m iphone4_forensics.cli` from the repository root.

```sh
iphone4-forensics inspect-keybag fixtures/synthetic/backup-keybag.tlv
iphone4-forensics inspect-device --port 6414
iphone4-forensics inspect-device-keybag --port 6414
iphone4-forensics demo-pin-search --digits 4 --pin 9999
iphone4-forensics demo-pin-search --fixture fixtures/synthetic/pin-4827.json
iphone4-forensics report --output host-report.json
iphone4-forensics inspect-backup /path/to/working-copy > /outside/manifest.json
iphone4-forensics verify-integrity /path/to/working-copy --manifest /outside/manifest.json
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

The full demo returns synthetic PIN `9999`, `checked: 10000` and
`next_candidate: 10000`. Run with `--limit 5000` for a deterministic split.
The fixture option uses independently generated synthetic verifiers with
distinct salts and iteration counts.
Resume with the same synthetic PIN and `--start 5000`, or use the reported
`next_candidate` after Ctrl+C. The report command creates a new file exclusively
when given an output path. CLI exit codes are 0 for success, 1 for manifest
differences, 2 for input or I/O errors, and 130 for interrupted search.

If the parser reports an unsupported container, check that the input is a flat
TLV or a plist containing a backup keybag. If installation is unavailable,
use the offline invocation above. Keep manifests outside the inventory root.
The device keybag command prompts through SSH and reports only the outer
system keybag structure. It holds the transferred bytes in process memory
and does not save them or print key material. Its opaque payload cannot be
used by this command to verify the original passcode.

- [Architecture and historical sources](docs/architecture.md)
- [Source review and feasibility](docs/research-findings.md)
- [Device compatibility](docs/device-compatibility.md)
- [Offline ramdisk compatibility](docs/offline-compatibility.md)
- [Synthetic cryptography](docs/cryptography.md)
- [Forensic workflow](docs/forensic-workflow.md)
- [Host preservation record](docs/preservation-record.md)
- [Validation results](docs/validation.md)
- [Limitations](docs/limitations.md)
