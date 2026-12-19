import importlib.util
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse


BASE_DIR = Path(__file__).resolve().parent
ENGINE_PATH = BASE_DIR / "intelligent_career_guidance_agent (1).py"

spec = importlib.util.spec_from_file_location("career_engine", ENGINE_PATH)
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)
engine.LOG_FILE = str(BASE_DIR / "career_guidance_interaction_log.csv")


STATIC_FILES = {
    "/": ("text/html; charset=utf-8", "index.html"),
    "/index.html": ("text/html; charset=utf-8", "index.html"),
    "/styles.css": ("text/css; charset=utf-8", "styles.css"),
    "/app.js": ("application/javascript; charset=utf-8", "app.js"),
}


class CareerServerHandler(BaseHTTPRequestHandler):
    server_version = "CareerCompass/1.0"

    def _json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if not length:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self):
        path = urlparse(self.path).path
        if path in STATIC_FILES:
            content_type, filename = STATIC_FILES[path]
            file_path = BASE_DIR / filename
            body = file_path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self._json(404, {"message": "Not found"})

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            data = self._read_json()
            if path == "/api/recommend":
                profile_result = engine.collect_student_profile(
                    data.get("interests", ""),
                    data.get("skills", ""),
                    data.get("subjects", ""),
                    data.get("work_styles", ""),
                    data.get("goals", ""),
                )
                if profile_result["status"] != "success":
                    engine.log_interaction({}, profile_result)
                    self._json(400, profile_result)
                    return
                profile = profile_result["profile"]
                result = engine.recommend_careers(profile, top_n=5)
                engine.log_interaction(profile, result)
                self._json(200, {"profile": profile, "result": result})
                return

            if path == "/api/adapt":
                adapted = engine.adapt_profile(data.get("profile", {}), data.get("feedback", ""))
                if adapted["status"] != "success":
                    self._json(400, adapted)
                    return
                profile = adapted["profile"]
                result = engine.recommend_careers(profile, top_n=5)
                engine.log_interaction(profile, result, data.get("feedback", ""))
                self._json(200, {"profile": profile, "result": result})
                return

            if path == "/api/report":
                report = engine.generate_guidance_report(
                    data.get("profile", {}),
                    data.get("recommendations", []),
                )
                body = report.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Disposition", "attachment; filename=career-guidance-report.txt")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            self._json(404, {"message": "Not found"})
        except json.JSONDecodeError:
            self._json(400, {"message": "Invalid JSON request."})
        except Exception as exc:
            self._json(500, {"message": str(exc)})

    def log_message(self, format, *args):
        print(f"{self.address_string()} - {format % args}")


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 8000), CareerServerHandler)
    print("Career Compass is running at http://127.0.0.1:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
