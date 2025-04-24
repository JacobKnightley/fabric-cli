# fabric-cli

[![PyPi version](https://badgen.net/pypi/v/ms-fabric-cli/)](https://pypi.org/project/ms-fabric-cli)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![license: EULA](https://img.shields.io/badge/License-EULA-green.svg)](./LICENSE)

Fabric CLI, or `fab`, is a command-line interface to Microsoft Fabric for use in your terminal or your scripts.

- [Documentation](https://aka.ms/fabric-cli)
- [Release notes](https://aka.ms/fabric-cli/release-notes)

## Installation

#### pip
To install using `pip`, you must have Python installed. The supported Python versions are 3.10, 3.11, and 3.12.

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

See [Usage examples](https://aka.ms/fabric-cli).


## Support

- **Feature Requests:** Submit your ideas and suggestions to the [Fabric Ideas Portal](https://ideas.fabric.microsoft.com/), where you can also vote on ideas from other developers.
- **Support:** Contact your account manager or reach out to the [Fabric Support Team](https://support.fabric.microsoft.com/en-us/support/).
