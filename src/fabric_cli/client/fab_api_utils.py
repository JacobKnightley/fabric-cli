from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_client as fabric_api


def delete_resource(resource_name, args, bypass_confirmation, debug=True):
    if not bypass_confirmation:
        if ui.prompt_confirm():
            return do_delete_resource(resource_name, args)
        else:
            if debug:
                ui.print_warning("Resource deletion cancelled.")
    else:
        if debug:
            ui.print_warning("Executing force delete...")
        return do_delete_resource(resource_name, args, debug)


def do_delete_resource(resource_name, args, debug=True):
    if debug:
        ui.print_grey(f"Deleting '{args.name}.{resource_name}'...")
    response = fabric_api.do_request(args)

    if response.status_code == 200:
        if debug:
            ui.print_done(f"'{args.name}.{resource_name}' deleted")
        return True

    return False
