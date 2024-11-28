from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.client import fab_api_client as fabric_api


def delete_resource(args, bypass_confirmation, debug=True):
    if not bypass_confirmation:
        if utils_ui.prompt_confirm():
            return do_delete_resource(args)
        else:
            if debug:
                utils_ui.print_warning("Resource deletion cancelled.")
    else:
        if debug:
            utils_ui.print_warning("Executing force delete...")
        return do_delete_resource(args, debug)


def do_delete_resource(args, debug=True):
    if debug:
        utils_ui.print_grey(f"Deleting '{args.name}'...")
    response = fabric_api.do_request(args)

    if response.status_code == 200:
        if debug:
            utils_ui.print_done(f"'{args.name}' deleted")
        return True

    return False
