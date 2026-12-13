import unittest

from core.registry import CommandRegistry
from plugins.basic import safe_calc


class FakeClient:
    def __init__(self):
        self.added = []
        self.removed = []

    def add_event_handler(self, callback, builder):
        self.added.append((callback, builder))

    def remove_event_handler(self, callback, builder):
        self.removed.append((callback, builder))


class RegistryTests(unittest.TestCase):
    def test_add_and_remove_plugin_handlers(self):
        client = FakeClient()
        registry = CommandRegistry(client)
        callback = lambda event: None
        builder = object()
        registry.add_handler("sample", callback, builder)
        self.assertEqual(len(client.added), 1)
        registry.remove_plugin("sample")
        self.assertEqual(client.removed, [(callback, builder)])

    def test_command_names_are_case_insensitive(self):
        registry = CommandRegistry()
        callback = lambda: None
        registry.add("PING", "test", callback)
        self.assertIs(registry.commands["ping"][1], callback)
        registry.remove("PING")
        self.assertNotIn("ping", registry.commands)


class SafeCalculatorTests(unittest.TestCase):
    def test_arithmetic(self):
        self.assertEqual(safe_calc("12*(5+2)"), 84)
        self.assertEqual(safe_calc("-5 + 2"), -3)

    def test_rejects_code_execution(self):
        with self.assertRaises(ValueError):
            safe_calc("__import__('os').system('id')")

    def test_rejects_huge_power(self):
        with self.assertRaises(ValueError):
            safe_calc("2**100")


if __name__ == "__main__":
    unittest.main()
