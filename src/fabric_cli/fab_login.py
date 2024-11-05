from fabric_cli import constant, logger
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils.fab_auth import FabAuth
from fabric_cli.utils import fab_mem_store as mem_store


def init(args):
    """Authenticate with options: interactive, service-principal"""
    auth_options = [
        "Interactive with a web browser",
        "Service principal authentication",
    ]

    mem_store.clear_caches()

    if any([args.u, args.p]):
        # Ensure all of them are set
        if not all([args.u, args.tenant, args.p]):
            logger.log_warning("--u, --p and --tenant all must be provided")
            return
        else:
            FabAuth().set_access_mode("service_principal")
            FabAuth().set_tenant(args.tenant)
            FabAuth().set_spn(args.u, args.p)
            FabAuth().acquire_token_spn(scope=constant.SCOPE_FABRIC_DEFAULT)
            FabAuth().acquire_token_spn(scope=constant.SCOPE_ONELAKE_DEFAULT)
    else:
        selected_auth = ui.prompt_select_item(
            "How would you like to authenticate Fabric CLI?", auth_options
        )

        try:
            if selected_auth == "Interactive with a web browser":
                if getattr(args, "tenant", None) is not None:
                    FabAuth().set_tenant(args.tenant)
                FabAuth().set_access_mode("user")
                FabAuth().get_access_token(
                    scope=constant.SCOPE_FABRIC_DEFAULT, interactive_renew=True
                )
                FabAuth().get_access_token(scope=constant.SCOPE_ONELAKE_DEFAULT)
            elif selected_auth == "Service principal authentication":
                logger.log_warning("Ensure tenant setting is enabled for SPN auth")
                # Ask for args
                client_id = ui.prompt_ask("Enter client ID:")
                if not client_id:
                    return

                client_secret = ui.prompt_password("Enter client secret:")
                if not client_secret:
                    return

                tenant_id = ui.prompt_ask("Enter tenant ID:")
                if not tenant_id:
                    return

                FabAuth().set_access_mode("service_principal")
                FabAuth().set_tenant(tenant_id)
                FabAuth().set_spn(client_id, client_secret)
                FabAuth().acquire_token_spn(scope=constant.SCOPE_FABRIC_DEFAULT)
                FabAuth().acquire_token_spn(scope=constant.SCOPE_ONELAKE_DEFAULT)

        except KeyboardInterrupt:
            return False
        return True


def logout(args):
    """Logout and clear the token"""
    FabAuth().logout()
    # Clear the caches
    mem_store.clear_caches()
    # logger.log_info("Logged out successfully")
    ui.print_done("Logged out of Fabric account")
