import argparse
import os
import uuid

import pytest

import fabric_cli.commands.acls.fab_acls_get as fab_acls_get
import fabric_cli.commands.acls.fab_acls_ls as fab_acls_ls
import fabric_cli.commands.acls.fab_acls_rm as fab_acls_rm
import fabric_cli.commands.acls.fab_acls_set as fab_acls_set
from fabric_cli.core import fab_constant as constant
from fabric_cli.core import fab_handle_context as handle_context
from fabric_cli.core.fab_exceptions import FabricCLIError
from fabric_cli.core.fab_types import ItemType, VirtualWorkspaceType
from tests.test_commands.data.static_test_data import get_static_data


class TestACLs:
    # region ACL GET
    def test_acls_get_workspace_success(self, workspace, mock_questionary_print):
        # Execute command
        acl_get(workspace.full_path)

        # Extract the arguments passed to the mock
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called_once()

        # Assert
        assert "id" in call_args[0]
        assert "principal" in call_args[0]
        assert "role" in call_args[0]
        assert "Admin" not in call_args[0]

    def test_acls_get_workspace_query_role_success(
        self, workspace, mock_questionary_print
    ):
        # Execute command
        acl_get(workspace.full_path, query="[].role")

        # Extract the arguments passed to the mock
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called_once()

        # Assert
        assert "Admin" in call_args[0]
        assert "id" not in call_args[0]

    def test_acls_get_workspace_output_to_file_success(
        self, workspace, mock_questionary_print, tmp_path
    ):
        # Execute command
        acl_get(workspace.full_path, output=tmp_path)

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

    def test_acls_get_lakehouse_success(self, item_factory, mock_questionary_print):
        # Setup
        lakehouse = item_factory(ItemType.LAKEHOUSE)

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        acl_get(lakehouse.full_path)

        # Assert
        mock_questionary_print.assert_called()
        assert any("id" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any(
            "principal" in call.args[0] for call in mock_questionary_print.mock_calls
        )

    # Region vistual workspace
    # connection
    def test_acls_get_connection_success(self, virtual_workspace_item_factory, mock_questionary_print):
        # Setup
        connection = virtual_workspace_item_factory(VirtualWorkspaceType.CONNECTION)

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        # get JSON properties
        acl_get(connection.full_path)

        # Assert
        mock_questionary_print.assert_called()
        assert any("id" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any(
            "principal" in call.args[0] for call in mock_questionary_print.mock_calls
        )
        assert any(
            "role" in call.args[0] for call in mock_questionary_print.mock_calls
        )

        # Reset mock
        mock_questionary_print.reset_mock()

        # query using JMESPath
        acl_get(connection.full_path, query="[*].principal")

        # Assert
        assert any("id" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any(
            "type" in call.args[0] for call in mock_questionary_print.mock_calls
        )

    # gateway
    def test_acls_get_gateway_success(self, virtual_workspace_item_factory, mock_questionary_print):
        # Setup
        gateway = virtual_workspace_item_factory(VirtualWorkspaceType.GATEWAY)

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        # get JSON properties
        acl_get(gateway.full_path)

        # Assert
        mock_questionary_print.assert_called()
        assert any("id" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any(
            "principal" in call.args[0] for call in mock_questionary_print.mock_calls
        )
        assert any(
            "role" in call.args[0] for call in mock_questionary_print.mock_calls
        )

        # Reset mock
        mock_questionary_print.reset_mock()

        # query using JMESPath
        acl_get(gateway.full_path, query="[*].principal")

        # Assert
        assert any("id" in call.args[0] for call in mock_questionary_print.mock_calls)
        assert any(
            "type" in call.args[0] for call in mock_questionary_print.mock_calls
        )

    def test_acls_get_vws_not_supported_type_failure(self, virtual_workspace_item_factory, mock_questionary_print, mock_fab_logger_log_error):
        # Setup
        domain = virtual_workspace_item_factory(VirtualWorkspaceType.DOMAIN)

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        with pytest.raises(FabricCLIError) as ex:
            acl_get(domain.full_path)

         # Assert

        assert ex.value.status_code == constant.ERROR_NOT_SUPPORTED
        assert ex.value.args[0] == "Not supported"

    # endregion
    def test_acls_get_onelake_failure(self, item_factory, mock_fab_logger_log_error):
        # Execute command
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        acl_get(f"{lakehouse.full_path}/Files")

        # Assert
        mock_fab_logger_log_error.assert_called()
        assert any(
            "Universal security disabled" in call.args[0]
            for call in mock_fab_logger_log_error.mock_calls
        )

    # MIG Aitor
    # def test_acls_get_virtual_workspace_item_sparkpools_failure(
    #     self, virtual_item_factory
    # ):
    #     # Setup
    #     sparkpool = virtual_item_factory(VirtualItemContainerType.SPARK_POOL)

    #     # Execute command
    #     with pytest.raises(FabricCLIError) as excinfo:
    #         acl_get(sparkpool.full_path)

    #     # Assert
    #     assert excinfo.value.status_code == constant.ERROR_NOT_SUPPORTED

    # endregion

    # region ACL LS
    def test_acls_ls_workspace_success(self, workspace, mock_questionary_print):
        # Setup
        role = "member"
        acl_set(
            workspace.full_path,
            identity=get_static_data().service_principal.id,
            role=role,
        )

        # Execute command
        acl_ls(workspace.full_path)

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
        acl_rm(workspace.full_path, identity=get_static_data().service_principal.id)

    def test_acls_ls_workspace_long_success(self, workspace, mock_questionary_print):
        # Execute command
        acl_ls(workspace.full_path, long=True)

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
    def test_acls_ls_connection_success(self, virtual_workspace_item_factory, mock_questionary_print):
        # Setup
        connection = virtual_workspace_item_factory(VirtualWorkspaceType.CONNECTION)

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        acl_ls(connection.full_path)
        acls_ls_vws_assestion(mock_questionary_print)
        
        # Reset mock
        mock_questionary_print.reset_mock()
        
        # Execute command
        acl_ls(connection.full_path, long=True)
        acls_ls_vws_assestion(mock_questionary_print, long=True)

    def test_acls_ls_gateway_success(self, virtual_workspace_item_factory, mock_questionary_print):
        # Setup
        gateway = virtual_workspace_item_factory(VirtualWorkspaceType.GATEWAY)

       # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        acl_ls(gateway.full_path)
        acls_ls_vws_assestion(mock_questionary_print)
        
        # Reset mock
        mock_questionary_print.reset_mock()
        
        # Execute command
        acl_ls(gateway.full_path, long=True)
        acls_ls_vws_assestion(mock_questionary_print, long=True)

    def test_acls_ls_lakehouse_success(self, item_factory, mock_questionary_print):
        # Execute command
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        acl_ls(lakehouse.full_path)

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
    def test_acls_ls_onelake_failure(self, item_factory, mock_fab_logger_log_error):
        # Execute command
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        acl_ls(f"{lakehouse.full_path}/Files")

        # Assert
        mock_fab_logger_log_error.assert_called()
        assert any(
            "Universal security disabled" in call.args[0]
            for call in mock_fab_logger_log_error.mock_calls
        )
    
    def test_acls_ls_vws_not_supported_type_failure(self, virtual_workspace_item_factory, mock_questionary_print, mock_fab_logger_log_error):
        # Setup
        domain = virtual_workspace_item_factory(VirtualWorkspaceType.DOMAIN)

        # Reset mock
        mock_questionary_print.reset_mock()

        # Execute command
        with pytest.raises(FabricCLIError) as ex:
            acl_ls(domain.full_path)

         # Assert

        assert ex.value.status_code == constant.ERROR_NOT_SUPPORTED
        assert ex.value.args[0] == "Not supported"

    # MIG Aitor
    # def test_acls_ls_virtual_workspace_item_sparkpools_failure(
    #     self, virtual_item_factory
    # ):
    #     # Setup
    #     sparkpool = virtual_item_factory(VirtualItemContainerType.SPARK_POOL)

    #     with pytest.raises(FabricCLIError) as excinfo:
    #         acl_ls(sparkpool.full_path)

    #     # Assert
    #     assert excinfo.value.status_code == constant.ERROR_NOT_SUPPORTED

    # endregion

    # region ACL SET
    def test_acls_set_workspace_sp_success(self, workspace, mock_questionary_print):
        # Execute command
        sp_id = get_static_data().service_principal.id
        role = "member"
        acl_set(workspace.full_path, identity=sp_id, role=role)

        # Assert
        acl_get(workspace.full_path, query=".")
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called()

        assert sp_id in call_args[0]
        assert "ServicePrincipal" in call_args[0]

        # Clean up
        acl_rm(workspace.full_path, identity=sp_id)

    def test_acls_set_workspace_user_success(self, workspace, mock_questionary_print):
        # Execute command
        user = get_static_data().user.id
        userUPN = get_static_data().user.upn
        role = "member"
        acl_set(workspace.full_path, identity=user, role=role)

        # Assert
        acl_get(workspace.full_path, query=".")
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called()

        assert user in call_args[0]

        # Clean up
        acl_rm(workspace.full_path, identity=userUPN)

    def test_acls_set_workspace_user_override_existing_role_success(
        self, workspace, mock_questionary_print, mock_questionary_confirm
    ):
        # Execute command
        user = get_static_data().user.id
        userUPN = get_static_data().user.upn
        role = "member"
        acl_set(workspace.full_path, identity=user, role=role)

        # Assert
        acl_get(workspace.full_path, query=".")
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called()

        assert user in call_args[0]
        assert role in call_args[0].lower()

        # Override role
        new_role = "viewer"
        acl_set(workspace.full_path, identity=user, role=new_role)
        mock_questionary_confirm.assert_not_called()  # force is enabled

        # Assert
        acl_get(workspace.full_path, query=".")
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called()

        assert user in call_args[0]
        assert role not in call_args[0].lower()
        assert new_role in call_args[0].lower()

        # Clean up
        acl_rm(workspace.full_path, identity=userUPN)

    def test_acls_set_workspace_without_force_success(
        self, workspace, mock_questionary_confirm
    ):
        # Execute command
        sp_id = get_static_data().service_principal.id
        role = "member"
        acl_set(workspace.full_path, identity=sp_id, role=role, force=False)

        # Assert
        mock_questionary_confirm.assert_called()

    # MIG Aitor
    # def test_acls_set_lakehouse_failure(self, item_factory):
    #     # Execute command
    #     lakehouse = item_factory(ItemType.LAKEHOUSE)
    #     sp_id = get_static_data().service_principal.id
    #     role = "member"

    #     with pytest.raises(FabricCLIError) as excinfo:
    #         acl_set(lakehouse.full_path, identity=sp_id, role=role)

    #     # Assert
    #     assert excinfo.value.status_code == constant.ERROR_NOT_SUPPORTED

    def test_acls_set_workspace_invalid_identity_failure(self, workspace):
        # Execute command
        sp_id = str(uuid.uuid4())

        with pytest.raises(FabricCLIError) as excinfo:
            acl_set(workspace.full_path, identity=sp_id, role="member")

        # Assert
        assert excinfo.value.status_code == constant.ERROR_NOT_FOUND

    # endregion

    # region ACL RM

    def test_acls_rm_workspace_sp_success(self, workspace, mock_questionary_print):
        # Setup
        sp_id = get_static_data().service_principal.id
        role = "member"
        acl_set(workspace.full_path, sp_id, role)

        acl_get(workspace.full_path, query=".")

        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called()

        # Assert
        assert sp_id in call_args[0]

        # Execute command
        acl_rm(workspace.full_path, sp_id)

        # Assert
        acl_get(workspace.full_path, query=".")

        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called()

        # Assert
        assert sp_id not in call_args[0]

    def test_acls_rm_workspace_user_success(self, workspace, mock_questionary_print):
        # Setup
        user = get_static_data().user.id
        userUPN = get_static_data().user.upn
        role = "member"
        acl_set(workspace.full_path, identity=user, role=role)

        # Execute command
        acl_rm(workspace.full_path, identity=userUPN)

        # Assert
        acl_get(workspace.full_path, query=".")
        call_args, _ = mock_questionary_print.call_args
        mock_questionary_print.assert_called()

        assert user not in call_args[0]

    def test_acls_rm_workspace_invalid_identity_failure(self, workspace):
        # Execute command
        sp_id = str(uuid.uuid4())

        with pytest.raises(FabricCLIError) as excinfo:
            acl_rm(workspace.full_path, identity=sp_id)

        # Assert
        assert excinfo.value.status_code == constant.ERROR_NOT_FOUND

    # MIG Aitor
    # def test_acls_rm_lakehouse_failure(self, item_factory):
    #     # Execute command
    #     lakehouse = item_factory(ItemType.LAKEHOUSE)
    #     sp_id = get_static_data().service_principal.id

    #     with pytest.raises(FabricCLIError) as excinfo:
    #         acl_rm(lakehouse.full_path, identity=sp_id)

    #     # Assert
    #     assert excinfo.value.status_code == constant.ERROR_NOT_SUPPORTED

    # endregion


# region Helper Methods
def acl_get(path, output=None, query=None):
    args = _build_acl_get_args(path, output, query)
    context = handle_context.get_command_context(args.path)
    fab_acls_get.exec_command(args, context)


def _build_acl_get_args(path, output=None, query=None):
    return argparse.Namespace(
        command="acl",
        acls_command="get",
        command_path="acl get",
        path=path,
        output=output,
        query=[query] if query else None,
    )


def acl_ls(path, long=None):
    args = _build_acl_ls_args(path, long)
    context = handle_context.get_command_context(args.path)
    fab_acls_ls.exec_command(args, context)


def _build_acl_ls_args(path, long=None):
    return argparse.Namespace(
        command="acl", acls_command="ls", command_path="acl ls", path=path, long=long
    )


def acl_set(path, identity, role, force=True):
    args = _build_acl_set_args(path, identity, role, force)
    context = handle_context.get_command_context(args.path)
    fab_acls_set.exec_command(args, context)


def _build_acl_set_args(path, identity, role, force=True):
    return argparse.Namespace(
        command="acl",
        acls_command="set",
        command_path="acl set",
        path=path,
        identity=identity,
        role=role,
        force=force,
    )


def acl_rm(path, identity, force=True):
    args = _build_acl_rm_args(path, identity, force)
    context = handle_context.get_command_context(args.path)
    fab_acls_rm.exec_command(args, context)


def _build_acl_rm_args(path, identity, force=True):
    return argparse.Namespace(
        command="acl",
        acls_command="rm",
        command_path="acl rm",
        path=path,
        identity=identity,
        force=force,
    )

def acls_ls_vws_assestion(mock_questionary_print, long=False):
    vws_args = ["principalId", "role", "principalType"]
   
    #Assert
    mock_questionary_print.assert_called()
    assert all(
            any(arg in call.args[0] for call in mock_questionary_print.mock_calls) for arg in vws_args
        )
   
    # if -l is passed, `id` should be in the output
    if(long):
        assert any(
            "id" in call.args[0] for call in mock_questionary_print.mock_calls
        )
    else:
        assert not any(
            "id" in call.args[0] for call in mock_questionary_print.mock_calls
        )

# endregion
