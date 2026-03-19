from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, DirectoryTree, Label, Input, ListView, ListItem, Button, Static
from textual.containers import Container, Vertical, Horizontal, ScrollableContainer
from textual.binding import Binding
from textual.screen import ModalScreen, Screen
from textual import on
import shutil
import os
from pathlib import Path

# Import existing utilities
try:
    import directoriest
except ImportError:
    # Fallback if running outside of package context for testing
    import sys
    sys.path.append(os.getcwd())
    import directoriest

class ConfirmScreen(ModalScreen[bool]):
    """Screen for confirming an action."""
    
    DEFAULT_CSS = """
    ConfirmScreen {
        align: center middle;
    }
    
    #dialog {
        grid-size: 2;
        grid-gutter: 1 2;
        grid-rows: 1fr 3;
        padding: 0 1;
        width: 60;
        height: 11;
        border: thick $background 80%;
        background: $surface;
    }
    
    #question {
        column-span: 2;
        height: 1fr;
        width: 1fr;
        content-align: center middle;
    }
    
    Button {
        width: 100%;
    }
    """

    def __init__(self, message: str):
        super().__init__()
        self.message = message

    def compose(self) -> ComposeResult:
        yield Container(
            Label(self.message, id="question"),
            Label("Press 'y' to confirm, any other key to cancel.", id="instruction"),
            id="dialog",
        )

    def on_key(self, event):
        if event.key == "y":
            self.dismiss(True)
        else:
            self.dismiss(False)

class InputScreen(ModalScreen[str]):
    """Screen for getting text input."""
    
    DEFAULT_CSS = """
    InputScreen {
        align: center middle;
    }
    
    #input-dialog {
        width: 60;
        height: auto;
        border: thick $background 80%;
        background: $surface;
        padding: 1 2;
    }
    """

    def __init__(self, prompt: str, initial_value: str = ""):
        super().__init__()
        self.prompt = prompt
        self.initial_value = initial_value

    def compose(self) -> ComposeResult:
        with Container(id="input-dialog"):
            yield Label(self.prompt)
            yield Input(value=self.initial_value, placeholder="Path/Name...")

    @on(Input.Submitted)
    def on_submit(self, event: Input.Submitted):
        self.dismiss(event.value)

class FileManagerApp(App):
    """A Textual app to manage files."""

    CSS = """
    DirectoryTree {
        border: solid cyan;
        height: 100%;
    }
    """

class DuplicateScreen(Screen):
    """Screen for managing duplicates."""
    
    CSS = """
    DuplicateScreen {
        layers: base overlay;
    }
    
    #main-container {
        layout: horizontal;
        height: 100%;
    }
    
    #sidebar {
        width: 30%;
        height: 100%;
        border-right: solid white;
        background: $boost;
    }
    
    #content-area {
        width: 70%;
        height: 100%;
        padding: 1 2;
    }
    
    .group-item {
        padding: 1;
        border-bottom: solid $primary-background-lighten-2;
    }
    
    .file-item {
        margin: 1;
        padding: 1;
        border: solid $accent;
    }
    
    .file-path {
        text-style: bold;
    }
    """
    
    BINDINGS = [("escape", "app.pop_screen", "Back")]

    def compose(self) -> ComposeResult:
        from textual.widgets import ListView, ListItem, Button, Static, ScrollableContainer
        
        yield Header()
        yield Container(
            Vertical(
                Label("Duplicate Groups", classes="header"),
                ListView(id="group-list"),
                id="sidebar"
            ),
            ScrollableContainer(
                Label("Select a group to view details.", id="status-label"),
                Vertical(id="details-container"),
                id="content-area"
            ),
            id="main-container"
        )
        yield Footer()

    def on_mount(self) -> None:
        self.load_duplicates()

    def load_duplicates(self) -> None:
        import filest
        self.duplicates = filest.find_duplicate_files(os.getcwd())
        
        list_view = self.query_one("#group-list", ListView)
        list_view.clear()
        
        if not self.duplicates:
            self.query_one("#status-label", Label).update("No duplicates found.")
            return

        from textual.widgets import ListItem, Label
        for i, group in enumerate(self.duplicates):
            file_name = group[0].name
            list_view.append(ListItem(Label(f"{file_name} ({len(group)} files)"), id=f"group-{i}"))
            
    @on(ListView.Selected)
    def on_group_selected(self, event: ListView.Selected) -> None:
        item_id = event.item.id
        if not item_id: return
        
        index = int(item_id.split("-")[1])
        group = self.duplicates[index]
        
        container = self.query_one("#details-container", Vertical)
        container.remove_children()
        
        self.query_one("#status-label", Label).update(f"Duplicate Group {index+1}")
        
        from textual.widgets import Button, Static
        from textual.containers import Horizontal
        
        for f in group:
            with Container(classes="file-item"):
                container.mount(Label(str(f), classes="file-path"))
                # Delete button
                btn = Button("Delete", variant="error", id=f"del-{str(f)}")
                btn.action_delete = self.create_delete_callback(f, index)
                container.mount(btn)

    def create_delete_callback(self, path, group_index):
        def delete_file() -> None:
            try:
                os.remove(path)
                self.notify(f"Deleted {path}")
                # Refresh logic is complex, for now just reload everything
                self.load_duplicates()
                self.query_one("#details-container", Vertical).remove_children()
                self.query_one("#status-label", Label).update("Refreshed. Select a group.")
            except Exception as e:
                self.notify(f"Error: {e}", severity="error")
        return delete_file

    @on(Button.Pressed)
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id and event.button.id.startswith("del-"):
            # Trigger the custom callback stored on the button
             if hasattr(event.button, "action_delete"):
                 event.button.action_delete()

