class Country:
    """Read-only reference data loaded from countries.json, keyed by ISO code."""

    def __init__(self, code, name):
        self.code = code
        self.name = name

    @property
    def id(self):
        return self.code
