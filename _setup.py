from setuptools import find_packages, setup

from src.fabric_cli import __version__

setup(
    name="ms-fabric-cli",
    version=__version__,
    description="Command-line tool for Microsoft Fabric",
    author="Microsoft Corporation",
    license="MIT",
    url="https://github.com/microsoft/fabric-cli",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    include_package_data=True,
    package_data={
        "fabric_cli.core.fab_config": ["command_support.yaml"],
        "fabric_cli.commands.fs": ["payloads/*"],
    },
    install_requires=[
        "msal",
        "msal_extensions",
        "questionary",
        "prompt_toolkit>=3.0.41",
        "cachetools>=5.5.0",
        "jmespath",
        "pyyaml==6.0.2",
    ],
    python_requires=">=3.10",
    entry_points={
        "console_scripts": [
            "fab = fabric_cli.main:main",
        ],
    },
)
