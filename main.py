import time
import threading
import webbrowser
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from config import config
from core.module_manager import ModuleManager
from core.server import create_app

PORT = config.get("port", 8080)
URL  = f"http://localhost:{PORT}"

# Load and start all modules
module_manager = ModuleManager(config.get("modules", []))
module_manager.start_all()

app = create_app(module_manager)

# Open the browser in fullscreen after the server starts
def open_browser():
    time.sleep(1.5)
    webbrowser.open(URL)

threading.Thread(target=open_browser, daemon=True).start()

print(f"MagicMirror running at {URL}")
print("Press Ctrl+C to stop.")

app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False)
