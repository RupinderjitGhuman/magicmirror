import importlib
from core.module_base import Module


class ModuleManager:
    def __init__(self, module_configs):
        self.modules = {}
        for entry in module_configs:
            self._load(entry)

    def _load(self, entry):
        name     = entry.get("module", "")
        position = entry.get("position", "top_left")
        config   = entry.get("config", {})
        if not name:
            return
        try:
            mod = importlib.import_module(f"modules.{name}.{name}")
            cls = None
            for attr in dir(mod):
                obj = getattr(mod, attr)
                if isinstance(obj, type) and issubclass(obj, Module) and obj is not Module:
                    cls = obj
                    break
            if cls is None:
                print(f"No class found in '{name}'")
                return
            self.modules[name] = {
                "instance": cls(config),
                "position": position,
                "name":     name,
            }
            print(f"Loaded: {name}")
        except Exception as e:
            print(f"Could not load '{name}': {e}")

    def start_all(self):
        for name, entry in self.modules.items():
            try:
                entry["instance"].start()
                print(f"Started: {name}")
            except Exception as e:
                print(f"Could not start '{name}': {e}")

    def get_modules_info(self):
        return [
            {
                "name":            entry["name"],
                "position":        entry["position"],
                "update_interval": entry["instance"].update_interval,
            }
            for entry in self.modules.values()
        ]

    def get_module_data(self, name):
        if name in self.modules:
            return self.modules[name]["instance"].get_data()
        return {"error": f"Module '{name}' not found"}

    def get_module(self, name):
        return self.modules.get(name)
