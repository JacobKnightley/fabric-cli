import argparse
import os
import platform
import uuid

import pytest

from fabric_cli.core import fab_constant as constant
from fabric_cli.core.fab_exceptions import FabricCLIError
from fabric_cli.core.fab_types import ItemType, VirtualWorkspaceType
from tests.test_commands.commands_parser import CLIExecutor
from tests.test_commands.data.static_test_data import get_static_data


class TestACLs:
    # region ACL GET
    def test_acls_get_workspace_success(
        self, workspace, mock_questionary_print, cli_executor: CLIExecutor
    ):
        # Execute command
        cli_executor.exec_command(f"acl get {workspace.full_path}")

        # Extract the arguments passed to the mock
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called_once()

        # Assert
        assert "id" in call_args[0]
        assert "principal" in call_args[0]
        assert "role" in call_args[0]
        assert "Admin" not in call_args[0]

    def test_acls_get_workspace_query_role_success(
        self, workspace, mock_questionary_print, cli_executor: CLIExecutor
    ):
        # Execute command
        cli_executor.exec_command(f"acl get {workspace.full_path} --query [].role")

        # Extract the arguments passed to the mock
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called_once()

        # Assert
        assert "Admin" in call_args[0]
        assert "id" not in call_args[0]

    @pytest.mark.skipif(
        platform.system() == "Windows",
        reason="Failed to run on windows due to print format bug",
    )
    def test_acls_get_workspace_output_to_file_success(
        self, workspace, mock_questionary_print, cli_executor: CLIExecutor, tmp_path
    ):
        # Execute command
        cli_executor.exec_command(f"acl get {workspace.full_path} --output {tmp_path}")

        # Extract file path
        directory = os.path.join(tmp_path, workspace.name)
        files = os.listdir(directory)
        if len(files) != 1:
            raise ValueError(
                f"Expected exactly one file in the directory, but found {len(files)} files."
            )
        file_path = os.path.join(directory, files[0])

        # Open the file
        with open(file_path, "r") as file:
            file_content = file.read()

        # Assert
        mock_questionary_print.assert_called()
        assert any(
            str(file_path) in call.args[0] for call in mock_questionary_print.mock_calls
        )
        assert "id" in file_content
        assert "principal" in file_content
        assert "role" in file_content
        assert "Admin" not in file_content

    def test_acls_get_lakehouse_success(
        self, item_factory, mock_questionary_print, cli_executor: CLIExecutor
    ):
        # Setup
        lakehouse = item_factory(ItemType.LAKEHOUSE)

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        cli_executor.exec_command(f"acl get {lakehouse.full_path}")

        # Assert
        mock_questionary_print.assert_called()
        assert any("id" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any(
            "principal" in call.args[0] for call in mock_questionary_print.mock_calls
        )

    # Region vistual workspace
    # connection
    def test_acls_get_connection_success(
        self,
        virtual_workspace_item_factory,
        mock_questionary_print,
        cli_executor: CLIExecutor,
    ):
        # Setup
        connection = virtual_workspace_item_factory(VirtualWorkspaceType.CONNECTION)

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        # get JSON properties
        cli_executor.exec_command(f"acl get {connection.full_path}")

        # Assert
        mock_questionary_print.assert_called()
        assert any("id" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any(
            "principal" in call.args[0] for call in mock_questionary_print.mock_calls
        )
        assert any("role" in call.args[0] for call in mock_questionary_print.mock_calls)

        # Reset mock
        mock_questionary_print.reset_mock()

        # query using JMESPath
        cli_executor.exec_command(
            f"acl get {connection.full_path} --query [*].principal"
        )

        # Assert
        assert any("id" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any("type" in call.args[0] for call in mock_questionary_print.mock_calls)

    # gateway
    def test_acls_get_gateway_success(
        self,
        virtual_workspace_item_factory,
        mock_questionary_print,
        cli_executor: CLIExecutor,
    ):
        # Setup
        gateway = virtual_workspace_item_factory(VirtualWorkspaceType.GATEWAY)

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        # get JSON properties
        cli_executor.exec_command(f"acl get {gateway.full_path}")

        # Assert
        mock_questionary_print.assert_called()
        assert any("id" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any(
            "principal" in call.args[0] for call in mock_questionary_print.mock_calls
        )
        assert any("role" in call.args[0] for call in mock_questionary_print.mock_calls)

        # Reset mock
        mock_questionary_print.reset_mock()

        # query using JMESPath
        cli_executor.exec_command(f"acl get {gateway.full_path} --query [*].principal")

        # Assert
        assert any("id" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any("type" in call.args[0] for call in mock_questionary_print.mock_calls)

    def test_acls_get_vws_not_supported_type_failure(
        self,
        virtual_workspace_item_factory,
        mock_questionary_print,
        mock_fab_logger_log_error,
        cli_executor: CLIExecutor,
    ):
        # Setup
        domain = virtual_workspace_item_factory(VirtualWorkspaceType.DOMAIN)

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        cli_executor.exec_command(f"acl get {domain.full_path}")

        # Assert
        mock_fab_logger_log_error.assert_called()
        error_call = mock_fab_logger_log_error.mock_calls[0]
        assert isinstance(error_call.args[0], FabricCLIError)
        assert error_call.args[0].message == "not supported for command 'acl get'"
        assert error_call.args[0].status_code == constant.ERROR_UNSUPPORTED_COMMAND

    # endregion
    def test_acls_get_onelake_failure(
        self,
        item_factory,
        mock_fab_logger_log_error,
        cli_executor: CLIExecutor,
    ):
        # Execute command
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        cli_executor.exec_command(f"acl get {lakehouse.full_path}/Files")

        # Assert
        mock_fab_logger_log_error.assert_called()
        assert any(
            "Universal security disabled" in call.args[0]
            for call in mock_fab_logger_log_error.mock_calls
        )

    # endregion

    # region ACL LS
    def test_acls_ls_workspace_success(
        self,
        workspace,
        mock_questionary_print,
        cli_executor: CLIExecutor,
    ):
        # Setup
        role = "member"
        cli_executor.exec_command(
            f"acl set {workspace.full_path} --identity {get_static_data().service_principal.id} --role {role} --force"
        )

        # Execute command
        cli_executor.exec_command(f"acl ls {workspace.full_path}")

        # Assert
        mock_questionary_print.assert_called()
        assert any("acl" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any(
            "Admin" in call.args[0] for call in mock_questionary_print.mock_calls
        )
        assert any("type" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any(
            role in call.args[0].lower() for call in mock_questionary_print.mock_calls
        )

        # -l is not passed, therefore `objectId` and `name` should not be in the output
        assert not any(
            "objectId" in call.args[0] for call in mock_questionary_print.mock_calls
        )
        assert not any(
            "name" in call.args[0] for call in mock_questionary_print.mock_calls
        )

        # Clean up
        cli_executor.exec_command(
            f"acl rm {workspace.full_path} --identity {get_static_data().service_principal.id} --force"
        )

    def test_acls_ls_workspace_long_success(
        self,
        workspace,
        mock_questionary_print,
        cli_executor: CLIExecutor,
    ):
        # Execute command
        cli_executor.exec_command(f"acl ls {workspace.full_path} --long")

        # Assert
        mock_questionary_print.assert_called()
        assert any("acl" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any(
            "Admin" in call.args[0] for call in mock_questionary_print.mock_calls
        )
        assert any("type" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any(
            "identity" in call.args[0] for call in mock_questionary_print.mock_calls
        )

        assert any(
            "objectId" in call.args[0] for call in mock_questionary_print.mock_calls
        )
        assert any("name" in call.args[0] for call in mock_questionary_print.mock_calls)

    # connection
    def test_acls_ls_connection_success(
        self,
        virtual_workspace_item_factory,
        mock_questionary_print,
        cli_executor: CLIExecutor,
    ):
        # Setup
        connection = virtual_workspace_item_factory(VirtualWorkspaceType.CONNECTION)

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        cli_executor.exec_command(f"acl ls {connection.full_path}")

        # Assert
        acls_ls_vws_assestion(mock_questionary_print)

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        cli_executor.exec_command(f"acl ls {connection.full_path} --long")

        # Assert
        acls_ls_vws_assestion(mock_questionary_print, long=True)

    def test_acls_ls_gateway_success(
        self,
        virtual_workspace_item_factory,
        mock_questionary_print,
        cli_executor: CLIExecutor,
    ):
        # Setup
        gateway = virtual_workspace_item_factory(VirtualWorkspaceType.GATEWAY)

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        cli_executor.exec_command(f"acl ls {gateway.full_path}")

        # Assert
        acls_ls_vws_assestion(mock_questionary_print)

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        cli_executor.exec_command(f"acl ls {gateway.full_path} --long")

        # Assert
        acls_ls_vws_assestion(mock_questionary_print, long=True)

    def test_acls_ls_lakehouse_success(
        self,
        item_factory,
        mock_questionary_print,
        cli_executor: CLIExecutor,
    ):
        # Execute command
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        cli_executor.exec_command(f"acl ls {lakehouse.full_path}")

        # Assert
        mock_questionary_print.assert_called()
        assert any("acl" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any("Read" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any(
            "Write" in call.args[0] for call in mock_questionary_print.mock_calls
        )
        assert any(
            "ReShare" in call.args[0] for call in mock_questionary_print.mock_calls
        )
        assert any(
            "Execute" in call.args[0] for call in mock_questionary_print.mock_calls
        )

        assert any("type" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any(
            "identity" in call.args[0] for call in mock_questionary_print.mock_calls
        )

        assert not any(
            "objectId" in call.args[0] for call in mock_questionary_print.mock_calls
        )
        assert not any(
            "name" in call.args[0] for call in mock_questionary_print.mock_calls
        )

    # TODO: API Limitation: Once there's a way to enable UniversalSecurityFeature for the test workspace, update the test.
    def test_acls_ls_onelake_failure(
        self,
        item_factory,
        mock_fab_logger_log_error,
        cli_executor: CLIExecutor,
    ):
        # Execute command
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        cli_executor.exec_command(f"acl ls {lakehouse.full_path}/Files")

        # Assert
        mock_fab_logger_log_error.assert_called()
        assert any(
            "Universal security disabled" in call.args[0]
            for call in mock_fab_logger_log_error.mock_calls
        )

    def test_acls_ls_vws_not_supported_type_failure(
        self,
        virtual_workspace_item_factory,
        mock_questionary_print,
        mock_fab_logger_log_error,
        cli_executor: CLIExecutor,
    ):
        # Setup
        domain = virtual_workspace_item_factory(VirtualWorkspaceType.DOMAIN)
        acl_command_os = "acl dir" if platform.system() == "Windows" else "acl ls"

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        cli_executor.exec_command(f"{acl_command_os} {domain.full_path}")

        # Assert
        mock_fab_logger_log_error.assert_called()
        error_call = mock_fab_logger_log_error.mock_calls[0]
        assert isinstance(error_call.args[0], FabricCLIError)
        assert (
            error_call.args[0].message
            == f"not supported for command '{acl_command_os}'"
        )
        assert error_call.args[0].status_code == constant.ERROR_UNSUPPORTED_COMMAND

    # endregion

    # region ACL SET
    def test_acls_set_workspace_sp_success(
        self,
        workspace,
        mock_questionary_print,
        cli_executor: CLIExecutor,
    ):
        # Execute command
        sp_id = get_static_data().service_principal.id
        role = "member"
        cli_executor.exec_command(
            f"acl set {workspace.full_path} --identity {sp_id} --role {role} --force"
        )

        # Assert
        cli_executor.exec_command(f"acl get {workspace.full_path} --query .")
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called()

        assert sp_id in call_args[0]
        assert "ServicePrincipal" in call_args[0]

        # Clean up
        cli_executor.exec_command(
            f"acl rm {workspace.full_path} --identity {sp_id} --force"
        )

    def test_acls_set_workspace_user_success(
        self,
        workspace,
        mock_questionary_print,
        cli_executor: CLIExecutor,
    ):
        # Execute command
        user = get_static_data().user.id
        userUPN = get_static_data().user.upn
        role = "member"
        cli_executor.exec_command(
            f"acl set {workspace.full_path} --identity {user} --role {role} --force"
        )

        # Assert
        cli_executor.exec_command(f"acl get {workspace.full_path} --query .")
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called()

        assert user in call_args[0]

        # Clean up
        cli_executor.exec_command(
            f"acl rm {workspace.full_path} --identity {userUPN} --force"
        )

    def test_acls_set_workspace_user_override_existing_role_success(
        self,
        workspace,
        mock_questionary_print,
        mock_questionary_confirm,
        cli_executor: CLIExecutor,
    ):
        # Execute command
        user = get_static_data().user.id
        userUPN = get_static_data().user.upn
        role = "member"
        cli_executor.exec_command(
            f"acl set {workspace.full_path} --identity {user} --role {role} --force"
        )

        # Assert
        cli_executor.exec_command(f"acl get {workspace.full_path} --query .")
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called()

        assert user in call_args[0]
        assert role in call_args[0].lower()

        # Override role
        new_role = "viewer"
        cli_executor.exec_command(
            f"acl set {workspace.full_path} --identity {user} --role {new_role} --force"
        )
        mock_questionary_confirm.assert_not_called()  # force is enabled

        # Assert
        cli_executor.exec_command(f"acl get {workspace.full_path} --query .")
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called()

        assert user in call_args[0]
        assert role not in call_args[0].lower()
        assert new_role in call_args[0].lower()

        # Clean up
        cli_executor.exec_command(
            f"acl rm {workspace.full_path} --identity {userUPN} --force"
        )

    def test_acls_set_workspace_without_force_success(
        self, workspace, mock_questionary_confirm, cli_executor: CLIExecutor
    ):
        # Execute command
        sp_id = get_static_data().service_principal.id
        role = "member"
        cli_executor.exec_command(
            f"acl set {workspace.full_path} --identity {sp_id} --role {role}"
        )

        # Assert
        mock_questionary_confirm.assert_called()

    def test_acls_set_workspace_invalid_identity_failure(
        self, workspace, mock_fab_logger_log_error, cli_executor: CLIExecutor
    ):
        # Execute command
        sp_id = str(uuid.uuid4())

        cli_executor.exec_command(
            f"acl set {workspace.full_path} --identity {sp_id} --role member --force"
        )

        # Assert
        # assert excinfo.value.status_code == constant.ERROR_NOT_FOUND

        # Assert
        mock_fab_logger_log_error.assert_called()
        error_call = mock_fab_logger_log_error.mock_calls[0]
        assert isinstance(error_call.args[0], FabricCLIError)
        assert error_call.args[0].status_code == constant.ERROR_NOT_FOUND

    # endregion

    # region ACL RM

    def test_acls_rm_workspace_sp_success(
        self, workspace, mock_questionary_print, cli_executor: CLIExecutor
    ):
        # Setup
        sp_id = get_static_data().service_principal.id
        role = "member"
        cli_executor.exec_command(
            f"acl set {workspace.full_path} --identity {sp_id} --role {role} --force"
        )

        # Assert
        cli_executor.exec_command(f"acl get {workspace.full_path} --query .")
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called()
        assert sp_id in call_args[0]

        # Execute command
        cli_executor.exec_command(
            f"acl rm {workspace.full_path} --identity {sp_id} --force"
        )

        # Assert
        cli_executor.exec_command(f"acl get {workspace.full_path} --query .")
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called()
        assert sp_id not in call_args[0]

    def test_acls_rm_workspace_user_success(
        self, workspace, mock_questionary_print, cli_executor: CLIExecutor
    ):
        # Setup
        user = get_static_data().user.id
        userUPN = get_static_data().user.upn
        role = "member"
        cli_executor.exec_command(
            f"acl set {workspace.full_path} --identity {user} --role {role} --force"
        )

        # Execute command
        cli_executor.exec_command(
            f"acl rm {workspace.full_path} --identity {userUPN} --force"
        )

        # Assert
        cli_executor.exec_command(f"acl get {workspace.full_path} --query .")
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called()
        assert user not in call_args[0]

    def test_acls_rm_workspace_invalid_identity_failure(
        self, workspace, mock_fab_logger_log_error, cli_executor: CLIExecutor
    ):
        # Execute command
        sp_id = str(uuid.uuid4())

        cli_executor.exec_command(
            f"acl rm {workspace.full_path} --identity {sp_id} --force"
        )

        # Assert
        mock_fab_logger_log_error.assert_called()
        error_call = mock_fab_logger_log_error.mock_calls[0]
        assert isinstance(error_call.args[0], FabricCLIError)
        assert error_call.args[0].status_code == constant.ERROR_NOT_FOUND

    # endregion


# region Helper Methods


def acls_ls_vws_assestion(mock_questionary_print, long=False):
    vws_args = ["principalId", "role", "principalType"]

    # Assert
    mock_questionary_print.assert_called()
    assert all(
        any(arg in call.args[0] for call in mock_questionary_print.mock_calls)
        for arg in vws_args
    )

    # if -l is passed, `id` should be in the output
    if long:
        assert any("id" in call.args[0] for call in mock_questionary_print.mock_calls)
    else:
        assert not any(
            "id" in call.args[0] for call in mock_questionary_print.mock_calls
        )


# endregion
