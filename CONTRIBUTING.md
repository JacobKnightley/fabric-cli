# Contributing to Microsoft Fabric CLI

Thank you for your interest in contributing to the Microsoft Fabric CLI! This guide will help you set up your development environment and understand our development workflow.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Development Environment Setup](#development-environment-setup)
- [Project Structure](#project-structure)
- [Core vs Extensions](#core-vs-extensions)
- [Adding Core Commands](#adding-core-commands)
- [Creating Extensions](#creating-extensions)
- [Testing](#testing)
- [Code Standards](#code-standards)
- [Pull Request Process](#pull-request-process)

## Prerequisites

- Python 3.8 or higher
- Git
- Visual Studio Code (recommended)

## Development Environment Setup

```bash
git clone https://github.com/microsoft/fabric-cli.git
cd fabric-cli

# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
.\venv\Scripts\Activate
# Activate virtual environment (macOS/Linux)
source venv/bin/activate

# Install in development mode
pip install -e .

# Verify installation
fab --version
fab --help
```

## Project Structure

```
fabric-cli/
├── src/fabric_cli/
│   ├── commands/              # Core command implementations
│   ├── core/                  # Core functionality
│   ├── extensions/            # Extension modules
│   ├── parsers/               # Command line parsers
│   ├── utils/                 # Shared utilities
│   └── main.py               # Entry point
├── tests/                     # Test suite
└── docs/                      # Documentation
```

## Core vs Extensions

The fabric-cli uses a hybrid architecture:

### Core Commands
Built-in commands that are always available. Examples include:
- `auth` - Authentication management
- `config` - Configuration management  
- `workspace` - Workspace operations

### Extensions
Optional commands that require separate installation via the extension system:
- Users install extensions with: `fab extension add <extension-name>`
- Extensions are registered in [`src/fabric_cli/extensions/index.json`](src/fabric_cli/extensions/index.json)

## Adding Core Commands

Core commands are built into the CLI and always available. Use this for fundamental Fabric operations.

### Command Structure

Each command group follows this pattern:
1. **Implementation**: `src/fabric_cli/commands/<group>/`
2. **Parser**: `src/fabric_cli/parsers/fab_<group>_parser.py`
3. **Registration**: Update [`src/fabric_cli/main.py`](src/fabric_cli/main.py)

### Example: Study Existing Commands

- **Auth commands**: See [`src/fabric_cli/commands/auth/`](src/fabric_cli/commands/auth/)
- **Config commands**: See [`src/fabric_cli/commands/config/`](src/fabric_cli/commands/config/)
- **Parser example**: See [`src/fabric_cli/parsers/fab_auth_parser.py`](src/fabric_cli/parsers/fab_auth_parser.py)

### Adding a New Command

1. **Create command implementation** in `src/fabric_cli/commands/<group>/`
2. **Add parser** in `src/fabric_cli/parsers/fab_<group>_parser.py`
3. **Register parser** in [`src/fabric_cli/main.py`](src/fabric_cli/main.py)
4. **Add constants** to [`src/fabric_cli/core/fab_constant.py`](src/fabric_cli/core/fab_constant.py)

## Creating Extensions

Extensions provide optional functionality that requires external dependencies.

### Extension Architecture

Extensions are self-contained modules in [`src/fabric_cli/extensions/`](src/fabric_cli/extensions/) that:
- Are registered in [`index.json`](src/fabric_cli/extensions/index.json)
- Have their own dependencies
- Are installed via `fab extension add <name>`

### Study Extension Examples

See the existing extension structure in [`src/fabric_cli/extensions/`](src/fabric_cli/extensions/) for patterns and implementation details.

### Creating a New Extension

1. **Add to registry**: Update [`src/fabric_cli/extensions/index.json`](src/fabric_cli/extensions/index.json)
2. **Create extension directory**: `src/fabric_cli/extensions/<your_extension>/`
3. **Implement core files**:
   - `fab_<extension>_constants.py` - Extension constants
   - `fab_<extension>.py` - Command dispatcher
   - `fab_<extension>_parser.py` - Parser registration
   - `fab_<extension>_<command>.py` - Individual commands

### Extension Registry Format

```json
{
  "extension-name": {
    "description": "Extension description",
    "directory": "extension_directory_name", 
    "dependencies": ["external-package>=1.0.0"]
  }
}
```

## Testing

### Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Test specific area
python -m pytest tests/test_commands/ -v

# Test with coverage
python -m pytest tests/ --cov=fabric_cli --cov-report=html
```

### Test Structure

- **Core tests**: [`tests/test_core/`](tests/test_core/)
- **Command tests**: [`tests/test_commands/`](tests/test_commands/)
- **Parser tests**: [`tests/test_parsers/`](tests/test_parsers/)

### Writing Tests

Follow existing patterns in [`tests/test_commands/`](tests/test_commands/) for command testing and [`tests/test_core/`](tests/test_core/) for core functionality testing.

## Code Standards

### Style Guidelines
- Follow PEP 8
- Max line length: 88 characters
- Use type hints
- Descriptive function/variable names

### Documentation
- Single-line docstrings for simple functions
- Minimal comments (let code be self-documenting)
- Update help text for user-facing commands

### Error Handling
- Use `FabricCLIError` for expected errors
- Add error constants to [`fab_constant.py`](src/fabric_cli/core/fab_constant.py)
- Provide helpful error messages

See [`src/fabric_cli/core/fab_exceptions.py`](src/fabric_cli/core/fab_exceptions.py) for exception patterns.

## Extension Development

### Extension System

The CLI uses an extension loader system (see [`src/fabric_cli/core/fab_extension_loader.py`](src/fabric_cli/core/fab_extension_loader.py)) that:
- Manages extension installation and removal
- Handles dependency installation
- Provides upgrade functionality with override support

### Extension Best Practices

1. **Dependency Management**: Handle missing dependencies gracefully
2. **User Configuration**: Store extension data in user config directory
3. **Clean Integration**: Use native output formats when possible
4. **Error Handling**: Provide clear installation instructions on failures

### Extension Installation Flow

```bash
# Install extension
fab extension add extension-name

# Install with specific version overrides
fab extension add extension-name --override package==1.2.3

# Upgrade extension
fab extension add extension-name --upgrade

# Remove extension
fab extension remove extension-name
```

## Pull Request Process

### Before Submitting

1. **Test your changes**: Run the test suite
2. **Check code style**: Follow existing patterns in the codebase
3. **Update documentation**: Add/update relevant docs
4. **Add tests**: Include tests for new functionality

### Submitting the PR

1. Create a feature branch from `main`
2. Make your changes following the coding standards
3. Submit PR with clear description of changes
4. Address review feedback

## Common Patterns

### Command Implementation Pattern

Study existing commands for consistent patterns:
- Command dispatchers in [`src/fabric_cli/commands/`](src/fabric_cli/commands/)
- Parser registration in [`src/fabric_cli/parsers/`](src/fabric_cli/parsers/)
- Error handling using [`FabricCLIError`](src/fabric_cli/core/fab_exceptions.py)

### Extension Integration Pattern

For extensions that integrate external tools:
- Keep external dependencies isolated
- Use the extension loader for management
- Follow existing extension patterns

## Getting Help

- **Issues**: Report bugs and request features via GitHub Issues
- **Discussions**: Use GitHub Discussions for questions
- **Code Examples**: Study existing implementations in the repository

## License

By contributing to this project, you agree that your contributions will be licensed under the project's EULA license.