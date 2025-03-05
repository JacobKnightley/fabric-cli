import argparse

import pytest

import fabric_cli.commands.fs.fab_fs_assign as fab_assign
import fabric_cli.commands.fs.fab_fs_unassign as fab_unassign
from fabric_cli.commands.fs import fab_fs_get
from fabric_cli.core import fab_constant as constant
from fabric_cli.core.fab_exceptions import FabricCLIError
from fabric_cli.core.fab_types import ItemType, VirtualWorkspaceType
from fabric_cli.utils import fab_handle_context as handle_context
from tests.test_commands.data.static_test_data import get_static_data


class TestAssign:
    # region ASSIGN
    def test_assign_capacity_workspace_success(
        self, workspace_factory, mock_questionary_print
    ):
        # Setup
        workspace_without_capacity = workspace_factory()
        unassign(
            f"/.capacities/{get_static_data().capacity.name}.Capacity",
            workspace_without_capacity.full_path,
        )

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        capacity_full_path = f"/.capacities/{get_static_data().capacity.name}.Capacity"
        assign(capacity_full_path, workspace_without_capacity.full_path)

        # Assert
        get(workspace_without_capacity.full_path, query=".")
        assert any(
            get_static_data().capacity.id in call.args[0]
            for call in mock_questionary_print.mock_calls
        )

    def test_assign_capacity_item_not_supported_failure(self, item_factory):
        # Execute command
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        capacity_full_path = f"/.capacities/{get_static_data().capacity.name}.Capacity"

        with pytest.raises(FabricCLIError) as excinfo:
            assign(capacity_full_path, lakehouse.full_path)

        # Assert
        assert excinfo.value.status_code == constant.ERROR_NOT_SUPPORTED

    def test_assign_domain_workspace_success(
        self, virtual_workspace_item_factory, workspace_factory, mock_questionary_print
    ):
        # Setup
        workspace = workspace_factory()
        domain = virtual_workspace_item_factory(VirtualWorkspaceType.DOMAIN)

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        assign(domain.full_path, workspace.full_path)

        # Assert
        get(domain.full_path, query="domainWorkspaces")
        assert any(
            workspace.display_name in call.args[0]
            for call in mock_questionary_print.mock_calls
        )

    def test_assign_domain_item_not_supported_failure(
        self, virtual_workspace_item_factory, item_factory
    ):
        # Setup
        domain = virtual_workspace_item_factory(VirtualWorkspaceType.DOMAIN)
        lakehouse = item_factory(ItemType.LAKEHOUSE)

        # Execute command
        with pytest.raises(FabricCLIError) as excinfo:
            assign(domain.full_path, lakehouse.full_path)

        # Assert
        assert excinfo.value.status_code == constant.ERROR_NOT_SUPPORTED

    # endregion


# region Helper Methods
def assign(path, workspace, force=True):
    args = _build_assign_args(path, workspace, force)
    context = handle_context.get_command_context(args.path)
    to_context = handle_context.get_command_context(args.workspace)
    fab_assign.exec_command(args, context, to_context)


def _build_assign_args(path, workspace, force):
    return argparse.Namespace(
        command="assign",
        command_path="assign",
        path=path,
        workspace=workspace,
        force=force,
    )


def unassign(path, workspace, force=True):
    args = _build_unassign_args(path, workspace, force)
    context = handle_context.get_command_context(args.path)
    to_context = handle_context.get_command_context(args.workspace)
    fab_unassign.exec_command(args, context, to_context)


def _build_unassign_args(path, workspace, force):
    return argparse.Namespace(
        command="unassign",
        command_path="unassign",
        path=path,
        workspace=workspace,
        force=force,
    )


def get(path, output=None, query=None):
    args = _build_get_args(path, output, query)
    context = handle_context.get_command_context(args.path)
    fab_fs_get.exec_command(args, context)


def _build_get_args(path, output=None, query=None):
    return argparse.Namespace(
        command="get",
        command_path="get",
        path=path,
        output=output,
        query=[query] if query else None,
        verbose=False,
    )


# endregion
