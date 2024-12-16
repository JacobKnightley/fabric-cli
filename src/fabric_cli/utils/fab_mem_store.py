import json

from fabric_cli.core import fab_constant
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Tenant,
    Workspace,
    Item,
    VirtualWorkspaceItem,
    VirtualItem,
    VirtualItemContainer,
)
from fabric_cli.core.fab_types import (
    VirtualWorkspaceItemType,
    VirtualItemType,
    VirtualItemContainerType,
)
import fabric_cli.core.fab_commands as fab_commands
from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_capacity as capacity_api
from fabric_cli.client import fab_api_domain as domain_api
from fabric_cli.client import fab_api_connection as connection_api
from fabric_cli.client import fab_api_gateway as gateway_api
from fabric_cli.core import fab_logger
from cachetools import cached, TTLCache, keys
from fabric_cli.utils.fab_custom_exception import CustomError


# Workspaces


# We add the explicit function to build the cache key for the item id
# This is necessary because unnamed and named arguments generate different cache keys
# by default, and we need to be able to generate the same cache key for the same arguments
def build_ws_cache_key(tenant: Tenant):
    return keys.hashkey(tenant.get_id())


@cached(TTLCache(maxsize=1024, ttl=600), key=build_ws_cache_key)
def get_workspaces(tenant: Tenant) -> list[Workspace]:
    workspaces = []
    args = type("", (), {})()
    response = workspace_api.list_workspaces(args)
    if response.status_code in (200, 201):
        data = json.loads(response.text)
        for item in data["value"]:
            try:
                ws = Workspace(item["displayName"], item["id"], tenant, item["type"])
                workspaces.append(ws)
            except CustomError as e:
                if e.status_code == fab_constant.WARNING_INVALID_WORKSPACE_TYPE:
                    pass
                else:
                    raise e

    return workspaces


def _get_workspace_id(tenant: Tenant, ws_name: str):

    workspaces = get_workspaces(tenant)

    for ws in workspaces:
        if ws.get_name() == ws_name:
            return ws.get_id()

    return None


# We add the explicit function to build the cache key for the item id
# This is necessary because unnamed and named arguments generate different cache keys
# by default, and we need to be able to generate the same cache key for the same arguments
def build_ws_id_cache_key(tenant: Tenant, name: str):
    return keys.hashkey(tenant.get_id(), name)


@cached(TTLCache(maxsize=1024, ttl=600), key=build_ws_id_cache_key)
def get_workspace_id(tenant: Tenant, name):
    """
    Get workspace id and name from id or name

    Returns:
        tuple: Workspace id and name
    """
    ws_name = name.strip("/")
    ws_id = _get_workspace_id(tenant, ws_name)

    # if not found, invalidate the cache and try again
    if ws_id is None:
        get_workspaces.cache.clear()
        ws_id = _get_workspace_id(tenant, ws_name)

    if ws_id:
        return ws_id

    raise CustomError(f"Workspace not found '{name}'", fab_constant.ERROR_NOT_FOUND)


def upsert_workspace_to_cache(workspace: Workspace):
    # TODO: Improve logic to invalidate single workspace cache
    get_workspace_id.cache.clear()
    tenant = workspace.get_tenant()
    # Retrieve existing workspaces from the cache or API
    _cache_key = build_ws_cache_key(tenant)
    workspaces = get_workspaces.cache.get(_cache_key, get_workspaces(tenant))

    # If there is a workspace with the same id, update it
    _update = False
    for i, ws in enumerate(workspaces):
        if ws.get_id() == workspace.get_id():
            workspaces[i] = workspace
            _update = True
            break
    # If there is no workspace with the same id, add it
    if not _update:
        workspaces.append(workspace)

    # Update the cache with the new list of workspaces
    cache_key = build_ws_cache_key(tenant)
    get_workspaces.cache.__setitem__(cache_key, workspaces)


def delete_workspace_from_cache(workspace: Workspace):
    # TODO: Improve logic to invalidate single workspace cache
    get_workspace_id.cache.clear()
    worspaces = get_workspaces(workspace.get_tenant())
    # Look for the workspace in the cache and delete it
    for i, ws in enumerate(worspaces):
        if workspace.get_id() == ws.get_id():
            worspaces.pop(i)
            break
    cache_key = build_ws_cache_key(workspace.get_tenant())
    get_workspaces.cache.__setitem__(cache_key, worspaces)


