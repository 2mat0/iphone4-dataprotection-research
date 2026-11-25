"""Check baseline syntax and direct transport imports."""

import ast
from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = root / "src"
modules = sorted([*source.rglob("*.py"), *(root / "tests").rglob("*.py")])
for path in modules:
    tree = ast.parse(path.read_text(), filename=str(path), feature_version=(3, 11))
    if path.is_relative_to(source):
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.add(node.module.split(".")[0])
        blocked = {"socket", "paramiko", "requests"}
        if path.name != "device_probe.py":
            blocked.add("subprocess")
        if names & blocked:
            raise SystemExit(f"Unexpected transport-related import in {path.relative_to(root)}")
print(f"Static checks passed for {len(modules)} modules.")
