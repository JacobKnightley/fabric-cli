import argparse

import pytest

from fabric_cli.core.fab_context import Context
from fabric_cli.core.fab_hiearchy import Item, Tenant, Workspace
from fabric_cli.core.fab_types import ItemType
import fabric_cli.fs.fab_fs_cd as fab_cd
from fabric_cli.core import fab_constant as constant
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError
from tests.test_commands.data.static_test_data import get_static_data


class TestCD:
    # region CD
    def test_cd_tenant_success(self, mock_print_done):
        # Execute command
        cd("/")

        # Assert
        mock_print_done.assert_called_once_with("Switched to root")
        assert isinstance(Context().get_context(), Tenant)

    def test_cd_workspace_success(self, workspace, mock_print_done):
        # Execute command
        cd(workspace.full_path)

        # Assert
        mock_print_done.assert_called_once()
        assert isinstance(Context().get_context(), Workspace)
        assert Context().get_context().get_name() == workspace.full_path

        # Reset context
        context = handle_context.get_command_context("/")
        Context().set_context(context)

    def test_cd_item_success(self, item_factory, mock_print_done):
        # Setup
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        mock_print_done.reset_mock()

        #  Execute command
        cd(lakehouse.full_path)

        # Assert
        mock_print_done.assert_called_once()
        assert isinstance(Context().get_context(), Item)
        assert (
            Context().get_context().get_name() == lakehouse.display_name + ".Lakehouse"
        )

        # Reset context
        context = handle_context.get_command_context("/")
        Context().set_context(context)

    # endregion


# region Helper Methods
def cd(path):
    args = _build_cd_args(path)
    context = handle_context.get_command_context(args.path)
    fab_cd.exec_command(args, context)


def _build_cd_args(path):
    return argparse.Namespace(command="cd", command_path="cd", path=path)


# endregion
