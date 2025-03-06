import os
import subprocess
import sys


def main():
    # Create virtual environment
    subprocess.run([sys.executable, '-m', 'venv', 'venv'], check=True)

    # Determine Python executable within venv
    venv_python = os.path.join('venv', 'bin', 'python')

    # Upgrade pip and install requirements
    subprocess.run([venv_python, '-m', 'pip', 'install',
                   '--upgrade', 'pip'], check=True)
    subprocess.run([venv_python, '-m', 'pip', 'install',
                   '-r', 'requirements.txt'], check=True)

    # Build the package into the dist folder
    subprocess.run([venv_python, '-m', 'build',
                   '--outdir', 'dist'], check=True)


if __name__ == '__main__':
    main()
