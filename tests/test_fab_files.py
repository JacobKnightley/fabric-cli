import pytest
import tempfile
from fabric_cli.utils.fab_files import load_json_from_path
from fabric_cli.utils.fab_custom_exception import CustomError


def test_load_good_json_file():

    with tempfile.NamedTemporaryFile("w", delete_on_close=False) as fp:
        fp.write('{"key": "value"}')
        fp.close()
        with open(fp.name, "r") as file:
            data = load_json_from_path(file.name)
            assert data == {"key": "value"}


def test_load_bad_json_file():
    with tempfile.NamedTemporaryFile("w", delete_on_close=False) as fp:
        fp.write('{"key": "value"')
        fp.close()
        with open(fp.name, "r") as file:
            with pytest.raises(CustomError) as e:
                load_json_from_path(file.name)
            assert (
                e.value.message == f"The file at {file.name} is not a valid JSON file."
            )


def test_load_missing_json_file():
    with pytest.raises(CustomError) as e:
        load_json_from_path("tests/data/missing.json")
    assert e.value.message == "The file at tests/data/missing.json was not found."
