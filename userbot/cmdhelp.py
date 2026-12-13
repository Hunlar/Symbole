"""Small CmdHelp compatibility object; command help metadata is retained locally."""

class CmdHelp:
    def __init__(self, name, **kwargs):
        self.name = name
        self.commands = []
        self.info_text = kwargs.get("info", "")

    def add(self, command, description=None, **kwargs):
        self.commands.append((command, description or kwargs.get("description", "")))
        return self

    def add_command(self, command, description=None, **kwargs):
        return self.add(command, description, **kwargs)

    def info(self, text=None):
        if text is not None:
            self.info_text = text
        return self

    def get(self):
        lines = [self.info_text] if self.info_text else []
        lines.extend(f"{cmd} — {desc}" for cmd, desc in self.commands)
        return "\\n".join(line for line in lines if line)
