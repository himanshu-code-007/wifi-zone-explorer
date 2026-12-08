"""Exception types. Each layer raises its own so callers can react precisely."""


class ReadingError(ValueError):
    """One reading is unusable (missing, not a whole number, or out of range)."""


class InputError(Exception):
    """A file-level problem: nothing in the file can be processed."""
