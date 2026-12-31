"""Refusals (SPEC §1.7)."""


class Refused(Exception):
    """Something breaks a rule. `code` is the short code the specification gives for that rule, so that
    implementations and the test vectors can compare why something is refused, not only whether."""

    def __init__(self, code: str, detail: str = ""):
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code
        self.detail = detail
