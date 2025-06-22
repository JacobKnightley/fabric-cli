import json
from argparse import Namespace

import pytest

import fabric_cli.utils.fab_util as utils
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.commands.fs.export import fab_fs_export_item as _export_item
from fabric_cli.core import fab_constant, fab_state_config
from fabric_cli.core.fab_types import OneLakeItemType
from fabric_cli.core.hiearchy.fab_hiearchy import Item, OneLakeItem, Tenant, Workspace


def test_process_nargs():
    arg = "arg"
    result = utils.process_nargs(arg)
    assert result == arg

    arg = ["arg1", "arg2"]
    result = utils.process_nargs(arg)
    assert result == "arg1 arg2"

    arg = ["arg1", "arg2", "arg3"]
    result = utils.process_nargs(arg)
    assert result == "arg1 arg2 arg3"

    arg = []
    result = utils.process_nargs(arg)
    assert result == ""


def test_remove_dotshortcut_from_path_for_onelake():
    path = "path.Shortcut"
    result = utils.remove_dot_suffix(path)
    assert result == "path"

    path = "path.Shortcut.Shortcut"
    result = utils.remove_dot_suffix(path)
    assert result == "path"

    path = "path"
    result = utils.remove_dot_suffix(path)
    assert result == "path"


def test_extract_paths():
    tenant = Tenant(name="tenant_name", id="0000")
    workspace = Workspace(
        name="workspace_name", id="workspace_id", parent=tenant, type="Workspace"
    )
    item = Item(
        name="item_name",
        id="item_id",
        parent=workspace,
        item_type="Lakehouse",
    )
    root_folder = OneLakeItem(
        "Files", "0000", parent=item, nested_type=OneLakeItemType.FOLDER
    )
    lvl1_folder = OneLakeItem(
        "path", "0000", parent=root_folder, nested_type=OneLakeItemType.FOLDER
    )
    lvl2_folder = OneLakeItem(
        "to", "0000", parent=lvl1_folder, nested_type=OneLakeItemType.FOLDER
    )
    lvl3_folder = OneLakeItem(
        "item", "0000", parent=lvl2_folder, nested_type=OneLakeItemType.FILE
    )
    path_id, path_name = utils.extract_paths(lvl3_folder)
    assert path_id == "workspace_id/item_id/Files/path/to/item"
    assert (
        path_name == "workspace_name.Workspace/item_name.Lakehouse/Files/path/to/item"
    )


def test_obtain_id_names_for_onelake():
    tenant = Tenant(name="tenant_name", id="0000")
    workspace = Workspace(
        name="workspace_name", id="workspace_id", parent=tenant, type="Workspace"
    )
    item = Item(
        name="item_name",
        id="item_id",
        parent=workspace,
        item_type="Lakehouse",
    )
    root_folder = OneLakeItem(
        "Files", "0000", parent=item, nested_type=OneLakeItemType.FOLDER
    )
    lvl1_folder = OneLakeItem(
        "path", "0000", parent=root_folder, nested_type=OneLakeItemType.FOLDER
    )
    lvl2_folder = OneLakeItem(
        "to", "0000", parent=lvl1_folder, nested_type=OneLakeItemType.FOLDER
    )
    from_item = OneLakeItem(
        "item_from", "0000", parent=lvl2_folder, nested_type=OneLakeItemType.FILE
    )
    to_item = OneLakeItem(
        "item_to", "0000", parent=lvl2_folder, nested_type=OneLakeItemType.FILE
    )
    from_path_id, from_path_name, to_path_id, to_path_name = (
        utils.obtain_id_names_for_onelake(from_item, to_item)
    )
    assert from_path_id == "workspace_id/item_id/Files/path/to/item_from"
    assert (
        from_path_name
        == "workspace_name.Workspace/item_name.Lakehouse/Files/path/to/item_from"
    )
    assert to_path_id == "workspace_id/item_id/Files/path/to/item_to"
    assert (
        to_path_name
        == "workspace_name.Workspace/item_name.Lakehouse/Files/path/to/item_to"
    )


