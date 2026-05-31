import threading
import time
from abc import ABC, abstractmethod


class Module(ABC):
    def __init__(self, config):
        self.config = config
        self._data = {}
        self._lock = threading.Lock()
        self._running = False

    @property
    def update_interval(self):
        return self.config.get("update_interval", 60)

    def start(self):
        self._running = True
        threading.Thread(target=self._run, daemon=True).start()

    def stop(self):
        self._running = False

    def _run(self):
        self._refresh()
        while self._running:
            time.sleep(self.update_interval)
            self._refresh()

    def _refresh(self):
        try:
            data = self.fetch_data()
        except Exception as e:
            data = {"error": str(e)}
        with self._lock:
            self._data = data

    @abstractmethod
    def fetch_data(self):
        pass

    def get_data(self):
        with self._lock:
            return dict(self._data)
