import json
import re


class ParseError(ValueError):
    pass


def parse_json_lenient(text):
    return json.loads(text)
