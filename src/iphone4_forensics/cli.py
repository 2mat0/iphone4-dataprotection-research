"""Command-line entry point."""

import argparse
import json
import platform
import ssl
import sys
from pathlib import Path

from . import backup_inventory, device_probe, keybag_parser, synthetic_verifier


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("inspect-backup", "inspect-keybag", "verify-integrity"):
        command = commands.add_parser(name)
        command.add_argument("path", type=Path)
        if name == "verify-integrity":
            command.add_argument("--manifest", required=True, type=Path)
    demo = commands.add_parser("demo-pin-search")
    demo.add_argument("--digits", type=int, choices=[4], default=4)
    demo.add_argument("--pin", default="9999", help="known synthetic PIN")
    demo.add_argument("--fixture", type=Path, help="independently generated synthetic verifier JSON")
    demo.add_argument("--start", type=int, default=0)
    demo.add_argument("--limit", type=int, default=10000)
    device = commands.add_parser("inspect-device", help="read-only SSH ramdisk compatibility probe")
    device.add_argument("--port", type=int, default=6414)
    systembag = commands.add_parser("inspect-device-keybag", help="redacted system keybag container inspection")
    systembag.add_argument("--port", type=int, default=6414)
    report = commands.add_parser("report")
    report.add_argument("--output", type=Path)
    args = parser.parse_args()
    status = 0
    try:
        match args.command:
            case "inspect-keybag":
                result = keybag_parser.inspect(args.path)
            case "inspect-backup":
                result = backup_inventory.inventory(args.path)
            case "verify-integrity":
                expected = json.loads(args.manifest.read_text(encoding="utf-8"))
                result = backup_inventory.compare(backup_inventory.inventory(args.path), expected)
                status = int(any(result.values()))
            case "demo-pin-search":
                if args.fixture:
                    fixture = json.loads(args.fixture.read_text(encoding="utf-8"))
                    result = synthetic_verifier.search_fixture(fixture, args.start, args.limit)
                else:
                    result = synthetic_verifier.search(args.pin, args.start, args.limit)
                status = 130 if result["interrupted"] else 0
            case "inspect-device":
                result = device_probe.inspect(args.port)
            case "inspect-device-keybag":
                result = device_probe.inspect_systembag(args.port)
            case "report":
                result = {"python": platform.python_version(), "platform": platform.platform(),
                          "openssl": ssl.OPENSSL_VERSION, "scope": "synthetic host benchmark",
                          "benchmark": synthetic_verifier.search("9999")}
                if args.output:
                    with args.output.open("x", encoding="utf-8") as handle:
                        json.dump(result, handle, indent=2, sort_keys=True)
                        handle.write("\n")
        print(json.dumps(result, indent=2, sort_keys=True))
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    return status


if __name__ == "__main__":
    sys.exit(main())
