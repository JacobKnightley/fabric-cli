import argparse
import os
from unittest.mock import ANY, patch

import pytest

import fabric_cli.commands.fs.fab_fs_export as fab_export
import fabric_cli.commands.fs.fab_fs_import as fab_import
from fabric_cli.client import fab_api_item
from fabric_cli.core import fab_constant
from fabric_cli.core import fab_handle_context as handle_context
from fabric_cli.core.fab_exceptions import FabricCLIError
from fabric_cli.core.fab_types import ItemType


class TestImport:
    # Update existing tests
    def test_import_update_existing_notebook_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        mock_print_warning,
        spy_update_item_definition,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_update_existing_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            mock_print_warning,
            spy_update_item_definition,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.NOTEBOOK,
        )

    def test_import_update_existing_sjd_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        mock_print_warning,
        spy_update_item_definition,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_update_existing_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            mock_print_warning,
            spy_update_item_definition,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.SPARK_JOB_DEFINITION,
        )

    def test_import_update_existing_data_pipeline_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        mock_print_warning,
        spy_update_item_definition,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_update_existing_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            mock_print_warning,
            spy_update_item_definition,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.DATA_PIPELINE,
        )

    def test_import_update_existing_report_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        mock_print_warning,
        spy_update_item_definition,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_update_existing_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            mock_print_warning,
            spy_update_item_definition,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.REPORT,
        )

    def test_import_update_existing_semantic_model_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        mock_print_warning,
        spy_update_item_definition,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_update_existing_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            mock_print_warning,
            spy_update_item_definition,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.SEMANTIC_MODEL,
        )

    def test_import_update_existing_kql_db_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        mock_print_warning,
        spy_update_item_definition,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_update_existing_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            mock_print_warning,
            spy_update_item_definition,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.KQL_DATABASE,
        )

    def test_import_update_existing_kql_qs_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        mock_print_warning,
        spy_update_item_definition,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_update_existing_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            mock_print_warning,
            spy_update_item_definition,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.KQL_QUERYSET,
        )

    def test_import_update_existing_eventhouse_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        mock_print_warning,
        spy_update_item_definition,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_update_existing_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            mock_print_warning,
            spy_update_item_definition,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.EVENTHOUSE,
        )

    def test_import_update_existing_mirrored_db_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        mock_print_warning,
        spy_update_item_definition,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_update_existing_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            mock_print_warning,
            spy_update_item_definition,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.MIRRORED_DATABASE,
        )

    def test_import_update_existing_reflex_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        mock_print_warning,
        spy_update_item_definition,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_update_existing_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            mock_print_warning,
            spy_update_item_definition,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.REFLEX,
        )

    def test_import_update_existing_kql_dashboard_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        mock_print_warning,
        spy_update_item_definition,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_update_existing_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            mock_print_warning,
            spy_update_item_definition,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.KQL_DASHBOARD,
        )

    # Create new tests
    def test_import_create_new_notebook_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.NOTEBOOK,
        )

    def test_import_create_new_sjd_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.SPARK_JOB_DEFINITION,
        )

    def test_import_create_new_data_pipeline_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.DATA_PIPELINE,
        )

    def test_import_create_new_report_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.REPORT,
        )

    def test_import_create_new_semantic_model_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.SEMANTIC_MODEL,
        )

    def test_import_create_new_kql_db_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.KQL_DATABASE,
        )

    def test_import_create_new_kql_qs_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.KQL_QUERYSET,
        )

    def test_import_create_new_eventhouse_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.EVENTHOUSE,
        )

    def test_import_create_new_mirrored_db_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.MIRRORED_DATABASE,
        )

    def test_import_create_new_reflex_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.REFLEX,
        )

    def test_import_create_new_kql_dashboard_item_success(
        self,
        item_factory,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_success(
            item_factory,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.KQL_DASHBOARD,
        )

    # Non Supported items tests
    def test_import_create_new_dashboard_item_fail(
        self,
        workspace,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_fail(
            workspace,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.DASHBOARD,
        )

    def test_import_create_new_datamart_item_fail(
        self,
        workspace,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_fail(
            workspace,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.DATAMART,
        )

    # def test_import_create_new_environment_item_fail(
    #     self,
    #     workspace,
    #     mock_print_done,
    #     tmp_path,
    #     spy_create_item,
    #     mock_print_grey,
    #     upsert_item_to_cache,
    # ):
    #     _import_create_new_item_fail(
    #         workspace,
    #         mock_print_done,
    #         tmp_path,
    #         spy_create_item,
    #         mock_print_grey,
    #         upsert_item_to_cache,
    #         ItemType.ENVIRONMENT,
    #     )

    # EventStream is not supported for import
    # def test_import_create_new_eventstream_item_fail(
    #     self,
    #     workspace,
    #     mock_print_done,
    #     tmp_path,
    #     spy_create_item,
    #     mock_print_grey,
    #     upsert_item_to_cache,
    # ):
    #     _import_create_new_item_fail(
    #         workspace,
    #         mock_print_done,
    #         tmp_path,
    #         spy_create_item,
    #         mock_print_grey,
    #         upsert_item_to_cache,
    #         ItemType.EVENTSTREAM,
    #     )

    def test_import_create_new_lakehouse_item_fail(
        self,
        workspace,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_fail(
            workspace,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.LAKEHOUSE,
        )

    def test_import_create_new_mirrored_warehouse_item_fail(
        self,
        workspace,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_fail(
            workspace,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.MIRRORED_WAREHOUSE,
        )

    def test_import_create_new_ml_experiment_item_fail(
        self,
        workspace,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_fail(
            workspace,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.ML_EXPERIMENT,
        )

    def test_import_create_new_ml_model_item_fail(
        self,
        workspace,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_fail(
            workspace,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.ML_MODEL,
        )

    def test_import_create_new_paginated_report_item_fail(
        self,
        workspace,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_fail(
            workspace,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.PAGINATED_REPORT,
        )

    def test_import_create_new_sql_endpoint_item_fail(
        self,
        workspace,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_fail(
            workspace,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.SQL_ENDPOINT,
        )

    def test_import_create_new_warehouse_item_fail(
        self,
        workspace,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
    ):
        _import_create_new_item_fail(
            workspace,
            mock_print_done,
            tmp_path,
            spy_create_item,
            mock_print_grey,
            upsert_item_to_cache,
            ItemType.WAREHOUSE,
        )

    # Test with lakehouse path
    def test_import_lakehouse_path_fail(
        self,
        workspace,
        item_factory,
        mock_print_done,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,
        item_type=ItemType.NOTEBOOK,
    ):
        # Setup
        lh_item = item_factory(ItemType.LAKEHOUSE)
        item_name = f"newName.{str(item_type)}"
        new_item_path = os.path.join(workspace.full_path, item_name)

        # Reset mock
        mock_print_done.reset_mock()
        mock_print_grey.reset_mock()
        upsert_item_to_cache.reset_mock()
        spy_create_item.reset_mock()

        # Execute command
        with pytest.raises(FabricCLIError) as ex:
            do_import(new_item_path, input=lh_item.full_path + "/Files")
        assert ex.value.status_code == fab_constant.ERROR_NOT_SUPPORTED

        # Assert
        mock_print_grey.assert_not_called()
        spy_create_item.assert_not_called()
        mock_print_done.assert_not_called()
        upsert_item_to_cache.assert_not_called()

    def test_import_item_wrong_format_fail(
        self,
        workspace,
        mock_print_done,
        tmp_path,
        spy_create_item,
        mock_print_grey,
        upsert_item_to_cache,):
        # Setup
        item_name = f"newName.{str(ItemType.DASHBOARD)}"
        new_item_path = os.path.join(workspace.full_path, item_name)

        # Execute command
        with pytest.raises(FabricCLIError) as ex:
            do_import(new_item_path, input=str(tmp_path), force=False, format="pyt")
        assert ex.value.status_code == fab_constant.ERROR_INVALID_INPUT
        assert ex.value.message == "Invalid format. Only '.py' and '.ipynb' are supported"

        # Assert
        mock_print_grey.assert_not_called()
        spy_create_item.assert_not_called()
        mock_print_done.assert_not_called()
        upsert_item_to_cache.assert_not_called()

# region Helper Methods
def _import_create_new_item_success(
    item_factory,
    mock_print_done,
    tmp_path,
    spy_create_item,
    mock_print_grey,
    upsert_item_to_cache,
    item_type: ItemType,
):
    # Setup
    item = item_factory(item_type)
    export(item.full_path, output=str(tmp_path))

    # Reset mock
    mock_print_done.reset_mock()
    mock_print_grey.reset_mock()
    upsert_item_to_cache.reset_mock()
    spy_create_item.reset_mock()

    # Execute command
    item_path = item.full_path
    new_item_path = item_path.replace(item.display_name, item.display_name + "_new")
    with patch("fabric_cli.utils.fab_ui.prompt_confirm", return_value=True):
        do_import(new_item_path, input=str(tmp_path) + "/" + item.name)

    # Assert
    mock_print_grey.assert_called_once()
    assert "Importing " in mock_print_grey.call_args[0][0]
    spy_create_item.assert_called_once()
    mock_print_done.assert_called_once()
    upsert_item_to_cache.assert_called_once()


def _import_update_existing_item_success(
    item_factory,
    mock_print_done,
    tmp_path,
    mock_print_warning,
    spy_update_item_definition,
    mock_print_grey,
    upsert_item_to_cache,
    item_type: ItemType,
):
    # Setup
    item = item_factory(item_type)
    export(item.full_path, output=str(tmp_path))

    # Reset mock
    mock_print_done.reset_mock()
    mock_print_warning.reset_mock()
    mock_print_grey.reset_mock()
    upsert_item_to_cache.reset_mock()

    # Execute command
    with patch("fabric_cli.utils.fab_ui.prompt_confirm", return_value=True):
        do_import(item.full_path, input=str(tmp_path) + "/" + item.name)

    # Assert
    mock_print_warning.assert_called_once()
    mock_print_grey.assert_called_once()
    assert "Importing (update) " in mock_print_grey.call_args[0][0]
    spy_update_item_definition.assert_called_once()
    mock_print_done.assert_called_once()
    upsert_item_to_cache.assert_called_once()


def _import_create_new_item_fail(
    workspace,
    mock_print_done,
    tmp_path,
    spy_create_item,
    mock_print_grey,
    upsert_item_to_cache,
    item_type: ItemType,
):
    # Setup
    item_name = f"newName.{str(item_type)}"
    new_item_path = os.path.join(workspace.full_path, item_name)

    # Execute command
    with pytest.raises(FabricCLIError) as ex:
        do_import(new_item_path, input=str(tmp_path))
    assert ex.value.status_code == fab_constant.WARNING_UNSUPPORTED_COMMAND

    # Assert
    mock_print_grey.assert_not_called()
    spy_create_item.assert_not_called()
    mock_print_done.assert_not_called()
    upsert_item_to_cache.assert_not_called()


def do_import(path, input, force=True, format=None):
    args = _build_import_args(path, input, force, format)
    context = handle_context.get_command_context(args.path, False)
    fab_import.exec_command(args, context)


def _build_import_args(path, input, force=True, format=None):
    return argparse.Namespace(
        command="import",
        command_path="import",
        path=path,
        input=input,
        force=force,
        format=format,
    )


def export(path, output, force=True):
    args = _build_export_args(path, output, force)
    context = handle_context.get_command_context(args.path)
    fab_export.exec_command(args, context)


def _build_export_args(path, output, force=True):
    return argparse.Namespace(
        command="export",
        acls_command="export",
        command_path="export",
        path=path,
        output=output,
        force=force,
    )


@pytest.fixture()
def spy_update_item_definition():
    with patch(
        "fabric_cli.client.fab_api_item.update_item_definition",
        side_effect=fab_api_item.update_item_definition,
    ) as mock:
        yield mock


@pytest.fixture()
def spy_create_item():
    with patch(
        "fabric_cli.client.fab_api_item.create_item",
        side_effect=fab_api_item.create_item,
    ) as mock:
        yield mock


@pytest.fixture()
def upsert_item_to_cache():
    with patch("fabric_cli.utils.fab_mem_store.upsert_item_to_cache") as mock:
        yield mock


# endregion
