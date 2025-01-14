# acl examples

Supported commands: `acl -h`

- [Listing workspace permissions](#listing-workspace-permissions)
- [Listing item permissions](#listing-item-permissions)
- [Listing OneLake permissions for Lakehouse](#listing-onelake-permissions-for-lakehouse)
- [Getting and querying workspace permission details](#getting-workspace-permission-details)
- [Getting and querying item permission details](#getting-item-permission-details)
- [Getting and querying OneLake permissions details for Lakehouse](#getting-onelake-permissions-details-for-lakehouse)
- [Removing workpace permissions](#removing-workpace-permissions)
- [Adding workspace permission](#adding-workspace-permission)
- [Exporting get result/query to Local](#exporting-get-resultquery-to-local)
- [Exporting get result/query to Lakehouse](#exporting-get-resultquery-to-lakehouse)

### Listing workspace permissions
List workspace permissions, including details with `-l`.

```
fab:/$ acl ls ws1.workspace

fab:/$ acl ls ws1.workspace -l
```

### Listing item permissions
List item permissions, including details with `-l`.

```
fab:/$ acl ls ws1.workspace/lh1.lakehouse

fab:/$ acl ls ws1.workspace/lh1.lakehouse -l
```

### Listing OneLake permissions for Lakehouse
Manage OneLake RBAC permissions for Lakehouse, including details with `-l`. All paths are always returned.

```
fab:/$ acl ls ws1.workspace/lh1.lakehouse/Files

fab:/$ acl ls ws1.workspace/lh1.lakehouse/Files -l
```

### Getting workspace permission details
Retrieve and query workspace permissions with `-q` (JMESPath query).

```
fab:/$ acl get ws1.workspace

fab:/$ acl get ws1.workspace -q [*].principal
```

### Getting item permission details
Retrieve and query workspace permissions with `-q` (JMESPath query).

```
fab:/$ acl get ws1.workspace/lh1.lakehouse

fab:/$ acl get ws1.workspace/lh1.lakehouse -q [*].principal
```

### Getting OneLake permissions details for Lakehouse
Retrieve and query OneLake RBAC permissions with `-q` (JMESPath query).


```
fab:/$ acl get ws1.workspace/lh1.lakehouse/Files

fab:/$ acl get ws1.workspace/lh1.lakehouse/Files -q [].members
```

### Removing workpace permissions
Remove a user, service principal or security group from a workspace. Use the user email, security group name, `clientId`, or `objectId` with `-I`. Use `-f` to force.

```
fab:/$ acl rm ws1.workspace -I fabgroup1 -f

fab:/$ acl rm ws1.workspace -I fab@microsoft.com
```

### Adding workspace permission
Add a workspace permission to a user, service principal or security group. Use the `objectId` with `-I`.  Use `-f` to force.

```
fab:/$ acl set ws1.workspace -I 45376d08-6d94-4875-89e9-ec4020ee4830 -R contributor -f

fab:/$ acl set ws1.workspace -I 45376d08-6d94-4875-89e9-ec4020ee4830 -R viewer
```

### Exporting get result/query to Local
Export JMESPath query results to a local directory.

```
fab:/$ acl get ws1.workspace/lh1.lakehouse -o /tmp

fab:/$ acl get ws1.workspace -q [*].principal -o /tmp 
```

### Exporting get result/query to Lakehouse
Export JMESPath query results to a Lakehouse. Lakehouse path can be absolute or relative. Use the `/Files` section.

```
# using absolute path
fab:/$ acl get ws1.workspace/lh1.lakehouse -o /ws1.workspace/lh1.lakehouse/Files

# using relative path
fab:/$ cd ws1.workspace
* Switched to 'ws1.Workspace'
fab:/ws1.Workspace$ acl get . -q [*].principal -o lh1.lakehouse/Files
```

>[See all examples](../examples.md)