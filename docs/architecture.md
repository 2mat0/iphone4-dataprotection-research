# iOS 7-era Data Protection

The A4 is a 32-bit ARMv7-generation SoC. It predates the Secure Enclave,
which Apple's period documentation introduces with the A7. Do not apply
modern Secure Enclave retry or key management behavior to this generation.

Apple describes a hierarchy of per-file AES keys wrapped by class keys.
Complete Protection depends on the unlocked state. Protected Unless Open
supports continued access to already-open files under its class rules.
Protected Until First User Authentication becomes available after first unlock.
No Protection still uses device encryption. Recovering readable media
therefore gives limited evidence about access to other classes.

The system keybag contains wrapped class keys and AppleKeyStore manages
their availability. Apple's period guide describes its outer storage as a
binary plist protected by a key in Effaceable Storage. Historical tooling
shows an inner tag-length-value representation with four-byte tags and
big-endian lengths, bag header fields and repeated class records. The toolkit
reports structural metadata and suppresses bytes for wrapped keys, salts,
UUIDs, public keys and MACs.

Historical source describes the systembag outer plist's `_MKBPAYLOAD` as
AES-256-CBC ciphertext protected by a BAG1 locker from Effaceable Storage.
After decryption, the plaintext is another plist containing `KeyBagKeys`.
That field contains a `DATA` record with keybag TLVs and a possible `SIGN`
record. Structure alone cannot authenticate the signature. The toolkit
parses this inner form from synthetic plaintext samples and leaves the live
encrypted payload opaque.

Apple describes a device-unique UID embedded in hardware and accessible
through the AES engine without exposing its raw value. For the system keybag,
the passcode is bound to that hardware. Historical researchers identify
IOAESAccelerator as a driver interface related to hardware AES. Interface
presence, root privilege and filesystem access are separate from permission
to perform a UID-bound operation. Historical source describes a PBKDF2
stage and hardware-dependent processing for device derivation. Exact
behavior on the supplied 11D257 ramdisk remains experimentally unverified.

Passcode verification concerns whether the correct class keys become
accessible. Reading protected files additionally requires usable file keys and
filesystem metadata. The stock UI applies escalating delays and may erase
after ten consecutive failures if erase is enabled. The current device
policy and retry count are unknown. An encrypted iTunes backup has its own
password and keybag, with historical Apple documentation specifying 10,000
PBKDF2 iterations for that backup generation. Non-migratory keychain items
retain a device binding.

Sources:

- [Apple iOS Security, February 2014, encryption and glossary](https://www.apple.com.cn/iphone/business/docs/iOS_Security_Feb14.pdf)
- [Bédrune and Sigwald, iPhone Data Protection in Depth, HITB 2011](https://archive.conference.hitb.org/hitbsecconf2011ams/materials/D2T2%20-%20Jean-Baptiste%20Be%CC%81drune%20%26%20Jean%20Sigwald%20-%20iPhone%20Data%20Protection%20in%20Depth.pdf)
- [Historical keybag source](https://github.com/dinosec/iphone-dataprotection/blob/master/python_scripts/keystore/keybag.py)
- [Historical AppleKeyStore ramdisk source](https://github.com/nabla-c0d3/iphone-dataprotection/blob/master/ramdisk_tools/AppleKeyStore.c)
