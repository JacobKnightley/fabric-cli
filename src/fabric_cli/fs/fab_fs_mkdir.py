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
from fabric_cli.client import fab_api_domain as domain_api
from fabric_cli.client import fab_api_connection as connection_api
from fabric_cli.client import fab_api_gateway as gateway_api
from fabric_cli.client import fab_api_sparkpool as sparkpool_api
from fabric_cli.client import fab_api_managedIdentity as managed_identity_api
from fabric_cli.client import (
    fab_api_managedPrivateEndpoint as managed_private_endpoint_api,
)
from fabric_cli.client import fab_api_subscriptions as subscriptions_api
from fabric_cli.client import fab_api_vnet as vnet_api


def exec_command(args, context: FabricElement):

    args.params = utils.get_dict_from_params(args.params, max_depth=-1)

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
        case VirtualWorkspaceItemType.DOMAIN:
            _mkdir_domain(virtual_ws_item, args)
        case VirtualWorkspaceItemType.CONNECTION:
            _mkdir_connection(virtual_ws_item, args)
        case VirtualWorkspaceItemType.GATEWAY:
            _mkdir_gateway(virtual_ws_item, args)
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


def _validate_credential_params(cred_type, provided_cred_params):
    # Documented credential types: https://learn.microsoft.com/en-us/rest/api/fabric/core/connections/create-connection?tabs=HTTP#credentialtype
    ignored_params = []
    params = {}
    match cred_type:
        case "Anonymous" | "WindowsWithoutImpersonation" | "WorkspaceIdentity":
            param_keys = []
        case "Basic" | "Windows":
            param_keys = ["username", "password"]
        case "Key":
            param_keys = ["key"]
        case "OAuth2":
            raise CustomError(
                "OAuth2 credential type is not supported.",
                fab_constant.ERROR_NOT_SUPPORTED,
            )
        case "ServicePrincipal":
            param_keys = [
                "servicePrincipalClientId",
                "servicePrincipalSecret",
                "tenantId",
            ]
        case "SharedAccessSignature":
            param_keys = ["token"]
        case _:
            utils_ui.print_warning(
                f"Unsupported credential type {cred_type}. Skipping validation"
            )

    missing_params = [key for key in param_keys if key not in provided_cred_params]
    if len(missing_params) > 0:
        raise CustomError(
            f"Missing parameters for credential type {cred_type}: {missing_params}",
            fab_constant.ERROR_INVALID_INPUT,
        )

    ignored_params = [key for key in provided_cred_params if key not in param_keys]
    if len(ignored_params) > 0:
        utils_ui.print_warning(
            f"Ignoring unsupported parameters for credential type {cred_type}: {ignored_params}"
        )

    for key in param_keys:
        params[key] = provided_cred_params[key]

    return params


