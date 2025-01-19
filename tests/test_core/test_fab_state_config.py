import pytest
import tempfile
import fabric_cli.core.fab_state_config as cfg


def test_read_config():
    with tempfile.NamedTemporaryFile("w") as fp:
        fp.write('{"key": "value"}')
        fp.flush()  # flush the buffer to write the data to the file before reading it
        with open(fp.name, "r") as file:
            data = cfg.read_config(file.name)
            assert data == {"key": "value"}


def test_read_config_missing_file():
    with tempfile.NamedTemporaryFile("w") as fp:
        fp.close()  # close the file to delete it
        data = cfg.read_config(fp.name)
        assert data == {}


def test_read_config_bad_json():
    with tempfile.NamedTemporaryFile("w") as fp:
        fp.write('{"key": "value"')
        fp.flush()
        data = cfg.read_config(fp.name)
        assert data == {}


def test_write_config(monkeypatch):
    with tempfile.NamedTemporaryFile("w") as fp:
        fp.flush()
        monkeypatch.setattr(cfg, "config_file", fp.name)
        cfg.write_config({"key": "value"})
        data = cfg.read_config(fp.name)
        assert data == {"key": "value"}


def test_get_set_config(monkeypatch):
    with (
        tempfile.NamedTemporaryFile("w") as cfg_fp,
        tempfile.NamedTemporaryFile("w") as auth_fp,
    ):
        cfg_fp.write('{"key": "value"}')
        cfg_fp.flush()
        auth_fp.write('{"auth_key": "auth_value"}')
        auth_fp.flush()
        monkeypatch.setattr(cfg, "config_file", cfg_fp.name)
        monkeypatch.setattr(cfg, "auth_file", auth_fp.name)
        cfg.set_config("key2", "value2")
        assert cfg.get_config("key") == "value"
        assert cfg.get_config("auth_key") == "auth_value"
        assert cfg.get_config("key2") == "value2"


def test_get_set_secure_config(monkeypatch):
    with tempfile.NamedTemporaryFile("w") as fp:
        fp.write('{"key": "value"}')
        fp.flush()
        monkeypatch.setattr(cfg, "config_file", fp.name)
        cfg.set_secure_config("key2", "value2")
        assert cfg.get_config("key") == "value"
        assert cfg.get_config("key2") != "value2"
        assert cfg.get_secure_config("key2") == "value2"
        assert cfg.get_secure_config("non_existent") == None


def test_list_configs(monkeypatch):
    with tempfile.NamedTemporaryFile("w") as fp:
        fp.write('{"key": "value"}')
        fp.flush()
        monkeypatch.setattr(cfg, "config_file", fp.name)
        cfg.set_config("key2", "value2")
        assert cfg.list_configs() == {"key": "value", "key2": "value2"}