def test_get_dict_from_params():

    params = []
    result = utils.get_dict_from_params(params)
    assert result == {}

    params = "key1.key2=value2,key1.key3=value3,key4=value4"
    result = utils.get_dict_from_params(params)
    assert result == {"key1": {"key2": "value2", "key3": "value3"}, "key4": "value4"}

    params = "key1.key2=value2,key1.key3=value3,key4=value4,key5.key6.key7=value7"
    result = utils.get_dict_from_params(params, max_depth=3)
    assert result == {
        "key1": {"key2": "value2", "key3": "value3"},
        "key4": "value4",
        "key5": {"key6": {"key7": "value7"}},
    }

    result = utils.get_dict_from_params(params, max_depth=2)
    assert result == {
        "key1": {"key2": "value2", "key3": "value3"},
        "key4": "value4",
        "key5": {"key6.key7": "value7"},
    }

    result = utils.get_dict_from_params(params, max_depth=1)
    assert result == {
        "key1.key2": "value2",
        "key1.key3": "value3",
        "key4": "value4",
        "key5.key6.key7": "value7",
    }

    params = ["key1.key2=value2,key1.key3=value" "with" "spaces,key4=value4"]
    result = utils.get_dict_from_params(params)
    assert result == {
        "key1": {"key2": "value2", "key3": "valuewithspaces"},
        "key4": "value4",
    }

    params = """key1.key1=[1,2,3],key1.key2=["1","2","3"],key1.key3={"key":"value","key2":"value"},key1.key4=value3,key5=value5"""
    result = utils.get_dict_from_params(params)
    assert result == {
        "key1": {
            "key1": "[1,2,3]",
            "key2": '["1","2","3"]',
            "key3": '{"key":"value","key2":"value"}',
            "key4": "value3",
        },
        "key5": "value5",
    }

    params = "desc1=hi,desc2='hi',desc3=\"hi\""
    result = utils.get_dict_from_params(params)
    assert result == {
        "desc1": "hi",
        "desc2": "hi",
        "desc3": "hi",
    }


def test_merge_dicts():
    dict1 = {"key1": "value1", "key2": {"key1": "value2"}}
    dict2 = {"key2": {"key2": "value2"}, "key3": "value4"}
    result = utils.merge_dicts(dict1, dict2)
    assert result == {
        "key1": "value1",
        "key2": {"key1": "value2", "key2": "value2"},
        "key3": "value4",
    }

    dict1 = {"key1": "value1", "key2": {"key1": "value2"}}
    dict2 = {"key3": {"key2": "value2"}, "key4": "value4"}
    result = utils.merge_dicts(dict1, dict2)
    assert result == {
        "key1": "value1",
        "key2": {"key1": "value2"},
        "key3": {"key2": "value2"},
        "key4": "value4",
    }

    dict1 = {"key1": "value1", "key2": {"key1": "value2"}}
    dict2 = None
    result = utils.merge_dicts(dict1, dict2)
    assert result == {"key1": "value1", "key2": {"key1": "value2"}}

    dict1 = None
    dict2 = {"key2": {"key2": "value2"}, "key3": "value4"}
    result = utils.merge_dicts(dict1, dict2)
    assert result == {"key2": {"key2": "value2"}, "key3": "value4"}

    dict1 = None
    dict2 = None
    result = utils.merge_dicts(dict1, dict2)
    assert result == None

    dict1 = {"key1": "value1", "key2": {"key1": "value2"}}
    dict2 = {}
    result = utils.merge_dicts(dict1, dict2)
    assert result == {"key1": "value1", "key2": {"key1": "value2"}}

    dict1 = {}
    dict2 = {"key2": {"key2": "value2"}, "key3": "value4"}
    result = utils.merge_dicts(dict1, dict2)
    assert result == {"key2": {"key2": "value2"}, "key3": "value4"}


def test_remove_keys_from_dict():
    _dict = {"key1": "value1", "key2": {"key1": "value2"}, "key3": "value3"}
    keys = ["key1"]
    result = utils.remove_keys_from_dict(_dict, keys)
    assert result == {"key2": {"key1": "value2"}, "key3": "value3"}

    _dict = {
        "key1": "value1",
        "key2": {"key1": "value2"},
        "key3": "value3",
        "key4": {"key1": "value4"},
    }
    keys = ["key1"]
    result = utils.remove_keys_from_dict(_dict, keys)
    assert result == {
        "key2": {"key1": "value2"},
        "key3": "value3",
        "key4": {"key1": "value4"},
    }

    _dict = {"key1": "value1", "key2": {"key1": "value2"}}
    keys = ["key3"]
    result = utils.remove_keys_from_dict(_dict, keys)
    assert result == _dict


