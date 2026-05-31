from datetime import datetime, timezone, date
from core.module_base import Module

try:
    import requests
    from icalendar import Calendar as ICalendar
    HAS_ICAL = True
except ImportError:
    HAS_ICAL = False


class CalendarModule(Module):
    @property
    def update_interval(self):
        return self.config.get("update_interval", 300)

    def fetch_data(self):
        if not HAS_ICAL:
            return {
                "error": "Missing dependencies",
                "hint":  "Run: pip install icalendar requests",
                "events": [],
            }

        max_events = self.config.get("max_events", 5)
        events     = []
        now        = datetime.now(timezone.utc)

        for cal_conf in self.config.get("calendars", []):
            url      = cal_conf.get("url", "").replace("webcal://", "https://")
            cal_name = cal_conf.get("name", "Calendar")
            if not url:
                continue
            try:
                resp = requests.get(url, timeout=10)
                resp.raise_for_status()
                cal  = ICalendar.from_ical(resp.content)

                for component in cal.walk():
                    if component.name != "VEVENT":
                        continue
                    dtstart = component.get("DTSTART")
                    if dtstart is None:
                        continue

                    dt = dtstart.dt
                    if isinstance(dt, date) and not isinstance(dt, datetime):
                        event_dt = datetime(dt.year, dt.month, dt.day, tzinfo=timezone.utc)
                        dt_str   = dt.strftime("%a, %b %d")
                    else:
                        if dt.tzinfo is None:
                            dt = dt.replace(tzinfo=timezone.utc)
                        event_dt = dt
                        dt_str   = dt.astimezone().strftime("%a, %b %d %H:%M")

                    if event_dt < now:
                        continue

                    events.append({
                        "title":    str(component.get("SUMMARY", "No Title")),
                        "date":     dt_str,
                        "sort_key": event_dt.isoformat(),
                        "calendar": cal_name,
                    })
            except Exception as e:
                events.append({"title": f"Error: {e}", "date": "", "sort_key": "", "calendar": cal_name})

        events.sort(key=lambda x: x.get("sort_key", ""))
        for e in events:
            e.pop("sort_key", None)

        return {"events": events[:max_events]}
