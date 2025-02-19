import builtins
import html
import json
import platform
import unicodedata

import questionary
from prompt_toolkit import HTML, print_formatted_text
from questionary import Style

from fabric_cli.core import fab_constant, fab_state_config
from fabric_cli.utils.fab_custom_exception import CustomError

custom_style = Style(
    [
        ("qmark", "fg:#49C5B1"),
        ("question", ""),
        ("answer", "fg:#6c6c6c"),
        ("pointer", "fg:#49C5B1"),  # add bold
        ("highlighted", "fg:#49C5B1"),
        ("selected", "fg:#49C5B1"),  # 5f819d
        ("separator", "fg:#6c6c6c"),
        ("instruction", "fg:#49C5B1"),  # ff9d00
        ("text", ""),
        ("disabled", "fg:#858585 italic"),
    ]
)


def prompt_ask(text="Question"):
    return questionary.text(text, style=custom_style).ask()


def prompt_password(text="password"):
    return questionary.password(text, style=custom_style).ask()


def prompt_confirm(text="Are you sure?"):
    return questionary.confirm(text, style=custom_style).ask()


def prompt_select_items(question, choices):
    """Prompt the user to select multiple items from a checkbox."""
    selected_items = questionary.checkbox(
        question, choices=choices, pointer=">", style=custom_style
    ).ask()

    return selected_items


def prompt_select_item(question, choices):
    """Prompt the user to select a single item from a list of choices."""
    selected_item = questionary.select(
        question, choices=choices, pointer=">", style=custom_style
    ).ask()

    return selected_item


def safe_print(text, style=None):
    """Wrapper for questionary.print() with a fallback to built-in print()."""
    try:
        if style:
            questionary.print(text, style=style)
        else:
            questionary.print(text)
    except (RuntimeError, AttributeError, Exception) as e:
        # Fallback print due to https://github.com/prompt-toolkit/python-prompt-toolkit/issues/406
        builtins.print(text)
        if isinstance(e, AttributeError):  # Only re-raise AttributeError (pytest)
            raise


def print(text):
    safe_print(text)


def print_fabric(text):
    safe_print(text, style="fg:#49C5B1")


def print_grey(text):
    safe_print(text, style="fg:grey")


def print_done(text):
    # Escape the text to avoid HTML injection and parsing issues
    escaped_text = html.escape(text)
    print_formatted_text(HTML(f"<ansigreen>*</ansigreen> {escaped_text}"))


def print_warning(text, command=None):
    # Escape the text to avoid HTML injection and parsing issues
    text = text.rstrip(".")
    escaped_text = html.escape(text)
    print_formatted_text(
        HTML(f"<ansiyellow>!</ansiyellow> {command}: {escaped_text}")
        if command
        else HTML(f"<ansiyellow>!</ansiyellow> {escaped_text}")
    )


def print_error(text_or_exception, command=None):
    escaped_text = ""
    if isinstance(text_or_exception, CustomError):
        debug = fab_state_config.get_config(fab_constant.FAB_DEBUG_ENABLED) == "true"
        escaped_text = text_or_exception.formatted_message(debug)
    else:
        # Escape the text to avoid HTML injection and parsing issues
        text_or_exception = text_or_exception.rstrip(".")
        escaped_text = html.escape(text_or_exception)

    print_formatted_text(
        HTML(f"<ansired>x</ansired> {command}: {escaped_text}")
        if command
        else HTML(f"<ansired>x</ansired> {escaped_text}")
    )


def print_info(text, command=None):
    # Escape the text to avoid HTML injection and parsing issues
    escaped_text = html.escape(text.rstrip("."))
    if command:
        print_formatted_text(HTML(f"<ansiblue>*</ansiblue> {command}: {escaped_text}"))
    else:
        print_formatted_text(HTML(f"<ansiblue>*</ansiblue> {escaped_text}"))


