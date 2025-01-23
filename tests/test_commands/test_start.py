import argparse

import pytest

import fabric_cli.fs.fab_fs_get as fab_get
import fabric_cli.fs.fab_fs_start as fab_start
import fabric_cli.fs.fab_fs_stop as fab_stop
from fabric_cli.core import fab_constant as constant
from fabric_cli.core.fab_types import VirtualWorkspaceType
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError


class TestStart:
    # region Capacity
    def test_start_capacity_success(
        self,
        virtual_workspace_item_factory,
        setup_config_values_for_capacity,
        mock_print_done,
        mock_questionary_print,
        mock_questionary_confirm,
    ):
        # Setup
        capacity = virtual_workspace_item_factory(VirtualWorkspaceType.CAPACITY)
        stop(capacity.full_path)
        mock_print_done.reset_mock()

        # Execute command
        start(capacity.full_path)

        # Assert
        mock_print_done.assert_called_once()
        assert capacity.display_name in mock_print_done.call_args[0][0]

        mock_questionary_confirm.assert_not_called()  # force is enabled

        mock_questionary_print.reset_mock()
        get(capacity.full_path, query=".")
        mock_questionary_print.assert_called_once()
        assert '"state": "Active"' in mock_questionary_print.call_args[0][0]

    def test_start_capacity_already_active_failure(
        self, virtual_workspace_item_factory, setup_config_values_for_capacity
    ):
        # Setup
        capacity = virtual_workspace_item_factory(VirtualWorkspaceType.CAPACITY)

        # Execute command
        with pytest.raises(CustomError) as e:
            start(capacity.full_path)

        # Assert
        assert e.value.status_code == constant.ERROR_ALREADY_RUNNING

    # endregion

    # MIG Aitor
    # region Mirrored DB
    # def test_start_mirrored_db_success(
    #     self, item_factory, mock_print_done, mock_questionary_confirm
    # ):
    #     # Setup
    #     mirrored_db = item_factory(ItemType.MIRRORED_DATABASE)
    #     mock_print_done.reset_mock()

    #     # Execute command
    #     # TODO: delete this line after mirrored db fix the API GAP for Create
    #     time.sleep(30)
    #     start(mirrored_db.full_path)

    #     # Assert
    #     mock_print_done.assert_called_once()
    #     assert mirrored_db.display_name in mock_print_done.call_args[0][0]

    #     mock_questionary_confirm.assert_not_called()

    # TODO: https://github.com/microsoft/fabric-cli/issues/327
    # mock_questionary_print.reset_mock()
    # get(mirrored_db.full_path, query=".")
    # mock_questionary_print.assert_called_once()
    # assert '<expected paused status output>' in mock_questionary_print.call_args[0][0]

    # TODO: https://github.com/microsoft/fabric-cli/issues/328
    # def test_start_mirrored_db_already_active_failure(self, item_factory):
    #     # Setup
    #     mirrored_db = item_factory(ItemType.MIRRORED_DATABASE)
    #     start(mirrored_db.full_path)

    #     # Execute command
    #     with pytest.raises(CustomError) as e:
    #         start(mirrored_db.full_path)

    #     # Assert
    #     assert e.value.status_code == constant.ERROR_ALREADY_RUNNING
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
    )


# endregion
