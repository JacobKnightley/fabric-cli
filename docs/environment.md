# environment variables and settings

NOTE: THIS IS WORK IN PROGRESS. DON'T USE IT.

### Environment variables

`FAB_TOKEN`, `FAB_TOKEN_ONELAKE`, `FAB_TENANT_ID` (in order of precedence): authentication tokens and tenant ID for Fabric API requests. Setting this avoids being prompted to authenticate and takes precedence over previously stored credentials.

`FAB_SPN_CLIENT_ID`, `FAB_SPN_CLIENT_SECRET`, `FAB_TENANT_ID`: service principal client ID, client secret and tenant ID for Fabric API requests. Setting this avoids being prompted to authenticate and takes precedence over previously stored credentials.


### Settings

Current respected settings:

`FAB_MODE`: the CLI mode to use by `fab`. Two modes are supported now: `interactive` and `command_line`.

- `interactive`: execute commands interactively.
- `command_line`: run various commands sequentially by `fab -c <command> -c <command>`.

`FAB_DEFAULT_CAPACITY`: set to a valid Fabric capacity name. This is used for mkdir.