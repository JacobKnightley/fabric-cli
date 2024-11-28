from fabric_cli.core.fab_context import Context
from fabric_cli.core.fab_types import FabricElementType
from fabric_cli.core.fab_hiearchy import FabricElement
from fabric_cli.utils import fab_ui as utils_ui


def exec_command(args, context: FabricElement):
    _change_context(context)


def _change_context(context: FabricElement):
    Context().set_context(context)
    match context.get_type():
        case FabricElementType.TENANT:
            utils_ui.print_done("Switched to root")
        case _:
            utils_ui.print_done(
                f"Switched to {context.get_type()}: '{context.get_name()}'"
            )
