import json

from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.fs import fab_fs_export as fs_export


def get_item_with_metadata(item, workspace_name, args, decode=True):

    args.force = True
    item_name, item_type = item.split(".", 1)
    tenant_id = Context().get_tenant_id()

    workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    item_id = mem_store.get_item_id(tenant_id, workspace_id, item)

    args.ws_id = workspace_id
    args.id = item_id

    if fs_export._is_supported_for_import_export(item):
        # Obtain item + definition
        item_def = fs_export._export_item(
            item, workspace_name, args, do_export=False, decode=decode
        )
    else:
        # Reduce API complexity for some items, custom template
        # TODO implement Environment, Lakehouse

        # Obtain item
        args.item_uri = types.format_mapping.get(
            types.FabricItemType(item_type), "items"
        )

        response = item_api.get_item(args, item_uri=True)
        item_def = json.loads(response.text)

    return item_def, item_id, workspace_id


def _get_json_paths(json_obj, current_path="", depth=0, max_depth=4):
    paths = []

    if isinstance(json_obj, dict):
        # If the current object is a dictionary, traverse its keys
        for key, value in json_obj.items():
            new_path = f"{current_path}.{key}" if current_path else key
            if depth < max_depth:
                paths.extend(_get_json_paths(value, new_path, depth + 1, max_depth))
            else:
                # If we've reached max depth, only add the path
                paths.append(new_path)

    elif isinstance(json_obj, list):
        # If the current object is a list, traverse its items
        for idx, value in enumerate(json_obj):
            new_path = f"{current_path}[{idx}]"
            if depth < max_depth:
                paths.extend(_get_json_paths(value, new_path, depth + 1, max_depth))
            else:
                # If we've reached max depth, only add the path
                paths.append(new_path)

    else:
        # If it's neither a dictionary nor a list, it's a leaf node (a scalar value)
        paths.append(current_path)

    return paths
