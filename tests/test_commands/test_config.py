import argparse
from unittest.mock import patch

import pytest

import fabric_cli.commands.config.fab_config_clear_cache as fab_config_clear_cache
import fabric_cli.commands.config.fab_config_get as fab_config_get
import fabric_cli.commands.config.fab_config_ls as fab_config_ls
import fabric_cli.commands.config.fab_config_set as fab_config_set
import fabric_cli.core.fab_constant as constant
from fabric_cli.errors import ErrorMessages
from fabric_cli.core.fab_exceptions import FabricCLIError
from tests.test_commands.data.static_test_data import get_static_data


class TestConfig:
    # region config SET
    def test_config_set_success(self, mock_print_done):
        # Execute command
        config_set(constant.FAB_MODE, constant.FAB_MODE_INTERACTIVE)

        # Extract the arguments passed to the mock
        call_args, _ = mock_print_done.call_args

        # Assert
        mock_print_done.assert_called_once()
        assert constant.FAB_MODE in call_args[0].lower()
        assert constant.FAB_MODE_INTERACTIVE in call_args[0]

    def test_config_set_default_capacity_success(self, mock_print_done):
        # Execute command
        config_set(constant.FAB_DEFAULT_CAPACITY, get_static_data().capacity.name)

        # Extract the arguments passed to the mock
        call_args, _ = mock_print_done.call_args

        # Assert
        mock_print_done.assert_called_once()
        assert constant.FAB_DEFAULT_CAPACITY in call_args[0].lower()
        assert get_static_data().capacity.name in call_args[0]

    def test_config_set_default_capacity_invalid_capacity_failure(
        self, mock_print_done
    ):
        capacityName = get_static_data().capacity.name + "?"
        expectedMessage = ErrorMessages.Config.invalid_capacity(capacityName)

        # Execute command
        with pytest.raises(FabricCLIError) as excinfo:
            config_set(
                constant.FAB_DEFAULT_CAPACITY, capacityName
            )

        # Assert
        mock_print_done.assert_not_called()
        assert excinfo.value.message == expectedMessage
        assert excinfo.value.status_code == constant.ERROR_INVALID_INPUT

    def test_config_set_unknown_key_failure(self, mock_print_done):
        # Setup 
        key = constant.FAB_MODE + "?"
        expectedMessage = ErrorMessages.Config.unknown_configuration_key(key)

        # Execute command
        with pytest.raises(FabricCLIError) as excinfo:
            config_set(key, constant.FAB_MODE_INTERACTIVE)

        # Assert
        mock_print_done.assert_not_called()
        assert excinfo.value.message == expectedMessage
        assert excinfo.value.status_code == constant.ERROR_INVALID_INPUT

    def test_config_set_invalid_value_failure(self, mock_print_done):
        # Execute command
        with pytest.raises(FabricCLIError) as excinfo:
            config_set(constant.FAB_MODE, constant.FAB_MODE_INTERACTIVE + "?")

        # Assert
        mock_print_done.assert_not_called()
        assert excinfo.value.status_code == constant.ERROR_INVALID_INPUT

    def test_config_set_invalid_path_failure(self, mock_print_done):
        # Setup 
        invalidPath = "Invalid path"
        expectedMessage = ErrorMessages.Common.file_or_directory_not_exists()

        # Execute command
        with pytest.raises(FabricCLIError) as excinfo:
            config_set(constant.FAB_LOCAL_DEFINITION_LABELS, invalidPath)

        # Assert
        mock_print_done.assert_not_called()
        assert excinfo.value.message == expectedMessage
        assert excinfo.value.status_code == constant.ERROR_INVALID_PATH

    # endregion

    # region config GET
    def test_config_get_success(self, mock_questionary_print):
        # Setup
        value = "myresourcegroup"
        config_set(constant.FAB_DEFAULT_AZ_RESOURCE_GROUP, value)

        # Execute command
        config_get(constant.FAB_DEFAULT_AZ_RESOURCE_GROUP)

        # Extract the arguments passed to the mock
        call_args, _ = mock_questionary_print.call_args

        # Assert
        # question.print is called twice. once in the setup in config_set and once in config_get
        mock_questionary_print.assert_called()
        assert any(value in call.args[0] for call in mock_questionary_print.mock_calls)

    def test_config_get_unknown_key_failure(self, mock_questionary_print):
        # Setup 
        key = constant.FAB_DEFAULT_AZ_RESOURCE_GROUP + "?"
        expectedMessage = ErrorMessages.Config.unknown_configuration_key(key)

        # Execute command
        with pytest.raises(FabricCLIError) as excinfo:
            config_get(key)

        # Assert
        mock_questionary_print.assert_not_called()
        assert excinfo.value.message == expectedMessage
        assert excinfo.value.status_code == constant.ERROR_INVALID_INPUT

    # endregion

    # region config LS
    def test_config_ls_success(self, mock_questionary_print):
        # Execute command
        config_ls()

        # Assert
        for key in constant.CONFIG_KEYS:
            assert any(
                key in call.args[0] for call in mock_questionary_print.mock_calls
            )

    # endregion

    # region config CLEAR-CACHE
    def test_config_clear_cache_success(self, mock_print_done):
        # Execute command
        with patch("fabric_cli.utils.fab_mem_store.clear_caches") as mock_clear_caches:
            config_clear_cache()

            # Assert
            mock_clear_caches.assert_called_once()
            mock_print_done.assert_called_once()

    # endregion


# region Helper Methods
def config_get(key):
    args = _build_config_get_args(key)
    fab_config_get.exec_command(args)


def _build_config_get_args(key):
    return argparse.Namespace(
        command="config", config_command="get", command_path="config get", key=key
    )


def config_ls():
    args = _build_config_ls_args()
    fab_config_ls.exec_command(args)


def _build_config_ls_args():
    return argparse.Namespace(
        command="config", config_command="ls", command_path="config ls"
    )


def config_set(key, value):
    args = _build_config_set_args(key, value)
    fab_config_set.exec_command(args)


def _build_config_set_args(key, value):
    return argparse.Namespace(
        command="config",
        config_command="set",
        command_path="config set",
        key=key,
        value=value,
    )


def config_clear_cache():
    args = _build_config_clear_cache_args()
    fab_config_clear_cache.exec_command(args)


def _build_config_clear_cache_args():
    return argparse.Namespace(
        command="config",
        config_command="clear-cache",
        command_path="config clear-cache",
    )


# endregion
