"""Reassemble the original beta HTML dashboard from byte-for-byte Git source fragments."""
from pathlib import Path
import hashlib

root = Path(__file__).resolve().parent
parts = sorted((root / "payload").glob("index.part.*"))
assert len(parts) == 17, f"Expected 17 dashboard fragments; found {len(parts)}"
assert [p.name for p in parts] == [f"index.part.{i:04d}" for i in range(17)]
data = b"".join(p.read_bytes() for p in parts)
assert len(data) == 6435578, f"Unexpected dashboard size: {len(data)}"
actual = hashlib.sha256(data).hexdigest()
expected = "ebe019c40910157d5dcc7a41e46d20d0c9383bb429e4559291403dae866264d8"
assert actual == expected, f"Dashboard SHA-256 mismatch: {actual}"
(root / "index.html").write_bytes(data)
print(f"PASS: dashboard/index.html {len(data)} bytes; SHA-256 {actual}")
