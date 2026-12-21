import argparse
import fnmatch
import os
import zipfile
from pathlib import Path


# What a zip leaves out. It is the list of `.gitignore` (the one file every library has), written out here so that the
# script is one file with no other file to read. A test of simplibs-guide keeps the two lists equal; `.git` is the one
# addition: git keeps it, and a zip handed over must not carry the history.
EXCLUDED_FOLDERS = frozenset({".git", ".venv", "venv", "_old", "__pycache__", ".idea", ".pytest_cache", ".mypy_cache", ".ruff_cache", "htmlcov", "node_modules"})
EXCLUDED_ROOT_FOLDERS = frozenset({"dist", "build", "__DOC__"})    # only in the root of the packed folder, like `/dist/`, `/build/` and `/__DOC__/` in `.gitignore`: a library may have a package of that name
EXCLUDED_FOLDER_PATTERNS = ("*.egg-info",)
EXCLUDED_FILE_PATTERNS = ("*.pyc", "*.pyo", "*.pyd", "*.zip", "*.whl", ".coverage", ".coverage.*", ".DS_Store", "Thumbs.db", ".env")
EXCLUDED_ROOT_FILES = frozenset({"_create_files.py", "_create_files_test.txt", "_create_code_zip.py", "_fix_line_endings.py", "_create_batch.py", "_create_bare_batch.py"})    # only in the root of the packed folder, by the whole name, like `/_create_files.py` and the others in `.gitignore`: the tools of `__DOC__/_tools/` when they are copied into the root
EXCLUDED_ROOT_FILE_PATTERNS = ("*_batch.txt",)    # only in the root of the packed folder, like `/*_batch.txt` in `.gitignore`: the batches the tools make, named after the folder


def default_folder() -> Path:
    """The folder this script packs: the one it lies in, or the library when it lies in `__DOC__/_tools/`."""
    here = Path(__file__).resolve().parent
    if here.name == "_tools" and here.parent.name == "__DOC__":
        return here.parent.parent
    return here


def is_excluded_folder(name: str, in_root: bool) -> bool:
    return name in EXCLUDED_FOLDERS or (in_root and name in EXCLUDED_ROOT_FOLDERS) or any(fnmatch.fnmatchcase(name, pattern) for pattern in EXCLUDED_FOLDER_PATTERNS)


def is_excluded_file(relative: Path) -> bool:
    in_root = len(relative.parts) == 1
    if in_root and relative.name in EXCLUDED_ROOT_FILES:
        return True
    patterns = EXCLUDED_FILE_PATTERNS + (EXCLUDED_ROOT_FILE_PATTERNS if in_root else ())
    return any(fnmatch.fnmatchcase(relative.name, pattern) for pattern in patterns)


def collect(folder: Path) -> list[Path]:
    """The files to pack, relative to the folder, in a fixed order."""
    files: list[Path] = []
    for current, subfolders, names in os.walk(folder):
        subfolders[:] = sorted(name for name in subfolders if not is_excluded_folder(name, Path(current) == folder))
        for name in sorted(names):
            relative = (Path(current) / name).relative_to(folder)
            if not is_excluded_file(relative):
                files.append(relative)
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description="Pack a folder into a zip, without what git leaves out. The paths in the zip start in the folder itself.")
    parser.add_argument("folder", nargs="?", type=Path, help="the folder to pack (default: the folder of this script, or the library when the script lies in __DOC__/_tools)")
    parser.add_argument("-o", "--output", type=Path, help="the zip to write (default: <folder name>.zip next to this script)")
    parser.add_argument("--dry-run", action="store_true", help="list the files, write nothing")
    arguments = parser.parse_args()

    folder = (arguments.folder or default_folder()).resolve()
    if not folder.is_dir():
        parser.error(f"not a folder: {folder}")
    output = (arguments.output or Path(__file__).resolve().parent / f"{folder.name}.zip").resolve()

    files = [path for path in collect(folder) if (folder / path).resolve() != output]
    if arguments.dry_run:
        print("\n".join(path.as_posix() for path in files))
        print(f"\nDry run: {len(files)} file{'' if len(files) == 1 else 's'} would be packed into {output}")
        return 0

    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(folder / path, path.as_posix())
    print(f"Packed {len(files)} file{'' if len(files) == 1 else 's'} ({(output.stat().st_size + 1023) // 1024} KB) into {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
