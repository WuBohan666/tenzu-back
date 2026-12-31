"""Run a namespace mutation in a temporary copy of the isolated contract target."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
with TemporaryDirectory() as directory:
    target = Path(directory)
    for name in (
        "coursework/run_contract.py", "src/events/channels.py",
        "src/commons/utils/uuid.py", "src/tests/events/test_channel_contract.py",
    ):
        dest = target / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, dest)
    source = target / "src/events/channels.py"
    original = source.read_text(encoding="utf8")
    assert original.count('"workspaces.{id}"') == 1
    source.write_text(original.replace('"workspaces.{id}"', '"workspace.{id}"'), encoding="utf8")
    runner = target / "coursework/run_contract.py"
    # Show what an assertion sharing its oracle with the subject would observe.
    bootstrap = runner.read_text(encoding="utf8").split("suite = runpy.run_path")[0]
    weak = runner.with_name("weak.py")
    weak.write_text(bootstrap + '''
from events.channels import workspace_channel
expected = workspace_channel("AbC")
actual = workspace_channel("AbC")
assert expected == actual
print("shared oracle: PASS", repr(expected), repr(actual))
''', encoding="utf8")
    subprocess.run([sys.executable, "-B", str(weak)], check=True)
    run = subprocess.run([sys.executable, "-B", str(runner)], capture_output=True, text=True)
    print(run.stderr)
    if run.returncode != 1 or "FAILED (failures=5)" not in run.stderr:
        raise SystemExit("Unexpected mutation result")
    print("Mutation detected in all five workspace cases.")
