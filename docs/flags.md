# flags

The table below summarizes Fabric's command line options. To list all comand line options, use the command:

```bash
$ fab -help 
```

For a list of commands available in the CLI, see the [Commands page](cheatsheet.md).


###  Dual-option flags
| Flag               | Description                                           |
|--------------------|-------------------------------------------------------|
| `-A, --audience`    | Audience for `api` token                              |
| `-a, --all`         | Show all in `ls` or `dir`                             |
| `-c, --command`     | fab command                                           |
| `-f, --force`       | Force execution, skip validation                      |
| `-h, --help`        | Show help message                                     |
| `-H, --headers`     | Set HTTP headers for `api` in key=value format        |
| `-i, --input`       | JSON input path or inline                             |
| `-I, --identity`    | Entra identity (UPN or SPN clientId) for `auth`       |
| `-l, --long`        | Display details in `ls` or `dir`                      |
| `-n, --name`        | Specify a name                                        |
| `-o, --output`      | Specify output path                                   |
| `-P, --params`      | Set parameters for `api` in key=value format          |
| `-p, --password`    | Service principal `clientSecret` for `auth`           |
| `-q, --query`       | Filter JSON output with JMESPath                      |
| `-R, --role`        | Access control role for `acl`                         |
| `-t, --tenant`      | Tenant ID for `auth`                                  |
| `-u, --username`    | Service principal `clientId` for `auth`               |
| `-v, --version`     | Show fab version                                      |
| `-X, --method`      | HTTP method for `api` request                         |

###  Long-only flags
| Flag               | Description                                           |
|--------------------|-------------------------------------------------------|
| `--disable`        | Disable the feature for `job`                         |
| `--enable`         | Enable the feature for `job`                          |
| `--extension`      | Specify file extension for `table load`               |
| `--file`           | Specify file path for `table load`                    |
| `--format`         | Specify the format for `table load`                   |
| `--id`             | Specify the ID for `job`                              |
| `--lh_schema`      | Enable schema for `mkdir` lakehouse                   |
| `--mode`           | Specify the operational mode for `table load`         |
| `--retain_n_hours` | Retain specified hours for `table vacuum`             |
| `--schedule`       | Set the job schedule for `job`                        |
| `--show_headers`   | Turn headers on for `api`                             |
| `--target`         | Specify the target for `ln`                           |
| `--type`           | Specify the type  for `ln`                            |
| `--vorder`         | Apply v-order for `table optimize`                    |
| `--ws_capacity`    | Set the workspace capacity for `mkdir`                |
| `--zorder`         | Apply Z-order indexing for `table optimize`           |
