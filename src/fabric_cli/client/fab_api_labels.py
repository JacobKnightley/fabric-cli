from fabric_cli.client import fab_api_client as fabric_api


def set_sensi_labels(args, payload):
    """https://learn.microsoft.com/en-us/rest/api/fabric/admin/labels/bulk-set-labels?tabs=HTTP"""

    args.uri = f"admin/items/bulkSetLabels"
    args.method = "post"

    response = fabric_api.do_request(args, file=payload, Debug=False)

    return response


def remove_sensi_labels(args, payload):
    """https://learn.microsoft.com/en-us/rest/api/fabric/admin/labels/bulk-remove-labels?tabs=HTTP"""

    args.uri = f"admin/items/bulkRemoveLabels"
    args.method = "post"

    response = fabric_api.do_request(args, file=payload, Debug=False)

    return response
