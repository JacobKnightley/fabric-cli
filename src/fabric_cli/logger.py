import logging

from fabric_cli.utils import fab_ui as ui


def log_error(message, command=None):
    """Print an error message."""
    # logging.error(formatted_message)
    ui.print_error(message, command)


def log_warning(message, command=None):
    """Print a warning message."""
    # logging.warning(formatted_message)
    ui.print_warning(message, command)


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