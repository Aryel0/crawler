import filest
from pathlib import Path
import shutil

def verify():
    # Create .env file
    # According to 802.yaml rules: configs -> .env
    # According to our new ignore_files: .env should be ignored.
    
    test_file = Path(".env")
    test_file.touch()
    print(f"Created {test_file}")
    
    # Run organize
    print("Running organize...")
    try:
        filest.move_files_by_extension(Path("."))
    except Exception as e:
        print(f"Error during organize: {e}")
        import traceback
        traceback.print_exc()

    # Check
    if test_file.exists():
        print("SUCCESS: .env remained in root (Ignored).")
        test_file.unlink()
    elif (Path("configs") / ".env").exists():
        print("FAILURE: .env moved to configs/ (NOT Ignored).")
        # Cleanup
        (Path("configs") / ".env").unlink()
    else:
        print("FAILURE: .env is missing entirely.")

if __name__ == "__main__":
    verify()
