from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.client import fab_api_client as fabric_api


def delete_resource(args, bypass_confirmation, debug=True):
    if not bypass_confirmation:
        if utils_ui.prompt_confirm():
            return do_delete_resource(args)
        else:
            if debug:
                utils_ui.print_warning("Resource deletion cancelled")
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
    elif response.status_code in [201, 202]:
        if debug:
            utils_ui.print_done(f"'{args.name}' is being deleted")
        return True

    return False


def start_resource(args, bypass_confirmation, debug=True):
    if not bypass_confirmation:
        if utils_ui.prompt_confirm():
            return do_start_resource(args, debug)
        else:
            if debug:
                utils_ui.print_warning("Resource start cancelled.")
    else:
        if debug:
            utils_ui.print_warning("Executing force start...")
        return do_start_resource(args, debug)


def do_start_resource(args, debug=True):
    if debug:
        utils_ui.print_grey(f"Starting '{args.name}'...")
    response = fabric_api.do_request(args)

    if response.status_code == 200:
        if debug:
            utils_ui.print_done(f"'{args.name}' started")
        return True
    elif response.status_code in [201, 202]:
        if debug:
            utils_ui.print_done(f"'{args.name}' is starting")
        return True

    return False


def stop_resource(args, bypass_confirmation, debug=True):
    if not bypass_confirmation:
        if utils_ui.prompt_confirm():
            return do_stop_resource(args, debug)
        else:
            if debug:
                utils_ui.print_warning("Resource stop cancelled.")
    else:
        if debug:
            utils_ui.print_warning("Executing force stop...")
        return do_stop_resource(args, debug)


def do_stop_resource(args, debug=True):
    if debug:
        utils_ui.print_grey(f"Stopping '{args.name}'...")
    response = fabric_api.do_request(args)

    if response.status_code == 200:
        if debug:
            utils_ui.print_done(f"'{args.name}' stopped")
        return True
    elif response.status_code in [201, 202]:
        if debug:
            utils_ui.print_done(f"'{args.name}' is stopping")

    return False


def assign_resource(args, payload, bypass_confirmation, debug=True):
    if not bypass_confirmation:
        if utils_ui.prompt_confirm():
            return do_assign_resource(args, payload, debug)
        else:
            if debug:
                utils_ui.print_warning("Resource assignment cancelled.")
    else:
        if debug:
            utils_ui.print_warning("Executing force assignment...")
        return do_assign_resource(args, payload, debug)


def do_assign_resource(args, payload, debug=True):
    if debug:
        utils_ui.print_grey(f"Assigning '{args.name}'...")
    response = fabric_api.do_request(args, data=payload)

    if response.status_code == 200:
        if debug:
            utils_ui.print_done(f"'{args.name}' assigned")
        return True
    elif response.status_code in [201, 202]:
        if debug:
            utils_ui.print_done(f"'{args.name}' is being assigned")
        return True

    return False


def unassign_resource(args, bypass_confirmation, payload=None, debug=True):
    if not bypass_confirmation:
        if utils_ui.prompt_confirm():
            return do_unassign_resource(args, payload, debug)
        else:
            if debug:
                utils_ui.print_warning("Resource unassignment cancelled.")
    else:
        if debug:
            utils_ui.print_warning("Executing force unassignment...")
        return do_unassign_resource(args, payload, debug)


def do_unassign_resource(args, payload=None, debug=True):
    if debug:
        utils_ui.print_grey(f"Unassigning '{args.name}'...")
    response = fabric_api.do_request(args, data=payload)

    if response.status_code == 200:
        if debug:
            utils_ui.print_done(f"'{args.name}' unassigned")
        return True
    elif response.status_code in [201, 202]:
        if debug:
            utils_ui.print_done(f"'{args.name}' is being unassigned")
        return True

    return False
