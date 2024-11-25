import webbrowser

from fabric_cli import logger, constant
from fabric_cli.commands import Command
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils.fab_auth import FabAuth
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils.fab_custom_exception import CustomError




# TODO [J] move to Hierarchy refactor
uri_mapping = {
    types.FabricItemType.DASHBOARD: "dashboards",
    types.FabricItemType.DATAMART: "datamarts",
    types.FabricItemType.DATA_PIPELINE: "pipelines",
    types.FabricItemType.ENVIRONMENT: "sparkenvironments",
    types.FabricItemType.EVENTHOUSE: "eventhouses",
    types.FabricItemType.EVENTSTREAM: "eventstreams",
    types.FabricItemType.KQL_DASHBOARD: "kustodashboards",
    types.FabricItemType.KQL_DATABASE: "databases",
    types.FabricItemType.KQL_QUERYSET: "queryworkbenches",
    types.FabricItemType.LAKEHOUSE: "lakehouses",
    types.FabricItemType.MIRRORED_DATABASE: "mirroreddatabases",
    types.FabricItemType.ML_EXPERIMENT: "mlexperiments",
    types.FabricItemType.ML_MODEL: "mlmodels",
    types.FabricItemType.NOTEBOOK: "synapsenotebooks",
    types.FabricItemType.PAGINATED_REPORT: "rdlreports",
    types.FabricItemType.REPORT: "reports",
    types.FabricItemType.SEMANTIC_MODEL: "datasets",
    types.FabricItemType.SPARK_JOB_DEFINITION: "sparkjobdefinitions",
    types.FabricItemType.SQL_ENDPOINT: "lakewarehouses",
    types.FabricItemType.WAREHOUSE: "datawarehouses",
}

COMMAND = "open"


def exec_command(args, path_type, context):

    if FabAuth()._get_auth_property(constant.FAB_AUTH_MODE) != "user":
        logger.log_error("Only supported with user authentication", COMMAND)
        return

    if context["type"] == constant.CONTEXT_TYPE_WORKSPACE:
        _open_workspace(context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ITEM:
        _open_item(context["item_name"], context["workspace_name"])
    else:
        raise CustomError("Only supported for Workspace and Item", constant.ERROR_NOT_SUPPORTED)


def _open_workspace(workspace_name, args):
    workspace_id = _get_workspace_id(workspace_name)

    if workspace_id:
        url = f"{constant.WEB_URI}/{workspace_id}/list?experience={constant.FAB_DEFAULT_EXPERIENCE}"
        _open_in_browser(url, workspace_name)


def _open_item(item, workspace_name):
    tenant_id = Context().get_tenant_id()
    item_name, item_type = item.split(".", 1)

    workspace_id = _get_workspace_id(workspace_name)
    item_id = mem_store.get_item_id(tenant_id, workspace_id, item)

    if workspace_id and item_id:
        url = f"{constant.WEB_URI}/{workspace_id}/{uri_mapping.get(types.FabricItemType(item_type), '')}/{item_id}/?experience={constant.FAB_DEFAULT_EXPERIENCE}"
        _open_in_browser(url, item)


# Utils
def _open_in_browser(url, name):
    ui.print_grey(f"Opening '{name}' in the web browser...")
    webbrowser.open_new(url)


def _get_workspace_id(workspace_name):
    return mem_store.get_workspace_id(Context().get_tenant_id(), workspace_name)
