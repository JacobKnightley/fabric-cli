from argparse import Namespace
from unittest.mock import patch

import pytest

from fabric_cli.client.fab_api_client import (
    _transform_workspace_url_for_private_link_if_needed,
    do_request,
)
from fabric_cli.core import fab_constant
from fabric_cli.core.fab_auth import FabAuth
from fabric_cli.core.fab_exceptions import FabricAPIError


@pytest.mark.parametrize("private_link_enabled_config_value", [True, "True", "true"])
def test_transform_workspace_url_success(
    mock_fab_set_state_config, private_link_enabled_config_value
):
    """Test successful transformation of workspace URL"""
    workspace_id = "12345678-1234-5678-9abc-123456789012"
    workspace_id_clean = "12345678123456789abc123456789012"
    uri = f"workspaces/{workspace_id}/items"
    url = f"api.fabric.microsoft.com"

    mock_fab_set_state_config(
        fab_constant.FAB_WS_PRIVATE_LINKS_ENABLED, private_link_enabled_config_value
    )

    result = _transform_workspace_url_for_private_link_if_needed(url, uri)

    expected = f"{workspace_id_clean}.z12.w.api.fabric.microsoft.com"
    assert result == expected


@pytest.mark.parametrize(
    "private_link_enabled_config_value", [False, None, "", "false"]
)
def test_transform_workspace_url_disabled_feature_success(
    mock_fab_set_state_config, private_link_enabled_config_value
):
    """Test that transformation is skipped when feature is disabled"""
    workspace_id = "12345678-1234-5678-9abc-123456789012"
    uri = f"workspaces/{workspace_id}/items"
    url = f"api.fabric.microsoft.com"

    mock_fab_set_state_config(
        fab_constant.FAB_WS_PRIVATE_LINKS_ENABLED, private_link_enabled_config_value
    )
    result = _transform_workspace_url_for_private_link_if_needed(url, uri)

    assert result == url


def test_transform_workspace_url_admin_api_skipped_success(setup_default_private_links):
    """Test that admin APIs are skipped"""
    workspace_id = "12345678-1234-5678-9abc-123456789012"
    uri = f"aDMin/workspaces/{workspace_id}/items"
    url = f"api.fabric.microsoft.com"

    result = _transform_workspace_url_for_private_link_if_needed(url, uri)
    assert result == url  # Should return original URL unchanged


def test_transform_workspace_url_no_workspace_id_success(setup_default_private_links):
    """Test that URLs without workspace ID are not transformed"""
    uri = "v1/items/list"
    url = f"api.fabric.microsoft.com"

    result = _transform_workspace_url_for_private_link_if_needed(url, uri)
    assert result == url  # Should return original URL unchanged


def test_should_not_transform_workspace_url_when_invalid_workspace_id_format_success(
    setup_default_private_links,
):
    """Test that URLs with invalid workspace ID format are not transformed"""
    uri = "v1/workspaces/invalid-id/items"
    url = f"api.fabric.microsoft.com"

    result = _transform_workspace_url_for_private_link_if_needed(url, uri)
    assert result == url  # Should return original URL unchanged


def test_transform_workspace_url_case_insensitive_success(setup_default_private_links):
    """Test that workspace ID matching is case insensitive"""
    workspace_id = "ABCDEF78-1234-5678-9ABC-123456789012"
    workspace_id_clean = workspace_id.replace("-", "")
    uri = f"V1/WORKSPACES/{workspace_id}/ITEMS"
    url = f"api.fabric.microsoft.com"

    result = _transform_workspace_url_for_private_link_if_needed(url, uri)
    expected = f"{workspace_id_clean}.zAB.w.api.fabric.microsoft.com"
    assert result == expected


