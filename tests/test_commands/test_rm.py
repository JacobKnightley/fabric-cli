import argparse
import os
from unittest.mock import patch
import pytest
from fabric_cli.core.fab_types import ItemType
import fabric_cli.fs.fab_fs_rm as fab_rm
import fabric_cli.fs.fab_fs_mkdir as fab_mkdir
import fabric_cli.fs.fab_fs_get as fab_get
from fabric_cli.core import fab_constant as constant
import fabric_cli.core.fab_state_config as state_config
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError
from tests.test_commands.data.models import EntityMetadata
from tests.test_commands.data.static_test_data import get_static_data
from tests.test_commands.processors import generate_random_string


class TestRM:
    # region ITEM
    def test_rm_item_success(
        self,
        workspace,
        mock_questionary_print,
        mock_print_warning,
        mock_print_done,
        vcr_instance,
        cassette_name,
    ):
        # Setup
        notebook_display_name = generate_random_string(vcr_instance, cassette_name)
        notebook_full_path = os.path.join(
            workspace.full_path, f"{notebook_display_name}.{ItemType.NOTEBOOK}"
        )
        notebook = EntityMetadata(notebook_display_name, notebook_full_path)
        mkdir(notebook.full_path)
        mock_print_done.reset_mock()

        # Execute command
        rm(notebook.full_path)

        # Assert
        mock_print_warning.assert_called()
        mock_questionary_print.assert_called()
        mock_print_done.assert_called_once()
        _assert_strings_in_mock_calls(
            [notebook.display_name], True, mock_questionary_print.mock_calls
        )
        _assert_strings_in_mock_calls(
            [notebook.display_name], True, mock_print_done.mock_calls
        )

        _assert_not_found(notebook.full_path)

    # endregion

    # region WORKSPACE
    def test_rm_workspace_force_success(
        self,
        mock_questionary_print,
        mock_print_warning,
        mock_print_done,
        vcr_instance,
        cassette_name,
    ):
        # Setup
        # Create workspace
        workspace_display_name = generate_random_string(vcr_instance, cassette_name)
        workspace_full_path = f"/{workspace_display_name}.Workspace"
        workspace = EntityMetadata(workspace_display_name, workspace_full_path)
        mkdir(
            workspace_full_path,
            params=[f"capacityName={get_static_data().capacity.name}"],
        )

        # Create notebook
        notebook_display_name = generate_random_string(vcr_instance, cassette_name)
        notebook_full_path = os.path.join(
            workspace.full_path, f"{notebook_display_name}.{ItemType.NOTEBOOK}"
        )
        notebook = EntityMetadata(notebook_display_name, notebook_full_path)
        mkdir(notebook.full_path)

        mock_questionary_print.reset_mock()
        mock_print_done.reset_mock()

        # Execute command
        rm(workspace.full_path)

        # Assert
        mock_print_warning.assert_called()
        mock_questionary_print.assert_called()
        mock_print_done.assert_called_once()
        _assert_strings_in_mock_calls(
            ["This will delete 1 underlying items"],
            True,
            mock_questionary_print.mock_calls,
        )
        _assert_strings_in_mock_calls(
            [workspace.display_name], True, mock_questionary_print.mock_calls
        )
        _assert_strings_in_mock_calls(
            [workspace.display_name], True, mock_print_done.mock_calls
        )

        _assert_not_found(workspace.full_path)
        _assert_not_found(notebook.full_path)

    def test_rm_workspace_without_force_success(
        self,
        workspace,
        item_factory,
        mock_questionary_print,
        mock_print_done,
        vcr_instance,
        cassette_name,
    ):
        # Setup
        notebook_display_name = generate_random_string(vcr_instance, cassette_name)
        notebook_full_path = os.path.join(
            workspace.full_path, f"{notebook_display_name}.{ItemType.NOTEBOOK}"
        )
        notebook = EntityMetadata(notebook_display_name, notebook_full_path)
        mkdir(notebook.full_path)

        lakehouse_display_name = generate_random_string(vcr_instance, cassette_name)
        lakehouse_full_path = os.path.join(
            workspace.full_path, f"{lakehouse_display_name}.{ItemType.LAKEHOUSE}"
        )
        lakehouse = EntityMetadata(lakehouse_display_name, lakehouse_full_path)
        mkdir(lakehouse.full_path)

        mock_print_done.reset_mock()

        with patch("questionary.checkbox") as mock_checkbox, patch(
            "questionary.confirm"
        ) as mock_confirm:

            mock_checkbox.return_value.ask.return_value = [
                notebook.display_name + ".Notebook"
            ]
            mock_confirm.return_value.ask.return_value = True

            # Execute command
            rm(workspace.full_path, force=False)

            # Assert
            mock_questionary_print.assert_called()
            mock_print_done.assert_called()
            _assert_strings_in_mock_calls(
                ["1 items deleted successfully"], True, mock_print_done.mock_calls
            )
            _assert_strings_in_mock_calls(
                [notebook.display_name], True, mock_print_done.mock_calls
            )
            _assert_strings_in_mock_calls(
                [lakehouse.display_name], False, mock_questionary_print.mock_calls
            )

            _assert_not_found(notebook.full_path)
            _assert_found(lakehouse.full_path)

    # endregion

    # region OneLake
    def test_rm_onelake_success(
        self, item_factory, mock_questionary_print, mock_print_warning, mock_print_done
    ):
        # Setup
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        onelake = EntityMetadata(
            "new_table", os.path.join(lakehouse.full_path, "Files", "new_table")
        )
        mkdir(onelake.full_path)
        mock_questionary_print.reset_mock()
        mock_print_done.reset_mock()

        # Execute command
        rm(onelake.full_path)

        # Assert
        mock_print_warning.assert_called()
        mock_questionary_print.assert_called()
        mock_print_done.assert_called_once()
        _assert_strings_in_mock_calls(
            [onelake.full_path], True, mock_questionary_print.mock_calls
        )
        _assert_strings_in_mock_calls(
            [onelake.full_path], True, mock_print_done.mock_calls
        )

        _assert_not_found(onelake.full_path, 404)

    # endregion

    # region SparkPool
    def test_rm_spark_pool_success(
        self,
        workspace,
        mock_questionary_print,
        mock_print_warning,
        mock_print_done,
        vcr_instance,
        cassette_name,
    ):
        # Setup
        sparkpool_display_name = generate_random_string(vcr_instance, cassette_name)
        sparkpool_full_path = os.path.join(
            workspace.full_path, ".sparkpools", sparkpool_display_name + ".SparkPool"
        )
        sparkpool = EntityMetadata(sparkpool_display_name, sparkpool_full_path)
        mkdir(sparkpool.full_path)

        mock_print_done.reset_mock()

        # Execute command
        rm(sparkpool.full_path)

        # Assert
        mock_print_warning.assert_called()
        mock_questionary_print.assert_called()
        mock_print_done.assert_called_once()
        _assert_strings_in_mock_calls(
            [sparkpool.display_name], True, mock_questionary_print.mock_calls
        )
        _assert_strings_in_mock_calls(
            [sparkpool.display_name], True, mock_print_done.mock_calls
        )

        _assert_not_found(sparkpool.full_path)

    # endregion

    # region Capacity
    def test_rm_capacity_success(
        self,
        mock_questionary_print,
        mock_print_warning,
        mock_print_done,
        setup_config_values_for_capacity,
        vcr_instance,
        cassette_name,
    ):
        # Setup
        capacity_display_name = generate_random_string(vcr_instance, cassette_name)
        capacity_full_path = os.path.join(
            ".capacities", capacity_display_name + ".Capacity"
        )
        capacity = EntityMetadata(capacity_display_name, capacity_full_path)
        mkdir(capacity.full_path)

        mock_print_done.reset_mock()

        # Execute command
        rm(capacity.full_path)

        # Assert
        mock_print_warning.assert_called()
        mock_questionary_print.assert_called()
        mock_print_done.assert_called_once()
        _assert_strings_in_mock_calls(
            [capacity.display_name], True, mock_questionary_print.mock_calls
        )
        _assert_strings_in_mock_calls(
            [capacity.display_name], True, mock_print_done.mock_calls
        )

        _assert_not_found(capacity.full_path)

    # endregion

    # region Domain
    def test_rm_domain_success(
        self,
        mock_questionary_print,
        mock_print_warning,
        mock_print_done,
        vcr_instance,
        cassette_name,
    ):
        # Setup
        domain_display_name = generate_random_string(vcr_instance, cassette_name)
        domain_full_path = os.path.join(".domains", domain_display_name + ".Domain")
        domain = EntityMetadata(domain_display_name, domain_full_path)
        mkdir(domain.full_path)

        mock_print_done.reset_mock()

        # Execute command
        rm(domain.full_path)

        # Assert
        mock_print_warning.assert_called()
        mock_questionary_print.assert_called()
        mock_print_done.assert_called_once()
        _assert_strings_in_mock_calls(
            [domain.display_name], True, mock_questionary_print.mock_calls
        )
        _assert_strings_in_mock_calls(
            [domain.display_name], True, mock_print_done.mock_calls
        )

        _assert_not_found(domain.full_path)

    # endregion


