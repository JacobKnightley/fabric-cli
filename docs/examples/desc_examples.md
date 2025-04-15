# desc examples

Supported commands: `fab desc -h`

- [Checking commands supported for a non-item element (using extension)](#checking-commands-supported-for-a-non-item-element-using-extension)
- [Checking commands supported for a non-item element (using existing element path)](#checking-commands-supported-for-a-non-item-element-using-existing-element-path)
- [Checking commands supported for an item (using extension)](#checking-commands-supported-for-an-item-using-extension)
- [Checking commands supported for an item (using existing item path)](#checking-commands-supported-for-an-item-using-existing-item-path)


### Checking commands supported for a non-item element (using extension)
Checking command support for `.Capacity`. Case insensitive.

```
fab:/$ desc .capacity
```

Available non-item elements:
  - `.Capacity`
  - `.Connection`
  - `.Domain`
  - `.ExternalDataShare`
  - `.Gateway`
  - `.ManagedIdentity`
  - `.ManagedPrivateEndpoint`
  - `.SparkPool`
  - `.Workspace`


### Checking commands supported for a non-item element (using existing path)
Checking command support for an existing element. Use relative or absolute paths.


```
fab:/$ desc /.capacities/capac1.Capacity
```

### Checking commands supported for an item (using extension)
Checking command support for `.Notebook`. Case insensitive.


```
fab:/$ desc .notebook
```

Available items:
  - `.CopyJob`
  - `.Dashboard`
  - `.DataPipeline`
  - `.Datamart`
  - `.Environment`
  - `.Eventhouse`
  - `.Eventstream`
  - `.GraphQLApi`
  - `.KQLDashboard`
  - `.KQLDatabase`
  - `.KQLQueryset`
  - `.Lakehouse`
  - `.MLExperiment`
  - `.MLModel`
  - `.MirroredDatabase`
  - `.MirroredWarehouse`
  - `.MountedDataFactory`
  - `.Notebook`
  - `.PaginatedReport`
  - `.Reflex`
  - `.Report`
  - `.SQLDatabase`
  - `.SQLEndpoint`
  - `.SemanticModel`
  - `.SparkJobDefinition`
  - `.VariableLibrary`
  - `.Warehouse`


### Checking commands supported for an item (using existing item path)
Checking command support for an existing element. Use relative or absolute paths.

```
fab:/$ desc /ws1.Workspace/nb1.Notebook
```

>[See all examples](../examples.md)