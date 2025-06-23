import fabric_cli.core.fab_auth as auth
from fabric_cli.core.fab_context import Context
from fabric_cli.core.hiearchy import fab_hiearchy as hierarchy


def test_context_tenant(monkeypatch):
    _tenant = hierarchy.Tenant(name="tenant_name", id="0000")

    def mock_get_tenant():
        return _tenant

    monkeypatch.setattr(auth.FabAuth(), "get_tenant", mock_get_tenant)

    Context().context = _tenant
    ctxt = Context()
    # Picks up the tenant id from the auth module
    assert ctxt.get_tenant() == _tenant

    assert ctxt.get_tenant_id() == _tenant.id

    assert ctxt.context.type == _tenant.type

    ctxt.print_context()

    Context().reset_context()


def test_context_workspace():
    _tenant = hierarchy.Tenant(name="tenant_name", id="0000")
    _workspace = hierarchy.Workspace(
        name="workspace_name", id="workspace_id", parent=_tenant, type="Workspace"
    )

    Context().context = _workspace

    ctxt = Context()
    assert ctxt.context == _workspace

    Context().reset_context()


def test_context_virtual_workspace():
    _tenant = hierarchy.Tenant(name="tenant_name", id="0000")
    _workspace = hierarchy.VirtualWorkspace(name=".capacities", id=None, parent=_tenant)

    Context().context = _workspace

    ctxt = Context()
    assert ctxt.context == _workspace

    Context().reset_context()


def test_context_item():
    _tenant = hierarchy.Tenant(name="tenant_name", id="0000")
    _workspace = hierarchy.Workspace(
        name="workspace_name", id="workspace_id", parent=_tenant, type="Workspace"
    )
    _item = hierarchy.Item(
        name="item_name", id="item_id", parent=_workspace, item_type="Lakehouse"
    )

    Context().context = _item

    ctxt = Context()
    assert ctxt.context == _item

    Context().reset_context()


def test_context_folder():
    _tenant = hierarchy.Tenant(name="tenant_name", id="0000")
    _workspace = hierarchy.Workspace(
        name="workspace_name", id="workspace_id", parent=_tenant, type="Workspace"
    )
    _folder = hierarchy.Folder(name="folder_name", id="folder_id", parent=_workspace)

    Context().context = _folder

    ctxt = Context()
    assert ctxt.context == _folder

    Context().reset_context()