# Virtual Workspace Items - Capacities


@cached(TTLCache(maxsize=1024, ttl=600), key=build_ws_cache_key)
def get_capacities(tenant: Tenant) -> list[VirtualWorkspaceItem]:
    capacities = []
    args = type("", (), {})()
    response = capacity_api.list_capacities(args)
    if response.status_code in (200, 201):
        data = json.loads(response.text)
        capacities = []
        for cp in data["value"]:
            try:
                capacities.append(
                    VirtualWorkspaceItem(
                        cp["displayName"],
                        cp["id"],
                        tenant,
                        VirtualWorkspaceItemType.CAPACITY,
                    )
                )
            except CustomError as e:
                if e.status_code == fab_constant.WARNING_INVALID_ITEM_TYPE:
                    pass
                else:
                    raise e

    return capacities


def _get_capacity_id(tenant: Tenant, capacity_name: str) -> str:

    capacities = get_capacities(tenant)

    for c in capacities:
        if c.get_name() == capacity_name:
            return c.get_id()

    return None


@cached(TTLCache(maxsize=1024, ttl=600), key=build_ws_id_cache_key)
def get_capacity_id(tenant: Tenant, name) -> str:
    """
    Get capacity from name

    Returns:
        VirtualWorkspaceItem: Capacity
    """
    capacity_name = name.strip("/")
    capacity_id = _get_capacity_id(tenant, capacity_name)

    # if not found, invalidate the cache and try again
    if capacity_id is None:
        get_capacities.cache.clear()
        capacity_id = _get_capacity_id(tenant, capacity_name)

    if capacity_id:
        return capacity_id

    raise CustomError(f"Capacity not found '{name}'", fab_constant.ERROR_NOT_FOUND)


def upsert_capacity_to_cache(capacity: VirtualWorkspaceItem) -> None:
    # TODO: Improve logic to invalidate single capacity cache
    get_capacity_id.cache.clear()
    tenant = capacity.get_tenant()
    # Retrieve existing capacities from the cache or API
    _cache_key = build_ws_cache_key(tenant)
    capacities = get_capacity_id.cache.get(_cache_key, get_capacities(tenant))

    # If there is a capacity with the same id, update it
    _update = False
    for i, cp in enumerate(capacities):
        if cp.get_id() == capacity.get_id():
            capacities[i] = capacity
            _update = True
            break
    # If there is no capacity with the same id, add it
    if not _update:
        capacities.append(capacity)

    # Update the cache with the new list of capacities
    cache_key = build_ws_cache_key(tenant)
    get_capacities.cache.__setitem__(cache_key, capacities)


def delete_capacity_from_cache(capacity: VirtualWorkspaceItem) -> None:
    # TODO: Improve logic to invalidate single capacity cache
    get_capacity_id.cache.clear()
    capacities = get_capacities(capacity.get_tenant())
    # Look for the capacity in the cache and delete it
    for i, cp in enumerate(capacities):
        if capacity.get_id() == cp.get_id():
            capacities.pop(i)
            break
    cache_key = build_ws_cache_key(capacity.get_tenant())
    get_capacities.cache.__setitem__(cache_key, capacities)


# Connections


@cached(TTLCache(maxsize=1024, ttl=600), key=build_ws_cache_key)
def get_connections(tenant: Tenant) -> list[VirtualWorkspaceItem]:
    connections = []
    args = type("", (), {})()
    response = connection_api.list_connections(args)
    if response.status_code in (200, 201):
        data = json.loads(response.text)
        connections = []
        for cp in data["value"]:
            try:
                connections.append(
                    VirtualWorkspaceItem(
                        cp["displayName"],
                        cp["id"],
                        tenant,
                        VirtualWorkspaceItemType.CONNECTION,
                    )
                )
            except CustomError as e:
                if e.status_code == fab_constant.WARNING_INVALID_ITEM_TYPE:
                    pass
                else:
                    raise e

    return connections


def _get_connection_id(tenant: Tenant, connection_name: str) -> str:

    connections = get_connections(tenant)

    for c in connections:
        if c.get_name() == connection_name:
            return c.get_id()

    return None


