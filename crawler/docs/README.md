# Agent802 Crawler

A powerful, intelligent file crawler and organizer tool that helps you manage your workspace efficiently.

## Features

* **Smart Organization**: Automatically categorizes files into `src`, `docs`, `assets`, etc.
* **Intelligent Scanning**: Visualize your directory structure and get detailed file statistics.
* **Safety First**: Respects your environment! Ignores `.env`, `config`, `venv`, `.git`, and more.
* **Test Separation**: Automatically detects and separates test files into a `tests/` directory.
* **Undo Capability**: Made a mistake? Run `reverse` to restore your workspace.
* **Smart Deduplication**: Find exact duplicates and slightly modified text files (fuzzy matching).
* **Reporting**: Generates Markdown reports of your workspace structure.
* **Rich UI**: Beautiful terminal output with trees and tables.

## Installation

Ensure you have Python installed. You also need the `rich` library for the UI:

```bash
pip install rich
```

## Usage

The tool is controlled via the `cli.py` script.

### 1. Scan Workspace

Visualize directory structure and file statistics.

```bash
python cli.py scan [path]
```

### 2. Organize Files

Sort files into categories (e.g., `.py` -> `src`, `.jpg` -> `assets`).

```bash
python cli.py organize [path]
```

*Note: Ignored files like `.env` and `config.py` are safely skipped.*

### 3. Undo Organization (Reverse)

Restore files from organized folders back to the root.

```bash
python cli.py reverse [path]
```

### 4. Generate Report

Create a `workspace_report.md` file with detailed stats.

```bash
python cli.py report [path]
```

### 5. Archive & Utilities

Create a single zip archive of the entire workspace into `archive/`.

```bash
python cli.py archive [path]
```

**Undo Archiving** (Delete `archive/` folder):

```bash
python cli.py reverse-archive [path]
```

**Extract Zip**:

```bash
python cli.py unzip [source_zip] [destination_folder]
```

### 6. File Utilities

* **Find a file**: `python cli.py find-file [path] [filename]`
* **Find by extension**: `python cli.py find-files [path] --ext .py`
* **Count Lines**: `python cli.py count-lines [file]`
* **Search**: `python cli.py search [word] [target_folder]`
* **Deep Search**: `python cli.py deep-search [target_folder]` (Combines stats, duplicates, and fuzzy matching).
* **Find Duplicates**: `python cli.py duplicates [target_folder]`
* **Manage Directories**: `mkdir`, `rmdir`, `mvdir` commands available.

## Configuration

The crawler is controlled by `802.yaml`. You can edit this file to change the organization rules or ignored folders.

To add a rule from the CLI:

```bash
python cli.py config add-rule -dir [folder] -ex [extension]
```

To remove a rule:

```bash
python cli.py config remove-rule -dir [folder] -ex [extension]
```

To list all active rules:

```bash
python cli.py config list-rules
```

Example:

```bash
python cli.py config add-rule -dir images -ex .webp
```

## Workspace Prep

Use the `prept.py` script to instantly set up your development environment.

```bash
python prept.py
```

It supports:

* **Python**: Smartly uses `uv` if installed, otherwise falls back to standard `pip`/`venv`.
* **C++**: Configures project using `CMake` or `Make`.
* **Java**: Builds project using `Maven` or `Gradle`.

It automatically detects the language based on files (e.g., `pyproject.toml`, `CMakeLists.txt`) but will always verify with you first.

## Testing

Run the test suite to verify system integrity:

```bash
python run_tests.py
```

## Project Structure

* `cli.py`: Main entry point.
* `workspacest.py`: Core logic for scanning, reporting, and archiving.
* `filest.py`: File manipulation logic (finding, moving, organizing).
* `directoriest.py`: Directory utility functions.
* `tui_app.py`: Textual TUI implementation.

## TUI File Manager

The project includes a keyboard-navigable Textual interface.

**Setup:**
Run `install_tui_deps.bat` to install dependencies.

**Launch:**

```bash
python cli.py tui
# or
python cli.py ui
# or
python tui_app.py
```

**Key Bindings:**

* `q`: Quit
* `d`: Delete selected file/folder (with confirmation)
* `m`: Move/Rename selected file/folder
* `z`: Zip selected folder
* `D`: Open Duplicate Manager (Finds and allows deleting duplicates)
