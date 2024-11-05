import logging

from fabric_cli.utils import fab_ui as ui


def log_error(message, status_code=None):
    """Print an error message."""
    formatted_message = f"[error] {message}" if status_code else message
    # logging.error(formatted_message)
    ui.print_error(formatted_message)


def log_warning(message):
    """Print a warning message."""
    formatted_message = f"[warning] {message}"
    # logging.warning(formatted_message)
    ui.print_warning(formatted_message)


def log_debug(message):
    """Print a debug message."""
    formatted_message = f"[debug] {message}"
    # logging.debug(formatted_message)
    # ui.print_info(formatted_message)


def log_info(message):
    """Print an info message."""
    formatted_message = f"[info] {message}"
    # logging.info(formatted_message)
    ui.print_info(formatted_message)
