import requests
from core.module_base import Module

try:
    import feedparser
    HAS_FEEDPARSER = True
except ImportError:
    HAS_FEEDPARSER = False


class Newsfeed(Module):
    @property
    def update_interval(self):
        return self.config.get("update_interval", 300)

    def fetch_data(self):
        if not HAS_FEEDPARSER:
            return {
                "error": "feedparser not installed",
                "hint":  "Run: pip install feedparser",
                "items": [],
            }

        max_items   = self.config.get("max_items", 10)
        show_source = self.config.get("show_source", True)
        items       = []

        for feed_conf in self.config.get("feeds", []):
            url   = feed_conf.get("url", "")
            label = feed_conf.get("title", "")
            if not url:
                continue
            try:
                # Fetch with requests so we control the timeout
                resp = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
                resp.raise_for_status()
                feed   = feedparser.parse(resp.content)
                source = label or feed.feed.get("title", "News")
                for entry in feed.entries:
                    title = entry.get("title", "").strip()
                    if title:
                        items.append({"title": title, "source": source, "link": entry.get("link", "")})
                    if len(items) >= max_items:
                        break
            except Exception as e:
                items.append({"title": f"Could not load {label}: {e}", "source": label, "link": ""})

        return {"items": items[:max_items], "show_source": show_source}
