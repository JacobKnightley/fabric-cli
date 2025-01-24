import json

from fabric_cli.client import fab_api_item as item_api
from fabric_cli.client import fab_api_client as fabric_api


def create_managed_private_endpoint(args, payload):
    """https://learn.microsoft.com/en-us/rest/api/fabric/core/managed-private-endpoints/create-workspace-managed-private-endpoint?tabs=HTTP"""

    args.item_uri = "managedPrivateEndpoints"

    return item_api.create_item(args, payload, item_uri=True)


def get_managed_private_endpoint(args):
    """https://learn.microsoft.com/en-us/rest/api/fabric/core/managed-private-endpoints/get-workspace-managed-private-endpoint?tabs=HTTP"""

    args.item_uri = "managedPrivateEndpoints"

    return item_api.get_item(args, item_uri=True)


def delete_managed_private_endpoint(args, bypass_confirmation=False, debug=True):
    """https://learn.microsoft.com/en-us/rest/api/fabric/core/managed-private-endpoints/delete-workspace-managed-private-endpoint?tabs=HTTP"""

    args.item_uri = "managedPrivateEndpoints"

    return item_api.delete_item(
        args, bypass_confirmation=bypass_confirmation, item_uri=True, debug=debug
    )


def list_private_endpoints_by_azure_resource(args):

    args.audience = "azure"
    args.uri = (
        f"{args.resource_uri}/privateEndpointConnections?api-version=2021-11-01".lstrip(
            "/"
        )
    )
    args.method = "get"

    return fabric_api.do_request(args)


def approve_private_endpoint_connection(args):

    args.audience = "azure"
    args.uri = f"{args.resource_uri}?api-version=2021-11-01".lstrip("/")
    args.method = "put"

    payload = json.dumps(
        {
            "properties": {
                "privateLinkServiceConnectionState": {
                    "status": "Approved",
                    "description": "Approved by fab",
                }
            }
        }
    )

    return fabric_api.do_request(args, data=payload)