@cached(TTLCache(maxsize=1024, ttl=600), key=build_ws_id_cache_key)
def get_connection_id(tenant: Tenant, name) -> str:
    """
    Get connection from name

    Returns:
        VirtualWorkspaceItem: connection
    """
    connection_name = name.strip("/")
    connection_id = _get_connection_id(tenant, connection_name)

    # if not found, invalidate the cache and try again
    if connection_id is None:
        get_connections.cache.clear()
        connection_id = _get_connection_id(tenant, connection_name)

    if connection_id:
        return connection_id

    raise CustomError(f"connection not found '{name}'", fab_constant.ERROR_NOT_FOUND)


def upsert_connection_to_cache(connection: VirtualWorkspaceItem) -> None:
    # TODO: Improve logic to invalidate single connection cache
    get_connection_id.cache.clear()
    tenant = connection.get_tenant()
    # Retrieve existing connections from the cache or API
    _cache_key = build_ws_cache_key(tenant)
    connections = get_connection_id.cache.get(_cache_key, get_connections(tenant))

    # If there is a connection with the same id, update it
    _update = False
    for i, cp in enumerate(connections):
        if cp.get_id() == connection.get_id():
            connections[i] = connection
            _update = True
            break
    # If there is no connection with the same id, add it
    if not _update:
        connections.append(connection)

    # Update the cache with the new list of connections
    cache_key = build_ws_cache_key(tenant)
    get_connections.cache.__setitem__(cache_key, connections)


def delete_connection_from_cache(connection: VirtualWorkspaceItem) -> None:
    # TODO: Improve logic to invalidate single connection cache
    get_connection_id.cache.clear()
    connections = get_connections(connection.get_tenant())
    # Look for the connection in the cache and delete it
    for i, cp in enumerate(connections):
        if connection.get_id() == cp.get_id():
            connections.pop(i)
            break
    cache_key = build_ws_cache_key(connection.get_tenant())
    get_connections.cache.__setitem__(cache_key, connections)


# Gateways


@cached(TTLCache(maxsize=1024, ttl=600), key=build_ws_cache_key)
def get_gateways(tenant: Tenant) -> list[VirtualWorkspaceItem]:
    gateways = []
    args = type("", (), {})()
    response = gateway_api.list_gateways(args)
    if response.status_code in (200, 201):
        data = json.loads(response.text)
        gateways = []
        for cp in data["value"]:
            try:
                gateways.append(
                    VirtualWorkspaceItem(
                        cp["displayName"],
                        cp["id"],
                        tenant,
                        VirtualWorkspaceItemType.GATEWAY,
                    )
                )
            except CustomError as e:
                if e.status_code == fab_constant.WARNING_INVALID_ITEM_TYPE:
                    pass
                else:
                    raise e

    return gateways


def _get_gateway_id(tenant: Tenant, gateway_name: str) -> str:

    gateways = get_gateways(tenant)

    for c in gateways:
        if c.get_name() == gateway_name:
            return c.get_id()

    return None


@cached(TTLCache(maxsize=1024, ttl=600), key=build_ws_id_cache_key)
def get_gateway_id(tenant: Tenant, name) -> str:
    """
    Get gateway from name

    Returns:
        VirtualWorkspaceItem: gateway
    """
    gateway_name = name.strip("/")
    gateway_id = _get_gateway_id(tenant, gateway_name)

    # if not found, invalidate the cache and try again
    if gateway_id is None:
        get_gateways.cache.clear()
        gateway_id = _get_gateway_id(tenant, gateway_name)

    if gateway_id:
        return gateway_id

    raise CustomError(f"gateway not found '{name}'", fab_constant.ERROR_NOT_FOUND)


def upsert_gateway_to_cache(gateway: VirtualWorkspaceItem) -> None:
    # TODO: Improve logic to invalidate single gateway cache
    get_gateway_id.cache.clear()
    tenant = gateway.get_tenant()
    # Retrieve existing gateways from the cache or API
    _cache_key = build_ws_cache_key(tenant)
    gateways = get_gateway_id.cache.get(_cache_key, get_gateways(tenant))

    # If there is a gateway with the same id, update it
    _update = False
    for i, cp in enumerate(gateways):
        if cp.get_id() == gateway.get_id():
            gateways[i] = gateway
            _update = True
            break
    # If there is no gateway with the same id, add it
    if not _update:
        gateways.append(gateway)

    # Update the cache with the new list of gateways
    cache_key = build_ws_cache_key(tenant)
    get_gateways.cache.__setitem__(cache_key, gateways)


