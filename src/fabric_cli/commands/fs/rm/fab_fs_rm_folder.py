# Copyright (c) Microsoft Corporation.
# Licensed under the EULA license.

from argparse import Namespace

from fabric_cli.client import fab_api_folders as folder_api
from fabric_cli.core.hiearchy.fab_hiearchy import Folder
from fabric_cli.utils import fab_mem_store as utils_mem_store


def exec(folder: Folder, args: Namespace, force_delete: bool) -> None:
    args.ws_id = folder.workspace.id
    args.folder_id = folder.id
    args.name = folder.name

    if folder_api.delete_folder(args, force_delete):
        # Remove from mem_store
        utils_mem_store.delete_folder_from_cache(folder)
