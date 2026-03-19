import argparse
import sys
from pathlib import Path
from rich import print as rprint

import workspacest
import filest
import directoriest

def main():
    parser = argparse.ArgumentParser(description="Crawler CLI - Manage your workspace efficiently.")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # --- Workspacest Commands ---
    
    # scan
    parser_scan = subparsers.add_parser("scan", help="Scan workspace recursively and show stats.")
    parser_scan.add_argument("target", nargs="?", default=".", help="Target directory (default: current)")
    parser_scan.add_argument("--no-recursive", action="store_true", help="Disable recursive scanning")

    # report
    parser_report = subparsers.add_parser("report", help="Generate a Markdown report of the workspace.")
    parser_report.add_argument("target", nargs="?", default=".", help="Target directory")
    parser_report.add_argument("--output", default="workspace_report.md", help="Output filename")

    # organize
    parser_organize = subparsers.add_parser("organize", help="Organize files by extension.")
    parser_organize.add_argument("target", nargs="?", default=".", help="Target directory")

    # archive
    parser_archive = subparsers.add_parser("archive", help="Create zip archives of all subdirectories.")
    parser_archive.add_argument("target", nargs="?", default=".", help="Target directory")

    # reverse
    parser_reverse = subparsers.add_parser("reverse", help="Undo organization (move files back to root).")
    parser_reverse.add_argument("target", nargs="?", default=".", help="Target directory")

    # reverse-archive
    parser_reverse_archive = subparsers.add_parser("reverse-archive", help="Undo archiving (delete archive folder).")
    parser_reverse_archive.add_argument("target", nargs="?", default=".", help="Target directory")

    # unzip
    parser_unzip = subparsers.add_parser("unzip", help="Extract a zip file.")
    parser_unzip.add_argument("source", help="Zip file to extract")
    parser_unzip.add_argument("destination", nargs="?", default=".", help="Destination directory")

    # config
    parser_config = subparsers.add_parser("config", help="Manage configuration rules.")
    config_subparsers = parser_config.add_subparsers(dest="config_command", required=True)
    
    # config add-rule
    parser_add_rule = config_subparsers.add_parser("add-rule", help="Add a new file organization rule.")
    parser_add_rule.add_argument("-dir", "--folder", required=True, help="Target folder (e.g. 'images')")
    parser_add_rule.add_argument("-ex", "--extension", required=True, help="File extension (e.g. '.webp')")

    # config list-rules
    parser_list_rules = config_subparsers.add_parser("list-rules", help="List all file organization rules.")
    parser_list_rules.add_argument("target", nargs="?", default=".", help="Target directory")
    parser_list_rules.add_argument("--no-recursive", action="store_true", help="Disable recursive scanning")

    # config remove-rule
    parser_remove_rule = config_subparsers.add_parser("remove-rule", help="Remove a file organization rule.")
    parser_remove_rule.add_argument("-dir", "--folder", required=True, help="Target folder (e.g. 'images')")
    parser_remove_rule.add_argument("-ex", "--extension", required=True, help="File extension (e.g. '.webp')")

    # tui
    parser_tui = subparsers.add_parser("tui", aliases=["ui"], help="Launch the terminal user interface.")

    # --- Filest Commands ---
    
    # find-file (find single file)
    parser_find = subparsers.add_parser("find-file", help="Find a specific file by name.")
    parser_find.add_argument("target", help="Directory to search in")
    parser_find.add_argument("filename", help="Name of the file to find")

    # find-files (by extension)
    parser_finds = subparsers.add_parser("find-files", help="Find all files with a specific extension.")
    parser_finds.add_argument("target", help="Directory to search in")
    parser_finds.add_argument("--ext", help="Extension to filter by (e.g., .py). If omitted, finds all files.")

    # count-lines
    parser_lines = subparsers.add_parser("count-lines", help="Count lines in a file.")
    parser_lines.add_argument("file", help="File to count")

    # search
    parser_search = subparsers.add_parser("search", help="Search for a word in a directory.")
    parser_search.add_argument("word", help="Word to search for")
    parser_search.add_argument("target", nargs="?", default=".", help="Target directory")

    # duplicates
    parser_dupes = subparsers.add_parser("duplicates", help="Find duplicate files.")
    parser_dupes.add_argument("target", nargs="?", default=".", help="Target directory")

    # deep-search
    parser_deep = subparsers.add_parser("deep-search", help="Perform deep analysis (duplicates, similarity, etc).")
    parser_deep.add_argument("target", nargs="?", default=".", help="Target directory")

    # --- Directoriest Commands ---

    # find-dirs
    parser_dirs = subparsers.add_parser("find-dirs", help="List all subdirectories.")
    parser_dirs.add_argument("target", help="Directory to search in")

    # mkdir
    parser_mkdir = subparsers.add_parser("mkdir", help="Create a directory.")
    parser_mkdir.add_argument("path", help="Path to create")

    # rmdir
    parser_rmdir = subparsers.add_parser("rmdir", help="Delete a directory.")
    parser_rmdir.add_argument("path", help="Path to delete")

    # mvdir
    parser_mvdir = subparsers.add_parser("mvdir", help="Move a directory.")
    parser_mvdir.add_argument("source", help="Source directory path")
    parser_mvdir.add_argument("dest", help="Destination path")


    args = parser.parse_args()

    # Dispatch commands
    if args.command == "scan":
        workspacest.scan_workspace(args.target, recursive=not args.no_recursive)
        
    elif args.command == "report":
        workspacest.generate_report(args.target, output_file=args.output)
        
    elif args.command == "organize":
        workspacest.organize_workspace(args.target)
        
    elif args.command == "archive":
        workspacest.make_archives(args.target)

    elif args.command == "reverse":
        workspacest.undo_organization(args.target)
        
    elif args.command == "reverse-archive":
        workspacest.delete_archives(args.target)

    elif args.command == "unzip":
        directoriest.unzip_file(args.source, args.destination)

    elif args.command == "config":
        if args.config_command == "add-rule":
            import config_loader
            if config_loader.add_rule(args.folder, args.extension):
                print(f"Successfully added rule: {args.extension} -> {args.folder}")
            else:
                print(f"Failed to add rule (it might already exist).")
                
        elif args.config_command == "remove-rule":
            import config_loader
            if config_loader.remove_rule(args.folder, args.extension):
                print(f"Successfully removed rule: {args.extension} -> {args.folder}")
            else:
                print(f"Failed to remove rule.")
                
        elif args.config_command == "list-rules":
            import config_loader
            from rich.console import Console
            from rich.table import Table
            
            # Load config from target (if provided) or default
            # Does not support recursive arg logic for loading config, assumes root of target
            path = Path(args.target) / "802.yaml" if args.target != "." else None
            config = config_loader.load_config(path)
            rules = config.get("rules", {})
            
            table = Table(title="Organization Rules")
            table.add_column("Folder", style="cyan")
            table.add_column("Extensions", style="green")
            table.add_column("Name Patterns", style="yellow")
            
            for folder, criteria in rules.items():
                exts = ", ".join(criteria.get("extensions", []))
                names = ", ".join(criteria.get("name_contains", []))
                table.add_row(folder, exts, names)
                
            Console().print(table)
                
    elif args.command == "find-file":
        result = filest.find_a_file(args.filename, Path(args.target))
        if result:
            rprint(f"[bold green]Found:[/bold green] {result}")
        else:
            rprint(f"[bold red]File '{args.filename}' not found in {args.target}[/bold red]")
            
    elif args.command == "find-files":
        results = filest.find_files(Path(args.target), extension=args.ext)
        rprint(f"Found {len(results)} files" + (f" with extension {args.ext}" if args.ext else ""))
        for f in results:
            print(f"- {f.name}")
            
    elif args.command == "find-dirs":
        dirs = directoriest.find_directories(Path(args.target))
        rprint(f"Found {len(dirs)} directories:")
        for d in dirs:
            print(f"- {d.name}")
            
    elif args.command == "mkdir":
        directoriest.make_directory(args.path)
        rprint(f"[green]Directory created: {args.path}[/green]")
        
    elif args.command == "rmdir":
        directoriest.delete_directory(args.path)
        rprint(f"[yellow]Directory deleted: {args.path}[/yellow]")
        
    elif args.command == "mvdir":
        directoriest.move_directory(args.source, args.dest)
        rprint(f"[green]Directory moved from {args.source} to {args.dest}[/green]")
        
    elif args.command == "count-lines":
        count = filest.count_lines(args.file)
        rprint(f"[bold]Total lines in {args.file}:[/bold] {count}")

    elif args.command == "search":
        matches = filest.word_search(args.word, args.target)
        if matches:
            rprint(f"[bold green]Found {len(matches)} matches for '{args.word}':[/bold green]")
            for f, line in matches:
                print(f"{f.name}: {line}")
        else:
            rprint(f"[yellow]No matches found for '{args.word}'[/yellow]")

    elif args.command == "duplicates":
        dupes = filest.find_duplicate_files(args.target)
        if dupes:
            rprint(f"[bold red]Found {len(dupes)} sets of duplicates:[/bold red]")
            for group in dupes:
                print("--- Group ---")
                for f in group:
                    print(f"  {f}")
        else:
            rprint("[green]No duplicates found.[/green]")

    elif args.command == "deep-search":
        # Aggregate analysis
        target = Path(args.target)
        rprint(f"[bold blue]Deep Search Analysis for: {target}[/bold blue]")
        
        # 1. Duplicates
        duplicates = filest.find_duplicate_files(target)
        if duplicates:
            rprint(f"\n[bold red]Found {len(duplicates)} duplicate sets.[/bold red]")
            for group in duplicates:
                print(f"  - {len(group)} identical files: {group[0].name} ...")
        else:
            rprint("\n[green]No exact duplicates found.[/green]")
            
        # 2. Similar Files
        rprint("\n[bold yellow]Checking for similar text files...[/bold yellow]")
        similar = filest.find_similar_text_files(target, threshold=0.85)
        if similar:
            for f1, f2, ratio in similar:
                print(f"  - {f1.name} <--> {f2.name} ({ratio:.0%})")
        else:
            print("  No similar files found.")
            
        # 3. Stats (if single file)
        if target.is_file():
            lines = filest.count_lines(target)
            rprint(f"\n[bold]Lines:[/bold] {lines}")

    elif args.command in ["tui", "ui"]:
        try:
            from tui_app import FileManagerApp
            app = FileManagerApp()
            app.run()
        except ImportError:
            rprint("[bold red]Textual is not installed. Run 'install_tui_deps.bat' first.[/bold red]")

    else:
        parser.print_help()

if __name__ == "__main__":
    main()