def delete_gateway_from_cache(gateway: VirtualWorkspaceItem) -> None:
    # TODO: Improve logic to invalidate single gateway cache
    get_gateway_id.cache.clear()
    gateways = get_gateways(gateway.get_tenant())
    # Look for the gateway in the cache and delete it
    for i, cp in enumerate(gateways):
        if gateway.get_id() == cp.get_id():
            gateways.pop(i)
            break
    cache_key = build_ws_cache_key(gateway.get_tenant())
    get_gateways.cache.__setitem__(cache_key, gateways)


# Domains


@cached(TTLCache(maxsize=1024, ttl=600), key=build_ws_cache_key)
def get_domains(tenant: Tenant) -> list[VirtualWorkspaceItem]:
    domains = []
    args = type("", (), {})()
    response = domain_api.list_domains(args)
    if response.status_code in (200, 201):
        data = json.loads(response.text)
        for d in data["domains"]:
            try:
                domains.append(
                    VirtualWorkspaceItem(
                        d["displayName"],
                        d["id"],
                        tenant,
                        VirtualWorkspaceItemType.DOMAIN,
                    )
                )
            except CustomError as e:
                if e.status_code == fab_constant.WARNING_INVALID_ITEM_TYPE:
                    pass
                else:
                    raise e

    return domains


def _get_domain_id(tenant: Tenant, domain_name: str) -> str:

    domains = get_domains(tenant)

    for d in domains:
        if d.get_name() == domain_name:
            return d.get_id()

    return None


@cached(TTLCache(maxsize=1024, ttl=600), key=build_ws_id_cache_key)
def get_domain_id(tenant: Tenant, name) -> str:
    """
    Get domain from name
    Returns:
        VirtualWorkspaceItem: Domain
    """
    domain_name = name.strip("/")
    domain_id = _get_domain_id(tenant, domain_name)

    # if not found, invalidate the cache and try again
    if domain_id is None:
        get_domains.cache.clear()
        domain_id = _get_domain_id(tenant, domain_name)

    if domain_id:
        return domain_id

    raise CustomError(f"Domain not found '{name}'", fab_constant.ERROR_NOT_FOUND)


def upsert_domain_to_cache(domain: VirtualWorkspaceItem) -> None:
    # TODO: Improve logic to invalidate single domain cache
    get_domain_id.cache.clear()
    tenant = domain.get_tenant()
    # Retrieve existing domains from the cache or API
    _cache_key = build_ws_cache_key(tenant)
    domains = get_domain_id.cache.get(_cache_key, get_domains(tenant))

    # If there is a domain with the same id, update it
    _update = False
    for i, d in enumerate(domains):
        if d.get_id() == domain.get_id():
            domains[i] = domain
            _update = True
            break
    # If there is no domain with the same id, add it
    if not _update:
        domains.append(domain)

    # Update the cache with the new list of domains
    cache_key = build_ws_cache_key(tenant)
    get_domains.cache.__setitem__(cache_key, domains)


def delete_domain_from_cache(domain: VirtualWorkspaceItem) -> None:
    # TODO: Improve logic to invalidate single domain cache
    get_domain_id.cache.clear()
    domains = get_domains(domain.get_tenant())
    # Look for the domain in the cache and delete it
    for i, d in enumerate(domains):
        if domain.get_id() == d.get_id():
            domains.pop(i)
            break
    cache_key = build_ws_cache_key(domain.get_tenant())
    get_domains.cache.__setitem__(cache_key, domains)


# Items


# We add the explicit function to build the cache key for the item id
# This is necessary because unnamed and named arguments generate different cache keys
# by default, and we need to be able to generate the same cache key for the same arguments
def build_item_cache_key(workspace: Workspace):
    # Combine args and kwargs into a single key
    return keys.hashkey((workspace.get_tenant_id(), workspace.get_id()))


