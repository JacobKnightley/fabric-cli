# Spark pool examples

Dot element: `.sparkpools`

### Navigating to a Spark pool
Navigate to a Spark pool using `cd` command. Spark pools are included in `.sparkpools` within a workspace. You can use relative and absolute paths based on current context.

```
# use absolute path
fab:/ws1.Workspace$ cd /ws1.Workspace/.sparkpools
* Switched to '.sparkpools'

# use relative path
fab:/ws1.Workspace/.sparkpools$ cd pool1.SparkPool
* Switched to 'pool1.SparkPool'
```

### Checking if a Spark pool exists
Check if a Spark pool exists. Using exists on `.sparkpools` has no effect.

```
fab:/ws1.Workspace/.sparkpools$ exists pool1.SparkPool
* true

fab:/ws1.Workspace/.sparkpools$ exists pool1_.SparkPool
* false
```

### Getting and querying Spark pool details
Retrieve and query Spark pool details with `-q` (JMESPath query).

```
fab:/ws1.Workspace/.sparkpools$ get pool1.SparkPool

fab:/ws1.Workspace/.sparkpools$ get pool1.SparkPool -q . -o /tmp
```

### Listing Spark pools
List existing Spark pools, including details with `-l`.

```
fab:/ws1.Workspace/.sparkpools$ ls

fab:/ws1.Workspace/.sparkpools$ ls -l
```

### Creating a Spark pool
Create a Spark pool. Use `nodeSize`, `autoScale.maxNodeCount` and `autoScale.minNodeCount` to configure the pool (default: Small single node).

```
fab:/ws1.Workspace/.sparkpools$ create pool2.SparkPool

fab:/ws1.Workspace/.sparkpools$ create pool3.SparkPool -P nodeSize=Medium,autoScale.minNodeCount=1,autoScale.maxNodeCount=3
```

### Removing a Spark pool
Remove a Spark pool. Use `-f` to force.

```
fab:/ws1.Workspace/.sparkpools$ rm pool2.SparkPool

fab:/ws1.Workspace/.sparkpools$ rm pool3.SparkPool -f
```

### Setting and updating Spark pool properties
Set Spark pool `name`, `nodeSize`, `autoScale.enabled`, `autoScale.minNodeCount` or `autoScale.maxNodeCount`. Use `-f` to force.

```
TBD
```