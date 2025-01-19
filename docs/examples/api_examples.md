# api examples

Supported commands: `api -h`

- [Interacting with Fabric API](#interacting-with-fabric-api)
- [Interactive with OneLake API](#interacting-with-onelake-api)
- [Interacting with ARM API for Fabric Capacities](#interacting-with-arm-api-for-fabric-capacities)

### Interacting with Fabric API
Interact with [Fabric REST API](https://learn.microsoft.com/rest/api/fabric/articles/) from CLI. See supported flags [here](../cheatsheet.md#fab-api).

```
# get Fabric workspaces
fab:/$ api workspaces

# get all lakehouses in a workspace
fab:/$ api -X get workspaces/762811e8-e364-4817-9557-f2ca363661cb/lakehouses --show_headers

# create an empty notebook in a workspace using inline JSON
fab:/$ api -X post workspaces/762811e8-e364-4817-9557-f2ca363661cb/lakehouses -i {"displayName": "nbapi"}

# create an empty notebook in a workspace using local JSON path
fab:/$ api -X post workspaces/762811e8-e364-4817-9557-f2ca363661cb/lakehouses -i /tmp/test.json
```

### Interacting with OneLake API
Interact with [OneLake REST API](https://learn.microsoft.com/fabric/onelake/onelake-access-api) from CLI using the storage audience.

```
# get content from Lakehouse/Files section
fab:/$ api -A storage ws1/lh1.Lakehouse/Files?resource=filesystem&recursive=false

# using parameters
fab:/$ api -A storage ws1/lh1.Lakehouse/Files -P resource=filesystem,recursive=false --show_headers
```

### Interacting with ARM API for Fabric Capacities
Interaction with [Azure Resource Manager (ARM) REST API for Fabric capacities](https://learn.microsoft.com/rest/api/microsoftfabric/) from CLI with azure audience.

```
# list by subscription
fab:/$ api -A azure subscriptions/b1cd297b-e573-483f-ae53-1b8a08014127/providers/Microsoft.Fabric/capacities?api-version=2023-11-01

# list skus
fab:/$ api -A azure subscriptions/b1cd297b-e573-483f-ae53-1b8a08014127/providers/Microsoft.Fabric/skus?api-version=2023-11-01
```

>[See all examples](../examples.md)