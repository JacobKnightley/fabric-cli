# Endpoints
API_ENDPOINT_FABRIC = "api.fabric.microsoft.com"
API_VERSION_FABRIC = "v1"
API_ENDPOINT_ONELAKE = "onelake.dfs.fabric.microsoft.com"
API_ENDPOINT_AZURE = "management.azure.com"
API_USER_AGENT = "ms-fabric-cli"
API_USER_AGENT_TEST = "ms-fabric-cli-test"
WEB_URI = "https://app.powerbi.com/groups"

# Scopes
SCOPE_FABRIC_DEFAULT = ["https://analysis.windows.net/powerbi/api/.default"]
SCOPE_ONELAKE_DEFAULT = ["https://storage.azure.com/.default"]
SCOPE_AZURE_DEFAULT = ["https://management.azure.com/.default"]

# Auth
AUTH_DEFAULT_AUTHORITY = "https://login.microsoftonline.com/common"
AUTH_DEFAULT_CLIENT_ID = "1950a258-227b-4e31-a9cf-717495945fc2"
AUTH_TENANT_AUTHORITY = "https://login.microsoftonline.com/"

# Env variables, always FAB_
FAB_TOKEN = "fab_token"
FAB_TOKEN_ONELAKE = "fab_token_onelake"
FAB_TOKEN_AZURE = "fab_token_azure"
FAB_REFRESH_TOKEN = "fab_refresh_token"
FAB_SPN_CLIENT_ID = "fab_spn_client_id"
FAB_SPN_CLIENT_SECRET = "fab_spn_client_secret"
FAB_TENANT_ID = "fab_tenant_id"
FAB_AUTHORITY = "fab_authority"
FAB_AUTH_MODE = "fab_auth_mode"
FAB_CACHE_ENABLED = "fab_cache_enabled"

AUTH_KEYS = {
    FAB_TOKEN: [],
    FAB_TOKEN_ONELAKE: [],
    FAB_TOKEN_AZURE: [],
    FAB_REFRESH_TOKEN: [],
    FAB_SPN_CLIENT_ID: [],
    FAB_SPN_CLIENT_SECRET: [],
    FAB_TENANT_ID: [],
    FAB_AUTHORITY: [],
    FAB_AUTH_MODE: ["user", "service_principal"],
}

# Other constants
FAB_DEFAULT_EXPERIENCE = "data-engineering"
FAB_DEFAULT_CAPACITY_ID = "fab_default_capacity_id"
FAB_MODE_INTERACTIVE = "interactive"
FAB_MODE_COMMANDLINE = "command_line"

# Settings that can be set with config set
FAB_MODE = "fab_mode"
FAB_DEFAULT_CAPACITY = "fab_default_capacity"
# FAB_OUTPUT = "fab_output"
FAB_DEFINITION_LABELS = "fab_definition_labels"
FAB_DEBUG = "fab_debug"
FAB_SHOW_ALL = "fab_show_all"
FAB_COMMAND_SUPPORT = "fab_command_support"

# Azure settings for the tenant
FAB_AZ_SUBSCRIPTION_ID = "fab_az_subscription_id"
FAB_AZ_RESOURCE_GROUP = "fab_az_resource_group"
FAB_AZ_DEFAULT_LOCATION = "fab_az_default_location"
FAB_AZ_DEFAULT_ADMIN = "fab_az_default_admin"

# Azure settings for the tenant
FAB_AZ_SUBSCRIPTION_ID = "fab_az_subscription_id"
FAB_AZ_RESOURCE_GROUP = "fab_az_resource_group"
FAB_AZ_DEFAULT_LOCATION = "fab_az_default_location"
FAB_AZ_DEFAULT_ADMIN = "fab_az_default_admin"

CONFIG_KEYS = {
    FAB_MODE: [FAB_MODE_INTERACTIVE, FAB_MODE_COMMANDLINE],
    FAB_DEFAULT_CAPACITY: [],
    # FAB_OUTPUT: ["json", "markdown", "plain"],
    FAB_DEFINITION_LABELS: [],
    FAB_DEBUG: ["0", "1"],
    FAB_SHOW_ALL: ["0", "1"],
    FAB_COMMAND_SUPPORT: [],
    FAB_AZ_SUBSCRIPTION_ID: [],
    FAB_AZ_RESOURCE_GROUP: [],
    FAB_AZ_DEFAULT_LOCATION: [],
    FAB_AZ_DEFAULT_ADMIN: [],
    FAB_CACHE_ENABLED: ["0", "1"],
    # Add more keys and their respective allowed values as needed
}

