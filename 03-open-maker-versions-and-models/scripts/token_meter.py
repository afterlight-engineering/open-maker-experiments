"""Count the tokens Open Maker spends, because Open Maker itself doesn't report them.

Open Maker's built-in `api-key` AI uses the Anthropic SDK, and the SDK sends every call to
ANTHROPIC_BASE_URL when that is set. This passes each call on to api.anthropic.com unchanged
and writes one JSON line per call with the usage Anthropic reported:

    uv run python 03-open-maker-versions-and-models/scripts/token_meter.py 8790 /tmp/om-exp03/tokens.jsonl
    ANTHROPIC_BASE_URL=http://127.0.0.1:8790 uv run open-maker ...

To get one task's tokens, add up the lines whose "at" falls between sending /api/say and the
end of its stream.
"""

import http.client
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM = "api.anthropic.com"
FIELDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
SKIPPED = {"host", "accept-encoding", "connection", "content-length", "transfer-encoding"}
write_lock = threading.Lock()


def add(total: dict[str, int], usage: object) -> None:
    if isinstance(usage, dict):
        for name in FIELDS:
            if isinstance(usage.get(name), int):
                total[name] = max(total[name], usage[name])  # message_delta repeats the running count


class Meter(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_POST(self) -> None:  # noqa: N802
        self._pass_on()

    def do_GET(self) -> None:  # noqa: N802
        self._pass_on()

    def _pass_on(self) -> None:
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        headers = {k: v for k, v in self.headers.items() if k.lower() not in SKIPPED}
        upstream = http.client.HTTPSConnection(UPSTREAM, timeout=600)
        upstream.request(self.command, self.path, body=body or None, headers=headers)
        answer = upstream.getresponse()
        self.send_response(answer.status)
        for k, v in answer.getheaders():
            if k.lower() not in SKIPPED:
                self.send_header(k, v)
        self.send_header("Connection", "close")
        self.end_headers()
        self.close_connection = True
        total = dict.fromkeys(FIELDS, 0)
        model, whole = None, b""
        streamed = "event-stream" in (answer.getheader("Content-Type") or "")
        while line := answer.readline():
            self.wfile.write(line)
            self.wfile.flush()
            if not streamed:
                whole += line
            elif line.startswith(b"data: "):
                try:
                    event = json.loads(line[6:])
                except ValueError:
                    continue
                message = event.get("message") or {}
                model = message.get("model") or model
                add(total, message.get("usage"))
                add(total, event.get("usage"))
        if not streamed and self.path.startswith("/v1/messages"):
            try:
                message = json.loads(whole)
                model = message.get("model")
                add(total, message.get("usage"))
            except ValueError:
                pass
        if self.path.startswith("/v1/messages") and any(total.values()):
            with write_lock, open(sys.argv[2], "a") as log:
                log.write(json.dumps({"at": time.time(), "model": model, "status": answer.status, **total}) + "\n")


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Meter).serve_forever()
