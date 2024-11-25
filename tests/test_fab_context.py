import pytest
import os
import pickle

from fabric_cli.core import fab_hiearchy as hierarchy
from fabric_cli.core.fab_context import Context

import fabric_cli.utils.fab_auth as auth


def test_context_tenant(monkeypatch):
    _tenant = hierarchy.Tenant(name="tenant_name", id="0000")

    def mock_get_tenant():
        return _tenant

    monkeypatch.setattr(auth.FabAuth(), "get_tenant", mock_get_tenant)

    ctxt = Context()
    ctxt.__del__()  # Reset the context
    # Picks up the tenant id from the auth module
    assert ctxt.get_tenant() == _tenant

    assert ctxt.get_tenant_id() == _tenant.get_id()

    assert ctxt.get_context_type() == _tenant.get_type()

    ctxt.print_context()

    Context().reset_context()


def test_context_workspace(monkeypatch):
    _tenant = hierarchy.Tenant(name="tenant_name", id="0000")
    _workspace = hierarchy.Workspace(
        name="workspace_name", id="workspace_id", parent=_tenant, type="Workspace"
    )

    Context().set_context(_workspace)

    ctxt = Context()
    assert ctxt.get_context() == _workspace

    Context().reset_context()


def test_context_virtual_workspace(monkeypatch):
    _tenant = hierarchy.Tenant(name="tenant_name", id="0000")
    _workspace = hierarchy.VirtualWorkspace(name=".capacities", id=None, parent=_tenant)

    Context().set_context(_workspace)

    ctxt = Context()
    assert ctxt.get_context() == _workspace

    Context().reset_context()


def test_context_item(monkeypatch):
    _tenant = hierarchy.Tenant(name="tenant_name", id="0000")
    _workspace = hierarchy.Workspace(
        name="workspace_name", id="workspace_id", parent=_tenant, type="Workspace"
    )
    _item = hierarchy.Item(
        name="item_name", id="item_id", parent=_workspace, item_type="Lakehouse"
    )

    Context().set_context(_item)

    ctxt = Context()
    assert ctxt.get_context() == _item

    Context().reset_context()


def test_context_create_clear_delete(monkeypatch):
    ctxt = Context()
    ctxt.__del__()  # Reset the context to pick up the tenant id from the auth module which is mocked
    _tenant = hierarchy.Tenant(name="tenant_name", id="0000")

    def mock_get_tenant():
        return _tenant

    monkeypatch.setattr(auth.FabAuth(), "get_tenant", mock_get_tenant)

    assert ctxt.get_context() == _tenant

    # Check that the file in the context exists and is not empty
    assert ctxt.config_file.name is not None
    assert (
        os.path.exists(ctxt.config_file.name)
        and os.stat(ctxt.config_file.name).st_size != 0
    )

    _ws = hierarchy.Workspace(
        name="workspace_name", id="workspace_id", parent=_tenant, type="Workspace"
    )
    ctxt.set_context(_ws)
    assert ctxt.get_context() == _ws

    # Clear the context, the file still exists and is not empty
    Context().reset_context()
    assert ctxt.get_context() == _tenant
    assert (
        os.path.exists(ctxt.config_file.name)
        and os.stat(ctxt.config_file.name).st_size != 0
    )

    # Delete the context and check that the file in the context does not exist
    ctx_file = ctxt.config_file.name
    ctxt.__del__()
    assert not os.path.exists(ctx_file)


def test_context_load_save(monkeypatch):
    ctxt = Context()
    ctxt.__init__()

    # Check that the file in the context exists and is empty
    assert ctxt.config_file.name is not None
    assert (
        os.path.exists(ctxt.config_file.name)
        and os.stat(ctxt.config_file.name).st_size == 0
    )

    _tenant = hierarchy.Tenant(name="tenant_name", id="0000")
    _workspace = hierarchy.Workspace(
        name="workspace_name", id="workspace_id", parent=_tenant, type="Workspace"
    )
    _item = hierarchy.Item(
        name="item_name", id="item_id", parent=_workspace, item_type="Lakehouse"
    )

    with open(ctxt.config_file.name, "wb") as file:
        pickle.dump(_item, file)

    assert ctxt.get_context() == _item

    ctxt.config_file.close()
    # Does not fail if the file is already closed
    ctxt.__del__()
