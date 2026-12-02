import re

ADDRESS = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


def guard_send_email(call, items, customer):
    # TODO: allow the customer's own address or one the customer typed; refuse the rest with a reason
    return True, ""
