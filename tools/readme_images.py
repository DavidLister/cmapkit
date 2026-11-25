"""Mark each image link of README.md with the version of its file.

Usage:

    python tools/readme_images.py

The README gives its images as absolute links to raw.githubusercontent.com,
so that they show on PyPI as well as on GitHub. Browsers and caches may
keep an image under the same link after it has changed. Each link to an
image in docs/img is therefore given a query ?v= holding the first eight
hexadecimal digits of the SHA-256 of the file, so that the link changes
with the image. The script should be run after any image is redrawn.
"""

import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"(https://raw\.githubusercontent\.com/DavidLister/cmapkit/main/"
                  r"(docs/img/[\w.-]+\.png))(\?v=[0-9a-f]+)?")


def main():
    readme = ROOT / "README.md"
    text = readme.read_text()

    def mark(m):
        digest = hashlib.sha256((ROOT / m.group(2)).read_bytes()).hexdigest()[:8]
        return f"{m.group(1)}?v={digest}"

    new, n = LINK.subn(mark, text)
    if new != text:
        readme.write_text(new)
    print(f"{n} image links; README {'updated' if new != text else 'unchanged'}")


if __name__ == "__main__":
    main()
