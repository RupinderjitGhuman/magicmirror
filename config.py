# ─────────────────────────────────────────────────────────────
#  MagicMirror Python – User Configuration
#  Edit this file to enable/disable modules and change settings.
# ─────────────────────────────────────────────────────────────

config = {
    # Web server port (open http://localhost:8080 in a browser)
    "port": 8080,

    # Global defaults
    "language": "en",
    "units": "metric",   # "metric" | "imperial"

    # ── Modules ───────────────────────────────────────────────
    # Each entry: {"module": <name>, "position": <region>, "config": {...}}
    #
    # Positions:
    #   top_bar | top_left | top_center | top_right
    #   upper_third | middle_center | lower_third
    #   bottom_left | bottom_center | bottom_right | bottom_bar
    # ─────────────────────────────────────────────────────────
    "modules": [

        # ── Clock ────────────────────────────────────────────
        {
            "module": "clock",
            "position": "top_left",
            "config": {
                "time_format": 24,       # 12 or 24
                "show_seconds": False,
                "show_date": True,
                "date_format": "%A, %B %d, %Y",
            },
        },

        # ── Compliments ──────────────────────────────────────
        {
            "module": "compliments",
            "position": "middle_center",
            "config": {
                "update_interval": 30,   # seconds between new compliment
                # Override default messages per time-of-day:
                # "compliments": {
                #     "morning":   ["Good morning!", "Rise and shine!"],
                #     "afternoon": ["Good afternoon!", "Keep it up!"],
                #     "evening":   ["Good evening!", "Time to relax!"],
                # },
            },
        },

        # ── Weather ──────────────────────────────────────────
        # Powered by Open-Meteo (https://open-meteo.com) — free, no API key needed.
        {
            "module": "weather",
            "position": "top_right",
            "config": {
                "location": "auto",      # "auto" = detect from IP, or set a city name
                "units": "metric",       # "metric" | "imperial"
                "update_interval": 600,  # 10 minutes
            },
        },

        # ── Calendar ─────────────────────────────────────────
        # Requires:  pip install icalendar requests
        {
            "module": "calendar_module",
            "position": "top_right",
            "config": {
                "update_interval": 300,
                "max_events": 5,
                "calendars": [
                    {
                        # Canadian national + BC provincial statutory holidays
                        # (Family Day, BC Day, National Day for Truth & Reconciliation, etc.)
                        "name": "BC Holidays",
                        "url": "https://calendar.google.com/calendar/ical/en.canadian%23holiday%40group.v.calendar.google.com/public/basic.ics",
                    },
                ],
            },
        },

        # ── Local News ───────────────────────────────────────
        # Requires:  pip install feedparser
        {
            "module": "newsfeed",
            "position": "bottom_left",
            "config": {
                "update_interval": 300,   # 5 minutes
                "max_items": 5,
                "show_source": True,
                "feeds": [
                    {
                        "title": "CBC News",
                        "url": "https://rss.cbc.ca/lineup/topstories.xml",
                    },
                    {
                        "title": "BC Local",
                        "url": "https://news.google.com/rss/search?q=british+columbia&hl=en-CA&gl=CA&ceid=CA:en",
                    },
                ],
            },
        },

        # ── Alert (always include – used by the API) ──────────
        {
            "module": "alert",
            "position": "top_center",
            "config": {},
        },

        # ── Hello World (demo) ────────────────────────────────
        # {
        #     "module": "helloworld",
        #     "position": "middle_center",
        #     "config": {"text": "Hello World!"},
        # },
    ],
}
