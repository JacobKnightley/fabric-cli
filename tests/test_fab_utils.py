import pytest

import fabric_cli.utils.fab_util as utils


def test_get_dict_from_params():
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
