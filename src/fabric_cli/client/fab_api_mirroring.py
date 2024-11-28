from fabric_cli.client import fab_api_client as fabric_api
from fabric_cli.core import fab_state_config as config
from fabric_cli.core import fab_constant as c
from fabric_cli.client import fab_api_utils as api_utils


def start_mirorring(args, bypass_confirmation=False, debug=True):
    """https://learn.microsoft.com/en-us/rest/api/fabric/mirroreddatabase/mirroring/start-mirroring?tabs=HTTP"""

    ws_id = args.ws_id
    db_id = args.id
    args.uri = f"workspaces/{ws_id}/mirroredDatabases/{db_id}/startMirroring"
    args.method = "post"

    return api_utils.start_resource(args, bypass_confirmation, debug)


def stop_mirorring(args, bypass_confirmation=False, debug=True):
    """https://learn.microsoft.com/en-us/rest/api/fabric/mirroreddatabase/mirroring/stop-mirroring?tabs=HTTP"""

    ws_id = args.ws_id
    db_id = args.id
    args.uri = f"workspaces/{ws_id}/mirroredDatabases/{db_id}/stopMirroring"
    args.method = "post"

    return api_utils.stop_resource(args, bypass_confirmation, debug)
