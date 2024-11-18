import json, os
import re
from xml.sax.saxutils import escape

from fabric_cli import logger, constant
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_shortcuts as shortcut_api
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError

COMMAND = f"{ui.get_os_specific_command('ln')}"


def exec_command(args, path_type, context):

    if not (args.force or ui.prompt_confirm()):
        logger.log_warning(constant.WARNING_OPERATION_CANCELLED, COMMAND)
        return

    args.directory = context["path"]
    args.ws_id = context["workspace_id"]
    args.id = context["item_id"]
    args.shortcutConflictPolicy = "GenerateUniqueName" if args.force else "Abort"

    if context["type"] != constant.CONTEXT_TYPE_ONELAKE:
        logger.log_warning("Not supported", COMMAND)
        return

    if not context["result"]["third_part"].endswith(".Shortcut"):
        raise CustomError(
            "Invalid path. The path must end with '.Shortcut'",
            constant.ERROR_INVALID_PATH,
        )

    context["result"]["third_part"] = context["result"]["third_part"].replace(
        ".Shortcut", ""
    )

    if (args.target is not None and args.input is not None) or (
        args.target is None and args.input is None
    ):
        raise CustomError(
            "Invalid arguments. Exactly one of --target or --input is required"
        )

    if args.type != "oneLake" and args.target is not None:
        raise CustomError("Invalid arguments. --target is only supported for oneLake")

    full_path = context["result"]["third_part"]
    args.path, args.name = os.path.split(full_path.rstrip("/"))

    _validate_shortcut_name(args.name)

    if args.target is not None:
        _create_shortcut_from_target(args)
    else:
        try:
            _parse_json(args)
            target_json = json.loads(args.target_json)
        except json.JSONDecodeError:
            raise CustomError("Invalid JSON format", constant.ERROR_INVALID_JSON)
        _create_shortcut_from_json(args, target_json)


def _create_shortcut_from_target(args):
    _, target_context = handle_context.get_command_context(args.target)

    if target_context["type"] != constant.CONTEXT_TYPE_ONELAKE:
        raise CustomError("Invalid target path", constant.ERROR_INVALID_PATH)

    workspace_id = target_context["workspace_id"]
    item_id = target_context["item_id"]
    target_path = target_context["result"]["third_part"]

    target_json = {"workspaceId": workspace_id, "itemId": item_id, "path": target_path}

    _create_shortcut_from_json(args, target_json)


def _create_shortcut_from_json(args, target_json):
    payload = {
        "path": args.path,
        "name": args.name,
        "target": {args.type: target_json},
    }
    response = shortcut_api.create_shortcut(args, payload)
    ui.print_done(f"{COMMAND}: shortcut created \n{response.text}")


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
