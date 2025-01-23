import datetime
import os
import random
import string
from collections import defaultdict
from typing import DefaultDict

cassette_resource_counters: DefaultDict[str, int] = defaultdict(int)
generated_name_mapping = {}


def generate_random_string(
    vcr_instance, cassette_name, prefix="fabcli", length=10, type=None
):
    if not vcr_instance or not cassette_name:
        raise ValueError(
            "VCR instance and cassette name are required to generate random string"
        )

    if length < 5:
        raise ValueError("Minimum length for random string should be 5")

    global cassette_resource_counters

    cassette_path = os.path.join(vcr_instance.cassette_library_dir, cassette_name)
    cassette_resource_counters[cassette_path] += 1

    moniker = "{}{:06}".format(prefix, cassette_resource_counters[cassette_path])

    if vcr_instance.record_mode == "all":
        if type == "workspace":
            # Add creation timestamp for WS - to allow cleanup based on creation time.
            name = prefix + str(datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S"))
        else:
            name = prefix + "".join(
                random.choices(string.ascii_lowercase + string.digits, k=length)
            )
        generated_name_mapping[name] = moniker
        return name

    return moniker


def replace_names_in_request(request):
    # Replace names in the request body and URI using the mapping
    global generated_name_mapping
    for old, new in generated_name_mapping.items():
        # Replace in request body
        if _is_text_payload(request) and request.body:
            body = (
                str(request.body, "utf-8")
                if isinstance(request.body, bytes)
                else str(request.body)
            )
            if old in body:
                request.body = body.replace(old, new)

        # Replace in request URI
        if request.uri and old in request.uri:
            request.uri = request.uri.replace(old, new)

    return request


def replace_names_in_response(response):
    # Replace names in the response body using the mapping
    global generated_name_mapping
    for old, new in generated_name_mapping.items():
        if _is_text_payload(response) and response["body"]["string"]:
            body = response["body"]["string"]
            if isinstance(body, bytes):
                body = body.decode("utf-8")
            if old in body:
                response["body"]["string"] = body.replace(old, new).encode("utf-8")

    return response


def _is_text_payload(entity):
    text_content_list = ["application/json", "application/xml", "text/"]

    content_type = _get_content_type(entity)
    if content_type:
        return any(content_type.startswith(x) for x in text_content_list)
    return True


def _get_content_type(entity):
    # 'headers' is a field of 'request', but it is a dict-key in 'response'
    headers = getattr(entity, "headers", None)
    if headers is None:
        headers = entity.get("headers")

    content_type = None
    if headers:
        content_type = headers.get("content-type", None)
        if content_type:
            # content-type could an array from response, let us extract it out
            content_type = (
                content_type[0] if isinstance(content_type, list) else content_type
            )
            content_type = content_type.split(";")[0].lower()
    return content_type
