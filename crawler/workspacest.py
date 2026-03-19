import filest
import directoriest
import config_loader
from pathlib import Path
from collections import defaultdict
import sys

try:
    from rich.console import Console
    from rich.tree import Tree
    from rich.table import Table
    from rich import print as rprint
except ImportError:
    print("Error: 'rich' library not found. Please install it using 'pip install rich'")
    sys.exit(1)




def scan_workspace(workspace, recursive=True):
    """
    Scans the workspace for files and returns a summary of findings.
    Visualizes structure using a Tree and stats using a Table.
    """
    workspace = Path(workspace)
    if not workspace.exists():
        rprint(f"[bold red]Error: Workspace {workspace} does not exist[/bold red]")
        return None

    stats = {
        "total_files": 0,
        "by_extension": defaultdict(int),
        "directories": 0,
        "files": []
    }


    console = Console()
    tree = Tree(f"[bold blue]{workspace.name}[/bold blue]")
    
    config = config_loader.load_config()
    IGNORED_DIRS = set(config.get("ignore_folders", []))

    def _scan_recursive(current_path, current_tree):
        # Use helper functions to find items
        try:
            dirs = directoriest.find_directories(current_path)
            files = filest.find_files(current_path)
        except PermissionError:
            return

        # Process directories
        for d in sorted(dirs, key=lambda x: x.name.lower()):
            if d.name in IGNORED_DIRS:
                continue
                
            stats["directories"] += 1
            if recursive:
                branch = current_tree.add(f"[bold blue]{d.name}[/bold blue]")
                _scan_recursive(d, branch)
            else:
                current_tree.add(f"[dim blue]{d.name}[/dim blue]")
                
        # Process files
        for f in sorted(files, key=lambda x: x.name.lower()):
            stats["total_files"] += 1
            ext = f.suffix.lower() or "no_extension"
            stats["by_extension"][ext] += 1
            stats["files"].append(f)
            current_tree.add(f"{f.name}")

    with console.status(f"[bold green]Scanning {workspace}..."):
        _scan_recursive(workspace, tree)
    
    # Print Tree
    console.print(tree)
    console.print("\n")

    # Create Stats Table
    table = Table(title="File Statistics", show_header=True, header_style="bold magenta")
    table.add_column("Extension", style="dim")
    table.add_column("Count", justify="right")
    table.add_column("Percentage", justify="right")

    for ext, count in sorted(stats["by_extension"].items(), key=lambda x: x[1], reverse=True):
        percentage = (count / stats["total_files"]) * 100 if stats["total_files"] > 0 else 0
        table.add_row(ext, str(count), f"{percentage:.1f}%")

    console.print(table)
    
    # Summary Panel or Text
    summary_color = "green" if stats["total_files"] > 0 else "yellow"
    rprint(f"[{summary_color}]Scan Complete. Found {stats['total_files']} files in {stats['directories']} directories.[/{summary_color}]")
    
    return stats

def organize_workspace(workspace):
    """
    Organizes the workspace by moving files into categorized folders.
    """
    workspace = Path(workspace)
    if not workspace.exists():
        rprint(f"[bold red]Workspace {workspace} does not exist[/bold red]")
        return

    rprint(f"\n[bold yellow]Organizing {workspace}...[/bold yellow]")
    
    filest.move_files_by_extension(workspace)
    rprint("[bold green]Organization complete.[/bold green]")

def generate_report(workspace, output_file="workspace_report.md"):
    """
    Generates a Markdown report of the workspace.
    """
    stats = scan_workspace(workspace, recursive=True)
    if not stats:
        return

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(f"# Workspace Report: {workspace.name}\n\n")
        f.write(f"**Root Path**: `{workspace.resolve()}`\n\n")
        
        f.write("## Summary\n")
        f.write(f"- **Total Files**: {stats['total_files']}\n")
        f.write(f"- **Total Directories**: {stats['directories']}\n\n")
        
        f.write("## File Statistics\n")
        f.write("| Extension | Count | Percentage |\n")
        f.write("|-----------|-------|------------|\n")
        for ext, count in sorted(stats["by_extension"].items(), key=lambda x: x[1], reverse=True):
            percentage = (count / stats["total_files"]) * 100 if stats["total_files"] > 0 else 0
            f.write(f"| `{ext}` | {count} | {percentage:.1f}% |\n")
        f.write("\n")

    rprint(f"[bold green]Report generated: {output_file}[/bold green]")

def make_archives(workspace):
    """
    Archives the entire workspace into a single zip file in the 'archive' folder.
    """
    workspace = Path(workspace)
    if not workspace.exists():
        rprint(f"[bold red]Workspace {workspace} does not exist[/bold red]")
        return

    archive_dir = workspace / "archive"
    directoriest.make_directory(archive_dir)

    rprint(f"\n[bold yellow]Archiving workspace {workspace.name} to {archive_dir}...[/bold yellow]")
    
    # Create a single zip of the entire workspace, excluding the archive dir itself and system dirs
    exclude = ["archive", ".git", ".venv", "venv", "__pycache__", ".vscode", "node_modules"]
    directoriest.make_archive(workspace, destination=archive_dir, exclude_dirs=exclude)
    
    rprint("[bold green]Archiving complete.[/bold green]")

def undo_organization(workspace):
    """
    Reverses the organization by moving files back to root.
    """
    workspace = Path(workspace)
    if not workspace.exists():
        rprint(f"[bold red]Workspace {workspace} does not exist[/bold red]")
        return

    rprint(f"\n[bold yellow]Reversing organization in {workspace}...[/bold yellow]")
    filest.undo_organization(workspace)
    rprint("[bold green]Reversal complete.[/bold green]")

def delete_archives(workspace):
    """
    Deletes the archive folder (Undo archive).
    """
    workspace = Path(workspace)
    archive_dir = workspace / "archive"
    
    if archive_dir.exists():
        rprint(f"[bold yellow]Deleting archives in {archive_dir}...[/bold yellow]")
        directoriest.delete_directory(archive_dir)
        rprint("[bold green]Archives deleted.[/bold green]")
    else:
        rprint(f"[yellow]No archive directory found in {workspace}[/yellow]")

def deep_scan(workspace):
    pass