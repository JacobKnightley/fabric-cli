# usage examples

Usage examples demonstrating the use of Fabric CLI commands.

### Tenants

- [Managing Capacities](#managing-capacities)
- [Managing Connections](#managing-connections)
- [Managing Gateways](#managing-gateways)
- [Managing Domains](#managing-domains)


### Workspaces

- [Managing Workspaces](#managing-workspaces)
- [Managing External Data Shares](#managing-external-data-shares)
- [Managing Managed Identities](#managing-gateways)
- [Managing Managed Private Endpoints](#managing-managed-private-endpoints)
- [Managing Spark Pools](#managing-spark-pools)


### Items

- [Managing Items](#managing-items)
- [Managing Labels](#managing-labels)
- [Managing Jobs](#managing-jobs)

### OneLake

- [Managing OneLake](#managing-onelake)
- [Managing Shortcuts](#managing-shorcuts)
- [Managing Tables](#managing-tables)

### Utils

- [Using API](#using-api) 
- [Using Auth](#using-auth) 
- [Using Config](#using-config)
- [Using Desc](#using-desc)


### Managing Permissions (ACLs) [admin]

- [Listing workspace permissions](./examples/acl_examples.md#listing-workspace-permissions)
- [Listing item permissions](./examples/acl_examples.md#listing-item-permissions)
- [Listing OneLake permissions for Lakehouse](./examples/acl_examples.md#listing-onelake-permissions-for-lakehouse)
- [Getting and querying workspace permission details](./examples/acl_examples.md#getting-workspace-permission-details)
- [Getting and querying item permission details](./examples/acl_examples.md#getting-item-permission-details)
- [Getting and querying OneLake permissions details for Lakehouse](./examples/acl_examples.md#getting-onelake-permissions-details-for-lakehouse)
- [Removing workpace permissions](./examples/acl_examples.md#removing-workpace-permissions)
- [Adding workspace permission](./examples/acl_examples.md#adding-workspace-permission)
- [Exporting get result/query to Local](./examples/acl_examples.md#exporting-get-resultquery-to-local)
- [Exporting get result/query to Lakehouse](./examples/acl_examples.md#exporting-get-resultquery-to-lakehouse)

### Managing Tenants

#### Managing Capacities

- [Navigating to a capacity](./examples/capacity_examples.md#navigating-to-a-capacity)
- [Checking if a capacity exists](./examples/capacity_examples.md#checking-if-a-capacity-exists)
- [Getting and querying capacity details](./examples/capacity_examples.md#getting-capacity-details)
- [Listing capacities](./examples/capacity_examples.md#listing-capacities)
- [Creating a capacity](./examples/capacity_examples.md#creating-a-capacity)
- [Removing a capacity](./examples/capacity_examples.md#removing-a-capacity)
- [Scaling up/down a capacity](./examples/capacity_examples.md#scaling-updown-a-capacity)
- [Starting a capacity](./examples/capacity_examples.md#starting-a-capacity)
- [Stopping a capacity](./examples/capacity_examples.md#stopping-a-capacity)
- [Assigning a capacity to a workspace](./examples/capacity_examples.md#assigning-a-capacity-to-a-workspace)
- [Unassigning a capacity from a workspace](./examples/capacity_examples.md#unassigning-a-capacity-from-a-workspace)

#### Managing Connections

- TBD

####  Managing Gateways
- TBD

####  Managing Domains

- TBD

### Managing Workspaces

- [Navigating to a workspace](./examples/workspace_examples.md#navigating-to-a-workspace)
- [Copying workspace items to another one](./examples/workspace_examples.md#copying-workspace-items-to-another-one)
- [Checking if a workspace exists](./examples/workspace_examples.md#checking-if-a-workspace-exists)
- [Exporting workspace items to Local](./examples/workspace_examples.md#exporting-workspace-items-to-local)
- [Exporting workspace items to Lakehouse](./examples/workspace_examples.md#exporting-workspace-items-to-lakehouse)
- [Getting and querying workspace details](./examples/workspace_examples.md#getting-and-querying-workspace-details)
- [Listing workspaces and items](./examples/workspace_examples.md#listing-workspaces-and-items)
- [Creating a workspace](./examples/workspace_examples.md#creating-a-workspace)
- [Moving workspace items to another one](./examples/workspace_examples.md#moving-workspace-items-to-another-one)
- [Opening a workspace in the web browser](./examples/workspace_examples.md#opening-a-workspace-in-the-web-browser)
- [Remove a workspace and underlying items](./examples/workspace_examples.md#remove-a-workspace-and-underlying-items)
- [Setting and updating workspace properties](./examples/workspace_examples.md#setting-and-updating-workspace-properties)

####  Managing External Data Shares
- TBD

####  Managing Managed Identities
- [Navigating to a managed identity]()
- [Checking if a managed identity exists]()
- [Listing managed identities]()
- [Creating a managed identity]()
- [Removing a managed identity]()

####  Managing Managed Private Endpoints
- TBD

####  Managing Spark Pools
- [Navigating to a Spark pool](./examples/sparkpool_examples.md#navigating-to-a-spark-pool)
- [Checking if a Spark pool exists](./examples/sparkpool_examples.md#checking-if-a-spark-pool-exists)
- [Getting and querying Spark pool details](./examples/sparkpool_examples.md#getting-and-querying-spark-pool-details)
- [Listing Spark pools](./examples/sparkpool_examples.md#listing-spark-pools)
- [Creating a Spark pool](./examples/sparkpool_examples.md#creating-a-spark-pool)
- [Removing a Spark pool](./examples/sparkpool_examples.md#removing-a-spark-pool)
- [Setting and updating Spark pool properties](./examples/sparkpool_examples.md#setting-and-updating-spark-pool-properties)

### Managing Items

- [Navigating to an item]()
- [Copying an item to a workspace]()
- [Checking if an item exists]()
- [Exporting an item to Local]()
- [Exporting an item to Lakehouse]()
- [Getting and querying item details]()
- [Importing an item (from Local) to a workspace]()
- [Listing item folders, shortcuts, tables, files and underlying elements]()
- [Creating items]()
    - TBD
- [Moving an item to a workspace]()
- [Opening an item in the web browser]()
- [Removing an item]()
- [Setting item properties]()
    - TBD

#### Managing Labels [admin]
- [Setting up labels local definition for CLI](./examples/label_examples.md#setting-up-labels-local-definition-for-cli)
- [Adding a sensitivity label to an item](./examples/label_examples.md#adding-a-sensitivity-label-to-an-item)
- [Removing a sensitivity label from an item](./examples/label_examples.md#removing-a-sensitivity-label-from-an-item)

#### Managing Jobs
- TBD (Jorge)


### Managing OneLake
- TBD

#### Managing Shorcuts
- TBD

#### Managing Tables
- [Checking Delta table schema]()
- [Loading parquet/csv data into a Lakehouse Delta table]()
- [Optimizing Lakehouse Delta tables]()
- [Vacuuming Lakehouse Delta tables]()

### CLI Utils

####  Using API
- TBD

####  Using Auth
- TBD

####  Using Config
- TBD

####  Using Desc
- TBD