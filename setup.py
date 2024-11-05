from setuptools import setup, find_packages
from src.fabric_cli import __version__

setup(
    name="fabric-cli",
    version=__version__,
    description="Command-line tool for Microsoft Fabric",
    author="@murggu",
    author_email="aimurg@microsoft.com",
    license="MIT",
    url="https://github.com/microsoft/fabric-cli",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    include_package_data=True,
    # package_data={'': ['config.json']},
    install_requires=[
        "msal",
        "questionary",
        "prompt_toolkit>=3.0.41",
        "cachetools>=5.5.0",
        # other dependencies
    ],
    python_requires=">=3.10",
    entry_points={
        "console_scripts": [
            "fab = fabric_cli.main:main",
        ],
    },
)
