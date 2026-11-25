# Source review and feasibility

| Source | Evidence inspected | Implications |
|---|---|---|
| iPhone Data Protection | Python keybag source imports local PBKDF2, AES wrapping and Curve25519 modules plus PyCrypto-style Crypto imports. It describes header tags, per-class tags, type flags and wrap bits. | Useful format evidence. Historical dependency stack and sample code do not establish support for this iOS 7.1.2 ramdisk. |
| Legacy iOS Kit | Shell source requires Bash and defines port 6414. The project combines SSH ramdisk handling with restore, downgrade and jailbreak capabilities. | The port agrees with the supplied environment. Project capabilities give no per-session evidence of how the current ramdisk was built or mounted. |
| 32bit-Bruteforce-Passcode | Repository tree and author documentation show a shell entry point, bundled binaries/resources, dependence on older iPhone Data Protection tooling, and version-specific AES driver changes. | The claimed 32-bit coverage does not establish tested iPhone3,3 / 11D257 support. Its live and patch-based functions are outside the preservation boundary. Build, binaries and installed behavior were not validated. |

This was a targeted read of published material. The upstream projects were
not installed, executed, or audited exhaustively. Published material supports
UID binding for the historical system-keybag design. No verified capability
in this session establishes a way to recover the target passcode. An existing
host backup can be inventoried and supported backup metadata can be decoded
offline, independently of system-keybag verification.

- [Historical Python keybag source](https://github.com/dinosec/iphone-dataprotection/blob/master/python_scripts/keystore/keybag.py)
- [Legacy iOS Kit shell source](https://github.com/LukeZGD/Legacy-iOS-Kit/blob/main/restore.sh)
- [32-bit project repository and author claims](https://github.com/tuanemss/32bit-Bruteforce-Passcode)
