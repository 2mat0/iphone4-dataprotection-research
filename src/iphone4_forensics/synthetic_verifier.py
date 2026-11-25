"""An isolated experiment with internally generated material only."""

import hmac
import re
import time

from .crypto_primitives import mac, pbkdf2

SALT = b"iphone4-forensics:synthetic:v1"
LABEL = b"synthetic-verifier-only"
ROUNDS = 1000
SPACE = 10000


def protected_fixture(pin, salt=SALT, rounds=ROUNDS):
    if not re.fullmatch(r"[0-9]{4}", pin):
        raise ValueError("synthetic PIN must contain exactly four ASCII digits")
    return {"format": "synthetic-v1", "salt_hex": salt.hex(),
            "rounds": rounds, "tag_hex": candidate_tag(pin, salt, rounds).hex()}


def candidate_tag(pin, salt=SALT, rounds=ROUNDS):
    return mac(pbkdf2(pin.encode("ascii"), salt, rounds), LABEL)


def search(pin, start=0, limit=SPACE):
    if not re.fullmatch(r"[0-9]{4}", pin):
        raise ValueError("synthetic PIN must contain exactly four ASCII digits")
    return search_fixture(protected_fixture(pin), start, limit)


def search_fixture(fixture, start=0, limit=SPACE):
    if not isinstance(fixture, dict) or fixture.get("format") != "synthetic-v1":
        raise ValueError("expected a synthetic-v1 fixture")
    salt_hex = fixture.get("salt_hex")
    tag_hex = fixture.get("tag_hex")
    rounds = fixture.get("rounds")
    if not isinstance(salt_hex, str) or not re.fullmatch(r"[0-9a-f]{32,128}", salt_hex) or len(salt_hex) % 2:
        raise ValueError("invalid synthetic salt")
    if not isinstance(tag_hex, str) or not re.fullmatch(r"[0-9a-f]{64}", tag_hex):
        raise ValueError("invalid synthetic verifier")
    if type(rounds) is not int or not 1 <= rounds <= 100000:
        raise ValueError("invalid synthetic iteration count")
    if not 0 <= start <= SPACE or not 1 <= limit <= SPACE:
        raise ValueError("start must be 0–10000 and limit must be 1–10000")
    salt = bytes.fromhex(salt_hex)
    verifier = bytes.fromhex(tag_hex)
    end = min(start + limit, SPACE)
    cursor = start
    found = None
    interrupted = False
    before = time.perf_counter()
    try:
        while cursor < end:
            candidate = f"{cursor:04d}"
            if hmac.compare_digest(candidate_tag(candidate, salt, rounds), verifier):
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
