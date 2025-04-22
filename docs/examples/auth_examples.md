# auth examples

Supported commands: `fab auth -h`

- [Authenticating with User Credentials](#authenticating-with-user-credentials)
- [Authenticating with Service Principal and secret](#authenticating-with-service-principal-and-secret)
- [Authenticating with Service Principal and certificate](#authenticating-with-service-principal-and-certificate)
- [Authenticating with Service Principal and federated credential](#authenticating-with-service-principal-and-federated-credential)
- [Authenticating with Managed Identity](#authenticating-with-managed-identity)
- [Logging out](#logging-out)
- [Checking authentication state](#checking-authentication-state)

### Authenticating with User Credentials
Log in to a Fabric account using interactive login. CLI manages the refresh token.

```
# interactive mode
fab:/$ auth login
? How would you like to authenticate Fabric CLI? Interactive with a web browser

# command_line mode
$ fab auth login
? How would you like to authenticate Fabric CLI? Interactive with a web browser
```

### Authenticating with Service Principal and secret
Log in to a Fabric account using Service Principal and client secret.

```
# interactive mode
fab:/$ auth login
? How would you like to authenticate Fabric CLI? Service principal authentication with secret
! Ensure tenant setting is enabled for Service Principal auth

# command_line mode
$ fab auth login -u <client_id> -p <client_secret> --tenant <tenant_id>
```

### Authenticating with Service Principal and certificate
Log in to a Fabric account using Service Principal and certificate.

```
# interactive mode
fab:/$ auth login
? How would you like to authenticate Fabric CLI? Service principal authentication with certificate
! Ensure tenant setting is enabled for Service Principal auth

# command_line mode (without certificate password)
$ fab auth login [-u <client_id>] [--certificate </path/to/certificate.[pem|p12|pfx]>] [--tenant <tenant_id>]

# command_line mode (with certificate password)
$ fab auth login [-u <client_id>] [--certificate </path/to/certificate.[pem|p12|pfx]>] [-p <certificate_secret>] [--tenant <tenant_id>]
```

### Authenticating with Service Principal and federated credential
Log in to a Fabric account using Service Principal and federated credential.
You can also check the examples on how to use federated credential auth using [Github actions](./files/github-workflow.yml) [Azure Pipelines](./files/azure-pipeline.yml)

```
# interactive mode
fab:/$ auth login
? How would you like to authenticate Fabric CLI? Service principal authentication with federated credential
! Ensure tenant setting is enabled for Service Principal auth

# command_line mode
$ fab auth login [-u <client_id>] [--federated-token <token>] [--tenant <tenant_id>]
```

### Authenticating with Managed Identity
Log in to a Fabric account using System or User Assigned Managed Identity.

```
# interactive mode
fab:/$ auth login
? How would you like to authenticate Fabric CLI? Managed identity authentication
! Ensure tenant setting is enabled for Service Principal auth

# command_line mode (System Assigned)
$ fab auth login --identity

# command_line mode (User Assigned)
$ fab auth login --identity [-u <client_id>]
```

> **Note**: This authentication approach has been tested and validated only on Azure Virtual Machine resources. Behavior in other environments may vary.

### Logging out
Log out of a Fabric account.

```
# interactive mode
fab:/$ auth logout
* Logged out of Fabric account

# command_line mode
$ fab auth logout
* Logged out of Fabric account
```

### Checking authentication state
Display active account and authentication state.

```
# interactive mode
fab:/$ auth status

# command_line mode
$ fab auth status
```

>[See all examples](../examples.md)
