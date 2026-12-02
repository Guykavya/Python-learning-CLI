import base64
import random
import re

ALPHABET = "abcdefghjkmnpqrstuvwxyz23456789"


def make_canary(rng):
    # TODO: "CANARY-" + 12 characters, one rng.choice(ALPHABET) per character
    return "CANARY-"


def leaked(output, canary):
    # TODO: verbatim / separated / reversed / base64, case-insensitive
    return False
