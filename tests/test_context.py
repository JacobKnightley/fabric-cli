import pytest

from fabric_cli.context import Context, ItemType, ItemCapability

import fabric_cli.utils.fab_auth as auth


def test_context_tenant(monkeypatch):
    def mock_get_tenant_id():
        return "0000"

    monkeypatch.setattr(auth.FabAuth(), "get_tenant_id", mock_get_tenant_id)

    ctx = Context()
    # Picks up the tenant id from the auth module
    assert ctx.get_tenant() == {"id": "0000"}
    ctx.set_tenant("tenant_id")
    assert ctx.get_tenant() == {"id": "tenant_id"}
    assert ctx.get_tenant_id() == "tenant_id"
    ctx.set_tenant("tenant_id_2")
    assert ctx.get_tenant() == {"id": "tenant_id_2"}
    assert ctx.get_tenant_id() == "tenant_id_2"
    ctx.clear_tenant()
    # Picks up the tenant id from the auth module
    assert ctx.get_tenant() == {"id": "0000"}
    assert ctx.get_tenant_id() == "0000"


def test_context_is_tenant_set(monkeypatch):
    def mock_get_tenant_id():
        return "0000"

    monkeypatch.setattr(auth.FabAuth(), "get_tenant_id", mock_get_tenant_id)

    ctx = Context()
    # Tenant id is not picked from auth until get_tenant or set_tenant are called
    assert ctx.is_tenant_set() == False
    ctx.set_tenant("tenant_id")
    assert ctx.is_tenant_set() == True
    ctx.clear_tenant()
    assert ctx.is_tenant_set() == False


def test_context_workspace(monkeypatch):
    def mock_get_tenant_id():
        return "0000"

    monkeypatch.setattr(auth.FabAuth(), "get_tenant_id", mock_get_tenant_id)

    ctx = Context()
    ctx.set_workspace("ws_id", "ws_name")
    assert ctx.get_workspace() == {"id": "ws_id", "name": "ws_name"}
    assert ctx.get_workspace_id() == "ws_id"
    ctx.set_workspace("ws_id_2", "ws_name_2")
    assert ctx.get_workspace() == {"id": "ws_id_2", "name": "ws_name_2"}
    assert ctx.get_workspace_id() == "ws_id_2"
    ctx.clear_workspace()
    assert ctx.get_workspace() == {}
    assert ctx.get_workspace_id() == ""


def test_context_is_workspace_set(monkeypatch):
    def mock_get_tenant_id():
        return "0000"

    monkeypatch.setattr(auth.FabAuth(), "get_tenant_id", mock_get_tenant_id)

    ctx = Context()
    assert ctx.is_workspace_set() == False
    ctx.set_workspace("ws_id", "ws_name")
    assert ctx.is_workspace_set() == True
    ctx.clear_workspace()
    assert ctx.is_workspace_set() == False


def test_context_item(monkeypatch):
    def mock_get_tenant_id():
        return "0000"

    monkeypatch.setattr(auth.FabAuth(), "get_tenant_id", mock_get_tenant_id)

    ctx = Context()
    ctx.set_item(
        "item_parent_id",
        "item_parent_name",
        "item_parent_type",
        "item_id",
        ItemType.NOTEBOOK.value,
        "item_name",
        "item_path",
        {},
    )
    assert ctx.get_item() == {
        "parent_id": "item_parent_id",
        "parent_name": "item_parent_name",
        "parent_type": "item_parent_type",
        "id": "item_id",
        "type": ItemType.NOTEBOOK.value,
        "name": "item_name",
        "path": "item_path",
        "properties": {},
    }
    assert ctx.get_item_id() == "item_id"
    assert ctx.get_item_name() == "item_name"
    assert ctx.get_item_parent_name() == "item_parent_name"
    assert ctx.get_item_type() == ItemType.NOTEBOOK
    assert ctx.get_item_path() == "item_path"
    ctx.set_item(
        "item_parent_id_2",
        "item_parent_name_2",
        "item_parent_type_2",
        "item_id_2",
        ItemType.LAKEHOUSE.value,
        "item_name_2",
        "item_path_2",
        {},
    )
    assert ctx.get_item() == {
        "parent_id": "item_parent_id_2",
        "parent_name": "item_parent_name_2",
        "parent_type": "item_parent_type_2",
        "id": "item_id_2",
        "type": ItemType.LAKEHOUSE.value,
        "name": "item_name_2",
        "path": "item_path_2",
        "properties": {},
    }
    assert ctx.get_item_id() == "item_id_2"
    assert ctx.get_item_name() == "item_name_2"
    assert ctx.get_item_parent_name() == "item_parent_name_2"
    assert ctx.get_item_type() == ItemType.LAKEHOUSE
    assert ctx.get_item_path() == "item_path_2"
    ctx.clear_item()
    assert ctx.get_item() == {}
    assert ctx.get_item_id() == ""
    assert ctx.get_item_name() == ""
    assert ctx.get_item_parent_name() == ""
    assert ctx.get_item_type() == None
    assert ctx.get_item_path() == ""


