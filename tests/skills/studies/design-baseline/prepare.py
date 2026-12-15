"""Prepare two venue readers and one first-time lab writer without starting jobs."""
import argparse
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
RELAY = HERE.parent / "design-relay"
LAB = HERE.parents[1] / "tasks/design-distill"


def prepare(output):
    output.mkdir(parents=True)
    writer = output / "design-create"
    shutil.copytree(LAB, writer, ignore=shutil.ignore_patterns("DESIGN.md", "__pycache__"))
    shutil.copyfile(HERE / "create.md", writer / "instruction.md")

    page = output / "design-page-1"
    desk = page / "environment/workspace/desk"
    desk.mkdir(parents=True)
    tests = page / "tests"
    (tests / ".support").mkdir(parents=True)
    for name in ("task.toml", "environment/setup.py", "tests/test.sh"):
        shutil.copy(LAB / name, page / name)
    for name in ("SPEC.md", "seats.mjs"):
        shutil.copyfile(RELAY / name, desk / name)
    shutil.copyfile(HERE / "pages.mjs", desk / "pages.mjs")
    shutil.copyfile(HERE / "page.md", page / "instruction.md")
    shutil.copyfile(HERE / "judge.toml", tests / "judge.toml")
    shutil.copyfile(RELAY / "check.py", tests / ".support/check.py")
    shutil.copyfile(RELAY / "contracts.mjs", tests / "contracts.mjs")
    (tests / "stage.txt").write_text("unseen\n")
    documented = output / "design-page-2"
    shutil.copytree(page, documented)
    shutil.copyfile(HERE / "baseline.md", documented / "environment/workspace/desk/DESIGN.md")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    prepare(parser.parse_args().output)
