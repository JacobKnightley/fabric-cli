import json
import re

from fabric_cli.core import fab_constant
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Workspace,
    Item,
    OneLakeItem,
    VirtualItem,
    VirtualWorkspaceItem,
)
from fabric_cli.core.fab_types import (
    ItemType,
    VirtualItemType,
    VirtualWorkspaceItemType,
    format_mapping,
)
from fabric_cli.core import fab_state_config
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_mem_store as utils_mem_store
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.client import fab_api_capacity as capacity_api
from fabric_cli.client import fab_api_sparkpool as sparkpool_api


def exec_command(args, context: FabricElement):

    if isinstance(context, Workspace):
        _mkdir_workspace(context, args)
    elif isinstance(context, Item):
        _mkdir_item(context, args)
    elif isinstance(context, VirtualItem):
        _mkdir_virtual_item(context, args)
    elif isinstance(context, VirtualWorkspaceItem):
        _mkdir_virtual_ws_item(context, args)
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


# Virtual Items


def _mkdir_virtual_item(virtual_item: VirtualItem, args):

    if virtual_item.get_id() is not None:
        raise CustomError(
            "An item with the same name exists", fab_constant.ERROR_ALREADY_EXISTS
        )

    match virtual_item.get_item_type():
        case VirtualItemType.SPARK_POOL:
            _mkdir_spark_pool(virtual_item, args)
        case _ as x:
            raise CustomError(
                f"{str(x)} not supported", fab_constant.ERROR_NOT_SUPPORTED
            )


# Virtual Items - Spark Pool


def _mkdir_spark_pool(spark_pool: VirtualItem, args):
    args.ws_id = spark_pool.get_workspace_id()
    utils_ui.print_grey(f"Creating a new Spark Pool...")

    payload = json.dumps(
        {
            "name": f"{spark_pool.get_short_name()}",
            "nodeFamily": "MemoryOptimized",
            "nodeSize": "Small",
            "autoScale": {"enabled": True, "minNodeCount": 1, "maxNodeCount": 2},
            "dynamicExecutorAllocation": {
                "enabled": True,
                "minExecutors": 1,
                "maxExecutors": 1,
            },
        }
    )

    args.ws_id = spark_pool.get_workspace_id()

    response = sparkpool_api.create_spark_pool(args, payload=payload)
    if response.status_code in (200, 201):
        utils_ui.print_done(f"'{spark_pool.get_name()}' created")
        data = json.loads(response.text)
        spark_pool._id = data["id"]

        # Add to mem_store
        utils_mem_store.upsert_spark_pool_to_cache(spark_pool)


# Virtual Workspace Items


def _mkdir_virtual_ws_item(virtual_ws_item: VirtualWorkspaceItem, args):

    if virtual_ws_item.get_id() is not None:
        raise CustomError(
            "An item with the same name exists", fab_constant.ERROR_ALREADY_EXISTS
        )

    match virtual_ws_item.get_item_type():
        case VirtualWorkspaceItemType.CAPACITY:
            _mkdir_capacity(virtual_ws_item, args)
        case _ as x:
            raise CustomError(
                f"{str(x)} not supported", fab_constant.ERROR_NOT_SUPPORTED
            )


# Virtual Workspace Items - Capacity


def _mkdir_capacity(capacity: VirtualWorkspaceItem, args):
    az_subscription_id = fab_state_config.get_config(
        fab_constant.FAB_AZ_SUBSCRIPTION_ID
    )
    az_resource_group = fab_state_config.get_config(fab_constant.FAB_AZ_RESOURCE_GROUP)
    az_default_location = fab_state_config.get_config(
        fab_constant.FAB_AZ_DEFAULT_LOCATION
    )
    az_default_admin = fab_state_config.get_config(fab_constant.FAB_AZ_DEFAULT_ADMIN)
    if az_subscription_id is None:
        raise CustomError(
            "Azure subscription ID is not set. Set it with 'config set fab_az_subscription_id <subscription_id>'",
            fab_constant.ERROR_INVALID_INPUT,
        )
    if az_resource_group is None:
        raise CustomError(
            "Azure resource group is not set. Set it with 'config set fab_az_resource_group <resource_group>'",
            fab_constant.ERROR_INVALID_INPUT,
        )
    if az_default_location is None:
        raise CustomError(
            "Azure default location is not set. Set it with 'config set fab_az_default_location <location>'",
            fab_constant.ERROR_INVALID_INPUT,
        )
    if az_default_admin is None:
        raise CustomError(
            "Azure default admin is not set. Set it with 'config set fab_az_default_admin <admin>'",
            fab_constant.ERROR_INVALID_INPUT,
        )
    utils_ui.print_grey(f"Creating a new Capacity...")

    payload = json.dumps(
        {
            "properties": {
                "administration": {
                    "members": [
                        f"{az_default_admin}",
                    ]
                }
            },
            "sku": {"name": "F2", "tier": "Fabric"},
            "location": f"{az_default_location}",
        }
    )
    args.subscription_id = az_subscription_id
    args.resource_group_name = az_resource_group
    args.name = capacity.get_short_name()
    response = capacity_api.create_capacity(args, payload=payload)
    if response.status_code in (200, 201):
        utils_ui.print_done(f"'{capacity.get_name()}' created")
        data = json.loads(response.text)
        # In here we use a different approach since the id responded by the API is not the same as the id we use in the code
        # The id in the response is the fully qualified azure resource ID for the resource
        # The id in Fabric is the giud of the resource
        # Calling the mem_store method to get the capacity id from the name invalids the cache and performs and API call to the Fabric endpoint to get the GIUD
        capacity._id = utils_mem_store.get_capacity_id(
            capacity.get_tenant(), capacity.get_name()
        )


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
