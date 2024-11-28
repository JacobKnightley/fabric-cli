import os

from fabric_cli.fs import fab_fs as fs
from fabric_cli.utils import fab_error_parser as utils_error_parser


# Command for 'ls' ('dir')
def register_ls_parser(subparsers):
    ls_examples = [
        "# list all workspaces with details",
        "$ ls -l\n",
        "# list lakehouse tables",
        "$ ls ws1.workspace/lh1.lakehouse/Tables",
    ]
    ls_parser = subparsers.add_parser("ls", aliases=["dir"], examples=ls_examples)
    ls_parser.add_argument(
        "path", nargs="*", type=str, default=None, help="Directory path"
    )
    ls_parser.add_argument(
        "-l",
        "--long",
        required=False,
        action="store_true",
        help="Show detailed output. Optional",
    )
    ls_parser.add_argument(
        "-a",
        "--all",
        required=False,
        action="store_true",
        help="Show all. Optional",
    )

    ls_parser.usage = f"{utils_error_parser.get_usage_prog(ls_parser)}"
    ls_parser.set_defaults(func=fs.ls_command)


# Command for 'mkdir'
def register_mkdir_parser(subparsers):
    mkdir_examples = [
        "# create an empty notebook",
        "$ mkdir ws1.workspace/nb1.notebook\n",
        "# create a directory (Lakehouse only)",
        "$ mkdir ws1.workspace/lh1.lakehouse/Files/fabdir",
    ]
    mkdir_parser = subparsers.add_parser(
        "mkdir", aliases=["create"], examples=mkdir_examples
    )
    mkdir_parser.add_argument("path", nargs="+", type=str, help="Directory path")
    mkdir_parser.add_argument(
        "--ws_capacity",
        metavar="",
        required=False,
        help="Capacity name. Optional, Workspace only",
    )
    mkdir_parser.add_argument(
        "--lh_schema",
        action="store_true",
        help="Enable schema. Optional, Lakehouse only",
    )

    mkdir_parser.usage = f"{utils_error_parser.get_usage_prog(mkdir_parser)}"
    mkdir_parser.set_defaults(func=fs.mkdir_command)


# Command for 'cd'
def register_cd_parser(subparsers):
    cd_examples = [
        "# using absolute path",
        "$ cd /ws1.workspace/nb1.notebook\n",
        "# using relative path",
        "$ cd ../../ws2.workspace",
    ]
    cd_parser = subparsers.add_parser(
        "cd", help="Change directory", examples=cd_examples
    )
    cd_parser.add_argument("path", nargs="+", type=str, help="Directory path")

    cd_parser.usage = f"{utils_error_parser.get_usage_prog(cd_parser)}"
    cd_parser.set_defaults(func=fs.cd_command)


# Command for 'rm' ('del')
def register_rm_parser(subparsers):
    rm_examples = [
        "# remove selected items from a workspace (selective)",
        "$ rm ws1.workspace\n",
        "# remove a table",
        "$ rm lh1.lakehouse/Tables/fabtbl",
    ]
    rm_parser = subparsers.add_parser("rm", aliases=["del"], examples=rm_examples)
    rm_parser.add_argument("path", nargs="+", type=str, help="Directory path")
    rm_parser.add_argument(
        "-f", "--force", required=False, action="store_true", help="Force. Optional"
    )

    rm_parser.usage = f"{utils_error_parser.get_usage_prog(rm_parser)}"
    rm_parser.set_defaults(func=fs.rm_command)


# Command for 'mv' ('move')
def register_mv_parser(subparsers):
    mv_parser = subparsers.add_parser("mv", aliases=["move"])
    mv_parser.add_argument("from_path", nargs="+", type=str, help="Source path")
    mv_parser.add_argument("to_path", nargs="+", type=str, help="Target path")
    mv_parser.add_argument(
        "-f", "--force", required=False, action="store_true", help="Force. Optional"
    )

    mv_parser.usage = f"{utils_error_parser.get_usage_prog(mv_parser)}"
    mv_parser.set_defaults(func=fs.mv_command)


