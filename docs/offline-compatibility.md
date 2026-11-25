# Offline ramdisk compatibility review

The privately copied ramdisk `MobileKeyBag` binary is 47,968 bytes with
SHA-256 `b769023373f07823d0acfdbea7592adeaadf34f8e2144d5ada0c899a42ed5ef4`.
Static Mach-O analysis identifies a 32-bit ARMv7 iOS shared library. Its
load commands name Security, IOKit, CoreFoundation and libSystem. Its symbol
table contains `MKBKeyBagUnlock`, `AppleKeyStoreKeyBagUnlock`,
`AppleKeyStoreUnlockDevice`, `KBLoadKeyBag` and
`MKBDeviceSupportsEffaceableStorage`. Imports include `IOConnectCallMethod`,
`IOServiceOpen` and `IOServiceGetMatchingService`. This establishes what
the framework was built to call. It does not show which services are
registered or whether any call would be non-destructive in the current boot.

The ramdisk root's version plist reports iOS 6.1.3 (10B329). The mounted
phone system reports iOS 7.1.2 (11D257). A kernelcache file exists on the
mounted system partition, but that file does not establish the version of
the kernel running the ramdisk. The exact booted ramdisk kernel image and a
matching iOS 7 MobileKeyBag binary were unavailable for offline comparison.
No runtime service test was performed on the original phone.
A scoped offline search of 22 Windows Downloads, Desktop and Documents
directories found no local kernelcache, IPSW, ramdisk or Legacy iOS Kit
artifact matching the selected file patterns. The candidate list is kept
privately. This search does not cover every possible host location.

Historical AppleKeyStore source uses IOKit user clients to load and manage
keybags. It also contains an iOS 7 compatibility path for older kernels,
which is evidence that format and interface differences mattered to its
authors. That source is historical and cannot establish compatibility for
this particular ramdisk and 11D257 data partition. A separate research
device was unavailable, so proposed service behavior remains untested.

The central dependency is a **verified, non-destructive UID-backed path for
passcode-protected data**. Its existence on this running ramdisk remains
unproven. A static symbol or framework directory is insufficient evidence
that the path works. [Historical AppleKeyStore source](https://github.com/nabla-c0d3/iphone-dataprotection/blob/master/ramdisk_tools/AppleKeyStore.c),
[Apple iOS Security, February 2014](https://www.apple.com.cn/iphone/business/docs/iOS_Security_Feb14.pdf)
