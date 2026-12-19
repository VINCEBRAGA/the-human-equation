from pathlib import Path
p = Path(__file__).resolve().parents[1] / "beta/index.html"
s = p.read_bytes().decode("utf-8")
changes = [
("<title>The Human Equation | Creative preview 08</title>", "<title>The Human Equation | Creative prototype 09</title>"),
("<p>If AI planned dinner six days last week, how often did you actually sit down together?</p>", "<p><strong>What makes a good life in the age of AI?</strong></p><p>If AI planned dinner six days last week, how often did you actually sit down together?</p>"),
("Compare my week →", "Plan my AI week →"),
("Find my profile first →", "Discover my life profile →"),
]
for old, new in changes:
    if s.count(old) != 1:
        raise SystemExit(f"Unexpected baseline: {old}")
    s = s.replace(old, new, 1)
p.write_bytes(s.encode("utf-8"))
print("Prototype 09 applied. Review git diff and run browser tests before committing.")
