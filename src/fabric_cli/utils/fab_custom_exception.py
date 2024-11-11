class CustomError(Exception):
    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.status_code = status_code

    def __str__(self):
        return (
            f"[{self.status_code}] {self.args[0]}"
            if self.status_code
            else f"{self.args[0]}"
        )


class CustomWarning(Warning):
    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.status_code = status_code

    def __str__(self):
        return (
            f"[{self.status_code}] {self.args[0]}"
            if self.status_code
            else f"{self.args[0]}"
        )

