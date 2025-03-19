import argparse
import json

import pytest

from fabric_cli.commands.api import fab_api
from fabric_cli.core import fab_constant as constant
from fabric_cli.core.fab_exceptions import FabricCLIError
from fabric_cli.core.fab_types import ItemType
from tests.test_commands.data.static_test_data import get_static_data


class TestAPI:
    # region ACL GET
    def test_api_get_workspace_success(self, workspace, mock_questionary_print):
        # Execute command
        api("/workspaces", "get")

        # # Assert
        mock_questionary_print.assert_called_once()
        assert '"status_code": 200,' in mock_questionary_print.mock_calls[0].args[0]
        assert workspace.display_name in mock_questionary_print.mock_calls[0].args[0]
        assert "headers:" not in mock_questionary_print.mock_calls[0].args[0]

    def test_api_add_workspace_role_assignment_show_headers_success(
        self, workspace, mock_questionary_print
    ):
        # Setup
        workspace_id = get_workspace_id(workspace.name, mock_questionary_print)
        mock_questionary_print.reset_mock()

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
        mock_questionary_print.assert_called_once()
        assert '"status_code": 201,' in mock_questionary_print.mock_calls[0].args[0]
        assert get_static_data(
        ).user.id in mock_questionary_print.mock_calls[0].args[0]
        assert "Member" in mock_questionary_print.mock_calls[0].args[0]
        assert '"headers":' in mock_questionary_print.mock_calls[0].args[0]

    def test_api_add_workspace_role_assignment_file_input_success(
        self, workspace, mock_questionary_print, tmp_path
    ):
        # Setup
        workspace_id = get_workspace_id(workspace.name, mock_questionary_print)
        mock_questionary_print.reset_mock()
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

        api(f"/workspaces/{workspace_id}/roleAssignments",
            "post", input=str(temp_file))

        # # Assert
        mock_questionary_print.assert_called_once()
        assert '"status_code": 201,' in mock_questionary_print.mock_calls[0].args[0]
        assert get_static_data(
        ).service_principal.id in mock_questionary_print.mock_calls[0].args[0]
        assert "Viewer" in mock_questionary_print.mock_calls[0].args[0]

    def test_api_file_input_invalid_json_failure(
        self, workspace, mock_questionary_print, tmp_path
    ):
        # Setup
        workspace_id = get_workspace_id(workspace.name, mock_questionary_print)
        mock_questionary_print.reset_mock()
        invalid_json = "random,  string"
        # Create a temporary JSON file
        temp_file = tmp_path / "temp.json"
        with open(temp_file, "w") as file:
            file.write(invalid_json)

        # Execute command
        with pytest.raises(FabricCLIError) as excinfo:
            api(
                f"/workspaces/{workspace_id}/roleAssignments",
                "post",
                input=str(temp_file),
            )

        # Assert
        assert excinfo.value.status_code == constant.ERROR_INVALID_JSON

    def test_api_list_items_with_params_success(
        self, workspace, item_factory, mock_questionary_print
    ):
        # Setup
        lakehouse = item_factory(ItemType.LAKEHOUSE)
        workspace_id = get_workspace_id(workspace.name, mock_questionary_print)
        mock_questionary_print.reset_mock()

        # Execute command
        api(f"/workspaces/{workspace_id}/items", "get")

        # # Assert
        mock_questionary_print.assert_called_once()
        assert '"status_code": 200,' in mock_questionary_print.mock_calls[0].args[0]
        assert lakehouse.display_name in mock_questionary_print.mock_calls[0].args[0]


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
        query=None,
    )


def get_workspace_id(workspace, mock_questionary_print) -> str:
    api("/workspaces", "get")

    # Extract the arguments passed to the mock
    workspace_id = None
    workspace_display_name = workspace.removesuffix(".Workspace")

    for call in mock_questionary_print.mock_calls:
        if workspace_display_name in call.args[0]:
            workspaces_list = json.loads(call.args[0])['text']['value']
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
