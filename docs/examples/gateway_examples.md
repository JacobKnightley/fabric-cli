# gateway examples

Type: `.Gateway`

Supported commands: `fab desc .Gateway`

- [Navigating to a gateway](#navigating-to-a-gateway)
- [Checking if a gateway exists](#checking-if-a-gateway-exists)
- [Getting and querying gateway details](#getting-and-querying-gateway-details)
- [Listing gateways](#listing-gateways)
- [Creating a gateway](#creating-a-gateway)
- [Removing a gateway](#removing-a-gateway)
- [Setting and updating gateway properties](#setting-and-updating-gateway-properties)

Permissions:
- [Getting and querying gateway permissions](#getting-and-querying-gateway-permissions)
- [Listing gateway permissions](#listing-gateway-permissions)

### Navigating to a gateway
Navigate to a gateway using `cd` command. Gateways are included in `.gateways`. You can use relative and absolute paths based on current context.

```
# use absolute path
fab:/ws1.Workspace$ cd /.gateways
* Switched to '.gateways'

# use relative path
fab:/ws1.Workspace$ cd ../.gateways/gw1.Gateway
* Switched to 'gw1.Gateway'
```

### Checking if a gateway exists
Verify if a gateway exists. Using exists on `.gateways` has no effect.

```
fab:/$ exists .gateways/gw1.Gateway
* true

fab:/$ exists .gateways/gw1_.Gateway
* false
```

### Getting and querying gateway details
Retrieve and query gateway details with `-q` ([JMESPath](https://jmespath.org/) query).

```
# get JSON properties
fab:/$ get .gateways/gw1.Gateway

# query using JMESPath
fab:/$ get .gateways/gw1.Gateway -q . -o /tmp
```

### Listing gateways
List existing gateways and their details using `-l`.

```
fab:/$ ls .gateways
fab:/$ ls .gateways -l
```

### Creating a gateway
Create a gateway synchronously. Use optional parameters with `-P` as needed; defaults apply if unspecified — see [config set](./config_examples.md#setting-a-configuration-setting).

- Required params: `capacity|capacityId`, `virtualNetworkName`, `subnetName`.

- Optional params:  `inactivityMinutesBeforeSleep` (default: 30), `numberOfMemberGateways` (default: 1), `resourceGroupName`, `subscriptionId`.

```
# use only required params
fab:/$ create .gateways/conn2.Connection -P capacity=mycapacityname,virtualNetworkName=west-us-2-fabric-test-vnet,subnetName=vnet-gateway

# inline params
fab:/$ create .gateways/conn4.Connection -P capacity=mycapacityname,resourceGroupName=my-rg,subscriptionId=25bdf70e-..f192,virtualNetworkName=fabric-vnet-name,subnetName=fabric-subnet-name,inactivityMinutesBeforeSleep=60,numberOfMemberGateways=2,
```

> **Note**: If `resourceGroupName` and `subscriptionId`are not provided, the CLI will use the users Azure credentials to search for them using the provided vnet/subnet names.

> **Important**: Before creating a VNet Gateway, be sure to check all necessary requirements. Amongst them you should check that the feature is suported in your region and that the subnet follows all requirements and its properly delegated. Check the [documentation](https://learn.microsoft.com/en-us/data-integration/vnet/create-data-gateways) for more information.

### Removing a gateway
Remove a gateway synchronously. Use `-f` to force.

```
fab:/$ rm .gateways/gw1.Gateway
fab:/$ rm .gateways/gw2.Gateway -f
```

### Setting and updating gateway properties
Modify the gateway properties. Use `-f` to force. Properties are case sensitive.

<!--
```
# change capacity
fab:/$ set .gateways/gw1.Gateway -q capacityId -i "c917fb7f-5ccd-4c82-941e-50f427e82c1b"
! Modifying properties may lead to unintended consequences
? Are you sure? Yes
Setting new property for 'gw1.Gateway'...
* Gateway updated
-->
```
# change display name
fab:/$ set .gateways/gw1.Gateway -q displayName -i "RenamedGateway"
! Modifying properties may lead to unintended consequences
? Are you sure? Yes
Setting new property for 'gw1.Gateway'...
* Gateway updated
```

### Getting and querying gateway permissions
Retrieve and query gateway permissions with `-q` ([JMESPath](https://jmespath.org/) query). Output the result to a local path or `Lakehouse/Files` with `-o`.

```
# get JSON properties
fab:/$ acl get .gateways/gw1.Gateway

# query using JMESPath
fab:/$ acl get .gateways/gw1.Gateway -q [*].principal

# export JMESPath query result
fab:/$ acl get .gateways/gw1.Gateway -q [*].principal -o /tmp 

# export to lakehouse using absolute path
fab:/$ cd .gateways/gw1.Gateway
* Switched to 'gw1.Gateway'
fab:/.gateways/gw1.Gateway$ acl get . -q [*].principal -o /ws1.Workspace/lh1.Lakehouse/Files
```

### Listing gateway permissions
List gateway permissions and their details using `-l`.

```
fab:/$ acl ls .gateways/gw1.Gateway
fab:/$ acl ls .gateways/gw1.Gateway -l
```

<!--
### Sharing the gateway
Grant gateway permission to a user, service principal, or security group. Use the `objectId` with `-I`.  Use `-f` to force.

```
fab:/$ acl set .gateways/gw1.Gateway -I 682afd0b-b419-4f7d-aa9b-937192d00241 -R ConnectionCreator
fab:/$ acl set .gateways/gw1.Gateway -I 682afd0b-b419-4f7d-aa9b-937192d00241 -R ConnectionCreatorWithResharing -f
fab:/$ acl set .gateways/gw1.Gateway -I 682afd0b-b419-4f7d-aa9b-937192d00241 -R Admin -f
```

### Removing gateway permissions
Remove a user, service principal or security group from a gateway. Use the user email, security group name, `clientId`, or `objectId` with `-I`. Use `-f` to force.

```
# remove identity
fab:/$ acl rm gw1.Gateway -I 682afd0b-b419-4f7d-aa9b-937192d00241
```
-->

>[See all examples](../examples.md)
