# workspace examples

Type: `.Workspace`

Supported commands: `desc .Workspace`

- [Navigating to a workspace](#navigating-to-a-workspace)
- [Copying workspace items to another one](#copying-workspace-items-to-another-one)
- [Checking if a workspace exists](#checking-if-a-workspace-exists)
- [Exporting workspace items to Local](#exporting-workspace-items-to-local)
- [Exporting workspace items to Lakehouse](#exporting-workspace-items-to-lakehouse)
- [Getting and querying workspace details](#getting-and-querying-workspace-details)
- [Listing workspaces and items](#listing-workspaces-and-items)
- [Creating a workspace](#creating-a-workspace)
- [Moving workspace items to another one](#moving-workspace-items-to-another-one)
- [Opening a workspace in the web browser](#opening-a-workspace-in-the-web-browser)
- [Remove a workspace and underlying items](#remove-a-workspace-and-underlying-items)
- [Setting and updating workspace properties](#setting-and-updating-workspace-properties)
- [Managing workspace permissions](#managing-workspace-permissions)

### Navigating to a workspace
Navigate to a workspace using the `cd` command. You can use relative or absolute paths based on current context.

```
# use absolute path
fab:/ws1.Workspace/lh1.Lakehouse$ cd /ws1.workspace
* Switched to 'ws1.Workspace'

# use relative path
fab:/ws1.Workspace/lh1.Lakehouse$ cd ../../ws1.Workspace
* Switched to 'ws1.Workspace'
```

### Copying workspace items to another one
Copy items from one workspace to another. Only [items supported by export](./item_examples.md#exporting-an-item-to-local) (incl definition) are included. Only works in `fab_mode = interactive`. Use `-f` to force.

```
# copy items from one workspace to another one
fab:/$ cp ws1.Workspace ws2.Workspace
```

### Checking if a workspace exists
Check if workspace exists.

```
fab:/$ exists ws1.Workspace
* true

fab:/$ exists ws1_.Workspace
* false
```

### Exporting workspace items to Local
Export items from a workspace to local. Only items with supporting definitions are included. See [items supported by export](./item_examples.md#exporting-an-item-to-local). Only works in `fab_mode = interactive`. Use `-f` to force.

```
fab:/$ export ws1.Workspace -o /tmp
```

### Exporting workspace items to Lakehouse
Export items from a workspace to local. Only items with supporting definitions are included. See [items supported by export](./item_examples.md#exporting-an-item-to-lakehouse). Only works in `fab_mode = interactive`. Use `-f` to force.

```
fab:/$ export ws1.Workspace -o /ws1.Workspace/lh1.Lakehouse/Files
```

### Getting and querying workspace details
Retrieve and query workspace details with `-q` (JMESPath query). Output to Local or Lakehouse with `-o`.

```
fab:/$ get ws1.Workspace

fab:/$ get ws1.Workspace -q sparkSettings

fab:/$ get ws1.Workspace -q sparkSettings -o /tmp
```
### Listing workspaces and items
List workspaces and workspace items. Use `-l` for details and `-a` to include hidden elements.

At tenant level `-a` shows:

-  [`.capacities`](./capacity_examples.md) 
-  [`.connections`](./connection_examples.md) 
-  [`.domains`](./domain_examples.md) 
-  [`.gateways`](./gateway_examples.md) 

At the workspace level `-a` exposes:

-  [`.externaldatashares`](./externaldatashare_examples.md) 
-  [`.managedidentities`](./managedidentity_examples.md) 
-  [`.managedprivateendpoints`](./managedprivateendpoint_examples.md) 
-  [`.sparkpools`](./sparkpool_examples.md)

```
# listing workspaces
fab:/$ ls 
fab:/$ ls -l
fab:/$ ls -l -a

# listing workspace items
fab:/$ ls ws1.Workspace
fab:/$ ls ws1.Workspace -l
fab:/$ ls ws1.Workspace -l -a
```
Note: to keep those elements always visible, set `config set fab_show_hidden true`, eliminating the need for `-a`.

### Creating a workspace
Create a workspace. Use `capacityName` to specify capacity (default: CLI-configured capacity).

```
fab:/$ create ws2.workspace

fab:/$ create ws3.workspace -P capacityName=capac1
```

### Moving workspace items to another one
Move items from one workspace to another. Only [items supported by export]() (incl definition) are included. Only works in `fab_mode = interactive`. Use `-f` to force.

```
# move items from one workspace to another one
fab:/$ mv ws1.Workspace ws2.Workspace
```

### Opening a workspace in the web browser
Open a workspace in the web browser.

```
fab:/$ open ws1.Workspace
Opening 'ws1.Workspace' in the web browser...
```

### Remove a workspace and underlying items
Remove a workspace and its items. Use `-f` to delete all; without `-f`, select items to remove.

```
fab:/$ rm ws1.Workspace

fab:/$ rm ws1.Workspace -f
```

### Setting and updating workspace properties
Set workspace `name`, `description` or `sparkSettings`. Use `-f` to force.

```
# update name
fab:/$ set ws2.Workspace -q displayName -i ws2r

# update description
fab:/$ set ws2r.Workspace -q description -i "New description"

# update sparkSettings - runtime version
fab:/$ set ws2r.Workspace -q sparkSettings.environment.runtimeVersion -i 1.2 -f
```

### Managing workspace permissions
For workspace permissions, see [using ACL for permission management](../examples/acl_examples.md).

>[See all examples](../examples.md)