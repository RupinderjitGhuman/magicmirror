from core.module_base import Module


class HelloWorld(Module):
    @property
    def update_interval(self) -> int:
        return 3600

    def fetch_data(self) -> dict:
        return {"text": self.config.get("text", "Hello World!")}
