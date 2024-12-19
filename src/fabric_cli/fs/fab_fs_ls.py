import json

from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Tenant,
    VirtualWorkspaceItem,
    Workspace,
    VirtualWorkspace,
    Item,
    OneLakeItem,
    VirtualItemContainer,
)
from fabric_cli.core import fab_constant, fab_state_config, fab_logger
from fabric_cli.core.fab_types import (
    ItemType,
    VirtualWorkspaceType,
    VirtualItemContainerType,
)
from fabric_cli.fs import fab_fs as fs
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_mem_store as utils_mem_store

from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.client import fab_api_capacity as capacity_api
from fabric_cli.client import fab_api_domain as domain_api
from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_connection as connection_api
from fabric_cli.client import fab_api_gateway as gateway_api
from fabric_cli.client import fab_api_item as item_api


def exec_command(args, context: FabricElement):

    if isinstance(context, Tenant):
        _ls_workspaces(context, args)
    elif isinstance(context, VirtualWorkspace):
        _ls_virtual_workspace(context, args)
    elif isinstance(context, Workspace):
        _ls_workspace_items(context, args)
    elif isinstance(context, Item):
        _ls_item_folders(context, args)
    elif isinstance(context, OneLakeItem):
        _ls_onelake(context, args)
    elif isinstance(context, VirtualItemContainer):
        _ls_virtual_item_container(context, args)


# Workspaces


def _ls_workspaces(tenant: Tenant, args):
    show_details = bool(args.long)
    show_all = bool(args.all)
    workspaces = utils_mem_store.get_workspaces(tenant)

    if workspaces:
        sorted_workspaces = _get_sorted_workspaces(workspaces)

        if show_details:
            capacities, workspaces_details = _get_capacities_and_workspaces(args)
            sorted_workspaces = _enrich_workspaces_with_details(
                sorted_workspaces, workspaces_details, capacities
            )

        columns = (
            ["name", "id", "capacityName", "capacityId", "capacityRegion"]
            if show_details
            else ["name"]
        )
        utils_ui.print_entries_unix_style(
            sorted_workspaces, columns, header=show_details
        )

    if show_all or fab_state_config.get_config(fab_constant.FAB_SHOW_HIDDEN) == "true":
        utils_ui.print_grey("------------------------------")
        sorted_vws = sorted(VirtualWorkspaceType, key=lambda vws: vws.value)
        for vws in sorted_vws:
            utils_ui.print_grey(vws.value)


# Virtual Workspaces


def _ls_virtual_workspace(virtual_workspace: VirtualWorkspace, args):
    show_details = bool(args.long)
    match virtual_workspace.get_vws_type():
        case VirtualWorkspaceType.CAPACITY:
            _ls_capacities(virtual_workspace, args, show_details)
        case VirtualWorkspaceType.DOMAIN:
            _ls_domains(virtual_workspace, args, show_details)
        case VirtualWorkspaceType.CONNECTION:
            _ls_connections(virtual_workspace, args, show_details)
        case VirtualWorkspaceType.GATEWAY:
            _ls_gateways(virtual_workspace, args, show_details)
        case _:
            utils_ui.print_grey("Not Supported")


# Virtual Workspace Items - Capacities


