import argparse
import os
from unittest.mock import patch

import pytest

from fabric_cli.core.fab_context import Context
from fabric_cli.core.fab_hiearchy import Item, Tenant, Workspace
from fabric_cli.core.fab_types import (
    ItemType,
    VirtualWorkspaceItemType,
    VirtualWorkspaceType,
)
from fabric_cli.fs.fab_fs import extract_from_to_paths
import fabric_cli.fs.fab_fs_cp as fab_cp
import fabric_cli.fs.fab_fs_ls as fab_ls
from fabric_cli.core import fab_constant as constant
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError
from tests.test_commands.data.static_test_data import get_static_data


import argparse
import pytest
from fabric_cli.core.fab_context import Context
from fabric_cli.core.fab_hiearchy import Item, Tenant, Workspace, OneLakeItem
from fabric_cli.fs.fab_fs import extract_from_to_paths


class TestCP:
    def test_cp_workspace_to_workspace_success(
        self, workspace_factory, item_factory, mock_print_done, mock_questionary_print
    ):
        # Setup
        ws1 = workspace_factory()
        ws2 = workspace_factory()
        # Create 2 items in ws1
        notebook = item_factory(ItemType.NOTEBOOK, ws1.full_path)
        eventhouse = item_factory(ItemType.EVENTHOUSE, ws1.full_path)

        # Reset mock
        mock_print_done.reset_mock()

        with patch("questionary.checkbox") as mock_checkbox, patch(
            "questionary.confirm"
        ) as mock_confirm:

            mock_checkbox.return_value.ask.return_value = [
                notebook.display_name + ".Notebook",
                eventhouse.display_name + ".Eventhouse",
            ]
            mock_confirm.return_value.ask.return_value = True

            # Execute command
            cp(ws1.full_path, ws2.full_path)

            # Assert
            mock_print_done.assert_called()
            assert any(
                call.args[0].startswith("2 items")
                for call in mock_print_done.mock_calls
            )

            mock_questionary_print.reset_mock()
            ls(ws1.full_path)
            assert any(
                notebook.display_name in call.args[0]
                for call in mock_questionary_print.mock_calls
            )
            assert any(
                eventhouse.display_name in call.args[0]
                for call in mock_questionary_print.mock_calls
            )

            mock_questionary_print.reset_mock()
            ls(ws2.full_path)
            assert any(
                notebook.display_name in call.args[0]
                for call in mock_questionary_print.mock_calls
            )
            assert any(
                eventhouse.display_name in call.args[0]
                for call in mock_questionary_print.mock_calls
            )

    def test_cp_item_to_item_success(
        self, workspace_factory, item_factory, mock_print_done, mock_questionary_print
    ):
        # Setup
        ws1 = workspace_factory()
        ws2 = workspace_factory()
        # Create 2 items in ws1
        notebook = item_factory(ItemType.NOTEBOOK, ws1.full_path)

        # Reset mock
        mock_print_done.reset_mock()

        with patch("questionary.confirm") as mock_confirm:

            mock_confirm.return_value.ask.return_value = True

            # Execute command
            cp(
                notebook.full_path,
                os.path.join(ws2.full_path, notebook.display_name + ".Notebook"),
            )

            # Assert
            mock_print_done.assert_called()

            mock_questionary_print.reset_mock()
            ls(ws1.full_path)
            assert any(
                notebook.display_name in call.args[0]
                for call in mock_questionary_print.mock_calls
            )

            mock_questionary_print.reset_mock()
            ls(ws2.full_path)
            assert any(
                notebook.display_name in call.args[0]
                for call in mock_questionary_print.mock_calls
            )

    # TODO: https://github.com/microsoft/fabric-cli/issues/337
    # def test_cp_onelake_to_onelake_success(self, item_factory, mock_print_done, mock_questionary_print):
    #     # Setup
    #     lakehouse1 = item_factory(ItemType.LAKEHOUSE)
    #     lakehouse2 = item_factory(ItemType.LAKEHOUSE)
    #     lakehouse1_onelake_full_path = os.path.join(lakehouse1.full_path, "Files")
    #     lakehouse2_onelake_full_path = os.path.join(lakehouse2.full_path, "Files")

    #     # Reset mock
    #     mock_print_done.reset_mock()

    #     with patch("questionary.confirm") as mock_confirm:

    #         mock_confirm.return_value.ask.return_value = True

    #         # Execute command
    #         cp(lakehouse1_onelake_full_path, lakehouse2_onelake_full_path)

    #         # Assert
    #         mock_print_done.assert_called()

    #         mock_questionary_print.reset_mock()
    #         ls(lakehouse2.full_path)
    #         assert any("Files" in call.args[0] for call in mock_questionary_print.mock_calls)

    def test_cp_workspace_to_workspace_type_mismatch_failure(self, workspace):
        with pytest.raises(CustomError) as excinfo:
            cp(workspace.full_path, "My workspace.Personal")

        # Assert
        assert excinfo.value.status_code == constant.ERROR_INVALID_INPUT

    def test_cp_workspace_to_item_type_mismatch_failure(self, workspace, item_factory):
        # Setup
        notebook = item_factory(ItemType.NOTEBOOK)

        with pytest.raises(CustomError) as excinfo:
            cp(workspace.full_path, notebook.full_path)

        # Assert
        assert excinfo.value.status_code == constant.ERROR_INVALID_INPUT

    def test_cp_item_to_item_type_mismatch_failure(self, item_factory):
        # Setup
        notebook = item_factory(ItemType.NOTEBOOK)
        eventhouse = item_factory(ItemType.EVENTHOUSE)

        with pytest.raises(CustomError) as excinfo:
            cp(eventhouse.full_path, notebook.full_path)

        # Assert
        assert excinfo.value.status_code == constant.ERROR_INVALID_INPUT

    def test_cp_virtual_workspace_item_domain_not_supported_failure(
        self, virtual_workspace_item_factory
    ):
        # Setup
        domain = virtual_workspace_item_factory(VirtualWorkspaceType.DOMAIN)

        with pytest.raises(CustomError) as excinfo:
            cp(domain.full_path, domain.full_path)

        # Assert
        # TODO: fix code to ERROR_NOT_SUPPORTED when underlying code is fixed
        assert excinfo.value.status_code == constant.ERROR_INVALID_INPUT


# region Helper Methods
def cp(from_path, to_path, force=True):
    args = _build_cp_args(from_path, to_path, force)
    from_context, to_context = extract_from_to_paths(args)
    fab_cp.exec_command(args, from_context, to_context)


def _build_cp_args(from_path, to_path, force):
    return argparse.Namespace(
        command="cp",
        command_path="cp",
        from_path=[from_path],
        to_path=[to_path],
        force=force,
    )


def ls(path, long=False, all=False):
    args = _build_ls_args(path, long, all)
    context = handle_context.get_command_context(args.path)
    fab_ls.exec_command(args, context)


def _build_ls_args(path, long, all):
    return argparse.Namespace(
        command="ls", command_path="ls", path=path, long=long, all=all
    )


# endregion
