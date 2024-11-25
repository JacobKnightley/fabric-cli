import pytest
import os
import pickle

from fabric_cli.core import fab_commands


def test_get_all_supported_commands():
    # This test is to check if the function returns the list of all members of the Command Enum except CLEAR and API and CONFIG
    expected_output = list(fab_commands.Command)
    expected_output.remove(fab_commands.Command.CLEAR)
    expected_output.remove(fab_commands.Command.API)
    expected_output.remove(fab_commands.Command.CONFIG_CLEAR_CACHE)
    expected_output.remove(fab_commands.Command.CONFIG_GET)
    expected_output.remove(fab_commands.Command.CONFIG_LS)
    expected_output.remove(fab_commands.Command.CONFIG_SET)
    assert fab_commands.get_all_supported_commands() == expected_output
