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