def _get_connection_config_from_params(payload, con_type, con_type_def, params):
    connection_request = payload

    # Get and set Privacy Level
    supported_privacy_levels = ["None", "Organizational", "Private", "Public"]
    privacy_level = params.get("privacyLevel", "None")
    if privacy_level not in supported_privacy_levels:
        raise CustomError(
            f"Invalid privacy level. Supported privacy levels are {supported_privacy_levels}",
            fab_constant.ERROR_INVALID_INPUT,
        )
    connection_request["privacyLevel"] = privacy_level

    # Check and build the connection details
    # "connectionDetails": {
    #   "type": "SQL",
    #   "creationMethod": "SQL",
    #   "parameters": [
    #     {
    #       "dataType": "Text",
    #       "name": "server",
    #       "value": "contoso.database.windows.net"
    #     },
    #     {
    #       "dataType": "Text",
    #       "name": "database",
    #       "value": "sales"
    #     }
    #   ]
    # }
    if not params.get("connectionDetails"):
        raise CustomError(
            "Connection details are required", fab_constant.ERROR_INVALID_INPUT
        )
    provided_params = params.get("connectionDetails").get("parameters")
    if not params.get("connectionDetails").get("creationMethod"):
        # We default to pick the first creation method that matches the provided parameters
        creation_method = next(
            (
                item
                for item in con_type_def["creationMethods"]
                if all(
                    k["name"]
                    in params.get("connectionDetails").get("parameters").keys()
                    for k in item["parameters"]
                )
            ),
            None,
        )
    else:
        provided_method = params.get("connectionDetails").get("creationMethod")
        creation_method = next(
            (
                item
                for item in con_type_def["creationMethods"]
                if item["name"].lower() == provided_method.lower()
            ),
            None,
        )

    if creation_method is None:
        supported_creation_methods = [
            m["name"] for m in con_type_def["creationMethods"]
        ]
        raise CustomError(
            f"Invalid creation method. Supported creation methods for {con_type} are {supported_creation_methods}",
            fab_constant.ERROR_INVALID_INPUT,
        )

    parsed_params = []
    for param in creation_method["parameters"]:
        p_name = param["name"]
        if p_name not in provided_params and param["required"]:
            c_method = creation_method["name"]
            raise CustomError(
                f"Missing parameter {p_name} for creation method {c_method}",
                fab_constant.ERROR_INVALID_INPUT,
            )
        if p_name in provided_params:
            parsed_params.append(
                {
                    "dataType": param["dataType"],
                    "name": p_name,
                    "value": provided_params[p_name],
                }
            )
    for param in provided_params:
        if param not in [p["name"] for p in creation_method["parameters"]]:
            c_method = creation_method["name"]
            utils_ui.print_warning(
                f"Parameter {param} is not used by the creation method {c_method} and will be ignored"
            )

    connection_request["connectionDetails"] = {
        "type": con_type,
        "creationMethod": creation_method["name"],
        "parameters": parsed_params,
    }

    # Check that the provided credential type is supported by the connection type
    # Format:
    # "credentialDetails": {
    #   "credentialType": "Basic",
    #   "singleSignOnType": "None",
    #   "connectionEncryption": "NotEncrypted",
    #   "skipTestConnection": false,
    #   "credentials": {
    #     "credentialType": "Basic",
    #     "username": "admin",
    #     "password": "********"
    #   }
    # }
    if not params.get("credentialDetails"):
        raise CustomError(
            "Credential details are required", fab_constant.ERROR_INVALID_INPUT
        )
    provided_cred_type = params.get("credentialDetails").get("type")
    if not provided_cred_type:
        raise CustomError(
            "Credential type is required", fab_constant.ERROR_INVALID_INPUT
        )
    cred_type = next(
        (
            item
            for item in con_type_def["supportedCredentialTypes"]
            if item.lower() == provided_cred_type.lower()
        ),
        None,
    )
    if cred_type is None:
        sup_cred_types = con_type_def["supportedCredentialTypes"]
        raise CustomError(
            f"Invalid credential type. Supoported Credentials for {con_type} are {sup_cred_types}",
            fab_constant.ERROR_INVALID_INPUT,
        )
    provided_cred_params = params.get("credentialDetails", {})
    provided_cred_params.pop("type")
    # Get the single sign on type, use None as default
    singleSignOnType = provided_cred_params.get("singleSignOnType", "None")
    # Remove if present
    if "singleSignOnType" in provided_cred_params:
        provided_cred_params.pop("singleSignOnType")
    # Any as default (first tries Encrypted and fallbacks to NotEncrypted)
    encryption = provided_cred_params.get("connectionEncryption", "Any")
    if "connectionEncryption" in provided_cred_params:
        provided_cred_params.pop("connectionEncryption")
    skipTestConnection = provided_cred_params.get("skipTestConnection", False)
    if "skipTestConnection" in provided_cred_params:
        provided_cred_params.pop("skipTestConnection")

    connection_params = _validate_credential_params(cred_type, provided_cred_params)

    connection_request["credentialDetails"] = {
        "singleSignOnType": singleSignOnType,
        "connectionEncryption": encryption,
        "skipTestConnection": skipTestConnection,
        "credentials": connection_params,
    }
    connection_request["credentialDetails"]["credentials"]["credentialType"] = cred_type

    return connection_request


