import os
import tempfile
import pickle

from fabric_cli.core.fab_types import FabricElementType
from fabric_cli.core.fab_hiearchy import FabricElement, Tenant
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils.fab_auth import FabAuth


def singleton(class_):
    instances = {}

    def getinstance(*args, **kwargs):
        if class_ not in instances:
            instances[class_] = class_(*args, **kwargs)
        return instances[class_]

    return getinstance


@singleton
class Context:
    def __init__(self):
        # Create the temp file with delete=False to access it later
        self.config_file = tempfile.NamedTemporaryFile(delete=False)

        # Close the file after creation, so it can be opened again
        self.config_file.close()

        # Initialize the context
        self.context: FabricElement = None

    def __del__(self):
        # Close the file if it's still open
        self.context: FabricElement = None
        self.config_file.close()

        # Close and delete the temp file when the object is destroyed
        if os.path.exists(self.config_file.name):
            os.remove(self.config_file.name)

    def load_context(self) -> None:
        if (
            os.path.exists(self.config_file.name)
            and os.stat(self.config_file.name).st_size != 0
        ):
            with open(self.config_file.name, "rb") as file:
                self.context = pickle.load(file)
        else:
            self.set_context(FabAuth().get_tenant())

    def save_context(self) -> None:
        with open(self.config_file.name, "wb") as file:
            pickle.dump(self.get_context(), file)

    def reset_context(self) -> None:
        self.context = self.get_context().get_tenant()
        self.save_context()

    def print_context(self) -> None:
        utils_ui.print_grey(str(self.get_context()))

    def get_context_type(self) -> FabricElementType:
        return self.get_context().get_type()

    def get_context(self) -> FabricElement:
        if self.context is None:
            self.load_context()
        return self.context

    def set_context(self, context: FabricElement) -> None:
        self.context = context
        self.save_context()

    # Tenant

    def get_tenant(self) -> Tenant:
        return self.get_context().get_tenant()

    def get_tenant_id(self) -> str:
        return self.get_tenant().get_id()