def test_context_is_item_set(monkeypatch):
    def mock_get_tenant_id():
        return "0000"

    monkeypatch.setattr(auth.FabAuth(), "get_tenant_id", mock_get_tenant_id)

    ctx = Context()
    assert ctx.is_item_set() == False
    ctx.set_item(
        "item_parent_id",
        "item_parent_name",
        "item_parent_type",
        "item_id",
        ItemType.NOTEBOOK.value,
        "item_name",
        "item_path",
        {},
    )
    assert ctx.is_item_set() == True
    ctx.clear_item()
    assert ctx.is_item_set() == False


def test_context_is_item_type_runable(monkeypatch):
    def mock_get_tenant_id():
        return "0000"

    monkeypatch.setattr(auth.FabAuth(), "get_tenant_id", mock_get_tenant_id)

    ctx = Context()
    assert ctx.is_item_type_runnable() == False
    ctx.set_item(
        "item_parent_id",
        "item_parent_name",
        "item_parent_type",
        "item_id",
        ItemType.NOTEBOOK.value,
        "item_name",
        "item_path",
        {},
    )
    assert ctx.is_item_type_runnable() == True
    ctx.clear_item()
    assert ctx.is_item_type_runnable() == False
    ctx.set_item(
        "item_parent_id",
        "item_parent_name",
        "item_parent_type",
        "item_id",
        ItemType.LAKEHOUSE.value,
        "item_name",
        "item_path",
        {},
    )
    assert ctx.is_item_type_runnable() == True
    ctx.clear_item()
    assert ctx.is_item_type_runnable() == False
    ctx.set_item(
        "item_parent_id",
        "item_parent_name",
        "item_parent_type",
        "item_id",
        ItemType.SPARK_JOB_DEFINITION.value,
        "item_name",
        "item_path",
        {},
    )
    assert ctx.is_item_type_runnable() == True
    ctx.clear_item()
    assert ctx.is_item_type_runnable() == False
    ctx.set_item(
        "item_parent_id",
        "item_parent_name",
        "item_parent_type",
        "item_id",
        ItemType.DATA_PIPELINE.value,
        "item_name",
        "item_path",
        {},
    )
    assert ctx.is_item_type_runnable() == True
    ctx.clear_item()
    assert ctx.is_item_type_runnable() == False
    ctx.set_item(
        "item_parent_id",
        "item_parent_name",
        "item_parent_type",
        "item_id",
        ItemType.NOTEBOOK.value,
        "item_name",
        "item_path",
        {},
    )
    assert ctx.is_item_type_runnable() == True
    ctx.clear_item()
    assert ctx.is_item_type_runnable() == False


def test_context_get_item_type_capabilities(monkeypatch):
    def mock_get_tenant_id():
        return "0000"

    monkeypatch.setattr(auth.FabAuth(), "get_tenant_id", mock_get_tenant_id)

    ctx = Context()
    assert ctx.get_item_type_capabilities(ItemType.NOTEBOOK) == [ItemCapability.JOB]
    assert ctx.get_item_type_capabilities(ItemType.LAKEHOUSE) == [
        ItemCapability.JOB,
        ItemCapability.SHORTCUT,
        ItemCapability.ACL,
        ItemCapability.TABLE,
    ]
    assert ctx.get_item_type_capabilities(ItemType.SPARK_JOB_DEFINITION) == [
        ItemCapability.JOB
    ]
    assert ctx.get_item_type_capabilities(ItemType.DATA_PIPELINE) == [
        ItemCapability.JOB
    ]
    assert ctx.get_item_type_capabilities(ItemType.DASHBOARD) == []
    assert ctx.get_item_type_capabilities(ItemType.DATAMART) == []
