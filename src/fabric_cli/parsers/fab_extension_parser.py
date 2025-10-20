# Copyright (c) Microsoft Corporation.
# Licensed under the EULA license.

from argparse import Namespace, _SubParsersAction

from fabric_cli.core import fab_constant, fab_logger
from fabric_cli.core.fab_extension_loader import extension_loader


def register_parser(subparsers: _SubParsersAction) -> None:
    parser = subparsers.add_parser(
        "extension", help=fab_constant.COMMAND_EXTENSIONS_DESCRIPTION
    )
    
    # Create subcommands for extension management
    extension_subparsers = parser.add_subparsers(dest="extension_action", help="Extension management commands")
    
    # Add extension command
    add_parser = extension_subparsers.add_parser("add", help="Install an extension")
    add_parser.add_argument("name", help="Name of the extension to install")
    add_parser.add_argument("--upgrade", action="store_true", help="Upgrade the extension if it's already installed")
    add_parser.add_argument("--override", action="append", dest="overrides", 
                           help="Override dependency versions (e.g., --override package==1.2.3). Can be used multiple times.")
    add_parser.set_defaults(func=add_extension)
    
    # Remove extension command
    remove_parser = extension_subparsers.add_parser("remove", help="Remove an installed extension")
    remove_parser.add_argument("name", help="Name of the extension to remove")
    remove_parser.set_defaults(func=remove_extension)
    
    # List extensions command
    list_parser = extension_subparsers.add_parser("list", help="List available and installed extensions")
    list_parser.set_defaults(func=list_extensions)
    
    # Set default function for when no subcommand is provided
    parser.set_defaults(func=show_help)


def add_extension(args: Namespace) -> None:
    """Handle extension add command."""
    try:
        upgrade = getattr(args, 'upgrade', False)
        overrides = getattr(args, 'overrides', None) or []
        
        if extension_loader.add_extension(args.name, upgrade=upgrade, overrides=overrides):
            action = "upgraded" if upgrade and extension_loader.is_extension_installed(args.name.replace('-', '_')) else "added"
            fab_logger.log_info(f"Extension '{args.name}' has been successfully {action}.")
        else:
            fab_logger.log_warning(f"Failed to add extension '{args.name}'.")
    except Exception as e:
        fab_logger.log_warning(f"Error adding extension: {e}")


def remove_extension(args: Namespace) -> None:
    """Handle extension remove command."""
    try:
        if extension_loader.remove_extension(args.name):
            fab_logger.log_info(f"Extension '{args.name}' has been successfully removed.")
        else:
            fab_logger.log_warning(f"Failed to remove extension '{args.name}'.")
    except Exception as e:
        fab_logger.log_warning(f"Error removing extension: {e}")


def list_extensions(args: Namespace) -> None:
    """Handle extension list command."""
    try:
        available = extension_loader.get_available_extensions()
        installed = extension_loader.get_installed_extensions()
        
        fab_logger.log_info("Available Extensions:")
        for ext in available:
            status = " (installed)" if ext.replace('-', '_') in installed else ""
            fab_logger.log_info(f"  - {ext}{status}")
        
        if not available:
            fab_logger.log_info("  No extensions available.")
        
        fab_logger.log_info("")
        fab_logger.log_info("Installed Extensions:")
        for ext in installed:
            fab_logger.log_info(f"  - {ext.replace('_', '-')}")
        
        if not installed:
            fab_logger.log_info("  No extensions installed.")
            
    except Exception as e:
        fab_logger.log_warning(f"Error listing extensions: {e}")


def show_help(args: Namespace) -> None:
    """Show help for extension command."""
    fab_logger.log_info("Extension management commands:")
    fab_logger.log_info("  fab extension add <name>    - Install an extension")
    fab_logger.log_info("  fab extension add <name> --upgrade - Upgrade an extension")
    fab_logger.log_info("  fab extension add <name> --override package==version - Override dependency versions")
    fab_logger.log_info("  fab extension remove <name> - Remove an installed extension") 
    fab_logger.log_info("  fab extension list          - List available and installed extensions")
    fab_logger.log_info("")
    fab_logger.log_info("Examples:")
    fab_logger.log_info("  fab extension add fabric-cicd --override fabric-cicd==0.1.20")
    fab_logger.log_info("  fab extension add data-tools --override pandas==1.5.3 --override numpy==1.21.0")
    fab_logger.log_info("")
    fab_logger.log_info("Use 'fab extension list' to see available extensions.")
