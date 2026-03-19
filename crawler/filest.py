import shutil
from pathlib import Path
import config_loader
from directoriest import make_directory, delete_directory
from rich import print as rprint
import hashlib
from collections import defaultdict

# Global removed, loaded dynamically

def find_files(directory, extension=None):
    count = 0
    files = []
    for item in directory.iterdir():
        if item.is_file():
            if extension is None or item.suffix == extension:
                files.append(item)
                count += 1
    return files
    
def move_files_by_extension(source):
    config = config_loader.load_config()
    rules = config.get("rules", {})
    
    # Merge system ignores with user config ignores
    effective_ignored = set(config.get("ignore_files", []))

    # Optimization: Pre-compute lookups with priority preservation
    # Rules are ordered by priority (0 = highest)
    extension_map = {} # extension -> (folder, priority_index)
    complex_rules = [] # (priority_index, folder, name_patterns)

    for idx, (folder, criteria) in enumerate(rules.items()):
        # Fill extension map (First rule to claim extension wins)
        for ext in criteria.get("extensions", []):
            ext = ext.lower()
            if ext not in extension_map:
                extension_map[ext] = (folder, idx)
        
        # Store complex name rules
        if "name_contains" in criteria:
            patterns = [p.lower() for p in criteria["name_contains"]]
            complex_rules.append((idx, folder, patterns))
    
    for item in source.iterdir():
        if not item.is_file():
            continue
            
        # Ignore specific system/config files
        if item.name in effective_ignored:
            continue
            
        extension = item.suffix.lower()
        target_folder = None
        
        # 1. Get candidate from extension map (Simple Match)
        candidate_folder, candidate_priority = extension_map.get(extension, (None, float('inf')))
        
        # 2. Check Complex Rules, but only those with HIGHER priority than candidate
        for rule_idx, rule_folder, patterns in complex_rules:
            if rule_idx > candidate_priority:
                # We already have a better (higher priority) candidate from extension map
                # Since complex_rules is ordered, further rules are also lower priority
                break
                
            # Check name patterns
            match = False
            for p in patterns:
                if p in item.name.lower():
                    match = True
                    break
            
            if match:
                target_folder = source / rule_folder
                break # Found high priority match
        
        # 3. If no complex match, use candidate
        if not target_folder and candidate_folder:
            target_folder = source / candidate_folder
        
        if not target_folder:
            target_folder = source / "others"
            
        make_directory(target_folder)
        
        # Handle Collisions
        destination_path = target_folder / item.name
        if destination_path.exists():
            counter = 1
            while destination_path.exists():
                # Use collision logic from yaml if complex, or simple counter
                new_name = f"{item.stem}_{counter}{item.suffix}"
                destination_path = target_folder / new_name
                counter += 1
                
        shutil.move(item, destination_path)
    
def undo_organization(source):
    # Categories to look for
    config = config_loader.load_config()
    rules = config.get("rules", {})
    folders_to_check = list(rules.keys()) + ["tests", "others"]
    
    for folder_name in folders_to_check:
        folder_path = source / folder_name
        if not folder_path.exists():
            continue
            
        rprint(f"Reversing folder: {folder_name}")
        # Move files back to root
        for item in folder_path.iterdir():
            if item.is_file():
                # Handle Collisions in root
                destination_path = source / item.name
                if destination_path.exists():
                    counter = 1
                    while destination_path.exists():
                        new_name = f"{item.stem}_{counter}{item.suffix}"
                        destination_path = source / new_name
                        counter += 1
                
                try:
                    shutil.move(item, destination_path)
                except Exception as e:
                    rprint(f"[red]Failed to move {item.name}: {e}[/red]")
        
        # Remove folder if empty
        try:
            folder_path.rmdir() 
        except OSError:
            pass # Folder not empty

def find_a_file(filename, directory):
    for item in directory.iterdir():
        if item.is_file() and item.name == filename:
            return item
    return None

def count_lines(file):
    """Returns number of lines in a file."""
    try:
        with open(file, 'r', encoding='utf-8', errors='ignore') as fp:
            return sum(1 for line in fp)
    except Exception:
        return 0

