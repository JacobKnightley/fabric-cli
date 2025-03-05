import argparse
import datetime
import json

import pytest

from fabric_cli.client import fab_api_workspace as workspace_api


@pytest.mark.skip_vcr
class TestCleanupOldWorkspaces:
    # naming convention:
    # "fabriccli_WorkspacePerTestclass_" + str(datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")) + "_",
    WORKSPACE_NAME_PREFIX = "fabriccli_WorkspacePerTestclass_"
    LEGACY_WORKSPACE_NAME_PREFIX = "fabriccli_defaultworkspacepertestclass_"
    HOURS_TO_KEEP = 24
    DATETIME_FORMAT = "%Y-%m-%d-%H-%M-%S"

    def test_cleanup_old_workspaces(self):
        args = argparse.Namespace()
        existing_workspaces = json.loads(workspace_api.list_workspaces(args).text)[
            "value"
        ]
        keep_start_time = datetime.datetime.now() - datetime.timedelta(
            hours=self.HOURS_TO_KEEP
        )
        for workspace in existing_workspaces:
            if workspace_should_be_removed(workspace, keep_start_time):
                remove_workspace(workspace)


def workspace_should_be_removed(workspace, keep_start_time):
    try:
        workspace_name = str(workspace["displayName"])
        if workspace_name.startswith(
            TestCleanupOldWorkspaces.LEGACY_WORKSPACE_NAME_PREFIX
        ):
            # Legacy workspace - no creation timestamp in the naming convention
            return False

        if workspace_name.startswith(TestCleanupOldWorkspaces.WORKSPACE_NAME_PREFIX):
            parts = workspace_name.split("_")
            creation_datetime_str = parts[2]
            creation_datetime = datetime.datetime.strptime(
                creation_datetime_str, TestCleanupOldWorkspaces.DATETIME_FORMAT
            )
            if creation_datetime < keep_start_time:
                return True
        return False
    except Exception as e:
        return False


def remove_workspace(workspace):
    print(f'going to remove workspace {workspace["displayName"]} ({workspace["id"]})')
    args = argparse.Namespace()
    args.ws_id = workspace["id"]
    args.name = workspace["displayName"]
    workspace_api.delete_workspace(args, bypass_confirmation=True)
