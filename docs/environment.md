# environment variables and settings

### Environment variables

`FAB_TOKEN`, `FAB_TOKEN_ONELAKE`, `FAB_TOKEN_AZURE`, `FAB_TENANT_ID`: authentication tokens and tenant ID for API requests. Setting this avoids being prompted to authenticate and takes precedence over previously stored credentials.

`FAB_SPN_CLIENT_ID`, `FAB_SPN_CLIENT_SECRET`, `FAB_TENANT_ID`: service principal client ID, client secret and tenant ID for Fabric API requests. Setting this avoids being prompted to authenticate and takes precedence over previously stored credentials.

`FAB_SPN_CLIENT_ID`, `FAB_SPN_CERT_PATH`, `FAB_SPN_CERT_PASSWORD` (optional), `FAB_TENANT_ID`: service principal client ID, certificate path, certificate password (optional) and tenant ID for Fabric API requests. Setting this avoids being prompted to authenticate and takes precedence over previously stored credentials.

`FAB_MANAGED_IDENTITY` (values: `true`, `1`), (optional) `FAB_SPN_CLIENT_ID`: Enable Managed Identity authentication, optionally passing the service principal client ID for User Assigned Managed Identity. If not set, defaults to System Assigned. Setting this avoids being prompted to authenticate and takes precedence over previously stored credentials.


### Settings

Current respected settings:

| Name                           | Description                                     | Type       | Default |
|--------------------------------|-------------------------------------------------|------------|---------|
| `cache_enabled`                | Enable CLI cache                                | `BOOLEAN`  | `true`  |
| `debug_enabled`                | Enable CLI debug                                | `BOOLEAN`  | `false` |
| `encryption_fallback_enabled`  | Enable fallback to plain text tokens storage    | `BOOLEAN`  | `false` |
| `job_cancel_ontimeout`         | Cancel job runs on timeout                      | `BOOLEAN`  | `true`  |
| `local_definition_labels`      | Local JSON path for label definition            | `VARCHAR`  |         |
| `mode`                         | CLI mode (`interactive` or `command_line`)      | `VARCHAR`  | `command_line` |
| `output_item_sort_criteria`    | Output items in certain order (`byname` or `bytype`)                    | `VARCHAR`  | `byname`|
| `show_hidden`                  | Show all Fabric elements                        | `BOOLEAN`  | `false` |
| `default_az_admin`             | Fabric admin email for capacities               | `VARCHAR`  |         |
| `default_az_location`          | Azure location for capacities                   | `VARCHAR`  |         |
| `default_az_resource_group`    | Azure resource group for capacities             | `VARCHAR`  |         |
| `default_az_subscription_id`   | Azure subscription for capacities               | `VARCHAR`  |         |
| `default_capacity`             | Default Fabric capacity (used in `mkdir`)       | `VARCHAR`  |         |
| `default_open_experience`      | UX experience (`fabric` or `powerbi`)           | `VARCHAR`  | `fabric` |
