# Device compatibility

| Component | Requirement | Status | Evidence |
|---|---|---|---|
| Apple A4 | ARMv7 | Expected for the supplied model | Model and firmware supplied by owner. Ramdisk CPU output unavailable. |
| Kernel | Kernel version and interfaces | Unverified | Authenticated shell lacked uname and sysctl on its standard executable path. Installed firmware and ramdisk kernel may differ. |
| SSH ramdisk | Read-only forensic access | Authenticated shell verified. Read-only mount status not established. | Both HFS mounts lacked a read-only flag. The data mount reported protect and noatime. |
| Keybag parser | Historical structural metadata | Verified on generated flat TLV and XML/binary plist wrappers | Unit tests. Existing device metadata was not read. |
| Crypto primitives | Standard known-answer tests | Verified on host | RFC 6070 and RFC 4231 tests. |
| USB transport | Reliable authenticated SSH | Two authenticated sessions | Short metadata commands completed over the forward. Sustained transfers remain untested. |
| Device UID operations | Evidence of available restricted hardware services | Unverified | Requires firmware-specific evidence beyond successful login and is outside this toolkit's runtime interface. |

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
