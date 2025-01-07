import argparse
import os
from unittest.mock import patch
import pytest
from fabric_cli.core.fab_types import ItemType, uri_mapping
import fabric_cli.fs.fab_fs_open as fab_open
import fabric_cli.fs.fab_fs_get as fab_get
from fabric_cli.core import fab_constant as constant
import fabric_cli.core.fab_state_config as state_config
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError
from tests.test_commands.data.static_test_data import get_static_data
from tests.test_commands.processors import generate_random_string
import time
import json


class TestOpen:
    # region Workspace
    def test_open_workspace_success(
        self, workspace, mock_webbrowser_open_new, mock_questionary_print
    ):
        # Setup
        get(workspace.full_path, query="id")
        workspace_id = mock_questionary_print.call_args[0][0]

        # Execute command
        open(workspace.full_path)

        # Assert
        mock_webbrowser_open_new.assert_called_once_with(
            f"{constant.WEB_URI}/{workspace_id}/list?experience={constant.FAB_DEFAULT_EXPERIENCE}"
        )

    # endregion

    # region Item
    def test_open_notebook_success(
        self, item_factory, mock_webbrowser_open_new, mock_questionary_print
    ):
        # Setup
        notebook = item_factory(ItemType.NOTEBOOK)
        get(notebook.full_path, query=".")
        data = json.loads(mock_questionary_print.call_args[0][0])
        item_id = data["id"]
        workspace_id = data["workspaceId"]

        # Execute command
        open(notebook.full_path)

        # Assert
        mock_webbrowser_open_new.assert_called_once_with(
            f"{constant.WEB_URI}/{workspace_id}/{uri_mapping.get(ItemType.NOTEBOOK)}/{item_id}/?experience={constant.FAB_DEFAULT_EXPERIENCE}"
        )

    # endregion


@pytest.fixture(autouse=True, scope="class")
def mock_fab_auth_for_class(vcr_mode):
    """Open command only supported with user authentication"""
    from fabric_cli.utils.fab_auth import FabAuth

    if vcr_mode == "none":
        fab_auth_instance = FabAuth()  # Singleton
        with patch.object(
            fab_auth_instance, "_get_auth_property", return_value="user"
        ) as mock:
            yield mock
    else:
        yield


# region Helper Methods
def open(path):
    args = _build_open_args(path)
    context = handle_context.get_command_context(args.path)
    fab_open.exec_command(args, context)


def _build_open_args(path):
    return argparse.Namespace(
        command="open",
        command_path="open",
        path=path,
    )


def get(path, output=None, query=None, verbose=False):
    args = _build_get_args(path, output, query, verbose)
    context = handle_context.get_command_context(args.path)
    fab_get.exec_command(args, context)


def _build_get_args(path, output=None, query=None, verbose=False):
    return argparse.Namespace(
        command="get",
        acls_command="get",
        command_path="get",
        path=path,
        output=output,
        query=[query] if query else None,
        verbose=verbose,
    )


@pytest.fixture()
def mock_webbrowser_open_new():
    with patch("webbrowser.open_new") as mock:
        yield mock


# endregion
