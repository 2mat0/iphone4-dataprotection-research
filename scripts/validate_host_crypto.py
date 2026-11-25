"""Validate host primitives with published independent vectors.

This script exercises host OpenSSL and Python's HMAC implementation. It does
not access Apple hardware or authenticate a device keybag.
"""

import hmac
import subprocess

KEY = "603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4"
IV = "000102030405060708090a0b0c0d0e0f"
PLAINTEXT = bytes.fromhex("6bc1bee22e409f96e93d7e117393172a")
CIPHERTEXT = bytes.fromhex("f58c4c04d6e5f1ba779eabfb5f7bfbd6")
HMAC_SHA1 = bytes.fromhex("b617318655057264e28bc0b6fb378c8ef146be00")


def aes_cbc(data, decrypt=False):
    command = ["openssl", "enc"]
    if decrypt:
        command.append("-d")
    command += ["-aes-256-cbc", "-K", KEY, "-iv", IV, "-nopad"]
    return subprocess.run(command, input=data, capture_output=True, check=True).stdout


if aes_cbc(PLAINTEXT) != CIPHERTEXT:
    raise SystemExit("NIST AES-256-CBC encryption vector failed")
if aes_cbc(CIPHERTEXT, decrypt=True) != PLAINTEXT:
    raise SystemExit("NIST AES-256-CBC decryption vector failed")
if hmac.digest(b"\x0b" * 20, b"Hi There", "sha1") != HMAC_SHA1:
    raise SystemExit("RFC 2202 HMAC-SHA1 vector failed")
print("Host AES-256-CBC encrypt/decrypt and HMAC-SHA1 vectors passed.")
