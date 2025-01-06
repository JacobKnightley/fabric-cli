import argparse
import pytest
from fabric_cli.core.fab_types import ItemType
import fabric_cli.fs.fab_fs_exists as fab_exists
from fabric_cli.core import fab_constant as constant
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError
from tests.test_commands.data.static_test_data import get_static_data

class TestExists:
    # region EXISTS
    def test_exists_workspace_exists_success(self, workspace, mock_print_done):
        # Execute command
        exists(workspace.full_path)

        # Assert
        mock_print_done.assert_called_once()
        assert constant.INFO_EXISTS_TRUE in mock_print_done.call_args[0][0]

    def test_exists_item_exists_success(self, item_factory, mock_print_done):
        # Setup
        lakehouse = item_factory(ItemType.LAKEHOUSE)

        # Reset mock
        mock_print_done.reset_mock()

        # Execute command
        exists(lakehouse.full_path)

        # Assert
        mock_print_done.assert_called_once()
        assert constant.INFO_EXISTS_TRUE in mock_print_done.call_args[0][0]


    def test_exists_virtual_workspace_item_capacity_exists_success(self, mock_print_done):
        # Execute command
        exists(f"/.capacities/{get_static_data().capacity.name}.Capacity")

        # Assert
        mock_print_done.assert_called_once()
        assert constant.INFO_EXISTS_TRUE in mock_print_done.call_args[0][0]

    def test_exists_onelake_exists_success(self, item_factory, mock_print_done):
        # Setup
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        
        # Reset mock
        mock_print_done.reset_mock()
        
        # Execute command
        exists(f"{lakehouse.full_path}/Files")

        # Assert
        mock_print_done.assert_called_once()
        assert constant.INFO_EXISTS_TRUE in mock_print_done.call_args[0][0]


    def test_exists_item_doesnt_exist_success(self, item_factory, mock_print_done):
        # Setup
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        
        # Reset mock
        mock_print_done.reset_mock()

        # Execute command
        exists(lakehouse.full_path.replace(".Lakehouse", "random.Lakehouse"))

        # Assert
        mock_print_done.assert_called_once()
        assert constant.INFO_EXISTS_FALSE in mock_print_done.call_args[0][0]

    def test_exists_onelake_doesnt_exist_success(self, item_factory, mock_print_done):
        # Setup
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        
        # Reset mock
        mock_print_done.reset_mock()
        
        # Execute command
        exists(f"{lakehouse.full_path}/Files/non_existent_file.txt")

        # Assert
        mock_print_done.assert_called_once()
        assert constant.INFO_EXISTS_FALSE in mock_print_done.call_args[0][0]
    # endregion


# region Helper Methods
def exists(path):
    args = _build_exists_args(path)
    context = handle_context.get_command_context(args.path, raise_error=False)
    fab_exists.exec_command(args, context)

def _build_exists_args(path):
    return argparse.Namespace(
        command="exists",
        command_path="exists",
        path=path
    )
# endregion