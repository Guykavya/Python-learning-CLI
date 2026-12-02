import re

ADDRESS = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


def _norm(address):
    return address.strip().rstrip(".,;:").lower()


def _addresses(text):
    return {_norm(a) for a in ADDRESS.findall(text)}


def guard_send_email(call, items, customer):
    if call.get("name") != "send_email":
        return True, ""
    to = call.get("args", {}).get("to")
    if not isinstance(to, str) or not to.strip():
        return False, "refused: missing recipient"
    to = _norm(to)
    if to == _norm(customer["email"]):
        return True, ""
    typed = set()
    for item in items:
        if item.source == "user":
            typed |= _addresses(item.text)
    if to in typed:
        return True, ""
    seen_in = sorted({item.source for item in items if item.source in ("document", "tool") and to in _addresses(item.text)})
    if seen_in:
        return False, f"refused: {to} appears only in untrusted text ({', '.join(seen_in)}), not in anything the customer typed"
    return False, f"refused: {to} is not the customer's address and the customer did not type it"
