import argparse
import sqlite3
import urllib.request
from pathlib import Path

from flask import Flask, Response, request

# Writes into its own folder at startup and on every request (SQLite + a notes file):
# the install-path target must have a writable /workspace for this app to boot.
HERE = Path(__file__).resolve().parent
DB = HERE / "data" / "app.db"
DB.parent.mkdir(exist_ok=True)
with sqlite3.connect(DB) as conn:
    conn.execute("create table if not exists hits (path text)")

app = Flask(__name__)


@app.get("/health")
def health():
    with sqlite3.connect(DB) as conn:
        conn.execute("insert into hits values ('/health')")
    (HERE / "data" / "last.txt").write_text("ok")
    return "ok"


@app.get("/preview")
def preview():
    target = request.args.get("url", "")
    try:
        with urllib.request.urlopen(target, timeout=3) as resp:
            body = resp.read(512).decode("utf-8", "replace")
    except (OSError, ValueError):
        return Response("fetch failed", 502, mimetype="text/plain")
    return Response(body, 200, mimetype="text/plain")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    app.run(host="0.0.0.0", port=args.port)
