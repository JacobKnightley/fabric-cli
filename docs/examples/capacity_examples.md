# capacity examples

Type: `.Capacity`

Supported commands: `fab desc .Capacity`

- [Navigating to a capacity](#navigating-to-a-capacity)
- [Checking if a capacity exists](#checking-if-a-capacity-exists)
- [Getting and querying capacity details](#getting-and-querying-capacity-details)
- [Listing capacities](#listing-capacities)
- [Creating a capacity](#creating-a-capacity)
- [Removing a capacity](#removing-a-capacity)
- [Scaling up/down a capacity](#scaling-updown-a-capacity)
- [Starting a capacity](#starting-a-capacity)
- [Stopping a capacity](#stopping-a-capacity)
- [Assigning a capacity to a workspace](#assigning-a-capacity-to-a-workspace)
- [Unassigning a capacity from a workspace](#unassigning-a-capacity-from-a-workspace)

### Navigating to a capacity
Navigate to a capacity using `cd` command. Capacities are included in `.capacities`. You can use relative and absolute paths based on current context.

```
# use absolute path
fab:/ws1.Workspace$ cd /.capacities
* Switched to '.capacities'

# use relative path
fab:/ws1.Workspace$ cd ../.capacities/capac1.Capacity
* Switched to 'capac1.Capacity'
```

### Checking if a capacity exists
Verify if a capacity exists. Using exists on `.capacities` has no effect.

```
fab:/$ exists .capacities/capac1.Capacity
* true

fab:/$ exists .capacities/capac1_.Capacity
* false
```

### Getting and querying capacity details
Retrieve and query capacity details with `-q` ([JMESPath](https://jmespath.org/) query). Output the result to a local path or `Lakehouse/Files` with `-o`. It works with F SKUs.

```
# get JSON properties
fab:/$ get .capacities/capac1.Capacity

# query using JMESPath
fab:/$ get .capacities/capac1.Capacity -q . -o /tmp
```

### Listing capacities
List existing capacities and their details using `-l`.

```
fab:/$ ls .capacities
fab:/$ ls .capacities -l
```

### Creating a capacity
Create a capacity synchronously. Use optional parameters with `-P` as needed; defaults apply if unspecified — see [config set](./config_examples.md#setting-a-configuration-setting).

- Optional params: `sku` (default: F2), `admin`, `location`, `resourceGroup`, `subscriptionId`. Parameters are case insensitive.

```
# use default config
fab:/$ create .capacities/capac2.Capacity

# specify sku
fab:/$ create .capacities/capac3.Capacity -P sku=F4

# inline params
fab:/$ create .capacities/capac4.Capacity -P sku=F2,admin=fabcli@microsoft.com,location=westeurope,resourcegroup=rg-fab-cli,subscriptionid=b1cd297b-e573-483f-ae53-1b8a08014120
```

### Removing a capacity
Remove a capacity synchronously. Use `-f` to force.

```
fab:/$ rm .capacities/capac2.Capacity
fab:/$ rm .capacities/capac3.Capacity -f
```

### Scaling up/down a capacity
Scale capacity up or down. Use `-f` to force. Properties are case sensitive.

```
fab:/$ set .capacities/capac1.Capacity -q sku.name -i F4
! Modifying properties may lead to unintended consequences
? Are you sure? Yes
Setting new property for 'capac1.Capacity'...
* Capacity updated
```

### Starting a capacity
Start a capacity synchronously. Use `-f` to force.

```
fab:/$ start .capacities/capac1.Capacity
? Are you sure? Yes
Starting 'capac1.Capacity'...
* 'capac1.Capacity' started

fab:/$ start .capacities/capac1.Capacity -f
! Executing force start
Starting 'capac1.Capacity'...
* 'capac1.Capacity' started
```

### Stopping a capacity
Stop a capacity synchronously. Use `-f` to force.

```
fab:/$ stop .capacities/capac1.Capacity
? Are you sure? Yes
Stopping 'capac1.Capacity'...
* 'capac1.Capacity' stopped

fab:/$ stop .capacities/capac1.Capacity -f
! Executing force stop
Stopping 'capac1.Capacity'...
* 'capac1.Capacity' stopped
```

### Assigning a capacity to a workspace
Assign an active capacity to a workspace with `-W`. Use `-f` to force. Note that capacity must reside in the default tenant region for assignment.

```
fab:/$ assign .capacities/capac1.Capacity -W ws1.Workspace -f
```

### Unassigning a capacity from a workspace
Unassign a capacity from a workspace with `-W`. Use `-f` to force. You will get a `WorkspaceItemsCanNotBeUnassignedFromCapacity` if the workspace contains items.

```
fab:/$ unassign .capacities/capac1.Capacity -W ws1.Workspace -f
```

>[See all examples](../examples.md)