def print_progress(text, progress=None):
    if progress:
        print_grey(f"∟ {text}: {progress}%")
    else:
        print_grey(f"∟ {text}")


def display_help(commands, custom_header=None):
    """Display all available commands organized by category with descriptions."""
    if not commands or len(commands) == 0:
        print("No commands available.")
        return
    if custom_header:
        print(f"{custom_header} \n")
    else:
        print("Work seamlessly with Fabric from the command line.\n")
        print("Usage: fab auth | -c '<command> <subcommand> [flags]'\n")

    max_command_length = max(
        len(cmd) for cmd_dict in commands.values() for cmd in cmd_dict
    )

    for category, cmd_dict in commands.items():
        print(f"{category}:")
        for command, description in cmd_dict.items():
            padded_command = f"{command:<{max_command_length}}"
            print(f"  {padded_command}: {description}")
        print("")


def print_api_response(response, headers=False):
    """Prints the API response in a readable format."""
    print_grey(f"Status code: {response.status_code}")
    if headers:
        print_grey("Headers:")
        pretty_headers = json.dumps(dict(response.headers), indent=2)
        print_grey(pretty_headers)
    if response.text.strip():  # Ensure it's not empty or just whitespace
        data = json.loads(response.text)
        pretty_json = json.dumps(data, indent=2)
        print_grey("Response:")
        print_grey(pretty_json)
    else:
        print_grey("Response: (Empty)")


def format_unix_style_field(fields, widths):
    """Formats a single field based on the specified width in Unix-like style."""
    formatted = ""
    # Dynamically format based on the fields provided
    for i, field in enumerate(fields):
        # Adjust spacing for better alignment
        formatted += f"{field:<{widths[i]}} "

    return formatted.strip()


def format_unix_style_entry(entry, fields, widths):
    """Formats a single entry based on the specified fields in Unix-like style."""
    formatted = ""
    # Dynamically format based on the fields provided
    for i, field in enumerate(fields):
        value = str(entry.get(field, ""))
        # Adjust spacing for better alignment
        length = len(value)
        visual_length = _get_visual_length(value)
        if visual_length > length:
            formatted += f"{value:<{widths[i] - (visual_length - length) + 2 }} "
        else:
            formatted += f"{value:<{widths[i]}} "

    return formatted.strip()


def get_visual_length(entry, field):
    return _get_visual_length(str(entry.get(field, "")))


def _get_visual_length(string):
    length = 0
    for char in string:
        # Check if the character is wide or normal
        if unicodedata.east_asian_width(char) in [
            "F",
            "W",
        ]:  # Fullwidth or Wide characters
            length += 2
        else:
            length += 1
    return length


def print_entries_unix_style(entries, fields, header=False):
    """Prints a list of entries in Unix-like format based on specified fields."""
    if isinstance(entries, dict):
        _entries = [entries]
    elif isinstance(entries, list):
        if len(entries) == 0:
            # Putting an empty dictionary to avoid errors and print a blank line instead
            # This way in case of headers, the header will be printed
            _entries = [{}]
        else:
            _entries = entries
    else:
        raise CustomError("Invalid entries format provided.")

    if header:
        widths = [
            max(len(field), max(get_visual_length(entry, field) for entry in _entries))
            for field in fields
        ]

    else:
        widths = [
            max(len(str(entry.get(field, ""))) for entry in _entries)
            for field in fields
        ]
    # Add extra space for better alignment
    # Adjust this value for more space if needed
    widths = [w + 2 for w in widths]
    if header:
        print_grey(format_unix_style_field(fields, widths))
        # Print a separator line, offset of 1 for each field
        print_grey("-" * (sum(widths) + len(widths)))

    for entry in _entries:
        print_grey(format_unix_style_entry(entry, fields, widths))


def get_os_specific_command(command):
    if platform.system() == "Windows":
        return fab_constant.OS_COMMANDS.get(command, {}).get("windows", command)
    else:
        return fab_constant.OS_COMMANDS.get(command, {}).get("unix", command)
