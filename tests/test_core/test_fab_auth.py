from tempfile import TemporaryDirectory

import jwt
import pytest

from fabric_cli.core import fab_constant as con
from fabric_cli.core.fab_auth import FabAuth
from fabric_cli.core.fab_exceptions import FabricCLIError
from unittest.mock import patch

def clear_environment_variables(monkeypatch):
    monkeypatch.delenv("FAB_TENANT_ID", raising=False)
    monkeypatch.delenv("FAB_SPN_CLIENT_ID", raising=False)
    monkeypatch.delenv("FAB_SPN_CLIENT_SECRET", raising=False)
    monkeypatch.delenv("FAB_SPN_CERT_PATH", raising=False)
    monkeypatch.delenv("FAB_SPN_CERT_PASSWORD", raising=False)
    monkeypatch.delenv("FAB_TOKEN", raising=False)
    monkeypatch.delenv("FAB_TOKEN_ONELAKE", raising=False)
    monkeypatch.delenv("FAB_TOKEN_AZURE", raising=False)

def test_load_pem_certificate(monkeypatch):
    # This test is to check if the function loads the certificate correctly
    cert_path = "tests/test_core/data/sample_cert.pem"
    cert_password = None
    # Clear environment variables
    clear_environment_variables(monkeypatch)

    with TemporaryDirectory() as temp_dir:
        # Path the config.config_location to the temp_dir
        monkeypatch.setattr(
            "fabric_cli.core.fab_state_config.config_location", lambda: temp_dir
        )

        auth = FabAuth()

        cert = auth._parse_certificate(cert_path, cert_password)
        assert "private_key" in cert
        assert "thumbprint" in cert

def test_load_pem_certificate_invalid(monkeypatch):
    # This test is to check if the function raises an error when loading the certificate with an invalid password
    cert_path = "tests/test_core/data/invalid_cert_pass.pem"
    cert_password = "abcd"
    expected_exception = FabricCLIError(
        status_code=con.ERROR_INVALID_CERTIFICATE,
        message="Failed to read certificate file: Valid PEM but no BEGIN CERTIFICATE/END CERTIFICATE delimiters. Are you sure this is a certificate?",
    )
    # Clear environment variables
    clear_environment_variables(monkeypatch)
    with TemporaryDirectory() as temp_dir:
        # Path the config.config_location to the temp_dir
        monkeypatch.setattr(
            "fabric_cli.core.fab_state_config.config_location", lambda: temp_dir
        )

        auth = FabAuth()

        with pytest.raises(FabricCLIError) as e:
            auth._parse_certificate(cert_path, cert_password)

        assert e.value.status_code == expected_exception.status_code
        assert e.value.message == expected_exception.message

def test_load_pem_certificate_with_password(monkeypatch):
    # This test is to check if the function loads the certificate correctly with password
    # To generate the sample_cert_pass.pem file, use the following command:
    # openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem
    # cat key.pem cert.pem > sample_cert_pass.pem
    cert_path = "tests/test_core/data/sample_cert_pass.pem"
    cert_password = "abcd"
    # Clear environment variables
    clear_environment_variables(monkeypatch)
    with TemporaryDirectory() as temp_dir:
        # Path the config.config_location to the temp_dir
        monkeypatch.setattr(
            "fabric_cli.core.fab_state_config.config_location", lambda: temp_dir
        )

        auth = FabAuth()

        cert = auth._parse_certificate(cert_path, cert_password)
        assert "private_key" in cert
        assert "thumbprint" in cert

def test_load_pem_certificate_with_invalid_password(monkeypatch):
    # This test is to check if the function raises an error when loading the certificate with an invalid password
    cert_path = "tests/test_core/data/sample_cert.pem"
    cert_password = "invalid_password"
    expected_exception = FabricCLIError(
        status_code=con.ERROR_INVALID_CERTIFICATE,
        message="Failed to read certificate file: Password was given but private key is not encrypted.",
    )
    # Clear environment variables
    clear_environment_variables(monkeypatch)
    with TemporaryDirectory() as temp_dir:
        # Path the config.config_location to the temp_dir
        monkeypatch.setattr(
            "fabric_cli.core.fab_state_config.config_location", lambda: temp_dir
        )

        auth = FabAuth()

        with pytest.raises(FabricCLIError) as e:
            auth._parse_certificate(cert_path, cert_password)

        assert e.value.status_code == expected_exception.status_code
        assert e.value.message == expected_exception.message

def test_load_pem_certificate_with_invalid_path(monkeypatch):
    # This test is to check if the function raises an error when loading the certificate with an invalid path
    cert_path = "invalid_path/sample_cert.pem"
    cert_password = None
    excepted_exception = FabricCLIError(
        status_code=con.ERROR_INVALID_CERTIFICATE,
        message="Failed to read certificate file: [Errno 2] No such file or directory: 'invalid_path/sample_cert.pem'",
    )
    # Clear environment variables
    clear_environment_variables(monkeypatch)
    with TemporaryDirectory() as temp_dir:
        # Path the config.config_location to the temp_dir
        monkeypatch.setattr(
            "fabric_cli.core.fab_state_config.config_location", lambda: temp_dir
        )

        auth = FabAuth()

        with pytest.raises(FabricCLIError) as e:
            auth._parse_certificate(cert_path, cert_password)

        assert str(e.value.status_code) == excepted_exception.status_code
        assert e.value.message == excepted_exception.message

