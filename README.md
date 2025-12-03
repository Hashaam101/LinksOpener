# LinksOpener

A utility to open a list of links from a file in your default web browser, with both a graphical user interface (GUI) and a command-line interface (CLI).

## Features

- **Dual Mode**: Run with a simple GUI or entirely from the command line.
- **Customizable**: Set the delay between opening links.
- **Flexible**: Choose whether to open the first link in a new window or a new tab.
- **Smart URL Handling**: Automatically adds `http://` to URLs without a scheme.
- **Cross-Platform**: Built with Python's standard library to run on Windows, macOS, and Linux.

## Quick Start

### GUI Mode (Default)

To run the application with the graphical interface, simply execute the script:

```bash
python links_opener.py
```

The GUI allows you to:
- Browse for a links file.
- Set the delay between opening links.
- Toggle whether the first link opens in a new window.
- Start and stop the process.

### Command-Line (CLI) Mode

To use the command-line interface, use the `--nogui` flag.

```bash
python links_opener.py --nogui [options] [file]
```

**Arguments:**

- `file` (optional): Path to the text file with one URL per line. Defaults to `links.txt`.
- `--nogui`: Run in command-line mode.
- `-d, --delay`: Delay (in seconds) between opening links. Default is `0.4`.
- `--no-window`: Open all links in new tabs, instead of the first in a new window.

**CLI Examples:**

- Open links from the default `links.txt`:
  ```bash
  python links_opener.py --nogui
  ```

- Open links from a custom file with a 1-second delay:
  ```bash
  python links_opener.py --nogui -d 1 my_links.txt
  ```

## Links File Format

Create a text file (e.g., `links.txt`) and add one URL per line.

**Example `links.txt`:**
```
https://example.com
github.com
news.ycombinator.com
```

## Programmatic Usage

You can import and use the core function in your own Python scripts:

```python
from links_opener import open_links_in_browser

# Example: Open links with a half-second delay
open_links_in_browser('my_links.txt', delay=0.5, first_in_new_window=False)
```

## Requirements

- Python 3.6+
- No external packages are required.

## License

This utility is provided as-is. You are free to modify and reuse it as needed.