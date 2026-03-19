import unittest
import tempfile
import shutil
from pathlib import Path
import workspacest
import directoriest

class TestArchive(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.workspace = Path(self.test_dir)
        
        # Create some folders to archive
        (self.workspace / "src").mkdir()
        (self.workspace / "src" / "main.py").touch()
        (self.workspace / "assets").mkdir()
        (self.workspace / "assets" / "logo.png").touch()

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_make_archives_creates_folder(self):
        workspacest.make_archives(self.workspace)
        
        archive_dir = self.workspace / "archive"
        self.assertTrue(archive_dir.exists(), "Archive folder was not created")
        
        # Check for SINGLE zip file named after workspace
        zip_name = f"{self.workspace.name}.zip"
        self.assertTrue((archive_dir / zip_name).exists(), "Workspace zip missing")
        
        # Check exclusion: ensure 'archive' is not inside the zip
        import zipfile
        with zipfile.ZipFile(archive_dir / zip_name, 'r') as zf:
            file_list = zf.namelist()
            # We expect src/main.py, assets/logo.png
            # We do NOT expect archive/ or .git/
            
            # Normalize paths to check for persistence
            # Use Path objects for comparison to handle separators
            # file_list contains strings (usually forward slashes in zip)
            
            has_src = any(Path(f) == Path("src/main.py") for f in file_list)
            has_assets = any(Path(f) == Path("assets/logo.png") for f in file_list)
            
            # Debug info if failure
            if not has_src or not has_assets:
                print(f"\nZip contents: {file_list}")
            
            self.assertTrue(has_src, "src/main.py not in zip")
            self.assertTrue(has_assets, "assets/logo.png not in zip")
            
            # Exclusion check
            has_archive_inside = any("archive" in f.split("/") for f in file_list)
            self.assertFalse(has_archive_inside, "Recursive archive folder found inside zip!")

        # CRITICAL: Verify original files still exist (it's a copy, not a move)
        self.assertTrue((self.workspace / "src" / "main.py").exists(), "Source file deleted!")
        self.assertTrue((self.workspace / "assets" / "logo.png").exists(), "Source file deleted!")
        
        # Ensure it didn't archive the archive folder recursively (no archive.zip)
        self.assertFalse((archive_dir / "archive.zip").exists(), "Recursive archive detected")

    def test_delete_archives(self):
        # Create archive
        workspacest.make_archives(self.workspace)
        archive_dir = self.workspace / "archive"
        self.assertTrue(archive_dir.exists())
        
        # Delete archive
        workspacest.delete_archives(self.workspace)
        self.assertFalse(archive_dir.exists(), "Archive folder was not deleted")

    def test_unzip(self):
        # Create a dummy zip manually
        import zipfile
        zip_path = self.workspace / "test.zip"
        with zipfile.ZipFile(zip_path, 'w') as zf:
            zf.writestr('test.txt', 'content')
        
        # Unzip to new folder
        dest_dir = self.workspace / "extracted"
        # directoriest.unzip_file expects path strings or objects
        directoriest.unzip_file(zip_path, dest_dir)
        
        self.assertTrue(dest_dir.exists())
        self.assertTrue((dest_dir / "test.txt").exists(), "File not extracted")

if __name__ == '__main__':
    unittest.main()
