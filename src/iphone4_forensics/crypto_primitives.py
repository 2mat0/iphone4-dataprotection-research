"""Standard host primitives used by the synthetic experiment."""

import hashlib
import hmac


def pbkdf2(password, salt, rounds):
    return hashlib.pbkdf2_hmac("sha1", password, salt, rounds, dklen=20)


def mac(key, message):
    return hmac.digest(key, message, "sha256")
