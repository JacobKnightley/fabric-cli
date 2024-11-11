import json, re

from fabric_cli import logger, constant, state_config
from fabric_cli.fs import fab_fs as fs
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.client import fab_api_capacity as capacity_api


COMMAND = "mkdir:"


def exec_command(args, path_type, context):

    context_type_functions = {
        constant.CONTEXT_TYPE_WORKSPACE: lambda: _mkdir_workspace(
            context["workspace_name"], args
        ),
        constant.CONTEXT_TYPE_ITEM: lambda: _mkdir_item(
            context["item_name"], context["workspace_name"], args
        ),
        constant.CONTEXT_TYPE_ONELAKE: lambda: _mkdir_onelake_directory(context, args),
    }

    context_function = context_type_functions.get(context["type"])
    if context_function:
        context_function()


def _mkdir_workspace(workspace_name, args):
    """Create a new workspace with the specified name. Default capacity needed in the config."""

    capacity_id = state_config.get_config(constant.FAB_DEFAULT_CAPACITY_ID)

    if capacity_id is None and args.ws_capacity is None:
        logger.log_error(
            f"{COMMAND} '{constant.FAB_DEFAULT_CAPACITY}' {constant.ERROR_NOT_FOUND}. Use 'config set'"
        )
        return

    if fs.check_if_workspace_exists(workspace_name):
        logger.log_warning(f"{COMMAND} A workspace with the same name exists")
        return

    try:
        ui.print_grey(constant.INFO_MKDIR_CREATING_WORKSPACE)
        ws_name, ws_type = workspace_name.split(".", 1)

        payload = json.dumps(
            {
                "description": "Created by fab",
                "displayName": ws_name,
                "capacityId": capacity_id,
            }
        )

        if args.ws_capacity:
            exists, payload = _add_capacity_to_payload(args, payload)
            if not exists:
                logger.log_warning(
                    f"{COMMAND} '{args.ws_capacity}' not a valid capacity"
                )
                return

        response = workspace_api.create_workspace(args, payload)
        if response.status_code in (200, 201):
            ui.print_done(f"'{workspace_name}' created")
            data = json.loads(response.text)
            workspace_id = data["id"]
            tenant_id = Context().get_tenant_id()

            # Add to mem_store
            mem_store.upsert_workspace_to_cache(
                tenant_id=tenant_id,
                workspace_name=workspace_name,
                workspace_id=workspace_id,
            )
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _mkdir_item(item, workspace_name, args):
    """Create a new item in the specified workspace using item.itemtype."""
    if not _is_supported_for_mkdir(item):
        logger.log_warning(f"{COMMAND} {constant.WARNING_NOT_SUPPORTED_ITEM}")
        return

    if not _is_supported_with_special_characters(item):
        logger.log_warning(f"{COMMAND} {constant.WARNING_INVALID_SPECIAL_CHARACTERS}")
        return

    if fs.check_if_item_exists(workspace_name, item):
        logger.log_warning(f"{COMMAND} An item with the same name exists")
        return

    try:
        tenant_id = Context().get_tenant_id()
        workspace_id = mem_store.get_workspace_id(
            tenant_id=tenant_id, name=workspace_name
        )

        args.ws_id = workspace_id
        item_name, item_type = item.split(".", 1)

        ui.print_grey(f"Creating a new {item_type}...")
        args.item_type = item_type.lower()

        if args.ws_id is not None:
            payload = json.dumps(
                {
                    "description": "Created by fab",
                    "displayName": item_name,
                    "type": item_type,
                }
            )
            payload = _add_type_specific_payload(item, args, payload)
            args.item_uri = types.format_mapping.get(
                types.FabricItemType(item_type), "items"
            )

            response = item_api.create_item(args, payload, item_uri=True)
            if response.status_code in (200, 201):
                ui.print_done(f"'{item}' created")
                data = json.loads(response.text)
                item_id = data["id"]

                # Add to mem_store
                mem_store.upsert_item_to_cache(
                    tenant_id=tenant_id,
                    workspace_id=workspace_id,
                    item_name=item,
                    item_id=item_id,
                )

    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _mkdir_onelake_directory(context, args):
    """Create a new directory in Onelake. Only supported in Lakehouse/Files for now."""

    item = context["item_name"]
    item_name, item_type = item.split(".", 1)

    if types.FabricItemType(item_type) != types.FabricItemType.LAKEHOUSE:
        logger.log_warning(f"{COMMAND} {constant.WARNING_MKDIR_INVALID_ONELAKE}")
        return

    workspace_name = context["workspace_name"]
    workspace_id = context["workspace_id"]
    item_name = context["item_name"]
    item_id = context["item_id"]
    third_part = fs.remove_dotshortcut_from_path_for_onelake(
        context["result"]["third_part"]
    )

    path_name = f"{workspace_name}/{item_name}/{third_part}"
    path_id = f"{workspace_id}/{item_id}/{third_part}"
    pattern = r"(/?Files(?:/[^/]+)*)"

    if re.match(pattern, third_part):

        ui.print_grey(f"Creating a new directory...")
        args.directory = path_id

        response = onelake_api.create_dir(args)

        if response.status_code in (200, 201):
            ui.print_done(f"'{path_name}' created")
    else:
        logger.log_warning(constant.WARNING_MKDIR_INVALID_ONELAKE)


# Utils
def _is_supported_for_mkdir(item):
    item_name, item_type = item.split(".", 1)

    unsupported_types = {
        types.FabricItemType.DASHBOARD,
        types.FabricItemType.PAGINATED_REPORT,
        types.FabricItemType.SQL_ENDPOINT,
        types.FabricItemType.MIRRORED_WAREHOUSE,  # required payload > import
        types.FabricItemType.DATAMART,
        types.FabricItemType.SEMANTIC_MODEL,  # requires payload > import
        types.FabricItemType.REPORT,  # requires payload > import
        types.FabricItemType.KQL_DATABASE,  # requires payload > api, does not support definition
    }

    return types.FabricItemType(item_type) not in unsupported_types


def _is_supported_with_special_characters(item):
    item_name, item_type = item.split(".", 1)

    pattern = r"[^a-zA-Z0-9_]"

    if re.search(pattern, item_name):
        unsupported_types = {
            types.FabricItemType.LAKEHOUSE,
            types.FabricItemType.ML_EXPERIMENT,
            types.FabricItemType.ML_MODEL,
            types.FabricItemType.EVENTSTREAM,
        }

        return types.FabricItemType(item_type) not in unsupported_types
    else:
        return True


def _add_type_specific_payload(item, args, payload):
    payload_dict = json.loads(payload)
    item_name, item_type = item.split(".", 1)
    if types.FabricItemType(item_type) == types.FabricItemType.LAKEHOUSE:
        if args.lh_schema:
            payload_dict["creationPayload"] = {"enableSchemas": True}

    return json.dumps(payload_dict)


def _add_capacity_to_payload(args, payload):
    try:
        payload_dict = json.loads(payload)
        response = capacity_api.list_capacities(args)
        if response.status_code in (200, 201):
            data = json.loads(response.text)
            for item in data.get("value", []):
                if item.get("displayName", "").lower() == args.ws_capacity.lower():
                    payload_dict["capacityId"] = item.get("id")
                    return True, json.dumps(payload_dict)

            return False, json.dumps(payload_dict)
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")
        return
