from fabric_cli.client import fab_api_client as fabric_api
from fabric_cli.client import fab_api_utils as api_utils
from fabric_cli.client import fab_api_item as item_api


def create_spark_pool(args, payload):
    """https://learn.microsoft.com/en-us/rest/api/fabric/spark/custom-pools/create-workspace-custom-pool?tabs=HTTP"""

    args.item_uri = "spark/pools"

    return item_api.create_item(args, payload, item_uri=True)


def get_spark_pool(args):
    """https://learn.microsoft.com/en-us/rest/api/fabric/spark/custom-pools/get-workspace-custom-pool?tabs=HTTP"""

    args.item_uri = "spark/pools"

    return item_api.get_item(args, item_uri=True)


def update_spark_pool(args, payload):
    """https://learn.microsoft.com/en-us/rest/api/fabric/spark/custom-pools/update-workspace-custom-pool?tabs=HTTP"""

    args.item_uri = "spark/pools"

    return item_api.update_item(args, payload, item_uri=True)


def delete_spark_pool(args, bypass_confirmation=False, debug=True):
    """https://learn.microsoft.com/en-us/rest/api/fabric/spark/custom-pools/delete-workspace-custom-pool?tabs=HTTP"""

    args.item_uri = "spark/pools"

    return item_api.delete_item(
        args, bypass_confirmation=bypass_confirmation, item_uri=True, debug=debug
    )
