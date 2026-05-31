from datetime import datetime
from core.module_base import Module


class Clock(Module):
    @property
    def update_interval(self):
        return 10

    def fetch_data(self):
        now          = datetime.now()
        time_format  = self.config.get("time_format", 24)
        show_seconds = self.config.get("show_seconds", False)
        show_date    = self.config.get("show_date", True)
        date_format  = self.config.get("date_format", "%A, %B %d, %Y")

        if time_format == 12:
            fmt = "%I:%M:%S %p" if show_seconds else "%I:%M %p"
        else:
            fmt = "%H:%M:%S" if show_seconds else "%H:%M"

        return {
            "time": now.strftime(fmt),
            "date": now.strftime(date_format) if show_date else "",
        }
