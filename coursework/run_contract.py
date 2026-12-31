"""Offline runner: load real channel and UUID modules, isolate Django model imports."""
import runpy
import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))
events = types.ModuleType("events")
events.__path__ = [str(SRC / "events")]
sys.modules["events"] = events
for path, name in (
    ("projects.projects.models", "Project"),
    ("users.models", "User"),
    ("workspaces.workspaces.models", "Workspace"),
):
    module = types.ModuleType(path)
    setattr(module, name, type(name, (), {}))
    sys.modules[path] = module

suite = runpy.run_path(str(SRC / "tests/events/test_channel_contract.py"))
class VerboseResults(unittest.TextTestResult):
    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        self.stream.writeln(f"{subtest}: {'PASS' if err is None else 'FAIL'}")

tests = unittest.defaultTestLoader.loadTestsFromTestCase(suite["ChannelContract"])
result = unittest.TextTestRunner(verbosity=2, resultclass=VerboseResults).run(tests)
sys.exit(0 if result.wasSuccessful() else 1)
