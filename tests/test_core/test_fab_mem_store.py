import pytest
import json
import fabric_cli.utils.fab_mem_store as mem_store
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Tenant,
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.core import fab_constant as con
from fabric_cli.client import fab_api_workspace as workspace_api

from fabric_cli.utils.fab_custom_exception import CustomError


def test_add_worspace_to_cache(monkeypatch):
    mem_store.clear_caches()

    # Mocking the get_workspaces function so that it does not make an API call
    def mock_api_list_workspaces(args):
        status_code = 200
        text = '{"value": [{"displayName": "default", "type": "Workspace", "id": "default_id"}]}'
        return type("", (), {"status_code": status_code, "text": text})

    # Mocking the clear function
    monkeypatch.setattr(workspace_api, "list_workspaces", mock_api_list_workspaces)

    tenant = Tenant("tenant_name", "0000")
    workspace = Workspace("ws_name", "ws_id", tenant, type="Workspace")
    _api_workspace = Workspace("default", "default_id", tenant, type="Workspace")

    mem_store.upsert_workspace_to_cache(workspace)
    assert mem_store.get_workspace_id(tenant, "ws_name.Workspace") == "ws_id"
    assert (
        mem_store.get_workspace_id(tenant=tenant, name="ws_name.Workspace") == "ws_id"
    )
    assert mem_store.get_workspace_id(tenant, name="ws_name.Workspace") == "ws_id"
    assert mem_store.get_workspace_id(tenant, "default.Workspace") == "default_id"
    assert (
        mem_store.get_workspace_id(tenant=tenant, name="default.Workspace")
        == "default_id"
    )
    assert mem_store.get_workspace_id(tenant, name="default.Workspace") == "default_id"

    assert mem_store.get_workspaces(tenant) == [_api_workspace, workspace]

    assert mem_store.get_workspaces(tenant=tenant) == [_api_workspace, workspace]


def test_update_worspace_to_cache(monkeypatch):
    mem_store.clear_caches()

    # Mocking the get_workspaces function so that it does not make an API call
    def mock_api_list_workspaces(args):
        status_code = 200
        text = '{"value": []}'
        return type("", (), {"status_code": status_code, "text": text})

    # Mocking the clear function
    monkeypatch.setattr(workspace_api, "list_workspaces", mock_api_list_workspaces)

    # Mocking the clear_cache function so that it does not clear the cache
    def mock_clear_cache():
        None

    # Mocking the clear function
    monkeypatch.setattr(mem_store.get_workspaces.cache, "clear", mock_clear_cache)

    tenant = Tenant("tenant_name", "0000")
    workspace = Workspace("ws_name", "ws_id", tenant, type="Workspace")
    workspace_updated = Workspace("renamed", "ws_id", tenant, type="Workspace")

    # Add a workspace to the cache
    mem_store.upsert_workspace_to_cache(workspace)
    # Check if the workspace is added to the cache
    assert (
        mem_store.get_workspace_id(tenant, workspace.get_name()) == workspace.get_id()
    )
    # Update the workspace name
    mem_store.upsert_workspace_to_cache(workspace_updated)
    # Check if the workspace name is updated in the cache
    assert (
        mem_store.get_workspace_id(tenant, workspace_updated.get_name())
        == workspace_updated.get_id()
    )
    # Check that the previous name is not in the cache
    with pytest.raises(CustomError) as e:
        mem_store.get_workspace_id(tenant, workspace.get_name())
    assert e.value.status_code == con.ERROR_NOT_FOUND
    # Clear the cache
    mem_store.get_workspaces.cache.clear()


def test_delete_workspace_from_cache(monkeypatch):
    mem_store.clear_caches()

    # Mocking the get_workspaces function so that it does not make an API call
    def mock_api_list_workspaces(args):
        status_code = 200
        text = '{"value": []}'
        return type("", (), {"status_code": status_code, "text": text})

    # Mocking the clear function
    monkeypatch.setattr(workspace_api, "list_workspaces", mock_api_list_workspaces)

    tenant = Tenant("tenant_name", "0000")
    workspace = Workspace("ws_name", "ws_id", tenant, type="Workspace")

    # Add a workspace to the cache
    mem_store.upsert_workspace_to_cache(workspace)
    # Check if the workspace is added to the cache
    assert (
        mem_store.get_workspace_id(tenant, workspace.get_name()) == workspace.get_id()
    )
    # Delete the workspace from the cache
    mem_store.delete_workspace_from_cache(workspace)
    # Check that the workspace is deleted from the cache
    with pytest.raises(CustomError) as e:
        mem_store.get_workspace_id(tenant, workspace.get_name())
    assert e.value.status_code == con.ERROR_NOT_FOUND
    # Clear the cache
    mem_store.get_workspaces.cache.clear()


