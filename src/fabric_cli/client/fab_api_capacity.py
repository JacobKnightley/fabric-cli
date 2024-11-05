from fabric_cli.client import fab_api_client as fabric_api


def list_capacities(args):
    """https://learn.microsoft.com/en-us/rest/api/fabric/core/capacities/list-capacities?tabs=HTTP"""

    args.uri = "capacities"
    args.method = "get"

    return fabric_api.do_request(args)
