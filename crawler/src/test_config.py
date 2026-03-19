import unittest
from unittest.mock import patch
import tempfile
import shutil
from pathlib import Path
import config_loader
import filest
import yaml

class TestConfigIntegration(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.workspace = Path(self.test_dir)
        self.config_path = self.workspace / "802.yaml"
        
        # Create a dummy config
        self.initial_config = {
            "rules": {
                "images": {"extensions": [".jpg", ".png"]},
                "docs": {"extensions": [".txt"]}
            },
            "ignore_folders": ["ignored_dir"]
        }
        with open(self.config_path, "w") as f:
            yaml.dump(self.initial_config, f)

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_load_config(self):
        config = config_loader.load_config(self.config_path)
        self.assertEqual(config["rules"]["images"]["extensions"], [".jpg", ".png"])

    def test_add_rule(self):
        config_loader.add_rule("scripts", ".py", self.config_path)
        config = config_loader.load_config(self.config_path)
        self.assertIn(".py", config["rules"]["scripts"]["extensions"])

    @patch('config_loader.load_config')
    def test_organize_with_config(self, mock_load):
        # Create test files
        (self.workspace / "pic.jpg").touch()
        (self.workspace / "note.txt").touch()
        (self.workspace / "unknown.xyz").touch()
        
        # Mock the config loader to return our test config
        mock_load.return_value = self.initial_config
        
        # Run organization
        filest.move_files_by_extension(self.workspace)
        
        # Verify moves
        self.assertTrue((self.workspace / "images" / "pic.jpg").exists())
        self.assertTrue((self.workspace / "docs" / "note.txt").exists())
        self.assertTrue((self.workspace / "others" / "unknown.xyz").exists())

if __name__ == '__main__':
    unittest.main()