def test_transform_workspace_url_different_region_codes_success(
    setup_default_private_links,
):
    """Test transformation with different region codes (first 2 chars of workspace ID)"""
    test_cases = [
        ("AB345678-1234-5678-9abc-123456789012", "zAB"),
        ("12345678-1234-5678-9abc-123456789012", "z12"),
        ("cd345678-1234-5678-9abc-123456789012", "zcd"),
        ("99345678-1234-5678-9abc-123456789012", "z99"),
    ]

    for workspace_id, expected_suffix in test_cases:
        workspace_id_clean = workspace_id.replace("-", "")
        uri = f"v1/workspaces/{workspace_id}/items"
        url = f"api.fabric.microsoft.com"

        result = _transform_workspace_url_for_private_link_if_needed(url, uri)

        expected = f"{workspace_id_clean}.{expected_suffix}.w.api.fabric.microsoft.com"
        assert result == expected, f"Failed for workspace_id: {workspace_id}"


def test_transform_workspace_url_complex_path_success(setup_default_private_links):
    """Test transformation with complex URI path"""
    workspace_id = "12345678-1234-5678-9abc-123456789012"
    workspace_id_clean = workspace_id.replace("-", "")
    uri = f"v1/workspaces/{workspace_id}/items/456/definitions/789"
    url = f"api.fabric.microsoft.com"

    result = _transform_workspace_url_for_private_link_if_needed(url, uri)

    expected = f"{workspace_id_clean}.z12.w.api.fabric.microsoft.com"
    assert result == expected


# OneLake-specific tests for private link transformation
def test_transform_onelake_url_with_workspace_id_as_first_segment_success(
    setup_default_private_links,
):
    """Test OneLake URL transformation when workspace ID is the first segment"""
    workspace_id = "5c6aab84-5000-45f9-be8b-9adf23b72d0e"
    workspace_id_clean = workspace_id.replace("-", "")
    uri = f"{workspace_id}/4592a558-698d-4353-acb3-72f9da3fe4d9/Files/test.txt"
    url = "onelake.dfs.fabric.microsoft.com"

    result = _transform_workspace_url_for_private_link_if_needed(
        url, uri, is_onelake_api=True
    )

    expected = f"{workspace_id_clean}.z5c.{url}"
    assert result == expected


def test_transform_onelake_url_with_fabric_workspaces_pattern_no_transformation_success(
    setup_default_private_links,
):
    """Test OneLake URL is NOT transformed when using Fabric workspaces pattern (OneLake only handles first segment GUID)"""
    workspace_id = "5c6aab84-5000-45f9-be8b-9adf23b72d0e"
    uri = f"workspaces/{workspace_id}/items/4592a558-698d-4353-acb3-72f9da3fe4d9/dataAccessRoles"
    url = "onelake.dfs.fabric.microsoft.com"

    result = _transform_workspace_url_for_private_link_if_needed(
        url, uri, is_onelake_api=True
    )

    # Should return original URL unchanged since OneLake doesn't handle workspaces pattern
    assert result == url


def test_transform_onelake_url_no_transformation_when_no_guid_first_segment_success(
    setup_default_private_links,
):
    uri = "Files/test.txt"
    url = "onelake.dfs.fabric.microsoft.com"

    result = _transform_workspace_url_for_private_link_if_needed(
        url, uri, is_onelake_api=True
    )

    assert result == url  # Should return original URL unchanged


def test_transform_onelake_url_no_transformation_when_invalid_guid_first_segment_success(
    setup_default_private_links,
):
    uri = "invalid-guid/Files/test.txt"
    url = "onelake.dfs.fabric.microsoft.com"

    result = _transform_workspace_url_for_private_link_if_needed(
        url, uri, is_onelake_api=True
    )

    assert result == url  # Should return original URL unchanged


def test_transform_onelake_url_case_insensitive_workspace_id_success(
    setup_default_private_links,
):
    workspace_id = "ABCDEF84-5000-45F9-BE8B-9ADF23B72D0E"
    workspace_id_clean = workspace_id.replace("-", "")
    uri = f"{workspace_id}/4592a558-698d-4353-acb3-72f9da3fe4d9/Files/test.txt"
    url = "onelake.dfs.fabric.microsoft.com"

    result = _transform_workspace_url_for_private_link_if_needed(
        url, uri, is_onelake_api=True
    )

    expected = f"{workspace_id_clean}.zAB.{url}"
    assert result == expected


