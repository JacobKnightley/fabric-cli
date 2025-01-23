# auth examples

Supported commands: `auth -h`

- [Authenticating with User Credentials](#authenticating-with-user-credentials)
- [Authenticating with Service Principal](#authenticating-with-service-principal)
- [Logging out](#logging-out)
- [Checking authentication state](#checking-authentication-state)

### Authenticating with User Credentials
Log in to a Fabric account using interactive login. CLI manages the refresh token.

```
# interactive mode
fab:/$ auth login
? How would you like to authenticate Fabric CLI? Interactive with a web browser

# command_line mode, only auth supported without -c
~$ fab auth login
? How would you like to authenticate Fabric CLI? Interactive with a web browser

# using -c
~$ fab -c "auth login"
? How would you like to authenticate Fabric CLI? Interactive with a web browser
```

### Authenticating with Service Principal
Log in to a Fabric account using Service Principal.

```
# interactive mode
fab:/$ auth login
? How would you like to authenticate Fabric CLI? Service principal authentication
! Ensure tenant setting is enabled for Service Principal auth

# command_line mode, only auth commands supported without -c
~$ fab auth login -u <client_id> -p <client_secret> --tenant <tenant_id>

# using -c
~$ fab -c "auth login -u <client_id> -p <client_secret> --tenant <tenant_id>"
```

### Logging out
Log out of a Fabric account.

```
# interactive mode
fab:/$ auth logout
* Logged out of Fabric account

# command_line mode, only auth supported without -c
~$ fab auth logout
* Logged out of Fabric account

# using -c
~$ fab -c "auth logout"
* Logged out of Fabric account
```

### Checking authentication state
Display active account and authentication state.

```
# interactive mode
fab:/$ auth status

# command_line mode, only auth supported without -c
~$ fab auth status

# using -c
~$ fab -c "auth status"
```

>[See all examples](../examples.md)
