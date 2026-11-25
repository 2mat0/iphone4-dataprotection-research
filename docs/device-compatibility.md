# Device compatibility

| Component | Requirement | Status | Evidence |
|---|---|---|---|
| Apple A4 | ARMv7 | Expected for the supplied model | Model and firmware supplied by owner. Ramdisk CPU output unavailable. |
| Kernel | Kernel version and interfaces | Unverified | SSH server denied authentication before remote execution. Installed firmware and ramdisk kernel may differ. |
| SSH ramdisk | Read-only forensic access | Unverified | Owner previously mounted the data partition and recovered media. Current mount flags and framework, crypto library and device-node availability are unknown. |
| Keybag parser | Historical structural metadata | Verified on generated flat TLV and XML/binary plist wrappers | Unit tests. Existing device metadata was not read. |
| Crypto primitives | Standard known-answer tests | Verified on host | RFC 6070 and RFC 4231 tests. |
| USB transport | Reliable authenticated SSH | Partial observation | TCP and SSH handshake succeeded with legacy RSA enabled. No authenticated command or transfer was available. |
| Device UID operations | Evidence of available restricted hardware services | Unverified | Requires firmware-specific evidence beyond successful login and is outside this toolkit's runtime interface. |

The first sandboxed probe failed to open a socket. An escalated probe reached
the listener, which offered ssh-rsa and ssh-dss. A retry enabled ssh-rsa for
that invocation only, kept strict host-key checking and reached authentication.
With BatchMode enabled, the server returned permission denied. No remote
command ran. The only check against the Windows backup location was a local
directory existence check.
