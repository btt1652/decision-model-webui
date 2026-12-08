#!/usr/bin/env python3
"""Hot-reload dev server for the Decision Model Playground.

Watches project files for changes and prints a notification so you
can refresh the browser.  No external dependencies — uses only the
Python standard library.

Usage:
    python3 serve.py          # serves on http://localhost:8080
    python3 serve.py -p 3000  # custom port
"""

import http.server
import os
import sys
import threading
import time

PORT = 8080
DIRECTORY = os.path.dirname(os.path.abspath(__file__))


def get_file_mtimes(directory):
    """Return a dict of {filepath: mtime} for all files in directory."""
    mtimes = {}
    for root, _dirs, files in os.walk(directory):
        for f in files:
            path = os.path.join(root, f)
            try:
                mtimes[path] = os.stat(path).st_mtime
            except OSError:
                pass
    return mtimes


def watch_for_changes(directory, interval=1.0):
    """Poll for file changes and print a notification."""
    mtimes = get_file_mtimes(directory)
    while True:
        time.sleep(interval)
        new_mtimes = get_file_mtimes(directory)
        changed = []
        for path, mtime in new_mtimes.items():
            if path not in mtimes or mtimes[path] != mtime:
                changed.append(os.path.relpath(path, directory))
        for path in mtimes:
            if path not in new_mtimes:
                changed.append(os.path.relpath(path, directory) + " (deleted)")
        if changed:
            # Bell character to get terminal attention
            sys.stdout.write("\a")
            sys.stdout.flush()
            print(f"\n[hot-reload] Changed: {', '.join(changed)}")
            print("  → Refresh your browser to see changes.\n")
        mtimes = new_mtimes


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Hot-reload dev server for the Decision Model Playground")
    parser.add_argument("-p", "--port", type=int, default=PORT, help="Port to serve on (default: 8080)")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind to (default: 127.0.0.1, use 0.0.0.0 for network access)")
    args = parser.parse_args()

    handler = http.server.SimpleHTTPRequestHandler
    handler.directory = DIRECTORY

    # Start file watcher in a daemon thread
    watcher = threading.Thread(
        target=watch_for_changes,
        args=(DIRECTORY,),
        daemon=True,
    )
    watcher.start()

    server = http.server.HTTPServer((args.host, args.port), handler)
    print(f"Serving http://{args.host}:{args.port}/  (directory: {DIRECTORY})")
    print("Watching for file changes… (Ctrl+C to stop)\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.server_close()


if __name__ == "__main__":
    main()
