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

    Context().set_context(_tenant)
    ctxt = Context()
    # Picks up the tenant id from the auth module
    assert ctxt.get_tenant() == _tenant

    assert ctxt.get_tenant_id() == _tenant.get_id()

    assert ctxt.get_context_type() == _tenant.get_type()

    ctxt.print_context()

    Context().reset_context()


def test_context_workspace():
    _tenant = hierarchy.Tenant(name="tenant_name", id="0000")
    _workspace = hierarchy.Workspace(
        name="workspace_name", id="workspace_id", parent=_tenant, type="Workspace"
    )

    Context().set_context(_workspace)

    ctxt = Context()
    assert ctxt.get_context() == _workspace

    Context().reset_context()


def test_context_virtual_workspace():
    _tenant = hierarchy.Tenant(name="tenant_name", id="0000")
    _workspace = hierarchy.VirtualWorkspace(name=".capacities", id=None, parent=_tenant)

    Context().set_context(_workspace)

    ctxt = Context()
    assert ctxt.get_context() == _workspace

    Context().reset_context()


def test_context_item():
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