def _ls_capacities(vws: VirtualWorkspace, args, show_details):
    capacities = utils_mem_store.get_capacities(vws.get_tenant())
    sorted_capacities = sorted(
        [
            {"name": c.get_name(), "id": c.get_id(), "displayName": c.get_short_name()}
            for c in capacities
        ],
        key=lambda item: item["name"],
    )

    if show_details:
        fab_response = capacity_api.list_capacities(args)
        if fab_response.status_code in {200, 201}:
            _capacities: list = json.loads(fab_response.text)["value"]
            for cap in sorted_capacities:
                capacity_details: dict[str, str] = next(
                    (c for c in _capacities if c["id"] == cap["id"]), {}
                )
                cap["sku"] = capacity_details.get("sku", "Unknown")
                cap["region"] = capacity_details.get("region", "Unknown")
                cap["state"] = capacity_details.get("state", "Unknown")

        # Azure details
        _az_capacities: list = fs._get_all_az_capacities()
        unknown_capacity = {
            "id": "/subscriptions/Unknown/resourceGroups/Unknown/providers/Microsoft.Fabric/capacities/Unknown",
            "properties": {"administration": {"members": []}},
            "tags": "",
        }
        for cap in sorted_capacities:
            az_cap_details: dict = next(
                (c for c in _az_capacities if c["name"] == cap["displayName"]),
                unknown_capacity,
            )
            # id is in the format /subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-name/providers/Microsoft.Fabric/capacities/capacity-name
            cap["subscription_id"] = az_cap_details["id"].split("/")[2]
            cap["resource_group"] = az_cap_details["id"].split("/")[4]
            cap["admins"] = az_cap_details["properties"]["administration"]["members"]
            cap["tags"] = str(az_cap_details["tags"])

    columns = (
        [
            "name",
            "id",
            "sku",
            "region",
            "state",
            "subscription_id",
            "resource_group",
            "admins",
            "tags",
        ]
        if show_details
        else ["name"]
    )
    utils_ui.print_entries_unix_style(sorted_capacities, columns, header=show_details)


def _ls_gateways(vws: VirtualWorkspace, args, show_details):
    _base_cols = ["name", "id"]
    _details_cols = ["type", "capacityId", "numberOfMemberGateways", "version"]
    gateways = utils_mem_store.get_gateways(vws.get_tenant())
    sorted_gateways = sorted(
        [
            {"name": g.get_name(), "id": g.get_id(), "displayName": g.get_short_name()}
            for g in gateways
        ],
        key=lambda item: item["name"],
    )

    if show_details:
        fab_response = gateway_api.list_gateways(args)
        if fab_response.status_code in {200, 201}:
            _gateways: list = json.loads(fab_response.text)["value"]
            for gateway in sorted_gateways:
                gateway_details: dict[str, str] = next(
                    (c for c in _gateways if c["id"] == gateway["id"]), {}
                )
                for col in _details_cols:
                    gateway[col] = gateway_details.get(col, "Unknown")

    columns = _base_cols + _details_cols if show_details else ["name"]
    utils_ui.print_entries_unix_style(sorted_gateways, columns, header=show_details)


# Virtual Workspace Items - Domains


def _ls_domains(vws: VirtualWorkspace, args, show_details):
    fab_logger.log_warning("Requires Fabric admin role to list")
    domains = utils_mem_store.get_domains(vws.get_tenant())
    sorted_domains = sorted(
        [{"name": d.get_name(), "id": d.get_id()} for d in domains],
        key=lambda item: item["name"],
    )

    base_cols = ["name"]

    if show_details:
        domains_detail_cols = [
            "id",
            "contributorsScope",
            "description",
            "parentDomainId",
        ]
        fab_response = domain_api.list_domains(args)
        if fab_response.status_code in {200, 201}:
            _domains: list = json.loads(fab_response.text)["domains"]
            for domain in sorted_domains:
                domain_details: dict[str, str] = next(
                    (d for d in _domains if d["id"] == domain["id"]), {}
                )
                for col in domains_detail_cols:
                    domain[col] = domain_details.get(col, "Unknown")

                # enrich with parentDomainName
                domain["parentDomainName"] = _get_domain_name_by_id(
                    domains, domain.get("parentDomainId")
                )
        domains_detail_cols.insert(3, "parentDomainName")

    columns = base_cols + domains_detail_cols if show_details else base_cols
    utils_ui.print_entries_unix_style(sorted_domains, columns, header=show_details)


def _get_domain_name_by_id(domains: list[VirtualWorkspaceItem], domain_id):
    if domain_id == None:
        return None
    for domain in domains:
        if domain.get_id() == domain_id:
            return domain.get_short_name()
    return ""


# Virtual Workspace Items - Connections


