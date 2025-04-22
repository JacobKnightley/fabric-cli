Fabric CLI, or `fab`, is a command-line interface to Microsoft Fabric for use in your terminal or your scripts.

- [Available commands](./cheatsheet.md)
- [Usage examples](./examples.md)
- [Flags](./flags.md)
- [Exit codes](./exit-codes.md)
- [Environment variables and settings](./environment.md)

Check the [release notes](./release-notes.md) to see the latest updates and changes.

## Installation

#### pip
To install using `pip`, you must have Python version 3.10 or later installed.

```bash
$ pip install ms-fabric-cli
```

## Authentication
Fabric CLI supports interactive, service principal and managed identity [authentication](./examples/auth_examples.md). 

> **Note:** Business-to-business (B2B) authentication is not supported.

To authenticate using user identity, run:

```bash
$ fab auth login
? How would you like to authenticate Fabric CLI? Interactive with a web browser
```

To use service principal authentication with secret, run:

```bash
$ fab auth login [-u <client_id>] [-p <client_secret>] [--tenant <tenant_id>]
```

To use service principal authentication with certificate, run:

```bash
$ fab auth login [-u <client_id>] [--certificate </path/to/certificate.[pem|p12|pfx]>] [--tenant <tenant_id>]
```

To use service principal authentication with certificate and certificate password, run:

```bash
$ fab auth login [-u <client_id>] [--certificate </path/to/certificate.[pem|p12|pfx]>] [-p <certificate_secret>] [--tenant <tenant_id>]
```

To use service principal authentication with federated token, run:

```bash
$ fab auth login [-u <client_id>] [--federated-token <token>] [--tenant <tenant_id>]
```

To use system assigned managed identity authentication, run:

```bash
$ fab auth login --identity
```

To use user assigned managed identity authentication, run:

```bash
$ fab auth login --identity [-u <client_id>]
```


## Running your first command
Once authenticated, if you get `[AuthenticationFailed] Encrypted cache error` (if not skip this), run:

```bash
$ fab config set encryption_fallback_enabled true
```

Run your first command:

```bash
$ fab ls
```

To enter interactive mode, set it as the default mode for the CLI:

```bash
$ fab config set mode interactive
```

Type `fab auth login` again and the same auth method previously used to enter `fab`.

```bash
$ fab auth login
? How would you like to authenticate Fabric CLI? Interactive with a web browser
! Using auth tokens in plain text

Welcome to the Fabric CLI ⚡
Type 'help' for help.

fab:/$ help
```

Run the same commands in interactive mode:

```bash
fab:/$ ls
```

See [Cheatsheet](./cheatsheet.md) and [Usage examples](./examples.md).