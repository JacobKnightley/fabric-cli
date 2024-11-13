import logging

from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils.fab_custom_exception import CustomError


def log_error(message_or_exception, command=None):
    """Print an error message."""
    ui.print_error(message_or_exception, command)

def log_warning(message, command=None):
    """Print a warning message."""
    ui.print_warning(message, command)


def log_debug(message):
    """Print a debug message."""
    formatted_message = f"[debug] {message}"


def log_info(message):
    """Print an info message."""
    formatted_message = f"[info] {message}"
    ui.print_info(formatted_message)