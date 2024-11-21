# usage examples

NOTE: THIS IS WORK IN PROGRESS. DON'T USE IT.

In this section you can find out examples on the different Core and Resource commands. 

## Example on Jobs

### Run a table optimization job from a local json file

In this example we synchronously (wait until it finishes) execute a maintenace job using a local json file for the configuration.
When the job type isn't specified, it is inferred using the item type. In this case, Lakehouses only support the `TableMaintenance` job type. 

```
fab(#)> job run /ExampleWs.workspace/ExampleLh.Lakehouse --json my_local_definition.json
Waiting 60 sec. for job instance to finish...
Job instance status: InProgress
Waiting 60 sec. for job instance to finish...
* Job instance finished with status: Completed
id             itemId         jobType            invokeType   status      failureReason   rootActivityId startTimeUtc                  endTimeUtc
------------------------------------------------------------------------------------------------------------------------------------------------------------------
4bcf0e30-...   59612e74-...   TableMaintenance   Manual       Completed   None            3e2e6d9f-...   2024-10-31T10:14:32.9220262   2024-10-31T10:17:26.6028162
```

> :bulb: **Tip:** For more information on the supported job types, check out the [Cheatsheet for fab job command flags](./cheatsheet.md#fab-job)

> :bulb: **Tip:** For examples on the json payload for other job types, check [RunNotebook](./json_examples/jobtype_RunNotebook.json), [Pipeline](./json_examples/jobtype_Pipeline.json), [TableMaintenance](./json_examples/jobtype_TableMaintenance.json) or [sparkjob](./json_examples/jobtype_sparkjob.json).

### Start a table optimization job, query it's progress and cancel it

In this example we asynchronously execute a maintenance table job over the orders table in the ExampleLh lakehouse in the ExampleWs workspace, using an inline json in order to apply vOrder and zOrder over the account_id column, and vacuum all files over 7 days.

```
fab(#My workspace.Personal)> job start MyLakehouse.Lakehouse --jobType TableMaintenance --json {'tableName': 'orders', 'optimizeSettings': {'vOrder': true, 'zOrderBy': ['account_id']}, 'vacuumSettings': {'retentionPeriod': '7.01:00:00'}}
* Job execution with instance id 52c78bde-5ce7-4bfc-a518-ed4be9394855 in progress...

fab(#My workspace.Personal)> job run-status MyLakehouse.Lakehouse --id 52c78bde-5ce7-4bfc-a518-ed4be9394855
* Job instance 52c78bde-5ce7-4bfc-a518-ed4be9394855 status:
id              itemId               jobType            invokeType   status       failureReason   rootActivityId  startTimeUtc                  endTimeUtc
----------------------------------------------------------------------------------------------------------------------------------------------------------
52c78bde-....   59612e74-4e33-....   TableMaintenance   Manual       InProgress   None            e3e034bd-....   2024-10-31T10:24:47.2256827   None

fab(#My workspace.Personal)> job run-cancel MyLakehouse.Lakehouse --id 52c78bde-5ce7-4bfc-a518-ed4be9394855
* Request accepted. Job instance 52c78bde-5ce7-4bfc-a518-ed4be9394855 is being cancelled...

fab(#My workspace.Personal)> job run-status MyLakehouse.Lakehouse --id 52c78bde-5ce7-4bfc-a518-ed4be9394855
* Job instance 52c78bde-5ce7-4bfc-a518-ed4be9394855 status:
id              itemId               jobType            invokeType   status       failureReason   rootActivityId                         startTimeUtc                  endTimeUtc
--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
52c78bde-....   59612e74-4e33-....   TableMaintenance   Manual       Cancelled    None            e3e034bd-98d3-4ade-9d80-478c1d6febfa   2024-10-31T10:24:47.2256827   2024-10-31T10:26:05.2565546
```

### Schedule a Notebook job and enable it

In this example we schedule a Notebook run inside the personal workspace (disabled by default unless the parameter --enabled is specified), we check its status and enable it.

```
fab(#)> cd ~
* Switched to: 'My workspace.Personal'

fab(#My workspace.Personal)> job run-sch My Notebook.notebook --json {'startDateTime': '2024-04-28T00:00:00', 'endDateTime': '2024-04-30T23:59:00', 'localTimeZoneId': 'Central Standard Time', 'type': 'Cron', 'interval': 10}
* Job schedule 14278645-4f82-4e59-936d-d81e77023964 created

fab(#My workspace.Personal)> job run-status My Notebook.notebook --schedule --id 14278645-4f82-4e59-936d-d81e77023964
id             enabled   createdDateTime          configuration                                                                                                                                                owner
----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
14278645....   False     2024-10-31T10:38:48.41   {'type': 'Cron', 'startDateTime': '2024-04-28T00:00:00', 'endDateTime': '2024-04-30T23:59:00', 'localTimeZoneId': 'Central Standard Time', 'interval': 10}   {'id': 'abc0e434-....', 'type': 'User'}


fab(#My workspace.Personal)> job run-update My Notebook.notebook --id 14278645-4f82-4e59-936d-d81e77023964 --enabled
* Job schedule 14278645-4f82-4e59-936d-d81e77023964 updated

fab(#My workspace.Personal)> job run-status My Notebook.notebook --schedule --id 14278645-4f82-4e59-936d-d81e77023964
id             enabled   createdDateTime          configuration                                                                                                                                                owner
----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
14278645....   True     2024-10-31T10:38:48.41   {'type': 'Cron', 'startDateTime': '2024-04-28T00:00:00', 'endDateTime': '2024-04-30T23:59:00', 'localTimeZoneId': 'Central Standard Time', 'interval': 10}   {'id': 'abc0e434-....', 'type': 'User'}
```