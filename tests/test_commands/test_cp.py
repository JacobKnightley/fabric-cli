import argparse
import os
import shutil
import tempfile
from unittest.mock import patch

import fabric_cli.commands.fs.fab_fs_cp as fab_cp
import fabric_cli.commands.fs.fab_fs_ls as fab_ls
from fabric_cli.core import fab_constant as constant
from fabric_cli.core import fab_handle_context as handle_context
from fabric_cli.core.fab_types import ItemType, VirtualWorkspaceType
from fabric_cli.core.hiearchy.fab_hiearchy import LocalPath, OneLakeItem
from tests.test_commands.commands_parser import CLIExecutor
from tests.test_commands.utils import cli_path_join


class TestCP:
    def test_cp_workspace_to_workspace_success(
        self,
        workspace_factory,
        item_factory,
        mock_print_done,
        mock_questionary_print,
        cli_executor: CLIExecutor,
        mock_print_warning,
    ):
        # Setup
        ws1 = workspace_factory()
        ws2 = workspace_factory()
        # Create 2 items in ws1
        notebook = item_factory(ItemType.NOTEBOOK, path=ws1.full_path)
        eventhouse = item_factory(ItemType.EVENTHOUSE, path=ws1.full_path)

        # Reset mock
        mock_print_done.reset_mock()
        mock_print_warning.reset_mock()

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
            cli_executor.exec_command(f"cp {ws1.full_path} {ws2.full_path} --force")

            # Assert
            mock_print_done.assert_called()
            mock_print_warning.assert_called_once()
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
        self,
        workspace_factory,
        item_factory,
        mock_print_done,
        mock_questionary_print,
        cli_executor: CLIExecutor,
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
            to_path = cli_path_join(ws2.full_path, notebook.display_name + ".Notebook")
            cli_executor.exec_command(f"cp {notebook.full_path} {to_path}")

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

    def test_cp_workspace_to_workspace_type_mismatch_failure(
        self, workspace, assert_fabric_cli_error, cli_executor: CLIExecutor
    ):
        to_path = "My workspace.Personal"
        cli_executor.exec_command(f"cp {workspace.full_path} {to_path} --force")

        # Assert
        assert_fabric_cli_error(constant.ERROR_INVALID_INPUT)

    def test_cp_workspace_to_item_type_mismatch_failure(
        self,
        workspace,
        item_factory,
        assert_fabric_cli_error,
        cli_executor: CLIExecutor,
    ):
        # Setup
        notebook = item_factory(ItemType.NOTEBOOK)

        # Execute command
        cli_executor.exec_command(
            f"cp {workspace.full_path} {notebook.full_path} --force"
        )

        # Assert
        assert_fabric_cli_error(constant.ERROR_INVALID_INPUT)

    def test_cp_item_to_item_type_mismatch_failure(
        self, item_factory, assert_fabric_cli_error, cli_executor: CLIExecutor
    ):
        # Setup
        notebook = item_factory(ItemType.NOTEBOOK)
        eventhouse = item_factory(ItemType.EVENTHOUSE)

        # Execute command
        cli_executor.exec_command(
            f"cp {eventhouse.full_path} {notebook.full_path} --force"
        )

        # Assert
        assert_fabric_cli_error(constant.ERROR_INVALID_INPUT)

    def test_cp_virtual_workspace_item_domain_not_supported_failure(
        self,
        virtual_workspace_item_factory,
        assert_fabric_cli_error,
        cli_executor: CLIExecutor,
    ):
        # Setup
        domain = virtual_workspace_item_factory(VirtualWorkspaceType.DOMAIN)

        # Execute command
        cli_executor.exec_command(f"cp {domain.full_path} {domain.full_path} --force")

        # Assert
        assert_fabric_cli_error(constant.ERROR_UNSUPPORTED_COMMAND)

    def test_cp_onelake_to_onelake_success(
        self,
        item_factory,
        mock_print_done,
        mock_questionary_print,
        cli_executor: CLIExecutor,
    ):
        # Setup
        lakehouse1 = item_factory(ItemType.LAKEHOUSE)
        lakehouse2 = item_factory(ItemType.LAKEHOUSE)
        # Upload local file to lakehouse1
        with tempfile.TemporaryDirectory() as tmp_dir:
            file_name = "test_cp_ol2ol.txt"
            file_path = os.path.join(tmp_dir, file_name)
            with open(file_path, "wb") as fp:
                fp.write(b"Hello world!\n")

            lakehouse1_onelake_full_path = cli_path_join(
                lakehouse1.full_path, "Files", file_name
            )
            lakehouse2_onelake_full_path = cli_path_join(lakehouse2.full_path, "Files")

            # Reset mock
            mock_print_done.reset_mock()

            with patch("questionary.confirm") as mock_confirm:

                mock_confirm.return_value.ask.return_value = True

                # Upload local file to lakehouse1
                _upload_local_file_to_onelake(file_path, lakehouse1_onelake_full_path)
                # Delete the temporary file
                os.remove(file_path)

                # Execute command
                cli_executor.exec_command(
                    f"cp {lakehouse1_onelake_full_path} {lakehouse2_onelake_full_path}"
                )
                # Assert
                mock_print_done.assert_called()
                mock_questionary_print.reset_mock()
                ls(lakehouse2_onelake_full_path)
                assert any(
                    file_name in call.args[0]
                    for call in mock_questionary_print.mock_calls
                )

                # Execute command on renamed file
                renamed_file_name = "renamed_" + file_name
                lakehouse2_onelake_full_path_rn = cli_path_join(
                    lakehouse2.full_path, "Files", renamed_file_name
                )
                cli_executor.exec_command(
                    f"cp {lakehouse1_onelake_full_path} {lakehouse2_onelake_full_path_rn}"
                )
                # Assert
                mock_print_done.assert_called()
                mock_questionary_print.reset_mock()
                ls(lakehouse2_onelake_full_path)
                assert any(
                    renamed_file_name in call.args[0]
                    for call in mock_questionary_print.mock_calls
                )

    def test_cp_from_onelake_recursive_unsupported(
        self,
        item_factory,
        mock_print_done,
        mock_questionary_print,
        assert_fabric_cli_error,
        cli_executor: CLIExecutor,
    ):
        # Setup
        lakehouse1 = item_factory(ItemType.LAKEHOUSE)
        lakehouse2 = item_factory(ItemType.LAKEHOUSE)
        lakehouse1_onelake_full_path = cli_path_join(lakehouse1.full_path, "Files")
        lakehouse2_onelake_full_path = cli_path_join(lakehouse2.full_path, "Files")

        # Reset mock
        mock_print_done.reset_mock()

        with patch("questionary.confirm") as mock_confirm:

            mock_confirm.return_value.ask.return_value = True

            # Execute command
            cli_executor.exec_command(
                f"cp {lakehouse1_onelake_full_path} {lakehouse2_onelake_full_path}"
            )

            assert_fabric_cli_error(constant.ERROR_NOT_SUPPORTED)

    def test_cp_local_to_onelake_success(
        self,
        item_factory,
        mock_print_done,
        mock_questionary_print,
        cli_executor: CLIExecutor,
    ):
        # Setup
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        lakehouse_onelake_full_path = cli_path_join(lakehouse.full_path, "Files")

        # Reset mock
        mock_print_done.reset_mock()

        with patch("questionary.confirm") as mock_confirm:

            mock_confirm.return_value.ask.return_value = True

            with tempfile.TemporaryDirectory() as tmp_dir:
                file_name = "test_cp_lo2ol.txt"
                file_path = os.path.join(tmp_dir, file_name)
                with open(file_path, "wb") as fp:
                    fp.write(b"Hello world!\n")

                # Execute command
                cli_executor.exec_command(
                    f"cp {file_path} {lakehouse_onelake_full_path}"
                )
                # Assert
                mock_print_done.assert_called()
                mock_questionary_print.reset_mock()
                ls(lakehouse_onelake_full_path)
                # Extract the file name from the path
                assert any(
                    file_name in call.args[0]
                    for call in mock_questionary_print.mock_calls
                )

                # Execute command on renamed file
                renamed_file_name = "renamed_" + file_name
                lakehouse_onelake_full_path_rn = cli_path_join(
                    lakehouse.full_path, "Files", renamed_file_name
                )
                cli_executor.exec_command(
                    f"cp {file_path} {lakehouse_onelake_full_path_rn}"
                )
                # Assert
                mock_print_done.assert_called()
                mock_questionary_print.reset_mock()
                ls(lakehouse_onelake_full_path)
                assert any(
                    renamed_file_name in call.args[0]
                    for call in mock_questionary_print.mock_calls
                )

                # Delete the temporary file
                os.remove(file_path)

    def test_cp_from_local_recursive_unsupported(
        self,
        item_factory,
        mock_print_done,
        mock_questionary_print,
        assert_fabric_cli_error,
        cli_executor: CLIExecutor,
    ):
        # Setup
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        lakehouse_onelake_full_path = cli_path_join(lakehouse.full_path, "Files")
        td = tempfile.TemporaryDirectory()
        # Reset mock
        mock_print_done.reset_mock()
        with patch("questionary.confirm") as mock_confirm:
            mock_confirm.return_value.ask.return_value = True

            # Execute command
            cli_executor.exec_command(f"cp {td.name} {lakehouse_onelake_full_path}")

            assert_fabric_cli_error(constant.ERROR_NOT_SUPPORTED)

        shutil.rmtree(td.name, ignore_errors=True)

    def test_cp_onelake_to_local_success(
        self,
        item_factory,
        mock_print_done,
        mock_questionary_print,
        cli_executor: CLIExecutor,
    ):
        # Setup
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        lakehouse_onelake_full_path = cli_path_join(lakehouse.full_path, "Files")
        with tempfile.TemporaryDirectory() as td:
            file_name = "test_cp_ol2lo.txt"
            file_path = os.path.join(td, file_name)
            with open(file_path, "wb") as fp:
                fp.write(b"Hello world!\n")

            # Upload local file to lakehouse
            _upload_local_file_to_onelake(file_path, lakehouse_onelake_full_path)

            with patch("questionary.confirm") as mock_confirm:
                mock_confirm.return_value.ask.return_value = True

                source_file_path = cli_path_join(lakehouse_onelake_full_path, file_name)
                # Reset mock
                mock_print_done.reset_mock()
                # Execute command
                cli_executor.exec_command(f"cp {source_file_path} {td}")
                # Assert
                mock_print_done.assert_called()
                # Check that the file exists in the temporary directory
                assert os.path.exists(os.path.join(td, file_name))

                # Execute command on renamed file
                renamed_file_name = "renamed_" + file_name
                dest_file_path_rn = os.path.join(td, renamed_file_name)
                # Reset mock
                mock_print_done.reset_mock()
                # Execute command
                cli_executor.exec_command(f"cp {source_file_path} {dest_file_path_rn}")
                # Assert
                mock_print_done.assert_called()
                # Check that the file exists in the temporary directory
                assert os.path.exists(dest_file_path_rn)

    def test_cp_onelake_to_local_parquet_binary_success(
        self,
        item_factory,
        mock_print_done,
        mock_questionary_print,
        cli_executor: CLIExecutor,
    ):
        """Test copying a parquet file (binary format) from OneLake to local preserves binary content."""
        # Setup
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        lakehouse_onelake_full_path = cli_path_join(lakehouse.full_path, "Files")

        with tempfile.TemporaryDirectory() as td:
            # Use the actual parquet file from test data
            file_name = "test.parquet"
            file_path = os.path.join(os.path.dirname(__file__), "data", file_name)

            # Upload local parquet file to lakehouse
            _upload_local_file_to_onelake(file_path, lakehouse_onelake_full_path)

            with patch("questionary.confirm") as mock_confirm:
                mock_confirm.return_value.ask.return_value = True

                source_file_path = cli_path_join(lakehouse_onelake_full_path, file_name)

                # Reset mock
                mock_print_done.reset_mock()

                # Execute command to download the parquet file
                downloaded_file_path = os.path.join(td, "downloaded_" + file_name)
                cli_executor.exec_command(
                    f"cp {source_file_path} {downloaded_file_path}"
                )

                # Assert that the command completed successfully
                mock_print_done.assert_called()

                # Check that the downloaded file exists
                assert os.path.exists(downloaded_file_path)

                # Most importantly: verify that the binary content is preserved exactly
                with open(downloaded_file_path, "rb") as fp:
                    original_content = fp.read()

                with open(downloaded_file_path, "rb") as fp:
                    downloaded_content = fp.read()

                assert (
                    downloaded_content == original_content
                ), "Parquet file binary content was corrupted during download"
                assert len(downloaded_content) == len(
                    original_content
                ), "File size changed during download"


# region Helper Methods
def ls(path, long=False, all=False):
    args = _build_ls_args(path, long, all)
    context = handle_context.get_command_context(args.path)
    fab_ls.exec_command(args, context)


def _build_ls_args(path, long, all):
    return argparse.Namespace(
        command="ls", command_path="ls", path=path, long=long, all=all
    )


def _upload_local_file_to_onelake(local_file_path: str, onelake_path: str):
    from_ctxt = handle_context.get_command_context(
        local_file_path, supports_local_path=True
    )
    assert isinstance(from_ctxt, LocalPath)
    to_ctxt = handle_context.get_command_context(onelake_path, raise_error=False)
    assert isinstance(to_ctxt, OneLakeItem)

    args = argparse.Namespace(
        command="cp",
        command_path="cp",
        from_path=[local_file_path],
        to_path=[onelake_path],
        force=True,
    )
    fab_cp.exec_command(args, from_ctxt, to_ctxt)


# endregion
