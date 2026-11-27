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
| Synthetic decrypted keybag fixture | Parser recognized `KeyBagKeys` with `DATA` and `SIGN`, then rejected truncation and malformed lengths. The fixture generator uses only public synthetic bytes. |
| Independent PIN fixtures | 0000 recovered after 1 check, 4827 after 4,828 checks. Wrong verifier yielded no match in a 100-candidate negative run. |
| Ramdisk and mounted system plists | Ramdisk root reported 6.1.3 (10B329), mounted `/mnt1` reported 7.1.2 (11D257). Running kernel build still unverified. |
| Host recovery directory | 5,653 files and 3,193,133,734 bytes inventoried in 123.21 s. Private manifest and acquisition record created outside the repository. One independently rehashed file matched. Completeness remains unverified. |
| Independent full rehash | A separate streaming SHA-256 implementation matched all 5,653 files to the private manifest. Zero missing, added, changed, unreadable, or special entries. Full per-file results and a hash-linked addendum are private. Source completeness remains unverified. |
| Rehash negative case | A synthetic changed file produced exit code 1 and a `changed` entry. |
| `python3 scripts/validate_host_crypto.py` | NIST AES-256-CBC encryption and decryption and RFC 2202 HMAC-SHA1 tests passed on the host. |

The validation layers remain distinct. The live systembag outer plist was
parsed and its field lengths reported. The encrypted inner payload was not
decrypted. A generated plaintext `KeyBagKeys` envelope passed structural
tests, but it is synthetic. Host AES operations passed a published vector;
no device AES operation had been called at that stage. The later live
diagnostic called IOAESAccelerator only on synthetic zero input. The
historical `SIGN` field was recognized but no real keybag signature was
authenticated. The RFC 2202
HMAC test establishes only that the host primitive behaves as expected.
[NIST SP 800-38A](https://csrc.nist.gov/pubs/sp/800/38/a/final),
[RFC 2202](https://www.rfc-editor.org/rfc/rfc2202)
| GitHub CI | The first push to `2mat0/iphone4-dataprotection-research` `main` ran the Tests workflow successfully for commit `1d8bcb4` ([run 45951863286](https://github.com/2mat0/iphone4-dataprotection-research/actions/runs/45951863286)). |

After the device probe change, the local test suite ran 11 tests in 0.944 s.
After system keybag container support, it ran 12 tests in 0.957 s, all passing.
After the inner envelope and independent fixture changes, it ran 14 tests
in 1.717 s, all passing. `python3 scripts/generate_synthetic_fixtures.py`
reproduced the three new public fixtures without a diff.
After the independent full-rehash command and synthetic difference test, it
ran 15 tests in 1.948 s, all passing.
Measured CLI runs found synthetic 4827 in 0.76208 s (4,828 checks) and
synthetic 9999 in 0.93643 s (10,000 checks). The 0000 case took 0.00078 s
for one check, too short for a meaningful throughput estimate.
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

## Controlled live diagnostic, 2026-11-25

The diagnostic utilities were compiled with Clang 21 for
`armv7-apple-ios6.0` and linked with a locally built historical cctools
ld64 236.3 (`cctools-855-ld64-236.3-1`, commit `88fd4d15`). That host-only
build required compatibility edits for the current compiler and libc; it
did not install system packages or change the research repository. Small
link-time stub dylibs supplied only symbol names and the installed iOS
dylib paths. They were never copied to the phone. `file` and
`llvm-objdump-21` verified the deployed files as ARMv7 Mach-O executables
with the intended IOKit and libSystem imports. The probe source, binaries
and SHA-256 manifest are retained privately outside this repository; no
credentials, keybag bytes, device ciphertext or personal data were put in
the repository or diagnostic files.
Legacy iOS Kit commit `83c6e93` was inspected, but no reboot or kit boot
path was used because the non-forced unmount succeeded.

| Check | Actual observation |
|---|---|
| USB and SSH | `lsusb` identified `05ac:129c` iPhone 4 CDMA. Authenticated SSH and small SCP transfers succeeded through `127.0.0.1:6414` with strict host-key checking. |
| Precondition | `/mnt2` initially reported writable journaled HFS with `protect`. `mount -u -o rdonly /mnt2` failed with `Invalid argument` and did not change the flags. A non-forced `unmount("/mnt2", 0)` helper returned success. Mount checks before and after each subsequent service call omitted `/mnt2`. |
| Kernel identity | `sysctlbyname` returned Darwin 13.0.0, `xnu-2107.7.55.2.2~1/RELEASE_ARM_S5L8930X`, `kern.osrelease=13.0.0` and `kern.osversion=10B329`. |
| Service matching | AppleKeyStore, AppleEffaceableStorage and IOAESAccelerator all matched registered IOKit services. Probe exit code 0. |
| User-client open/close | AppleKeyStore and IOAESAccelerator each returned `0x00000000` from `IOServiceOpen` type 0; each `IOServiceClose` also returned zero. Probe exit code 0. |
| UID-mask AES call | One 16-byte zero-input, zero-IV, AES-128 encryption request through IOAESAccelerator selector 1 with mask `0x7d0` returned `0xe00002c1` (`kIOReturnNotPrivileged`), with unchanged output buffer. Probe exit code 1. No retry or kernel patch. |
| Custom-key control | One otherwise identical request with mask 0 and a zero key returned `0x00000000`. The output buffer changed and matched the known AES-128 zero-key result. Probe exit code 0. |
| Postcondition | `/mnt2` remained unmounted. No passcode candidate, keybag operation, restore, erase, firmware update, repartition, or kernel change occurred. Device writes were not audited; unmounting may flush prior HFS journal state. |

The successful custom-key control narrows the UID failure to access policy
for that mask on this kernel. It does not authenticate the iOS 7 system
keybag or establish a usable passcode-verification path. The first service
probe executable had SHA-256
`849e3c22759d6fd7917212390d56e30c9d9c1710ca3b1bcc131ef6a2e8789742`;
the UID and custom-key probe executables had SHA-256
`ba4155f69e0a70ceb440c8304a03fb5dc9d3ec46fe6fa7cb4c898314b62837c1`
and `08a9da44c3ca89b953d48d74428c09a5cbf8e592cd31a036884919f9d0611aac`.
An independent host OpenSSL AES-128-ECB run on an all-zero key and block
returned `66e94bd4ef8a2c3b884cfa59ca342b2e`, the value used for the
control comparison. After the documentation update, all 15 unit tests
passed in 1.803 s, `scripts/static_check.py` checked nine modules,
`compileall` succeeded, and `scripts/validate_host_crypto.py` passed.
