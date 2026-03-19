import unittest
import tempfile
import shutil
from pathlib import Path
import sys
from io import StringIO

# Append path to import modules
sys.path.append(str(Path(__file__).parent))

import workspacest

class TestWorkspaceLogic(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.root = Path(self.test_dir)
        
        # Create nested structure
        (self.root / "file1.txt").touch()
        (self.root / "sub").mkdir()
        (self.root / "sub" / "file2.py").touch()
        (self.root / "sub" / "deep").mkdir()
        (self.root / "sub" / "deep" / "file3.json").touch()

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_scan_workspace_recursive(self):
        """Test recursive scanning statistics."""
        stats = workspacest.scan_workspace(self.root, recursive=True)
        
        self.assertIsNotNone(stats)
        self.assertEqual(stats["total_files"], 3)
        self.assertEqual(stats["directories"], 2) # sub, sub/deep
        self.assertEqual(stats["by_extension"][".txt"], 1)
        self.assertEqual(stats["by_extension"][".py"], 1)
        self.assertEqual(stats["by_extension"][".json"], 1)

    def test_scan_workspace_non_recursive(self):
        """Test non-recursive scanning."""
        stats = workspacest.scan_workspace(self.root, recursive=False)
        
        self.assertIsNotNone(stats)
        self.assertEqual(stats["total_files"], 1) # only file1.txt
        self.assertEqual(stats["directories"], 1) # only sub (deep is hidden)
        
def run_tests():
    suite = unittest.TestLoader().loadTestsFromTestCase(TestWorkspaceLogic)
    unittest.TextTestRunner(verbosity=2).run(suite)

if __name__ == "__main__":
    run_tests()