# Command descriptions
COMMAND_AUTH_DESCRIPTION = "Authenticate fab with Fabric."
COMMAND_FS_DESCRIPTION = "Workspace, item and file system operations."
COMMAND_JOBS_DESCRIPTION = "Manage tasks and jobs."
COMMAND_TABLES_DESCRIPTION = "Manage tables."
COMMAND_SHORTCUTS_DESCRIPTION = "Manage shorcuts."
COMMAND_ACLS_DESCRIPTION = "Manage permissions [admin]."
COMMAND_CONFIG_DESCRIPTION = "Manage configuration settings."
COMMAND_API_DESCRIPTION = "Make an authenticated API request."
COMMAND_EXTENSIONS_DESCRIPTION = "Manage extensions."
COMMAND_LABELS_DESCRIPTION = "Manage sensitivity labels [admin]."
COMMAND_CAPACITIES_DESCRIPTION = "(tenant) Manage capacities [admin]."
COMMAND_CONNECTIONS_DESCRIPTION = "(tenant) Manage connections."
COMMAND_DOMAINS_DESCRIPTION = "(tenant) Manage domains [admin]."
COMMAND_EXTERNAL_DATA_SHARES_DESCRIPTION = (
    "(tenant) Manage external data shares [admin]."
)
COMMAND_GATEWAYS_DESCRIPTION = "(tenant) Manage gateways."
COMMAND_FOLDERS_DESCRIPTION = "(workspace) Manage folders."
COMMAND_MANAGED_IDENTITIES_DESCRIPTION = "(workspace) Manage managed identities."
COMMAND_MANAGED_PRIVATE_ENDPOINTS_DESCRIPTION = (
    "(workspace) Manage managed private endpoints."
)
COMMAND_SPARK_POOLS_DESCRIPTION = "(workspace) Manage Apache Spark pools."
COMMAND_VARIABLES_DESCRIPTION = "(workspace) Manage variables."
COMMAND_DESCRIBE_DESCRIPTION = "Show commands supported by each Fabric element or path."

# Info
INFO_EXISTS_TRUE = "true"
INFO_EXISTS_FALSE = "false"
INFO_CP_COMPLETED = "Copy completed"
INFO_MKDIR_CREATING_WORKSPACE = "Creating a new workspace..."
INFO_FEATURE_NOT_SUPPORTED = "Feature is not supported yet"

# Warnings
WARNING_INVALID_ELEMENT_TYPE = "Invalid element type"
WARNING_INVALID_WORKSPACE_NAME = "Invalid workspace name"
WARNING_INVALID_WORKSPACE_TYPE = "Invalid workspace type"
WARNING_INVALID_ITEM_NAME = "Invalid item name"
WARNING_INVALID_ITEM_TYPE = "Invalid item type"

# WARNING_OPERATION_CANCELLED = "Resource deletion cancelled"
WARNING_NOT_SUPPORTED_ITEM = "Not supported in this item type"
WARNING_DIFFERENT_ITEM_TYPES = "Different item types, review"
WARNING_INVALID_PATHS = "Invalid, review from and to paths"
WARNING_INVALID_SPECIAL_CHARACTERS = (
    "Special caracters not supported for this item type"
)

WARNING_INVALID_LS_ONELAKE = "No more subdirectories supported for this item"
WARNING_MKDIR_INVALID_ONELAKE = "Only supported within Lakehouse/Files/"
WARNING_OPERATION_NO_RESULT = "Long Running Operation returned no result"

WARNING_FABRIC_ADMIN_ROLE = "Requires Fabric admin role"
WARNING_UNSUPPORTED_COMMAND = "Unsupported command"


# Error codes
ERROR_NOT_FOUND = "NotFound"
ERROR_UNAUTHORIZED = "Unauthorized"
ERROR_FORBIDDEN = "Forbidden"
ERROR_NOT_RUNNABLE = "NotRunnable"
ERROR_INVALID_PATH = "InvalidPath"
ERROR_OPERATION_FAILED = "LongRunningOperationFailed"
ERROR_OPERATION_CANCELLED = "LongRunningOperationCancelled"
ERROR_INVALID_JSON = "InvalidJson"
ERROR_AUTHENTICATION_FAILED = "AuthenticationFailed"
ERROR_INVALID_OPERATION = "InvalidOperation"
ERROR_NOT_SUPPORTED = "NotSupported"
ERROR_INVALID_INPUT = "InvalidInput"
ERROR_ALREADY_EXISTS = "AlreadyExists"
ERROR_MAX_RETRIES_EXCEEDED = "MaxRetriesExceeded"

# Contextual commands
OS_COMMANDS = {
    "rm": {"windows": "del", "unix": "rm"},
    "ls": {"windows": "dir", "unix": "ls"},
    "mv": {"windows": "move", "unix": "mv"},
    "cp": {"windows": "copy", "unix": "cp"},
    "ln": {
        "windows": "mklink",  # 'mklink' is used for symbolic links in Windows
        "unix": "ln",
    },
    "clear": {
        "windows": "cls",
        "unix": "clear",
    },
}

# DEBUG
DEBUG = False
