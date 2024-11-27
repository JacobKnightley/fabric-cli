from fabric_cli.core.fab_hiearchy import FabricElement, OneLakeItem


# General utils
def process_nargs(arg):
    if isinstance(arg, list):
        return " ".join(arg).strip("\"'")
    return arg


def remove_dotshortcut_from_path_for_onelake(path):
    return path.replace(".Shortcut", "")


def obtain_id_names_for_onelake(from_context: OneLakeItem, to_context: OneLakeItem):
    from_path_id, from_path_name = extract_paths(from_context)
    to_path_id, to_path_name = extract_paths(to_context)

    return from_path_id, from_path_name, to_path_id, to_path_name


def extract_paths(context: FabricElement):

    path_id = context.get_path_id().lstrip("/")
    path_name = context.get_path().lstrip("/")

    return path_id, path_name
