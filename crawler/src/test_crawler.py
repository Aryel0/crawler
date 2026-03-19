import unittest
import shutil
import tempfile
import sys
import os
from pathlib import Path
from io import StringIO

# Ensure we can import the modules by adding the current directory to sys.path
sys.path.append(str(Path(__file__).parent))

import directoriest
import filest
import workspacest

class TestCrawlerSystem(unittest.TestCase):
    def setUp(self):
        self.original_cwd = os.getcwd()
        # Create a temporary directory for testing
        self.test_dir = tempfile.mkdtemp()
        self.test_path = Path(self.test_dir)
        
        # Change to test dir immediately so config_loader picks up local config
        os.chdir(self.test_path)
        
        # Create structure for moving files test
        self.src_dir = self.test_path / "source"
        self.src_dir.mkdir()
        
        # Create a default 802.yaml configuration for tests
        config_content = """
rules:
  docs:
    extensions:
      - .md
      - .txt
  tests:
    extensions:
      - .spec.js
      - .test.js
      - .spec.ts
      - .test.ts
    name_contains:
      - test_
      - _test
      - spec
  src:
    extensions:
      - .py
      - .js
      - .ts
      - .cpp
  configs:
    extensions:
      - .json
      - .yml
  others:
    extensions: []
ignore_folders:
  - .git
  - venv
ignore_files:
  - .env
  - config.py
"""
        (self.test_path / "802.yaml").write_text(config_content)
        # Also put one in src_dir if tests run inside it and config_loader looks up??
        # config_loader checks current dir or parent. src_dir parent is test_path.
        (self.src_dir / "802.yaml").write_text(config_content) 

    def tearDown(self):
        # Restore CWD
        os.chdir(self.original_cwd)
        # Remove the temporary directory after the test
        shutil.rmtree(self.test_dir)

    def test_make_delete_directory(self):
        """Test creating and deleting directories."""
        new_dir = self.test_path / "new_folder"
        
        # Test creation
        directoriest.make_directory(new_dir)
        self.assertTrue(new_dir.exists(), "Directory should exist after make_directory")
        
        # Test deletion
        directoriest.delete_directory(new_dir)
        self.assertFalse(new_dir.exists(), "Directory should not exist after delete_directory")

    def test_make_archive(self):
        """Test creating a zip archive."""
        archive_dir = self.test_path / "archive_me"
        archive_dir.mkdir()
        
        # Create a file inside to ensure archive isn't empty
        (archive_dir / "content.txt").write_text("content")
        
        # Run make_archive
        directoriest.make_archive(archive_dir)
        
        # Check if zip exists
        zip_path = self.test_path / "archive_me.zip"
        self.assertTrue(zip_path.exists(), "Zip archive should be created")
        
        # Clean up zip
        if zip_path.exists():
            zip_path.unlink()
            
    def test_move_directory(self):
        """Test moving a directory."""
        dir_to_move = self.test_path / "origin_dir"
        dir_to_move.mkdir()
        (dir_to_move / "file.txt").touch()
        
        dest_loc = self.test_path / "dest_dir"
        
        # Run move_directory
        directoriest.move_directory(dir_to_move, dest_loc)
        
        self.assertFalse(dir_to_move.exists(), "Original directory should be gone after move")
        self.assertTrue(dest_loc.exists(), "Destination directory should exist")
        self.assertTrue((dest_loc / "file.txt").exists(), "Content should be preserved")

    def test_separate_test_files(self):
        """Test that only source code test files go to 'tests' folder."""
        # Create various test-named files
        (self.src_dir / "test_logic.py").touch()
        (self.src_dir / "utils_test.js").touch()
        (self.src_dir / "test_notes.txt").touch() # Should NOT go to tests
        (self.src_dir / "normal.py").touch()
        
        original_cwd = os.getcwd()
        os.chdir(self.src_dir)
        try:
            filest.move_files_by_extension(self.src_dir)
            
            # Verify locations
            self.assertTrue((self.src_dir / "tests" / "test_logic.py").exists(), "test_logic.py should happen tests")
            self.assertTrue((self.src_dir / "tests" / "utils_test.js").exists(), "utils_test.js should happen tests")
            
            # Non-code test file should go to docs (per .txt rule) or others
            # RULES["docs"] has .txt
            self.assertTrue((self.src_dir / "docs" / "test_notes.txt").exists(), "test_notes.txt should stay in docs")
            
            # Normal code goes to src
            self.assertTrue((self.src_dir / "src" / "normal.py").exists(), "normal.py should go to src")
            
        finally:
            os.chdir(original_cwd)

    def test_ignored_files(self):
        """Test that sensitive files are ignored during organization."""
        # Create sensitive files
        (self.src_dir / ".env").touch()
        (self.src_dir / "config.py").touch()
        (self.src_dir / "normal.py").touch()
        
        filest.move_files_by_extension(self.src_dir)
        
        # Verify ignored files stayed put
        self.assertTrue((self.src_dir / ".env").exists(), ".env should be ignored")
        self.assertTrue((self.src_dir / "config.py").exists(), "config.py should be ignored")
        
        # Verify normal files moved
        self.assertTrue((self.src_dir / "src" / "normal.py").exists(), "normal.py should move")

    def test_ignored_directories(self):
        """Test that system directories are ignored during scan."""
        # Create ignored dirs
        (self.src_dir / "venv").mkdir()
        (self.src_dir / "venv" / "junk.txt").touch()
        (self.src_dir / "normal_dir").mkdir()
        (self.src_dir / "normal_dir" / "ok.txt").touch()

        # We need to call workspacest for this check
        stats = workspacest.scan_workspace(self.src_dir)
        
        # venv should be skipped, so files inside it shouldn't count
        # normal_dir is 1 dir
        # ok.txt is 1 file
        # 802.yaml is 1 file (created in setUp)
        
        self.assertEqual(stats["directories"], 1, "Should count 1 directory (normal_dir) skipping venv")
        self.assertEqual(stats["total_files"], 2, "Should count 2 files (ok.txt + 802.yaml) skipping junk.txt")

    def test_find_files(self):
        """Test finding files with specific extensions."""
        # Create dummy files
        (self.src_dir / "test.txt").touch()
        (self.src_dir / "image.png").touch()
        (self.src_dir / "script.py").touch()
        (self.src_dir / "notes.txt").touch()

        # Capture print output to verify finding count
        captured_output = StringIO()
        sys.stdout = captured_output
        
        # Note: filest.find_files returns None (it prints), but yields if iterated. 
        # The current implementation just prints at the end, let's verify the generator behavior.
        found_txt = list(filest.find_files(self.src_dir, ".txt"))
        
        sys.stdout = sys.__stdout__ # Reset stdout
        
        self.assertEqual(len(found_txt), 2, "Should find exactly 2 .txt files")
        
    def test_move_files_functionality(self):
        """Test moving files based on rules."""
        # Create dummy files
        (self.src_dir / "data.json").touch()
        (self.src_dir / "readme.md").touch()
        (self.src_dir / "unknown.xyz").touch()

        # Run the move function
        original_cwd = os.getcwd()
        os.chdir(self.src_dir)
        try:
            filest.move_files_by_extension(self.src_dir)
            
            # Check if folders were created and files moved
            self.assertTrue((self.src_dir / "configs" / "data.json").exists(), "Json file should move to configs")
            self.assertTrue((self.src_dir / "docs" / "readme.md").exists(), "Md file should move to docs")
            self.assertTrue((self.src_dir / "others" / "unknown.xyz").exists(), "Unknown file should move to others")
            
        finally:
            os.chdir(original_cwd)

    def test_case_sensitivity(self):
        """Test that extensions are matched case-insensitively."""
        (self.src_dir / "UPPER.TXT").touch()
        
        original_cwd = os.getcwd()
        os.chdir(self.src_dir)
        try:
            filest.move_files_by_extension(self.src_dir)
            self.assertTrue((self.src_dir / "docs" / "UPPER.TXT").exists(), "UPPER.TXT should move to docs")
        finally:
            os.chdir(original_cwd)

    def test_file_collision(self):
        """Test handling of duplicate filenames in destination."""
        # Prepare destination with existing file
        docs_dir = self.src_dir / "docs"
        directoriest.make_directory(docs_dir)
        (docs_dir / "notes.txt").write_text("existing content")
        
        # Create source file with same name
        (self.src_dir / "notes.txt").write_text("new content")
        
        original_cwd = os.getcwd()
        os.chdir(self.src_dir)
        try:
            filest.move_files_by_extension(self.src_dir)
            
            # Original file should be untouched
            self.assertEqual((docs_dir / "notes.txt").read_text(), "existing content")
            
            # New file should be renamed (e.g., notes_1.txt) and moved
            # We look for any file starting with notes_ and ending in .txt
            found_renamed = list(docs_dir.glob("notes_*.txt"))
            self.assertTrue(len(found_renamed) > 0, "Should have moved and renamed colliding file")
            self.assertEqual(found_renamed[0].read_text(), "new content")
            
        finally:
            os.chdir(original_cwd)
            
    def test_no_extension(self):
        """Test files with no extension."""
        (self.src_dir / "Dockerfile").touch()
        
        original_cwd = os.getcwd()
        os.chdir(self.src_dir)
        try:
            filest.move_files_by_extension(self.src_dir)
            self.assertTrue((self.src_dir / "others" / "Dockerfile").exists(), "File with no extension should go to others")
        finally:
            os.chdir(original_cwd)


    def test_count_lines(self):
        """Test counting lines in a file."""
        f = self.test_path / "three_lines.txt"
        f.write_text("one\ntwo\nthree")
        count = filest.count_lines(f)
        self.assertEqual(count, 3, "Should count 3 lines")

    def test_word_search(self):
        """Test searching for a word in files."""
        (self.test_path / "found_it.txt").write_text("hello world\nsecret message")
        (self.test_path / "not_here.txt").write_text("just text")
        
        matches = filest.word_search("secret", self.test_path)
        self.assertEqual(len(matches), 1, "Should find 1 match")
        self.assertEqual(matches[0][0].name, "found_it.txt")
        self.assertIn("secret message", matches[0][1])

    def test_find_duplicate_files(self):
        """Test duplicate file finding."""
        # Create matching files
        (self.test_path / "orig.txt").write_text("duplicate content")
        (self.test_path / "dupe.txt").write_text("duplicate content")
        (self.test_path / "unique.txt").write_text("unique content")
        
        dupes = filest.find_duplicate_files(self.test_path)
        # Should return one group
        self.assertEqual(len(dupes), 1, "Should find 1 group of duplicates")
        # List of [file1, file2]
        files = {f.name for f in dupes[0]}
        self.assertEqual(files, {"orig.txt", "dupe.txt"})

    def test_find_similar_text_files(self):
        """Test finding similar text files."""
        # Create similar files (fuzzy)
        (self.test_path / "base.txt").write_text("The quick brown fox jumps over the lazy dog.")
        (self.test_path / "sim.txt").write_text("The quick brown fox jumps over the lazy cat.") # One word diff
        (self.test_path / "diff.txt").write_text("Completely different content here.")
        
        similar = filest.find_similar_text_files(self.test_path, threshold=0.8)
        self.assertEqual(len(similar), 1, "Should find 1 pair of similar files")
        
        f1_name = similar[0][0].name
        f2_name = similar[0][1].name
        pair = {f1_name, f2_name}
        self.assertEqual(pair, {"base.txt", "sim.txt"})


