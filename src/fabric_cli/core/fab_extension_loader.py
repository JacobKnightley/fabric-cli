# Copyright (c) Microsoft Corporation.
# Licensed under the EULA license.

import importlib
import importlib.util
import json
import os
import subprocess
import sys
from typing import List, Optional

from fabric_cli.core import fab_logger, fab_state_config


class ExtensionLoader:
    """Manages loading and registration of fabric-cli extensions."""
    
    def __init__(self):
        self.loaded_extensions: List[str] = []
        self._extension_index = None
    
    def _get_user_extensions_file(self) -> str:
        """Get the path to the user's extensions.json file."""
        return os.path.join(fab_state_config.config_location(), "extensions.json")
    
    def get_extension_index(self) -> dict:
        """Load the extension index from index.json."""
        if self._extension_index is None:
            try:
                index_path = os.path.join(os.path.dirname(__file__), '..', 'extensions', 'index.json')
                with open(index_path, 'r') as f:
                    self._extension_index = json.load(f)
            except Exception as e:
                fab_logger.log_debug(f"Failed to load extension index: {e}")
                self._extension_index = {"extensions": {}}
        
        return self._extension_index
    
    def get_available_extensions(self) -> List[str]:
        """Get list of extensions available for installation from the index."""
        index = self.get_extension_index()
        return list(index.get("extensions", {}).keys())
    
    def get_installed_extensions(self) -> List[str]:
        """Get list of extensions that have been explicitly installed by the user."""
        try:
            installed_path = self._get_user_extensions_file()
            
            with open(installed_path, 'r') as f:
                data = json.load(f)
                return data.get("installed", [])
        except FileNotFoundError:
            # If file doesn't exist, return empty list
            return []
        except Exception as e:
            fab_logger.log_debug(f"Failed to load installed extensions: {e}")
            return []
    
    def _save_installed_extensions(self, installed: List[str]) -> None:
        """Save list of installed extensions."""
        try:
            installed_path = self._get_user_extensions_file()
            os.makedirs(os.path.dirname(installed_path), exist_ok=True)
            with open(installed_path, 'w') as f:
                json.dump({"installed": installed}, f, indent=2)
        except Exception as e:
            fab_logger.log_warning(f"Failed to save installed extensions: {e}")
    
    def _install_dependencies(self, dependencies: List[str], upgrade: bool = False, overrides: Optional[List[str]] = None) -> bool:
        """Install extension dependencies using pip."""
        try:
            # Parse overrides into a dictionary for easy lookup
            override_dict = {}
            overrides = overrides or []
            
            for override in overrides:
                if '==' in override:
                    package_name = override.split('==')[0].strip()
                    override_dict[package_name] = override
                elif '>=' in override:
                    package_name = override.split('>=')[0].strip()
                    override_dict[package_name] = override
                elif '<=' in override:
                    package_name = override.split('<=')[0].strip()
                    override_dict[package_name] = override
                elif '>' in override:
                    package_name = override.split('>')[0].strip()
                    override_dict[package_name] = override
                elif '<' in override:
                    package_name = override.split('<')[0].strip()
                    override_dict[package_name] = override
                else:
                    fab_logger.log_warning(f"Invalid override format: {override}. Expected format: package==version")
                    continue
            
            for dep in dependencies:
                # Extract package name from dependency specification
                package_name = dep.split('>=')[0].split('==')[0].split('<=')[0].split('>')[0].split('<')[0].strip()
                
                # Use override if provided, otherwise use original dependency
                final_dep = override_dict.get(package_name, dep)
                
                install_cmd = [sys.executable, "-m", "pip", "install"]
                if upgrade:
                    install_cmd.append("--upgrade")
                install_cmd.append(final_dep)
                
                action = "Upgrading" if upgrade else "Installing"
                if final_dep != dep:
                    fab_logger.log_info(f"{action} dependency with override: {final_dep} (was: {dep})")
                else:
                    fab_logger.log_info(f"{action} dependency: {final_dep}")
                
                result = subprocess.run(
                    install_cmd,
                    capture_output=True,
                    text=True,
                    check=True
                )
                fab_logger.log_debug(f"pip install output: {result.stdout}")
            
            return True
        except subprocess.CalledProcessError as e:
            fab_logger.log_warning(f"Failed to install dependencies: {e.stderr}")
            return False
        except Exception as e:
            fab_logger.log_warning(f"Error installing dependencies: {e}")
            return False
    
    def add_extension(self, extension_name: str, upgrade: bool = False, overrides: Optional[List[str]] = None) -> bool:
        """Add (install) an extension by name."""
        try:
            # Check if extension exists in index
            index = self.get_extension_index()
            extensions = index.get("extensions", {})
            
            if extension_name not in extensions:
                fab_logger.log_warning(f"Extension '{extension_name}' not found in available extensions")
                fab_logger.log_info(f"Available extensions: {', '.join(extensions.keys())}")
                return False
            
            extension_info = extensions[extension_name]
            directory = extension_info.get("directory", extension_name.replace('-', '_'))  # Use directory or fallback
            
            # Check if extension code exists
            if not self.is_extension_available(directory):
                fab_logger.log_warning(f"Extension '{extension_name}' code not found in extensions directory")
                return False
            
            # Check if already installed and upgrade flag behavior
            already_installed = self.is_extension_installed(directory)
            if already_installed and not upgrade:
                fab_logger.log_warning(f"Extension '{extension_name}' is already installed. Use --upgrade to upgrade it.")
                return False
            
            # Install dependencies if specified
            dependencies = extension_info.get("dependencies", [])
            if dependencies:
                if not self._install_dependencies(dependencies, upgrade=upgrade, overrides=overrides or []):
                    fab_logger.log_warning(f"Failed to install dependencies for '{extension_name}'")
                    return False
            
            # Add to installed extensions list
            installed = self.get_installed_extensions()
            if directory not in installed:
                installed.append(directory)
                self._save_installed_extensions(installed)
            
            action = "upgraded" if already_installed else "added"
            fab_logger.log_info(f"Successfully {action} extension: {extension_name}")
            return True
            
        except Exception as e:
            fab_logger.log_warning(f"Failed to add extension {extension_name}: {e}")
            return False
    
    def remove_extension(self, extension_name: str) -> bool:
        """Remove an installed extension."""
        try:
            # Normalize extension name
            internal_name = extension_name.replace('-', '_')
            
            # Remove from installed extensions list
            installed = self.get_installed_extensions()
            if internal_name in installed:
                installed.remove(internal_name)
                self._save_installed_extensions(installed)
                fab_logger.log_info(f"Successfully removed extension: {extension_name}")
                return True
            else:
                fab_logger.log_warning(f"Extension '{extension_name}' is not installed")
                return False
                
        except Exception as e:
            fab_logger.log_warning(f"Failed to remove extension {extension_name}: {e}")
            return False
    
    def load_installed_extensions(self) -> None:
        """Load all installed extensions (ones explicitly added by user)."""
        installed_extensions = self.get_installed_extensions()
        for ext_name in installed_extensions:
            self.load_extension(ext_name)
    
    def load_extension(self, extension_name: str) -> bool:
        """Load a specific extension by name."""
        try:
            # Try to import the extension parser module
            parser_module_name = f"fabric_cli.extensions.{extension_name}.fab_{extension_name}_parser"
            parser_module = importlib.import_module(parser_module_name)
            
            # Check if the module has a register_parser function
            if hasattr(parser_module, 'register_parser'):
                self.loaded_extensions.append(extension_name)
                fab_logger.log_debug(f"Successfully loaded extension: {extension_name}")
                return True
            else:
                fab_logger.log_debug(f"Extension {extension_name} missing register_parser function")
                return False
                
        except ImportError as e:
            fab_logger.log_debug(f"Failed to load extension {extension_name}: {e}")
            return False
        except Exception as e:
            fab_logger.log_debug(f"Unexpected error loading extension {extension_name}: {e}")
            return False
    
    def register_extension_parsers(self, subparsers) -> None:
        """Register parsers for all loaded extensions."""
        for extension_name in self.loaded_extensions:
            try:
                parser_module_name = f"fabric_cli.extensions.{extension_name}.fab_{extension_name}_parser"
                parser_module = importlib.import_module(parser_module_name)
                
                if hasattr(parser_module, 'register_parser'):
                    parser_module.register_parser(subparsers)
                    fab_logger.log_debug(f"Registered parser for extension: {extension_name}")
                    
            except Exception as e:
                fab_logger.log_debug(f"Failed to register parser for extension {extension_name}: {e}")
    
    def is_extension_available(self, extension_name: str) -> bool:
        """Check if an extension is available (can be imported)."""
        try:
            extension_module_name = f"fabric_cli.extensions.{extension_name}"
            spec = importlib.util.find_spec(extension_module_name)
            return spec is not None
        except Exception:
            return False
    
    def is_extension_installed(self, extension_name: str) -> bool:
        """Check if an extension is currently installed."""
        installed = self.get_installed_extensions()
        return extension_name in installed
    
    def get_extension_info(self, extension_name: str) -> dict:
        """Get information about a specific extension."""
        try:
            metadata = self.get_extension_metadata(extension_name)
            return {
                'name': metadata['name'],
                'description': metadata['description']
            }
        except Exception as e:
            fab_logger.log_debug(f"Failed to get info for extension {extension_name}: {e}")
            return {
                'name': extension_name.replace('_', '-'),
                'description': f'{extension_name} extension'
            }
    
    def get_extension_metadata(self, extension_name: str) -> dict:
        """Get metadata about an extension including dependencies."""
        try:
            # Import the extension constants module
            constants_module_name = f"fabric_cli.extensions.{extension_name}.fab_{extension_name}_constants"
            constants_module = importlib.import_module(constants_module_name)
            
            metadata = {
                'name': extension_name.replace('_', '-'),
                'dependencies': getattr(constants_module, 'DEPENDENCIES', []),
                'description': self._get_extension_description(constants_module, extension_name),
                'version': getattr(constants_module, 'EXTENSION_MIN_VERSION', 'unknown')
            }
            
            return metadata
            
        except Exception as e:
            fab_logger.log_debug(f"Failed to get metadata for extension {extension_name}: {e}")
            return {
                'name': extension_name.replace('_', '-'),
                'dependencies': [],
                'description': f'{extension_name} extension',
                'version': 'unknown'
            }
    
    def _get_extension_description(self, constants_module, extension_name: str) -> str:
        """Get extension description from constants module."""
        # Try fabric_cicd pattern first for backward compatibility
        if hasattr(constants_module, 'COMMAND_FABRIC_CICD_DESCRIPTION'):
            return constants_module.COMMAND_FABRIC_CICD_DESCRIPTION
        # Try generic pattern: COMMAND_{EXTENSION}_DESCRIPTION
        elif hasattr(constants_module, f'COMMAND_{extension_name.upper().replace("_", "_")}_DESCRIPTION'):
            return getattr(constants_module, f'COMMAND_{extension_name.upper().replace("_", "_")}_DESCRIPTION')
        # Try simplified pattern: COMMAND_DESCRIPTION  
        elif hasattr(constants_module, 'COMMAND_DESCRIPTION'):
            return constants_module.COMMAND_DESCRIPTION
        # Fallback to default
        else:
            return f'{extension_name} extension'
    
    def get_loaded_extensions_info(self) -> dict:
        """Get information about all loaded extensions for help display."""
        extensions_info = {}
        for extension_name in self.loaded_extensions:
            info = self.get_extension_info(extension_name)
            extensions_info[info['name']] = info['description']
        
        return extensions_info


# Global extension loader instance
extension_loader = ExtensionLoader()
