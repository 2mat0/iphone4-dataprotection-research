# Device compatibility

| Component | Requirement | Status | Evidence |
|---|---|---|---|
| Apple A4 | ARMv7 | Compatible ARMv7 execution verified | Model supplied by owner; ARMv7 Mach-O diagnostics executed successfully and the kernel reported `RELEASE_ARM_S5L8930X`. |
| Kernel | Kernel version and interfaces | Running identity verified for this boot | `kern.version` reported Darwin 13.0.0, xnu-2107.7.55.2.2~1/RELEASE_ARM_S5L8930X; `kern.osversion` reported 10B329. The installed system remains 11D257. |
| SSH ramdisk | Read-only forensic access | The data volume was unmounted for the live diagnostic. | It initially reported journaled HFS without a read-only flag. A normal `unmount("/mnt2", 0)` succeeded; later mount checks did not list `/mnt2`. Earlier writes remain unverified. |
| Keybag parser | Historical structural metadata | Synthetic cases and the live outer systembag container parsed | Unit tests and redacted live field lengths. The inner payload remains opaque. |
| Crypto primitives | Standard known-answer tests | Verified on host | RFC 6070 and RFC 4231 tests. |
| USB transport | Reliable authenticated SSH | Multiple authenticated sessions and small binary transfers | ARMv7 diagnostics ran over the existing forward. Sustained acquisition remains untested. |
| Device UID operations | Evidence of available restricted hardware services | Service and user-client access verified; UID-mask operation denied | AppleKeyStore, AppleEffaceableStorage and IOAESAccelerator matched. AppleKeyStore and IOAESAccelerator opened and closed with return code zero. A synthetic single-block UID-mask call returned `0xe00002c1` (`kIOReturnNotPrivileged`); a custom-key control call through the same ABI succeeded. |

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
mounted iOS 7.1.2 system. The mounted kernelcache file does not identify
the ramdisk kernel; that identity was subsequently obtained through a live
`kern.version` query. A matching ramdisk kernel image was not found at the
checked paths.

## Controlled live diagnostic, 2026-11-25

USB enumeration identified the iPhone 4 CDMA, and the existing SSH forward
accepted authenticated sessions. Before the diagnostic, `/dev/md0` was the
ramdisk root, `/dev/disk0s1s1` was mounted on `/mnt1`, and
`/dev/disk0s1s2` was mounted on `/mnt2` as `hfs, local, journaled, noatime,
protect`, without a read-only flag. A second read-only remount form,
`mount -u -o rdonly /mnt2`, returned `mount_hfs: Invalid argument`; the mount
flags did not change. A minimal ARMv7 helper then called
`unmount("/mnt2", 0)` without a force flag. It returned success, and every
subsequent mount check omitted `/mnt2`. `/var/tmp`, where the probes ran, was
confirmed to resolve to `/private/var/tmp` on `/dev/md0`.

The booted kernel identified itself through `sysctlbyname` as:

```text
Darwin Kernel Version 13.0.0: Wed Feb 13 21:36:52 PST 2013; root:xnu-2107.7.55.2.2~1/RELEASE_ARM_S5L8930X
kern.osrelease: 13.0.0
kern.osversion: 10B329
```

With `/mnt2` unmounted, `IOServiceMatching` and
`IOServiceGetMatchingService` found AppleKeyStore, AppleEffaceableStorage and
IOAESAccelerator. `IOServiceOpen` with type 0 returned `0x00000000` for
AppleKeyStore and IOAESAccelerator; each `IOServiceClose` returned
`0x00000000`. These operations establish registered services and callable
user clients, not UID-backed keybag access.

One `IOConnectCallStructMethod` call to IOAESAccelerator selector 1 used a
76-byte historical request, a 16-byte all-zero input block, an all-zero IV,
AES-128 encryption mode, and UID mask `0x7d0`. It returned `0xe00002c1`
(`kIOReturnNotPrivileged`) and did not change the prefilled output buffer.
A separate control call with the same selector and request layout, custom
mask 0 and an all-zero key returned `0x00000000`; its output changed and
matched the AES-128 zero-key control value independently computed with host
OpenSSL. Both calls returned a
76-byte output structure. No ciphertext was printed or saved. The control
isolates the present blocker to UID-mask privilege rather than USB
transport, executable ABI, or this request layout. It does not prove that
the iOS 7 keybag can be used by the iOS 6 ramdisk, or that any original PIN
can be verified safely.

No passcode was submitted, no keybag or personal file was read during this
diagnostic, and no kernel patch was applied. Deliberate device file writes
were limited to small probe executables under the ramdisk's `/var/tmp`;
unmounting may also flush existing HFS journal state. There was no device
write audit, so absence of other writes cannot be established. The phone
was left in the SSH ramdisk with `/mnt2` unmounted. Apple documents
`IOServiceOpen` as creating a user-client connection and `IOServiceClose`
as closing it. Apple's IOKit error definition identifies `0xe00002c1` as
`kIOReturnNotPrivileged`. [IOKit user-client interface](https://developer.apple.com/documentation/driverkit/ioservice/newuserclient),
[IOServiceClose](https://developer.apple.com/documentation/iokit/1514646-ioserviceclose),
[IOReturn definitions](https://leopard-adc.pepas.com/documentation/Darwin/Reference/KernelIOKitFramework/IOReturn_h/index.html),
[historical IOAESAccelerator request layout](https://raw.githubusercontent.com/nabla-c0d3/iphone-dataprotection/master/ramdisk_tools/IOAESAccelerator.h)
