import pytest

import fabric_cli.utils.fab_mem_store as mem_store
import fabric_cli.utils.fab_handle_context as handle_context
import fabric_cli.utils.fab_auth as auth

from fabric_cli import constant
from fabric_cli.context import Context
from fabric_cli.utils.fab_custom_exception import CustomError


def mock_get_fabric_ids(
    monkeypatch, tenant_id="0000", workspace_id="1111", item_id="2222"
):
    def mock_get_tenant_id():
        return tenant_id

    monkeypatch.setattr(mem_store, "get_tenant_id", mock_get_tenant_id)
    monkeypatch.setattr(auth.FabAuth(), "get_tenant_id", mock_get_tenant_id)

    def mock_get_workspace_id(tenant_id, workspace_name):
        return workspace_id

    monkeypatch.setattr(mem_store, "get_workspace_id", mock_get_workspace_id)

    def mock_get_item_id(tenant_id, workspace_id, item_name):
        return item_id

    monkeypatch.setattr(mem_store, "get_item_id", mock_get_item_id)


def test_get_command_context_absolute_workspace(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    path = "/cliws4.Workspace"
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.ABSOLUTE
    assert local_context["type"] == "workspace"
    assert local_context["workspace_name"] == "cliws4.Workspace"
    assert local_context["workspace_id"] == "1111"
    assert local_context["path"] == path


def test_get_command_context_absolute_personal_workspace(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    path = "/My workspace.pErsonal"
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.ABSOLUTE
    assert local_context["type"] == "workspace"
    assert local_context["workspace_name"] == "My workspace.Personal"
    assert local_context["workspace_id"] == "1111"
    assert local_context["path"] == "/My workspace.Personal"


def test_get_command_context_absolute_invalid_personal_workspace(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    path = "/Inv$alid.Personal"

    with pytest.raises(CustomError) as e:
        handle_context.get_command_context(path)
        assert str(e.status_code) == constant.WARNING_INVALID_WORKSPACE_NAME


def test_get_command_context_absolute_invalid_workspace_type(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    path = "/cliws4.W0rksp4c3/"

    with pytest.raises(CustomError) as e:
        handle_context.get_command_context(path)
        assert str(e.status_code) == constant.WARNING_INVALID_WORKSPACE_NAME


def test_get_command_context_absolute_invalid_workspace_name(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    path = "/cli*ws4.WorkSPace/"

    with pytest.raises(CustomError) as e:
        handle_context.get_command_context(path)
        assert str(e.status_code) == constant.WARNING_INVALID_WORKSPACE_NAME


def test_get_command_context_absolute_item(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    path = "/cliws4.WorkSPace/item1.notebook"
    normalized_path = "/cliws4.Workspace/item1.Notebook"
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.ABSOLUTE
    assert local_context["type"] == "item"
    assert local_context["workspace_name"] == "cliws4.Workspace"
    assert local_context["workspace_id"] == "1111"
    assert local_context["item_name"] == "item1.Notebook"
    assert local_context["item_id"] == "2222"
    assert local_context["path"] == normalized_path


def test_get_command_context_absolute_invalid_item_type(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    path = "/cliws4.WorkSPace/item1.Invalid"

    with pytest.raises(CustomError) as e:
        handle_context.get_command_context(path)
        assert str(e.status_code) == constant.WARNING_INVALID_ITEM_TYPE


def test_get_command_context_absolute_invalid_item_name(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    path = "/cliws4.WorkSPace/ite:m1.Invalid"

    with pytest.raises(CustomError) as e:
        handle_context.get_command_context(path)
        assert str(e.status_code) == constant.WARNING_INVALID_ITEM_NAME


def test_get_command_context_absolute_onelake(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    path = "/cliws4.Workspace/item1.Lakehouse/Tables/MyTable"
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.ABSOLUTE
    assert local_context["type"] == "onelake"
    assert local_context["workspace_name"] == "cliws4.Workspace"
    assert local_context["workspace_id"] == "1111"
    assert local_context["item_name"] == "item1.Lakehouse"
    assert local_context["item_id"] == "2222"
    assert local_context["result"]["third_part"] == "Tables/MyTable"
    assert local_context["path"] == "/cliws4.Workspace/item1.Lakehouse/Tables"


def test_get_command_context_absolute_invalid(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    path = "/cliws4.Workspace/..../cliws3.Workspace"
    with pytest.raises(CustomError) as e:
        handle_context.get_command_context(path)
        assert str(e.status_code) == constant.ERROR_INVALID_PATH


def test_get_command_absolute_backwards_tenant(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    path = "/cliws4.Workspace/.."
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.ABSOLUTE
    assert local_context["type"] == "tenant"
    assert local_context["path"] == "/"


def test_get_command_absolute_backwards_workspace(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    path = (
        "/cliws1.Workspace//item1.lakehouse/../../cliws2.Workspace/./item2.Lakehouse/.."
    )
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.ABSOLUTE
    assert local_context["type"] == "workspace"
    assert local_context["workspace_name"] == "cliws2.Workspace"
    assert local_context["workspace_id"] == "1111"
    assert local_context["path"] == "/cliws2.Workspace"


def test_get_command_context_relative_workspace(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    Context().set_tenant("0000")
    path = "cliws4.Workspace"
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.RELATIVE
    assert local_context["type"] == "workspace"
    assert local_context["workspace_name"] == "cliws4.Workspace"
    assert local_context["workspace_id"] == "1111"


def test_get_command_context_relative_home_workspace_spn(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    monkeypatch.setattr(auth.FabAuth(), "get_auth_mode", lambda: "service_principal")

    path = "~"
    with pytest.raises(CustomError) as e:
        handle_context.get_command_context(path)
        assert str(e.status_code) == constant.ERROR_INVALID_OPERATION

def test_get_command_context_relative_home_workspace_nonexistent_user(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    monkeypatch.setattr(auth.FabAuth(), "get_auth_mode", lambda: "user")

    _single_workspace = "My Workspace.Workspace"

    def mock_list_workspaces(args):
        return [("1111",_single_workspace)]
    
    monkeypatch.setattr(mem_store, "get_workspaces", mock_list_workspaces)

    path = "~"
    with pytest.raises(CustomError) as e:
        handle_context.get_command_context(path)
        assert str(e.status_code) == constant.ERROR_NOT_FOUND


def test_get_command_context_relative_home_workspace_user(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    monkeypatch.setattr(auth.FabAuth(), "get_auth_mode", lambda: "user")

    _personal_workspace = "My Workspace.Personal"

    def mock_list_workspaces(args):
        return [("1111",_personal_workspace)]
    
    monkeypatch.setattr(mem_store, "get_workspaces", mock_list_workspaces)

    path = "~"
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.RELATIVE
    assert local_context["type"] == "workspace"
    assert local_context["workspace_name"] == _personal_workspace
    assert local_context["workspace_id"] == "1111"
    assert local_context["path"] == f"/{_personal_workspace}"

    path = "~/"
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.RELATIVE
    assert local_context["type"] == "workspace"
    assert local_context["workspace_name"] == _personal_workspace
    assert local_context["workspace_id"] == "1111"
    assert local_context["path"] == f"/{_personal_workspace}"

    path = "~/item1.SparkJobDefinition"
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.RELATIVE
    assert local_context["type"] == "item"
    assert local_context["workspace_name"] == _personal_workspace
    assert local_context["workspace_id"] == "1111"
    assert local_context["item_name"] == "item1.SparkJobDefinition"
    assert local_context["item_id"] == "2222"
    assert (
        local_context["path"]
        == f"/{_personal_workspace}/item1.SparkJobDefinition"
    )


def test_get_command_context_relative_invalid_home_workspace(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    path = "/~"

    with pytest.raises(CustomError) as e:
        handle_context.get_command_context(path)
        assert str(e.status_code) == constant.WARNING_INVALID_WORKSPACE_NAME

    path = "~/~"

    with pytest.raises(CustomError) as e:
        handle_context.get_command_context(path)
        assert str(e.status_code) == constant.WARNING_INVALID_WORKSPACE_NAME


def test_get_command_context_relative_item(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    Context().set_tenant("0000")
    path = "cliws4.Workspace/item1.Lakehouse"
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.RELATIVE
    assert local_context["type"] == "item"
    assert local_context["workspace_name"] == "cliws4.Workspace"
    assert local_context["workspace_id"] == "1111"
    assert local_context["item_name"] == "item1.Lakehouse"
    assert local_context["item_id"] == "2222"


def test_get_command_context_relative(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    Context().set_workspace("1111", "cliws4.Workspace")
    path = "item1.SparkJobDefinition/"
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.RELATIVE
    assert local_context["type"] == "item"
    assert local_context["workspace_name"] == "cliws4.Workspace"
    assert local_context["workspace_id"] == "1111"
    assert local_context["item_name"] == "item1.SparkJobDefinition"
    assert local_context["item_id"] == "2222"
    assert local_context["path"] == "/cliws4.Workspace/item1.SparkJobDefinition"


def test_get_command_context_relative_backwards_ws(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    Context().set_workspace("1111", "cliws4.Workspace")
    path = "item1.SparkJobDefinition/../"
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.RELATIVE
    assert local_context["type"] == "workspace"
    assert local_context["workspace_name"] == "cliws4.Workspace"
    assert local_context["workspace_id"] == "1111"
    assert local_context["path"] == "/cliws4.Workspace"


def test_get_command_context_relative_backwards_tnt(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    Context().set_workspace("1111", "cliws4.Workspace")
    path = ".."
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.RELATIVE
    assert local_context["type"] == "tenant"
    assert local_context["path"] == "/"


def test_get_command_context_relative_empty_path(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    Context().set_workspace("1111", "cliws4.Workspace")
    path = ""
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.RELATIVE
    assert local_context["type"] == "workspace"
    assert local_context["workspace_name"] == "cliws4.Workspace"
    assert local_context["workspace_id"] == "1111"
    assert local_context["path"] == "/cliws4.Workspace"


def test_get_command_context_relative_current_path(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    Context().set_item(
        "1111",
        "cliws4.Workspace",
        "workspace",
        "2222",
        "item",
        "item1.SparkJobDefinition",
        "/cliws4.Workspace/item1.Item",
        {},
    )
    path = "."
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.RELATIVE
    assert local_context["type"] == "item"
    assert local_context["workspace_name"] == "cliws4.Workspace"
    assert local_context["workspace_id"] == "1111"
    assert local_context["item_name"] == "item1.SparkJobDefinition"
    assert local_context["item_id"] == "2222"
    assert local_context["path"] == "/cliws4.Workspace/item1.SparkJobDefinition"


def test_get_command_context_relative_previous_path(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    Context().set_workspace("1111", "cliws4.Workspace")
    path = ".."
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.RELATIVE
    assert local_context["type"] == "tenant"
    assert local_context["path"] == "/"


def test_get_command_context_relative_invalid_path(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    Context().set_workspace("1111", "cliws4.Workspace")
    path = "item1.SparkJobDefinition/..."
    with pytest.raises(CustomError):
        handle_context.get_command_context(path)


def test_get_command_context_absolute_workspace_space(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    path = "/cli ws4.Workspace"
    path_type, local_context = handle_context.get_command_context(path)
    assert path_type == handle_context.PathType.ABSOLUTE
    assert local_context["type"] == "workspace"
    assert local_context["workspace_name"] == "cli ws4.Workspace"
    assert local_context["workspace_id"] == "1111"
    assert local_context["path"] == path


def test_get_command_context_invalid_workspace_name(monkeypatch):
    mock_get_fabric_ids(monkeypatch)

    path = "/cliws4.Workspace)"

    with pytest.raises(CustomError) as e:
        handle_context.get_command_context(path)
        assert str(e.status_code) == constant.WARNING_INVALID_WORKSPACE_NAME

    path = "/cliws4.Workspace$"

    with pytest.raises(CustomError) as e:
        handle_context.get_command_context(path)
        assert str(e.status_code) == constant.WARNING_INVALID_WORKSPACE_NAME
