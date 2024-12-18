import argparse
import os
import pytest
import requests
import vcr  # type: ignore
from unittest.mock import patch


from fabric_cli.core import fab_constant
import fabric_cli.core.fab_state_config as state_config
import fabric_cli.fs.fab_fs_mkdir as fab_fs_mkdir
import fabric_cli.fs.fab_fs_rm as fab_fs_rm
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_auth import FabAuth
from tests.test_commands.data.static_test_data import get_static_data
from tests.test_commands.processors import (
    generate_random_string,
    replace_names_in_request,
    replace_names_in_response,
)


FILTER_HEADERS = [
    "authorization",
    "client-request-id",
    "retry-after",
    "x-ms-client-request-id",
    "x-ms-correlation-request-id",
    "x-ms-ratelimit-remaining-subscription-reads",
    "x-ms-request-id",
    "x-ms-routing-request-id",
    "x-ms-gateway-service-instanceid",
    "x-ms-ratelimit-remaining-tenant-reads",
    "x-ms-served-by",
    "x-ms-authorization-auxiliary",
]


def pytest_addoption(parser):
    parser.addoption(
        "--playback",
        action="store_true",
        default=False,
        help="Run tests in playback mode (no re-recording of cassettes).",
    )


@pytest.fixture(scope="session")
def vcr_mode(request):
    return "none" if request.config.getoption("--playback") else "all"


@pytest.fixture(scope="class")
def vcr_instance(vcr_mode, request):
    """
    A pytest fixture to create a VCR instance.
    Automatically places cassettes in a directory named after the parent folder of the test file.
    """
    # Determine the test file's parent folder name
    test_file = request.fspath
    parent_folder = os.path.basename(os.path.dirname(test_file))

    # Construct the cassette library directory path
    test_file_name = os.path.splitext(os.path.basename(test_file))[0]
    cassette_library_dir = os.path.join(
        os.path.dirname(__file__), "recordings", parent_folder, test_file_name
    )

    # Ensure the directory exists
    os.makedirs(cassette_library_dir, exist_ok=True)

    # Create and return the VCR instance
    vcr_instance = vcr.VCR(
        cassette_library_dir=cassette_library_dir,
        record_mode=vcr_mode,  # vcr_mode,
        filter_headers=FILTER_HEADERS,
        before_record_request=replace_names_in_request,
        before_record_response=replace_names_in_response,
        path_transformer=vcr.VCR.ensure_suffix(".yaml"),
        match_on=["method", "uri"],
    )
    return vcr_instance


@pytest.fixture(autouse=True)
def vcr_cassette(vcr_instance, cassette_name):
    cassette_name = f"{cassette_name}.yaml"
    delete_cassette_if_record_mode_all(vcr_instance, cassette_name)

    with vcr_instance.use_cassette(cassette_name):
        yield


@pytest.fixture()
def cassette_name(request):
    """Fixture to provide the current test's cassette name."""
    cassette_name = request.node.name
    return cassette_name


@pytest.fixture(autouse=True)
def set_test_user_agent(monkeypatch):
    original_request = requests.Session.request

    def patched_request(self, method, url, *args, **kwargs):
        headers = kwargs.get("headers", {})
        headers["User-Agent"] = fab_constant.API_USER_AGENT_TEST
        kwargs["headers"] = headers

        # Call the original request method with updated headers
        return original_request(self, method, url, *args, **kwargs)

    # Monkeypatch the Session.request method
    monkeypatch.setattr(requests.Session, "request", patched_request)


#################### Setup and Teardown Fixtures ####################


@pytest.fixture(scope="class")
def workspace(vcr_instance):
    state_config.set_config(fab_constant.FAB_CACHE_ENABLED, "false")
    cassette_name = "class_setup.yaml"
    delete_cassette_if_record_mode_all(vcr_instance, cassette_name)

    with vcr_instance.use_cassette(cassette_name):
        workspace_path = (
            f"{generate_random_string(vcr_instance, cassette_name)}.Workspace"
        )

        mkdir(workspace_path)
        yield workspace_path
        rm(workspace_path)


@pytest.fixture()
def lakehouse(vcr_instance, cassette_name, workspace):
    state_config.set_config(fab_constant.FAB_CACHE_ENABLED, "false")
    # For function-level fixtures, use the test's specific recording file
    lakehouse_name = f"{generate_random_string(vcr_instance, cassette_name)}.Lakehouse"
    lakehouse_path = os.path.join(workspace, lakehouse_name)

    mkdir(lakehouse_path)
    yield lakehouse_path
    rm(lakehouse_path)


@pytest.fixture()
def sparkpool(vcr_instance, cassette_name, workspace):
    state_config.set_config(fab_constant.FAB_CACHE_ENABLED, "false")
    # For function-level fixtures, use the test's specific recording file
    sparkpool_name = (
        f".sparkpools/{generate_random_string(vcr_instance, cassette_name)}.SparkPool"
    )
    sparkpool_path = os.path.join(workspace, sparkpool_name)

    mkdir(sparkpool_path)
    yield sparkpool_path
    rm(sparkpool_path)


def mkdir(element_full_path):
    state_config.set_config(fab_constant.FAB_CACHE_ENABLED, "false")
    args = argparse.Namespace(
        command="mkdir",
        command_path="mkdir",
        path=element_full_path,
        params=f"capacityName={get_static_data().capacity.name}",
    )

    context = handle_context.get_command_context(args.path, False)
    fab_fs_mkdir.exec_command(args, context)


def rm(element_full_path):
    state_config.set_config(fab_constant.FAB_CACHE_ENABLED, "false")
    args = argparse.Namespace(
        command="rm", command_path="rm", path=element_full_path, force=True
    )

    context = handle_context.get_command_context(args.path, False)
    fab_fs_rm.exec_command(args, context)


def delete_cassette_if_record_mode_all(vcr_instance, cassette_name):
    """
    Deletes the cassette file if `record_mode` is set to 'all'.

    :param vcr_instance: The VCR instance being used.
    :param cassette_name: The name of the cassette file.
    """
    if vcr_instance.record_mode == "all":
        cassette_path = os.path.join(vcr_instance.cassette_library_dir, cassette_name)
        if os.path.exists(cassette_path):
            os.remove(cassette_path)


# region mock fixtures
@pytest.fixture(autouse=True)
def disable_cache(monkeypatch):
    state_config.set_config(fab_constant.FAB_CACHE_ENABLED, "false")


@pytest.fixture(autouse=True)
def disable_debug(monkeypatch):
    state_config.set_config(fab_constant.FAB_DEBUG_ENABLED, "false")


@pytest.fixture
def mock_questionary_print():
    with patch("questionary.print") as mock:
        yield mock


@pytest.fixture
def mock_questionary_confirm():
    with patch("questionary.confirm") as mock:
        yield mock


@pytest.fixture
def mock_print_done():
    with patch("fabric_cli.utils.fab_ui.print_done") as mock:
        yield mock


@pytest.fixture
def mock_fab_logger_log_error():
    with patch("fabric_cli.core.fab_logger.log_error") as mock:
        yield mock


@pytest.fixture(scope="class", autouse=True)
def mock_get_access_token(vcr_mode):
    if vcr_mode == "none":
        fab_auth_instance = FabAuth()  # Singleton
        with patch.object(
            fab_auth_instance, "get_access_token", return_value="mocked_access_token"
        ) as mock:
            yield mock
    else:
        yield


# endregion
