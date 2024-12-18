import pytest
from fabric_cli.utils.fab_storage import write_to_storage
import os


def test_write_to_storage_local():

    export_path = {"type": "local", "path": "item_folder/test"}
    data = {"test": "test"}
    write_to_storage(export_path, data, export=False)
    assert os.path.exists("item_folder/test.json")
    os.remove("item_folder/test.json")

    export_path = {"type": "local", "path": "item_folder/test.json"}
    data = {"test": "test"}
    write_to_storage(export_path, data, export=True)
    assert os.path.exists("item_folder/test.json")
    os.remove("item_folder/test.json")

    export_path = {"type": "local", "path": "item_folder/test.txt"}
    data = "test"
    write_to_storage(export_path, data, export=False)
    assert os.path.exists("item_folder/test.txt")
    os.remove("item_folder/test.txt")

    data = 22
    write_to_storage(export_path, data, export=False)
    assert os.path.exists("item_folder/test.txt")
    os.remove("item_folder/test.txt")
