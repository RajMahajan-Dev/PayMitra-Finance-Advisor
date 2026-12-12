"""Vercel entrypoint: serves the existing Flask app from backend/app.py.

Requests arrive as /api/<route>; Flask routes are defined without the
/api prefix, so the prefix is stripped before handing over to Flask.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import app as flask_app


class StripApiPrefix:
    def __init__(self, wsgi_app):
        self.wsgi_app = wsgi_app

    def __call__(self, environ, start_response):
        path = environ.get("PATH_INFO", "")
        if path == "/api":
            environ["PATH_INFO"] = "/"
        elif path.startswith("/api/"):
            environ["PATH_INFO"] = path[len("/api"):]
        return self.wsgi_app(environ, start_response)


app = StripApiPrefix(flask_app)
