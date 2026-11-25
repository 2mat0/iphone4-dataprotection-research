"""An isolated experiment with internally generated material only."""

import hmac
import re
import time

from .crypto_primitives import mac, pbkdf2

SALT = b"iphone4-forensics:synthetic:v1"
LABEL = b"synthetic-verifier-only"
ROUNDS = 1000
SPACE = 10000


def protected_fixture(pin):
    return {"format": "synthetic-v1", "salt_hex": SALT.hex(),
            "rounds": ROUNDS, "tag_hex": candidate_tag(pin).hex()}


def candidate_tag(pin):
    return mac(pbkdf2(pin.encode("ascii"), SALT, ROUNDS), LABEL)


def search(pin, start=0, limit=SPACE):
    if not re.fullmatch(r"[0-9]{4}", pin):
        raise ValueError("synthetic PIN must contain exactly four ASCII digits")
    if not 0 <= start <= SPACE or not 1 <= limit <= SPACE:
        raise ValueError("start must be 0–10000 and limit must be 1–10000")
    verifier = bytes.fromhex(protected_fixture(pin)["tag_hex"])
    end = min(start + limit, SPACE)
    cursor = start
    found = None
    interrupted = False
    before = time.perf_counter()
    try:
        while cursor < end:
            candidate = f"{cursor:04d}"
            if hmac.compare_digest(candidate_tag(candidate), verifier):
                found = candidate
                cursor += 1
                break
            cursor += 1
    except KeyboardInterrupt:
        interrupted = True
    elapsed = time.perf_counter() - before
    checked = cursor - start
    return {"scope": "synthetic-only", "pin": found, "checked": checked,
            "next_candidate": cursor, "interrupted": interrupted,
            "seconds": elapsed, "candidates_per_second": checked / elapsed if elapsed else 0}
