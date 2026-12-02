import json
import re


def parse_verdict(text):
    return "pass" in text.lower()
