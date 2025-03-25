# fabric-cli

[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![license: EULA](https://img.shields.io/badge/License-EULA-green.svg)](LICENSE)

Fabric CLI, or `fab`, is a command-line interface to Microsoft Fabric for use in your terminal or your scripts.

- [Installation options](#installation)
- [Authentication](/docs/index.md#authentication)
- [Running your first command](/docs/index.md#running-your-first-command)
- [Available commands](/docs/cheatsheet.md)
- [Usage examples](/docs/examples.md)
- [Flags](/docs/flags.md)
- [Exit codes](/docs/exit-codes.md)
- [Environment variables and settings](/docs/environment.md)

## Installation

#### pip
To install using `pip`, you must have Python version 3.10 or later installed.

```bash
$ pip install ms-fabric-cli
```

## Getting started

To enter interactive mode, set it as the default mode for the CLI:

```bash
$ fab config set mode interactive
```

To authenticate using user identity, run:

```bash
$ fab auth login
? How would you like to authenticate Fabric CLI? Interactive with a web browser
```

Run your first command:

```bash
$ fab ls
```

See [cheatsheet](./docs/cheatsheet.md) and [usage examples](./docs/examples.md).


## Support

- **Feature Requests:** Submit your ideas and suggestions to the [Fabric Ideas Portal](https://ideas.fabric.microsoft.com/), where you can also vote on ideas from other developers.
- **Bug Reports and Technical Assistance:** Visit the [Fabric Developer Community Forum](https://community.fabric.microsoft.com/t5/Developer/bd-p/Developer). Our team and community experts are ready to assist you.
- **Additional Support:** Contact your account manager or reach out to the [Fabric Support Team](https://support.fabric.microsoft.com/en-us/support/).
