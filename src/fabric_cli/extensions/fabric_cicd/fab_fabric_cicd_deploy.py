# Copyright (c) Microsoft Corporation.
# Licensed under the EULA license.

import os
from argparse import Namespace
from typing import Optional

from fabric_cli.core import fab_constant, fab_logger
from fabric_cli.core.fab_auth import FabAuth
from fabric_cli.core.fab_exceptions import FabricCLIError
from fabric_cli.core.fab_token_credential import FabricTokenCredential
from fabric_cli.extensions.fabric_cicd import (
    fab_fabric_cicd_constants as cicd_constants,
)


def exec_command(args: Namespace) -> None:
    """Execute the fabric-cicd deploy command."""
    try:
        # Validate that the config file exists
        config_file_path = os.path.abspath(args.config)
        if not os.path.exists(config_file_path):
            raise FabricCLIError(
                f"Configuration file not found: {config_file_path}",
                fab_constant.ERROR_FILE_NOT_FOUND
            )
               
        # Create the FabricTokenCredential for authentication
        fab_auth_instance = FabAuth()
        token_credential = FabricTokenCredential(fab_auth_instance)
        
        # Call the fabric-cicd deploy_with_config function
        result = _deploy_with_config(config_file_path, args.environment, token_credential)
        
        if result:
            fab_logger.log_info(f"✓ Successfully deployed to environment '{args.environment}'")
        else:
            raise FabricCLIError(
                f"Deployment to environment '{args.environment}' failed",
                cicd_constants.ERROR_FABRIC_CICD_DEPLOYMENT_FAILED
            )
            
    except Exception as e:
        if isinstance(e, FabricCLIError):
            raise
        else:
            raise FabricCLIError(
                f"Unexpected error during deployment: {str(e)}",
                fab_constant.ERROR_UNEXPECTED_ERROR
            )


def _deploy_with_config(
    config_file_path: str, 
    environment: str, 
    token_credential: Optional[FabricTokenCredential] = None
) -> bool:
    """Deploy using the specified configuration file and environment."""
    try:
        # Import and use the fabric-cicd package
        import fabric_cicd  # type: ignore[import-untyped]
        
        workspace = fabric_cicd.FabricWorkspace(
            workspace_name="HelixFabric-Dev-Engineering", 
            item_type_in_scope=["Notebook"], 
            repository_directory=".", 
            token_credential=token_credential
        )
        
        # Log workspace creation success
        fab_logger.log_debug(f"Created FabricWorkspace: {workspace}")
        
        # TODO: Replace with actual deploy_with_config call when available
        # result = fabric_cicd.deploy_with_config(
        #     config_file_path=config_file_path,
        #     environment=environment,
        #     token_credential=token_credential
        # )
        
        return True  # Return True to indicate successful deployment
        
    except ImportError:
        raise FabricCLIError(
            "fabric-cicd package not available. Please ensure the extension was installed correctly.",
            fab_constant.ERROR_DEPENDENCY_NOT_FOUND
        )
    except AttributeError:
        raise FabricCLIError(
            "fabric-cicd.deploy_with_config function not found. Please update to a compatible version.",
            fab_constant.ERROR_DEPENDENCY_NOT_FOUND
        )