def _mkdir_connection(connection: VirtualWorkspaceItem, args):

    # Params
    required_params = [
        "connectionDetails.type",
        "connectionDetails.parameters.*",
        "credentialDetails.type",
        "credentialDetails.*",
    ]
    optional_params = [
        "gateway|gatewayId",
        "privacyLevel",
        "description",
        "connectionDetails.creationMethod",
        "credentialDetails.singleSignOnType",
        "credentialDetails.connectionEncryption",
        "credentialDetails.skipTestConnection",
    ]

    if _show_params_desc(
        args.params,
        connection.get_item_type(),
        required_params=required_params,
        optional_params=optional_params,
    ):
        return

    if args.params.get("gateway"):
        # Get the gateway id from the gateway name
        gateway_name = args.params.get("gateway")
        if not gateway_name.endswith(".Gateway"):
            gateway_name = f"{gateway_name}.Gateway"
        gateway = handle_context.get_command_context(f"/.gateways/{gateway_name}")
        args.params["gatewayId"] = gateway.get_id()

    if args.params.get("gatewayId"):
        gateway_id = args.params.get("gatewayId")
        args.id = gateway_id
        response = gateway_api.get_gateway(args)
        if response.status_code != 200:
            raise CustomError(
                f"Gateway with id {gateway_id} not found",
                fab_constant.ERROR_NOT_FOUND,
            )
        body = json.loads(response.text)
        match body.get("type"):
            case "OnPremisesGateway" | "OnPremisesGatewayPersonal":
                connectivityType = "OnPremisesGateway"
            case "VirtualNetwork":
                connectivityType = "VirtualNetworkGateway"
            case _ as x:
                raise CustomError(
                    f"Gateway type {x} not supported", fab_constant.ERROR_NOT_SUPPORTED
                )
    else:
        gateway_id = None
        connectivityType = "ShareableCloud"

    if gateway_id:
        # Modify params to obtain the gatewayId
        args.request_params = {"gatewayId": gateway_id}

    response = connection_api.list_supported_connection_types(args)
    if response.status_code != 200:
        raise CustomError(
            "Failed to list supported connection types",
            fab_constant.ERROR_NOT_SUPPORTED,
        )
    args.request_params = {}

    supp_con_types = json.loads(response.text)["value"]
    con_type = args.params.get("connectionDetails", {}).get("type")
    if con_type is None:
        raise CustomError(
            "Connection type is required", fab_constant.ERROR_INVALID_INPUT
        )

    con_type_def = next(
        (item for item in supp_con_types if item["type"].lower() == con_type.lower()),
        None,
    )

    # Base payload
    payload = {
        "description": "Created by fab",
        "displayName": connection.get_short_name(),
        "connectivityType": connectivityType,
    }
    if gateway_id:
        payload["gatewayId"] = gateway_id

    payload = _get_connection_config_from_params(
        payload, con_type, con_type_def, args.params
    )

    json_payload = json.dumps(payload)

    response = connection_api.create_connection(args, payload=json_payload)

    if response.status_code in (200, 201):
        utils_ui.print_done(f"'{connection.get_name()}' created")
        data = json.loads(response.text)
        connection._id = data["id"]

        # Add to mem_store
        utils_mem_store.upsert_connection_to_cache(connection)


# Virtual Workspace Items - Domain


def _mkdir_domain(domain: VirtualWorkspaceItem, args):

    optional_params = ["description", "parentDomainId"]
    if _show_params_desc(
        args.params, domain.get_item_type(), optional_params=optional_params
    ):
        return

    fab_logger.log_warning("Requires Fabric admin role to create")
    utils_ui.print_grey(f"Creating a new Domain...")

    payload = {"displayName": f"{domain.get_short_name()}"}

    optional_payload = {}
    for key in optional_params:
        if args.params.get(key):
            # Convert name to id
            if key == "parentDomainId":
                value = utils_mem_store.get_domain_id(
                    domain.get_tenant(), args.params[key]
                )
            else:
                value = args.params[key]
            optional_payload[key] = value
    payload.update(optional_payload)

    json_payload = json.dumps(payload)

    response = domain_api.create_domain(args, payload=json_payload)
    if response.status_code in (200, 201):
        utils_ui.print_done(f"'{domain.get_name()}' created")
        data = json.loads(response.text)

        domain._id = data["id"]

        # Add to mem_store
        utils_mem_store.upsert_domain_to_cache(domain)


