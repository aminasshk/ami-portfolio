"""Serve the portfolio and package a download from this workspace on demand."""

import argparse
import io
import shutil
import subprocess
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "dist"
DOWNLOADS = {
    "/__download/ami-portfolio-site.zip": ("ami-portfolio-site.zip", "public"),
    "/__download/02_Source.zip": ("02_Source.zip", "source"),
}


class PreviewHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        download = DOWNLOADS.get(self.path)
        if download is None:
            super().do_GET()
            return

        filename, kind = download
        if kind == "source":
            archive = io.BytesIO(subprocess.check_output(
                ["git", "archive", "--format=zip", "--prefix=ami-portfolio/", "HEAD"],
                cwd=ROOT,
            ))
            history = subprocess.check_output(["git", "bundle", "create", "-", "--all"], cwd=ROOT)
            with ZipFile(archive, "a", compression=ZIP_DEFLATED) as bundle:
                bundle.writestr("ami-portfolio.git.bundle", history)
            data = archive.getvalue()
        else:
            archive = io.BytesIO()
            with ZipFile(archive, "w", compression=ZIP_DEFLATED) as bundle:
                for path in sorted(PUBLIC.rglob("*")):
                    if path.is_file():
                        bundle.write(path, path.relative_to(PUBLIC))
            data = archive.getvalue()

        self.send_response(200)
        self.send_header("Content-Type", "application/zip")
        self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        shutil.copyfileobj(io.BytesIO(data), self.wfile)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=3000)
    parser.add_argument("--bind", default="127.0.0.1")
    options = parser.parse_args()
    handler = partial(PreviewHandler, directory=PUBLIC)
    with ThreadingHTTPServer((options.bind, options.port), handler) as server:
        server.serve_forever()
