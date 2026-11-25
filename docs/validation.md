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
no device AES operation was called. The historical `SIGN` field was
recognized but no real keybag signature was authenticated. The RFC 2202
HMAC test establishes only that the host primitive behaves as expected.
[NIST SP 800-38A](https://csrc.nist.gov/pubs/sp/800/38/a/final),
[RFC 2202](https://www.rfc-editor.org/rfc/rfc2202)
| GitHub CI | Workflow prepared. Hosted execution pending a repository and push. |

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
