# Device compatibility

| Component | Requirement | Status | Evidence |
|---|---|---|---|
| Apple A4 | ARMv7 | Expected for the supplied model | Model and firmware supplied by owner. Ramdisk CPU output unavailable. |
| Kernel | Kernel version and interfaces | Unverified | The ramdisk root reports iOS 6.1.3 while the mounted system partition reports 7.1.2. Running kernel provenance remains unverified. |
| SSH ramdisk | Read-only forensic access | Authenticated read-only inspection verified. Both HFS volumes were mounted without a read-only flag when observed. | The mounts were journaled HFS; the data mount reported protect and noatime. Earlier mount states and writes are unverified. |
| Keybag parser | Historical structural metadata | Verified on generated flat TLV and XML/binary plist wrappers | Unit tests. Existing device metadata was not read. |
| Crypto primitives | Standard known-answer tests | Verified on host | RFC 6070 and RFC 4231 tests. |
| USB transport | Reliable authenticated SSH | Two authenticated sessions | Short metadata commands completed over the forward. Sustained transfers remain untested. |
| Device UID operations | Evidence of available restricted hardware services | Unverified | The MobileKeyBag framework exists, but a callable UID-backed verifier has not been demonstrated. |

The first sandboxed probe failed to open a socket. An escalated probe reached
the listener, which offered ssh-rsa and ssh-dss. A retry enabled ssh-rsa for
that invocation only, kept strict host-key checking and reached authentication.
With BatchMode enabled, the server returned permission denied. No remote command ran in that probe. A later follow-up with owner-provided
authentication ran two read-only command sets successfully.

| Mount | Reported flags |
|---|---|
| `/mnt1` | hfs, local, journaled, noatime |
| `/mnt2` | hfs, local, journaled, noatime, protect |

The shell confirmed presence of `/dev/disk0`, `/dev/rdisk0`,
`Security.framework`, `IOKit.framework` and `libSystem.B.dylib`.
The probe did not find OpenSSL at `/usr/bin/openssl` or a standalone
`IOAESAccelerator.kext` at the checked extensions path. These path checks
cannot determine whether a service is registered or callable.
No keybags or user files were read, and no mount changes were made. The only check against the Windows backup location was a local
directory existence check.

The toolkit's `inspect-device` command repeated the mount and path checks
successfully over the SSH forward. It provides a tested compatibility check,
but does not validate a passcode candidate. The ramdisk has no observed
standalone AppleKeyStore or IOAESAccelerator extension at the checked paths.
A driver may be built into the kernel, so path absence cannot resolve the
hardware capability.

A later directory listing confirmed `/mnt2/keybags/systembag.kb` (about
3.0 KB) and `/mnt2/keybags/backup_keys_cache.db` (about 32 KB). The shell
provided `ls`, `mount`, and `cat`, but no `uname`, `sysctl`, `sw_vers`,
`hostinfo`, or `ioreg` on its standard path. No keybag bytes were collected.
Automated approval review rejected a proposed transfer of the complete
system keybag because it contains sensitive encrypted key material.

The owner subsequently approved private extraction. The toolkit's
`inspect-device-keybag` command read the file into host process memory and
reported a 2,999-byte binary plist with a 16-byte `_MKBIV`, an integer
`_MKBWIPEID` and a 2,880-byte `_MKBPAYLOAD`. The wipe identifier's value and
the payload bytes were redacted. This confirms the outer system keybag
container. The inner payload remains opaque to the parser, and UID-backed
verification remains unverified.

Read-only parsing of `SystemVersion.plist` established that the ramdisk root
reports iPhone OS 6.1.3 (10B329), while `/mnt1` reports iPhone OS 7.1.2
(11D257). The root filesystem's MobileKeyBag framework belongs to an older
environment. These plists do not identify the running kernel build or prove
framework and kernel interface compatibility. No persistent device changes
were made.

After the host preservation record was completed, the ramdisk's
`MobileKeyBag.framework/MobileKeyBag` binary was copied privately for
static review. It is a 47,968-byte ARMv7 Mach-O shared library with SHA-256
`b769023373f07823d0acfdbea7592adeaadf34f8e2144d5ada0c899a42ed5ef4`.
Its load commands reference Security, IOKit, CoreFoundation and libSystem.
Its import table includes `IOConnectCallMethod`, `IOServiceOpen` and
`IOServiceGetMatchingService`; its strings refer to AppleKeyStore and
AppleEffaceableStorage. These findings establish compiled dependencies,
not successful service registration or a safe UID-backed operation.
The offline symbol table also contains keybag and effaceable-storage
functions. See the offline compatibility review for the exact findings.
No standalone MobileKeyBag binary was found at the checked path on the
mounted iOS 7.1.2 system. The mounted kernelcache file is present, but it
does not identify the kernel currently running the ramdisk. A matching
ramdisk kernel image was not found at the checked paths.
