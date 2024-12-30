import json, os, base64

from fabric_cli.core import fab_constant, fab_logger
from fabric_cli.core.fab_hiearchy import Item
from fabric_cli.core.fab_types import ItemType
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.fs import fab_fs_mkdir as fs_mkdir


def add_type_specific_payload(item: Item, args, payload):
    payload_dict = payload

    match item.get_item_type():
        case ItemType.LAKEHOUSE:
            if args.params.get("enableSchemas", "False").lower() == "true":
                payload_dict["creationPayload"] = {"enableSchemas": True}
                args.params.pop("enableSchemas")
        case ItemType.WAREHOUSE:
            payload_dict["creationPayload"] = {
                "defaultCollation": "Latin1_General_100_BIN2_UTF8"
            }
            if args.params.get("enableCaseInsensitive", "False").lower() == "true":
                payload_dict["creationPayload"] = {
                    "defaultCollation": "Latin1_General_100_CI_AS_KS_WS_SC_UTF8"
                }
            if args.params.get("enableCaseSensitive"):
                args.params.pop("enableCaseSensitive")

        case ItemType.KQL_DATABASE:
            _eventhouse_id = args.params.get("eventhouseId")
            if _eventhouse_id:
                payload_dict["creationPayload"] = {
                    "databaseType": "ReadWrite",
                    "parentEventhouseItemId": _eventhouse_id,
                }
            else:
                fab_logger.log_warning(
                    "Requires an EventHouse. Creating one, eventhouseId param not provided"
                )

                # Create a new Event House first
                _eventhouse = Item(
                    f"{item.get_short_name()}_auto",
                    None,
                    item.get_parent(),
                    "EventHouse",
                )
                _eventhouse_id = fs_mkdir._mkdir_item(_eventhouse, args)

                payload_dict["creationPayload"] = {
                    "databaseType": "ReadWrite",
                    "parentEventhouseItemId": _eventhouse_id,
                }
        case ItemType.MIRRORED_DATABASE:
            _type = "genericmirror"
            payload_folder = "MirroredDatabase.GenericMirror"
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.abspath(os.path.join(current_dir, ".."))

            if args.params.get("mirrorType"):
                _type = args.params.get("mirrorType")
                match _type.lower():
                    case "azuresqldatabase":
                        payload_folder = "MirroredDatabase.AzureSQLDatabase"
                    case "azuresqlmi":
                        payload_folder = "MirroredDatabase.AzureSqlMI"
                    case "snowflake":
                        payload_folder = "MirroredDatabase.Snowflake"
                    case "cosmosdb":
                        payload_folder = "MirroredDatabase.CosmosDb"
                    case "genericmirror":
                        payload_folder = "MirroredDatabase.GenericMirror"

            payload_path = os.path.join(
                project_root,
                "fs",
                "payloads",
                payload_folder,
            )

            payload_dict["definition"] = _create_mirroreddb_payload(
                payload_path, args, _type
            )

    # Add the rest of the params
    if payload_dict.get("creationPayload"):
        payload_dict["creationPayload"].update(args.params)

    return payload_dict


def _create_mirroreddb_payload(directory, args, type):
    parts = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            # Get full path and relative path
            full_path = os.path.join(root, file)
            relative_path = os.path.relpath(full_path, directory)

            # Change payload based on params
            with open(full_path, "rb") as file:
                data = json.load(file)

            if type.lower() != "genericmirror":
                data["properties"]["source"]["typeProperties"]["connection"] = (
                    args.params.get("connectionId")
                )
                data["properties"]["target"]["typeProperties"]["defaultSchema"] = (
                    args.params.get("defaultSchema")
                )

            # Encode the file content to base64
            json_str = json.dumps(data)
            encoded_content = base64.b64encode(json_str.encode("utf-8")).decode("utf-8")

            # Add file data to parts
            parts.append(
                {
                    "path": relative_path.replace(
                        "\\", "/"
                    ),  # Ensure cross-platform path formatting
                    "payload": encoded_content,
                    "payloadType": "InlineBase64",
                }
            )

    # Create the final JSON structure
    payload_structure = {"parts": parts}
    return payload_structure