def _ls_connections(vws: VirtualWorkspace, args, show_details):
    _base_cols = ["name", "id"]
    _details_cols = [
        # "connectionDetails",
        "connectivityType",
        # "credentialDetails",
        "gatewayName",
        "gatewayId",
        "privacyLevel",
    ]
    connections = utils_mem_store.get_connections(vws.get_tenant())
    sorted_connections = sorted(
        [
            {"name": c.get_name(), "id": c.get_id(), "displayName": c.get_short_name()}
            for c in connections
        ],
        key=lambda item: item["name"],
    )

    if show_details:
        fab_response = connection_api.list_connections(args)
        if fab_response.status_code in {200, 201}:
            _connections: list = json.loads(fab_response.text)["value"]
            for connection in sorted_connections:
                connection_details: dict[str, str] = next(
                    (c for c in _connections if c["id"] == connection["id"]), {}
                )
                for col in _details_cols:
                    connection[col] = connection_details.get(col, "Unknown")

        _gateways = utils_mem_store.get_gateways(vws.get_tenant())
        for connection in sorted_connections:
            gateway_id = connection.get("gatewayId")
            gateway_name = next(
                (g.get_name() for g in _gateways if g.get_id() == gateway_id), "Unknown"
            )
            connection["gatewayName"] = gateway_name

    columns = _base_cols + _details_cols if show_details else ["name"]
    utils_ui.print_entries_unix_style(sorted_connections, columns, header=show_details)


# Items


def _ls_workspace_items(workspace: Workspace, args):
    show_details = bool(args.long)
    show_all = bool(args.all)
    ws_items: list[Item] = utils_mem_store.get_workspace_items(workspace)

    if ws_items:
        sorted_items = sorted(
            [{"name": item.get_name(), "id": item.get_id()} for item in ws_items],
            key=lambda item: item["name"],
        )

        columns = ["name", "id"] if show_details else ["name"]
        utils_ui.print_entries_unix_style(sorted_items, columns, header=show_details)

    if show_all or fab_state_config.get_config(fab_constant.FAB_SHOW_HIDDEN) == "true":
        utils_ui.print_grey("------------------------------")
        sorted_vic = sorted(VirtualItemContainerType, key=lambda vic: vic.value)
        for vic in sorted_vic:
            utils_ui.print_grey(vic.value)


# Virtual Items


def _ls_virtual_item_container(virtual_item_container: VirtualItemContainer, args):
    show_details = bool(args.long)
    match virtual_item_container.get_vic_type():
        case VirtualItemContainerType.SPARK_POOL:
            _ls_spark_pools(virtual_item_container, args, show_details)
        case VirtualItemContainerType.MANAGED_IDENTITY:
            _ls_managed_identities(virtual_item_container, args, show_details)
        case VirtualItemContainerType.MANAGED_PRIVATE_ENDPOINT:
            _ls_managed_private_endpoints(virtual_item_container, args, show_details)
        case VirtualItemContainerType.EXTERNAL_DATA_SHARE:
            _ls_external_data_shares(virtual_item_container, args, show_details)
        case _:
            utils_ui.print_grey("Not Supported")


# Virtual Items - Spark Pools


def _ls_spark_pools(vic: VirtualItemContainer, args, show_details):
    spark_pools = utils_mem_store.get_spark_pools(vic)

    if spark_pools:
        sorted_spark_pools = sorted(
            [{"name": sp.get_name(), "id": sp.get_id()} for sp in spark_pools],
            key=lambda item: item["name"],
        )
        base_cols = ["name"]

        if show_details:
            sp_detail_cols = [
                "id",
                "nodeFamily",
                "nodeSize",
                "type",
                "autoScale",
                "dynamicExecutorAllocation",
            ]
            response = workspace_api.ls_workspace_spark_pools(
                args, vic.get_workspace_id()
            )
            if response.status_code in {200, 201}:
                _spark_pools: list = json.loads(response.text)["value"]
                for spark_pool in sorted_spark_pools:
                    sp_details: dict[str, str] = next(
                        (c for c in _spark_pools if c["id"] == spark_pool["id"]), {}
                    )
                    for col in sp_detail_cols:
                        spark_pool[col] = sp_details.get(col, "Unknown")

        columns = base_cols + sp_detail_cols if show_details else base_cols
        utils_ui.print_entries_unix_style(
            sorted_spark_pools, columns, header=show_details
        )


# Virtual Items - Managed Identities


