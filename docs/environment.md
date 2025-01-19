# environment variables and settings

### Environment variables

`FAB_TOKEN`, `FAB_TOKEN_ONELAKE`, `FAB_TOKEN_AZURE`, `FAB_TENANT_ID`: authentication tokens and tenant ID for API requests. Setting this avoids being prompted to authenticate and takes precedence over previously stored credentials.

`FAB_SPN_CLIENT_ID`, `FAB_SPN_CLIENT_SECRET`, `FAB_TENANT_ID`: service principal client ID, client secret and tenant ID for Fabric API requests. Setting this avoids being prompted to authenticate and takes precedence over previously stored credentials.


### Settings

Current respected settings:

| Name                           | Description                                     | Type      | Default |
|--------------------------------|-------------------------------------------------|-----------|---------|
| `fab_mode`                     | CLI mode (`interactive` or `command_line`)      | `VARCHAR` | `command_line` |
| `fab_debug_enabled`            | Enable CLI debug                               | `BOOLEAN`  | `false` |
| `fab_cache_enabled`            | Enable CLI cache                              | `BOOLEAN`  | `true`  |
| `fab_show_hidden`              | Show all Fabric elements                      | `BOOLEAN`  | `false` |
| `fab_encryption_fallback_enabled` | Enable fallback to plain text tokens storage | `BOOLEAN`  | `false` |
| `fab_local_definition_labels`  | Local JSON path for label definition          | `VARCHAR`  |         |
| `fab_local_command_yaml`       | Local path to custom fab YAML                 | `VARCHAR`  |         |
| `fab_default_capacity`         | Default Fabric capacity (used in `mkdir`)     | `VARCHAR`  |         |
| `fab_default_az_subscription_id` | Azure subscription for capacities           | `VARCHAR`  |         |
| `fab_default_az_resource_group`  | Azure resource group for capacities         | `VARCHAR`  |         |
| `fab_default_az_location`       | Azure location for capacities                | `VARCHAR`  |         |
| `fab_default_az_admin`          | Fabric admin email for capacities            | `VARCHAR`  |         |
