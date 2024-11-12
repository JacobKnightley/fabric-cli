from enum import Enum
import platform

class Command(Enum):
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