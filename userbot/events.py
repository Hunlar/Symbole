"""Compatibility decorators for common Ultroid/userbot.events plugins."""
from telethon import events as telethon_events
from .compat import current


def register(*, outgoing=None, incoming=None, pattern=None, **kwargs):
    """Map the common @register(outgoing=True, pattern=...) API to Telethon."""
    def decorator(func):
        client, registry, plugin_name = current()
        options = {}
        if pattern is not None:
            options["pattern"] = pattern
        if outgoing is not None:
            options["outgoing"] = outgoing
        elif incoming is not None:
            options["incoming"] = incoming
        # Pass through native Telethon NewMessage options only.
        allowed = {"chats", "from_users", "forwards", "incoming", "outgoing", "pattern", "func", "blacklist_chats", "blacklist_users"}
        for key, value in kwargs.items():
            if key in allowed:
                options[key] = value
        builder = telethon_events.NewMessage(**options)
        registry.add_handler(plugin_name, func, builder)
        return func
    return decorator


def register_callback(*args, **kwargs):
    """Alias for Telethon callback-query handlers used by some forks."""
    def decorator(func):
        client, registry, plugin_name = current()
        pattern = args[0] if args else kwargs.pop("pattern", None)
        builder = telethon_events.CallbackQuery(data=pattern) if pattern is not None else telethon_events.CallbackQuery()
        registry.add_handler(plugin_name, func, builder)
        return func
    return decorator
