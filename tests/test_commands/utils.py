from pathlib import PurePosixPath


def cli_path_join(*args) -> str:
    """
    Fabric CLI uses POSIX path. This util build the Fabric CLI path from list of path parts
    Args:
        args: The path parts.
    Returns:
        str: The POSIX path string.
    """
    return PurePosixPath(*args).as_posix()
