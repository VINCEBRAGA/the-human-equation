"""Regenerate public story links and their previews from the archive."""
import html
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1] / 'beta/stories'
base = 'https://www.lifny.com/stories/'


def pages():
    archive = (root / 'index.html').read_text()
    for slug, article in re.findall(r'<article id="([a-z0-9-]+)">(.*?)</article>', archive, re.S):
        image = re.search(r'<img .*?src="([A-Za-z0-9.-]+)"', article).group(1)
        title = re.search(r'<h3>(.*?)</h3>', article).group(1)
        excerpt = re.search(r'<p>(.*?)</p>', article, re.S).group(1)
        description = html.escape(html.unescape(re.sub('<[^>]*>', '', excerpt))[:180])
        alt = re.search(r'<img alt="([^"]+)"', article).group(1)
        url = base + slug + '.html'
        yield slug + '.html', f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Lifny</title>
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title} | Lifny">
<meta property="og:description" content="{description}">
<meta property="og:image" content="{base}{image}">
<meta property="og:image:alt" content="{alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{base}{image}">
</head><body>
<a href="./#{slug}">Read {title} on Lifny</a>
<script>location.replace('./#{slug}')</script>
</body></html>
'''


if __name__ == '__main__':
    files = dict(pages())
    assert len(files) == 105
    for filename, content in files.items():
        (root / filename).write_text(content)