def test_get_item_with_definition(monkeypatch):
    tenant = Tenant(name="tenant_name", id="0000")
    workspace = Workspace(
        name="workspace_name", id="workspace_id", parent=tenant, type="Workspace"
    )
    non_export_item = Item(
        name="lh_name",
        id="lh_id",
        parent=workspace,
        item_type="Lakehouse",
    )

    export_item = Item(
        name="nt_name",
        id="ntid",
        parent=workspace,
        item_type="Notebook",
    )

    def mock_export_item(*args, **kwargs):
        return {"item_exported": "item"}

    monkeypatch.setattr(_export_item, "export_single_item", mock_export_item)

    def mock_get_item(*args, **kwargs):
        args = Namespace()
        args.text = json.dumps({"item_non_exported": "item"})
        return args

    monkeypatch.setattr(item_api, "get_item", mock_get_item)

    _args = Namespace()
    item = utils.get_item_with_definition(non_export_item, _args)
    assert item == {"item_non_exported": "item"}

    item = utils.get_item_with_definition(export_item, _args)
    assert item == {"item_exported": "item"}


def test_get_capacity_settings(monkeypatch):

    _config = {
        fab_constant.FAB_DEFAULT_AZ_SUBSCRIPTION_ID: None,
        fab_constant.FAB_DEFAULT_AZ_RESOURCE_GROUP: None,
        fab_constant.FAB_DEFAULT_AZ_LOCATION: None,
        fab_constant.FAB_DEFAULT_AZ_ADMIN: None,
    }

    def mock_get_config(key):
        return _config[key]

    monkeypatch.setattr(fab_state_config, "get_config", mock_get_config)

    with pytest.raises(utils.FabricCLIError) as e:
        utils.get_capacity_settings()

    assert e.value.status_code == fab_constant.ERROR_INVALID_INPUT
    assert e.value.message.startswith("Azure subscription ID is not set")

    _config[fab_constant.FAB_DEFAULT_AZ_SUBSCRIPTION_ID] = "sub_id"

    with pytest.raises(utils.FabricCLIError) as e:
        utils.get_capacity_settings()

    assert e.value.status_code == fab_constant.ERROR_INVALID_INPUT
    assert e.value.message.startswith("Azure resource group is not set")

    _config[fab_constant.FAB_DEFAULT_AZ_RESOURCE_GROUP] = "rg"

    with pytest.raises(utils.FabricCLIError) as e:
        utils.get_capacity_settings()

    assert e.value.status_code == fab_constant.ERROR_INVALID_INPUT
    assert e.value.message.startswith("Azure default location is not set")

    _config[fab_constant.FAB_DEFAULT_AZ_LOCATION] = "loc"

    with pytest.raises(utils.FabricCLIError) as e:
        utils.get_capacity_settings()

    assert e.value.status_code == fab_constant.ERROR_INVALID_INPUT
    assert e.value.message.startswith("Azure default admin is not set")

    _config[fab_constant.FAB_DEFAULT_AZ_ADMIN] = "admin"

    result = utils.get_capacity_settings()
    assert result == ("admin", "loc", "sub_id", "rg", "F2")

    # Params take precendece over config
    _params = {"subscriptionid": "new_sub_id"}
    result = utils.get_capacity_settings(_params)
    assert result == ("admin", "loc", "new_sub_id", "rg", "F2")

    _params["resourcegroup"] = "new_rg"
    result = utils.get_capacity_settings(_params)
    assert result == ("admin", "loc", "new_sub_id", "new_rg", "F2")

    _params["location"] = "new_loc"
    result = utils.get_capacity_settings(_params)
    assert result == ("admin", "new_loc", "new_sub_id", "new_rg", "F2")

    _params["admin"] = "new_admin"
    result = utils.get_capacity_settings(_params)
    assert result == ("new_admin", "new_loc", "new_sub_id", "new_rg", "F2")


def test_get_os_specific_command(monkeypatch):
    monkeypatch.setattr("platform.system", lambda: "Windows")
    result = utils.get_os_specific_command("ls")
    assert result == "dir"

    result = utils.get_os_specific_command("rm")
    assert result == "del"

    result = utils.get_os_specific_command("unknown_command")
    assert result == "unknown_command"

    monkeypatch.setattr("platform.system", lambda: "Linux")
    result = utils.get_os_specific_command("ls")
    assert result == "ls"

    result = utils.get_os_specific_command("rm")
    assert result == "rm"

    result = utils.get_os_specific_command("unknown_command")
    assert result == "unknown_command"
