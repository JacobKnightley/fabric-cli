import json

from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.context import Context
from fabric_cli import logger, constant
from cachetools import cached, TTLCache, keys
from fabric_cli.utils.fab_custom_exception import CustomError


# We add the explicit function to build the cache key for the item id
# This is necessary because unnamed and named arguments generate different cache keys
# by default, and we need to be able to generate the same cache key for the same arguments
def build_ws_cache_key(tenant_id):
    return keys.hashkey(tenant_id)


@cached(TTLCache(maxsize=1024, ttl=600), build_ws_cache_key)
def get_workspaces(tenant_id):
    id_name_pairs = []
    args = type("", (), {})()
    response = workspace_api.list_workspaces(args)
    if response.status_code in (200, 201):
        data = json.loads(response.text)
        for item in data["value"]:
            compound_name = f"{item['displayName']}.{item['type']}"
            id_name_pairs.append((item["id"], compound_name))

    return id_name_pairs


def _get_workspace_id(tenant_id, ws_name):

    workspaces = get_workspaces(tenant_id)

    for _id, _name in workspaces:
        if _name == ws_name:
            return _id

    return None


# We add the explicit function to build the cache key for the item id
# This is necessary because unnamed and named arguments generate different cache keys
# by default, and we need to be able to generate the same cache key for the same arguments
def build_ws_id_cache_key(tenant_id, name):
    return keys.hashkey(tenant_id, name)


@cached(TTLCache(maxsize=1024, ttl=600), key=build_ws_id_cache_key)
def get_workspace_id(tenant_id, name):
    """
    Get workspace id and name from id or name

    Returns:
        tuple: Workspace id and name
    """
    if tenant_id is None:
        tenant_id = Context().get_tenant_id()

    ws_name = name.strip("/")
    ws_id = _get_workspace_id(tenant_id, ws_name)

    # if not found, invalidate the cache and try again
    if ws_id is None:
        get_workspaces.cache.clear()
        ws_id = _get_workspace_id(tenant_id, ws_name)

    if ws_id:
        return ws_id

    raise CustomError("Workspace not found: %s" % name, constant.ERROR_NOT_FOUND)


def upsert_workspace_to_cache(tenant_id, workspace_name, workspace_id):
    # TODO: Improve logic to invalidate single workspace cache
    get_workspace_id.cache.clear()
    ws_name = workspace_name.strip("/")

    # Retrieve existing workspaces from the cache or API
    workspaces = get_workspaces.cache.get(tenant_id, get_workspaces(tenant_id))

    # Create a mapping of workspace IDs to names for faster lookup
    workspace_dict = {id: name for id, name in workspaces}

    # Update or add the workspace
    workspace_dict[workspace_id] = ws_name

    # Convert back to a list of tuples for caching
    updated_workspaces = list(workspace_dict.items())

    # Update the cache with the new list of workspaces
    cache_key = build_ws_cache_key(tenant_id)
    get_workspaces.cache.__setitem__((tenant_id,), updated_workspaces)


def delete_workspace_from_cache(tenant_id, workspace_id):
    # TODO: Improve logic to invalidate single workspace cache
    get_workspace_id.cache.clear()
    worspaces = get_workspaces(tenant_id)
    # Look for the workspace in the cache and delete it
    for i, (id, name) in enumerate(worspaces):
        if id == workspace_id:
            worspaces.pop(i)
            break
    cache_key = build_ws_cache_key(tenant_id)
    get_workspaces.cache.__setitem__(cache_key, worspaces)


# We add the explicit function to build the cache key for the item id
# This is necessary because unnamed and named arguments generate different cache keys
# by default, and we need to be able to generate the same cache key for the same arguments
def build_item_cache_key(tenant_id, workspace_id):
    # Combine args and kwargs into a single key
    return keys.hashkey((tenant_id, workspace_id))


