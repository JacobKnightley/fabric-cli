import json
import re

from fabric_cli.core import fab_constant
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.core.fab_types import ItemType, format_mapping
from fabric_cli.core import fab_state_config
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_mem_store as utils_mem_store
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.client import fab_api_capacity as capacity_api


def exec_command(args, context: FabricElement):

    if isinstance(context, Workspace):
        _mkdir_workspace(context, args)
    elif isinstance(context, Item):
        _mkdir_item(context, args)
    elif isinstance(context, OneLakeItem):
        _mkdir_onelake_directory(context, args)


# Workspaces


def _mkdir_workspace(workspace: Workspace, args):

    default_capacity_id = fab_state_config.get_config(
        fab_constant.FAB_DEFAULT_CAPACITY_ID
    )
    user_provided_capacity_name = args.ws_capacity

    if default_capacity_id is None and user_provided_capacity_name is None:
        raise CustomError(
            f"'{fab_constant.FAB_DEFAULT_CAPACITY}' config is not set or use --wh_capacity"
        )

    if workspace.get_id() is not None:
        raise CustomError(
            "A workspace with the same name exists", fab_constant.ERROR_ALREADY_EXISTS
        )

    utils_ui.print_grey(fab_constant.INFO_MKDIR_CREATING_WORKSPACE)

    payload = json.dumps(
        {
            "description": "Created by fab",
            "displayName": workspace.get_short_name(),
            "capacityId": default_capacity_id,
        }
    )

    if user_provided_capacity_name:
        exists, payload = _add_capacity_to_payload(args, payload)
        if not exists:
            raise CustomError(
                "'{user_provided_capacity_name}' not a valid capacity",
                fab_constant.ERROR_INVALID_INPUT,
            )

    response = workspace_api.create_workspace(args, payload)
    if response.status_code in (200, 201):
        utils_ui.print_done(f"'{workspace.get_name()}' created")
        data = json.loads(response.text)
        workspace._id = data["id"]

        # Add to mem_store
        utils_mem_store.upsert_workspace_to_cache(workspace)


# Items


def _mkdir_item(item: Item, args):

    # TODO support default create for SemanticModel, Report, KQLDatabase, MirroredDB)
    if item.get_id() is not None:
        raise CustomError(
            "An item with the same name exists", fab_constant.ERROR_ALREADY_EXISTS
        )

    args.ws_id = item.get_workspace_id()
    item_name = item.get_short_name()
    item_type = item.get_item_type()

    utils_ui.print_grey(f"Creating a new {item_type}...")
    args.item_type = str(item_type).lower()

    payload = json.dumps(
        {
            "description": "Created by fab",
            "displayName": item_name,
            "type": str(item_type),
        }
    )
    payload = _add_type_specific_payload(item, args, payload)
    args.item_uri = format_mapping.get(item.get_item_type(), "items")

    response = item_api.create_item(args, payload, item_uri=True)
    if response.status_code in (200, 201):
        utils_ui.print_done(f"'{item.get_name()}' created")
        data = json.loads(response.text)
        item._id = data["id"]

        # Add to mem_store
        utils_mem_store.upsert_item_to_cache(item)


# OneLake - Folder


def _mkdir_onelake_directory(onelake: OneLakeItem, args):

    item: Item = onelake.get_parent()
    item_name = item.get_short_name()
    item_type = item.get_item_type()

    if item_type != ItemType.LAKEHOUSE:
        raise CustomError(
            fab_constant.WARNING_MKDIR_INVALID_ONELAKE, fab_constant.ERROR_NOT_SUPPORTED
        )

    local_path = utils.remove_dotshortcut_from_path_for_onelake(
        onelake.get_local_path()
    )

    path_name = onelake.get_path().strip("/")
    path_id = onelake.get_path_id().strip("/")
    pattern = r"(/?Files(?:/[^/]+)*)"

    if re.match(pattern, local_path):

        utils_ui.print_grey(f"Creating a new directory...")
        args.directory = path_id

        response = onelake_api.create_dir(args)

        if response.status_code in (200, 201):
            utils_ui.print_done(f"'{path_name}' created")
    else:
        raise CustomError(
            fab_constant.WARNING_MKDIR_INVALID_ONELAKE, fab_constant.ERROR_NOT_SUPPORTED
        )


# Utils
def _add_type_specific_payload(item: Item, args, payload):
    payload_dict = json.loads(payload)

    if item.get_item_type() == ItemType.LAKEHOUSE:
        if args.lh_schema:
            payload_dict["creationPayload"] = {"enableSchemas": True}

    return json.dumps(payload_dict)


def _add_capacity_to_payload(args, payload):
    payload_dict = json.loads(payload)
    response = capacity_api.list_capacities(args)
    if response.status_code in (200, 201):
        data = json.loads(response.text)
        for item in data.get("value", []):
            if item.get("displayName", "").lower() == args.ws_capacity.lower():
                payload_dict["capacityId"] = item.get("id")
                return True, json.dumps(payload_dict)

    return False, json.dumps(payload_dict)
