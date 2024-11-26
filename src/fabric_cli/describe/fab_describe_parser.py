from fabric_cli.utils import fab_error_parser as error_parser
from fabric_cli.utils import fab_handle_context as handle_context


def register_parser(subparsers):
    describe_parser = subparsers.add_parser("describe", aliases=["desc"])
    describe_parser.add_argument(
        "path", nargs="*", type=str, default=None, help="Directory path"
    )
    describe_parser.usage = f"{error_parser.get_usage_prog(describe_parser)}"
    describe_parser.set_defaults(func=_show_commands_supported)


def _show_commands_supported(args):
    context = handle_context.get_command_context(args.path, raise_error=False)
    print(context)
