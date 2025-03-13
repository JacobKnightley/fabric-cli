import glob
import os
import re
import subprocess
import sys

"""
Usage:
  python version_bump.py [major|minor|patch]

If no argument is provided, it defaults to "patch".
Example:
  python version_bump.py minor
"""

files_to_update = [
    'pyproject.toml',
    'src/fabric_cli/__init__.py',
    'src/fabric_cli/core/fab_constant.py',
    'src/fabric_cli/main.py'
]


def increment_version(version, part):
    major, minor, patch = map(int, version.split('.'))

    if part == 'major':
        major += 1
        minor = 0
        patch = 0
    elif part == 'minor':
        minor += 1
        patch = 0
    elif part == 'patch':
        patch += 1
    else:
        raise ValueError("Part must be one of 'major', 'minor', or 'patch'")

    return f"{major}.{minor}.{patch}"


def update_file(file_path, old_version, new_version):
    with open(file_path, 'r') as file:
        content = file.read()

    content = re.sub(old_version, new_version, content)

    with open(file_path, 'w') as file:
        file.write(content)


if __name__ == "__main__":
    # Default to "patch" if part is not provided
    if len(sys.argv) < 2:
        part = "patch"
        print("No version part provided. Defaulting to 'patch'.")
    else:
        part = sys.argv[1]

    # Get the current version from pyproject.toml
    with open('pyproject.toml', 'r') as file:
        content = file.read()
        current_version = re.search(
            r'version\s*=\s*"(\d+\.\d+\.\d+)"', content).group(1)

    new_version = increment_version(current_version, part)

    # Update all files with the new version
    for file_path in files_to_update:
        update_file(file_path, current_version, new_version)

    # Remove old whl files in dist/
    for whl_file in glob.glob('dist/*.whl'):
        os.remove(whl_file)

    # Run the build command
    subprocess.run(['python', '-m', 'build'])

    print(f"Version updated to {new_version} and build completed.")
