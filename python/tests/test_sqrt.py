"""Compare reference square roots with enumeration and BN254 identities."""

import json
import random

from tacit_ref.field_vectors import CONSTANTS
from tacit_ref.numtheory import sqrt_mod


def test_small_primes():
    for p in (2, 3, 5, 7, 13, 17, 41, 97, 257):
        roots = {}
        for x in range(p):
            roots.setdefault(x * x % p, x)
        for a in range(-p, 2 * p):
            assert sqrt_mod(a, p) == roots.get(a % p)


def test_bn254_roots():
    rng = random.Random(254)
    fields = json.loads(CONSTANTS.read_text())["fields"]
    for field in ("Fp", "Fr"):
        p = int(fields[field]["modulus"], 16)
        for x in (0, 1, p - 1, *(rng.randrange(p) for _ in range(32))):
            assert sqrt_mod(x * x, p) == min(x, p - x)
        for a in range(2, 32):
            root = sqrt_mod(a, p)
            if pow(a, (p - 1) // 2, p) == p - 1:
                assert root is None
            else:
                assert root is not None and root * root % p == a


def test_invalid_moduli():
    for p in (-1, 0, 1, 4, 9, 15, 25):
        try:
            sqrt_mod(1, p)
        except ValueError:
            continue
        raise AssertionError(f"accepted invalid modulus {p}")
