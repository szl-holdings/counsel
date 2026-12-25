"""Offline GET contract for the exact files staged by Docker COPY."""
import http.client
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = {"szl-space-hologram.css": "text/css; charset=utf-8",
          "szl-space-hologram.js": "text/javascript; charset=utf-8"}

class DockerSurface(unittest.TestCase):
    def test_container_manifest_and_http(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage = pathlib.Path(tmp)
            for name in re.findall(r"^COPY ([\w.-]+) \./\1$", (ROOT / "Dockerfile").read_text(), re.M):
                shutil.copyfile(ROOT / name, stage / name)
            script = """
import http.client, pathlib, threading
from http.server import ThreadingHTTPServer
from app import Handler
server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
thread = threading.Thread(target=server.serve_forever, daemon=True)
thread.start()
def get(path):
    conn = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=3)
    try:
        conn.request("GET", path)
        result = conn.getresponse()
        return result.status, result.getheader("Content-Type"), result.read()
    finally:
        conn.close()
try:
    assert get("/")[0] == 200
    assert get("/")[2] == get("/index.html")[2] == pathlib.Path("index.html").read_bytes()
    for name, ctype in (("szl-space-hologram.css", "text/css; charset=utf-8"),
                        ("szl-space-hologram.js", "text/javascript; charset=utf-8")):
        code, ct, body = get("/" + name)
        assert code == 200, (name, code)
        assert ct == ctype, (name, ct)
        assert body == pathlib.Path(name).read_bytes()
        assert get("/" + name + "?v=1") == (code, ct, body)
    assert get("/app.py")[0] == 404
    assert get("/../szl-space-hologram.css")[0] == 404
    assert get("/healthz")[0] == 200
    pathlib.Path("szl-space-hologram.css").unlink()
    assert get("/szl-space-hologram.css")[0] == 404
finally:
    server.shutdown()
    server.server_close()
    thread.join()
"""
            subprocess.run([sys.executable, "-c", script], cwd=stage, check=True)
            for name in ASSETS:
                self.assertIn("./" + name, (stage / "index.html").read_text())
                self.assertTrue((ROOT / name).is_file())

if __name__ == "__main__":
    unittest.main()
