from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

data_file = Path("/app/data/visits.txt")
data_file.parent.mkdir(parents=True, exist_ok=True)

class VisitHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if data_file.exists():
            visits = int(data_file.read_text())
        else:
            visits = 0

        visits += 1
        data_file.write_text(str(visits))

        message = f"Hello! This page has been visited {visits} time(s)."
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(message.encode())

server = HTTPServer(("0.0.0.0", 5000), VisitHandler)
print("App listening on port 5000")
server.serve_forever()