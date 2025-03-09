class User:
    def __init__(self, user_data: dict):
        # Expecting keys: "id", "upn"
        self._id = user_data.get("id")
        self._upn = user_data.get("upn")

    @property
    def id(self):
        return self._id

    @property
    def upn(self):
        return self._upn


class ServicePrincipal:
    def __init__(self, sp_data: dict):
        # Expecting key: "id"
        self._id = sp_data.get("id")

    @property
    def id(self):
        return self._id


class Capacity:
    def __init__(self, capacity_data: dict):
        # Expecting key: "name"
        self._id = capacity_data.get("id")
        self._name = capacity_data.get("name")

    @property
    def id(self):
        return self._id

    @property
    def name(self):
        return self._name


class Label:
    def __init__(self, user_data: dict):
        # Expecting keys: "id", "upn"
        self._id = user_data.get("id")
        self._name = user_data.get("name")

    @property
    def id(self):
        return self._id

    @property
    def name(self):
        return self._name


class EntityMetadata:
    def __init__(self, display_name, name, full_path):
        self._display_name = display_name
        self._name = name
        self._full_path = full_path

    @property
    def display_name(self):
        return self._display_name

    @property
    def name(self):
        return self._name

    @property
    def full_path(self):
        return self._full_path

    # This setter is required for the mv command
    @full_path.setter
    def full_path(self, new_path):
        self._full_path = new_path


class SQLServer:
    def __init__(self, sql_server_data: dict):
        # Expecting keys: "server", "database"
        self._server = sql_server_data.get("server")
        self._database = sql_server_data.get("database")

    @property
    def server(self):
        return self._server

    @property
    def database(self):
        return self._database


class VNet:
    def __init__(self, vnet_data: dict):
        # Expecting keys: "name", "subnet"
        self._name = vnet_data.get("name")
        self._subnet = vnet_data.get("subnet")

    @property
    def name(self):
        return self._name

    @property
    def subnet(self):
        return self._subnet


class CredentialDetails:
    def __init__(self, credential_data: dict):
        # Expecting keys: "username", "password"
        self._username = credential_data.get("username")
        self._password = credential_data.get("password")

    @property
    def username(self):
        return self._username

    @property
    def password(self):
        return self._password
