# Limitations

- Metadata support covers a bounded subset of flat historical TLV and
  plist-wrapped backup keybags. Structural inspection cannot establish
  authenticity, firmware provenance or the correctness of wrapped keys.
- Inventory measures regular file bytes and reports skipped special paths.
  It is a manifest comparison for stable working copies. Directory metadata,
  ACLs, extended attributes, changes reverted during scanning and atomic
  snapshot semantics are outside its scope. Host filesystem reads can
  affect access time.
- The benchmark uses the host's standard cryptographic backend, synthetic
  parameters and in-memory fixtures. Raw throughput cannot establish
  measured performance on Apple A4 or account for iOS retry policies.
- A later live diagnostic identified the ramdisk kernel as 10B329 and
  matched three IOKit services. AppleKeyStore and IOAESAccelerator user
  clients opened, and a custom-key AES control succeeded. The UID-mask call
  returned `kIOReturnNotPrivileged`; a usable UID-backed path remains
  unverified. Sustained USB reliability remains untested.
- The `inspect-device` command needs the existing SSH forward, a trusted
  host key and interactive authentication. It reports selected paths and
  mount flags only. The toolkit has no proven route from those facts to the
  original device passcode.
- The ramdisk root and running kernel report build 10B329 while the
  installed system reports 11D257. AppleKeyStore user-client opening works,
  but compatibility with the installed system keybag is unverified. The
  encrypted BAG1-protected payload remains opaque to the parser.
- The project is published at [2mat0/iphone4-dataprotection-research](https://github.com/2mat0/iphone4-dataprotection-research).
  Its first GitHub Actions run passed for commit `1d8bcb4`; later workflow
  results should be checked against their own commits.
