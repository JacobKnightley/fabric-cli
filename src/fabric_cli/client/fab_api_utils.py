from fabric_cli.client import fab_api_client as fabric_api
from fabric_cli.utils import fab_ui as utils_ui


def delete_resource(args, bypass_confirmation, debug=True, operation="delete"):
    if not bypass_confirmation:
        if utils_ui.prompt_confirm():
            return do_delete_resource(args, operation=operation)
        else:
            if debug:
                utils_ui.print_warning(f"Resource {operation} cancelled")
    else:
        if debug:
            utils_ui.print_warning(f"Executing force {operation}...")
        return do_delete_resource(args, debug=debug, operation=operation)


def do_delete_resource(args, debug=True, operation="delete"):
    if debug:
        utils_ui.print_grey(f"{to_gerund_capitalized(operation)} '{args.name}'...")
    response = fabric_api.do_request(args)

    if response.status_code == 200:
        if debug:
            utils_ui.print_done(f"'{args.name}' {operation}d")
        return True
    elif response.status_code in [201, 202]:
        if debug:
            utils_ui.print_done(f"'{args.name}' is being {operation}d")
        return True

    return False


def start_resource(args, bypass_confirmation, debug=True):
    if not bypass_confirmation:
        if utils_ui.prompt_confirm():
            return do_start_resource(args, debug)
        else:
            if debug:
                utils_ui.print_warning("Resource start cancelled")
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
                utils_ui.print_warning("Resource stop cancelled")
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
                utils_ui.print_warning("Resource assignment cancelled")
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
                utils_ui.print_warning("Resource unassignment cancelled")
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


def to_gerund_capitalized(operation):
    if operation.endswith("e") and not operation.endswith("ee"):
        result = f"{operation[:-1]}ing"
    else:
        result = f"{operation}ing"
    return result.capitalize()
