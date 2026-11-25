"""Collect selected, nonsecret compatibility facts over an existing SSH forward."""

import subprocess

from . import keybag_parser


REMOTE_PROBE = """PATH=/bin:/sbin:/usr/bin:/usr/sbin
for path in /System/Library/PrivateFrameworks/MobileKeyBag.framework /System/Library/Frameworks/Security.framework /System/Library/Frameworks/IOKit.framework /System/Library/Extensions/AppleKeyStore.kext /System/Library/Extensions/IOAESAccelerator.kext /dev/disk0 /dev/rdisk0 /usr/sbin/sysctl /sbin/sysctl /usr/bin/uname /bin/uname /mnt2/keybags/systembag.kb /mnt2/keybags/backup_keys_cache.db; do
    if test -e "$path"; then printf 'present %s\\n' "$path"; fi
done
mount | while read -r source on point flags; do
    case "$point" in
        /mnt1|/mnt2) printf 'mount %s %s\\n' "$point" "$flags";;
    esac
done
true
"""


def inspect(port=6414):
    if not 1 <= port <= 65535:
        raise ValueError("SSH port must be between 1 and 65535")
    command = [
        "ssh", "-F", "/dev/null", "-oHostKeyAlgorithms=+ssh-rsa",
        "-oStrictHostKeyChecking=yes", "-oConnectTimeout=8",
        "-oNumberOfPasswordPrompts=1", "-p", str(port),
        "root@127.0.0.1", REMOTE_PROBE,
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=30)
    except subprocess.TimeoutExpired as error:
        raise ValueError("SSH probe timed out") from error
    if result.returncode:
        raise ValueError("SSH probe failed; check the forward, trusted host key, and authentication")
    paths = []
    mounts = {}
    for line in result.stdout.splitlines():
        kind, _, value = line.partition(" ")
        if kind == "present":
            paths.append(value)
        elif kind == "mount":
            point, _, flags = value.partition(" ")
            mounts[point] = flags
    return {"scope": "read-only compatibility probe", "present_paths": sorted(paths),
            "mounts": mounts, "uid_verifier_access": "unverified"}


def inspect_systembag(port=6414):
    """Read the system keybag into memory and return redacted container metadata."""
    if not 1 <= port <= 65535:
        raise ValueError("SSH port must be between 1 and 65535")
    command = [
        "ssh", "-F", "/dev/null", "-oHostKeyAlgorithms=+ssh-rsa",
        "-oStrictHostKeyChecking=yes", "-oConnectTimeout=8",
        "-oNumberOfPasswordPrompts=1", "-p", str(port),
        "root@127.0.0.1", "cat /mnt2/keybags/systembag.kb",
    ]
    try:
        result = subprocess.run(command, capture_output=True, timeout=30)
    except subprocess.TimeoutExpired as error:
        raise ValueError("SSH keybag read timed out") from error
    if result.returncode:
        raise ValueError("SSH keybag read failed; check the forward and authentication")
    return keybag_parser.inspect_bytes(result.stdout)
