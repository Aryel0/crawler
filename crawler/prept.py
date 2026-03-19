import os
import subprocess
import sys
from pathlib import Path

def run_command(command, cwd=None):
    try:
        if cwd:
            cwd = Path(cwd)
            if not cwd.exists():
                cwd.mkdir(parents=True, exist_ok=True)
        print(f"Running: {command} in {cwd or '.'}")
        subprocess.run(command, check=True, shell=True, cwd=cwd)
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {command}\n{e}")
    except Exception as e:
        print(f"Unexpected error: {e}")

def detect_language(workspace):
    workspace = Path(workspace)
    if (workspace / "pyproject.toml").exists() or (workspace / "requirements.txt").exists():
        return "python"
    
    if (workspace / "CMakeLists.txt").exists() or (workspace / "Makefile").exists():
        return "cpp"
    
    if (workspace / "pom.xml").exists() or (workspace / "build.gradle").exists():
        return "java"
    
    return None

def setup_python(workspace):
    print(f"\nSetting up Python workspace in {workspace}...")
    
    # Check if uv is installed
    has_uv = False
    try:
        subprocess.run("uv --version", shell=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        has_uv = True
    except subprocess.CalledProcessError:
        print("Notice: 'uv' not found. Falling back to standard pip/venv.")

    if has_uv:
        # Initialize if needed
        if not (workspace / "pyproject.toml").exists():
            run_command("uv init", cwd=workspace)
            
        # Install deps
        run_command("uv sync", cwd=workspace)
        print("Python setup complete (via uv). Virtual environment created.")
    else:
        # Fallback to pip
        venv_dir = workspace / ".venv"
        if not venv_dir.exists():
            print("Creating virtual environment...")
            run_command(f"{sys.executable} -m venv .venv", cwd=workspace)
        
        # Determine pip executable in venv
        if os.name == 'nt':
            pip_exe = venv_dir / "Scripts" / "pip"
        else:
            pip_exe = venv_dir / "bin" / "pip"
            
        # Upgrade pip
        run_command(f"{pip_exe} install --upgrade pip", cwd=workspace)
        
        # Install requirements
        if (workspace / "requirements.txt").exists():
            run_command(f"{pip_exe} install -r requirements.txt", cwd=workspace)
            print("Requirements installed.")
        else:
            print("No requirements.txt found.")
            
        print("Python setup complete (via pip).")
        if os.name == 'nt':
            print(f"Activate with: {venv_dir}\\Scripts\\activate")
        else:
            print(f"Activate with: source {venv_dir}/bin/activate")

def setup_cpp(workspace):
    print(f"\nSetting up C++ workspace in {workspace}...")
    build_dir = workspace / "build"
    
    if (workspace / "CMakeLists.txt").exists():
        run_command("cmake ..", cwd=build_dir)
        run_command("cmake --build .", cwd=build_dir)
    elif (workspace / "Makefile").exists():
        run_command("make", cwd=workspace)
    else:
        print("No build system found (CMakeLists.txt or Makefile missing).")

def setup_java(workspace):
    print(f"\nSetting up Java workspace in {workspace}...")
    if (workspace / "pom.xml").exists():
        run_command("mvn install", cwd=workspace)
    elif (workspace / "build.gradle").exists():
        gradle_cmd = "gradlew.bat" if os.name == 'nt' else "./gradlew"
        if not (workspace / gradle_cmd).exists():
            gradle_cmd = "gradle" # Try system gradle
        
        run_command(f"{gradle_cmd} build", cwd=workspace)
    else:
        print("No build system found (pom.xml or build.gradle).")

def prep_workspace(workspace="."):
    workspace = Path(workspace).resolve()
    if not workspace.exists():
        print(f"Error: Workspace {workspace} does not exist.")
        return

    detected = detect_language(workspace)
    lang = None
    
    if detected:
        print(f"Detected language: {detected.upper()}")
        response = input(f"Proceed with setup for {detected.upper()}? (y/n): ")
        if response.lower() == 'y':
            lang = detected
    
    if not lang:
        print("\nSelect language to setup:")
        print("1. Python (using uv)")
        print("2. C++ (CMake/Make)")
        print("3. Java (Maven/Gradle)")
        choice = input("Enter choice (1-3): ")
        
        if choice == '1': lang = "python"
        elif choice == '2': lang = "cpp"
        elif choice == '3': lang = "java"
        else:
            print("Invalid choice.")
            return

    if lang == "python":
        setup_python(workspace)
    elif lang == "cpp":
        setup_cpp(workspace)
    elif lang == "java":
        setup_java(workspace)

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    prep_workspace(target)