@cached(TTLCache(maxsize=1024, ttl=600), key=build_item_cache_key)
def get_workspace_items(tenant_id, workspace_id):
    """
    Get workspace items

    Returns:
        list: List of workspace items
    """
    items = []
    args = type("", (), {})()
    response = workspace_api.ls_workspace(args, workspace_id)
    if response.status_code in (200, 201):
        data = json.loads(response.text)
        items = [
            (item["id"], f"{item['displayName']}.{item['type']}")
            for item in data["value"]
        ]

    return items


def _get_item_id(tenant_id, workspace_id, item_name):
    ws_items = get_workspace_items(tenant_id, workspace_id)
    for _id, _name in ws_items:
        if _name == item_name:
            return _id
    return None


# We add the explicit function to build the cache key for the item id
# This is necessary because unnamed and named arguments generate different cache keys
# by default, and we need to be able to generate the same cache key for the same arguments
def build_item_id_cache_key(tenant_id, workspace_id, item_name):
    return keys.hashkey(tenant_id, workspace_id, item_name)


@cached(TTLCache(maxsize=1024, ttl=600), key=build_item_id_cache_key)
def get_item_id(tenant_id, workspace_id, item_name):
    """
    Get item id from name

    Returns:
        str: Item id
    """

    item_name = item_name.strip("/")
    item_id = _get_item_id(tenant_id, workspace_id, item_name)

    # if not found, invalidate the cache and try again
    if item_id is None:
        get_workspace_items.cache.clear()
        item_id = _get_item_id(tenant_id, workspace_id, item_name)

    if item_id:
        return item_id

    #raise CustomError("Item not found: %s" % item_name, constant.ERROR_NOT_FOUND)


def upsert_item_to_cache(tenant_id, workspace_id, item_name, item_id):

    invalidate_item_cache(tenant_id, workspace_id)
    return

    # TODO: Improve logic to invalidate single workspace cache
    get_item_id.cache.clear()
    item_name = item_name.strip("/")

    # cache_entry = keys.hashkey(*(), **{'tenant_id':tenant_id, 'workspace_id': workspace_id})
    cache_entry = build_item_cache_key(tenant_id, workspace_id)

    items = get_workspace_items.cache.get(
        (tenant_id, workspace_id), get_workspace_items(tenant_id, workspace_id)
    )

    # Create a mapping of item IDs to names for faster lookup
    item_dict = {id: name for id, name in items}

    # Update or add the item to the cache
    item_dict[item_id] = item_name

    # Convert back to a list of tuples for caching
    updated_items = list(item_dict.items())

    # Update the cache with the new list of items
    get_workspace_items.cache.__setitem__(cache_entry, updated_items)


def invalidate_item_cache(tenant_id, workspace_id):
    # Due to dependent elements (e.g. SQLEndpoint for Lakehouse), we need to invalidate the cache
    get_item_id.cache.clear()
    # Invalidation of the cache for the workspace
    cache_key = build_item_cache_key(tenant_id, workspace_id)
    if get_workspace_items.cache.get(cache_key, None) is not None:
        del get_workspace_items.cache[cache_key]


def delete_item_from_cache(tenant_id, workspace_id, item_id):

    invalidate_item_cache(tenant_id, workspace_id)
    return

    # TODO: Improve logic to invalidate single workspace cache
    get_item_id.cache.clear()
    items = get_workspace_items(tenant_id, workspace_id)
    # Look for the workspace in the cache and delete it
    for i, (id, name) in enumerate(items):
        if id == item_id:
            items.pop(i)
            break
    cache_entry = build_item_cache_key(tenant_id, workspace_id)
    get_workspace_items.cache.__setitem__(cache_entry, items)


def get_tenant_id():
    return Context().get_tenant_id()


def clear_caches():
    get_workspaces.cache.clear()
    get_workspace_id.cache.clear()
    get_workspace_items.cache.clear()
    get_item_id.cache.clear()
    logger.log_debug("Caches cleared")
