# 🚀 Agent802 Crawler

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Build Status](https://github.com/USER_NAME/REPO_NAME/actions/workflows/python-app.yml/badge.svg)](https://github.com/USER_NAME/REPO_NAME/actions)

**Agent802 Crawler** is a powerful, intelligent file crawler and organizer tool that helps you manage your workspace efficiently. It automates the process of maintaining a clean workspace by intelligently categorizing files, detecting duplicates, and providing deep insights into directory structures.

---

## ✨ Key Features

-   **📂 Smart Organization**: Automatically categorizes files into `src`, `docs`, `assets`, etc., based on configurable rules.
-   **🖥️ Interactive TUI**: A full-featured terminal-based file manager with keyboard navigation.
-   **🔍 Smart Deduplication**: Advanced algorithms to find exact and fuzzy duplicates to reclaim disk space.
-   **🛡️ Safety First**: Respects your environment! Ignores `.git`, `.venv`, `node_modules`, and more.
-   **🔙 Reversible**: Every organization command can be undone via `cli.py reverse`.
-   **📊 Detailed Reporting**: Generates Markdown reports of your workspace structure.
-   **🛠️ Developer Utilities**: Instantly sets up dev environments based on project detection.

---

## 🛠️ Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/USER_NAME/agent802.git
    cd agent802
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

---

## 🚀 Quick Start

The main entry point is `crawler/cli.py`.

### Scan Workspace
Visualize directory structure and file statistics:
```bash
python crawler/cli.py scan [path]
```

### Organize Files
Sort files into semantic categories:
```bash
python crawler/cli.py organize [path]
```

### Launch Interactive TUI
```bash
python crawler/cli.py tui
```

---

## 🏗️ Build & Development

We've provided a build automation script to simplify development:

-   **Test**: `python crawler/build.py test`
-   **Clean**: `python crawler/build.py clean`
-   **Build Package**: `python crawler/build.py build`
-   **Full Cycle**: `python crawler/build.py all`

---

## 📁 Project Structure

-   `crawler/cli.py`: Main entry point.
-   `crawler/tui_app.py`: Textual-based TUI application logic.
-   `crawler/workspacest.py`: Core logic for workspace scanning and reporting.
-   `crawler/filest.py`: Low-level file operations and deduplication.
-   `crawler/build.py`: Build automation script.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
