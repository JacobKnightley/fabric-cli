<<<<<<< HEAD
# fabric-cli

[![fab:build](https://github.com/microsoft/fabric-cli/actions/workflows/fab-build.yml/badge.svg)](https://github.com/microsoft/fabric-cli/actions/workflows/fab-build.yml) [![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

Fabric CLI, or `fab`, is a command-line interface to Microsoft Fabric for use in your terminal or your scripts.

- [Available commands](/docs/cheatsheet.md)
- [Usage examples](/docs/examples.md)
- Community extensions

## Installation

#### pip
To install using `pip`, you must have Python version 3.10 or later installed.

```bash
$ pip install dist/fabric-cli-0.1.1.tar.gz
```

#### pipx
`pipx` installs into an isolated environment. You must have [pipx](https://github.com/pypa/pipx) installed.

```bash
$ pipx install dist/fabric-cli-0.1.1.tar.gz
```

TODO brew, container, installers.

## Configuration

- Run `fab auth login` to authenticate to Fabric. Alternatively, `fab` will respect the `FAB_TOKEN` and `FAB_TOKEN_ONELAKE` [environment variables](/docs/environment.md).
- `fab` supports two different usage modes: **interactive mode** and **command line mode**. In command line mode, you can run various commands by using `fab -c "<command>" -c "<command>"`. To set the default mode, use `config set fab_mode <interactive|command_line>`. 
- To set other setttings, use `fab config set <key> <value>`. Read more about [`fab config`](/docs/cheatsheet.md#fab-config) and [environment variables](/docs/environment.md).

## Authentication

Fabric CLI supports interactive and service principal authentication. To authenticate using user identity, run:

```bash
$ fab auth login (command line mode) or auth login (interactive mode)
```

To use service principal authentication, run:

```bash
fab auth login [--u <client_id>] [--p <client_secret>]  [--tenant <tenant_id>]
```

## Support

- Ask usage questions and send us feedback in Discussions
- Report bugs or search for existing feature requests in our [issue tracker](https://github.com/microsoft/fabric-cli/issues)
=======
# Project

> This repo has been populated by an initial template to help get you started. Please
> make sure to update the content to build a great experience for community-building.

As the maintainer of this project, please make a few updates:

- Improving this README.MD file to provide a great experience
- Updating SUPPORT.MD with content about this project's support experience
- Understanding the security reporting process in SECURITY.MD
- Remove this section from the README

## Contributing

This project welcomes contributions and suggestions.  Most contributions require you to agree to a
Contributor License Agreement (CLA) declaring that you have the right to, and actually do, grant us
the rights to use your contribution. For details, visit https://cla.opensource.microsoft.com.

When you submit a pull request, a CLA bot will automatically determine whether you need to provide
a CLA and decorate the PR appropriately (e.g., status check, comment). Simply follow the instructions
provided by the bot. You will only need to do this once across all repos using our CLA.

This project has adopted the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
For more information see the [Code of Conduct FAQ](https://opensource.microsoft.com/codeofconduct/faq/) or
contact [opencode@microsoft.com](mailto:opencode@microsoft.com) with any additional questions or comments.

## Trademarks

This project may contain trademarks or logos for projects, products, or services. Authorized use of Microsoft 
trademarks or logos is subject to and must follow 
[Microsoft's Trademark & Brand Guidelines](https://www.microsoft.com/en-us/legal/intellectualproperty/trademarks/usage/general).
Use of Microsoft trademarks or logos in modified versions of this project must not cause confusion or imply Microsoft sponsorship.
Any use of third-party trademarks or logos are subject to those third-party's policies.
>>>>>>> 0177de63bddb50f235b0a913ff803e4f34c816f4
