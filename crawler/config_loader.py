import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("Error: PyYAML not found. Install it with: pip install PyYAML")
    sys.exit(1)

CONFIG_FILE = "802.yaml"

DEFAULT_CONFIG = {
    "rules": {},
    "ignore_folders": []
}

def load_config(path=None):
    """Loads the YAML configuration file."""
    if path is None:
        # Priority 1: Check CWD (supports per-project config and tests)
        cwd_path = Path.cwd() / CONFIG_FILE
        if cwd_path.exists():
            path = cwd_path
        else:
            # Priority 2: Use path relative to this module (default/fallback)
            path = Path(__file__).parent / CONFIG_FILE
    else:
        path = Path(path)

    if not path.exists():
        # Fallback to looking in parent directory if running from src
        if (path.parent / f"../{CONFIG_FILE}").resolve().exists():
            path = (path.parent / f"../{CONFIG_FILE}").resolve()
        else:
            return DEFAULT_CONFIG

    try:
        with open(path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
            return config or DEFAULT_CONFIG
    except Exception as e:
        print(f"Error loading config: {e}")
        return DEFAULT_CONFIG

def save_config(config, path=None):
    """Saves the configuration dictionary to YAML."""
    if path is None:
        path = Path(CONFIG_FILE)
    
    try:
        with open(path, "w", encoding="utf-8") as f:
            yaml.dump(config, f, sort_keys=False, default_flow_style=False)
            return True
    except Exception as e:
        print(f"Error saving config: {e}")
        return False

def add_rule(folder, extension, path=None):
    """Adds a new extension rule to the config."""
    config = load_config(path)
    
    if "rules" not in config:
        config["rules"] = {}
        
    if folder not in config["rules"]:
        config["rules"][folder] = {"extensions": []}
        
    if extension not in config["rules"][folder]["extensions"]:
        config["rules"][folder]["extensions"].append(extension)
        if save_config(config, path):
            print(f"Added rule: {extension} -> {folder}")
            return True
    else:
        print(f"Rule already exists: {extension} -> {folder}")
        
    return False

def remove_rule(folder, extension, path=None):
    """Removes an extension rule from the config."""
    config = load_config(path)
    
    if "rules" in config and folder in config["rules"]:
        if extension in config["rules"][folder]["extensions"]:
            config["rules"][folder]["extensions"].remove(extension)
            
            # Clean up empty folder rule if no extensions left
            if not config["rules"][folder]["extensions"] and "name_contains" not in config["rules"][folder]:
                 del config["rules"][folder]
                 
            if save_config(config, path):
                print(f"Removed rule: {extension} -> {folder}")
                return True
                
    print(f"Rule not found: {extension} -> {folder}")
    return False
