# LinksOpener

Small utility to open a list of links in your default web browser.

Behavior
- Reads a plain text file containing one URL per line (default: `links.txt`).
- The first URL is opened in a new browser window.
- Remaining URLs are opened as new tabs in that same window (browser/tab behavior depends on the platform and browser).
- If a line has no URL scheme (no `http://` or `https://`), the script will add `http://` automatically.

Files
- `links_opener.py` — the script that reads the links file and opens each link.
- `requirements.txt` — notes that this script uses only the Python standard library (no external packages required).

Example `links.txt`
```
https://example.com
github.com
news.ycombinator.com
```

Quick usage (cmd.exe)

Run with the default `links.txt` in the same folder:

```cmd
python links_opener.py
```

Run with a custom file path:

```cmd
python links_opener.py my_links.txt
```

Programmatic usage

If you prefer to call the function from Python (for example to change the delay between opening tabs), you can do that too:

```python
from LinksOpener.links_opener import open_links
open_links('my_links.txt', delay=0.5)
```

Notes and troubleshooting
- Browser/tab behavior is determined by the OS and browser. Some browsers may open a new window for every URL depending on user settings or launched state.
- The script includes a short `delay` between opening links to improve reliability. If your browser is slow to accept new tabs, increase the `delay` by calling `open_links()` with a larger value.
- Empty lines and whitespace are ignored.
- The script will raise a `FileNotFoundError` if the links file is not present, and `ValueError` if the file contains no valid links.

Python version
- The script is written for Python 3.6+ (it uses only standard library features). If you want to enforce a minimum version, add it to `requirements.txt` or your project metadata.

License / attribution
- This small utility is provided as-is. Modify and reuse as you need.

If you'd like I can:
- Add an option parser (argparse) to control delay or open-in-new-window behavior from the command line.
- Add a small test harness (pytest) to validate link normalization and file handling.
