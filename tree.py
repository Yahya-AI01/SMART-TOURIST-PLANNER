import os
import sys

EXCLUDE = {'__pycache__', '.git', '.idea', '.vscode', 'node_modules',
           'venv', 'env', '.venv', 'dist', 'build', '.pytest_cache'}

def walk(path, prefix=""):
    try:
        items = sorted(os.listdir(path))
    except PermissionError:
        return
    dirs = [i for i in items if os.path.isdir(os.path.join(path, i)) and i not in EXCLUDE]
    files = [i for i in items if os.path.isfile(os.path.join(path, i))]
    all_items = dirs + files
    for i, item in enumerate(all_items):
        full = os.path.join(path, item)
        is_last = (i == len(all_items) - 1)
        connector = "└── " if is_last else "├── "
        extension = "    " if is_last else "│   "
        if os.path.isdir(full):
            print(f"{prefix}{connector}{item}/")
            walk(full, prefix + extension)
        else:
            size = os.path.getsize(full)
            print(f"{prefix}{connector}{item}  ({size:,} bytes)")

root = sys.argv[1] if len(sys.argv) > 1 else "."
print(f"{os.path.basename(os.path.abspath(root))}/")
walk(root)