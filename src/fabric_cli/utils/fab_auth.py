import msal
import time
import json
import os

from fabric_cli.core import fab_logger
from fabric_cli.core.fab_hiearchy import Tenant
from fabric_cli.core import fab_constant as con
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.core import fab_state_config as config
from fabric_cli.utils import fab_ui as utils_ui


# https://msal-python.readthedocs.io/en/latest/


def singleton(class_):
    instances = {}

    def getinstance(*args, **kwargs):
        if class_ not in instances:
            instances[class_] = class_(*args, **kwargs)
        return instances[class_]

    return getinstance


@singleton
class FabAuth:
    def __init__(self):
        # Auth file path
        self.auth_file = os.path.join(config.config_location(), "auth.json")
        # Reset the auth info
        self.app: msal.ClientApplication = None
        self._auth_info = {}
        # Load the auth info and environment variables
        self._load_auth()
        self._load_env()

    def _save_auth(self):
        with open(self.auth_file, "w") as file:
            file.write(json.dumps(self._get_auth_info()))

    def _load_auth(self):
        if os.path.exists(self.auth_file) and os.stat(self.auth_file).st_size != 0:
            with open(self.auth_file, "r") as file:
                self._auth_info = json.load(file)
        else:
            self._auth_info = {
                con.FAB_AUTHORITY: con.AUTH_DEFAULT_AUTHORITY,
            }

    def _load_env(self):
        # Check if the environment variables are set
        if "FAB_TOKEN" in os.environ and "FAB_TOKEN_ONELAKE" in os.environ:
            self._set_auth_properties(
                {
                    con.FAB_TOKEN: os.environ["FAB_TOKEN"],
                    con.FAB_TOKEN_ONELAKE: os.environ["FAB_TOKEN_ONELAKE"],
                }
            )
        elif "FAB_TOKEN" in os.environ or "FAB_TOKEN_ONELAKE" in os.environ:
            raise CustomError(
                "Both FAB_TOKEN and FAB_TOKEN_ONELAKE should be set.",
                status_code=con.ERROR_AUTHENTICATION_FAILED,
            )

        if "FAB_TENANT_ID" in os.environ:
            self.set_tenant(os.environ["FAB_TENANT_ID"])

        if "FAB_SPN_CLIENT_ID" in os.environ and "FAB_SPN_CLIENT_SECRET" in os.environ:
            self.set_spn(
                os.environ["FAB_SPN_CLIENT_ID"],
                os.environ["FAB_SPN_CLIENT_SECRET"],
            )
        elif "FAB_SPN_CLIENT_ID" in os.environ or "FAB_SPN_CLIENT_SECRET" in os.environ:
            raise CustomError(
                "Both FAB_SPN_CLIENT_ID and FAB_SPN_CLIENT_SECRET should be set.",
                status_code=con.ERROR_AUTHENTICATION_FAILED,
            )

    def _get_auth_property(self, key):
        return self._auth_info.get(key, None)

    def _get_auth_info(self):
        return self._auth_info

    def _get_auth_file(self):
        return self.auth_file

    def _set_auth_property(self, key, value):
        self._auth_info[key] = value
        self._save_auth()

    def _set_auth_properties(self, properties: dict):
        self._auth_info.update(properties)
        self._save_auth()

    def _rm_auth_properties(self, keys: list):
        for key in keys:
            self._auth_info.pop(key, None)
        self._save_auth()

    def _get_app(self) -> msal.ClientApplication:
        if self.app is None:
            self.app = msal.PublicClientApplication(
                client_id=con.AUTH_DEFAULT_CLIENT_ID,
                authority=self._get_auth_property(con.FAB_AUTHORITY),
            )
            self._set_auth_properties(
                {
                    con.FAB_AUTH_MODE: "user",
                }
            )
        return self.app

    def _get_token(self, scope):
        match scope:
            case con.SCOPE_FABRIC_DEFAULT:
                return self._get_auth_property(con.FAB_TOKEN)
            case con.SCOPE_ONELAKE_DEFAULT:
                return self._get_auth_property(con.FAB_TOKEN_ONELAKE)
            case con.SCOPE_AZURE_DEFAULT:
                return self._get_auth_property(con.FAB_TOKEN_AZURE)
            case _:
                raise CustomError(
                    f"Invalid scope: {scope}",
                    status_code=con.ERROR_AUTHENTICATION_FAILED,
                )

    def get_tenant(self):
        return Tenant(
            name=self.get_tenant_name(),
            id=self.get_tenant_id(),
        )

    def get_tenant_name(self):
        # TODO: Get the tenant name from the tenant ID
        return "Unknown"

    def get_tenant_id(self):
        return self._get_auth_property(con.FAB_TENANT_ID)

    def get_auth_mode(self):
        return self._get_auth_property(con.FAB_AUTH_MODE)

    def set_access_mode(self, mode):
        if mode not in con.AUTH_KEYS[con.FAB_AUTH_MODE]:
            raise CustomError(
                f"Invalid access mode: {mode}. Allowed values are: {con.AUTH_KEYS[con.FAB_AUTH_MODE]}",
                status_code=con.ERROR_AUTHENTICATION_FAILED,
            )
        if mode != self.get_auth_mode():
            self.logout()
        self._set_auth_property(con.FAB_AUTH_MODE, mode)

    def set_tenant(self, tenant_id):
        if tenant_id is not None:
            current_tenant_id = self.get_tenant_id()
            if current_tenant_id is not None and current_tenant_id != tenant_id:
                fab_logger.log_warning(
                    f"Tenant ID already set to {current_tenant_id}."
                    + f" Logout done and Tenant ID set to {tenant_id}."
                )
                self.logout()

            _authority = f"{con.AUTH_TENANT_AUTHORITY}{tenant_id}"
            self._set_auth_properties(
                {
                    con.FAB_TENANT_ID: tenant_id,
                    con.FAB_AUTHORITY: _authority,
                }
            )

    def set_spn(self, client_id, client_credential):
        self.app = msal.ConfidentialClientApplication(
            client_id=client_id,
            client_credential=client_credential,
            authority=self._get_auth_property(con.FAB_AUTHORITY),
        )
        # if the client ID and secret are set and are different, then clear the existing tokens
        if (
            self._get_auth_property(con.FAB_SPN_CLIENT_ID) is not None
            and self._get_auth_property(con.FAB_SPN_CLIENT_ID) != client_id
        ):
            fab_logger.log_warning(
                f"Client ID already set to {self._get_auth_property(con.FAB_SPN_CLIENT_ID)}. Overwriting with {client_id} and clearing the existing auth tokens."
            )
            self.logout()
        self._set_auth_properties(
            {
                con.FAB_SPN_CLIENT_ID: client_id,
                con.FAB_SPN_CLIENT_SECRET: client_credential,
                con.FAB_AUTH_MODE: "service_principal",
            }
        )

    def print_auth_info(self):
        utils_ui.print_grey(json.dumps(self._get_auth_info(), indent=2))

    def _is_token_defined(self, scope):
        match scope:
            case con.SCOPE_FABRIC_DEFAULT:
                return con.FAB_TOKEN in self._get_auth_info()
            case con.SCOPE_ONELAKE_DEFAULT:
                return con.FAB_TOKEN_ONELAKE in self._get_auth_info()
            case con.SCOPE_AZURE_DEFAULT:
                return con.FAB_TOKEN_AZURE in self._get_auth_info()
            case _:
                raise CustomError(
                    f"Invalid scope: {scope}",
                    status_code=con.ERROR_AUTHENTICATION_FAILED,
                )

    def get_access_token(self, scope, interactive_renew=False) -> str:
        if self._is_token_defined(scope) and not self.is_token_expired(scope):
            return self._get_token(scope)

        if con.FAB_REFRESH_TOKEN in self._get_auth_info():
            self.refresh_token(scope)
        else:
            # If the refresh token is not available, then interactive or SPN login is required
            if interactive_renew:
                self.acquire_token_interactive(scope)
            else:
                raise CustomError(
                    "Authentication token expired. Please logout and login again",
                    status_code=con.ERROR_AUTHENTICATION_FAILED,
                )

        return self._get_token(scope)

    def acquire_token_spn(self, scope):
        _request = self._get_app().acquire_token_for_client(scopes=scope)
        self._process_token_request(scope, _request)

    def acquire_token_interactive(self, scope):
        _request = self._get_app().acquire_token_interactive(
            scopes=scope, prompt="select_account"
        )
        self._process_token_request(scope, _request)

    def refresh_token(self, scope):
        try:
            _request = self._get_app().acquire_token_by_refresh_token(
                self._get_auth_property(con.FAB_REFRESH_TOKEN), scopes=scope
            )
            self._process_token_request(scope, _request)
        except Exception as e:
            # Remove the refresh token if it's invalid or expired
            self._rm_auth_properties([con.FAB_REFRESH_TOKEN])
            raise CustomError(
                f"Error while refreshing token for scope {scope}: {e}. Please logout and login again",
                status_code=con.ERROR_AUTHENTICATION_FAILED,
            )

    def _process_token_request(self, scope, _request):
        if "error" in _request:
            raise CustomError(
                f"Error processing auth token: {_request['error']}. Please logout and login again",
                status_code=con.ERROR_AUTHENTICATION_FAILED,
            )
        if "refresh_token" in _request:
            self._set_auth_property(con.FAB_REFRESH_TOKEN, _request["refresh_token"])
        _expires_at = time.time() + _request["expires_in"]
        match scope:
            case con.SCOPE_FABRIC_DEFAULT:
                self._set_auth_properties(
                    {
                        con.FAB_TOKEN: _request["access_token"],
                        f"{con.FAB_TOKEN}_expires_at": _expires_at,
                    }
                )
            case con.SCOPE_ONELAKE_DEFAULT:
                self._set_auth_properties(
                    {
                        con.FAB_TOKEN_ONELAKE: _request["access_token"],
                        f"{con.FAB_TOKEN_ONELAKE}_expires_at": _expires_at,
                    }
                )
            case con.SCOPE_AZURE_DEFAULT:
                self._set_auth_properties(
                    {
                        con.FAB_TOKEN_AZURE: _request["access_token"],
                        f"{con.FAB_TOKEN_AZURE}_expires_at": _expires_at,
                    }
                )
            case _:
                raise CustomError(
                    f"Invalid scope: {scope}",
                    status_code=con.ERROR_AUTHENTICATION_FAILED,
                )

        if "id_token_claims" in _request:
            self.set_tenant(_request["id_token_claims"]["tid"])

    def is_token_expired(self, scope):
        match scope:
            case con.SCOPE_FABRIC_DEFAULT:
                _key = f"{con.FAB_TOKEN}_expires_at"
            case con.SCOPE_ONELAKE_DEFAULT:
                _key = f"{con.FAB_TOKEN_ONELAKE}_expires_at"
            case con.SCOPE_AZURE_DEFAULT:
                _key = f"{con.FAB_TOKEN_AZURE}_expires_at"
            case _:
                raise CustomError(
                    f"Invalid scope: {scope}",
                    status_code=con.ERROR_AUTHENTICATION_FAILED,
                )
        # If the expiry time is not set, assume it hasn't expired
        if _key not in self._get_auth_info():
            return False
        return time.time() > self._get_auth_info().get(
            _key,
        )

    def logout(self):
        self._auth_info = {
            con.FAB_AUTHORITY: con.AUTH_DEFAULT_AUTHORITY,
        }
        self.app = None
        self._save_auth()
