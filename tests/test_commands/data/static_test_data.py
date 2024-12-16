import json
from pathlib import Path
import uuid

from tests.test_commands.data.models import ServicePrincipal, User, Capacity, Label

# Define a static, pre-determined path at the module level
DATA_FILE_PATH = Path(__file__).parent / "static_test_data.json"
_static_data = None

class StaticTestData:
    def __init__(self):
        with DATA_FILE_PATH.open("r", encoding="utf-8") as f:
            raw_data = json.load(f)
        # Initialize model objects
        self._user = User(raw_data.get("user", {}))
        self._service_principal = ServicePrincipal(raw_data.get("servicePrincipal", {}))
        self._capacity = Capacity(raw_data.get("capacity", {}))
        self._labels = [Label(item) for item in raw_data.get("labels", [])]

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

def get_static_data() -> StaticTestData:
    global _static_data
    if _static_data is None:
        _static_data = StaticTestData()
    return _static_data
