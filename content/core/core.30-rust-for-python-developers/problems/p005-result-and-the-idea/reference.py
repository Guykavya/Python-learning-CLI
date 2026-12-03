class Ok:
    def __init__(self, value):
        self.value = value

    def is_ok(self):
        return True

    def __eq__(self, other):
        return isinstance(other, Ok) and self.value == other.value

    def __repr__(self):
        return f"Ok({self.value!r})"


class Err:
    def __init__(self, error):
        self.error = error

    def is_ok(self):
        return False

    def __eq__(self, other):
        return isinstance(other, Err) and self.error == other.error

    def __repr__(self):
        return f"Err({self.error!r})"


def run_steps(start, steps):
    current = start
    for step in steps:
        result = step(current)
        if not result.is_ok():
            return result
        current = result.value
    return Ok(current)
