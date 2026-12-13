# Dashboard artifact fragments

The original `dashboard/index.html` is a 6,435,578-byte standalone static educational dashboard. The 17 `index.part.####` UTF-8 files are an exact byte sequence, not independent datasets. Git stores them in small fragments for reliable upload.

From the repository root, run `python dashboard/assemble.py`. The script reassembles `dashboard/index.html` and verifies its original SHA-256. The dashboard and all embedded observations describe synthetic or assumed outcomes, not empirical findings. Do not interpret synthetic utility as human worth.

Fragments are original source content and contain no video files.
