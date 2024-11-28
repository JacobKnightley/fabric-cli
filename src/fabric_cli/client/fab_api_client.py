import requests, time, json
from requests.adapters import HTTPAdapter, Retry

from fabric_cli.core import fab_logger
from fabric_cli.core import fab_constant
from fabric_cli.utils.fab_auth import FabAuth

from fabric_cli.utils import fab_files as files_utils
from fabric_cli.utils.fab_custom_exception import CustomError, FabricAPIError
from fabric_cli.utils import fab_ui as utils_ui


class ApiResponse:
    def __init__(self, status_code: int, text: str, headers: dict):
        self.status_code = status_code
        self.text = text
        self.headers = headers

    def append_text(self, text: str, total_pages: int = 0):
        try:
            original_text = json.loads(self.text)
            new_text = json.loads(text)

            for key, value in original_text.items():
                if isinstance(value, list) and key in new_text:
                    original_text[key].extend(new_text[key])

            original_text.pop("continuationToken", None)
            original_text.pop("continuationUri", None)
            original_text["total_pages"] = total_pages + 1

            self.text = json.dumps(original_text)
        except json.JSONDecodeError as e:
            raise CustomError(f"Error decoding JSON: {e}")

    def json(self):
        return json.loads(self.text)


def do_request(
    args,
    json=None,
    data=None,
    files=None,
    timeout_sec=240,
    continuation_token=None,
):
    json_file = getattr(args, "json_file", None)
    audience_value = getattr(args, "audience", None)
    headers_value = getattr(args, "headers", None)
    method = getattr(args, "method", "get")
    wait = getattr(args, "wait", False)
    raw_response = getattr(args, "raw_response", False)
    request_params = getattr(args, "request_params", {})
    uri = args.uri.split("?")[0]
    # Get query parameters from URI and add them to request_params extracted from args
    _params_from_uri = args.uri.split("?")[1] if len(args.uri.split("?")) > 1 else None
    if _params_from_uri:
        _params = _params_from_uri.split("&")
        for _param in _params:
            _key, _value = _param.split("=")
            request_params[_key] = _value

    if json_file is not None:
        json = files_utils.load_json_from_path(json_file)

    # Get endpoint and token, and set continuation token if present (pbi and storage audience)
    if audience_value == "storage":
        scope = fab_constant.SCOPE_ONELAKE_DEFAULT
        url = fab_constant.API_ENDPOINT_ONELAKE
    elif audience_value == "azure":
        scope = fab_constant.SCOPE_AZURE_DEFAULT
        url = fab_constant.API_ENDPOINT_AZURE
    else:
        scope = fab_constant.SCOPE_FABRIC_DEFAULT
        url = f"{fab_constant.API_ENDPOINT_FABRIC}/v1"

    if continuation_token:
        request_params["continuationToken"] = continuation_token

    # Build url
    url = f"https://{url}/{uri}"
    if request_params:
        url += f"?{requests.compat.urlencode(request_params)}"

    # Get token
    token = FabAuth().get_access_token(scope)

    # Build headers
    headers = {
        "Authorization": "Bearer " + str(token),
        "Content-Type": "application/json",
        "User-Agent": fab_constant.API_USER_AGENT,
    }

    if headers_value is not None:
        if isinstance(args.headers, dict):
            headers.update(args.headers)
        else:
            raise CustomError(
                "Invalid headers format. Expected dictionary.", fab_constant
            )

    try:
        session = requests.Session()
        retries_count = 3
        retries = Retry(
            total=retries_count, backoff_factor=1, status_forcelist=[502, 503, 504]
        )
        adapter = HTTPAdapter(max_retries=retries)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        request_params = {
            "headers": headers,
            "timeout": timeout_sec,
        }

        if files is not None:
            request_params["files"] = files
        elif json is not None:
            request_params["json"] = json
        elif data is not None:
            request_params["data"] = data

        for attempt in range(retries_count + 1):

            fab_logger.log_debug_http_request(
                method, url, headers, timeout_sec, attempt, json, data, files
            )
            response = session.request(method=method, url=url, **request_params)
            fab_logger.log_debug_http_response(
                response.status_code, response.headers, response.text
            )

            if raw_response:
                return response

            match response.status_code:
                case 401:
                    if check_token_expired(response):
                        utils_ui.print_info(
                            "Access token expired. Renewing access token..."
                        )
                        FabAuth().refresh_token(scope)
                        continue
                    raise CustomError(
                        "Unauthorized access - please check your credentials",
                        fab_constant.ERROR_UNAUTHORIZED,
                    )
                case 403:
                    raise CustomError(
                        "Forbidden access - you do not have permission to access this resource",
                        fab_constant.ERROR_FORBIDDEN,
                    )
                case 429:
                    retry_after = int(response.headers["Retry-After"])
                    utils_ui.print_info(
                        f"Rate limit exceeded. {attempt}º retrying attemp in {retry_after} seconds"
                    )
                    time.sleep(retry_after)
                    continue
                case 202 if wait and "x-ms-operation-id" in response.headers:
                    api_response = ApiResponse(
                        status_code=response.status_code,
                        text=response.text,
                        headers=response.headers,
                    )
                    utils_ui.print_info(f"Operation started. Polling for result...")
                    return handle_long_running_op(args, api_response)
                case c if c in [200, 201, 202, 204]:
                    api_response = ApiResponse(
                        status_code=response.status_code,
                        text=response.text,
                        headers=response.headers,
                    )
                    return handle_successful_response(args, api_response)
                case _:
                    if fab_constant.API_ENDPOINT_FABRIC in url:
                        raise FabricAPIError(response_text=response.text)
                    raise CustomError(
                        f"Unexpected error: {response.status_code} - {response.text}",
                        response.status_code,
                    )

    except requests.RequestException as ex:
        fab_logger.log_debug_http_request_exception(ex)
        raise CustomError(f"Unexpected error: {ex}")