def test_load_pfx_certificate(monkeypatch):
    # This test is to check if the function loads the certificate correctly
    cert_path = "tests/test_core/data/sample_cert.pfx"
    cert_password = None
    # Clear environment variables
    clear_environment_variables(monkeypatch)
    with TemporaryDirectory() as temp_dir:
        # Path the config.config_location to the temp_dir
        monkeypatch.setattr(
            "fabric_cli.core.fab_state_config.config_location", lambda: temp_dir
        )

        auth = FabAuth()

        cert = auth._parse_certificate(cert_path, cert_password)
        assert "private_key" in cert
        assert "thumbprint" in cert

def test_load_pfx_certificate_with_password(monkeypatch):
    # This test is to check if the function loads the certificate correctly with password
    # To generate the sample_cert.pfx file, use the following command:
    # openssl pkcs12 -export -in cert.pem -inkey key.pem -out sample_cert_pass.p12
    cert_path = "tests/test_core/data/sample_cert_pass.p12"
    cert_password = "abcd"
    # Clear environment variables
    clear_environment_variables(monkeypatch)
    with TemporaryDirectory() as temp_dir:
        # Path the config.config_location to the temp_dir
        monkeypatch.setattr(
            "fabric_cli.core.fab_state_config.config_location", lambda: temp_dir
        )

        auth = FabAuth()

        cert = auth._parse_certificate(cert_path, cert_password)
        assert "private_key" in cert
        assert "thumbprint" in cert

def test_load_pfx_certificate_with_invalid_password(monkeypatch):
    # This test is to check if the function raises an error when loading the certificate with an invalid password
    cert_path = "tests/test_core/data/sample_cert.pfx"
    cert_password = "invalid_password"
    expected_exception = FabricCLIError(
        status_code=con.ERROR_INVALID_CERTIFICATE,
        message="Failed to read certificate file: Failed to deserialize certificate in PEM or PKCS12 format",
    )
    # Clear environment variables
    clear_environment_variables(monkeypatch)
    with TemporaryDirectory() as temp_dir:
        # Path the config.config_location to the temp_dir
        monkeypatch.setattr(
            "fabric_cli.core.fab_state_config.config_location", lambda: temp_dir
        )

        auth = FabAuth()

        with pytest.raises(FabricCLIError) as e:
            auth._parse_certificate(cert_path, cert_password)

        assert e.value.status_code == expected_exception.status_code
        assert e.value.message == expected_exception.message

def test_get_access_token_user_silent_success():
    auth = FabAuth()
    auth._auth_info = { "fab_auth_mode" : "user" }
    expected_token = "silent_token"

    with patch.object(auth, 'set_tenant', wraps=auth.set_tenant) as set_tenant_spy, \
         patch.object(auth, 'app', wraps=auth.app) as mock_app:

        mock_app.acquire_token_silent.return_value = {"access_token": expected_token}
        token = auth.get_access_token([con.SCOPE_FABRIC_DEFAULT])
        assert token == expected_token
        set_tenant_spy.assert_not_called()
            
def test_get_access_token_user_interactive_error_response_failure():
    auth = FabAuth()
    auth._auth_info = { "fab_auth_mode" : "user" }

    with patch.object(auth, 'set_tenant', wraps=auth.set_tenant) as set_tenant_spy, \
        patch.object(auth, 'app', wraps=auth.app) as mock_app:
            
        mock_app.acquire_token_silent.return_value = None
        mock_app.acquire_token_interactive.return_value = {
            "error": "token acquisition failed"
        }

        with pytest.raises(FabricCLIError) as context:
            auth.get_access_token([con.SCOPE_FABRIC_DEFAULT])
        set_tenant_spy.assert_not_called()
        mock_app.acquire_token_interactive.assert_called()
            
def test_get_access_token_user_interactive_success():
    auth = FabAuth()
    auth._auth_info = { con.FAB_AUTH_MODE : "user" }
    expected_tenant = "tenant_id"
    expected_token = "interactive_token"
 
    with patch.object(auth, 'set_tenant', wraps=auth.set_tenant) as set_tenant_spy, \
        patch.object(auth, 'app', wraps=auth.app) as mock_app:
            
        set_tenant_spy.configure_mock(**{"return_value": None})

        mock_app.acquire_token_silent.return_value = None
        mock_app.acquire_token_interactive.return_value = {
            "access_token": expected_token,
            "id_token_claims": {"tid": expected_tenant}
        }

        token = auth.get_access_token([con.SCOPE_FABRIC_DEFAULT])
        assert token == expected_token
        set_tenant_spy.assert_called_with(expected_tenant)

def test_validate_jwt_token_success():
    # Build a valid JWT token
    # This is a mock token for testing purposes
    payload = {
        "aud": "https://example.com",
        "iss": "https://example.com",
        "exp": 1700000000,
        "nbf": 1600000000,
        "iat": 1600000000,
        "sub": "1234567890",
    }
    key = "mykey"
    token = jwt.encode(payload, key)
    # Decode the token
    auth = FabAuth()
    auth._verify_jwt_token(token)


def test_validate_jwt_token_invalid():
    # Build an invalid JWT token
    token = "InvalidToken"
    # Decode the token
    with pytest.raises(FabricCLIError) as e:
        auth = FabAuth()
        auth._verify_jwt_token(token)

    assert e.value.status_code == con.ERROR_AUTHENTICATION_FAILED
    assert e.value.message == "Invalid JWT token"


def test_validate_jwt_token_empty():
    # Build an invalid JWT token
    token = ""
    # Decode the token
    with pytest.raises(FabricCLIError) as e:
        auth = FabAuth()
        auth._verify_jwt_token(token)

    assert e.value.status_code == con.ERROR_AUTHENTICATION_FAILED
    assert e.value.message == "Invalid JWT token"
