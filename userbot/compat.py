"""Runtime context used while importing legacy userbot plugins."""
from contextvars import ContextVar

_runtime = ContextVar("bozkurt_plugin_runtime", default=None)

def activate(client, registry, plugin_name):
    return _runtime.set((client, registry, plugin_name))

def deactivate(token):
    _runtime.reset(token)

def current():
    value = _runtime.get()
    if value is None:
        raise RuntimeError("Ultroid uyumluluk dekoratörü yalnızca eklenti yüklenirken kullanılabilir.")
    return value
