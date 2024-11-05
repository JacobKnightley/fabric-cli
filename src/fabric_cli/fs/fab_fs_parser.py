import os

from fabric_cli.fs import fab_fs as fs


# Command for 'ls' ('dir')
def register_ls_parser(subparsers):
    ls_parser = subparsers.add_parser("ls", aliases=["dir"])
    ls_parser.add_argument("directory", nargs="*", type=str, default=None)
    ls_parser.add_argument("-l", required=False, action="store_true")
    ls_parser.set_defaults(func=fs.ls_command)


# Command for 'mkdir'
def register_mkdir_parser(subparsers):
    mkdir_parser = subparsers.add_parser("mkdir")
    mkdir_parser.add_argument("directory", nargs="+", type=str)
    mkdir_parser.set_defaults(func=fs.mkdir_command)


# Command for 'cd'
def register_cd_parser(subparsers):
    cd_parser = subparsers.add_parser("cd", help="Change directory")
    cd_parser.add_argument("directory", nargs="+", type=str)
    cd_parser.set_defaults(func=fs.cd_command)


# Command for 'rm' ('del')
def register_rm_parser(subparsers):
    rm_parser = subparsers.add_parser("rm", aliases=["del"])
    rm_parser.add_argument("directory", nargs="+", type=str)
    rm_parser.add_argument("-f", required=False, action="store_true")
    rm_parser.add_argument("-r", required=False, action="store_true")
    rm_parser.set_defaults(func=fs.rm_command)


# Command for 'mv' ('move')
def register_mv_parser(subparsers):
    mv_parser = subparsers.add_parser("mv", aliases=["move"])
    mv_parser.add_argument("from_path", nargs="+", type=str)
    mv_parser.add_argument("to_path", nargs="+", type=str)
    mv_parser.add_argument("-f", required=False, action="store_true")
    mv_parser.set_defaults(func=fs.mv_command)


# Command for 'cp' ('copy')
def register_cp_parser(subparsers):
    cp_parser = subparsers.add_parser("cp", aliases=["copy"])
    cp_parser.add_argument("from_path", nargs="+", type=str)
    cp_parser.add_argument("to_path", nargs="+", type=str)
    cp_parser.add_argument("-f", required=False, action="store_true")
    cp_parser.set_defaults(func=fs.cp_command)


# Command for 'exists'
def register_exists_parser(subparsers):
    exists_parser = subparsers.add_parser("exists")
    exists_parser.add_argument("directory", nargs="+", type=str)
    exists_parser.set_defaults(func=fs.exists_command)


# Command for 'pwd'
def register_pwd_parser(subparsers):
    pwd_parser = subparsers.add_parser("pwd")
    pwd_parser.set_defaults(func=fs.pwd_command)


# Command for 'open'
def register_open_parser(subparsers):
    open_parser = subparsers.add_parser("open")
    open_parser.add_argument("directory", nargs="+", type=str)
    open_parser.set_defaults(func=fs.open_command)


# Command for 'export'
def register_export_parser(subparsers):
    export_parser = subparsers.add_parser("export")
    export_parser.add_argument("directory", nargs="+", type=str, help = "Workspace or item name")
    export_parser.add_argument("-o", nargs="+", required=True, help = "Output directory")
    export_parser.add_argument("-f", required=False, action="store_true", help = "Force")
    export_parser.set_defaults(func=fs.export_command)


# Command for 'get'
def register_get_parser(subparsers):
    get_parser = subparsers.add_parser("get")
    get_parser.add_argument("directory", nargs="+", type=str)
    get_parser.add_argument("-p", required=False)
    get_parser.add_argument("-o", required=False)
    get_parser.add_argument("-f", required=False, action="store_true")
    get_parser.add_argument("-v", required=False, action="store_true")
    get_parser.set_defaults(func=fs.get_command)


# Command for 'import'
def register_import_parser(subparsers):
    import_parser = subparsers.add_parser("import")
    import_parser.add_argument("directory", nargs="+", type=str)
    import_parser.add_argument("-i", nargs="+", required=True)
    import_parser.add_argument("-f", required=False, action="store_true")
    import_parser.set_defaults(func=fs.import_command)


# Command for 'set'
def register_set_parser(subparsers):
    set_parser = subparsers.add_parser("set")
    set_parser.add_argument("directory", nargs="+", type=str)
    set_parser.add_argument("-p")
    set_parser.add_argument("-i", nargs="+", required=True)
    set_parser.add_argument("-f", required=False, action="store_true")
    set_parser.set_defaults(func=fs.set_command)


# Command for 'clear'
def register_clear_parser(subparsers):
    clear_parser = subparsers.add_parser("clear", aliases=["cls"])
    clear_parser.set_defaults(func=do_clear)

# Command for 'ln' ('mklink')
def register_ln_parser(subparsers):
    ln_parser = subparsers.add_parser("ln", aliases=["mklink"])
    ln_parser.add_argument("directory", nargs="+", type=str)
    ln_parser.add_argument("--type", required=True, choices=['adlsGen2', 'amazonS3', 'dataverse', 'googleCloudStorage', 'oneLake', 's3Compatible'])
    ln_parser.add_argument("--target", required=False, type=str)
    ln_parser.add_argument("--json", nargs="+", required=False)
    ln_parser.add_argument("-f", required=False, action="store_true")
    ln_parser.set_defaults(func=fs.ln_command)


def do_clear(args):
    os.system("cls" if os.name == "nt" else "clear")
