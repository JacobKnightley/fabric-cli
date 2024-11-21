import pytest
import json
import fabric_cli.utils.fab_mem_store as mem_store
from fabric_cli.client import fab_api_workspace as workspace_api

from fabric_cli.utils.fab_custom_exception import CustomError


def test_get_workspace_id_from_invalid_name():
    path = "/cliws4.Workspace/invalid"
    with pytest.raises(CustomError):
        mem_store.get_workspace_id(None, path)


def test_get_workspace_id_invalid_type():
    path = "/cliws4.Invalid/"
    with pytest.raises(CustomError):
        mem_store.get_workspace_id(None, path)


def test_add_worspace_to_cache(monkeypatch):
    # Mocking the get_workspaces function so that it does not make an API call
    def mock_api_list_workspaces(args):
        status_code = 200
        text = '{"value": [{"displayName": "default", "type": "Workspace", "id": "default_id"}]}'
        return type("", (), {"status_code": status_code, "text": text})

    # Mocking the clear function
    monkeypatch.setattr(workspace_api, "list_workspaces", mock_api_list_workspaces)

    mem_store.upsert_workspace_to_cache("tenant_id", "ws_name.Workspace", "ws_id")
    assert mem_store.get_workspace_id("tenant_id", "ws_name.Workspace") == "ws_id"
    assert (
        mem_store.get_workspace_id(tenant_id="tenant_id", name="ws_name.Workspace")
        == "ws_id"
    )
    assert mem_store.get_workspace_id("tenant_id", "default.Workspace") == "default_id"

    assert mem_store.get_workspaces("tenant_id") == [
        ("default_id", "default.Workspace"),
        ("ws_id", "ws_name.Workspace"),
    ]

    assert mem_store.get_workspaces(tenant_id="tenant_id") == [
        ("default_id", "default.Workspace"),
        ("ws_id", "ws_name.Workspace"),
    ]


def test_update_worspace_to_cache(monkeypatch):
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

    # Add a workspace to the cache
    mem_store.upsert_workspace_to_cache("tenant_id", "ws_name.Workspace", "ws_id")
    # Check if the workspace is added to the cache
    assert mem_store.get_workspace_id("tenant_id", "ws_name.Workspace") == "ws_id"
    # Update the workspace name
    mem_store.upsert_workspace_to_cache("tenant_id", "renamed.Workspace", "ws_id")
    # Check if the workspace name is updated in the cache
    assert mem_store.get_workspace_id("tenant_id", "renamed.Workspace") == "ws_id"
    # Check that the previous name is not in the cache
    with pytest.raises(CustomError):
        mem_store.get_workspace_id("tenant_id", "ws_name.Workspace")
    # Clear the cache
    mem_store.get_workspaces.cache.clear()


def test_delete_workspace_from_cache(monkeypatch):
    # Mocking the get_workspaces function so that it does not make an API call
    def mock_api_list_workspaces(args):
        status_code = 200
        text = '{"value": []}'
        return type("", (), {"status_code": status_code, "text": text})

    # Mocking the clear function
    monkeypatch.setattr(workspace_api, "list_workspaces", mock_api_list_workspaces)

    # Add a workspace to the cache
    mem_store.upsert_workspace_to_cache("tenant_id", "ws_name.Workspace", "ws_id")
    # Check if the workspace is added to the cache
    assert mem_store.get_workspace_id("tenant_id", "ws_name.Workspace") == "ws_id"
    # Delete the workspace from the cache
    mem_store.delete_workspace_from_cache("tenant_id", "ws_id")
    # Check that the workspace is deleted from the cache
    with pytest.raises(CustomError):
        mem_store.get_workspace_id("tenant_id", "ws_name.Workspace")
    # Clear the cache
    mem_store.get_workspaces.cache.clear()


def test_add_item_to_cache(monkeypatch):
    # Mocking the get_workspaces function so that it does not make an API call
    _items_from_api = {
        "value": [{"displayName": "itemName", "type": "Notebook", "id": "001"}]
    }
    _items_reply = [("001", "itemName.Notebook")]

    # Mocking the get_workspaces function so that it does not make an API call
    def mock_api_ls_workspaces(args, workspace_id):
        status_code = 200
        text = json.dumps(_items_from_api)
        return type("", (), {"status_code": status_code, "text": text})

    # Mocking the clear function
    monkeypatch.setattr(workspace_api, "ls_workspace", mock_api_ls_workspaces)

    # Assert that workspace cache works
    assert mem_store.get_workspace_items("tenant_id", "workspace_id") == _items_reply
    assert mem_store.get_workspace_items.cache.currsize == 1
    assert (
        mem_store.get_item_id("tenant_id", "workspace_id", "itemName.Notebook") == "001"
    )
    assert mem_store.get_item_id.cache.currsize == 1

    # After adding an item to the cache, the caches should have 0 items

    mem_store.upsert_item_to_cache(
        "tenant_id", "workspace_id", "item_name.Item", "Lakehouse"
    )
    assert mem_store.get_item_id.cache.currsize == 0
    assert mem_store.get_workspace_items.cache.currsize == 0

    mem_store.get_workspace_items.cache.clear()


def test_delete_item_from_cache(monkeypatch):
    # Mocking the get_workspaces function so that it does not make an API call
    _items_from_api = {
        "value": [{"displayName": "itemName", "type": "Notebook", "id": "item_id"}]
    }
    _items_reply = [("item_id", "itemName.Notebook")]

    # Mocking the get_workspaces function so that it does not make an API call
    def mock_api_ls_workspaces(args, workspace_id):
        status_code = 200
        text = json.dumps(_items_from_api)
        return type("", (), {"status_code": status_code, "text": text})

    # Mocking the clear function
    monkeypatch.setattr(workspace_api, "ls_workspace", mock_api_ls_workspaces)

    # Assert that workspace cache works
    assert mem_store.get_workspace_items("tenant_id", "workspace_id") == _items_reply
    assert mem_store.get_workspace_items.cache.currsize == 1
    assert (
        mem_store.get_item_id("tenant_id", "workspace_id", "itemName.Notebook")
        == "item_id"
    )
    assert mem_store.get_item_id.cache.currsize == 1

    # Delete the item from the cache
    mem_store.delete_item_from_cache("tenant_id", "workspace_id", "item_id")
    _items_from_api = {"value": []}

    # Check that the item is deleted from the cache
    #with pytest.raises(CustomError):
    #    mem_store.get_item_id("tenant_id", "workspace_id", "itemName.Notebook")

    # Clear the cache
    mem_store.get_workspace_items.cache.clear()
