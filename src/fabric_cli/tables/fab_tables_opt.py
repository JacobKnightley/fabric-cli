import json
import tempfile

from fabric_cli import logger
from fabric_cli.jobs import fab_jobs as jobs

COMMAND = "table opt:"


def exec_command(args):
    # Adequate parameters to job run command
    args.jobType = "TableMaintenance"
    args.path = args.lakehouse_path
    _config = json.loads(args.configuration)
    _config["tableName"] = args.table_name


    # Adequate parameters to job run command
    args.jobType = "TableMaintenance"
    args.path = args.lakehouse_path
    _config = json.loads(args.configuration)
    _config["tableName"] = args.table_name

    if args.schema:
        _config["schemaName"] = args.schema

    with tempfile.NamedTemporaryFile(delete=False) as temp_file:
        with open(temp_file.name, "w") as fp:
            json.dump(_config, fp)
        args.configuration = None
        args.json = temp_file.name
        jobs.run_command(args)
