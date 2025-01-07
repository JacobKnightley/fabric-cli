import argparse
from unittest.mock import ANY, patch

import pytest
from fabric_cli.core.fab_types import (
    ItemType,
    VirtualItemContainerType,
    VirtualWorkspaceType,
)
import fabric_cli.fs.fab_fs_export as fab_export
import fabric_cli.fs.fab_fs_ln as fab_ln
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.core import fab_constant as constant
from tests.test_commands.data.static_test_data import get_static_data


class TestExport:
    # region EXPORT
    def test_export_item_success(self, item_factory, mock_print_done, tmp_path):
        # Setup
        notebook = item_factory(ItemType.NOTEBOOK)

        # Reset mock
        mock_print_done.reset_mock()

        # Execute command
        export(notebook.full_path, output=str(tmp_path))

        # Assert
        export_path = tmp_path / f"{notebook.display_name}.Notebook"
        assert export_path.is_dir()
        files = list(export_path.iterdir())
        assert len(files) == 2
        assert any(file.suffix == ".ipynb" for file in files)
        assert any(file.name == ".platform" for file in files)
        mock_print_done.assert_called_once()

    def test_export_item_invalid_output_path_failure(
        self, item_factory, mock_print_done
    ):
        # Setup
        notebook = item_factory(ItemType.NOTEBOOK)

        # Reset mock
        mock_print_done.reset_mock()

        # Execute command
        with pytest.raises(CustomError) as excinfo:
            export(notebook.full_path, output=str("/invalid/path"))

        assert excinfo.value.status_code == constant.ERROR_INVALID_PATH

    def test_export_workspace_success(
        self, item_factory, workspace, mock_print_done, tmp_path
    ):
        # Setup
        notebook = item_factory(ItemType.NOTEBOOK)  # item has a definition
        spark_job_definition = item_factory(
            ItemType.SPARK_JOB_DEFINITION
        )  # item has a definition
        ml_model = item_factory(ItemType.ML_MODEL)  # item does not have a definition

        # Reset mock
        mock_print_done.reset_mock()

        with patch("questionary.checkbox") as mock_checkbox:
            mock_checkbox.return_value.ask.return_value = [
                notebook.display_name + ".Notebook",
                spark_job_definition.display_name + ".SparkJobDefinition",
            ]

            # Execute command
            export(workspace.full_path, output=str(tmp_path))

            # Assert ml_model was not an option as does not have definition
            _, call_kwargs = mock_checkbox.call_args
            assert call_kwargs["choices"] == [
                notebook.display_name + ".Notebook",
                spark_job_definition.display_name + ".SparkJobDefinition",
            ]

            mock_print_done.assert_called()
            assert any(
                call.args[0] == "2 items exported successfully"
                for call in mock_print_done.mock_calls
            )

            # Assert notebook
            notebook_export_path = tmp_path / f"{notebook.display_name}.Notebook"
            assert notebook_export_path.is_dir()
            files = list(notebook_export_path.iterdir())
            assert len(files) == 2
            assert any(file.suffix == ".ipynb" for file in files)
            assert any(file.name == ".platform" for file in files)

            # Assert spark job definition
            sjd_export_path = (
                tmp_path / f"{spark_job_definition.display_name}.SparkJobDefinition"
            )
            assert sjd_export_path.is_dir()
            files = list(sjd_export_path.iterdir())
            assert len(files) == 2
            assert any(file.suffix == ".json" for file in files)
            assert any(file.name == ".platform" for file in files)

    def test_export_workspace_empty_success(
        self, workspace, mock_print_done, mock_fab_logger_log_warning, tmp_path
    ):
        # Execute command
        export(workspace.full_path, output=str(tmp_path))

        # Assert
        mock_print_done.assert_not_called()
        mock_fab_logger_log_warning.assert_called_once()

    def test_export_workspace_with_no_items_supporting_export_failure(
        self, item_factory, workspace, tmp_path
    ):
        # Setup
        _ = item_factory(ItemType.ML_MODEL)  # item does not have a definition

        # Execute command
        with pytest.raises(CustomError) as excinfo:
            export(workspace.full_path, output=str(tmp_path))

        assert excinfo.value.status_code == constant.ERROR_NOT_SUPPORTED

    # endregion


# region Helper Methods
def export(path, output, force=True):
    args = _build_export_args(path, output, force)
    context = handle_context.get_command_context(args.path)
    fab_export.exec_command(args, context)


def _build_export_args(path, output, force=True):
    return argparse.Namespace(
        command="export",
        acls_command="export",
        command_path="export",
        path=path,
        output=output,
        force=force,
    )


# endregion
