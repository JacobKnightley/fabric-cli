import os, re

from fabric_cli import constant, logger
from fabric_cli.commands import Command
from fabric_cli.fs import fab_fs as fs
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.client import fab_api_shortcuts as shortcut_api
from fabric_cli.utils.fab_custom_exception import CustomError




def exec_command(args, path_type, context):
    force_delete = bool(args.force)

    context_type_functions = {
        constant.CONTEXT_TYPE_WORKSPACE: lambda: _rm_workspace(
            context["workspace_name"], args, force_delete
        ),
        constant.CONTEXT_TYPE_ITEM: lambda: _rm_item(
            context["item_name"],
            context["workspace_name"],
            args,
            force_delete,
        ),
        constant.CONTEXT_TYPE_ONELAKE: lambda: _rm_onelake(context, args, force_delete),
    }

    context_function = context_type_functions.get(context["type"])
    if context_function:
        context_function()
    else:
        raise CustomError("Not supported")


def _rm_workspace(workspace_name, args, force_delete):

    tenant_id = Context().get_tenant_id()
    workspace_id = mem_store.get_workspace_id(tenant_id=tenant_id, name=workspace_name)
    ws_items = mem_store.get_workspace_items(
        tenant_id=tenant_id, workspace_id=workspace_id
    )

    args.ws_id = workspace_id
    args.name = workspace_name

    if force_delete:
        ui.print_grey(f"This will delete {len(ws_items)} underlying items")

        if workspace_api.delete_workspace(args, force_delete):
            # Remove from mem_store
            mem_store.delete_workspace_from_cache(
                tenant_id=tenant_id, workspace_id=workspace_id
            )
    else:
        if ws_items:
            sorted_items = []
            for (
                item_id,
                compound_name,
            ) in ws_items:
                sorted_items.append({"compound_name": compound_name, "id": item_id})

            sorted_items = sorted(sorted_items, key=lambda item: item["compound_name"])

            names = [item["compound_name"] for item in sorted_items]
            selected_items = ui.prompt_select_items(
                "Select items you want to delete:", names
            )
            if selected_items:
                for item in selected_items:
                    ui.print_grey(item)
                ui.print_grey("------------------------------")
                filtered_items = [
                    item
                    for item in sorted_items
                    if item["compound_name"] in selected_items
                ]
                if ui.prompt_confirm():
                    for item in filtered_items:
                        item_name, item_type = item["compound_name"].split(".", 1)
                        item_id = item["id"]

                        args.id = item_id
                        args.name = item_name
                        args.item_type = item_type

                        if item_api.delete_item(
                            args, bypass_confirmation=True, debug=False
                        ):
                            ui.print_done(f"'{args.name}.{args.item_type}' deleted")

                            # Remove from mem_store
                            mem_store.delete_item_from_cache(
                                tenant_id=tenant_id,
                                workspace_id=workspace_id,
                                item_id=item_id,
                            )

                    ui.print("\n")
                    ui.print_done(
                        f"pew pew! {len(selected_items)} items deleted successfully"
                    )
        else:
            logger.log_warning("Empty workspace. Use -f to remove it", args.command_path)


def _rm_item(item, workspace_name, args, force_delete):

    item_name, itemtype = item.split(".", 1)
    args.item_type = itemtype
    tenant_id = Context().get_tenant_id()
    workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    args.ws_id = workspace_id

    item_id = mem_store.get_item_id(
        tenant_id=tenant_id,
        workspace_id=workspace_id,
        item_name=item,
    )

    if item_id:
        args.id = item_id
        args.name = item_name

        if item_api.delete_item(args, force_delete):
            # Remove from mem_store
            mem_store.delete_item_from_cache(
                tenant_id=tenant_id,
                workspace_id=workspace_id,
                item_id=item_id,
            )


def _rm_onelake(context, args, force_delete):

    workspace_name = context["workspace_name"]
    workspace_id = context["workspace_id"]
    item_name = context["item_name"]
    item_id = context["item_id"]
    third_part = context["result"]["third_part"]

    if _is_shortcut(context):
        args.ws_id = workspace_id
        args.id = item_id
        args.path, name = os.path.split(third_part.rstrip("/"))
        args.name = fs.remove_dotshortcut_from_path_for_onelake(name)

        shortcut_api.delete_shortcut(args, force_delete)
        return

    path_name = f"{workspace_name}/{item_name}/{third_part}"
    path_id = f"{workspace_id}/{item_id}/{third_part}"

    # TODO double check with table and shorcut deletion on itemTypes supported
    pattern = r"/?(Files|Tables|Shortcut|Libs|Main|Snapshots)/[^/]+|"

    if bool(re.search(pattern, path_id)):
        args.directory = path_id
        args.name = path_name

        onelake_api.delete_dir(args, force_delete)


# Utils
def _is_shortcut(context):
    return (
        context["result"] is not None
        and context["result"]["third_part"] is not None
        and context["result"]["third_part"].endswith(".Shortcut")
    )