def test_add_item_to_cache(monkeypatch):
    mem_store.clear_caches()
    # Mocking the get_workspaces function so that it does not make an API call
    _items_from_api = {
        "value": [{"displayName": "itemName", "type": "Notebook", "id": "001"}]
    }
    tenant = Tenant("tenant_name", "0000")
    workspace = Workspace("ws_name", "ws_id", tenant, type="Workspace")
    item = Item("itemName", "001", workspace, "Notebook")
    _items_reply = [item]

    # Mocking the get_workspaces function so that it does not make an API call
    def mock_api_ls_workspaces(args, workspace_id):
        status_code = 200
        text = json.dumps(_items_from_api)
        return type("", (), {"status_code": status_code, "text": text})

    # Mocking the clear function
    monkeypatch.setattr(workspace_api, "ls_workspace_items", mock_api_ls_workspaces)

    # Assert that workspace cache works
    assert mem_store.get_workspace_items(workspace) == _items_reply
    assert mem_store.get_workspace_items.cache.currsize == 1
    assert mem_store.get_item_id(workspace, item.get_name()) == item.get_id()
    assert mem_store.get_item_id.cache.currsize == 1

    # After adding an item to the cache, the caches should have 0 items
    new_item = Item("item_name", "002", workspace, "Lakehouse")
    mem_store.upsert_item_to_cache(new_item)
    assert mem_store.get_item_id.cache.currsize == 0
    assert mem_store.get_workspace_items.cache.currsize == 0

    mem_store.get_workspace_items.cache.clear()


def test_delete_item_from_cache(monkeypatch):
    mem_store.clear_caches()
    # Mocking the get_workspaces function so that it does not make an API call
    _items_from_api = {
        "value": [{"displayName": "itemName", "type": "Notebook", "id": "001"}]
    }
    tenant = Tenant("tenant_name", "0000")
    workspace = Workspace("ws_name", "ws_id", tenant, "Workspace")
    item = Item("itemName", "001", workspace, "Notebook")
    _items_reply = [item]

    # Mocking the get_workspaces function so that it does not make an API call
    def mock_api_ls_workspaces(args, workspace_id):
        status_code = 200
        text = json.dumps(_items_from_api)
        return type("", (), {"status_code": status_code, "text": text})

    # Mocking the clear function
    monkeypatch.setattr(workspace_api, "ls_workspace_items", mock_api_ls_workspaces)

    # Assert that workspace cache works
    assert mem_store.get_workspace_items(workspace) == _items_reply
    assert mem_store.get_workspace_items.cache.currsize == 1
    assert mem_store.get_item_id(workspace, item.get_name()) == item.get_id()
    assert mem_store.get_item_id.cache.currsize == 1

    # Delete the item from the cache
    mem_store.delete_item_from_cache(item)
    _items_from_api = {"value": []}

    # Check that the item is deleted from the cache
    with pytest.raises(CustomError) as e:
        mem_store.get_item_id(workspace, item.get_name())
    assert e.value.status_code == con.ERROR_NOT_FOUND

    # Clear the cache
    mem_store.get_workspace_items.cache.clear()


def test_skip_unrecognized_item_type(monkeypatch):
    mem_store.clear_caches()
    # Mocking the get_workspaces function so that it does not make an API call
    _items_from_api = {
        "value": [
            {"displayName": "itemName", "type": "Notebook", "id": "001"},
            {"displayName": "otheritemName", "type": "Unrecognized", "id": "002"},
        ]
    }
    tenant = Tenant("tenant_name", "0000")
    workspace = Workspace("ws_name", "ws_id", tenant, "Workspace")
    item = Item("itemName", "001", workspace, "Notebook")
    _items_reply = [item]

    # Mocking the get_workspaces function so that it does not make an API call
    def mock_api_ls_workspaces(args, workspace_id):
        status_code = 200
        text = json.dumps(_items_from_api)
        return type("", (), {"status_code": status_code, "text": text})

    # Mocking the clear function
    monkeypatch.setattr(workspace_api, "ls_workspace_items", mock_api_ls_workspaces)

    # Assert that workspace cache works
    assert mem_store.get_workspace_items(workspace) == _items_reply
    assert mem_store.get_workspace_items.cache.currsize == 1
    assert mem_store.get_item_id(workspace, item.get_name()) == item.get_id()
    assert mem_store.get_item_id.cache.currsize == 1

    # Clear the caches
    mem_store.get_workspace_items.cache.clear()
    mem_store.get_item_id.cache.clear()


def test_clear_caches():
    mem_store.get_workspaces.cache.update({"key": "value"})
    mem_store.get_workspace_items.cache.update({"key": "value"})
    mem_store.get_item_id.cache.update({"key": "value"})
    mem_store.get_workspace_id.cache.update({"key": "value"})
    assert mem_store.get_workspaces.cache.currsize == 1
    assert mem_store.get_workspace_items.cache.currsize == 1
    assert mem_store.get_item_id.cache.currsize == 1
    assert mem_store.get_workspace_id.cache.currsize == 1
    assert mem_store.get_item_id.cache.currsize == 1
    mem_store.clear_caches()
    assert mem_store.get_workspaces.cache.currsize == 0
    assert mem_store.get_workspace_items.cache.currsize == 0
    assert mem_store.get_item_id.cache.currsize == 0
    assert mem_store.get_workspace_id.cache.currsize == 0
    assert mem_store.get_item_id.cache.currsize == 0


# This overrides the disable_cachetools_mock defined in the root conftest.py. In this file's test, we want to use the cache as we are testing it.
import pytest

@pytest.fixture(scope="module", autouse=True)
def disable_cachetools_mock():
    # Override to do nothing in this file
    yield