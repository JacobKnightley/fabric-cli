# job examples

Supported commands: `job -h`

- [Running Jobs Synchronously](#running-jobs)
- [Running Jobs Asynchronously](#start-jobs)
- [Running Jobs with Parameters](#running-jobs-with-parameters)
- [Running Notebooks with custom configuration](#running-notebooks)
- [Running Pipelines with custom configuration](#running-pipelines)
- [Running Table Maintennce Jobs with custom configuration](#running-table-maintenance-jobs)
- [Running Spark Job Definitions with custom configuration](#running-spark-job-definitions)
- [Running Table Maintenance Jobs](#running-table-maintenance-jobs)
- [List Job Runs](#list-job-runs)
- [Get the Status of a Job Instance](#get-the-status-of-a-job-instance)
- [Cancel a Job Instance](#cancel-job-instance)
- [Schedule a Job](#schedule-a-job)
- [Update a Job Schedule](#update-a-job-schedule)
- [List Schedule Job Runs](#list-schedule-job-runs)
- [Get the Status of a Job Schedule](#get-the-status-of-a-job-schedule)
- [Cancel Schedule Job Run](#cancel-schedule-job-run)


### Running Jobs
Run synchronous jobs, waiting for them to finish.

```
fab:/$ job run ws1.workspace/nb1.Notebook 

fab:/$ job run ws1.workspace/dp1.DataPipeline

fab:/$ job run ws1.workspace/sjd1.SparkJobDefinition
```

### Start Jobs
Run asynchronous jobs, without waiting for it to finish.

```
fab:/$ job start ws1.workspace/nb1.Notebook 

fab:/$ job start ws1.workspace/dp1.DataPipeline

fab:/$ job start ws1.workspace/sjd1.SparkJobDefinition
```

### Running Jobs with parameters
Run Notebook or Data Pipeline jobs using parameters (-P).

| Item | Supported Parameter Types |
|------|---------------------------|
| Notebooks | `string`, `int`, `float` and `bool` |
| Data Pipelines | `string`, `int`, `float`, `bool`, `object`, `array` and `secureString`|

```
fab:/$ job run ws1.workspace/nb1.Notebook -P string_param:string=new_value

fab:/$ job run ws1.workspace/nb1.Notebook -P int_param:int=10,float_param:float=0.1234,bool_param:bool=true

fab:/$ job run ws1.workspace/dp1.DataPipeline -P string_param:string=new_value,int_param:int=10,float_param:float=0.1234,bool_param:bool=true",

fab:/$ job run ws1.workspace/dp1.DataPipeline -P obj_param:object={"key":{"key":2},"key":"value"},array_param:array=[1,2,3],secstr_param:secureString=secret
```


### Running Notebooks
Run synchronous or asynchronous notebook jobs, optionally using config (-C) in combination with parameters (-P) or input (-i). 

Input option is incompatible with either config or parameters.

The following examples showcase how to provide both parameters and custom configuration that overwrites notebook default values, like spark config values, default lakehouse, spark pool and environment.

```
fab:/$ job run ws1.workspace/nb1.Notebook --input {"parameters": {"string_param": {"type": "string", "value": "new_value"}}, "configuration": {"conf":{"spark.conf1": "value"}}}

fab:/$ job run ws1.workspace/nb1.Notebook --input ./input_file.json

fab:/$ job start ws1.workspace/nb1.Notebook --conf ./config_file.json

fab:/$ job start ws1.workspace/nb1.Notebook --conf { "conf":{"spark.conf1": "value"}, "environment": { "id": "<environment_id>", "name": "<environment_name>" } }

fab:/$ job run ws1.workspace/nb1.Notebook --conf { "defaultLakehouse": { "name": "<lakehouse-name>", "id": "<lakehouse-id>", "workspaceId": "<(optional) workspace-id-that-contains-the-lakehouse>" }}

fab:/$ job start ws1.workspace/nb1.Notebook --conf { "defaultLakehouse": { "name": "<lakehouse-name>", "id": "<lakehouse-id>" }, "useStarterPool": false, "useWorkspacePool": "<workspace-pool-name>" }

fab:/$ job run ws1.workspace/nb1.Notebook -P string_param:string=new_value --conf {"environment": { "id": "<environment_id>", "name": "<environment_name>" }}
```

For more details, check the [official-docs](https://learn.microsoft.com/en-us/fabric/data-engineering/notebook-public-api#run-a-notebook-on-demand) on the Notebook Public API


### Running Pipelines

```
$ job start ws1.workspace/pip1.DataPipeline --input {"parameters": {"string_param": "new_value", "int_param": 10}}

$ job run ws1.workspace/pip1.DataPipeline --input {"parameters": {"float_param": 0.1234, "bool_param": true, "obj_param": {"key": "value"}, "array_param": [1, 2, 3], "secstr_param": "secret"}}
```

For more details, check the [official-docs](https://learn.microsoft.com/en-us/fabric/data-factory/pipeline-rest-api#run-on-demand-item-job) on the Pipeline Public API

### Running Spark Job Definitions

```
$ job run ws1.workspace/sjd1.SparkJobDefinition
```


### Running Table Maintenance Jobs

The following showcase how to run a maintenance job in a table within a Lakehouse. You can trigger an optimize and/or a vacuum operation, following the examples.

For a more user friendly experience about table maintenance, check the [Managing Tables](./table_examples.md) usage examples for optimizing and vacuuming.

```
$ job run ws1.workspace/lh1.Lakehouse -i {'tableName': 'orders', 'optimizeSettings': {'vOrder': true, 'zOrderBy': ['account_id']}, 'vacuumSettings': {'retentionPeriod': '7.01:00:00'}}

$ job run ws1.workspace/lh1.Lakehouse -i {'tableName': 'orders', 'optimizeSettings': {'vOrder': true, 'zOrderBy': ['account_id']}}

$ job run ws1.workspace/lh1.Lakehouse -i {'tableName': 'orders', 'vacuumSettings': {'retentionPeriod': '7.01:00:00'}}
```


### List Job Runs
Listing job runs of an item:
```
fab:/$ job run-list ws1.workspace/nb1.Notebook
```


### Get the Status of a Job Instance
Getting the status of a job instance of an item, with `--id`:
```
fab:/$ job run-status ws1.workspace/nb1.Notebook --id 3cf84ce6-3706-4017-a68f-e26b9ca3238c
```


### Cancel Job Instance
Cancelling an job instance of an item, with `--id`:
```
fab:/$ job run-cancel ws1.workspace/nb1.Notebook --schedule
```


### Schedule a Job
Schedule a job for an item. Unless explicitly specified, schedules are created in a disabled state.

Set up pipeline schedule to run every 10 minutes and enable it
```
fab:/$ job run-sch pip1.datapipeline --type cron --interval 10 --start 2024-11-15T09:00:00 --end 2024-12-15T10:00:00Z --enable
```
Set up pipeline schedule to run every day at 10:00 and 16:00 (disabled by default)
```
fab:/$ job run-update pip1.datapipeline --id <schedule_id> --type daily --interval 10:00,16:00 --start 2024-11-15T09:00:00 --end 2024-12-16T10:00:00Z
```
Set up pipeline schedule to run every Monday and Friday at 10:00 and 16:00, disabled by default
```
fab:/$ job run-sch pip1.datapipeline --type weekly --interval 10:00,16:00 --days Monday,Friday --start 2024-11-15T09:00:00 --end 2024-12-16T10:00:00Z
```
Set up pipeline schedule with custom input
```
fab:/$ job run-sch pip1.datapipeline --input {'enabled': true, 'configuration': {'startDateTime': '2024-04-28T00:00:00', 'endDateTime': '2024-04-30T23:59:00', 'localTimeZoneId': 'Central Standard Time', 'type': 'Cron', 'interval': 10}}
```


### Update a Job Schedule
Schedule a job for an item:
Disable pipeline schedule
```
fab:/$ job run-update pip1.datapipeline --id <schedule_id> --disabled
```
Update pipeline schedule to run every 10 minutes and enable it
```
fab:/$ job run-update pip1.datapipeline --id <schedule_id> --type cron --interval 10 --start 2024-11-15T09:00:00 --end 2024-12-15T10:00:00Z --enable
```
Update pipeline schedule to run every day at 10:00 and 16:00 (maintain the existing enabled state)
```
fab:/$ job run-update pip1.datapipeline --id <schedule_id> --type daily --interval 10:00,16:00 --start 2024-11-15T09:00:00 --end 2024-12-16T10:00:00Z
```
Update pipeline schedule to run every Monday and Friday at 10:00 and 16:00 and enable it
```
fab:/$ job run-update pip1.datapipeline --id <schedule_id> --type weekly --interval 10:00,16:00 --days Monday,Friday --start 2024-11-15T09:00:00 --end 2024-12-16T10:00:00Z --enable
```
Update pipeline schedule with custom input
```
fab:/$ job run-update pip1.datapipeline --id <schedule_id> --input {'enabled': true, 'configuration': {'startDateTime': '2024-04-28T00:00:00', 'endDateTime': '2024-04-30T23:59:00', 'localTimeZoneId': 'Central Standard Time', 'type': 'Cron', 'interval': 10}}
```

### List Schedule Job Runs
Listing scheduled job runs of an item specifying the `--schedule` flag:
```
fab:/$ job run-list ws1.workspace/nb1.Notebook --schedule
```


### Get the Status of a Job Schedule
Get the status of an schedule job of an item, providing the schedule id with `--id` and the `--schedule` flag.
```
fab:/$ job run-status ws1.workspace/nb1.Notebook --id 2cf34ce6-3706-4347-a68f-e26b9ca3567n --schedule
```


### Cancel Schedule Job Run
Cancelling a schedule job of an item, providing the schedule id with `--id` and the `--schedule` flag.
Cancelling a schedule job disables it, same behaviour as running the update command with `--disable` flag.
```
fab:/$ job run-cancel ws1.workspace/nb1.Notebook --id 2cf34ce6-3706-4347-a68f-e26b9ca3567n --schedule
```

>[See all examples](../examples.md)
