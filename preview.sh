#!/bin/sh
# Local preview: run from this folder, then open http://localhost:8000
cd "$(dirname "$0")" && python3 -m http.server 8000
