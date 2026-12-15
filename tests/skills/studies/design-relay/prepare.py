"""Materialize new Harbor tasks from a sequence of synthetic venue desk artifacts."""
import argparse
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
TASKS = HERE.parents[1] / "tasks"


def transfer(source, target):
    if not source.is_file() or source.is_symlink():
        raise ValueError(f"Expected a regular product artifact: {source}")
    shutil.copyfile(source, target)


def prepare(stage, source, target):
    if not source.is_dir() or source.is_symlink():
        raise ValueError(f"Expected a desk directory: {source}")
    template = TASKS / "design-integration"
    target.mkdir()
    tests = target / "tests"
    (tests / ".support").mkdir(parents=True)
    desk = target / "environment/workspace/desk"
    (desk / "art").mkdir(parents=True)
    for name in ("task.toml", "environment/setup.py", "tests/test.sh"):
        shutil.copy(template / name, target / name)
    shutil.copyfile(HERE / f"{stage}.md", target / "instruction.md")
    shutil.copyfile(HERE / "check.py", tests / ".support/check.py")
    shutil.copyfile(HERE / "contracts.mjs", tests / "contracts.mjs")
    rubric = (HERE / "judge.toml").read_text()
    if stage == "unseen":
        rubric = rubric.replace('  "/tests/stage.txt"', '  "/app/desk/exchange.mjs",\n  "/tests/stage.txt"')
    (tests / "judge.toml").write_text(rubric)
    (tests / "stage.txt").write_text(stage + "\n")
    shutil.copyfile(HERE / "storefront.md", desk.parent / "DESIGN.md")
    shutil.copyfile(TASKS / "design-migration/environment/workspace/desk/art/marks.md", desk / "art/marks.md")
    for name in ("SPEC.md", "seats.mjs"):
        shutil.copyfile(HERE / name, desk / name)
    transfer(source / "DESIGN.md", desk / "DESIGN.md")
    if stage == "revise":
        for name in ("map.mjs", "returns.mjs", "shared.mjs"):
            if name == "shared.mjs" and not (source / name).exists():
                continue
            transfer(source / name, desk / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("entry", "revise", "unseen"))
    parser.add_argument("output", type=Path)
    parser.add_argument("desks", type=Path, nargs="+")
    args = parser.parse_args()
    args.output.mkdir(parents=True)
    for index, source in enumerate(args.desks, 1):
        prepare(args.stage, source.absolute(), args.output / f"design-{args.stage}-{index}")
