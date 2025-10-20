# Copyright (c) Microsoft Corporation.
# Licensed under the EULA license.

from abc import ABC, abstractmethod
from typing import Any, Optional

from fabric_cli.core.fab_auth import FabAuth


class AccessToken:
    """Represents an access token with expiration information."""
    
    def __init__(self, token: str, expires_on: Optional[int] = None):
        """Initialize the AccessToken."""
        self.token = token
        self.expires_on = expires_on


class TokenCredential(ABC):
    """Abstract base class for token credential implementations."""
    
    @abstractmethod
    def get_token(self, *scopes: str, **kwargs: Any) -> AccessToken:
        """Get an access token for the specified scopes."""
        pass


class FabricTokenCredential(TokenCredential):
    """Token credential that adapts fabric-cli's FabAuth to azure-identity TokenCredential interface."""
    
    def __init__(self, fab_auth: Optional[FabAuth] = None):
        """Initialize the FabricTokenCredential."""
        self.fab_auth = fab_auth if fab_auth is not None else FabAuth()
    
    def get_token(self, *scopes: str, **kwargs: Any) -> AccessToken:
        """Get an access token for the specified scopes using fabric-cli's auth system."""
        # Convert scopes to the format expected by FabAuth
        scope_list = list(scopes)
        
        # Get the token using fabric-cli's auth system
        token_string = self.fab_auth.get_access_token(scope_list, interactive_renew=kwargs.get('interactive_renew', True))
        
        # Return as AccessToken (expires_on is not available from FabAuth)
        return AccessToken(token_string)