# Command for 'cp' ('copy')
def register_cp_parser(subparsers):
    examples = [
        "# copy a notebook",
        "$ cp nb1.notebook nb2.notebook\n",
        "# this is a comment",
        "$ cp <second example>",
    ]
    cp_parser = subparsers.add_parser("cp", aliases=["copy"], examples=examples)

    cp_parser.add_argument("from_path", nargs="+", type=str, help="Source path")
    cp_parser.add_argument("to_path", nargs="+", type=str, help="Target path")
    cp_parser.add_argument(
        "-f", "--force", required=False, action="store_true", help="Force. Optional"
    )

    cp_parser.usage = f"{utils_error_parser.get_usage_prog(cp_parser)}"
    cp_parser.set_defaults(func=fs.cp_command)


# Command for 'exists'
def register_exists_parser(subparsers):
    exists_examples = [
        "# check if a workspace exists",
        "$ exists /ws1.workspace\n",
        "# check if an item exists",
        "$ exists /ws1.workspace/lh1.lakehouse",
    ]
    exists_parser = subparsers.add_parser("exists", examples=exists_examples)
    exists_parser.add_argument("path", nargs="+", type=str, help="Directory path")

    exists_parser.usage = f"{utils_error_parser.get_usage_prog(exists_parser)}"
    exists_parser.set_defaults(func=fs.exists_command)


# Command for 'pwd'
def register_pwd_parser(subparsers):
    pwd_parser = subparsers.add_parser("pwd")

    pwd_parser.usage = f"{utils_error_parser.get_usage_prog(pwd_parser)}"
    pwd_parser.set_defaults(func=fs.pwd_command)


# Command for 'open'
def register_open_parser(subparsers):
    open_examples = [
        "# open a workspace in the browser",
        "$ open ws1.workspace\n",
        "# open a Power BI report in the browser",
        "$ open ws1.workspace/rep1.report",
    ]
    open_parser = subparsers.add_parser("open", examples=open_examples)
    open_parser.add_argument("path", nargs="+", type=str, help="Directory path")

    open_parser.usage = f"{utils_error_parser.get_usage_prog(open_parser)}"
    open_parser.set_defaults(func=fs.open_command)


# Command for 'export'
def register_export_parser(subparsers):
    export_examples = [
        "# export multiple items from a workspace",
        "$ export ws1.workspace -o <export_path>\n",
        "# export a single item",
        "$ export ws1.workspace/rep1.report -o <export_path> -f",
    ]
    export_parser = subparsers.add_parser("export", examples=export_examples)
    export_parser.add_argument("path", nargs="+", type=str, help="Directory path")
    export_parser.add_argument(
        "-o",
        "--output",
        nargs="+",
        metavar="",
        required=True,
        help="Output path for export",
    )
    export_parser.add_argument(
        "-f", "--force", required=False, action="store_true", help="Force. Optional"
    )

    export_parser.usage = f"{utils_error_parser.get_usage_prog(export_parser)}"
    export_parser.set_defaults(func=fs.export_command)


# Command for 'get'
def register_get_parser(subparsers):
    get_examples = [
        "# get workspace properties",
        "$ get ws1.workspace -q .\n",
        "# get report properties and output",
        "$ get ws1.workspace/rep1.report -q <jmespath> -o <export_path>",
    ]
    get_parser = subparsers.add_parser("get", examples=get_examples)
    get_parser.add_argument("path", nargs="+", type=str, help="Directory path")
    get_parser.add_argument(
        "-q",
        "--query",
        metavar="",
        nargs="+",
        required=False,
        help="JMESPath query to filter. Optional",
    )
    get_parser.add_argument(
        "-o",
        "--output",
        metavar="",
        nargs="+",
        required=False,
        help="Output path for export. Optional",
    )
    get_parser.add_argument(
        "-v",
        "--verbose",
        required=False,
        action="store_true",
        help="Verbose, show all JSON properties. Optional",
    )

    get_parser.usage = f"{utils_error_parser.get_usage_prog(get_parser)}"
    get_parser.set_defaults(func=fs.get_command)


# Command for 'import'
def register_import_parser(subparsers):
    import_parser = subparsers.add_parser("import")
    import_parser.add_argument("path", nargs="+", type=str, help="Directory path")
    import_parser.add_argument(
        "-i", "--input", nargs="+", required=True, help="Input JSON path for import"
    )
    import_parser.add_argument(
        "-f", "--force", required=False, action="store_true", help="Force. Optional"
    )

    import_parser.usage = f"{utils_error_parser.get_usage_prog(import_parser)}"
    import_parser.set_defaults(func=fs.import_command)


