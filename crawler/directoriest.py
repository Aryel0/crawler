import shutil
from pathlib import Path
import config_loader
import zipfile
import os

def get_ignored_dirs():
    config = config_loader.load_config()
    return config.get("ignore_folders", [])

def find_directories(directory):
    count = 0
    directories = []
    ignored = get_ignored_dirs()
    for item in directory.iterdir():
        if item.is_dir() and item.name not in ignored:
            directories.append(item)
            count += 1
    return directories

def make_directory(source):
    source = Path(source)
    if not source.exists():
        source.mkdir(exist_ok=True)
    else:
        print(f"Source {source} already exists")

def delete_directory(source):
    source = Path(source)
    if source.exists():
        shutil.rmtree(source)
    else:
        print(f"Source {source} does not exist")

def make_archive(source, destination=None, exclude_dirs=None):
    source = Path(source)
    if not source.exists():
        print(f"Source {source} does not exist")
        return

    if exclude_dirs is None:
        exclude_dirs = []

    # Determine output filename
    if destination:
        dest_path = Path(destination)
        if dest_path.suffix == '.zip':
            out_file = dest_path
        else:
            # If destination is a directory, verify/create it and append name
            if not dest_path.exists():
                make_directory(dest_path)
            out_file = dest_path / f"{source.name}.zip"
    else:
        out_file = source.with_suffix('.zip')

    ignored_dirs = get_ignored_dirs()
    
    with zipfile.ZipFile(out_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(source):
            # Modify dirs in-place to skip excluded directories
            # Remove excluded dirs (system ignores + function args)
            dirs[:] = [d for d in dirs if d not in ignored_dirs and d not in exclude_dirs and not d.startswith('.')]
            
            for file in files:
                file_path = Path(root) / file
                
                # Logic to prevent zipping the archive file itself if it's being written inside source
                if file_path.resolve() == out_file.resolve():
                    continue
                
                # Avoid zipping artifacts inside archive folder if that passed through checks
                if "archive" in Path(root).parts and "archive" in ignored_dirs:
                    continue

                arcname = file_path.relative_to(source)
                zipf.write(file_path, arcname)
                
    print(f"Archived {source.name} to {out_file}")

def unzip_file(source, destination="."):
    source = Path(source)
    destination = Path(destination)
    if source.exists():
        make_directory(destination) # Ensure dest exists
        shutil.unpack_archive(str(source), str(destination))
        print(f"Extracted {source.name} to {destination}")
    else:
        print(f"Source {source} does not exist")

def move_directory(source, destination):
    source = Path(source)
    destination = Path(destination)
    if source.exists():
        shutil.move(source, destination)
    else:
        print(f"Source {source} does not exist")