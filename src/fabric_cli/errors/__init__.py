# Copyright (c) Microsoft Corporation.
# Licensed under the EULA license.

from .auth import AuthErrors
from .common import CommonErrors
from .config import ConfigErrors
from .labels import LabelsErrors
from .mkdir import MkdirErrors
from .mv import MvErrors
from .start_stop import StartStopErrors


class ErrorMessages:
    Common = CommonErrors
    Config = ConfigErrors
    Labels = LabelsErrors
    Mkdir = MkdirErrors
    Mv = MvErrors
    StartStop = StartStopErrors
    Auth = AuthErrors
    # Add more error classes as needed
