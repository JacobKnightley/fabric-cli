# TODO remove this file
# from fabric_cli.context import Context
# from fabric_cli.utils import fab_ui as ui

# mem_store = []

# def get_workspace_from_path(path):

#     # Split path into parts
#     path_parts = path.split("/")

#     if path_parts.length == 1:
#         workspace_id, workspace_name = get_workspace_id_and_name(path_parts.pop(0))
#     else:
#         raise Exception("Invalid path: %s" % path)

#     return workspace_id, workspace_name


# def get_workspace_id_and_name(id_or_name):
#     if not mem_store:
#         response = workspace_api.list_workspaces(args)
#         if response.status_code in (200, 201):
#             data = json.loads(response.text)
#             if "value" in data and data["value"]:
#                 for item in data["value"]:
#                     compound_name = f"{item['displayName']}.{item['type']}"
#                     mem_store.append((item["id"], compound_name))

#     return get_from_mem_store(id_or_name)


# def get_from_mem_store(path):
#     item_name = path.strip("/")

#     for item_id, name in mem_store:
#         if name == item_name:
#             return item_id, item_name

#     return None


# def get_item_from_path(path):

#     # Split path into parts
#     path_parts = path.split("/")
#     # Initialize context
#     ctxt = Context()

#     # Check if path is absolute
#     if path.startswith("/"):
#         # The first part is empty, so we skip it
#         path_parts.pop(0)
#         # The second part is the workspace id or name
#         workspace_id, workspace_name = get_workspace_id_and_name(path_parts.pop(0))
#         # The third part is the item id or name
#         item_id, item_name = get_item_id_and_name(workspace_id, path_parts.pop(0))

#         # If there are more parts, then the path is invalid (for the moment)
#         if path_parts:
#             raise Exception("Invalid path: %s" % path)
#     else:

#         if ctxt.is_workspace_set():
#             workspace_id = ctxt.get_workspace_id()
#             workspace_name = ctxt.get_workspace_name()

#             if ctxt.is_item_set():
#                 item_id = ctxt.get_item_id()
#                 item_name = ctxt.get_item_name()
#             else:
#                 item_id, item_name = get_item_id_and_name(
#                     workspace_id, path_parts.pop(0)
#                 )

#         else:
#             workspace_id, workspace_name = get_workspace_id_and_name(path_parts.pop(0))
#             item_id, item_name = get_item_id_and_name(workspace_id, path_parts.pop(0))

#         # If there are more parts, then the path is invalid (for the moment)
#         if path_parts:
#             raise Exception("Invalid path: %s" % path)

#     ui.print_done(f"Retrieved Worspace: {workspace_name} with id ({workspace_id})")
#     ui.print_done(f"Retrieved Item: {item_name} with id ({item_id})")

#     return workspace_id, item_id


# def get_item_id_and_name(workspace_id, item_id_or_name):

#     # TODO: Implement this method
#     # This method should
#     # Try to get item by id
#     # (https://api.fabric.microsoft.com/v1/workspaces/{workspaceId}/items/{itemId})
#     # If not found, list items in workspace until an item that matched the name is found
#     # (https://api.fabric.microsoft.com/v1/workspaces/{workspaceId}/items)
#     # If found, return the item id and name
#     # If not found, raise an exception

#     raise Exception("Not implemented yet")
