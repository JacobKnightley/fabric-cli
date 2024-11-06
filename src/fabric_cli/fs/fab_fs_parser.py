import os

from fabric_cli.fs import fab_fs as fs
from fabric_cli.utils import fab_error_parser as error_parser


# Command for 'ls' ('dir')
def register_ls_parser(subparsers):
    ls_parser = subparsers.add_parser("ls", aliases=["dir"])
    ls_parser.add_argument(
        "directory", nargs="*", type=str, default=None, help="Directory path"
    )
    ls_parser.add_argument(
        "-l", required=False, action="store_true", help="Show detailed output"
    )

    ls_parser.usage = f"{error_parser.get_usage_prog(ls_parser)}"
    ls_parser.set_defaults(func=fs.ls_command)


# Command for 'mkdir'
def register_mkdir_parser(subparsers):
    mkdir_parser = subparsers.add_parser("mkdir")
    mkdir_parser.add_argument("directory", nargs="+", type=str, help="Directory path")

    mkdir_parser.usage = f"{error_parser.get_usage_prog(mkdir_parser)}"
    mkdir_parser.set_defaults(func=fs.mkdir_command)


# Command for 'cd'
def register_cd_parser(subparsers):
    cd_parser = subparsers.add_parser("cd", help="Change directory")
    cd_parser.add_argument("directory", nargs="+", type=str, help="Directory path")

    cd_parser.usage = f"{error_parser.get_usage_prog(cd_parser)}"
    cd_parser.set_defaults(func=fs.cd_command)


# Command for 'rm' ('del')
def register_rm_parser(subparsers):
    rm_parser = subparsers.add_parser("rm", aliases=["del"])
    rm_parser.add_argument("directory", nargs="+", type=str, help="Directory path")
    rm_parser.add_argument("-f", required=False, action="store_true", help="Force")
    rm_parser.add_argument("-r", required=False, action="store_true", help="Recursive")

    rm_parser.usage = f"{error_parser.get_usage_prog(rm_parser)}"
    rm_parser.set_defaults(func=fs.rm_command)


# Command for 'mv' ('move')
def register_mv_parser(subparsers):
    mv_parser = subparsers.add_parser("mv", aliases=["move"])
    mv_parser.add_argument("from_path", nargs="+", type=str, help="Source path")
    mv_parser.add_argument("to_path", nargs="+", type=str, help="Target path")
    mv_parser.add_argument("-f", required=False, action="store_true", help="Force")

    mv_parser.usage = f"{error_parser.get_usage_prog(mv_parser)}"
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
    cp_parser.add_argument("-f", required=False, action="store_true", help="Force")

    cp_parser.usage = f"{error_parser.get_usage_prog(cp_parser)}"
    cp_parser.set_defaults(func=fs.cp_command)


# Command for 'exists'
def register_exists_parser(subparsers):
    examples = [
        "# add example",
        "$ exists <>\n",
        "# this is a comment",
        "$ exists <second example>",
    ]
    exists_parser = subparsers.add_parser("exists", examples=examples)
    exists_parser.add_argument("directory", nargs="+", type=str, help="Directory path")

    exists_parser.usage = f"{error_parser.get_usage_prog(exists_parser)}"
    exists_parser.set_defaults(func=fs.exists_command)


# Command for 'pwd'
def register_pwd_parser(subparsers):
    pwd_parser = subparsers.add_parser("pwd")

    pwd_parser.usage = f"{error_parser.get_usage_prog(pwd_parser)}"
    pwd_parser.set_defaults(func=fs.pwd_command)


# Command for 'open'
def register_open_parser(subparsers):
    open_parser = subparsers.add_parser("open")
    open_parser.add_argument("directory", nargs="+", type=str, help="Directory path")

    open_parser.usage = f"{error_parser.get_usage_prog(open_parser)}"
    open_parser.set_defaults(func=fs.open_command)


# Command for 'export'
def register_export_parser(subparsers):
    export_parser = subparsers.add_parser("export")
    export_parser.add_argument("directory", nargs="+", type=str, help="Directory path")
    export_parser.add_argument(
        "-o", nargs="+", metavar="", required=True, help="Output path for export"
    )
    export_parser.add_argument("-f", required=False, action="store_true", help="Force")

    export_parser.usage = f"{error_parser.get_usage_prog(export_parser)}"
    export_parser.set_defaults(func=fs.export_command)


# Command for 'get'
def register_get_parser(subparsers):
    get_parser = subparsers.add_parser("get")
    get_parser.add_argument("directory", nargs="+", type=str, help="Directory path")
    get_parser.add_argument(
        "-p", metavar="", required=False, help="JSON path to filter"
    )
    get_parser.add_argument(
        "-o", metavar="", required=False, help="Output path for export"
    )
    get_parser.add_argument("-f", required=False, action="store_true", help="Force")
    get_parser.add_argument("-v", required=False, action="store_true", help="Verbose")

    get_parser.usage = f"{error_parser.get_usage_prog(get_parser)}"
    get_parser.set_defaults(func=fs.get_command)


# Command for 'import'
def register_import_parser(subparsers):
    import_parser = subparsers.add_parser("import")
    import_parser.add_argument("directory", nargs="+", type=str, help="Directory path")
    import_parser.add_argument(
        "-i", nargs="+", required=True, help="Input JSON path for import"
    )
    import_parser.add_argument("-f", required=False, action="store_true", help="Force")

    import_parser.usage = f"{error_parser.get_usage_prog(import_parser)}"
    import_parser.set_defaults(func=fs.import_command)


# Command for 'set'
def register_set_parser(subparsers):
    set_parser = subparsers.add_parser("set")
    set_parser.add_argument("directory", nargs="+", type=str, help="Directory path")
    set_parser.add_argument("-p", metavar="", help="JSON path to filter")
    set_parser.add_argument(
        "-i", nargs="+", required=True, help="Input path for replace"
    )
    set_parser.add_argument("-f", required=False, action="store_true", help="Force")

    set_parser.usage = f"{error_parser.get_usage_prog(set_parser)}"
    set_parser.set_defaults(func=fs.set_command)


# Command for 'clear'
def register_clear_parser(subparsers):
    clear_parser = subparsers.add_parser("clear", aliases=["cls"])
    clear_parser.usage = f"{error_parser.get_usage_prog(clear_parser)}"
    clear_parser.set_defaults(func=do_clear)


# Command for 'ln' ('mklink')
def register_ln_parser(subparsers):
    ln_parser = subparsers.add_parser("ln", aliases=["mklink"])
    ln_parser.add_argument("directory", nargs="+", type=str, help="Directory path")
    ln_parser.add_argument(
        "--type",
        required=True,
        metavar="",
        # choices=[
        #     "adlsGen2",
        #     "amazonS3",
        #     "dataverse",
        #     "googleCloudStorage",
        #     "oneLake",
        #     "s3Compatible",
        # ],
        help="Shortcut type (adlsGen2, amazonS3, dataverse, googleCloudStorage, oneLake, s3Compatible)",
    )
    ln_parser.add_argument(
        "--target",
        required=False,
        metavar="",
        type=str,
        help="OneLake target. Ignore if not OneLake shortcut",
    )
    ln_parser.add_argument("--json", nargs="+", required=False, help="JSON path")
    ln_parser.add_argument("-f", required=False, action="store_true", help="Force")

    ln_parser.usage = f"{error_parser.get_usage_prog(ln_parser)}"
    ln_parser.set_defaults(func=fs.ln_command)


def do_clear(args):
    os.system("cls" if os.name == "nt" else "clear")
