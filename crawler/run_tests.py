import unittest
import sys
import os

def run_tests():
    # Ensure current directory is in path
    sys.path.append(os.getcwd())
    # Also add src just in case
    sys.path.append(os.path.join(os.getcwd(), 'src'))
    
    loader = unittest.TestLoader()
    # Discover tests in current directory and subdirectories
    suite = loader.discover(start_dir='.', pattern='test_*.py')
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    if not result.wasSuccessful():
        sys.exit(1)

if __name__ == '__main__':
    run_tests()
