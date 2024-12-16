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
        self._name = capacity_data.get("name")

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