def word_search(word, directory):
    """
    Search for a word in files within a directory. 
    Returns list of tuples (file_path, line_content).
    """
    matches = []
    directory = Path(directory)
    if not directory.exists():
        return []

    for item in directory.iterdir():
        if item.is_file():
            try:
                with open(item, 'r', encoding='utf-8', errors='ignore') as fp:
                    for line in fp:
                        if word in line:
                            matches.append((item, line.strip()))
            except Exception:
                pass
    return matches

def find_duplicate_files(directory):
    """
    Find duplicate files using a heuristic approach for performance:
    1. Filter by file size.
    2. Compare partial hash (first 1k) for same-size files.
    3. Compare full hash for partial-hash collisions.
    Returns list of matches (original_path, duplicate_path).
    """
    directory = Path(directory)
    # Optimization: Only list files, dont read them yet
    files = find_files(directory)
    
    # 1. Group by size
    size_map = defaultdict(list)
    for f in files:
        try:
            size_map[f.stat().st_size].append(f)
        except OSError:
            pass
            
    # Filter potential duplicates (size > 0 and count > 1)
    potential_dupes = []
    for size, file_list in size_map.items():
        if size > 0 and len(file_list) > 1:
            potential_dupes.append(file_list)
            
    duplicates = []
    
    # Helper to hash
    def get_hash(path, full=False):
        hasher = hashlib.md5()
        try:
            with open(path, "rb") as f:
                if full:
                    while chunk := f.read(8192):
                        hasher.update(chunk)
                else:
                    # Partial hash: read first 1k
                    hasher.update(f.read(1024))
            return hasher.hexdigest()
        except OSError:
            return None

    # 2. Check hashes for groups
    for file_group in potential_dupes:
        # A. Partial Hash
        partial_map = defaultdict(list)
        for f in file_group:
            h = get_hash(f, full=False)
            if h:
                partial_map[h].append(f)
                
        # B. Full Hash for partial collisions
        for h_partial, p_files in partial_map.items():
            if len(p_files) < 2:
                continue
                
            full_map = defaultdict(list)
            for f in p_files:
                h_full = get_hash(f, full=True)
                if h_full:
                    full_map[h_full].append(f)
            
            # Add groups with > 1 file
            for h_full, f_list in full_map.items():
                if len(f_list) > 1:
                    duplicates.append(f_list)
                    
    return duplicates

def find_similar_text_files(directory, threshold=0.85):
    """
    Find text files that are similar but not identical.
    Uses difflib.SequenceMatcher.
    Returns groups of similar files: [(file1, file2, similarity_ratio), ...].
    """
    import difflib
    
    directory = Path(directory)
    files = find_files(directory)
    text_files = []
    
    # Filter for probable text files (heuristic: by extension or small read)
    text_extensions = {'.txt', '.md', '.py', '.js', '.ts', '.html', '.css', '.json', '.yaml', '.yml', '.cpp', '.c', '.h'}
    for f in files:
        if f.suffix.lower() in text_extensions:
            text_files.append(f)
            
    similar_pairs = []
    
    # Read content (Limit to small/medium files to avoid memory boom)
    # MAX size 1MB
    LIMIT = 1024 * 1024
    cached_content = {}
    
    for f in text_files:
        try:
            if f.stat().st_size <= LIMIT:
                with open(f, 'r', encoding='utf-8', errors='ignore') as fp:
                    cached_content[f] = fp.read()
        except OSError:
            pass
            
    # Compare
    keys = list(cached_content.keys())
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            f1, f2 = keys[i], keys[j]
            content1, content2 = cached_content[f1], cached_content[f2]
            
            # Quick length check
            l1, l2 = len(content1), len(content2)
            if l1 == 0 or l2 == 0: continue
            if min(l1, l2) / max(l1, l2) < threshold: 
                continue # Lengths match too poorly
                
            ratio = difflib.SequenceMatcher(None, content1, content2).quick_ratio()
            if ratio >= threshold:
                # Real ratio check if quick pass passed
                real_ratio = difflib.SequenceMatcher(None, content1, content2).ratio()
                if real_ratio >= threshold:
                    similar_pairs.append((f1, f2, real_ratio))
                    
    return similar_pairs
