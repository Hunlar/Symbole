class CommandRegistry:
    def __init__(self, client=None):
        self.client = client
        self.commands = {}
        self.handlers = {}

    def add(self, name, description, callback):
        self.commands[name.lower()] = (description, callback)

    def remove(self, name):
        self.commands.pop(name.lower(), None)

    def add_handler(self, plugin_name, callback, event_builder):
        if self.client is None:
            raise RuntimeError("Registry client bağlanmamış")
        self.client.add_event_handler(callback, event_builder)
        self.handlers.setdefault(plugin_name, []).append((callback, event_builder))

    def remove_plugin(self, plugin_name):
        for callback, builder in self.handlers.pop(plugin_name, []):
            self.client.remove_event_handler(callback, builder)
        for key, (_, callback) in list(self.commands.items()):
            if getattr(callback, "__module__", "") == f"bozkurt_ext_{plugin_name}":
                self.remove(key)