@cached(TTLCache(maxsize=1024, ttl=600), key=build_item_cache_key)
def get_workspace_items(workspace: Workspace) -> list[Item]:
    """
    Get workspace items

    Returns:
        list: List of workspace items
    """
    items = []
    args = type("", (), {})()
    response = workspace_api.ls_workspace_items(args, workspace.get_id())
    # Seems to be a bug in the API, for which Mirrored Databases are duplicated, one as a MirroredDatabase and other as MirroredWarehouse
    if response.status_code in (200, 201):
        data = json.loads(response.text)
        items = []
        for item in data["value"]:
            try:
                items.append(
                    Item(
                        item["displayName"],
                        item["id"],
                        workspace,
                        item["type"],
                    )
                )
            except CustomError as e:
                if e.status_code == fab_constant.WARNING_INVALID_ITEM_TYPE:
                    pass
                else:
                    raise e

    return items


def _get_item_id(workspace: Workspace, item_name: str) -> str:
    ws_items = get_workspace_items(workspace)
    for item in ws_items:
        if item.get_name() == item_name:
            return item.get_id()
    return None


# We add the explicit function to build the cache key for the item id
# This is necessary because unnamed and named arguments generate different cache keys
# by default, and we need to be able to generate the same cache key for the same arguments
def build_item_id_cache_key(workspace: Workspace, name: str):
    return keys.hashkey(workspace.get_tenant_id(), workspace.get_id(), name)


@cached(TTLCache(maxsize=1024, ttl=600), key=build_item_id_cache_key)
def get_item_id(workspace: Workspace, name) -> str:
    """
    Get item id from name

    Returns:
        str: Item id
    """

    item_name = name.strip("/")
    item_id = _get_item_id(workspace, item_name)

    # if not found, invalidate the cache and try again
    if item_id is None:
        get_workspace_items.cache.clear()
        item_id = _get_item_id(workspace, item_name)

    if item_id:
        return item_id

    raise CustomError(f"Item not found '{name}'", fab_constant.ERROR_NOT_FOUND)


def upsert_item_to_cache(item: Item) -> None:
    # TODO: Improve logic to invalidate single workspace cache
    invalidate_item_cache(item.get_parent())


def invalidate_item_cache(workspace: Workspace) -> None:
    # Due to dependent elements (e.g. SQLEndpoint for Lakehouse), we need to invalidate the cache
    get_item_id.cache.clear()
    # Invalidation of the cache for the workspace
    cache_key = build_item_cache_key(workspace)
    if get_workspace_items.cache.get(cache_key, None) is not None:
        del get_workspace_items.cache[cache_key]


def delete_item_from_cache(item: Item) -> None:
    # TODO: Improve logic to invalidate single workspace cache
    invalidate_item_cache(item.get_parent())


# Virtual Items


# We add the explicit function to build the cache key for the item id
# This is necessary because unnamed and named arguments generate different cache keys
# by default, and we need to be able to generate the same cache key for the same arguments
def build_virtual_item_cache_key(container: VirtualItemContainer):
    # Combine args and kwargs into a single key
    return keys.hashkey((container.get_tenant_id(), container.get_workspace_id()))


# We add the explicit function to build the cache key for the item id
# This is necessary because unnamed and named arguments generate different cache keys
# by default, and we need to be able to generate the same cache key for the same arguments
def build_virtual_item_id_cache_key(container: VirtualItemContainer, name: str):
    return keys.hashkey(container.get_tenant_id(), container.get_workspace_id(), name)


# Virtual Items - Spark Pools


@cached(TTLCache(maxsize=1024, ttl=600), key=build_virtual_item_cache_key)
def get_spark_pools(container: VirtualItemContainer) -> list[VirtualItem]:
    """
    Get workspace spark pools

    Returns:
        list: List of workspace spark pools
    """
    spark_pools = []
    args = type("", (), {})()
    response = workspace_api.ls_workspace_spark_pools(
        args, container.get_workspace_id()
    )
    if response.status_code in (200, 201):
        data = json.loads(response.text)
        for sp in data["value"]:
            try:
                spark_pools.append(
                    VirtualItem(
                        sp["name"],
                        sp["id"],
                        container,
                        str(VirtualItemType.SPARK_POOL),
                    )
                )
            except CustomError as e:
                if e.status_code == fab_constant.WARNING_INVALID_ITEM_TYPE:
                    pass
                else:
                    raise e

    return spark_pools


