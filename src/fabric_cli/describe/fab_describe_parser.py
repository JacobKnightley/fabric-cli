from fabric_cli.core.fab_types import (
    FabricElementType,
    WorkspaceType,
    ItemType,
    VirtualWorkspaceItemType,
    VirtualItemType,
)
from fabric_cli.core.fab_hiearchy import (
    _BaseItem,
)
from fabric_cli.core import fab_hiearchy as fab_hiearchy
from fabric_cli.core import fab_logger
from fabric_cli.core import fab_commands as cmd
from fabric_cli.utils import fab_error_parser as utils_error_parser
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils import fab_ui as utils_ui


def register_parser(subparsers):
    desc_examples = [
        "# check command support for .Capacity (using extension)",
        "$ desc .capacity\n",
        "# check command support for an existing capacity (using path)",
        "$ desc .capacities/capac1.Capacity\n",
        "# check command support for .Notebook (using extension)",
        "$ desc .notebook\n",
        "# check command support for an existing notebook (using path)",
        "$ desc /ws1.Workspace/nb1.Notebook\n",
        "# check all Dot extensions",
        "$ desc all\n",
        "→ For more examples, see https://aka.ms/fabric-cli",
    ]

    describe_parser = subparsers.add_parser("desc", fab_examples=desc_examples)
    describe_parser.add_argument(
        "path", nargs="*", type=str, default=None, help="Directory path"
    )
    # describe_parser.add_argument(
    #     "-c", "--command", action="store_true", help="Command mode. Optional"
    # )
    describe_parser.usage = f"{utils_error_parser.get_usage_prog(describe_parser)}"
    describe_parser.set_defaults(func=_show_commands_supported)


def _show_commands_supported(args):

    try:
        # if args.command:
        #     try:
        #         command = cmd.Command(util.process_nargs(args.path))
        #         available_elements = _get_available_elements()

        #         for element in available_elements:
        #             print(element)
        #         # TODO
        #         # cmd.get_all_supported_commands()
        #     except:
        #         # TODO
        #         pass
        # else:
        context = handle_context.get_command_context(args.path)
        commands = cmd.get_all_supported_commands()
        available_commands = _get_available_commands(context, commands)
        _print_available_commands(f"{context.get_name()}", available_commands)
    except Exception as e:
        element_or_path = utils.process_nargs(args.path)
        available_elements = _get_available_elements()

        if element_or_path.lower() in (item.lower() for item in available_elements):
            _print_supported_commands_by_element(element_or_path)
        else:
            fab_logger.log_warning(
                f'unknown Fabric element or valid path for "{args.command_path}"\n'
            )
            usage_format = f"{args.command_path} <fabric_dot_element> or <valid_path>"

            element_list = "\n  ".join(sorted(available_elements))
            custom_message = (
                f"Usage:  {usage_format}\n\n" f"Available elements:\n  {element_list}\n"
            )
            utils_ui.print(custom_message)


def _print_supported_commands_by_element(element_or_path):
    enum_class, item_type = _get_enum_type_from_string_element(element_or_path)

    element_type = None

    if enum_class == ItemType:
        element_type = FabricElementType.ITEM
    elif enum_class == VirtualItemType:
        element_type = FabricElementType.VIRTUAL_ITEM
    elif enum_class == VirtualWorkspaceItemType:
        element_type = FabricElementType.VIRTUAL_WORKSPACE_ITEM
    elif enum_class == WorkspaceType:
        element_type = FabricElementType.WORKSPACE

    base_item = _BaseItem(
        name="fab",
        id=None,
        element_type=element_type,
        parent=None,
        item_type=item_type,
    )

    commands = cmd.get_all_supported_commands()
    available_commands = _get_available_commands(base_item, commands)
    _print_available_commands(f".{item_type}", available_commands)


def _get_enum_type_from_string_element(s):
    s_lower = s.lower()
    for enum_class in [
        ItemType,
        VirtualItemType,
        VirtualWorkspaceItemType,
        WorkspaceType,
    ]:
        for item in enum_class:
            if f".{item}".lower() == s_lower:
                return enum_class, item
    return None, None


def _print_available_commands(element_or_path, available_commands):
    command_list = "\n  ".join(sorted(available_commands))
    custom_message = (
        f"Commands for '{element_or_path}'. Type '<command> -h' for help.\n\n"
        f"Available commands:\n  {command_list}\n"
    )
    utils_ui.print(custom_message)


def _get_available_commands(context, commands):
    available_commands = []
    for command in commands:
        try:
            if context.check_command_support(command):
                available_commands.append(f"{command.value}")
        except Exception:
            pass
    return available_commands


def _get_available_elements():
    available_elements = []
    for enum_class in [
        ItemType,
        VirtualItemType,
        VirtualWorkspaceItemType,
        WorkspaceType,
    ]:
        for item in enum_class:
            if item != WorkspaceType.PERSONAL:
                available_elements.append(f".{item}")
    return available_elements
