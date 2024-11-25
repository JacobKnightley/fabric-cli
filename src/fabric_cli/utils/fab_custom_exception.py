import json
import html


class CustomError(Exception):
    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code

    def __str__(self):
        return (
            f"[{self.status_code}] {self.args[0]}"
            if self.status_code
            else f"{self.args[0]}"
        )

    def formatted_message(self):
        escaped_text = html.escape(self.message)

        return (
            f"[{self.status_code}] {escaped_text}"
            if self.status_code
            else f"{escaped_text}"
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


class FabricAPIError(CustomError):
    def __init__(self, response_text):

        # Parse the response text
        response = json.loads(response_text)
        message = response.get("message")
        error_code = response.get("errorCode")
        self.request_id = response.get("requestId")

        super().__init__(message, error_code)

    def formatted_message(self):
        base_message = super().formatted_message()

        return f"{base_message}\n<grey>Request Id: {self.request_id}</grey>"