class FileManagerApp(App):
    """A Textual app to manage files."""

    CSS = """
    DirectoryTree {
        border: solid cyan;
        height: 100%;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("d", "delete_item", "Delete"),
        Binding("m", "move_item", "Move"),
        Binding("z", "zip_directory", "Zip Folder"),
        Binding("D", "open_duplicates", "Find Duplicates"),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        yield DirectoryTree("./")
        yield Footer()

    def on_mount(self) -> None:
        self.query_one(DirectoryTree).focus()
        
    def action_open_duplicates(self) -> None:
        self.push_screen(DuplicateScreen())

    def action_delete_item(self) -> None:
        tree = self.query_one(DirectoryTree)
        if tree.cursor_node:
            path = tree.cursor_node.data.path
            
            def check_confirm(confirmed: bool) -> None:
                if confirmed:
                    try:
                        if path.is_dir():
                            directoriest.delete_directory(path)
                        else:
                            os.remove(path)
                        self.notify(f"Deleted: {path}")
                        # Refresh tree? Textual's DirectoryTree auto-refreshes mostly, 
                        # but we might need to trigger a reload if it doesn't pick it up immediately.
                        # For now let's hope it does or user navigates away and back.
                        # Actually, reloading the node's parent is safer.
                        if tree.cursor_node.parent:
                            tree.reload_node(tree.cursor_node.parent)
                    except Exception as e:
                        self.notify(f"Error deleting: {e}", severity="error")

            self.push_screen(ConfirmScreen(f"Are you sure you want to delete:\n{path}?"), check_confirm)

    def action_move_item(self) -> None:
        tree = self.query_one(DirectoryTree)
        if tree.cursor_node:
            source = tree.cursor_node.data.path
            
            def check_input(destination: str) -> None:
                if destination:
                    try:
                        shutil.move(str(source), destination)
                        self.notify(f"Moved to: {destination}")
                        if tree.cursor_node.parent:
                             tree.reload_node(tree.cursor_node.parent)
                    except Exception as e:
                        self.notify(f"Error moving: {e}", severity="error")
            
            self.push_screen(InputScreen(f"Move '{source.name}' to:", initial_value=str(source)), check_input)

    def action_zip_directory(self) -> None:
        tree = self.query_one(DirectoryTree)
        if tree.cursor_node:
            path = tree.cursor_node.data.path
            if path.is_dir():
                try:
                    directoriest.make_archive(path)
                    self.notify(f"Archived: {path}")
                    # Reload parent to show new zip file
                    if tree.cursor_node.parent:
                        tree.reload_node(tree.cursor_node.parent)
                except Exception as e:
                    self.notify(f"Error zipping: {e}", severity="error")
            else:
                self.notify("Can only zip directories!", severity="warning")

if __name__ == "__main__":
    app = FileManagerApp()
    app.run()
