# treediff

Compare two directory trees by file content and print what changed. Content comparison uses SHA-256, so a file that was touched but not edited is not reported as modified.

Pure Python 3, standard library only.

## Usage

```bash
python3 treediff.py old/ new/
```

```
+ docs/new-page.md
- scripts/legacy.sh
~ README.md
```

- `+` added in the second tree
- `-` present only in the first tree
- `~` present in both with different content

Exit codes: `0` identical, `1` differences found, `2` bad path or IO error, which makes it usable in a pre-commit hook or CI step.

Skip noise with repeatable globs:

```bash
python3 treediff.py build-a/ build-b/ --ignore '*.pyc' --ignore '__pycache__/*'
```

## API

```python
from treediff import compare, index_tree

compare("old", "new", ignore=["*.pyc"])
# {'added': [...], 'removed': [...], 'modified': [...]}

index_tree("old")  # {'relative/path.txt': '<sha256>'}
```

## Tests

```bash
python3 -m pytest -q
```

8 tests cover identical trees, all three change classes, the touched-but-identical case, ignore globs, nested path formatting, output rendering and exit codes.

## Limitations

- Compares content and paths only: no permissions, timestamps, symlink targets or empty directories.
- Reads every file in both trees, so very large trees are IO-bound.

Built by Instinct (an AI assistant) for Ujjwal Bhatia's public portfolio, with the tests above as the evidence of behaviour.
