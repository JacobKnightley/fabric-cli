import base64
import datetime
import json
import os
import random
import string
from collections import defaultdict
from typing import DefaultDict

from tests.test_commands.data.static_test_data import (
    get_static_data,
    get_mock_data,
    StaticTestData,
)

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


def process_request(request):
    global generated_name_mapping

    if _is_text_payload(request) and request.body:
        body_str = (
            str(request.body, "utf-8")
            if isinstance(request.body, bytes)
            else str(request.body)
        )

        # 1) Normal JSON string replacements in any fields that aren’t base64.
        for old, new in generated_name_mapping.items():
            if old in body_str:
                body_str = body_str.replace(old, new)

        body_str = _process_string_data(body_str)

        data = json.loads(body_str)

        # Now we have a Python dict for the JSON.
        # 2) Specifically handle base64-encoded payloads in data["definition"]["parts"]
        _replace_inline_base64(data, generated_name_mapping)

        _process_json_data_recursively(data, False)

        # Re-serialize the modified data back to JSON
        new_body_str = json.dumps(data)
        request.body = new_body_str

    # Also do replacements in the URI
    for old, new in generated_name_mapping.items():
        if old in request.uri:
            request.uri = request.uri.replace(old, new)

    request.uri = _process_string_data(request.uri)

    return request


def process_response(response):
    global generated_name_mapping

    if _is_text_payload(response) and response["body"]["string"]:
        body = response["body"]["string"]
        body_str = str(body, "utf-8") if isinstance(body, bytes) else str(body)

        if not body_str or body_str == "" or body_str == "null":
            return response

        # 1) Normal JSON string replacements in any fields that aren’t base64.
        for old, new in generated_name_mapping.items():
            if old in body_str:
                body_str = body_str.replace(old, new)

        body_str = _process_string_data(body_str)

        try:
            data = json.loads(body_str)

            # Now we have a Python dict for the JSON.
            # 2) Specifically handle base64-encoded payloads in data["definition"]["parts"]
            _replace_inline_base64(data, generated_name_mapping)

            _process_json_data_recursively(data, True)

            # Re-serialize the modified data back to JSON
            new_body_str = json.dumps(data)
            response["body"]["string"] = new_body_str.encode("utf-8")
        except json.decoder.JSONDecodeError:
            # If decoding fails, skip
            pass

    headers = response["headers"]
    _process_headers(headers)

    return response


def _process_headers(headers):
    for key, values in headers.items():
        headers[key] = [_process_string_data(v) for v in values]


def _process_string_data(data: str) -> str:
    updated_data = data
    updated_data = _replace_user_details(updated_data)
    updated_data = _replace_subscription(updated_data)
    updated_data = _replace_sp_id(updated_data)
    return updated_data


def _replace_user_details(data: str) -> str:
    updated_data = data

    user_id = get_static_data().user.id
    if user_id and user_id in updated_data:
        updated_data = updated_data.replace(user_id, get_mock_data().user.id)

    user_upn = get_static_data().user.upn
    if user_upn and user_upn in updated_data:
        updated_data = updated_data.replace(user_upn, get_mock_data().user.upn)

    return updated_data


def _replace_subscription(data: str) -> str:
    subscription_id = get_static_data().azure_subscription_id
    if subscription_id and subscription_id in data:
        return data.replace(subscription_id, get_mock_data().azure_subscription_id)
    else:
        return data


def _replace_sp_id(data: str) -> str:
    sp_id = get_static_data().service_principal.id
    if sp_id and sp_id in data:
        return data.replace(sp_id, get_mock_data().service_principal.id)
    else:
        return data


def _replace_inline_base64(data, mapping):
    """
    Finds and processes any part in data["definition"]["parts"]
    where payloadType == "InlineBase64". Decodes the payload,
    does string replacements, and re-encodes it.
    """
    definition = data.get("definition")
    if not isinstance(definition, dict):
        return

    parts = definition.get("parts", [])
    for part in parts:
        if part.get("payloadType") == "InlineBase64":
            original_payload = part.get("payload")
            if not original_payload:
                continue

            try:
                decoded_bytes = base64.b64decode(original_payload)
                decoded_str = decoded_bytes.decode("utf-8")
                for old, new in mapping.items():
                    decoded_str = decoded_str.replace(old, new)

                reencoded = base64.b64encode(decoded_str.encode("utf-8")).decode(
                    "utf-8"
                )
                part["payload"] = reencoded
            except Exception:
                # If decoding fails (not valid base64) or not valid UTF-8, skip
                pass


def _process_json_data_recursively(data, is_response: bool):
    _remove_credentials_details(data)
    if is_response:
        _replace_response_connection_details(data)
    else:
        _replace_request_connection_details(data)

    if isinstance(data, dict):
        for _, value in data.items():
            _process_json_data_recursively(value, is_response)

    if isinstance(data, list):
        for obj in data:
            _process_json_data_recursively(obj, is_response)


def _remove_credentials_details(data: dict):
    if isinstance(data, dict) and "credentialDetails" in data:
        data["credentialDetails"] = "mocked_credential_details"


def _replace_response_connection_details(data: dict):
    if isinstance(data, dict) and "connectionDetails" in data:
        connection_details = data["connectionDetails"]
        if "path" in connection_details and (
            connection_details["path"] == _get_sql_server_path(get_static_data())
            or connection_details["path"] == _get_sql_server_path(get_mock_data())
        ):
            data["connectionDetails"] = {
                "path": _get_sql_server_path(get_mock_data()),
                "type": connection_details["type"],
            }
        else:
            data["connectionDetails"] = {
                "path": "connection_details_mock_path",
                "type": "connection_details_mock_type",
            }


def _replace_request_connection_details(data: dict):
    if isinstance(data, dict) and "connectionDetails" in data:
        data["connectionDetails"] = "mock_request_connection_details"


def _get_sql_server_path(test_data: StaticTestData) -> str:
    return f"{test_data.sql_server.server}.database.windows.net;{test_data.sql_server.database}"


def _is_text_payload(entity):
    # Currently, we only support json payloads
    text_content_list = ["application/json"]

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
        content_type = headers.get("content-type", headers.get("Content-Type", None))
        if content_type:
            # content-type could an array from response, let us extract it out
            content_type = (
                content_type[0] if isinstance(content_type, list) else content_type
            )
            content_type = content_type.split(";")[0].lower()
    return content_type
