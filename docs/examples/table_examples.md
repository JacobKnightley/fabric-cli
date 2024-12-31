# table examples

Supported commands: `table -h`

- [Checking Delta table schema]()
- [Loading parquet/csv data into a Lakehouse Delta table]()
- [Optimizing Lakehouse Delta tables]()
- [Vacuuming Lakehouse Delta tables]()

### Checking Delta table schema
Display the schema of a Delta table in `.Lakehouse`, `.Warehouse`, `.MirroredDatabase`, `.SQLDatabase`, `.SemanticModel` (requires enable), and `.KQLDatabase` (requires enable).


```
fab:/ws1.Workspace$ table schema lh1.Lakehouse/Tables/dbo/locations

fab:/ws1.Workspace$ table schema wh1.Warehouse/Tables/dbo/locations

fab:/ws1.Workspace$ table schema mir1.MirroredDatabase/Tables/dbo/locations

fab:/ws1.Workspace$ table schema sql1.SQLDatabase/Tables/dbo/locations

fab:/ws1.Workspace$ table schema sm1.SemanticModel/Tables/locations

fab:/ws1.Workspace$ table schema eh1.KQLDatabase/Tables/locations
```


### Loading parquet/csv data into a Lakehouse Delta table
Load data into a table in the Lakehouse. TBD

```
TBD
```

### Optimizing Lakehouse Delta tables
Optimize a Delta table in the Lakehouse.

```
# run table optimize compaction
fab:/ws1.Workspace/lh1.Lakehouse$ table optimize Tables/tdelta

# run table optimize with vorder and zorder
fab:/ws1.Workspace/lh1.Lakehouse$ table optimize Tables/tdelta --vorder --zorder col1,col2
```

### Vacuuming Lakehouse Delta tables
Vacuum a Delta table in the Lakehouse by removing old files.

```
# vacuum a table (defaul 7 days)
fab:/ws1.Workspace/lh1.Lakehouse$ table vacuum Tables/tdelta

# vacuum a table, custom retention period in hours
fab:/ws1.Workspace/lh1.Lakehouse$ table vacuum Tables/tdelta --retain_n_hours 182
```