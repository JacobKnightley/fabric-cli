# General utils
def process_nargs(arg):
    if isinstance(arg, list):
        return " ".join(arg).strip("\"'")
    return arg


def remove_dotshortcut_from_path_for_onelake(path):
    return path.replace(".Shortcut", "")
