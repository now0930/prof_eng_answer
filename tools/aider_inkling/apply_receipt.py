"""Apply a narrowly anchored V6 validation receipt change, idempotently."""
from pathlib import Path
import sys

path = Path(sys.argv[1])
text = path.read_text(encoding='utf-8')
marker = '    # Receipt for the separate reviewed publication stage.\n'
if marker in text:
    if 'validation_receipt.json' not in text or 'import hashlib\n' not in text:
        sys.exit('Incomplete existing receipt change; review manually')
    sys.exit(0)
anchor = '    validation.after()\n'
if text.count(anchor) != 1 or text.count('import fcntl\n') != 1:
    sys.exit('Unknown develop.py revision; do not overwrite')
addition = '''
    # Receipt for the separate reviewed publication stage.
    (ctx.run_dir / "validation_receipt.json").write_text(
        json.dumps({
            "head": ctx.git("rev-parse", "HEAD").decode().strip(),
            "patch_sha256": hashlib.sha256(ctx.git("diff", "HEAD", "--binary")).hexdigest(),
            "pytest_exit": 0,
        }, indent=2), encoding="utf-8",
    )
'''
text = text.replace('import fcntl\n', 'import fcntl\nimport hashlib\n', 1)
text = text.replace(anchor, anchor + addition, 1)
compile(text, str(path), 'exec')
path.write_text(text, encoding='utf-8')
