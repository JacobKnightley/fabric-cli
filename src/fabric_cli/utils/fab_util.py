# General utils
def process_nargs(arg):
    if isinstance(arg, list):
        return " ".join(arg).strip("\"'")
    return arg
