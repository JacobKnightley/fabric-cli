# Environment Variables and Settings

### Environment Variables

The CLI supports multiple authentication modes through environment variables. When environment variables are properly configured, authentication happens using these environment variables without requiring an explicit login. It is important to choose one authentication mode at a time and to provide all required variables for that mode.

* **Authentication Tokens**

  | Environment Variable | Description |
  |-------------------|-------------|
  | `FAB_TOKEN` | Authentication token for Fabric |
  | `FAB_TOKEN_ONELAKE` | Authentication token for OneLake |
  | `FAB_TOKEN_AZURE` | Authentication token for Azure |
  | `FAB_TENANT_ID` | Tenant ID |

  > **Note**: You must refresh these tokens before they expire, as the CLI does not automatically refresh them.

* **Service Principal with Secret**

  | Environment Variable | Description |
  |-------------------|-------------|
  | `FAB_SPN_CLIENT_ID` | Service principal client ID |
  | `FAB_SPN_CLIENT_SECRET` | Service principal client secret |
  | `FAB_TENANT_ID` | Tenant ID |

* **Service Principal with Certificate**

  | Environment Variable | Description |
  |-------------------|-------------|
  | `FAB_SPN_CLIENT_ID` | Service principal client ID |
  | `FAB_SPN_CERT_PATH` | Certificate path |
  | `FAB_SPN_CERT_PASSWORD` | Certificate password (optional) |
  | `FAB_TENANT_ID` | Tenant ID |

* **Service Principal with Federated Token**

  | Environment Variable | Description |
  |-------------------|-------------|
  | `FAB_SPN_CLIENT_ID` | Service principal client ID |
  | `FAB_SPN_FEDERATED_TOKEN` | Federated token |
  | `FAB_TENANT_ID` | Tenant ID |

* **Managed Identity**

  | Environment Variable | Description |
  |-------------------|-------------|
  | `FAB_MANAGED_IDENTITY` | Enable Managed Identity auth (values: `true`, `1`) |
  | `FAB_SPN_CLIENT_ID` | Service principal client ID (optional, for User Assigned) |


### Settings

Current respected settings:

| Name                           | Description                                                                                 | Type       | Default |
|--------------------------------|-------------------------------------------------------------------------------------------- |------------|---------|
| `cache_enabled`                | Toggles caching of CLI HTTP responses                           | `BOOLEAN`  | `true`  |
| `debug_enabled`                | Toggles additional diagnostic logs for troubleshooting                                   | `BOOLEAN`  | `false` |
| `encryption_fallback_enabled`  | Permits storing tokens in plain text if secure encryption is unavailable                  | `BOOLEAN`  | `false` |
| `job_cancel_ontimeout`         | Cancels job runs that exceed the timeout period                                  | `BOOLEAN`  | `true`  |
| `local_definition_labels`      | Indicates the local JSON file path for label definitions mapping                 | `VARCHAR`  |         |
| `mode`                         | Determines the CLI mode (`interactive` or `command_line`)              | `VARCHAR`  | `command_line` |
| `output_item_sort_criteria`    | Defines items output order (`byname` or `bytype`)               | `VARCHAR`  | `byname`|
| `show_hidden`                  | Displays all Fabric elements                                                               | `BOOLEAN`  | `false` |
| `default_az_admin`             | Defines the default Fabric administrator email for capacities  | `VARCHAR`  |         |
| `default_az_location`          | Defines the default Azure location for capacities            | `VARCHAR`  |         |
| `default_az_resource_group`    | Defines the default Azure resource group for capacities        | `VARCHAR`  |         |
| `default_az_subscription_id`   | Defines the default Azure subscription for capacities          | `VARCHAR`  |         |
| `default_capacity`             | Defines the default Fabric capacity for `mkdir`        | `VARCHAR`  |         |
| `default_open_experience`      | Defines the default Fabric portal user experience (`fabric` or `powerbi`)                 | `VARCHAR`  | `fabric` |

### File Storage

The Fabric CLI maintains several files in the user's home directory under `.config/fab/`:

| File                | Description                                                                                                               |
|---------------------|---------------------------------------------------------------------------------------------------------------------------|
| `cache.bin`         | Stores sensitive authentication data and is encrypted by default on supported platforms (Windows, MacOS, and Linux)     |
| `config.json`       | Contains non-sensitive CLI configuration settings and preferences.                                                        |
| `auth.json`         | Maintains CLI authentication non-sensitive information                                                                  |

### Caching

The Fabric CLI provides two types of caching for better experience and security:

* **Token caching**: Tokens are managed via Microsoft Authentication Library (MSAL) extensions. By default the tokens are securely encrypted and stored as in the user's home directory under `.config/fab/cache.bin` file. The platforms that support encryption are: Windows, MacOS and Linux. Maintain caution when handling or sharing this file, especially on systems without encryption support.

* **HTTP response caching**: Certain endpoints are cached by default to diminish network traffic and improve overall responsiveness.

   You can disable this feature by running (the default value is `true`):

   ```bash
   $ fab config set cache_enabled false
    ```

   To clear cached HTTP responses, run:

   ```bash
   $ fab config clear-cache
   ```