def get_params_per_item_type(item: Item):
    required_params = None
    optional_params = None

    match item.get_item_type():
        case ItemType.LAKEHOUSE:
            optional_params = ["enableSchemas"]
        case ItemType.WAREHOUSE:
            optional_params = ["enableCaseInsensitive"]
        case ItemType.KQL_DATABASE:
            optional_params = ["eventhouseId"]
        case ItemType.MIRRORED_DATABASE:
            optional_params = ["mirrorType", "connectionId"]

    return required_params, optional_params


def show_params_desc(params, type, required_params=None, optional_params=None):

    if not params:
        required_params_filtered = [p for p in (required_params or []) if p is not None]
        optional_params_filtered = [p for p in (optional_params or []) if p is not None]

        # Construct the parts of the message conditionally
        required_param_list = "\n  ".join(sorted(required_params_filtered))
        optional_param_list = "\n  ".join(sorted(optional_params_filtered))

        if required_params is None and optional_params is None:
            message_parts = [f"No params for '.{type}'."]
        else:
            message_parts = [
                f"Params for '.{type}'. Use key=value separated by commas."
            ]

            if required_param_list:
                message_parts.append(f"\n\nRequired params:\n  {required_param_list}")
            if optional_param_list:
                message_parts.append(f"\n\nOptional params:\n  {optional_param_list}")

        utils_ui.print("".join(message_parts) + "\n")

        return True
    elif params.get("run"):
        return False


def _validate_credential_params(cred_type, provided_cred_params):
    # Documented credential types: https://learn.microsoft.com/en-us/rest/api/fabric/core/connections/create-connection?tabs=HTTP#credentialtype
    ignored_params = []
    params = {}
    match cred_type:
        case "Anonymous" | "WindowsWithoutImpersonation" | "WorkspaceIdentity":
            param_keys = []
        case "Basic" | "Windows":
            param_keys = ["username", "password"]
        case "Key":
            param_keys = ["key"]
        case "OAuth2":
            raise CustomError(
                "OAuth2 credential type is not supported.",
                fab_constant.ERROR_NOT_SUPPORTED,
            )
        case "ServicePrincipal":
            param_keys = [
                "servicePrincipalClientId",
                "servicePrincipalSecret",
                "tenantId",
            ]
        case "SharedAccessSignature":
            param_keys = ["token"]
        case _:
            utils_ui.print_warning(
                f"Unsupported credential type {cred_type}. Skipping validation"
            )

    missing_params = [key for key in param_keys if key not in provided_cred_params]
    if len(missing_params) > 0:
        raise CustomError(
            f"Missing parameters for credential type {cred_type}: {missing_params}",
            fab_constant.ERROR_INVALID_INPUT,
        )

    ignored_params = [key for key in provided_cred_params if key not in param_keys]
    if len(ignored_params) > 0:
        utils_ui.print_warning(
            f"Ignoring unsupported parameters for credential type {cred_type}: {ignored_params}"
        )

    for key in param_keys:
        params[key] = provided_cred_params[key]

    return params


