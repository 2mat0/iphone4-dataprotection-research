# Synthetic verification

The demo generates a deterministic synthetic protected record in memory. A
fixed public salt and 1,000 rounds of PBKDF2-HMAC-SHA1 derive a 20-byte key.
HMAC-SHA256 over a fixed domain label gives a verifier tag. The search checks
the zero-padded values in ascending order with a constant-time tag comparison.
The default known PIN is 9999, so a complete run checks all 10,000 candidates.
The JSON fixture records the expected salt, rounds and tag.
Additional fixtures for 0000 and 4827 were generated through separate
standard-library calls, outside the toolkit functions, with distinct salts
and iteration counts. The CLI accepts them with `--fixture`. A wrong verifier
is exercised as a negative case.

This synthetic construction illustrates why a copyable verifier is sufficient
for an offline experiment. Apple's system keybag depends on hardware-bound
processing. The metadata parser and synthetic experiment share no input
path. The TLV fixture contains placeholder wrapped bytes and has a separate
purpose from the synthetic verifier record.

Published tests are [RFC 6070](https://www.rfc-editor.org/rfc/rfc6070)
for PBKDF2-HMAC-SHA1 and [RFC 4231](https://www.rfc-editor.org/rfc/rfc4231)
for HMAC-SHA256. SHA-256 inventory uses the standard digest of ASCII abc.