def _get_spark_pool_id(container: VirtualItemContainer, spark_pool_name: str) -> str:
    ws_spark_pools = get_spark_pools(container)
    for sp in ws_spark_pools:
        if sp.get_name() == spark_pool_name:
            return sp.get_id()
    return None


@cached(TTLCache(maxsize=1024, ttl=600), key=build_virtual_item_id_cache_key)
def get_spark_pool_id(container: VirtualItemContainer, name) -> str:
    """
    Get spark_pool id from name

    Returns:
        str: Spark Pool id
    """

    spark_pool_name = name.strip("/")
    spark_pool_id = _get_spark_pool_id(container, spark_pool_name)

    # if not found, invalidate the cache and try again
    if spark_pool_id is None:
        get_spark_pools.cache.clear()
        spark_pool_id = _get_spark_pool_id(container, spark_pool_name)

    if spark_pool_id:
        return spark_pool_id

    raise CustomError("Spark Pool not found: %s" % name, fab_constant.ERROR_NOT_FOUND)


def upsert_spark_pool_to_cache(spark_pool: VirtualItem) -> None:
    # TODO: Improve logic
    invalidate_spark_pool_cache(spark_pool.get_parent())


def invalidate_spark_pool_cache(container: VirtualItemContainer) -> None:
    # TODO: Improve logic
    get_spark_pool_id.cache.clear()
    # Invalidation of the cache for the workspace
    cache_key = build_virtual_item_cache_key(container)
    if get_spark_pools.cache.get(cache_key, None) is not None:
        del get_spark_pools.cache[cache_key]


def delete_spark_pool_from_cache(spark_pool: VirtualItem) -> None:
    # TODO: Improve logic
    invalidate_spark_pool_cache(spark_pool.get_parent())


# Virtual Items - Managed Identities


@cached(TTLCache(maxsize=1024, ttl=600), key=build_virtual_item_cache_key)
def get_managed_identities(container: VirtualItemContainer) -> list[VirtualItem]:
    """
    Get workspace managed identities
    Returns:
        list: List of workspace managed identities
    """
    managed_identities = []
    args = type("", (), {})()
    args.ws_id = container.get_workspace_id()
    response = workspace_api.get_workspace(args)
    if response.status_code in (200, 201):
        data = json.loads(response.text)
        try:
            managed_identity_data = data.get("workspaceIdentity", None)
            if managed_identity_data:
                managed_identities.append(
                    VirtualItem(
                        container.get_short_name(),
                        managed_identity_data["servicePrincipalId"],
                        container,
                        str(VirtualItemType.MANAGED_IDENTITY),
                    )
                )
        except CustomError as e:
            if e.status_code == fab_constant.WARNING_INVALID_ITEM_TYPE:
                pass
            else:
                raise e

    return managed_identities


def _get_managed_identity_id(
    container: VirtualItemContainer, managed_identity_name: str
) -> str:
    ws_managed_identities = get_managed_identities(container)
    for mi in ws_managed_identities:
        if mi.get_name() == managed_identity_name:
            return mi.get_id()
    return None


@cached(TTLCache(maxsize=1024, ttl=600), key=build_virtual_item_id_cache_key)
def get_managed_identity_id(container: VirtualItemContainer, name) -> str:
    """
    Get managed_identity id from name

    Returns:
        str: Managed Identity id
    """

    managed_identity_name = name.strip("/")
    managed_identity_id = _get_managed_identity_id(container, managed_identity_name)

    # if not found, invalidate the cache and try again
    if managed_identity_id is None:
        get_managed_identities.cache.clear()
        managed_identity_id = _get_managed_identity_id(container, managed_identity_name)

    if managed_identity_id:
        return managed_identity_id

    raise CustomError(
        "Managed Identity not found: %s" % name, fab_constant.ERROR_NOT_FOUND
    )


def upsert_managed_identity_to_cache(managed_identity: VirtualItem) -> None:
    # TODO: Improve logic
    invalidate_managed_identity_cache(managed_identity.get_parent())


def invalidate_managed_identity_cache(container: VirtualItemContainer) -> None:
    # TODO: Improve logic
    get_managed_identity_id.cache.clear()
    # Invalidation of the cache for the workspace
    cache_key = build_virtual_item_cache_key(container)
    if get_managed_identities.cache.get(cache_key, None) is not None:
        del get_managed_identities.cache[cache_key]


