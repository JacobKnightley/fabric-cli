import re

from fabric_cli import constant
from fabric_cli.context import Context, HierarchyLevel, PathType
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.utils import fab_itemtype
from fabric_cli.utils.fab_auth import FabAuth

from collections import deque


def get_command_context(local_path, raise_error=True):
    """Get the context of the command based on the path and the context.
    Args:
        local_path (str): The path provided in the command.
    Returns:
        dict: The context of the command.
    """
    # Check if the path is an array, and if true join it using whitespace
    if isinstance(local_path, list):
        local_path = " ".join(local_path).strip("\"'")

    if local_path.startswith("/"):
        # Handle absolute path
        path_type = PathType.ABSOLUTE
        path = local_path
    elif local_path == "~" or local_path.startswith("~/"):
        # Handle relative path (from home directory)
        path_type = PathType.RELATIVE
        path = local_path.replace("~", f"/{get_personal_workspace_name()}", 1)
    else:
        # Handle relative path (from current context)
        path_type = PathType.RELATIVE
        path = get_context_path() + local_path

    # Strip the / at the end of the path
    path = path.rstrip("/")

    local_context = process_absolute_path(path, raise_error)

    return path_type, local_context


def process_path_part(path_parts, context: deque, raise_error=True):
    """Process the path parts and determine the context"""

    if not path_parts:
        return context.pop()

    path_part = path_parts.popleft()
    cur_ctxt = context[-1]
    tenant_id = mem_store.get_tenant_id()

    match path_part:
        case "..":
            if cur_ctxt["type"] != "tenant":
                context.pop()
            return process_path_part(path_parts, context, raise_error)
        case "." | "":
            return process_path_part(path_parts, context, raise_error)
        case x if re.match("\\.\\.\\.+", x):
            raise CustomError("Invalid path", constant.ERROR_INVALID_PATH)
        case _:  # Default case
            match cur_ctxt["type"]:
                case "tenant":
                    workspace_name = val_and_norm_workspace_name(path_part)
                    try:
                        workspace_id = mem_store.get_workspace_id(
                            tenant_id, workspace_name
                        )
                    except CustomError as e:
                        if (
                            not (raise_error)
                            and e.status_code == constant.ERROR_NOT_FOUND
                        ):
                            workspace_id = None
                        else:
                            raise e
                    context.append(
                        {
                            "type": "workspace",
                            "workspace_name": workspace_name,
                            "workspace_id": workspace_id,
                            "path": f"/{workspace_name}",
                        }
                    )
                    return process_path_part(path_parts, context, raise_error)
                case "workspace":
                    ws_id = cur_ctxt["workspace_id"]
                    if ws_id is None:
                        raise CustomError(
                            f"Workspace not found: {cur_ctxt['workspace_name']}",
                            constant.ERROR_NOT_FOUND,
                        )
                    item_name = val_and_norm_item_name(path_part)
                    try:
                        item_id = mem_store.get_item_id(tenant_id, ws_id, item_name)
                    except CustomError as e:
                        if (
                            not (raise_error)
                            and e.status_code == constant.ERROR_NOT_FOUND
                        ):
                            item_id = None
                        else:
                            raise e
                    context.append(
                        {
                            "type": "item",
                            "workspace_name": cur_ctxt["workspace_name"],
                            "workspace_id": ws_id,
                            "item_name": item_name,
                            "item_id": item_id,
                            "path": f"{cur_ctxt['path']}/{item_name}",
                        }
                    )
                    return process_path_part(path_parts, context, raise_error)
                case "item":
                    # TODO: Validate item type
                    ws_id = cur_ctxt["workspace_id"]
                    item_id = cur_ctxt["item_id"]
                    # if item_id is None:
                    #     raise CustomError(
                    #         f"Item not found: {cur_ctxt['item_name']}",
                    #         constant.ERROR_NOT_FOUND,
                    #     )
                    result = {}
                    result["third_part"] = f"{path_part}/" + "/".join(path_parts)
                    return {
                        "type": "onelake",
                        "workspace_name": cur_ctxt["workspace_name"],
                        "workspace_id": ws_id,
                        "item_name": cur_ctxt["item_name"],
                        "item_id": item_id,
                        "item_path": cur_ctxt["path"],
                        "result": result,
                        "path": f"{cur_ctxt['path']}/{path_part}",
                    }


def process_absolute_path(path, raise_error=True):
    """Process absolute path and return the corresponding context (tenant, workspace, item)."""
    path_parts = deque(path.split("/"))

    context_stack = deque(maxlen=len(path_parts))

    context_stack.append({"type": "tenant", "path": "/"})

    local_context = process_path_part(path_parts, context_stack, raise_error)

    return local_context


def print_context():
    """Print the current context."""
    context = Context().print_context()


def get_context_path():
    """Get the path based on the current context."""
    match Context().get_context_type():
        case HierarchyLevel.TENANT:
            return "/"
        case HierarchyLevel.WORKSPACE:
            workspace = Context().get_workspace()
            workspace_name = workspace.get("name")
            return f"/{workspace_name}/"
        case HierarchyLevel.ITEM:
            workspace_name = Context().get_item_parent_name()
            item_name = Context().get_item_name()
            return f"/{workspace_name}/{item_name}/"
    return None


def val_and_norm_workspace_name(workspace_name):
    """Normalize the workspace name."""
    # Workspace name should be in the format <name>.Workspace
    # Workspace name can only contain alphanumeric characters, spaces, underscores, and hyphens
    # Workspace name should not end with a space
    pattern = r"^([a-zA-Z0-9 _-]+[a-zA-Z0-9_-]+)\.(Workspace|Personal)$"
    match = re.match(pattern, workspace_name, re.IGNORECASE)
    if match:
        # Capitalize the first letter of the workspace type
        return f"{match.group(1)}.{ match.group(2).capitalize()}"
    else:
        raise CustomError(
            f"Invalid workspace name '{workspace_name}'",
            constant.WARNING_INVALID_WORKSPACE_NAME,
        )


def val_and_norm_item_name(item_name):
    """Normalize the item name."""
    # Item name should be in the format <name>.<type>
    # Item name can only contain alphanumeric characters, spaces, underscores, and hyphens
    # Item name should not end with a space
    pattern = r"^([a-zA-Z0-9 _-]+[a-zA-Z0-9_-]+)\.([a-zA-Z0-9_-]+)$"
    match = re.match(pattern, item_name, re.IGNORECASE)
    if match:
        try:
            item_type = fab_itemtype.FabricItemType.from_string(match.group(2))
        except ValueError:
            raise CustomError(
                f"Invalid item type '{match.group(2)}'",
                constant.WARNING_INVALID_ITEM_TYPE,
            )
        return f"{match.group(1)}.{item_type}"
    else:
        raise CustomError(
            f"Invalid item name '{item_name}'", constant.WARNING_INVALID_ITEM_NAME
        )


def get_personal_workspace_name():
    """Get the personal workspace name."""
    # Personal workspace name is only available in interactive mode
    if FabAuth().get_auth_mode() == "user":
        # Personal workspace is the only workspace that is not in the format <name>.Workspace but <name>.Personal
        _workspaces = mem_store.get_workspaces(Context().get_tenant_id())
        for _id, _name in _workspaces:
            if _name.lower().endswith(".personal"):
                return _name
        raise CustomError(
            "Personal workspace not found",
            constant.ERROR_NOT_FOUND,
        )
    else:
        raise CustomError(
            "Personal workspace is only available in interactive mode",
            constant.ERROR_INVALID_OPERATION,
        )
