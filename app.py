"""Run with python app.py. The web interface is local and needs no packages."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import json
from clinic import QUESTIONS, evaluate
import webbrowser
from routing import database, route


class Desk(BaseHTTPRequestHandler):
    def reply(self, status, mime, body):
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/clinic":
            page = Path(__file__).with_name("clinic.html").read_text(encoding="utf8")
            return self.reply(200, "text/html", page.replace("__QUESTIONS__",json.dumps(QUESTIONS)).encode())
        if self.path != "/":
            return self.send_error(404)
        self.reply(200, "text/html", Path(__file__).with_name("index.html").read_bytes())

    def do_POST(self):
        if (self.path not in ("/preview", "/save", "/clinic/preview", "/clinic/save") or
                self.headers.get("Origin") != self.server.origin or
                self.headers.get_content_type() != "application/json"):
            return self.send_error(403)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 1024:
                raise ValueError
            data = json.loads(self.rfile.read(size))
            if self.path.startswith("/clinic/"):
                if not isinstance(data,dict) or set(data)!={"site","topic","stamp","answers"} or not all(
                        isinstance(data[k],str) for k in ("site","topic","stamp")):
                    raise ValueError
                result = evaluate(self.server.db,data,self.path=="/clinic/save")
                return self.reply(200,"application/json",json.dumps(result).encode())
            if not isinstance(data, dict) or set(data) != {"site","topic","impact","date","time"}:
                raise ValueError
            if not all(isinstance(v, str) for v in data.values()):
                raise ValueError
            result = route(self.server.db, **data, save=self.path == "/save")
        except (ValueError, TypeError, KeyError):
            return self.reply(400, "application/json", b'{"error":"Check the fields and use a 2027 date."}')
        self.reply(200, "application/json", json.dumps(result).encode())


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 0), Desk) as server:
        server.db = database()
        server.origin = f"http://127.0.0.1:{server.server_port}"
        print("Open", server.origin + "/clinic", "in your browser. Press Ctrl+C to stop.", flush=True)
        webbrowser.open(server.origin + "/clinic")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.db.close()
