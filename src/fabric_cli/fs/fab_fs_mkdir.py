import json
import re

from fabric_cli.core import fab_constant, fab_logger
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
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.client import fab_api_capacity as capacity_api
from fabric_cli.client import fab_api_sparkpool as sparkpool_api
from fabric_cli.client import fab_api_managedIdentity as managed_identity_api
from fabric_cli.client import (
    fab_api_managedPrivateEndpoint as managed_private_endpoint_api,
)


def exec_command(args, context: FabricElement):

    args.params = utils.get_dict_from_params(args.params)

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

    # Params
    optional_params = ["capacityName"]
    if _show_params_desc(
        args.params, workspace.get_ws_type(), optional_params=optional_params
    ):
        return

    if workspace.get_id() is not None:
        raise CustomError(
            "A workspace with the same name exists", fab_constant.ERROR_ALREADY_EXISTS
        )

    default_capacity_id = fab_state_config.get_config(
        fab_constant.FAB_DEFAULT_CAPACITY_ID
    )

    _capacity_name = args.params.get("capacityName")
    if _capacity_name:
        _capacity_name = utils.remove_dotshortcut_from_path_for_onelake(
            _capacity_name, ".Capacity"
        )
        capacity = handle_context.get_command_context(
            f"/.capacities/{_capacity_name}.Capacity"
        )
        args.params["capacityId"] = capacity.get_id()
        # Remove the capacityName from the params so it doesn't get sent to the API
        args.params.pop("capacityName")
    else:
        args.params["capacityId"] = default_capacity_id

    if not args.params.get("capacityId"):
        raise CustomError(
            f"Capacity not set. Set it with 'config set fab_default_capacity <capacity_name>' or use -P capacityName=<capacity_name>",
            fab_constant.ERROR_INVALID_INPUT,
        )

    utils_ui.print_grey(fab_constant.INFO_MKDIR_CREATING_WORKSPACE)

    # Remove all unwanted keys from the params
    utils.remove_keys_from_dict(args.params, ["displayName"])

    payload = {
        "description": "Created by fab",
        "displayName": workspace.get_short_name(),
    }
    payload.update(args.params)
    json_payload = json.dumps(payload)

    response = workspace_api.create_workspace(args, json_payload)
    if response.status_code in (200, 201):
        utils_ui.print_done(f"'{workspace.get_name()}' created")
        data = json.loads(response.text)
        workspace._id = data["id"]

        # Add to mem_store
        utils_mem_store.upsert_workspace_to_cache(workspace)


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

    # Params
    optional_params = ["sku"]
    if _show_params_desc(
        args.params, capacity.get_item_type(), optional_params=optional_params
    ):
        return

    try:
        az_default_admin, az_default_location, az_subscription_id, az_resource_group = (
            utils.get_capacity_settings()
        )
    except Exception as e:
        raise e

    utils_ui.print_grey(f"Creating a new Capacity...")

    payload = {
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

    args.subscription_id = az_subscription_id
    args.resource_group_name = az_resource_group
    args.name = capacity.get_short_name()

    # Remove all unwanted keys from the params
    utils.remove_keys_from_dict(args.params, ["properties"])
    if args.params.get("sku"):
        if not args.params.get("sku").get("tier"):
            args.params["sku"]["tier"] = "Fabric"

    payload.update(args.params)
    json_payload = json.dumps(payload)

    response = capacity_api.create_capacity(args, payload=json_payload)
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


# Items


def _mkdir_item(item: Item, args):

    # Params
    optional_params = _get_params_per_item_type(item)
    if _show_params_desc(
        args.params, item.get_item_type(), optional_params=optional_params
    ):
        return

    if item.get_id() is not None:
        raise CustomError(
            "An item with the same name exists", fab_constant.ERROR_ALREADY_EXISTS
        )

    args.ws_id = item.get_workspace_id()
    item_name = item.get_short_name()
    item_type = item.get_item_type()

    utils_ui.print_grey(f"Creating a new {item_type}...")
    args.item_type = str(item_type).lower()

    # Remove all unwanted keys from the params
    utils.remove_keys_from_dict(args.params, ["displayName", "type"])

    payload = {
        "description": "Created by fab",
        "displayName": item_name,
        "type": str(item_type),
    }
    payload = _add_type_specific_payload(item, args, payload)
    json_payload = json.dumps(payload)
    args.item_uri = format_mapping.get(item.get_item_type(), "items")

    response = item_api.create_item(args, json_payload, item_uri=True)
    if response.status_code in (200, 201):
        utils_ui.print_done(f"'{item.get_name()}' created")
        data = json.loads(response.text)
        if data is not None and data.get("id"):
            _item_id = data["id"]
            item._id = _item_id
            # Update the cache with the new item
            utils_mem_store.upsert_item_to_cache(item)
            return _item_id
        else:
            # If the response does not contain an id, invalidate the cache
            utils_mem_store.invalidate_item_cache(item.get_workspace())
            return None


# Virtual Items


def _mkdir_virtual_item(virtual_item: VirtualItem, args):

    if virtual_item.get_id() is not None:
        raise CustomError(
            "An item with the same name exists", fab_constant.ERROR_ALREADY_EXISTS
        )

    match virtual_item.get_item_type():
        case VirtualItemType.SPARK_POOL:
            _mkdir_spark_pool(virtual_item, args)
        case VirtualItemType.MANAGED_IDENTITY:
            _mkdir_managed_identity(virtual_item, args)
        case VirtualItemType.MANAGED_PRIVATE_ENDPOINT:
            _mkdir_managed_private_endpoint(virtual_item, args)
        case _ as x:
            raise CustomError(
                f"{str(x)} not supported", fab_constant.ERROR_NOT_SUPPORTED
            )


# Virtual Items - Spark Pool


def _mkdir_spark_pool(spark_pool: VirtualItem, args):

    # Params
    optional_params = [
        "autoScale.maxNodeCount",
        "autoScale.minNodeCount",
        "nodeSize",
    ]
    if _show_params_desc(
        args.params, spark_pool.get_item_type(), optional_params=optional_params
    ):
        return

    utils_ui.print_grey(f"Creating a new Spark Pool...")
    payload = {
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

    # Remove all unwanted keys from the params
    utils.remove_keys_from_dict(args.params, ["displayName"])
    # For autoscale, if only minNodeCount is provided, disable autoscale.
    # If maxNodeCount is provided, enable autoscale.
    if args.params.get("autoScale"):
        args.params["autoScale"]["enabled"] = False
        args.params["autoScale"]["minNodeCount"] = int(
            args.params["autoScale"]["minNodeCount"]
        )
        if args.params.get("autoScale").get("maxNodeCount"):
            args.params["autoScale"]["enabled"] = True
            args.params["autoScale"]["maxNodeCount"] = int(
                args.params["autoScale"]["maxNodeCount"]
            )
        else:
            args.params["autoScale"]["maxNodeCount"] = args.params["autoScale"][
                "minNodeCount"
            ]

    payload.update(args.params)
    json_payload = json.dumps(payload)

    args.ws_id = spark_pool.get_workspace_id()

    response = sparkpool_api.create_spark_pool(args, payload=json_payload)
    if response.status_code in (200, 201):
        utils_ui.print_done(f"'{spark_pool.get_name()}' created")
        data = json.loads(response.text)
        spark_pool._id = data["id"]

        # Add to mem_store
        utils_mem_store.upsert_spark_pool_to_cache(spark_pool)


# Virtual Items - Managed Identity


def _mkdir_managed_identity(managed_identity: VirtualItem, args):

    # Params
    if _show_params_desc(args.params, managed_identity.get_item_type()):
        return

    utils_ui.print_warning(
        "Managed Identity will use the workspace name, provided name is ignored"
    )
    managed_identity._name = managed_identity.get_workspace().get_short_name()
    utils_ui.print_grey(f"Creating a new Managed Identity...")

    args.ws_id = managed_identity.get_workspace_id()

    response = managed_identity_api.provision_managed_identity(args)
    if response.status_code in (200, 201):
        utils_ui.print_done(f"'{managed_identity.get_name()}' created")
        data = json.loads(response.text)
        managed_identity._id = data["servicePrincipalId"]

        # Add to mem_store
        utils_mem_store.upsert_managed_identity_to_cache(managed_identity)


# Virtual Items - Managed Private Endpoint


def _mkdir_managed_private_endpoint(managed_private_endpoint: VirtualItem, args):

    # Params
    required_params = ["targetPrivateLinkResourceId", "targetSubresourceType"]
    if _show_params_desc(
        args.params,
        managed_private_endpoint.get_item_type(),
        required_params=required_params,
    ):
        return

    for mandatory_param in required_params:
        if args.params.get(mandatory_param, None) == None:
            raise CustomError(
                f"Missing mandatory param - '{required_params}'. Please provide using -P/--params.",
                fab_constant.ERROR_INVALID_INPUT,
            )

    utils_ui.print_grey(f"Creating a new Managed Private Endpoint...")

    payload = {
        "name": f"{managed_private_endpoint.get_short_name()}",
        "targetPrivateLinkResourceId": args.params.get("targetPrivateLinkResourceId"),
        "targetSubresourceType": args.params.get("targetSubresourceType"),
        "requestMessage": "Created by fab",
    }

    json_payload = json.dumps(payload)

    args.ws_id = managed_private_endpoint.get_workspace_id()

    response = managed_private_endpoint_api.create_managed_private_endpoint(
        args, payload=json_payload
    )
    if response.status_code in (200, 201):
        utils_ui.print_done(f"'{managed_private_endpoint.get_name()}' created")
        data = json.loads(response.text)
        managed_private_endpoint._id = data["id"]

        # Add to mem_store
        utils_mem_store.upsert_managed_private_endpoint_to_cache(
            managed_private_endpoint
        )


# OneLake - Folder


def _mkdir_onelake_directory(onelake: OneLakeItem, args):

    # Params
    if _show_params_desc(args.params, onelake.get_type()):
        return
    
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

        if local_path.rstrip("/").endswith("Files"):
            raise CustomError(
                fab_constant.WARNING_MKDIR_INVALID_ONELAKE,
                fab_constant.ERROR_NOT_SUPPORTED,
            )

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
    payload_dict = payload

    match item.get_item_type():
        case ItemType.LAKEHOUSE:
            if args.params.get("enableSchemas", "False").lower() == "true":
                payload_dict["creationPayload"] = {"enableSchemas": True}
                args.params.pop("enableSchemas")
        case ItemType.WAREHOUSE:
            payload_dict["creationPayload"] = {
                "defaultCollation": "Latin1_General_100_BIN2_UTF8"
            }
            if args.params.get("enableCaseInsensitive", "False").lower() == "true":
                payload_dict["creationPayload"] = {
                    "defaultCollation": "Latin1_General_100_CI_AS_KS_WS_SC_UTF8"
                }
            if args.params.get("enableCaseSensitive"):
                args.params.pop("enableCaseSensitive")

        case ItemType.KQL_DATABASE:
            _eventhouse_id = args.params.get("eventHouseId")
            if _eventhouse_id:
                payload_dict["creationPayload"] = {
                    "databaseType": "ReadWrite",
                    "parentEventhouseItemId": _eventhouse_id,
                }
            else:
                fab_logger.log_warning(
                    "Requires an EventHouse. Creating one, eventHouseId param not provided"
                )

                # Create a new Event House first
                _eventhouse = Item(
                    f"{item.get_short_name()}_auto",
                    None,
                    item.get_parent(),
                    "EventHouse",
                )
                _eventhouse_id = _mkdir_item(_eventhouse, args)

                payload_dict["creationPayload"] = {
                    "databaseType": "ReadWrite",
                    "parentEventhouseItemId": _eventhouse_id,
                }

    # Add the rest of the params
    if payload_dict.get("creationPayload"):
        payload_dict["creationPayload"].update(args.params)

    return payload_dict


def _get_params_per_item_type(item):
    optional_params = None
    match item.get_item_type():
        case ItemType.LAKEHOUSE:
            optional_params = ["enableSchemas"]
        case ItemType.WAREHOUSE:
            optional_params = ["enableCaseInsensitive"]
        case ItemType.KQL_DATABASE:
            optional_params = ["eventHouseId"]

    return optional_params


def _show_params_desc(params, type, required_params=None, optional_params=None):

    if not params:
        required_params_filtered = [p for p in (required_params or []) if p is not None]
        optional_params_filtered = [p for p in (optional_params or []) if p is not None]

        # Construct the parts of the message conditionally
        required_param_list = "\n  ".join(sorted(required_params_filtered))
        optional_param_list = "\n  ".join(sorted(optional_params_filtered))

        if required_params is None and optional_params is None:
            message_parts = [f"No params for '.{type}'."]
        else:
            message_parts = [
                f"Params for '.{type}'. Use key=value separated by commas.\n"
            ]

            if required_param_list:
                message_parts.append(f"\nRequired params:\n  {required_param_list}")
            if optional_param_list:
                message_parts.append(f"\nOptional params:\n  {optional_param_list}")

        utils_ui.print("".join(message_parts) + "\n")

        return True
    elif params.get("run"):
        return False