# region Helper Methods
def rm(path, force=True):
    state_config.set_config(constant.FAB_CACHE_ENABLED, "false")
    args = _build_rm_args(path, force)
    context = handle_context.get_command_context(args.path)
    fab_rm.exec_command(args, context)


def _build_rm_args(path, force):
    return argparse.Namespace(command="rm", command_path="rm", path=path, force=force)


def mkdir(path, params=["run=true"]):
    state_config.set_config(constant.FAB_CACHE_ENABLED, "false")
    args = _build_mkdir_args(path, params)
    context = handle_context.get_command_context(args.path, False)
    fab_mkdir.exec_command(args, context)


def _build_mkdir_args(path, params):
    return argparse.Namespace(
        command="mkdir", command_path="mkdir", path=path, params=params
    )


def get(path, output=None, query=None, verbose=False):
    args = _build_get_args(path, output, query, verbose)
    context = handle_context.get_command_context(args.path)
    fab_get.exec_command(args, context)


def _build_get_args(path, output=None, query=None, verbose=False):
    return argparse.Namespace(
        command="get",
        acls_command="get",
        command_path="get",
        path=path,
        output=output,
        query=[query] if query else None,
        verbose=verbose,
    )


def _assert_not_found(full_path: str, status_code=constant.ERROR_NOT_FOUND):
    with pytest.raises(CustomError) as e:
        get(full_path)

    assert e.value.status_code == status_code


