import importlib
import pkgutil
from typing import Dict, Any

class PluginNotFound(Exception): ...
class PluginValidationError(Exception): ...

def discover_plugins() -> Dict[str, Any]:
    import host_tool.plugins
    discovered = {}
    for _, name, _ in pkgutil.iter_modules(host_tool.plugins.__path__):
        module = importlib.import_module(f"host_tool.plugins.{name}")
        plugin = getattr(module, "PLUGIN", None)
        if plugin is None or not hasattr(plugin, "name"):
            continue
        discovered[plugin.name] = plugin
    return discovered
