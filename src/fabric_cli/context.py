import json, os, tempfile


from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils.fab_auth import FabAuth
from fabric_cli.utils.fab_custom_exception import CustomError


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
        # Temp files tmp*
        self.config_file = tempfile.NamedTemporaryFile(delete=False)

        # Close the file after creation, so it can be opened again
        self.config_file.close()

        # Load the context from the file
        self.load_context()

    def __del__(self):
        # self.config_file.close()

        # Close the file if it's still open
        try:
            self.config_file.close()
        except AttributeError:
            # If the file is already closed
            pass

        # Close and delete the temp file when the object is destroyed
        if os.path.exists(self.config_file.name):
            os.remove(self.config_file.name)

    def load_context(self):
        if (
            os.path.exists(self.config_file.name)
            and os.stat(self.config_file.name).st_size != 0
        ):
            with open(self.config_file.name, "r") as file:
                self.context = json.load(file)
        else:
            if FabAuth().get_tenant_id():
                self.context = {}
                self.set_tenant(FabAuth().get_tenant_id())
            else:
                raise CustomError("Tenant not found. Please login.")

    def save_context(self):
        with open(self.config_file.name, "w") as file:
            json.dump(self.context, file, indent=4)

    def clear_context(self):
        self.context = {}
        # self.save_context()

    def print_context(self):
        ui.print_grey(json.dumps(self.context, indent=4).lower())

    def get_context_type(self):
        if HierarchyLevel.ITEM.name in self.context:
            return HierarchyLevel.ITEM
        elif HierarchyLevel.WORKSPACE.name in self.context:
            return HierarchyLevel.WORKSPACE
        elif HierarchyLevel.TENANT.name in self.context:
            return HierarchyLevel.TENANT

    ## Tenant

    def set_tenant(self, tenant_id):
        self.context[HierarchyLevel.TENANT.name] = {"id": tenant_id}
        # Clear workspace and item when setting a new tenant
        self.context.pop(HierarchyLevel.WORKSPACE.name, None)
        self.context.pop(HierarchyLevel.ITEM.name, None)
        self.save_context()

    def get_tenant(self):
        return self.context.get(
            HierarchyLevel.TENANT.name, {"id": FabAuth().get_tenant_id()}
        )

    def get_tenant_id(self):
        return self.get_tenant().get("id", None)

    def clear_tenant(self):
        self.context.pop(HierarchyLevel.TENANT.name, None)
        self.save_context()

    ## Workspace

    def set_workspace(self, workspace_id, workspace_name):
        self.context[HierarchyLevel.WORKSPACE.name] = {
            "id": workspace_id,
            "name": workspace_name,
        }
        # Clear item when setting a new workspace
        self.context.pop(HierarchyLevel.ITEM.name, None)
        self.save_context()

    def get_workspace(self):
        return self.context.get(HierarchyLevel.WORKSPACE.name, {})

    def get_workspace_id(self):
        return self.get_workspace().get("id", "")

    def clear_workspace(self):
        self.context.pop(HierarchyLevel.WORKSPACE.name, None)
        self.save_context()

    ## Item

    def set_item(
        self,
        item_parent_id,
        item_parent_name,
        item_parent_type,
        item_id,
        item_type,
        item_name,
        item_path,
        item_properties={},
    ):
        self.context[HierarchyLevel.ITEM.name] = {
            "parent_id": item_parent_id,
            "parent_name": item_parent_name,
            "parent_type": item_parent_type,
            "id": item_id,
            "type": item_type,
            "name": item_name,
            "path": item_path,
            "properties": item_properties,
        }
        self.save_context()

    def get_item(self):
        return self.context.get(HierarchyLevel.ITEM.name, {})

    def get_item_id(self):
        return self.get_item().get("id", "")

    def get_item_name(self):
        return self.get_item().get("name", "")

    def get_item_parent_name(self):
        return self.get_item().get("parent_name", "")

    def get_item_type(self):
        if self.is_item_set():
            return ItemType(self.get_item().get("type", ""))
        else:
            return None

    def get_item_path(self):
        return self.context.get(HierarchyLevel.ITEM.name, {}).get("path", "")

    def clear_item(self):
        self.context.pop(HierarchyLevel.ITEM.name, None)
        self.save_context()

    # A context is runnable if it has an item and the item has the Job capability
    def is_item_type_runnable(self):
        return (
            self.is_item_set()
            and self.get_item_type().name in self.get_runnable_item_types()
        )

    def get_item_type_capabilities(self, item_type):
        _capabilities = []
        for capability, item_types in item_capabilities.items():
            if item_type in item_types:
                _capabilities.append(capability)
        return _capabilities

    def get_runnable_item_types(self):
        return [c.name for c in item_capabilities.get(ItemCapability.JOB)]

    def is_item_set(self):
        return HierarchyLevel.ITEM.name in self.context

    def is_workspace_set(self):
        return HierarchyLevel.WORKSPACE.name in self.context

    def is_tenant_set(self):
        return HierarchyLevel.TENANT.name in self.context


from enum import Enum, Flag, auto


class PathType(Enum):
    ABSOLUTE = "absolute"
    RELATIVE = "relative"


class HierarchyLevel(Enum):
    # @staticmethod
    def _generate_next_value_(name, start, count, last_values):
        return name

    TENANT = auto()
    WORKSPACE = auto()
    ITEM = auto()


class ItemType(Flag):
    # Only use the integer flag for bitwise operations
    DASHBOARD = auto()
    DATA_PIPELINE = auto()
    DATAMART = auto()
    ENVIRONMENT = auto()
    EVENTHOUSE = auto()
    EVENTSTREAM = auto()
    KQL_DASHBOARD = auto()
    KQL_DATABASE = auto()
    KQL_QUERYSET = auto()
    LAKEHOUSE = auto()
    ML_EXPERIMENT = auto()
    ML_MODEL = auto()
    MIRRORED_WAREHOUSE = auto()
    NOTEBOOK = auto()
    PAGINATED_REPORT = auto()
    REPORT = auto()
    SQL_ENDPOINT = auto()
    SEMANTIC_MODEL = auto()
    SPARK_JOB_DEFINITION = auto()
    WAREHOUSE = auto()


class ItemCapability(Flag):
    JOB = auto()
    SHORTCUT = auto()
    ACL = auto()
    TABLE = auto()


item_capabilities = {
    ItemCapability.JOB: ItemType.SPARK_JOB_DEFINITION
    | ItemType.NOTEBOOK
    | ItemType.DATA_PIPELINE
    | ItemType.LAKEHOUSE,
    ItemCapability.SHORTCUT: ItemType.LAKEHOUSE,
    ItemCapability.ACL: ItemType.LAKEHOUSE,
    ItemCapability.TABLE: ItemType.LAKEHOUSE,
}
