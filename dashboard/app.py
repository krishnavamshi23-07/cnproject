"""
Standalone Dashboard API Server (FastAPI / Standard Python HTTP Server)
Provides REST endpoints for inspecting FL experiment logs, SQLite database,
running live Federated training simulations, and exporting evaluation reports.
"""

import http.server
import socketserver
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from results.db_manager import get_all_experiments
from config.config import CONFIG

PORT = 8000
RESULTS_FILE = os.path.join(os.path.dirname(__file__), "..", "results", "benchmark_summary.json")

class DashboardAPIHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        
        if parsed.path == "/api/status":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            resp = {"status": "online", "project": CONFIG["project_name"], "subnets": 4}
            self.wfile.write(json.dumps(resp).encode("utf-8"))
            return

        elif parsed.path == "/api/results":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            if os.path.exists(RESULTS_FILE):
                with open(RESULTS_FILE, "r") as f:
                    self.wfile.write(f.read().encode("utf-8"))
            else:
                self.wfile.write(json.dumps({"error": "No benchmark results found. Run evaluation/comparison.py first."}).encode("utf-8"))
            return

        elif parsed.path == "/api/experiments":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            exps = get_all_experiments()
            self.wfile.write(json.dumps(exps).encode("utf-8"))
            return

        return super().do_GET()

def run_server(port=PORT):
    with socketserver.TCPServer(("", port), DashboardAPIHandler) as httpd:
        print(f"[+] Python Dashboard API Server running on port {port}...")
        httpd.serve_forever()

if __name__ == "__main__":
    run_server()
