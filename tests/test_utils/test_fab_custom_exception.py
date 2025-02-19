from fabric_cli.utils.fab_custom_exception import CustomError

def test_custom_error_message():
    error = CustomError("An error occurred.")
    assert error.message == "An error occurred"

def test_custom_error_message_without_period():
    error = CustomError("An error occurred")
    assert error.message == "An error occurred"

def test_custom_error_formatted_message_with_status_code():
    error = CustomError("An error occurred.", status_code=404)
    assert error.formatted_message() == "[404] An error occurred"