def _assert_found(full_path: str):
    try:
        get(full_path)
    except CustomError as e:
        pytest.fail(f"Expected {full_path} to exist, but got error: {e}")


def _assert_strings_in_mock_calls(
    strings: list[str],
    should_exist: bool,
    mock_calls,
    require_all_in_same_args: bool = False,
):
    """
    Assert that specified strings are present or absent in the mock calls based on flags.

    Args:
        strings (list[str]): List of strings to check in the mock calls.
        should_exist (bool): If True, assert strings are in the mock calls; if False, assert they are not.
        mock_calls (list): List of mock call arguments to verify.
        require_all_in_same_args (bool): If True, checks that all strings exist together in the same `args`.

    Raises:
        AssertionError: If the assertion fails.
    """
    if require_all_in_same_args:
        # Check if all strings exist together in the same call.args[0]
        match_found = any(
            all(string in call.args[0] for string in strings) for call in mock_calls
        )
    else:
        # Check if each string exists independently across the mock calls
        match_found = all(
            any(string in call.args[0] for call in mock_calls) for string in strings
        )

    if should_exist:
        assert (
            match_found
        ), f"Expected strings {strings} to {'all be present together' if require_all_in_same_args else 'be present'} in the mock calls, but they were not found."
    else:
        assert (
            not match_found
        ), f"Expected strings {strings} to {'not all be present together' if require_all_in_same_args else 'not be present'} in the mock calls, but they were found."


# endregion
