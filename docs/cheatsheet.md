# fab

Work seamlessly with Microsoft Fabric from the command line.


### Core commands

- [fab cd](#fab-fs)
- [fab cp (alias: copy)](#fab-fs)
- [fab export](#fab-fs)
- [fab exists](#fab-fs)
- [fab get](#fab-fs)
- [fab import](#fab-fs)
- [fab ls (alias: dir)](#fab-fs)
- [fab ln (alias: mklink)](#fab-fs)
- [fab mkdir](#fab-fs)
- [fab mv (alias: move)](#fab-fs)
- [fab open](#fab-fs)
- [fab pwd](#fab-fs)
- [fab rm (alias: del)](#fab-fs)
- [fab set](#fab-fs)


### Resource commands
- [fab acl [admin]](#fab-acl) 
- [fab label [admin]](#fab-label) 
- [fab job](#fab-job)
- [fab table](#fab-table)


### Additional commands

- [fab api](#fab-api)
- [fab auth](#fab-auth)
- [fab config](#fab-config)
- fab extension


### fab fs
Workspace, item and file system operations.

```bash
$ fab -c "[command] [args]"
```

| Subcommand | Description | Example |
|---------|-------------|---------|
| `cd` | Change to the specified directory | `cd <path>` |
| `cp` (copy) | Copy an item or file | `cp <from_path> <to_path> [-f]` |
| `export` | Export an item | `export <ws_name>.workspace [-o] <local_path> [-f] ` |
| `exists` | Check if a workspace, item, or file exists | `exists <path>` |
| `import` | Import an item (create/modify) | `import <ws_name>.workspace/<item>.notebook [-i] <local_path> [-f]` |
| `ln` (mklink) | Create a shortcut | `ln <path> [--type <type>] [--target <target>] [--json <json>] [-f]` |
| `ls` (dir) | List workspaces, items, and files | `ls <path> [-l]` |
| `mkdir` | Create a new workspace, item, or directory | `mkdir <ws_name>.workspace` |
| `mv` (move) | Move or rename an item or file | `mv <from_path> <to_path> [-f]` |
| `open` | Open a workspace or item in browser | `open <ws_name>.workspace` |
| `pwd` | Print the current working directory | `pwd` |
| `rm` (del) | Delete a workspace, item, or file | `rm <ws_name>.workspace [-f]` |
| `set` | Set a workspace or item property | `set <ws_name>.workspace [-p] <json_path> [-i] <local_path or value> [-f]` |
| `get` | Get a workspace or item property | `get <ws_name>.workspace [-p] <json_path> [-o] <local_path> [-f][-v]` |

Flags:

- `-f` : Force, no confirmation. Use with caution.
- `-i` : Input, specify input file path.
- `-l` : List details.
- `-o` : Output, specify output file path.
- `-p` : JSON path.
- `-r` : Recursive, operate on all files and directories.
- `-v` : Verbose output, all JSON properties.

∟ [All commands](#fab)

### fab acl
 Manage permissions.

```bash
$ fab -c "acl [subcommand] [args]"
```

| Subcommand | Description | Example |
|---------|-------------|---------|
| `ls` (dir) | List ACLs for a workspace, item, or OneLake. | `acl ls <path> [-l]` |
| `rm` (del) | Remove an ACL from a workspace | `acl rm <path> [--identity <identity>] [-f]` |
| `set` | Set access controls on a workspace | `acl set <path> [--identity <identity>] [--role <role>] [-f]` |
| `get` | Get ACL details for workspace, item or file | `acl get <path> [-q <query>] [-o <output_path>]` |

Flags:

- `-f , --force` : [Optional] Force, no confirmation. Use with caution.
- `--identity` : Entra identity.
- `-l` : [Optional] Show detailed output.
- `--role` : ACL role (admin, member, contributor, viewer).
- `-o , --output` : [Optional] Output path for export.
- `-q , --query` : [Optional] JMESPath query to filter.


∟ [All commands](#fab)


### fab job
Manage tasks and jobs.

```bash
$ fab -c "job [subcommand] [args]"
```

| Subcommand | Description | Example |
|---------|-------------|---------|
| `start` | Start an item (async) | `job start <path> [-t] <type> [--json <json>] [-w]` |
| `run` | Run an item (sync) | `job run <path> [-t] <type> [--json <json>]` |
| `run-cancel` | Cancel an item or scheduled run | `job run-cancel <path> [-t] <type> [--id <id>] [--schedule]` |
| `run-list` | Retrieve the status of an item or sheduled job run | `job run-list <path> [-t] <type> [--schedule]` |
| `run-update` | Update a scheduled job | `job run-update <path> [-t] <type> [--id <id>] [--json <json>] [--enabled or --disabled]` |
| `run-sch` | Schedule a job for an item | `job run-update <path> [-t] <type>  [--json <json>] [--enabled]` |
| `run-status` | Get details of an item or sheduled job run |  `job run-status <path> [-t] <type> [--id <id>] [--schedule]` |

Flags:

- `-t` : Job type (Auto, DefaultJob, RunNotebook, Pipeline, TableMaintenance, sparkjob). Default is Auto.
- `--enabled` | `--disabled`: Enable or disable a scheduled job.
- `--id` : Job instance or schedule ID.
- `--json` : JSON payload for a job.
- `--schedule` : Schedule a job.

∟ [All commands](#fab)

### fab label
Manage sensitivity labels.

```bash
$ fab -c "label [subcommand] [args]"
```

| Subcommand | Description | Example |
|---------|-------------|---------|
| `set` |  Set a sensitivity label | `label set <path> [--name <label_name>] [-f]` |
| `rm` (del) | Remove a sensitivity label | `label rm <path>` |

Flags:

- `-f, --force` : [Optional] Force, no confirmation. Use with caution.
- `--name` : Sensitivity label name.

∟ [All commands](#fab)

### fab table
Manage tables.

```bash
$ fab -c "table [subcommand] [args]"
```

| Subcommand | Description | Example |
|---------|-------------|---------|
| `load` | Load data into a table in the lakehouse | `table load <path> [--file <file>] [--extension <ext>] [--mode <mode>] [--format <format>] [--json <json>]` |
| `optimize` | Optimize a Delta table | `table optimize <path> [--vorder] [--zorder <columns>]` |
| `schema` | Display the schema of a Delta table | `table schema <path>` |
| `vacuum` | Vacuum a Delta table by removing old files | `table vacuum <path> [--retain_n_hours <hours>]` |

Flags:

- `--extension` : [Optional] File extension to filter files.
- `--file` : Path to the file or directory to load.
- `--format` : File format (csv, parquet).
- `--json` : [Optional] JSON path for additional format properties.
- `--mode` : Mode to load the data (append, overwrite).
- `--retain_n_hours` : [Optional] Retention period in hours. Optional, default: 168 (7 days).
- `--vorder` :  [Optional] Enable V-Order.
- `--zorder` : [Optional] List of columns to Z-Order by, separated by commas.

∟ [All commands](#fab)

### fab api
Make an authenticated API request.


```bash
$ fab -c "api [subcommand] [args]"
```

| Subcommand | Description | Example |
|---------|-------------|---------|
| `get` | Perform GET request | `api get [--uri <uri>] [--param key=value] [--param key2=value2] [--header key=value] [--header key2=value2] [--show_headers]` |
| `post` | Perform POST request | `api post [--uri <uri>] [--param key=value] [--param key2=value2] [--header key=value] [--header key2=value2] [--json <json>]  [--show_headers]` |
| `put` | Perform PUT request | `api put [--uri <uri>] [--param key=value] [--param key2=value2] [--header key=value] [--header key2=value2] [--json <json>] [--show_headers]` |
| `patch` | Perform PATCH request | `api patch [--uri <uri>] [--param key=value] [--param key2=value2] [--header key=value] [--header key2=value2] [--json <json>] [--show_headers]` |
| `delete` | Perform DELETE request | `api delete [--uri <uri>] [--param key=value] [--param key2=value2] [--header key=value] [--header key2=value2] [--show_headers]` |

Flags:

- `--show_headers`: Include headers in the response.
- `--json`: Request payload (inline JSON or file path).
- `--uri`: API endpoint URI.
- `--param`: Additional URI Query Parameter.
- `--header`: Additional Request Header.

∟ [All commands](#fab)

### fab auth
Authenticate fab with Microsoft Fabric.

```bash
$ fab -c "auth [subcommand] [args]"
```

| Subcommand | Description | Example |
|---------|-------------|---------|
| `login` | Log in to a Fabric account | `auth login` |
| `logout` | Log out of a Fabric account | `auth logout` |
| `status` | Display active account and authentication state. | `auth status` |

The default authentication mode is a web-based browser flow (interactive). After completion, an authentication token will be stored in a plain text file in the package's installation directory. This token can be used for future requests, so it's crucial to set proper permissions on the file to prevent unauthorized access.

Alternatively, fab can use the authentication token found in environment variables. This method is most suitable for "headless" use of fab such as in automation. Set `FAB_TOKEN`, `FAB_TOKEN_ONELAKE` and `FAB_TENANT_ID` environment variables.

To authenticate using a service principal, select the service principal option or run:

`fab auth login [-u <client_id>] [-p <client_secret>] [--tenant <tenant_id>]`

Ensure the following tenant settings are enabled: *"Allow service principals to use Power BI APIs"* and *"Users can access data stored in OneLake with external apps"*. The service principal must also have access to at least one workspace with an assigned role.

∟ [All commands](#fab)

### fab config
Manage configuration settings.

```bash
$ fab -c "config [subcommand] [args]"
```

| Subcommand | Description | Example |
|---------|-------------|---------|
| `clear-cache` | Clear the cli cache | `config clear-cache` |
| `get` | Print the value of a given configuration key | `config get <key>` |
| `ls` (dir) | Print a list of configuration keys and values | `config ls` |
| `set` | Update configuration with a value for the given key | `config set <key> <value>` |

See [environment variables and settings](./environment.md).

∟ [All commands](#fab)
