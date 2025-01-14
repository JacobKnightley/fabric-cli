# api examples

Supported commands: `api -h`

- [Interacting with Fabric API](#interacting-with-fabric-api)
- [Interactive with OneLake API](#interacting-with-onelake-api)

### Interacting with Fabric API
Interact with OneLake API from CLI. See supported flags [here](../cheatsheet.md#fab-api).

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
Interact with OneLake API from CLI using the storage audience.

```
# get content from Lakehouse /Files section
fab:/$ api -A storage ws1/lh1.Lakehouse/Files?resource=filesystem&recursive=false

# using params
fab:/$ api -A storage ws1/lh1.Lakehouse/Files -P resource=filesystem,recursive=false --show_headers
```


>[See all examples](../examples.md)