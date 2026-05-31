import threading
from core.module_base import Module


class Alert(Module):
    def __init__(self, config: dict):
        super().__init__(config)
        self._alert_data = {"active": False}
        self._alert_lock = threading.Lock()
        self._timer = None

    @property
    def update_interval(self) -> int:
        return 2

    def fetch_data(self) -> dict:
        with self._alert_lock:
            return dict(self._alert_data)

    def show_alert(self, title: str, message: str, duration: int = 5000, alert_type: str = "notification"):
        if self._timer:
            self._timer.cancel()

        with self._alert_lock:
            self._alert_data = {
                "active": True,
                "title": title,
                "message": message,
                "type": alert_type,
            }
        with self._lock:
            self._data = dict(self._alert_data)

        if duration > 0:
            self._timer = threading.Timer(duration / 1000.0, self.hide_alert)
            self._timer.daemon = True
            self._timer.start()

    def hide_alert(self):
        if self._timer:
            self._timer.cancel()
            self._timer = None
        with self._alert_lock:
            self._alert_data = {"active": False}
        with self._lock:
            self._data = {"active": False}
