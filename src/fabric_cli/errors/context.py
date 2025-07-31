# Copyright (c) Microsoft Corporation.
# Licensed under the EULA license.


class ContextErrors:

    @staticmethod
    def context_load_failed() -> str:
        return "Context load failed. Context has been reset"