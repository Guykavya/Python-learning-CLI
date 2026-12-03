class Ok:
    def __init__(self, value):
        self.value = value

    # TODO: is_ok, __eq__, __repr__


class Err:
    def __init__(self, error):
        self.error = error

    # TODO: is_ok, __eq__, __repr__


def run_steps(start, steps):
    """Run steps in order; stop at the first Err (return it); else return Ok(final value)."""
    # TODO
    return None
