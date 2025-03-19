# fabric-cli

Fabric CLI, or `fab`, is a command-line interface to Microsoft Fabric for use in your terminal or your scripts.

- [Available commands](/docs/cheatsheet.md)
- [Usage examples](/docs/examples.md)

## Installation

#### pip
To install using `pip`, you must have Python version 3.10 or later installed.

```bash
$ pip install dist/fabric_cli-0.1.8-py3-none-any.whl
```

#### pipx
`pipx` installs into an isolated environment. You must have [pipx](https://github.com/pypa/pipx) installed.

```bash
$ pipx install dist/fabric_cli-0.1.8-py3-none-any.whl
```

## Authentication
Fabric CLI supports interactive, service principal and managed identity [authentication](./docs/examples/auth_examples.md). To authenticate using user identity, run:

```bash
$ fab auth login
? How would you like to authenticate Fabric CLI? Interactive with a web browser
```

To use service principal authentication, run:

```bash
$ fab auth login [-u <client_id>] [-p <client_secret>]  [--tenant <tenant_id>]
```

To use managed identity authentication, run:
```bash
$ fab auth login --identity
```

## Running your first command
Once authenticated, if you get `[AuthenticationFailed] Encrypted cache error` (if not skip this), run:

```bash
$ fab config set encryption_fallback_enabled true
```

Set interactive mode as default mode for CLI:

```bash
$ fab config set mode interactive
```

Type `fab auth login` again and the same auth method previously used to enter fab.

```bash
$ fab auth login
? How would you like to authenticate Fabric CLI? Interactive with a web browser
! Using auth tokens in plain text

Welcome to the Fabric CLI ⚡
Type 'help' for help.

fab:/$
```

Run your first command:

```bash
fab:/$ ls
```

See [cheatsheet](./cheatsheet.md) and [usage examples](./examples/).