def _find_vnet_subnet(vnet_name, subnet_name) -> tuple:
    args = type("", (), {})()
    subscriptions = subscriptions_api.list_subscriptions_azure(args)
    if subscriptions.status_code != 200:
        raise CustomError("Failed to list subscriptions", fab_constant.ERROR_NOT_FOUND)
    subscriptions = json.loads(subscriptions.text)["value"]
    for sub in subscriptions:
        sub_id = sub["id"].split("/")[-1]
        sub_name = sub["displayName"]
        _args = type("", (), {})()
        _args.subscription_id = sub_id
        vnet_req = vnet_api.list_vnets_azure(_args)
        vnets = json.loads(vnet_req.text)["value"]
        vnet = next(
            (item for item in vnets if item["name"].lower() == vnet_name.lower()),
            None,
        )
        if vnet:
            # Check if the subnet exists
            subnets = vnet["properties"]["subnets"]
            subnet = next(
                (
                    item
                    for item in subnets
                    if item["name"].lower() == subnet_name.lower()
                ),
                None,
            )
        if vnet and subnet:
            # TODO: Add support for adding subnet delegation to Microsoft.PowerPlatform/vnetaccesslinks if missing
            subnet_id = subnet["id"]
            rg_name = subnet_id.split("/")[4]
            return sub_id, rg_name

    return None, None


def _mkdir_gateway(gateway: VirtualWorkspaceItem, args):

    # Params
    required_params = [
        "capacity|capacityId",
        "virtualNetworkName",
        "subnetName",
    ]
    optional_params = [
        "inactivityMinutesBeforeSleep",  # Default: 30
        "numberOfMemberGateways",  # Default: 1
        "subscriptionId",
        "resourceGroupName",
    ]

    if _show_params_desc(
        args.params,
        gateway.get_item_type(),
        required_params=required_params,
        optional_params=optional_params,
    ):
        return

    utils_ui.print_grey(f"Creating a new Gateway...")

    if args.params.get("capacity"):
        # Get the capacity id from the capacity name
        capacity_name = args.params.get("capacity")
        if not capacity_name.endswith(".Capacity"):
            capacity_name = f"{capacity_name}.Capacity"
        capacity = handle_context.get_command_context(f"/.capacities/{capacity_name}")
        args.params["capacityId"] = capacity.get_id()

    if not args.params.get("capacityId"):
        raise CustomError(
            "Capacity Name or ID is required", fab_constant.ERROR_INVALID_INPUT
        )

    if not args.params.get("virtualNetworkName") or not args.params.get("subnetName"):
        raise CustomError(
            "Virtual Network and Subnet Name is required",
            fab_constant.ERROR_INVALID_INPUT,
        )

    if not args.params.get("subscriptionId"):
        vnet = args.params.get("virtualNetworkName")
        subnet = args.params.get("subnetName")
        sub_id, rg_name = _find_vnet_subnet(vnet, subnet)
        utils_ui.print_grey(
            f"Found Subnet '{vnet}/{subnet}' in Subscription '{sub_id}' and Resource Group '{rg_name}'"
        )
        args.params["subscriptionId"] = sub_id
        args.params["resourceGroupName"] = rg_name

    if not args.params.get("subscriptionId") or not args.params.get(
        "resourceGroupName"
    ):
        raise CustomError(
            "Subscription ID and Resource Group Name is required",
            fab_constant.ERROR_INVALID_INPUT,
        )

    vnet_res = {
        "subscriptionId": args.params.get("subscriptionId"),
        "resourceGroupName": args.params.get("resourceGroupName"),
        "virtualNetworkName": args.params.get("virtualNetworkName"),
        "subnetName": args.params.get("subnetName"),
    }

    payload = {
        # "description": "Created by fab",
        "displayName": gateway.get_short_name(),
        "capacityId": args.params.get("capacityId"),
        "inactivityMinutesBeforeSleep": args.params.get(
            "inactivityMinutesBeforeSleep", 30
        ),
        "numberOfMemberGateways": args.params.get("numberOfMemberGateways", 1),
        "type": "VirtualNetwork",
        "virtualNetworkAzureResource": vnet_res,
    }

    response = gateway_api.create_gateway(args, payload=json.dumps(payload))
    if response.status_code in (200, 201):
        utils_ui.print_done(f"'{gateway.get_name()}' created")
        data = json.loads(response.text)
        gateway._id = data["id"]

        # Add to mem_store
        utils_mem_store.upsert_gateway_to_cache(gateway)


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


def _get_params_per_item_type(item: Item):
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
