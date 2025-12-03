"""CLI wrapper for LinksOpener.open_links

Usage examples:
    python links_cli.py --file links.txt --delay 0.5
    python links_cli.py -f urls.txt -d 0.2 --no-window
"""
import argparse
import sys
from pathlib import Path

# Import the core function from the module in the same folder
try:
    from links_opener import open_links
except Exception:
    # If running from project root, allow importing as package
    try:
        from LinksOpener.links_opener import open_links
    except Exception:
        raise


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Open links in file using your default browser")
    p.add_argument("-f", "--file", default="links.txt", help="Path to text file with one URL per line")
    p.add_argument("-d", "--delay", type=float, default=0.4, help="Delay (seconds) between opening links")
    p.add_argument("--no-window", action="store_true", help="Do not open the first link in a new window (open as tab instead)")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    # Resolve default filename relative to the script location when not provided
    path = Path(args.file)
    if args.file == 'links.txt' and not path.exists():
        alt = Path(__file__).resolve().parent / 'links.txt'
        if alt.exists():
            path = alt
        else:
            print(f"Links file not found in current dir: {path}\nTried fallback next to script: {alt}")
            return 2
    elif not path.exists():
        print(f"Links file not found: {path}")
        return 2

    try:
        if args.no_window:
            # open_links() always opens the first in a new window; emulate 'no-window' by
            # opening all links as tabs: read file and use webbrowser directly.
            from links_opener import _normalize_url
            import webbrowser
            import time

            with open(path, 'r', encoding='utf-8') as f:
                raw = f.readlines()
            links = [_normalize_url(l) for l in raw]
            links = [l for l in links if l]
            if not links:
                print("No links found in file.")
                return 3
            # Open all as new tabs (first as new tab too)
            for url in links:
                webbrowser.open_new_tab(url)
                time.sleep(args.delay)
        else:
            # Attempt to open the first link in a new window. Note: many browsers control
            # whether a new window or new tab is opened based on user settings. If you see
            # a tab instead of a new window, that's controlled by the browser.
            open_links(str(path), delay=args.delay)
    except Exception as exc:
        print(f"Error: {exc}")
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
