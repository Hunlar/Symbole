class CommandRegistry:
    def __init__(self): self.commands={}
    def add(self,name,description,callback):
        self.commands[name.lower()]=(description,callback)
    def remove(self,name): self.commands.pop(name.lower(),None)
