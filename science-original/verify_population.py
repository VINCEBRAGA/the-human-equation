"""Regenerate the archived population in isolation and verify historical bytes."""
from pathlib import Path
import hashlib
import tempfile
import subprocess
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parent
EXPECTED = "2a11605b0595426e091177cee542d3d24f939e0669f8c6918c01fefa1e535e25"
source = (ROOT / "generate_imagined_lives.py").read_text()
old = "'/mnt/data/1000_imagined_lives.csv'"
assert source.count(old) == 1
with tempfile.TemporaryDirectory() as directory:
    p = Path(directory)
    output = p / "1000_imagined_lives.csv"
    script = p / "generate.py"
    script.write_text(source.replace(old, repr(str(output))))
    subprocess.run([sys.executable, str(script)], check=True)
    data = output.read_bytes()
    assert hashlib.sha256(data).hexdigest() == EXPECTED
    df = pd.read_csv(output)
    assert df.shape == (1000, 41)
    assert df.person_id.is_unique and not df.isna().any().any()
    if len(sys.argv) == 2:
        target = Path(sys.argv[1])
        with target.open("xb") as f:
            f.write(data)
print("Historical population SHA-256 matched.")
