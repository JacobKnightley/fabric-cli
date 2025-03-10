import argparse
import os

import pytest

import fabric_cli.commands.labels.fab_labels_list_local as fab_labels_list_local
import fabric_cli.commands.labels.fab_labels_rm as fab_labels_rm
import fabric_cli.commands.labels.fab_labels_set as fab_labels_set
import fabric_cli.core.fab_constant as constant
from fabric_cli.commands.config import fab_config_set
from fabric_cli.core import fab_state_config
from fabric_cli.core.fab_exceptions import FabricCLIError
from fabric_cli.core.fab_types import ItemType
from fabric_cli.utils import fab_handle_context as handle_context
from tests.test_commands.data.static_test_data import get_static_data

LABELS_ABS_PATH = os.path.join(
    os.path.dirname(__file__), "data", "labels.json")
MISSING_LABELS_ABS_PATH = os.path.join(
    os.path.dirname(__file__), "data", "missing_labels.json")
INVALID_ENTRIES_LABELS_ABS_PATH = os.path.join(
    os.path.dirname(__file__), "data", "invalid_labels_entries.json")
INVALID_JSON_LABELS_ABS_PATH = os.path.join(
    os.path.dirname(__file__), "data", "invalid_json_labels.json")

class TestLabels:
    @pytest.fixture(scope="class", autouse=True)
    def setup_config_fab_definition_labels(self):
        old_value = fab_state_config.get_config(
            constant.FAB_LOCAL_DEFINITION_LABELS)

        config_set(constant.FAB_LOCAL_DEFINITION_LABELS, LABELS_ABS_PATH)
        yield
        # config_set(constant.FAB_LOCAL_DEFINITION_LABELS, old_value)

    # region labels SET
    # TODO: Figure out how to create labels in the Purview Hub and then enable the following tests
    # def test_labels_set_lakehouse_success(self, lakehouse, mock_print_done):
    #     # Execute command
    #     labels_set(lakehouse.full_path, get_static_data().labels[0].name)

    #     # Assert
    #     mock_print_done.assert_called_once()

    # def test_labels_set_without_force_success(
    #     self, lakehouse, mock_questionary_confirm
    # ):
    #     # Execute command
    #     labels_set(lakehouse.full_path, get_static_data().labels[0].name, False)

    #     # Assert
    #     mock_questionary_confirm.assert_called()

    def test_labels_set_invalid_label_name_failure(self, item_factory):
        lakehouse = item_factory(ItemType.LAKEHOUSE)

        # Execute command
        with pytest.raises(FabricCLIError) as excinfo:
            labels_set(lakehouse.full_path,
                       get_static_data().labels[0].name + "?")

        # Assert
        excinfo.value.status_code == constant.ERROR_INVALID_INPUT

    # endregion

    # region labels RM
    def test_labels_rm_lakehouse_success(self, item_factory, mock_print_done):
        # Setup
        lakehouse = item_factory(ItemType.LAKEHOUSE)

        # Reset mock
        mock_print_done.reset_mock()

        # Execute command
        labels_rm(lakehouse.full_path)

        # Assert
        mock_print_done.assert_called_once()
    # endregion

    # region labels LIST-LOCAL
    def test_labels_list_local_success(self, mock_questionary_print):
        # Execute command
        labels_list_local()

        for label in get_static_data().labels:
            assert any(
                label.id in call.args[0] for call in mock_questionary_print.mock_calls
            )
            assert any(
                label.name in call.args[0] for call in mock_questionary_print.mock_calls
            )

    def test_labels_list_local_invalid_path_failure(self):
        # Execute command
        with pytest.raises(FabricCLIError) as excinfo:
            labels_list_local(MISSING_LABELS_ABS_PATH)

        # Assert
        assert excinfo.value.status_code == constant.ERROR_INVALID_PATH

    def test_labels_list_local_invalid_entries_failure(self):
        # Execute command
        with pytest.raises(FabricCLIError) as excinfo:
            labels_list_local(INVALID_ENTRIES_LABELS_ABS_PATH)

        # Assert
        assert excinfo.value.status_code == constant.ERROR_INVALID_ENTRIES_FORMAT

    def test_labels_list_local_invalid_json_failure(self):
        # Execute command
        with pytest.raises(FabricCLIError) as excinfo:
            labels_list_local(INVALID_JSON_LABELS_ABS_PATH)

        # Assert
        assert excinfo.value.status_code == constant.ERROR_INVALID_JSON

    # endregion


# region Helper Methods
def labels_set(path, name, force=True):
    args = _build_labels_set_args(path, name, force)
    context = handle_context.get_command_context(args.path)
    fab_labels_set.exec_command(args, context)


def _build_labels_set_args(path, name, force):
    return argparse.Namespace(
        command="labels",
        labels_command="set",
        command_path="labels set",
        input=LABELS_ABS_PATH,
        path=path,
        name=name,
        force=force,
    )


def labels_rm(path, force=True):
    args = _build_labels_rm(path, force)
    context = handle_context.get_command_context(args.path)
    fab_labels_rm.exec_command(args, context)


def _build_labels_rm(path, force):
    return argparse.Namespace(
        command="labels",
        labels_command="rm",
        command_path="labels rm",
        input=LABELS_ABS_PATH,
        path=path,
        force=force,
    )


def labels_list_local(labels_path=LABELS_ABS_PATH):
    args = _build_labels_list_local(labels_path)
    fab_labels_list_local.exec_command(args)


def _build_labels_list_local(labels_path):
    return argparse.Namespace(
        command="labels",
        labels_command="list-local",
        command_path="labels list-local",
        input=labels_path,
    )


def config_set(key, value):
    args = _build_config_set_args(key, value)
    fab_config_set.exec_command(args)


def _build_config_set_args(key, value):
    return argparse.Namespace(
        command="config",
        config_command="set",
        command_path="config set",
        key=key,
        value=value,
    )


# def config_get(key):
#     args = _build_config_get_args(key)
#     fab_config_get.exec_command(args)

# def _build_config_get_args(key):
#     return argparse.Namespace(
#         command="config",
#         config_command="get",
#         command_path="config get",
#         key=key
#     )
# endregion
