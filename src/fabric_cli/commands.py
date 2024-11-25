from enum import Enum
import platform
import sys

class Command(Enum):
    #FS commands
    LS = "ls" if platform.system() != "Windows" else "dir"
    RM = "rm" if platform.system() != "Windows" else "del"
    MV = "mv" if platform.system() != "Windows" else "move"
    CP = "cp" if platform.system() != "Windows" else "copy"
    LN = "ln" if platform.system() != "Windows" else "mklink"
    CLEAR = "clear" if platform.system() != "Windows" else "cls"
    CD = "cd"
    EXISTS = "exists"
    EXPORT = "export"
    IMPORT = "import"
    GET = "get"
    SET = "set"
    OPEN = "open"
    MKDIR = "mkdir"

    #ACL commands
    ACL_LS = "acl " + LS
    ACL_RM = "acl " + RM
    ACL_GET = "acl " + GET
    ACL_SET = "acl " + SET

    #API commands
    API = "api"

    #JOB commands
    JOB_START = "job start"
    JOB_RUN = "job run"
    JOB_RUN_CANCEL = "job run-cancel"
    JOB_RUN_LIST = "job run-list"
    JOB_RUN_UPDATE = "job run-update"
    JOB_RUN_SCH = "job run-sch"
    JOB_RUN_STATUS = "job run-status"

    #CONFIG commands
    CONFIG_CLEAR_CACHE = "config clear-cache"
    CONFIG_GET = "config " + GET
    CONFIG_LS = "config " + LS
    CONFIG_SET = "config " + SET

    #LABEL commands
    LABEL_SET = "label " + SET
    LABEL_RM = "label " + RM

    #TABLE commands
    TABLE_LOAD = "table load"
    TABLE_OPTIMIZE = "table optimize"
    TABLE_SCHEMA = "table schema"
    TABLE_VACUUM = "table vacuum"


    @staticmethod
    def get_command_path(args):
        """
        Sets the args.command_path to be the path of the command and subcommands excluding any arguments.
        This method constructs a CLI command string based on the provided arguments. It identifies the command group
        and appends the appropriate subcommand to form the complete command path.
        Args:
            args (list): A list of arguments that contains the command and subcommand attributes.
        Returns:
            str: The constructed CLI command string.
        Example:
            If args.command is "config" and args.config_subcommand is "set", the method will return "config set".
            If args.command is "create", the method will return "create".
        """

        if not hasattr(args, "command"):
            return ""
        
        command_group = args.command
        cli_command_string = command_group

        if command_group == "acl":
            return cli_command_string + " " + args.acls_command
        elif command_group == "config":
            return cli_command_string + " " + args.config_subcommand
        elif command_group == "label":
            return cli_command_string + " " + args.labels_command
        elif command_group == "table":
            return cli_command_string + " " + args.tables_command
        elif command_group == "job":
            return cli_command_string + " " + args.jobs_command
        elif command_group == "api":
            return cli_command_string + " " + args.api_command
    
        return  cli_command_string