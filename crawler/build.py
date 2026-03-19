import os
import subprocess
import sys
import shutil
from pathlib import Path

def run_command(command, cwd=None):
    try:
        print(f"Executing: {command}")
        subprocess.run(command, check=True, shell=True, cwd=cwd)
    except subprocess.CalledProcessError as e:
        print(f"Error executing command: {command}")
        sys.exit(e.returncode)

def clean():
    print("Cleaning build artifacts...")
    dirs_to_remove = ['build', 'dist', 'crawler.egg-info']
    for d in dirs_to_remove:
        if os.path.exists(d):
            shutil.rmtree(d)
            print(f"Removed {d}")

def test():
    print("Running tests...")
    run_command(f"{sys.executable} run_tests.py")

def build():
    print("Building distribution...")
    run_command(f"{sys.executable} -m build")

def main():
    os.chdir(Path(__file__).parent)
    
    if len(sys.argv) < 2:
        print("Usage: python build.py [clean|test|build|all]")
        sys.exit(1)
        
    action = sys.argv[1].lower()
    
    if action == 'clean':
        clean()
    elif action == 'test':
        test()
    elif action == 'build':
        build()
    elif action == 'all':
        clean()
        test()
        build()
    else:
        print(f"Unknown action: {action}")
        sys.exit(1)

if __name__ == "__main__":
    main()
