from argparse import Namespace
from json import JSONDecodeError

import pytest

from fabric_cli.core import fab_constant
from fabric_cli.core.fab_exceptions import FabricCLIError
from fabric_cli.utils import fab_ui as ui


def test_get_common_style():
    from questionary import Style
    
    # Test that the function returns a Style object
    style = ui.get_common_style()
    assert style is not None
    
def test_print():
    ui.print("text")
    ui.print("")
    with pytest.raises(AttributeError):
        ui.print(None)


def test_print_fabric():
    ui.print_fabric("text")
    ui.print_fabric("")
    with pytest.raises(AttributeError):
        ui.print_fabric(None)


def test_print_grey():
    ui.print_grey("text")
    ui.print_grey("")
    with pytest.raises(AttributeError):
        ui.print_grey(None)


def test_print_done():
    # Test that malformed HTML is escaped
    ui.print_done("<script>alert('test')")
    ui.print_done("text")
    ui.print_done("")
    with pytest.raises(AttributeError):
        ui.print_done(None)


def test_print_warning():
    # Test that malformed HTML is escaped
    ui.print_warning("<script>alert('test')")
    ui.print_warning("text")
    ui.print_warning("")
    with pytest.raises(AttributeError):
        ui.print_warning(None)

    ui.print_warning("<script>alert('test')", command="command")
    ui.print_warning("text", command="command")
    ui.print_warning("", command="command")
    with pytest.raises(AttributeError):
        ui.print_warning(None, command="command")


def test_print_error():
    # Test that malformed HTML is escaped
    ui.print_error("<script>alert('test')")
    ui.print_error("text")
    ui.print_error("")
    with pytest.raises(AttributeError):
        ui.print_error(None)

    ui.print_error("<script>alert('test')", command="command")
    ui.print_error("text", command="command")
    ui.print_error("", command="command")
    with pytest.raises(AttributeError):
        ui.print_error(None, command="command")

    custom_error = FabricCLIError("error", fab_constant.ERROR_ALREADY_EXISTS)
    ui.print_error(custom_error)
    ui.print_error(custom_error, command="command")


def test_print_info():
    # Test that malformed HTML is escaped
    ui.print_info("<script>alert('test')")
    ui.print_info("text")
    ui.print_info("")
    with pytest.raises(AttributeError):
        ui.print_info(None)

    ui.print_info("<script>alert('test')", command="command")
    ui.print_info("text", command="command")
    ui.print_info("", command="command")
    with pytest.raises(AttributeError):
        ui.print_info(None, command="command")


def test_print_progress():
    ui.print_progress("text")
    ui.print_progress("text", progress=10)
    ui.print_progress("")
    ui.print_progress(None)


def test_display_help():
    commands = {
        "Commands": {
            "load": "Load data into a table in the lakehouse.",
            "optimize": "Optimize a Delta table.",
            "schema": "Display the schema of a Delta table.",
            "vacuum": "Vacuum a Delta table by removing old files.",
        },
    }

    ui.display_help(commands)
    ui.display_help(commands, custom_header=fab_constant.COMMAND_TABLES_DESCRIPTION)
    ui.display_help([])
    ui.display_help(None)


def test_print_api_response():
    _payload = Namespace()
    _payload.status_code = 200
    _payload.text = '{"key": "value"}'
    _payload.headers = {"header": "value"}

    ui.print_api_response(_payload)

    _payload_str = "guid"
    ui.print_api_response(_payload_str)


def test_print_entries_unix_style():
    entries = [{"row": 1, "name": "test"}, {"row": 2, "name": "test_2"}]
    fields = ["row", "name"]

    ui.print_entries_unix_style(entries, fields, header=True)
    ui.print_entries_unix_style(entries, fields, header=False)

    fields = ["row", "name", "test"]
    ui.print_entries_unix_style(entries, fields, header=True)
    ui.print_entries_unix_style(entries, fields, header=False)

    fields = ["row"]
    ui.print_entries_unix_style(entries, fields, header=True)
    ui.print_entries_unix_style(entries, fields, header=False)

    fields = []
    ui.print_entries_unix_style(entries, fields, header=True)
    ui.print_entries_unix_style(entries, fields, header=False)

    fields = ["row", "name"]
    entries = []
    ui.print_entries_unix_style(entries, fields, header=True)
    ui.print_entries_unix_style(entries, fields, header=False)


def test_print_version():
    ui.print_version()
    ui.print_version(None)
    # Just verify it doesn't crash - output verification would require mocking
