import argparse
import os
from unittest.mock import patch

import pytest

import fabric_cli.commands.fs.fab_fs_ln as fab_ln
import fabric_cli.commands.fs.fab_fs_ls as fab_ls
import fabric_cli.commands.fs.fab_fs_mv as fab_mv
from fabric_cli.commands.fs.fab_fs import extract_from_to_paths
from fabric_cli.core import fab_constant as constant
from fabric_cli.core.fab_exceptions import FabricCLIError
from fabric_cli.core.fab_types import ItemType
from fabric_cli.utils import fab_handle_context as handle_context


class TestMV:
    def test_mv_workspace_to_workspace_success(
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

        with (
            patch("questionary.checkbox") as mock_checkbox,
            patch("questionary.confirm") as mock_confirm,
        ):

            mock_checkbox.return_value.ask.return_value = [
                notebook.name,
                eventhouse.name,
            ]
            mock_confirm.return_value.ask.return_value = True

            # Execute command
            mv(ws1.full_path, ws2.full_path)

            # Clean up - update the full path of the moved items so the factory can clean them up
            notebook.full_path = os.path.join(ws2.full_path, notebook.name)
            eventhouse.full_path = os.path.join(ws2.full_path, eventhouse.name)

            # Assert
            mock_print_done.assert_called()
            assert any(
                call.args[0].startswith("2 items")
                for call in mock_print_done.mock_calls
            )

            mock_questionary_print.reset_mock()
            ls(ws1.full_path)
            assert all(
                notebook.display_name not in call.args[0]
                for call in mock_questionary_print.mock_calls
            )
            assert all(
                eventhouse.display_name not in call.args[0]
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

    def test_mv_item_to_item_success(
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
            mv(notebook.full_path, os.path.join(ws2.full_path, notebook.name))

            # Clean up - update the full path of the moved items so the factory can clean them up
            notebook.full_path = os.path.join(ws2.full_path, notebook.name)

            # Assert
            mock_print_done.assert_called()

            mock_questionary_print.reset_mock()
            ls(ws1.full_path)
            assert all(
                notebook.display_name not in call.args[0]
                for call in mock_questionary_print.mock_calls
            )

            mock_questionary_print.reset_mock()
            ls(ws2.full_path)
            assert any(
                notebook.display_name in call.args[0]
                for call in mock_questionary_print.mock_calls
            )

    # TODO: https://github.com/microsoft/fabric-cli/issues/338
    # def test_mv_onelake_to_onelake_shortcut_success(self, item_factory, mock_print_done, mock_questionary_print):
    #     # Setup
    #     lakehouse1 = item_factory(ItemType.LAKEHOUSE)
    #     lakehouse2 = item_factory(ItemType.LAKEHOUSE)
    #     lakehouse1_files_full_path = os.path.join(lakehouse1.full_path, "Files")
    #     lakehouse2_files_full_path = os.path.join(lakehouse2.full_path, "Files")

    #     shortcut_display_name = "testShortcut"
    #     shortcut_full_path = os.path.join(lakehouse1_files_full_path, f"{shortcut_display_name}.Shortcut")
    #     ln(shortcut_full_path, target=lakehouse2_files_full_path)

    #     # Reset mock
    #     mock_print_done.reset_mock()

    #     with patch("questionary.confirm") as mock_confirm:

    #         mock_confirm.return_value.ask.return_value = True

    #         # Execute command
    #         new_shortcut_full_path = os.path.join(lakehouse2_files_full_path, f"{shortcut_display_name}.Shortcut")
    #         mv(shortcut_full_path, new_shortcut_full_path)

    #         # Assert
    #         mock_print_done.assert_called()

    #         mock_questionary_print.reset_mock()
    #         ls(lakehouse2_files_full_path)
    #         assert any(shortcut_display_name in call.args[0] for call in mock_questionary_print.mock_calls)

    #         mock_questionary_print.reset_mock()
    #         ls(lakehouse1_files_full_path)
    #         assert all(shortcut_display_name not in call.args[0] for call in mock_questionary_print.mock_calls)

    def test_mv_workspace_to_workspace_type_mismatch_failure(self, workspace):
        with pytest.raises(FabricCLIError) as excinfo:
            mv(workspace.full_path, "My workspace.Personal")

        # Assert
        assert excinfo.value.status_code == constant.ERROR_INVALID_INPUT

    # TODO: https://github.com/microsoft/fabric-cli/issues/339
    def test_mv_workspace_to_item_type_mismatch_failure(self, workspace, item_factory):
        # Setup
        notebook = item_factory(ItemType.NOTEBOOK)

        with pytest.raises(FabricCLIError) as excinfo:
            mv(workspace.full_path, notebook.full_path)

        # Assert
        assert excinfo.value.status_code == constant.ERROR_INVALID_INPUT

    def test_mv_item_to_item_type_mismatch_failure(self, item_factory):
        # Setup
        notebook = item_factory(ItemType.NOTEBOOK)
        eventhouse = item_factory(ItemType.EVENTHOUSE)

        with pytest.raises(FabricCLIError) as excinfo:
            mv(eventhouse.full_path, notebook.full_path)

        # Assert
        assert excinfo.value.status_code == constant.ERROR_INVALID_INPUT


# region Helper Methods
def mv(from_path, to_path, force=True):
    args = _build_mv_args(from_path, to_path, force)
    from_context, to_context = extract_from_to_paths(args)
    fab_mv.exec_command(args, from_context, to_context)


def _build_mv_args(from_path, to_path, force):
    return argparse.Namespace(
        command="mv",
        command_path="mv",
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


def ln(path, type="oneLake", target=None, input=None, force=True):
    args = _build_ln_args(path, type, target, input, force)
    context = handle_context.get_command_context(args.path, False)
    fab_ln.exec_command(args, context)


def _build_ln_args(path, type, target, input, force):
    return argparse.Namespace(
        command="ln",
        command_path="ln",
        path=path,
        target=target,
        input=[input] if input else None,
        type=type,
        force=force,
    )


# endregion