def run_tests_and_grade():
    suite = unittest.TestLoader().loadTestsFromTestCase(TestCrawlerSystem)
    runner = unittest.TextTestRunner(verbosity=0) # verbosity 0 to keep output clean for grading
    result = runner.run(suite)
    
    total_tests = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    passed = total_tests - failures - errors
    
    score = 0
    if total_tests > 0:
        score = (passed / total_tests) * 100
    
    grade = "F"
    if score == 100: grade = "A"
    elif score >= 90: grade = "A-"
    elif score >= 80: grade = "B"
    elif score >= 70: grade = "C"
    elif score >= 60: grade = "D"
    
    print("\n" + "="*40)
    print("       SYSTEM INTEGRITY REPORT")
    print("="*40)
    print(f"Tests Run: {total_tests}")
    print(f"Passed:    {passed}")
    print(f"Failed:    {failures}")
    print(f"Errors:    {errors}")
    print("-" * 40)
    print(f"Final Score: {score:.1f}/100")
    print(f"System Grade: {grade}")
    print("="*40 + "\n")
    
    if not result.wasSuccessful():
        print("Detailed Error Log:")
        for failure in result.failures:
            print(f"FAIL: {failure[0]}")
            print(f"{failure[1]}")
        for error in result.errors:
            print(f"ERROR: {error[0]}")
            print(f"{error[1]}")
            
if __name__ == "__main__":
    run_tests_and_grade()
