import json
import uuid
from pathlib import Path

from tests.test_commands.data.models import (
    Capacity,
    CredentialDetails,
    Label,
    ServicePrincipal,
    SQLServer,
    User,
    VNet,
)

# Define a static, pre-determined path at the module level
DATA_FILE_PATH = Path(__file__).parent / "static_test_data.json"
_static_data = None
_mock_data = None


class StaticTestData:
    """
    A class that holds test data.
    By default it will load the test data values from environment file.
    If load_static_values is False, mock values are loaded
    """

    def __init__(self, load_static_values: bool = True):
        raw_data = {}
        if load_static_values:
            with DATA_FILE_PATH.open("r", encoding="utf-8") as f:
                raw_data = json.load(f)
        # Initialize model objects
        self._admin = User(raw_data.get("admin", {}))
        self._user = User(
            raw_data.get(
                "user", {"upn": "secondary_test_user", "id": "secondary_test_id"}
            )
        )
        self._service_principal = ServicePrincipal(
            raw_data.get("servicePrincipal", {"id": "sp_mock_id"})
        )
        self._capacity = Capacity(raw_data.get("capacity", {}))
        self._labels = [Label(item) for item in raw_data.get("labels", [])]
        self._azure_subscripton_id = str(
            raw_data.get("azureSubscriptionId", "00000000-0000-0000-0000-000000000000")
        )
        self._azure_resource_group = str(
            raw_data.get("azureResourceGroup", uuid.uuid4())
        )
        self._azure_location = str(raw_data.get("azureLocation", uuid.uuid4()))
        self._sql_server = SQLServer(
            raw_data.get(
                "sqlServer",
                {
                    "server": "mocked_sql_server_server",
                    "database": "mocked_sql_server_database",
                },
            )
        )
        self._vnet = VNet(raw_data.get("vnet", {}))
        self._credential_details = CredentialDetails(
            raw_data.get("credentialDetails", {})
        )

    @property
    def admin(self):
        return self._admin

    @property
    def user(self):
        return self._user

    @property
    def service_principal(self):
        return self._service_principal

    @property
    def capacity(self):
        return self._capacity

    @property
    def labels(self):
        return self._labels

    @property
    def azure_subscription_id(self):
        return self._azure_subscripton_id

    @property
    def azure_resource_group(self):
        return self._azure_resource_group

    @property
    def azure_location(self):
        return self._azure_location

    @property
    def sql_server(self):
        return self._sql_server

    @property
    def vnet(self):
        return self._vnet

    @property
    def credential_details(self):
        return self._credential_details


def get_static_data() -> StaticTestData:
    """
    Returns test data when executing tests in live mode
    """
    global _static_data
    if _static_data is None:
        _static_data = StaticTestData()
    return _static_data


def get_mock_data() -> StaticTestData:
    """
    Returns mock values of test data.
    Used for mocking values when recording tests and for tests assertions when executing tests in playback mode
    """
    global _mock_data
    if _mock_data is None:
        _mock_data = StaticTestData(False)
    return _mock_data
