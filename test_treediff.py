from pathlib import Path

from treediff import compare, index_tree, main, render


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_identical_trees_report_nothing(tmp_path):
    left = tmp_path / "left"
    right = tmp_path / "right"
    write(left / "a.txt", "same")
    write(right / "a.txt", "same")
    assert compare(left, right) == {"added": [], "removed": [], "modified": []}


def test_added_removed_and_modified_are_classified(tmp_path):
    left = tmp_path / "left"
    right = tmp_path / "right"
    write(left / "keep.txt", "same")
    write(right / "keep.txt", "same")
    write(left / "gone.txt", "old")
    write(right / "new.txt", "new")
    write(left / "changed.txt", "before")
    write(right / "changed.txt", "after")
    result = compare(left, right)
    assert result["added"] == ["new.txt"]
    assert result["removed"] == ["gone.txt"]
    assert result["modified"] == ["changed.txt"]


def test_touched_but_identical_file_is_not_modified(tmp_path):
    left = tmp_path / "left"
    right = tmp_path / "right"
    write(left / "a.txt", "content")
    write(right / "a.txt", "content")
    right.joinpath("a.txt").touch()
    assert compare(left, right)["modified"] == []


def test_ignore_glob_skips_paths(tmp_path):
    left = tmp_path / "left"
    right = tmp_path / "right"
    write(left / "a.pyc", "one")
    write(right / "a.pyc", "two")
    write(left / "keep.txt", "same")
    write(right / "keep.txt", "same")
    result = compare(left, right, ["*.pyc"])
    assert result == {"added": [], "removed": [], "modified": []}


def test_nested_directories_use_relative_posix_paths(tmp_path):
    left = tmp_path / "left"
    write(left / "pkg" / "deep" / "mod.py", "x")
    assert "pkg/deep/mod.py" in index_tree(left)


def test_render_uses_prefixes(tmp_path):
    left = tmp_path / "left"
    right = tmp_path / "right"
    write(left / "gone.txt", "old")
    write(right / "new.txt", "new")
    assert render(compare(left, right)) == "+ new.txt\n- gone.txt"


def test_main_exit_codes(tmp_path):
    left = tmp_path / "left"
    right = tmp_path / "right"
    write(left / "a.txt", "same")
    write(right / "a.txt", "same")
    assert main([str(left), str(right), "--quiet"]) == 0
    write(right / "b.txt", "extra")
    assert main([str(left), str(right), "--quiet"]) == 1


def test_missing_directory_returns_two(tmp_path):
    left = tmp_path / "left"
    write(left / "a.txt", "same")
    assert main([str(left), str(tmp_path / "missing"), "--quiet"]) == 2
