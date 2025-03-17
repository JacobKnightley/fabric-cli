# fabric-cli

[![fab:build](https://github.com/microsoft/fabric-cli/actions/workflows/fab-build.yml/badge.svg)](https://github.com/microsoft/fabric-cli/actions/workflows/fab-build.yml)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![License: EULA](https://img.shields.io/badge/License-EULA-green.svg)](LICENSE)


Fabric CLI, or `fab`, is a command-line interface to Microsoft Fabric for use in your terminal or your scripts.

- [Available commands](/docs/cheatsheet.md)
- [Usage examples](/docs/examples.md)
- Community extensions

## Installation

#### pip
To install using `pip`, you must have Python version 3.10 or later installed.

```bash
$ pip install dist/fabric_cli-0.1.7-py3-none-any.whl
```

#### pipx
`pipx` installs into an isolated environment. You must have [pipx](https://github.com/pypa/pipx) installed.

```bash
$ pipx install dist/fabric_cli-0.1.7-py3-none-any.whl
```

TODO container.

## Configuration

- Run `fab auth login` to authenticate to Fabric. Alternatively, `fab` will respect the `FAB_TOKEN`, `FAB_TOKEN_ONELAKE` and `FAB_TOKEN_AZURE` [environment variables](/docs/environment.md).
- `fab` supports two different usage modes: **interactive mode** and **command line mode** (default). In command line mode, you can run various commands by using `fab -c "<command>" -c "<command>"`. To enter interactive mode, set `fab -c "config set mode interactive"` and run `fab auth login`.
- To set other setttings, use `fab config set <key> <value>`. Read more about [`fab config`](/docs/cheatsheet.md#fab-config) and [environment variables](/docs/environment.md).

## Authentication

Fabric CLI supports interactive and service principal [authentication](./docs/examples/auth_examples.md). To authenticate using user identity, run:

```bash
$ fab auth login (command line mode) or auth login (interactive mode)
```

To use service principal authentication with secret, run:

```bash
fab auth login [-u <client_id>] [-p <client_secret>] [--tenant <tenant_id>]
```

To use service principal authentication with certificate, run:

```bash
fab auth login [-u <client_id>] [--certificate </path/to/certificate.[pem|p12|pfx]>] [--tenant <tenant_id>]
```

To use service principal authentication with certificate and certificate password, run:

```bash
fab auth login [-u <client_id>] [--certificate </path/to/certificate.[pem|p12|pfx]>] [-p <certificate_secret>] [--tenant <tenant_id>]
```

To use system assigned managed identity authentication, run:

```bash
fab auth login --identity
```

To use user assigned managed identity authentication, run:

```bash
fab auth login --identity [-u <client_id>]
```

## Support

- Ask usage questions and send us feedback in Discussions
- Report bugs or search for existing feature requests in our [issue tracker](https://github.com/microsoft/fabric-cli/issues)
