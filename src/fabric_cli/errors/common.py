# Copyright (c) Microsoft Corporation.
# Licensed under the EULA license.


from typing import Optional, Tuple
from requests import Response


class CommonErrors:

    @staticmethod
    def invalid_element_type(element_type: str) -> str:
        return f"{element_type} is not a valid FabricElement"

    @staticmethod
    def invalid_workspace_type(workspace_type: str) -> str:
        return f"{workspace_type} is not a valid FabricWorkspaceType"

    @staticmethod
    def invalid_item_type(item_type: str) -> str:
        return f"{item_type} is not a valid FabricItemType"

    @staticmethod
    def invalid_virtual_workspace_type(vws_type: str) -> str:
        return f"{vws_type} is not a valid FabricVirtualWorkspaceType"

    @staticmethod
    def invalid_virtual_item_container_type(vic_type: str) -> str:
        return f"{vic_type} is not a valid FabricVirtualItemContainerType"

    @staticmethod
    def file_or_directory_not_exists() -> str:
        return "No such file or directory"

    @staticmethod
    def invalid_json_format() -> str:
        return "Invalid JSON format"

    @staticmethod
    def type_not_supported(type_name: str) -> str:
        return f"Type {type_name} not supported"

    @staticmethod
    def invalid_path(path: Optional[str] = None) -> str:
        return f"Invalid path '{path}'" if path else "Invalid path"

    @staticmethod
    def invalid_guid(parameter_name: str) -> str:
        return f"Paramaeter '{parameter_name}' must be a valid GUID"

    @staticmethod
    def unauthorized() -> str:
        return "Unauthorized access - please check your credentials"

    @staticmethod
    def forbidden() -> str:
        return "Forbidden access - you do not have permission to access this resource"

    @staticmethod
    def max_retries_exceeded(retries_count: int) -> str:
        return f"Max retries exceeded ({retries_count})"

    @staticmethod
    def unexpected_error_response(http_status_code: int, message: str) -> str:
        return f"Unexpected error: {http_status_code} - {message}"

    @staticmethod
    def unexpected_error(error: str) -> str:
        return f"Unexpected error: {error}"

    @staticmethod
    def operation_failed(error: str) -> str:
        return f"Operation failed: {error}"

    @staticmethod
    def operation_cancelled(error: str) -> str:
        return f"Operation cancelled: {error}"

    @staticmethod
    def invalid_headers_format() -> str:
        return "Invalid headers format, expected dictionary"

    @staticmethod
    def invalid_json_content(content: str, error: Optional[str]) -> str:
        base_msg = f"Invalid JSON content: {content}"
        return f"{base_msg}. Error: {error}" if error else base_msg

    @staticmethod
    def unexpected_response(status_code: int, response_text: str) -> str:
        return f"Unexpected response: {status_code} - {response_text}"

    @staticmethod
    def resource_not_found(resource: Optional[dict] = None) -> str:
        return (
            f"{resource['type']} not found '{resource['name']}'"
            if resource
            else "Resource not found - please check the resource name"
        )

    @staticmethod
    def identity_not_found(identity: str) -> str:
        return f"'{identity}' identity not found"

    @staticmethod
    def json_decode_error(error: str) -> str:
        return f"JSON decode error: {error}"

    @staticmethod
    def traversing_not_supported(path: str) -> str:
        return f"Traversing into {path} is not supported"

    @staticmethod
    def personal_workspace_not_found() -> str:
        return "Personal workspace not found"

    @staticmethod
    def personal_workspace_user_auth_only() -> str:
        return "Personal workspace is only available in user authentication"

    @staticmethod
    def folder_not_found(folder: str, item_name: str, valid_folders: str) -> str:
        return f"Folder '{folder}' not found in item '{item_name}'. Valid folders are: {valid_folders}"

    @staticmethod
    def path_not_found(path: str) -> str:
        return f"Path '{path}' not found"

    @staticmethod
    def item_not_supported_in_context(item_type: str, context_type: str) -> str:
        return f"Item {item_type} not supported in {context_type}"

    @staticmethod
    def item_not_supported(item_type: str) -> str:
        return f"Item {item_type} not supported"