# Command for 'set'
def register_set_parser(subparsers):
    set_parser = subparsers.add_parser("set")
    set_parser.add_argument("path", nargs="+", type=str, help="Directory path")
    set_parser.add_argument(
        "-q",
        "--query",
        nargs="+",
        metavar="",
        required=True,
        help="JSON path to filter",
    )
    set_parser.add_argument(
        "-i", "--input", nargs="+", required=True, help="Input path for replace"
    )
    set_parser.add_argument(
        "-f", "--force", required=False, action="store_true", help="Force. Optional"
    )

    set_parser.usage = f"{utils_error_parser.get_usage_prog(set_parser)}"
    set_parser.set_defaults(func=fs.set_command)


# Command for 'clear'
def register_clear_parser(subparsers):
    clear_parser = subparsers.add_parser("clear", aliases=["cls"])
    clear_parser.usage = f"{utils_error_parser.get_usage_prog(clear_parser)}"
    clear_parser.set_defaults(func=do_clear)


# Command for 'ln' ('mklink')
def register_ln_parser(subparsers):
    ln_parser = subparsers.add_parser("ln", aliases=["mklink"])
    ln_parser.add_argument("path", nargs="+", type=str, help="Directory path")
    ln_parser.add_argument(
        "--type",
        required=True,
        metavar="",
        choices=[
            "adlsGen2",
            "amazonS3",
            "dataverse",
            "googleCloudStorage",
            "oneLake",
            "s3Compatible",
        ],
        help="Shortcut type (adlsGen2, amazonS3, dataverse, googleCloudStorage, oneLake, s3Compatible)",
    )
    ln_parser.add_argument(
        "--target",
        required=False,
        metavar="",
        type=str,
        help="OneLake target. Optinal for internal (OneLake) shortcut",
    )
    ln_parser.add_argument(
        "-i", "--input", nargs="+", required=False, help="JSON path. Optional"
    )
    ln_parser.add_argument(
        "-f", "--force", required=False, action="store_true", help="Force. Optional"
    )

    ln_parser.usage = f"{utils_error_parser.get_usage_prog(ln_parser)}"
    ln_parser.set_defaults(func=fs.ln_command)


# Command for 'start'
def register_start_parser(subparsers):
    start_parser = subparsers.add_parser("start")
    start_parser.add_argument("path", nargs="+", type=str, help="Directory path")
    start_parser.add_argument(
        "-f", "--force", required=False, action="store_true", help="Force. Optional"
    )

    start_parser.usage = f"{utils_error_parser.get_usage_prog(start_parser)}"
    start_parser.set_defaults(func=fs.start_command)


# Command for 'stop'
def register_stop_parser(subparsers):
    stop_parser = subparsers.add_parser("stop")
    stop_parser.add_argument("path", nargs="+", type=str, help="Directory path")
    stop_parser.add_argument(
        "-f", "--force", required=False, action="store_true", help="Force. Optional"
    )

    stop_parser.usage = f"{utils_error_parser.get_usage_prog(stop_parser)}"
    stop_parser.set_defaults(func=fs.stop_command)


# Command for 'assign'
def register_assign_parser(subparsers):
    assign_parser = subparsers.add_parser("assign")
    assign_parser.add_argument("path", nargs="+", type=str, help="Directory path")
    assign_parser.add_argument(
        "-W",
        "--workspace",
        nargs="+",
        required=True,
        help="Assign to target Workspace",
    )
    assign_parser.add_argument(
        "-f", "--force", required=False, action="store_true", help="Force. Optional"
    )

    assign_parser.usage = f"{utils_error_parser.get_usage_prog(assign_parser)}"
    assign_parser.set_defaults(func=fs.assign_command)


# Command for 'unassign'
def register_unassign_parser(subparsers):
    unassign_parser = subparsers.add_parser("unassign")
    unassign_parser.add_argument("path", nargs="+", type=str, help="Directory path")
    unassign_parser.add_argument(
        "-W",
        "--workspace",
        nargs="+",
        required=True,
        help="Unassign from target Workspace",
    )
    unassign_parser.add_argument(
        "-f", "--force", required=False, action="store_true", help="Force. Optional"
    )

    unassign_parser.usage = f"{utils_error_parser.get_usage_prog(unassign_parser)}"
    unassign_parser.set_defaults(func=fs.unassign_command)


def do_clear(args):
    os.system("cls" if os.name == "nt" else "clear")
