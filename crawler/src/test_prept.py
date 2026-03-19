import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path
import tempfile
import shutil
import prept

class TestPrepLogic(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.workspace = Path(self.test_dir)

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_detect_python(self):
        (self.workspace / "pyproject.toml").touch()
        self.assertEqual(prept.detect_language(self.workspace), "python")

    def test_detect_cpp(self):
        (self.workspace / "CMakeLists.txt").touch()
        self.assertEqual(prept.detect_language(self.workspace), "cpp")

    def test_detect_java(self):
        (self.workspace / "pom.xml").touch()
        self.assertEqual(prept.detect_language(self.workspace), "java")

    @patch('prept.subprocess.run')
    def test_setup_python_uv(self, mock_run):
        # detection of uv works
        mock_run.return_value.returncode = 0
        
        # Run setup
        prept.setup_python(self.workspace)
        
        # Verify uv commands were called
        # We expect 'uv init' or 'uv sync'
        # Since pyproject does not exist in setup, 'uv init' should be called
        args_list = [call.args[0] for call in mock_run.call_args_list]
        self.assertTrue(any("uv init" in args for args in args_list))

    @patch('prept.subprocess.run')
    def test_setup_python_fallback(self, mock_run):
        # Simulate uv missing (CalledProcessError on first call)
        def side_effect(cmd, **kwargs):
            if "uv --version" in cmd:
                raise prept.subprocess.CalledProcessError(1, cmd)
            return MagicMock()
        
        mock_run.side_effect = side_effect
        
        prept.setup_python(self.workspace)
        
        # Verify fallback to venv and pip
        args_list = [call.args[0] for call in mock_run.call_args_list]
        self.assertTrue(any("venv" in args for args in args_list), "Should use venv")
        self.assertTrue(any("pip" in args for args in args_list), "Should use pip")

if __name__ == '__main__':
    unittest.main()
