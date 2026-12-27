"""treediff - compare two directory trees by file content.

Prints added, removed and modified files relative to the first tree, using
SHA-256 of file contents so touched-but-identical files are not reported.
Exit codes: 0 identical, 1 differences found, 2 usage or IO error.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import sys
from pathlib import Path


def digest(path):
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def index_tree(root, ignore=()):
    root = Path(root)
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    files = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        if any(fnmatch.fnmatch(relative, pattern) for pattern in ignore):
            continue
        files[relative] = digest(path)
    return files


def compare(left, right, ignore=()):
    left_files = index_tree(left, ignore)
    right_files = index_tree(right, ignore)
    added = sorted(set(right_files) - set(left_files))
    removed = sorted(set(left_files) - set(right_files))
    modified = sorted(
        name for name in set(left_files) & set(right_files) if left_files[name] != right_files[name]
    )
    return {"added": added, "removed": removed, "modified": modified}


def render(result):
    lines = []
    for name in result["added"]:
        lines.append("+ %s" % name)
    for name in result["removed"]:
        lines.append("- %s" % name)
    for name in result["modified"]:
        lines.append("~ %s" % name)
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Compare two directory trees by content.")
    parser.add_argument("left", help="baseline directory")
    parser.add_argument("right", help="directory to compare against the baseline")
    parser.add_argument(
        "--ignore",
        action="append",
        default=[],
        metavar="GLOB",
        help="skip paths matching this glob (repeatable), e.g. --ignore '*.pyc'",
    )
    parser.add_argument("--quiet", action="store_true", help="print nothing, only set the exit code")
    args = parser.parse_args(argv)
    try:
        result = compare(args.left, args.right, args.ignore)
    except (NotADirectoryError, OSError) as exc:
        print("treediff: %s" % exc, file=sys.stderr)
        return 2
    if not args.quiet:
        output = render(result)
        if output:
            print(output)
    return 0 if not any(result.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
