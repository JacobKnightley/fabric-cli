import json, os
import re
from xml.sax.saxutils import escape

from fabric_cli.core import fab_logger
from fabric_cli.core import fab_constant
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Tenant,
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.core.fab_commands import Command
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_shortcuts as shortcut_api
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError


def exec_command(args, context: FabricElement):

    if not (args.force or ui.prompt_confirm()):
        fab_logger.log_warning(
            fab_constant.WARNING_OPERATION_CANCELLED, args.command_path
        )
        return

    if not isinstance(context, OneLakeItem):
        fab_logger.log_warning("Not supported", args.command_path)
        return

    args.directory = context.get_path()
    args.ws_id = context.get_workspace_id()
    args.id = context.get_item_id()
    args.shortcutConflictPolicy = "GenerateUniqueName" if args.force else "Abort"

    if not context.get_local_path().endswith(".Shortcut"):
        raise CustomError(
            "Invalid path. The path must end with '.Shortcut'",
            fab_constant.ERROR_INVALID_PATH,
        )

    full_path = context.get_local_path().replace(".Shortcut", "")

    if (args.target is not None and args.input is not None) or (
        args.target is None and args.input is None
    ):
        raise CustomError(
            "Invalid arguments. Exactly one of --target or --input is required"
        )

    if args.type != "oneLake" and args.target is not None:
        raise CustomError("Invalid arguments. --target is only supported for oneLake")

    args.path, args.name = os.path.split(full_path.rstrip("/"))

    _validate_shortcut_name(args.name)

    if args.target is not None:
        _create_shortcut_from_target(args)
    else:
        try:
            _parse_json(args)
            target_json = json.loads(args.target_json)
        except json.JSONDecodeError:
            raise CustomError("Invalid JSON format", fab_constant.ERROR_INVALID_JSON)
        _create_shortcut_from_json(args, target_json)


def _create_shortcut_from_target(args):
    target_context = handle_context.get_command_context(args.target)

    if not isinstance(target_context, OneLakeItem):
        raise CustomError("Invalid target path", fab_constant.ERROR_INVALID_PATH)

    workspace_id = target_context.get_workspace_id()
    item_id = target_context.get_item_id()
    target_path = target_context.get_local_path()

    target_json = {"workspaceId": workspace_id, "itemId": item_id, "path": target_path}

    _create_shortcut_from_json(args, target_json)


def _create_shortcut_from_json(args, target_json):
    payload = {
        "path": args.path,
        "name": args.name,
        "target": {args.type: target_json},
    }
    response = shortcut_api.create_shortcut(args, payload)
    ui.print_done(f"{args.command_path}: shortcut created \n{response.text}")


# Utils
def _parse_json(args):
    # Helper function to parse the --input argument into a correct json format
    if not args.input:
        return

    # Normalize the content array to a single string without quotes
    normalized_content = " ".join(args.input).strip("\"'")

    if normalized_content.startswith("{") and normalized_content.endswith("}"):
        # Override ' for " to make it a valid JSON
        target_json = json.loads(normalized_content.replace("'", '"'))

        args.target_json = json.dumps(target_json)
        args.input = None


def _validate_shortcut_name(name):
    invalid_chars = r"[\"\\:|<>*?.%+]"
    if re.search(invalid_chars, name):
        raise CustomError(
            f"Invalid shortcut name. The name should not include any of the following characters: {escape(invalid_chars)}"
        )
