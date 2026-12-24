class UserError(Exception):
    """A problem to explain to the person. The message must hold no amounts, names or notes."""

    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status
