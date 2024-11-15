# flags

The table below summarizes Fabric's command line options. To list all comand line options, use the command:

```bash
$ fab -help 
```

For a list of commands available in the CLI, see the [Commands page](cheatsheet.md).


###  Dual-option flags
| Flag               | Description                                           |
|--------------------|-------------------------------------------------------|
| `-a, --all`         | Show all in `ls` or `dir`                             |
| `-f, --force`       | Force execution, skip validation                      |
| `-F, --field`       | Set a parameter for `api`                             |
| `-h, --help`        | Show help message                                     |
| `-H, --header`      | Set HTTP header for `api`                             |
| `-i, --input`       | JSON input path or inline                             |
| `-I, --identity`    | Entra identity (UPN or SPN clientId) for `auth`       |
| `-l, --long`        | Display details in `ls` or `dir`                      |
| `-n, --name`        | Specify a name                                        |
| `-o, --output`      | Specify output path                                   |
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
| `--audience`       | Audience for `api` token                              |
| `--disable`        | Disable the feature for `job`                         |
| `--enable`         | Enable the feature for `job`                          |
| `--extension`      | Specify file extension                                |
| `--file`           | Specify file path                                     |
| `--format`         | Specify the format                                    |
| `--id`             | Specify the ID for `job`                              |
| `--lh_schema`      | Specify the schema for the data lakehouse             |
| `--mode`           | Specify the operational mode                          |
| `--retain_n_hours` | Retain files for the specified hours                  |
| `--schedule`       | Set the job schedule for `job`                        |
| `--show_headers`   | Turn headers on for `api`                             |
| `--target`         | Specify the target                                    |
| `--type`           | Specify the type                                      |
| `--vorder`         | Apply vertical ordering                               |
| `--ws_capacity`    | Set the workspace capacity                            |
| `--zorder`         | Apply Z-order indexing                                |
