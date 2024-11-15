# fab flags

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
| `-F, --field`       | Set a parameter for `api`                              |
| `-h, --help`        | Show help message                                      |
| `-H, --header`      | Set HTTP header for `api`                              |
| `-i, --input`       | JSON input path or inline                              |
| `-l, --long`        | Display details in `ls` or `dir`                       |
| `-o, --output`      | Specify output path                                   |
| `-p, --password`    | Service principal `clientSecret` for `auth`            |
| `-q, --query`       | Filter JSON output with JMESPath                      |
| `-t, --tenant`      | Tenant ID for `auth`                                  |
| `-u, --username`    | Service principal `clientId` for `auth`                |
| `-X, --method`      | HTTP method for `api` request                         |
| `-v, --version`     | Show fab version                                      |


###  Long-only flags
| Flag               | Description                                           |
|--------------------|-------------------------------------------------------|
| `--identity`       | Entra identity for user (upn) or spn (clientId) for `acl`                                  |
| `--audience`       | Specify the audience                                   |
| `--disabled`       | Disable the feature                                    |
| `--enabled`        | Enable the feature                                     |
| `--header`         | Include headers in the output                          |
| `--id`             | Specify the ID                                         |
| `--identity`       | Specify the identity                                   |
| `--json`           | Set output format to JSON                              |
| `--lh_schema`      | Specify the schema for the data lakehouse             |
| `--param`          | Specify parameters                                    |
| `--role`           | Specify the role                                       |
| `--schedule`       | Set the schedule                                       |
| `--show_headers`   | Display headers in the output                          |
| `--target`         | Specify the target                                     |
| `--type`           | Specify the type                                       |
| `--ws_capacity`    | Set the workspace capacity                             |

--format string                Output format: {json}