def delete_managed_identity_from_cache(managed_identity: VirtualItem) -> None:
    # TODO: Improve logic
    invalidate_managed_identity_cache(managed_identity.get_parent())


# Virtual Items - Managed Private Endpoints


@cached(TTLCache(maxsize=1024, ttl=600), key=build_virtual_item_cache_key)
def get_managed_private_endpoints(container: VirtualItemContainer) -> list[VirtualItem]:
    """
    Get workspace managed private_endpoints
    Returns:
        list: List of workspace managed private endpoints
    """
    managed_private_endpoints = []
    args = type("", (), {})()
    args.ws_id = container.get_workspace_id()
    response = workspace_api.ls_workspace_managed_private_endpoints(args)
    if response.status_code in (200, 201):
        data = json.loads(response.text)
        for sp in data["value"]:
            try:
                managed_private_endpoints.append(
                    VirtualItem(
                        sp["name"],
                        sp["id"],
                        container,
                        str(VirtualItemType.MANAGED_PRIVATE_ENDPOINT),
                    )
                )
            except CustomError as e:
                if e.status_code == fab_constant.WARNING_INVALID_ITEM_TYPE:
                    pass
                else:
                    raise e

    return managed_private_endpoints


def _get_managed_private_endpoint_id(
    container: VirtualItemContainer, managed_private_endpoint_name: str
) -> str:
    ws_managed_private_endpoints = get_managed_private_endpoints(container)
    for mpe in ws_managed_private_endpoints:
        if mpe.get_name() == managed_private_endpoint_name:
            return mpe.get_id()
    return None


@cached(TTLCache(maxsize=1024, ttl=600), key=build_virtual_item_id_cache_key)
def get_managed_private_endpoint_id(container: VirtualItemContainer, name) -> str:
    """
    Get managed_private_endpoint id from name

    Returns:
        str: Managed Private Endpoint id
    """

    managed_private_endpoint_name = name.strip("/")
    managed_private_endpoint_id = _get_managed_private_endpoint_id(
        container, managed_private_endpoint_name
    )

    # if not found, invalidate the cache and try again
    if managed_private_endpoint_id is None:
        get_managed_private_endpoints.cache.clear()
        managed_private_endpoint_id = _get_managed_private_endpoint_id(
            container, managed_private_endpoint_name
        )

    if managed_private_endpoint_id:
        return managed_private_endpoint_id

    raise CustomError(
        "Managed Private Endpoint not found: %s" % name, fab_constant.ERROR_NOT_FOUND
    )


def upsert_managed_private_endpoint_to_cache(
    managed_private_endpoint: VirtualItem,
) -> None:
    # TODO: Improve logic
    invalidate_managed_private_endpoint_cache(managed_private_endpoint.get_parent())


def invalidate_managed_private_endpoint_cache(container: VirtualItemContainer) -> None:
    # TODO: Improve logic
    get_managed_private_endpoint_id.cache.clear()
    # Invalidation of the cache for the workspace
    cache_key = build_virtual_item_cache_key(container)
    if get_managed_private_endpoints.cache.get(cache_key, None) is not None:
        del get_managed_private_endpoints.cache[cache_key]


def delete_managed_private_endpoint_from_cache(
    managed_private_endpoint: VirtualItem,
) -> None:
    # TODO: Improve logic
    invalidate_managed_private_endpoint_cache(managed_private_endpoint.get_parent())


# Clear caches


def clear_caches() -> None:
    get_workspaces.cache.clear()
    get_workspace_id.cache.clear()
    get_workspace_items.cache.clear()
    get_item_id.cache.clear()
    get_capacities.cache.clear()
    get_capacity_id.cache.clear()
    get_domains.cache.clear()
    get_domain_id.cache.clear()
    get_connections.cache.clear()
    get_connection_id.cache.clear()
    get_gateways.cache.clear()
    get_gateway_id.cache.clear()
    get_spark_pools.cache.clear()
    get_spark_pool_id.cache.clear()
    get_managed_identities.cache.clear()
    get_managed_identity_id.cache.clear()
    get_managed_private_endpoints.cache.clear()
    get_managed_private_endpoint_id.cache.clear()
    fab_logger.log_debug("Caches cleared")
