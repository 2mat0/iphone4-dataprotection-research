# Validation

Executed on x86-64 WSL2 Linux 6.18.33.2, glibc 2.42, CPython 3.13.12
and OpenSSL 3.6.2. The standard library supplied all runtime dependencies.
The local wheel used installed setuptools 78.1.1 in offline mode. Normal
builds and CI request setuptools 80.9.0.

| Command or experiment | Observed result |
|---|---|
| `PYTHONPATH=src python3 -m unittest discover -s tests -v` | Ran 10 tests in 0.943 s, OK. |
| `python3 -m compileall -q src tests` and `python3 scripts/static_check.py` | Success. Eight modules checked for Python 3.11 grammar and selected direct transport imports. |
| `python3 -m pip wheel --no-build-isolation --no-deps -w /tmp .` | Built iphone4_forensics-0.1.0-py3-none-any.whl. Installed into a fresh venv with pip install --no-index. |
| Installed CLI smoke test | Help, generated TLV inspection, manifest generation, manifest comparison, split demo, and report file creation all succeeded. |
| Known PIN positions | 0000 after 1 check, 0042 after 43, 9999 after 10,000. |
| Interrupt/resume | Injected KeyboardInterrupt returned cursor 2. Resume recovered 0042 after 41 further checks. Installed CLI split at 5,000 also recovered 9999. |
| Inventory | SHA-256 of abc matched the known digest. Identical copies grouped, symlink and FIFO skipped, and added/changed/missing files detected. Test input bytes, mtime and ctime matched before and after reading. |
| Live assessment | Restricted socket in sandbox. Initial noninteractive authentication failed. Two authenticated follow-up sessions collected live mount flags and verified selected paths. See the compatibility report. |
| `PYTHONPATH=src python3 -m iphone4_forensics.cli inspect-device --port 6414` | Authenticated run returned mount flags and five selected system paths. UID verifier access remains unverified. |
| Directory check on the ramdisk | The expected `systembag.kb` and `backup_keys_cache.db` names were present under `/mnt2/keybags`. Contents were not read. |
| `PYTHONPATH=src python3 -m iphone4_forensics.cli inspect-device-keybag --port 6414` | After owner approval, the command reported a 2,999-byte binary plist with a 16-byte IV and 2,880-byte opaque payload. Identifier and payload bytes were redacted. |
| GitHub CI | Workflow prepared. Hosted execution pending a repository and push. |

After the device probe change, the local test suite ran 11 tests in 0.944 s.
After system keybag container support, it ran 12 tests in 0.957 s, all passing.
The installed `iphone4-forensics report` measured 0.95036 s for 10,000
candidates, approximately 10,522 candidates/s. An earlier source invocation
measured 0.91898 s, about 10,882 candidates/s. HITB 2011 slide 25 reports
about 20 minutes for 10,000 attempts on an iPhone 4 in its historical
experimental setup. Apple's 2014 guide separately describes an approximate
80 ms derivation target. These figures represent different workloads and
contexts. Neither historical number establishes performance on the supplied
11D257 ramdisk, and no device benchmark was run here.

- [HITB 2011 slides](https://archive.conference.hitb.org/hitbsecconf2011ams/materials/D2T2%20-%20Jean-Baptiste%20Be%CC%81drune%20%26%20Jean%20Sigwald%20-%20iPhone%20Data%20Protection%20in%20Depth.pdf)
- [Apple iOS Security, February 2014](https://www.apple.com.cn/iphone/business/docs/iOS_Security_Feb14.pdf)
