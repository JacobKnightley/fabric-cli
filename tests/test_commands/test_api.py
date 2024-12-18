import json
from unittest.mock import patch
import pytest
import argparse

from fabric_cli.api import fab_api as fab_api
from fabric_cli.core import fab_constant as constant
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError
from tests.test_commands.data.static_test_data import get_static_data


class TestAPI:
    # region ACL GET
    def test_api_get_workspace_success(self, workspace, mock_questionary_print):
        # Execute command
        api("/workspaces", "get")

        # Extract the arguments passed to the mock
        workspace_display_name = workspace.removesuffix(".Workspace")

        # # Assert
        mock_questionary_print.assert_called()
        assert any(
            "Status code: 200" in call.args[0]
            for call in mock_questionary_print.mock_calls
        )
        assert any(
            workspace_display_name in call.args[0]
            for call in mock_questionary_print.mock_calls
        )
        assert all(
            "Headers:" not in call.args[0] for call in mock_questionary_print.mock_calls
        )

    def test_api_add_workspace_role_assignment_show_headers_success(
        self, workspace, mock_questionary_print
    ):
        # Setup
        workspace_id = get_workspace_id(workspace, mock_questionary_print)

        # Execute command
        input = json.dumps(
            {
                "principal": {"id": get_static_data().user.id, "type": "User"},
                "role": "Member",
            }
        )
        api(
            f"/workspaces/{workspace_id}/roleAssignments",
            "post",
            input=input,
            show_headers=True,
        )

        # # Assert
        mock_questionary_print.assert_called()
        assert any(
            "Status code: 201" in call.args[0]
            for call in mock_questionary_print.mock_calls
        )
        assert any(
            get_static_data().user.id in call.args[0]
            for call in mock_questionary_print.mock_calls
        )
        assert any(
            "Member" in call.args[0] for call in mock_questionary_print.mock_calls
        )

        assert any(
            "Headers:" in call.args[0] for call in mock_questionary_print.mock_calls
        )

    def test_api_add_workspace_role_assignment_file_input_success(
        self, workspace, mock_questionary_print, tmp_path
    ):
        # Setup
        workspace_id = get_workspace_id(workspace, mock_questionary_print)
        input = {
            "principal": {
                "id": get_static_data().service_principal.id,
                "type": "ServicePrincipal",
            },
            "role": "Viewer",
        }
        # Create a temporary JSON file
        temp_file = tmp_path / "temp.json"
        with open(temp_file, "w") as file:
            json.dump(input, file)

        api(f"/workspaces/{workspace_id}/roleAssignments", "post", input=str(temp_file))

        # # Assert
        mock_questionary_print.assert_called()
        assert any(
            "Status code: 201" in call.args[0]
            for call in mock_questionary_print.mock_calls
        )
        assert any(
            get_static_data().service_principal.id in call.args[0]
            for call in mock_questionary_print.mock_calls
        )
        assert any(
            "Viewer" in call.args[0] for call in mock_questionary_print.mock_calls
        )

    def test_api_file_input_invalid_json_failure(
        self, workspace, mock_questionary_print, tmp_path
    ):
        # Setup
        workspace_id = get_workspace_id(workspace, mock_questionary_print)
        invalid_json = "random,  string"
        # Create a temporary JSON file
        temp_file = tmp_path / "temp.json"
        with open(temp_file, "w") as file:
            file.write(invalid_json)

        # Execute command
        with pytest.raises(CustomError) as excinfo:
            api(
                f"/workspaces/{workspace_id}/roleAssignments",
                "post",
                input=str(temp_file),
            )

        # Assert
        assert excinfo.value.status_code == constant.ERROR_INVALID_JSON

    def test_api_list_items_with_params_success(
        self, workspace, lakehouse, mock_questionary_print
    ):
        # Setup
        lakehouse_display_name = lakehouse.removesuffix(".Lakehouse")
        workspace_id = get_workspace_id(workspace, mock_questionary_print)

        # Execute command
        api(f"/workspaces/{workspace_id}/items", "get", params="type=report")

        # # Assert
        mock_questionary_print.assert_called()
        assert any(
            "Status code: 200" in call.args[0]
            for call in mock_questionary_print.mock_calls
        )
        assert any(
            lakehouse_display_name not in call.args[0]
            for call in mock_questionary_print.mock_calls
        )


# region Helper Methods
def api(
    endpoint,
    method,
    params=None,
    input=None,
    audience="fabric",
    headers=None,
    show_headers=False,
):
    args = _build_api_args(
        endpoint, method, params, input, audience, headers, show_headers
    )
    fab_api.request_command.__wrapped__(
        args
    )  # __wrapped__ is used to access the original function without the exception handling decorator


def _build_api_args(endpoint, method, params, input, audience, headers, show_headers):
    return argparse.Namespace(
        command="api",
        command_path="api",
        endpoint=endpoint,
        method=method,
        params=params,
        input=[input] if input else None,
        audience=audience,
        headers=headers,
        show_headers=show_headers,
    )


def get_workspace_id(workspace, mock_questionary_print) -> str:
    api("/workspaces", "get")

    # Extract the arguments passed to the mock
    workspace_id = None
    workspace_display_name = workspace.removesuffix(".Workspace")

    for call in mock_questionary_print.mock_calls:
        if workspace_display_name in call.args[0]:
            workspaces_list = json.loads(call.args[0])["value"]
            index = _find_first_index_containing(
                workspaces_list, workspace_display_name
            )
            workspace_id = workspaces_list[index]["id"]

    assert workspace_id is not None
    return workspace_id


def _find_first_index_containing(data, search_text):
    for index, obj in enumerate(data):
        if any(search_text in str(value) for value in obj.values()):
            return index
    raise ValueError(f"Could not find '{search_text}' in the provided data.")


# endregion
