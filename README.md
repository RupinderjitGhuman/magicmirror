# MagicMirror Python

A smart mirror display built with Python and Flask. It shows live widgets — clock, weather, calendar events, local news, and compliments — on a black fullscreen web page designed to be viewed through a two-way mirror.

---

## Features

| Module      | Description                                      | Updates Every |
|-------------|--------------------------------------------------|---------------|
| Clock       | Current time (HH:MM) and date                   | 10 seconds    |
| Weather     | Temperature, conditions, humidity, wind speed    | 10 minutes    |
| Calendar    | Upcoming BC statutory holidays                  | 5 minutes     |
| News        | Top 5 local headlines (CBC + BC Google News)    | 5 minutes     |
| Compliments | Rotating motivational messages by time of day   | 30 seconds    |
| Alert       | On-screen notification overlay (via API)        | —             |

---

## Low-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        BROWSER (Frontend)                   │
│                                                             │
│   index.html  ──loads──>  main.css   main.js               │
│                                                             │
│   main.js polls /api/<module>/data every 5 minutes         │
│   and renders each widget into its screen region:          │
│                                                             │
│   ┌──────────────────────────────────────────────────────┐ │
│   │  top_left      │  top_center  │       top_right      │ │
│   │  [Clock]       │   [Alert]    │  [Weather][Calendar] │ │
│   ├────────────────┴──────────────┴──────────────────────┤ │
│   │                   middle_center                       │ │
│   │                  [Compliments]                        │ │
│   ├───────────────────────────────────────────────────────┤ │
│   │  bottom_left                                          │ │
│   │  [News List]                                          │ │
│   └───────────────────────────────────────────────────────┘ │
└──────────────────┬──────────────────────────────────────────┘
                   │  HTTP  (fetch /api/...)
                   ▼
┌─────────────────────────────────────────────────────────────┐
│                   Flask Web Server  (server.py)             │
│                                                             │
│   GET  /                    → serves index.html             │
│   GET  /api/modules         → list of active modules        │
│   GET  /api/<name>/data     → latest data from a module     │
│   POST /api/alert/show      → trigger alert overlay         │
│   POST /api/alert/hide      → dismiss alert overlay         │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────┐
│                  ModuleManager  (module_manager.py)         │
│                                                             │
│  Reads config.py, imports each module, starts a background  │
│  thread per module that calls fetch_data() on a timer.      │
│  Stores the latest result in memory (thread-safe lock).     │
│                                                             │
│  modules/                                                   │
│  ├── clock/          → datetime.now()                       │
│  ├── weather/        → Open-Meteo API + ip-api.com (free)   │
│  ├── calendar_module/→ Google Calendar ICS (icalendar)      │
│  ├── newsfeed/       → RSS via requests + feedparser        │
│  ├── compliments/    → random phrase by time of day         │
│  └── alert/          → in-memory state, triggered by API    │
└──────────────────┬──────────────────────────────────────────┘
                   │  HTTP requests (weather, calendar, news)
                   ▼
┌─────────────────────────────────────────────────────────────┐
│                     External Services                       │
│                                                             │
│   Open-Meteo          https://api.open-meteo.com            │
│   IP Geolocation      http://ip-api.com                     │
│   Google Calendar     calendar.google.com  (public ICS)     │
│   CBC News RSS        https://rss.cbc.ca                    │
│   Google News RSS     https://news.google.com/rss           │
└─────────────────────────────────────────────────────────────┘
```

---

## How It Works

1. `main.py` starts the ModuleManager, which loads every module listed in `config.py` and starts a background thread for each one.
2. Each background thread calls `fetch_data()` on a timer and stores the result.
3. The Flask server exposes the stored data through a REST API (`/api/<module>/data`).
4. The browser loads `index.html` once, then `main.js` polls each module's API endpoint every N seconds and updates the page without a full reload.

---

## Project Structure

```
mmirror/
├── main.py                  # Entry point — starts server and opens browser
├── config.py                # All user settings and module list
├── requirements.txt         # Python dependencies
│
├── core/
│   ├── module_base.py       # Base class all modules inherit from
│   ├── module_manager.py    # Loads, starts, and serves module data
│   └── server.py            # Flask routes
│
├── modules/
│   ├── clock/
│   ├── weather/
│   ├── calendar_module/
│   ├── newsfeed/
│   ├── compliments/
│   └── alert/
│
├── templates/
│   └── index.html           # Single HTML page with region layout
│
└── static/
    ├── css/main.css          # All styles
    └── js/main.js            # Polling logic and module renderers
```

---

## Setup

**1. Install dependencies**
```
pip install -r requirements.txt
```

**2. Run**
```
python main.py
```

The browser opens automatically at `http://localhost:8080`.

---

## Dependencies

| Package         | Used For              |
|-----------------|-----------------------|
| flask           | Web server            |
| requests        | HTTP calls            |
| feedparser      | Parsing RSS feeds     |
| icalendar       | Parsing calendar ICS  |
| python-dateutil | Date handling         |

All external data sources are **free and require no API key**.