def _ls_managed_identities(vic: VirtualItemContainer, args, show_details):
    managed_identities = utils_mem_store.get_managed_identities(vic)

    if managed_identities:
        sorted_managed_identities = sorted(
            [{"name": mi.get_name(), "id": mi.get_id()} for mi in managed_identities],
            key=lambda item: item["name"],
        )
        base_cols = ["name"]
        if show_details:
            mi_detail_cols = ["servicePrincipalId", "applicationId"]

            args.ws_id = vic.get_workspace_id()
            response = workspace_api.get_workspace(args)
            if response.status_code in {200, 201}:
                _managed_identities: list = [
                    json.loads(response.text)["workspaceIdentity"]
                ]
                for managed_identity in sorted_managed_identities:
                    mi_details: dict[str, str] = next(
                        (
                            c
                            for c in _managed_identities
                            if c["servicePrincipalId"] == managed_identity["id"]
                        ),
                        {},
                    )
                    for col in mi_detail_cols:
                        managed_identity[col] = mi_details.get(col, "Unknown")

        columns = base_cols + mi_detail_cols if show_details else base_cols
        utils_ui.print_entries_unix_style(
            sorted_managed_identities, columns, header=show_details
        )


# Virtual Item - Managed Private Endpoints


def _ls_managed_private_endpoints(vic: VirtualItemContainer, args, show_details):
    mngd_pvt_endpoints = utils_mem_store.get_managed_private_endpoints(vic)

    if mngd_pvt_endpoints:
        sorted_managed_private_endpoints = sorted(
            [
                {"name": mpe.get_name(), "id": mpe.get_id()}
                for mpe in mngd_pvt_endpoints
            ],
            key=lambda item: item["name"],
        )
        base_cols = ["name"]
        if show_details:
            mpe_detail_cols = [
                "id",
                "connectionState",
                "provisioningState",
                "targetPrivateLinkResourceId",
                "targetSubresourceType",
            ]

            args.ws_id = vic.get_workspace_id()
            response = workspace_api.ls_workspace_managed_private_endpoints(args)
            if response.status_code in {200, 201}:
                _managed_private_endpoints: list = json.loads(response.text)["value"]
                for managed_private_endpoint in sorted_managed_private_endpoints:
                    mpe_details: dict[str, str] = next(
                        (
                            c
                            for c in _managed_private_endpoints
                            if c["id"] == managed_private_endpoint["id"]
                        ),
                        {},
                    )
                    for col in mpe_detail_cols:
                        managed_private_endpoint[col] = mpe_details.get(col, "Unknown")

        columns = base_cols + mpe_detail_cols if show_details else base_cols
        utils_ui.print_entries_unix_style(
            sorted_managed_private_endpoints, columns, header=show_details
        )


# Virtual Item - External Data Shares


def _ls_external_data_shares(vic: VirtualItemContainer, args, show_details):
    fab_logger.log_warning("Ensure tenant setting is enabled for External data sharing")

    external_data_shares = utils_mem_store._get_external_data_shares(vic.get_parent())

    if external_data_shares:
        sorted_external_data_shares = sorted(
            [
                # ExternalDataShare objects does not have a name, using id as name
                {"name": eds.get_name(), "id": eds.get_id()}
                for eds in external_data_shares
            ],
            key=lambda item: item["name"],
        )

        base_cols = ["name"]

        if show_details:
            eds_detail_cols = [
                "id",
                "status",
                "itemId",
                # "creatorPrincipal",
                # "expirationTimeUtc",
                # "invitationUrl",
                # "paths",
                # "recipient",
                # "workspaceId",
            ]
            eds_detail_col_enrich = "itemName"

            args.ws_id = vic.get_workspace_id()
            ws_items = utils_mem_store.get_workspace_items(vic.get_parent())
            for item in ws_items:
                if (
                    item.get_item_type()
                    in utils.item_types_supporting_external_data_shares()
                ):
                    args.item_id = item.get_id()
                    response = item_api.list_item_external_data_shares(args)
                    if response.status_code in {200, 201}:
                        _item_external_data_shares: list = json.loads(response.text)[
                            "value"
                        ]
                        for _item_external_data_share in _item_external_data_shares:
                            for external_data_share in sorted_external_data_shares:
                                if (
                                    _item_external_data_share["id"]
                                    == external_data_share["id"]
                                ):
                                    for col in eds_detail_cols:
                                        external_data_share[col] = (
                                            _item_external_data_share.get(
                                                col, "Unknown"
                                            )
                                        )
                                    external_data_share[eds_detail_col_enrich] = (
                                        item.get_full_name()
                                    )

        columns = (
            base_cols + eds_detail_cols + [eds_detail_col_enrich]
            if show_details
            else base_cols
        )
        utils_ui.print_entries_unix_style(
            sorted_external_data_shares, columns, header=show_details
        )