def handle_successful_response(args, response: ApiResponse):
    if fab_constant.DEBUG:
        print_response_details(response)

    _continuation_token = None

    # In ADLS Gen2 / Onelake, check for x-ms-continuation token in response headers
    if "x-ms-continuation" in response.headers:
        utils_ui.print_info(
            f"Continuation token found for Onelake. Fetching next page of results..."
        )
        _continuation_token = response.headers["x-ms-continuation"]
    # In Fabric, check for continuation token in response text
    elif response.text != "" and response.text != "null":
        if "continuationToken" in response.text:
            _text = json.loads(response.text)
            if _text and "continuationToken" in _text:
                _continuation_token = _text["continuationToken"]
                utils_ui.print_info(
                    f"Continuation token found for Fabric. Fetching next page of results..."
                )

    if _continuation_token:
        _response = do_request(args, continuation_token=_continuation_token)
    if _continuation_token and _response.status_code == 200:
        response.status_code = 200
        response.append_text(_response.text)

    return response


def print_response_details(response):
    response_details = dict(
        {
            "status_code": response.status_code,
            "response": response.text,
            "headers": dict(response.headers),
        }
    )

    try:
        response_details["response"] = dict(json.loads(response.text))
    except json.JSONDecodeError:
        pass

    fab_logger.log_debug(json.dumps(dict(response_details), indent=4))


def handle_long_running_op(args, response, max_attempts=10):
    # Poll for the result of a long running operation
    # https://learn.microsoft.com/en-us/rest/api/fabric/articles/long-running-operation
    uri = f"operations/{response.headers['x-ms-operation-id']}"
    # interval = int(response.headers.get("Retry-After", "15"))

    attempts = 0
    while attempts < max_attempts:
        args.uri = uri
        args.method = "get"
        response = do_request(args)
        interval = (2**attempts - 1) / 2 if attempts > 0 else 0

        if response.status_code == 200:
            result_json = response.json()
            status = result_json.get("status")
            if status == "Succeeded":
                return fetch_operation_result(args, uri, response)
            elif status == "Running":
                log_operation_progress(result_json)
                time.sleep(interval)
                attempts += 1
            elif status == "Failed":
                raise CustomError(
                    f"Operation failed: {result_json.get('error')}",
                    fab_constant.ERROR_OPERATION_FAILED,
                )
        elif response.status_code == 202:
            time.sleep(interval)
            attempts += 1
        else:
            raise CustomError(
                f"Unexpected error: {response.status_code} - {response.text}",
                response.status_code,
            )

    raise TimeoutError(
        f"Polling for result at {uri} timed out after {max_attempts * interval} seconds"
    )


def fetch_operation_result(args, uri, original_response):
    try:
        args.uri = f"{uri}/result"
        args.method = "get"
        return do_request(args)
    except FabricAPIError as e:
        if e.status_code != "OperationHasNoResult":
            raise e
        # fab_logger.log_warning("Long Running Operation has no result")
        return original_response


def log_operation_progress(result_json):
    percentage_complete = result_json.get("percentageComplete")
    if percentage_complete is None:
        utils_ui.print_info("Operation is running...")
    else:
        utils_ui.print_info(f"Operation is running... {percentage_complete}% complete")


def check_token_expired(response):
    if response.status_code == 401:
        try:
            _text = json.loads(response.text)
            if _text.get("errorCode", "") == "TokenExpired":
                return True
        except json.JSONDecodeError:
            pass
    return False
