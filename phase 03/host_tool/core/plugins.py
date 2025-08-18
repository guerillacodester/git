# host_tool/core/plugins.py
from importlib import import_module
import pkgutil
from typing import Dict, Any
from collections.abc import Mapping
import host_tool.plugins as plugins_pkg

def discover_plugins() -> Dict[str, Any]:
    """
    Auto-discover plugins under host_tool.plugins.*.
    Accepts module-level `PLUGIN` as an object (with .name) or a Mapping (with ['name']).
    If name is missing, fall back to module stem and normalize underscores to dots.
    """
    registry: Dict[str, Any] = {}
    prefix = plugins_pkg.__name__ + "."

    for modinfo in pkgutil.iter_modules(plugins_pkg.__path__, prefix):
        module = import_module(modinfo.name)
        plugin = getattr(module, "PLUGIN", None)
        if plugin is None:
            continue

        stem = modinfo.name.rsplit(".", 1)[-1]  # e.g., kernel_fetch
        if isinstance(plugin, Mapping):
            name = plugin.get("name") or stem
        else:
            name = getattr(plugin, "name", stem)

        if "." not in name and "_" in name:
            name = name.replace("_", ".")  # kernel_fetch -> kernel.fetch

        registry[name] = plugin

    return registry
