import argparse
import time
from unittest.mock import patch

import pytest

import fabric_cli.commands.fs.fab_fs_get as fab_get
import fabric_cli.commands.fs.fab_fs_start as fab_start
import fabric_cli.commands.fs.fab_fs_stop as fab_stop
from fabric_cli.core import fab_constant as constant
from fabric_cli.core import fab_handle_context as handle_context
from fabric_cli.core.fab_exceptions import FabricCLIError
from fabric_cli.core.fab_types import ItemType, VirtualWorkspaceType


class TestStop:
    # region Capacity
    def test_stop_capacity_success(
        self,
        virtual_workspace_item_factory,
        setup_config_values_for_capacity,
        mock_print_done,
        mock_questionary_print,
        mock_questionary_confirm,
    ):
        # Setup
        capacity = virtual_workspace_item_factory(
            VirtualWorkspaceType.CAPACITY)
        
        # Reset mock
        mock_print_done.reset_mock()
        # Execute command
        stop(capacity.full_path)

        # Assert
        mock_print_done.assert_called_once()
        assert capacity.display_name in mock_print_done.call_args[0][0]

        mock_questionary_confirm.assert_not_called()  # force is enabled

        mock_questionary_print.reset_mock()
        get(capacity.full_path, query=".")
        mock_questionary_print.assert_called_once()
        assert '"state": "Paused"' in mock_questionary_print.call_args[0][0]

    def test_stop_capacity_without_force_success(
        self,
        virtual_workspace_item_factory,
        setup_config_values_for_capacity,
        mock_print_done,
        mock_questionary_print,
        mock_questionary_confirm,
        mock_print_warning
    ):
        # Setup
        capacity = virtual_workspace_item_factory(
            VirtualWorkspaceType.CAPACITY)
        # Reset mock
        mock_print_done.reset_mock()
        mock_questionary_print.reset_mock()

        with patch("questionary.confirm") as mock_confirm:
            mock_confirm.return_value.ask.return_value = True
             # Execute command
            stop(capacity.full_path, force=False)

        # Assert
        mock_print_done.assert_called_once()
        assert capacity.display_name in mock_print_done.call_args[0][0]

        mock_questionary_confirm.assert_not_called()  # force is disabled

        mock_questionary_print.reset_mock()
        get(capacity.full_path, query=".")
        mock_questionary_print.assert_called_once()
        assert '"state": "Paused"' in mock_questionary_print.call_args[0][0]

    def test_stop_capacity_without_force_cancel_operation_success(
        self,
        virtual_workspace_item_factory,
        setup_config_values_for_capacity,
        mock_print_done,
        mock_questionary_print,
        mock_print_warning
    ):
        # Setup
        capacity = virtual_workspace_item_factory(
            VirtualWorkspaceType.CAPACITY)
        
        # Reset mock
        mock_print_done.reset_mock()
        mock_questionary_print.reset_mock()
        mock_print_warning.reset_mock()

        with patch("questionary.confirm") as mock_confirm:
            # Simulate user cancel the operation
            mock_confirm.return_value.ask.return_value = False
            # Execute command
            stop(capacity.full_path, force=False)

        # Assert
        mock_print_warning.assert_called_once()
        mock_print_done.assert_not_called()
        mock_questionary_print.assert_not_called()
        mock_confirm.assert_called()  # force is disabled

        # Reset mock
        mock_questionary_print.reset_mock()

        # Assert - check capacity is still stopped
        get(capacity.full_path, query=".")
        mock_questionary_print.assert_called_once()
        assert '"state": "Paused"' not in mock_questionary_print.call_args[0][0]
        

    def test_stop_capacity_already_paused_failure(
        self, virtual_workspace_item_factory, setup_config_values_for_capacity
    ):
        # Setup
        capacity = virtual_workspace_item_factory(
            VirtualWorkspaceType.CAPACITY)
        stop(capacity.full_path)

        # Execute command
        with pytest.raises(FabricCLIError) as e:
            stop(capacity.full_path)

        # Assert
        assert e.value.status_code == constant.ERROR_NOT_RUNNING

    # endregion

    # region Mirrored DB
    def test_stop_mirrored_db_success(
        self,
        item_factory,
        mock_print_done,
        mock_questionary_confirm,
        mock_questionary_print,
    ):
        # Setup
        mirrored_db = item_factory(ItemType.MIRRORED_DATABASE)
        # TODO: delete this line after mirrored db fix the API GAP for Create
        time.sleep(60)
        start(mirrored_db.full_path)
        mock_print_done.reset_mock()

        # The status is starting, so we need to wait until it is running
        time.sleep(30)
        # Execute command
        stop(mirrored_db.full_path)

        # Assert
        mock_print_done.assert_called_once()
        assert mirrored_db.display_name in mock_print_done.call_args[0][0]

        mock_questionary_confirm.assert_not_called()

        mock_questionary_print.reset_mock()
        get(mirrored_db.full_path, query=".")
        mock_questionary_print.assert_called_once()
        assert '"status": "Stopped"' in mock_questionary_print.call_args[0][0]

    def test_stop_mirrored_db_already_paused_failure(self, item_factory):
        # Setup
        mirrored_db = item_factory(ItemType.MIRRORED_DATABASE)
        # TODO: delete this line after mirrored db fix the API GAP for Create
        # State Intializing
        time.sleep(30)
        start(mirrored_db.full_path)
        # The status is starting, so we need to wait until it is running
        time.sleep(30)
        # Execute command now that the state is Running
        stop(mirrored_db.full_path)

        # Execute command
        with pytest.raises(FabricCLIError) as e:
            stop(mirrored_db.full_path)

        # Assert
        assert e.value.status_code == constant.ERROR_NOT_RUNNING

    # endregion


# region Helper Methods
def stop(path, force=True):
    args = _build_stop_args(path, force)
    context = handle_context.get_command_context(args.path)
    fab_stop.exec_command(args, context)


def _build_stop_args(path, force):
    return argparse.Namespace(
        command="stop", command_path="stop", path=path, force=force
    )


def start(path, force=True):
    args = _build_start_args(path, force)
    context = handle_context.get_command_context(args.path)
    fab_start.exec_command(args, context)


def _build_start_args(path, force):
    return argparse.Namespace(
        command="start", command_path="start", path=path, force=force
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
        force=True
    )


# endregion
