class Some:
    def __init__(self, value):
        self.value = value

    def map(self, f):
        return Some(f(self.value))

    def and_then(self, f):
        return f(self.value)

    def unwrap_or(self, default):
        return self.value

    def unwrap(self):
        return self.value

    def is_some(self):
        return True

    def __eq__(self, other):
        return isinstance(other, Some) and self.value == other.value

    def __repr__(self):
        return f"Some({self.value!r})"


class Nothing:
    def map(self, f):
        return Nothing()

    def and_then(self, f):
        return Nothing()

    def unwrap_or(self, default):
        return default

    def unwrap(self):
        raise ValueError("called unwrap on Nothing")

    def is_some(self):
        return False

    def __eq__(self, other):
        return isinstance(other, Nothing)

    def __repr__(self):
        return "Nothing()"
