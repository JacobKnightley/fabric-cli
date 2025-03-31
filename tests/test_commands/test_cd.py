from fabric_cli.core import fab_handle_context as handle_context
from fabric_cli.core.fab_context import Context
from fabric_cli.core.fab_hiearchy import Item, Tenant, Workspace
from fabric_cli.core.fab_types import ItemType


class TestCD:
    # region CD
    def test_cd_tenant_success(self, mock_print_done, cli_executor):
        # Execute command
        cli_executor.exec_command("cd /")

        # Assert
        mock_print_done.assert_called_once_with("Switched to root")
        assert isinstance(Context().get_context(), Tenant)

    def test_cd_workspace_success(self, workspace, mock_print_done, cli_executor):
        # Execute command
        cli_executor.exec_command(f"cd {workspace.full_path}")

        # Assert
        mock_print_done.assert_called_once()
        assert isinstance(Context().get_context(), Workspace)
        assert Context().get_context().get_name() == workspace.name

        # Reset context
        context = handle_context.get_command_context("/")
        Context().set_context(context)

    def test_cd_item_success(self, item_factory, mock_print_done, cli_executor):
        # Setup
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        mock_print_done.reset_mock()

        #  Execute command
        cli_executor.exec_command(f"cd {lakehouse.full_path}")

        # Assert
        mock_print_done.assert_called_once()
        assert isinstance(Context().get_context(), Item)
        assert Context().get_context().get_name() == lakehouse.name

        # Reset context
        context = handle_context.get_command_context("/")
        Context().set_context(context)

    # endregion
