"""One container image that runs unchanged on Cloud Run and Azure Container Apps."""
import json
import os
import signal
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

STARTED = time.time()
VERSION = os.environ.get("APP_VERSION", "dev")


def platform() -> dict:
    """Work out where we are from the variables each platform injects."""
    env = os.environ
    if "K_SERVICE" in env:
        return {"cloud": "gcp", "platform": "Cloud Run", "service": env["K_SERVICE"],
                "revision": env.get("K_REVISION", ""), "region": env.get("REGION", "")}
    if "CONTAINER_APP_NAME" in env:
        return {"cloud": "azure", "platform": "Azure Container Apps", "service": env["CONTAINER_APP_NAME"],
                "revision": env.get("CONTAINER_APP_REVISION", ""), "region": env.get("REGION", "")}
    return {"cloud": "local", "platform": "local", "service": socket.gethostname(), "revision": "", "region": ""}


class Handler(BaseHTTPRequestHandler):
    server_version = "multicloud-run"

    def log_message(self, fmt, *args):
        # one JSON line per request; both platforms ship stdout to their log service
        print(json.dumps({"severity": "INFO", "path": self.path, "status": args[1] if len(args) > 1 else ""}),
              flush=True)

    def _send(self, code: int, payload: dict) -> None:
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self._send(200, {"message": "Hello from multicloud-run", "version": VERSION,
                             "uptime_seconds": round(time.time() - STARTED, 1), **platform()})
        elif self.path == "/healthz":
            self._send(200, {"status": "ok"})
        else:
            self._send(404, {"error": "not found"})


def main() -> None:
    port = int(os.environ.get("PORT", "8080"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)

    # Both platforms send SIGTERM before stopping an instance
    def stop(*_):
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, stop)
    print(json.dumps({"severity": "INFO", "message": f"listening on {port}", **platform()}), flush=True)
    server.serve_forever()
    server.server_close()
    sys.exit(0)


if __name__ == "__main__":
    main()