# Onelake - Folders


def _ls_item_folders(item: Item, args):

    show_details = bool(args.long)

    args.directory = item.get_path_id().strip("/")
    response = onelake_api.list_tables_files(args)

    if response.status_code in (200, 201):
        response_data = json.loads(response.text)
        paths = response_data.get("paths", [])

        for entry in paths:
            entry["name"] = (
                entry["name"].split("/")[1] if "/" in entry["name"] else entry["name"]
            )

        columns = ["permissions", "lastModified", "name"] if show_details else ["name"]
        utils_ui.print_entries_unix_style(paths, columns, header=show_details)


# Onelake - SubFolders, Shortcut, File


def _ls_onelake(onelake: OneLakeItem, args):

    show_details = bool(args.long)

    local_path = utils.remove_dotshortcut_from_path_for_onelake(
        onelake.get_local_path()
    )
    workspace_id = onelake.get_workspace_id()
    item_id = onelake.get_item_id()

    args.directory = f"{workspace_id}/?recursive=false&resource=filesystem&directory={item_id}/{local_path}&getShortcutMetadata=true"
    response = onelake_api.list_tables_files_recursive(args)

    if response.status_code in {200, 201}:
        if response.text:
            response_data = json.loads(response.text)
            paths = response_data.get("paths", [])

            if paths:
                for entry in paths:
                    _update_entry_name_and_type(entry, local_path)

                columns = (
                    ["permissions", "lastModified", "name", "type"]
                    if show_details
                    else ["name"]
                )
                utils_ui.print_entries_unix_style(paths, columns, header=show_details)
            else:
                utils_ui.print_grey("[]")


# Utils
def _get_sorted_workspaces(workspaces: list[Workspace]) -> list[dict[str, str]]:
    sorted_workspaces = [
        {"name": ws.get_name(), "id": ws.get_id()} for ws in workspaces
    ]
    return sorted(sorted_workspaces, key=lambda item: item["name"])


def _get_capacities_and_workspaces(args):
    capacities_response = capacity_api.list_capacities(args)
    capacities = {c["id"]: c for c in json.loads(capacities_response.text)["value"]}

    workspaces_response = workspace_api.list_workspaces(args)
    workspaces = {w["id"]: w for w in json.loads(workspaces_response.text)["value"]}

    return capacities, workspaces


def _enrich_workspaces_with_details(
    sorted_workspaces, workspaces_dict, capacities
) -> list[dict[str, str]]:
    for workspace in sorted_workspaces:
        workspace_details = workspaces_dict.get(workspace["id"])
        if workspace_details:
            capacity_id = workspace_details.get("capacityId")
            workspace["capacityId"] = capacity_id
            capacity_details = capacities.get(capacity_id, {})
            workspace["capacityName"] = capacity_details.get("displayName", "N/A")
            workspace["capacityRegion"] = capacity_details.get("region", "Unknown")
    return sorted_workspaces


def _update_entry_name_and_type(entry, local_path):
    original_name = entry["name"].split(f"/{local_path}")[-1]

    if entry.get("isShortcut"):
        entry["name"] = f"{original_name}.Shortcut"
        entry["type"] = "Shortcut"
    elif "Tables" in entry["name"]:
        entry["name"] = original_name
        entry["type"] = "Table"
    elif entry.get("isDirectory"):
        entry["name"] = original_name
        entry["type"] = "Directory"
    else:
        entry["name"] = original_name
        entry["type"] = "File"
