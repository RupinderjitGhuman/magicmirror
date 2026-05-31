import random
from datetime import datetime
from core.module_base import Module

DEFAULT_COMPLIMENTS = {
    "morning": [
        "Good morning, beautiful!",
        "Rise and shine!",
        "Ready to have a great day?",
        "Have a wonderful morning!",
        "You look stunning today!",
        "Today is going to be amazing!",
    ],
    "afternoon": [
        "Good afternoon!",
        "Enjoying the day so far?",
        "Keep up the good work!",
        "You're doing amazing!",
        "The world is better with you in it.",
        "Halfway through — you've got this!",
    ],
    "evening": [
        "Good evening!",
        "Time to unwind.",
        "You survived another day!",
        "Hope your day was wonderful.",
        "Looking good tonight!",
        "Relax, you deserve it.",
    ],
}


class Compliments(Module):
    @property
    def update_interval(self) -> int:
        return self.config.get("update_interval", 30)

    def fetch_data(self) -> dict:
        hour = datetime.now().hour
        if 5 <= hour < 12:
            period = "morning"
        elif 12 <= hour < 18:
            period = "afternoon"
        else:
            period = "evening"

        user_compliments = self.config.get("compliments", {})
        pool = user_compliments.get(period) or DEFAULT_COMPLIMENTS[period]

        return {
            "compliment": random.choice(pool),
            "period": period,
        }
