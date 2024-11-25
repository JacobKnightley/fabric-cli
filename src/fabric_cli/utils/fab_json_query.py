import json
import jmespath

from fabric_cli.core import fab_logger
from fabric_cli.utils import fab_ui as ui


def search(definition, json_path, verbose=False):
    if not json_path:
        max_depth = float("inf") if verbose else 4
        paths = _get_json_paths(definition, max_depth=max_depth)
        # for path in paths:
        #     ui.print_grey(path)
        return "\n".join(paths)
    else:
        try:
            result = jmespath.search(json_path, definition)
            if isinstance(result, (dict, list)):
                return json.dumps(result, indent=2)
            return str(result)
        except Exception as e:
            if "." or "*" == json_path:
                return json.dumps(definition, indent=2)
            else:
                fab_logger.log_error(
                    "Not a valid jmespath query (https://jmespath.org)"
                )
                return None


def _get_json_paths(json_obj, current_path="", depth=0, max_depth=4):
    paths = []

    if isinstance(json_obj, dict):
        # If the current object is a dictionary, traverse its keys
        for key, value in json_obj.items():
            new_path = f"{current_path}.{key}" if current_path else key
            if depth < max_depth:
                paths.extend(_get_json_paths(value, new_path, depth + 1, max_depth))
            else:
                # If we've reached max depth, only add the path
                paths.append(new_path)

    elif isinstance(json_obj, list):
        # If the current object is a list, traverse its items
        for idx, value in enumerate(json_obj):
            new_path = f"{current_path}[{idx}]"
            if depth < max_depth:
                paths.extend(_get_json_paths(value, new_path, depth + 1, max_depth))
            else:
                # If we've reached max depth, only add the path
                paths.append(new_path)

    else:
        # If it's neither a dictionary nor a list, it's a leaf node (a scalar value)
        paths.append(current_path)

    return paths
