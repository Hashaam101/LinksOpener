import webbrowser
import time
import os
import sys
from urllib.parse import urlparse

# links_opener.py
"""
Read a text file of links (one per line) and open them in the default browser:
- First link is opened in a new browser window
- Remaining links are opened as new tabs in that same window
"""


def _normalize_url(url: str) -> str:
    url = url.strip()
    if not url:
        return ''
    parsed = urlparse(url)
    if not parsed.scheme:
        url = 'http://' + url
    return url

def open_links(file_path: str = 'links.txt', delay: float = 0.4):
    """
    Open links listed in file_path (one per line).
    delay (seconds) is the pause between opening links to improve reliability.
    """
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"Links file not found: {file_path}")

    with open(file_path, 'r', encoding='utf-8') as f:
        raw_lines = f.readlines()

    # Clean and filter lines
    links = [_normalize_url(l) for l in raw_lines]
    links = [l for l in links if l]  # remove blanks

    if not links:
        raise ValueError("No links found in file.")

    # Open first in new window
    first = links[0]
    webbrowser.open_new(first)
    time.sleep(delay)

    # Open the rest as new tabs
    for link in links[1:]:
        webbrowser.open_new_tab(link)
        time.sleep(delay)

if __name__ == '__main__':
    # Usage: python links_opener.py [path_to_links.txt]
    path = sys.argv[1] if len(sys.argv) > 1 else 'links.txt'
    try:
        open_links(path)
    except Exception as e:
        print(f"Error: {e}")