def test_transform_onelake_url_different_region_codes_success(
    setup_default_private_links,
):
    test_cases = [
        ("12345678-1234-5678-9abc-123456789012", "z12"),
        ("ab345678-1234-5678-9abc-123456789012", "zab"),
        ("CD345678-1234-5678-9abc-123456789012", "zCD"),
        ("99345678-1234-5678-9abc-123456789012", "z99"),
    ]

    for workspace_id, expected_suffix in test_cases:
        workspace_id_clean = workspace_id.replace("-", "")
        uri = f"{workspace_id}/4592a558-698d-4353-acb3-72f9da3fe4d9/Files/test.txt"
        url = "onelake.dfs.fabric.microsoft.com"

        result = _transform_workspace_url_for_private_link_if_needed(
            url, uri, is_onelake_api=True
        )

        expected = f"{workspace_id_clean}.{expected_suffix}.{url}"
        assert result == expected, f"Failed for workspace_id: {workspace_id}"


@pytest.mark.parametrize(
    "private_link_enabled_config_value", [False, None, "", "false"]
)
def test_transform_onelake_url_disabled_feature_success(
    mock_fab_set_state_config, private_link_enabled_config_value
):
    workspace_id = "5c6aab84-5000-45f9-be8b-9adf23b72d0e"
    uri = f"{workspace_id}/4592a558-698d-4353-acb3-72f9da3fe4d9/Files/test.txt"
    url = "onelake.dfs.fabric.microsoft.com"

    mock_fab_set_state_config(
        fab_constant.FAB_WS_PRIVATE_LINKS_ENABLED, private_link_enabled_config_value
    )
    result = _transform_workspace_url_for_private_link_if_needed(
        url, uri, is_onelake_api=True
    )

    assert result == url


def test_transform_fabric_url_no_transformation_when_guid_first_segment_success(
    setup_default_private_links,
):
    workspace_id = "5c6aab84-5000-45f9-be8b-9adf23b72d0e"
    uri = f"{workspace_id}/4592a558-698d-4353-acb3-72f9da3fe4d9/Files/test.txt"
    url = "api.fabric.microsoft.com"

    result = _transform_workspace_url_for_private_link_if_needed(url, uri)

    # Should return original URL unchanged since Fabric APIs only handle workspaces pattern
    assert result == url


def test_transform_workspace_url_with_hostname_argument(setup_default_private_links):
    workspace_id = "12345678-1234-5678-9abc-123456789012"
    uri = f"workspaces/{workspace_id}/items"
    url = "api.fabric.microsoft.com"
    custom_hostname = "custom.host.com"

    result = _transform_workspace_url_for_private_link_if_needed(
        url, uri, hostname=custom_hostname
    )
    assert result == custom_hostname


@patch.object(FabAuth(), "get_access_token", return_value="dummy-token")
def test_do_request_fabric_api_error_raised_on_failed_response(mock_get_token):

    class DummyResponse:
        def __init__(self):
            self.status_code = 500
            self.text = '{"message": "Some Error Message", "errorCode": "ErrorCode"}'
            self.headers = {}

    dummy_args = Namespace()
    dummy_args.uri = "workspaces/12345678-1234-5678-9abc-123456789012/items"
    dummy_args.method = "get"
    dummy_args.audience = None

    with patch("requests.Session.request", return_value=DummyResponse()):
        with pytest.raises(FabricAPIError) as excinfo:
            do_request(dummy_args, hostname="custom.hostname.com")
        assert "Some Error Message" == excinfo.value.message
        assert "ErrorCode" == excinfo.value.status_code


@pytest.fixture()
def setup_default_private_links(mock_fab_set_state_config):
    mock_fab_set_state_config(fab_constant.FAB_WS_PRIVATE_LINKS_ENABLED, "true")