def get_connection_config_from_params(payload, con_type, con_type_def, params):
    connection_request = payload

    # Get and set Privacy Level
    supported_privacy_levels = ["None", "Organizational", "Private", "Public"]
    privacy_level = params.get("privacyLevel", "None")
    if privacy_level not in supported_privacy_levels:
        raise CustomError(
            f"Invalid privacy level. Supported privacy levels are {supported_privacy_levels}",
            fab_constant.ERROR_INVALID_INPUT,
        )
    connection_request["privacyLevel"] = privacy_level

    # Check and build the connection details
    # "connectionDetails": {
    #   "type": "SQL",
    #   "creationMethod": "SQL",
    #   "parameters": [
    #     {
    #       "dataType": "Text",
    #       "name": "server",
    #       "value": "contoso.database.windows.net"
    #     },
    #     {
    #       "dataType": "Text",
    #       "name": "database",
    #       "value": "sales"
    #     }
    #   ]
    # }
    if not params.get("connectionDetails"):
        raise CustomError(
            "Connection details are required", fab_constant.ERROR_INVALID_INPUT
        )
    provided_params = params.get("connectionDetails").get("parameters")
    if not params.get("connectionDetails").get("creationMethod"):
        # We default to pick the first creation method that matches the provided parameters
        creation_method = next(
            (
                item
                for item in con_type_def["creationMethods"]
                if all(
                    k["name"]
                    in params.get("connectionDetails").get("parameters").keys()
                    for k in item["parameters"]
                )
            ),
            None,
        )
    else:
        provided_method = params.get("connectionDetails").get("creationMethod")
        creation_method = next(
            (
                item
                for item in con_type_def["creationMethods"]
                if item["name"].lower() == provided_method.lower()
            ),
            None,
        )

    if creation_method is None:
        supported_creation_methods = [
            m["name"] for m in con_type_def["creationMethods"]
        ]
        raise CustomError(
            f"Invalid creation method. Supported creation methods for {con_type} are {supported_creation_methods}",
            fab_constant.ERROR_INVALID_INPUT,
        )

    parsed_params = []
    for param in creation_method["parameters"]:
        p_name = param["name"]
        if p_name not in provided_params and param["required"]:
            c_method = creation_method["name"]
            raise CustomError(
                f"Missing parameter {p_name} for creation method {c_method}",
                fab_constant.ERROR_INVALID_INPUT,
            )
        if p_name in provided_params:
            parsed_params.append(
                {
                    "dataType": param["dataType"],
                    "name": p_name,
                    "value": provided_params[p_name],
                }
            )
    for param in provided_params:
        if param not in [p["name"] for p in creation_method["parameters"]]:
            c_method = creation_method["name"]
            utils_ui.print_warning(
                f"Parameter {param} is not used by the creation method {c_method} and will be ignored"
            )

    connection_request["connectionDetails"] = {
        "type": con_type,
        "creationMethod": creation_method["name"],
        "parameters": parsed_params,
    }

    # Check that the provided credential type is supported by the connection type
    # Format:
    # "credentialDetails": {
    #   "credentialType": "Basic",
    #   "singleSignOnType": "None",
    #   "connectionEncryption": "NotEncrypted",
    #   "skipTestConnection": false,
    #   "credentials": {
    #     "credentialType": "Basic",
    #     "username": "admin",
    #     "password": "********"
    #   }
    # }
    if not params.get("credentialDetails"):
        raise CustomError(
            "Credential details are required", fab_constant.ERROR_INVALID_INPUT
        )
    provided_cred_type = params.get("credentialDetails").get("type")
    if not provided_cred_type:
        raise CustomError(
            "Credential type is required", fab_constant.ERROR_INVALID_INPUT
        )
    cred_type = next(
        (
            item
            for item in con_type_def["supportedCredentialTypes"]
            if item.lower() == provided_cred_type.lower()
        ),
        None,
    )
    if cred_type is None:
        sup_cred_types = con_type_def["supportedCredentialTypes"]
        raise CustomError(
            f"Invalid credential type. Supoported Credentials for {con_type} are {sup_cred_types}",
            fab_constant.ERROR_INVALID_INPUT,
        )
    provided_cred_params = params.get("credentialDetails", {})
    provided_cred_params.pop("type")
    # Get the single sign on type, use None as default
    singleSignOnType = provided_cred_params.get("singleSignOnType", "None")
    # Remove if present
    if "singleSignOnType" in provided_cred_params:
        provided_cred_params.pop("singleSignOnType")
    # Any as default (first tries Encrypted and fallbacks to NotEncrypted)
    encryption = provided_cred_params.get("connectionEncryption", "Any")
    if "connectionEncryption" in provided_cred_params:
        provided_cred_params.pop("connectionEncryption")
    skipTestConnection = provided_cred_params.get("skipTestConnection", False)
    if "skipTestConnection" in provided_cred_params:
        provided_cred_params.pop("skipTestConnection")

    connection_params = _validate_credential_params(cred_type, provided_cred_params)

    connection_request["credentialDetails"] = {
        "singleSignOnType": singleSignOnType,
        "connectionEncryption": encryption,
        "skipTestConnection": skipTestConnection,
        "credentials": connection_params,
    }
    connection_request["credentialDetails"]["credentials"]["credentialType"] = cred_type

    return connection_request
