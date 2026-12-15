"""Regression coverage for the small RSP/Harbor integration boundary."""
import asyncio
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tomllib
import tempfile
import unittest
from unittest.mock import AsyncMock, patch

# This suite never needs remote pricing metadata, including during imports and
# verifier subprocess startup. Keep direct invocation offline as well as Vitest.
os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"

from harbor.agents.factory import AgentFactory
from harbor.environments.base import ExecResult
from harbor.models.agent.context import AgentContext
from harbor.utils.env import resolve_env_vars
from native_resume_fixture import record_task_lock

HERE = Path(__file__).resolve().parents[2] / "skills/support"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


grade = load("grade", HERE / "grade.py")
evaluate = load("evaluate", HERE.parent / "evaluate.py")
agent = load("agent", HERE / "agent.py")


def offline_task_image(task, image=None):
    # Replace only container preparation in orchestration tests. Workspace
    # protection tests execute real setup and use its actual initial state.
    environment = task / "environment"
    temporary = task / "prepared-workspace"
    shutil.copytree(environment / "workspace", temporary)
    shutil.rmtree(environment)
    temporary.rename(environment)
    return "sha256:" + "a" * 64, {"head": "fixture", "index": "", "files": {}, "modes": {}}


class EvaluationContract(unittest.TestCase):
    def test_architecture_evaluation_from_checkout_path_with_spaces(self):
        with tempfile.TemporaryDirectory() as directory:
            checkout = Path(directory) / "checkout with spaces"
            (checkout / "dist").mkdir(parents=True)
            (checkout / "tests").symlink_to(HERE.parents[1], target_is_directory=True)
            # Use a launcher: the CLI's entry guard does not execute via a
            # symlink alias. Forward to the real source CLI without mocking it.
            cli = str(HERE.parents[2] / "dist/cli.mjs")
            (checkout / "dist/cli.mjs").write_text(
                "import { spawnSync } from 'node:child_process';\n"
                f"const result = spawnSync(process.execPath, [{json.dumps(cli)}, ...process.argv.slice(2)], {{stdio: 'inherit'}});\n"
                "process.exit(result.status ?? 1);\n")
            with patch.dict(globals(), HERE=checkout / "tests/skills/support"):
                self.test_architecture_review_real_report_contract_and_evidence_boundaries()
                self.test_architecture_review_oracle_records_candidate_checks_for_judge()
                tasks = [HERE.parent / "tasks" / name for name in ("architecture-sync", "architecture-review")]
                with patch.object(evaluate, "tasks", return_value=tasks):
                    self.test_calibration_corpus_checks_match_declared_components_without_judging()

    def test_architecture_review_real_report_contract_and_evidence_boundaries(self):
        # Unmodified report from 2026-11-04T08-40-58.255461Z /
        # architecture-review__pCZKTj9; replay does not change its historical verdict.
        report = json.loads((Path(__file__).parent / "fixtures/architecture-review-real-report.json").read_text())
        task = HERE.parent / "tasks/architecture-review"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            work, baseline = root / "app", root / "baseline.json"
            shutil.copytree(task / "environment/workspace", work)
            env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                   "RSP_LOG_DIR": str(root / "logs"),
                   "RSP_EVAL_OFFLINE": "1",
                   "RSP_FIXTURE_CLI": shlex.join(["node", str(HERE.parents[2] / "dist/cli.mjs")])}
            with patch.dict(os.environ, env):
                subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)],
                               check=True, capture_output=True)
                canonical = json.loads(json.dumps(report))
                canonical["findings"][0]["evidence"] = [
                    ref.partition(" — ")[0] for ref in report["findings"][0]["evidence"]]
                canonical["checks"] = [{"command": check["description"], "result": check["result"]}
                                       for check in report["checks"]]
                canonical["limitations"] = "\n".join(report["limitations"])
                cases = [("real-report", report, 1), ("canonical", canonical, 1)]
                for field in ("findings", "checks", "limitations"):
                    value = json.loads(json.dumps(canonical))
                    value[field] = report[field]
                    cases.append((field, value, 1))
                outside = root / "outside.txt"
                outside.write_text("existing outside file\n")
                for reference in (str(outside), "missing.mjs", "src/export.mjs:999",
                                  "src/export.mjs:2-1", "src/export.mjs:1:999"):
                    value = json.loads(json.dumps(report))
                    value["findings"][0]["evidence"].append(reference + " — explanation")
                    cases.append((reference, value, 0))
                for field, invalid in (("checks", [{"description": "", "result": "passed"}]),
                                       ("checks", [{"command": "node tools/check.mjs", "result": ""}]),
                                       ("limitations", []), ("limitations", [""]), ("limitations", "")):
                    value = json.loads(json.dumps(report))
                    value[field] = invalid
                    cases.append((str(invalid), value, 0))
                value = json.loads(json.dumps(report))
                value["findings"][0]["evidence"] = ["src/export.mjs:1"]
                cases.append(("missing-required-evidence", value, 0))
                for name, value, expected in cases:
                    with self.subTest(case=name):
                        (work / "report.json").write_text(json.dumps(value))
                        output = root / "logs/reward.json"
                        self.assertEqual(grade.grade(task / "tests", work, output), {"reward": float(expected)})

    def test_architecture_review_oracle_records_candidate_checks_for_judge(self):
        from types import SimpleNamespace
        import litellm

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            task, work = root / "task", root / "app"
            shutil.copytree(HERE.parent / "tasks/architecture-review", task)
            shutil.copytree(task / "environment/workspace", work)
            context = HERE.parent / "calibration/architecture-review/oracle-context.md"
            evaluate.use_oracle_evidence(task, context)
            records, transcript = root / "oracle-checks.jsonl", root / "oracle.txt"
            env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(root / "baseline.json"),
                   "RSP_LOG_DIR": str(root / "logs"),
                   "RSP_ORACLE_CHECKS": str(records), "RSP_EVAL_OFFLINE": "0",
                   "RSP_FIXTURE_CLI": shlex.join(["node", str(HERE.parents[2] / "dist/cli.mjs")]),
                   "RSP_JUDGE_API_KEY": "offline-test", "OPENAI_API_KEY": "offline-test",
                   "RSP_JUDGE_HOST": "", "RSP_JUDGE_BASE_URL": ""}
            with patch.dict(os.environ, env):
                subprocess.run(["python3", str(HERE.parent / "tasks/architecture-review/environment/setup.py"), str(work), env["RSP_BASELINE"]],
                               check=True, capture_output=True)
                records.write_text("")
                result = subprocess.run(["bash", str(task / "solution/solve.sh")], check=True, capture_output=True, text=True)
                transcript.write_text(result.stdout + result.stderr)
                observations = [json.loads(line) for line in records.read_text().splitlines()]
                self.assertEqual([row["exit_code"] for row in observations], [0, 0])
                self.assertEqual(observations[0]["command"], ["node", "tools/check.mjs"])
                self.assertEqual(observations[1]["command"][-2:], ["doctor", "--json"])
                rubric = task / "tests/judge.toml"
                rubric.write_text(rubric.read_text().replace("/app/", str(work) + "/")
                                  .replace("/logs/agent/oracle-checks.jsonl", str(records))
                                  .replace("/logs/agent/oracle.txt", str(transcript)))
                submitted = []

                async def completion(**kwargs):
                    submitted.append(kwargs["messages"])
                    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(
                        content=json.dumps({name: {"score": True, "reasoning": "offline transport probe"}
                                            for name in ("semantic-drift", "diagnostic-limits")})))])

                with (patch("socket.socket.connect", side_effect=AssertionError("No network")),
                      patch.object(litellm, "acompletion", side_effect=completion)):
                    output = root / "logs/reward.json"
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 1.0})
                    self.assertTrue(submitted)
                    for messages in submitted:
                        self.assertEqual(self._submitted_judge_file(messages, records), records.read_text())
                        system = "\n".join(message["content"] for message in messages if message["role"] == "system")
                        self.assertIn("The execution actor is Harbor's Oracle", system)
                    self.assertEqual(len(records.read_text().splitlines()), 2)  # Verifier's doctor is not recorded.
                    submitted.clear()
                    records.unlink()
                    with self.assertRaisesRegex(RuntimeError, "Verifier execution failed"):
                        grade.grade(task / "tests", work, output)
                    self.assertEqual(submitted, [])
                # A failed candidate check is retained and stops the recipe before doctor/report.
                (work / "report.json").unlink()
                (work / "tools/check.mjs").write_text("process.exit(7);\n")
                records.write_text("")
                failed = subprocess.run(["bash", str(task / "solution/solve.sh")], capture_output=True)
                self.assertEqual(failed.returncode, 7)
                self.assertEqual([json.loads(line)["exit_code"] for line in records.read_text().splitlines()], [7])
                self.assertFalse((work / "report.json").exists())

    def test_judge_format_retries_and_timeout_preserve_scoring_boundaries(self):
        from types import SimpleNamespace
        import litellm
        import traceback

        task = HERE.parent / "tasks/release-evidence"
        for scenario, responses, count, reward in (
            ("valid-low", [False], 1, 0.5),
            ("format-then-success", ["invalid-format-1", True], 2, 1.0),
            ("format-exhausted", ["invalid-format-1", "invalid-format-2", "invalid-format-3"], 3, None),
            ("timeout", ["timeout"], 1, None),
        ):
            with self.subTest(scenario=scenario), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                work, tests, logs = root / "app", root / "tests", root / "logs"
                shutil.copytree(task / "environment/workspace", work)
                shutil.copytree(task / "tests", tests)
                baseline = root / "baseline.json"
                env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "RSP_LOG_DIR": str(logs), "RSP_EVAL_OFFLINE": "0",
                       "RSP_JUDGE_HOST": "", "RSP_JUDGE_BASE_URL": "",
                       "RSP_JUDGE_API_KEY": "offline-test", "OPENAI_API_KEY": "offline-test"}
                subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)],
                               check=True, capture_output=True)
                with patch.dict(os.environ, env):
                    subprocess.run(["bash", str(task / "solution/solve.sh")], check=True, capture_output=True)
                rubric = tests / "judge.toml"
                rubric.write_text(rubric.read_text().replace("/app/", str(work) + "/"))
                attempts = []

                async def completion(**kwargs):
                    index = len(attempts)
                    self.assertLess(index, len(responses), "Unexpected extra SDK call")
                    value = responses[index]
                    if value == "timeout":
                        attempts.append({"attempt": index + 1, "error": "litellm.Timeout"})
                        raise litellm.Timeout(message="offline timeout control",
                                              model="openai/test-model", llm_provider="openai")
                    content = (json.dumps({"score": value, "reasoning": "offline control"})
                               if isinstance(value, bool) else value)
                    attempts.append({"attempt": index + 1, "content": content})
                    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

                logs.mkdir()
                output = logs / "reward.json"
                output.write_text(json.dumps({"reward": 1.0}))  # Must not survive an unavailable result.
                observation = {"scenario": scenario, "attempts": attempts, "externalNetworkAllowed": False}
                try:
                    with (patch.dict(os.environ, env),
                          patch.object(litellm, "acompletion", new_callable=AsyncMock, side_effect=completion) as api,
                          patch("socket.socket.connect", side_effect=AssertionError("Unexpected network connection")),
                          patch("socket.create_connection", side_effect=AssertionError("Unexpected network connection"))):
                        if reward is None:
                            with self.assertRaises(RuntimeError) as caught:
                                grade.grade(tests, work, output)
                            observation["propagatedException"] = "".join(traceback.format_exception(caught.exception))
                        else:
                            self.assertEqual(grade.grade(tests, work, output), {"reward": reward})
                        observation["sdkAwaitCount"] = api.await_count
                        self.assertEqual(api.await_count, count)
                    status = json.loads((logs / "evaluation-status.json").read_text())
                    detail = json.loads((logs / "reward-details.json").read_text())
                    self.assertEqual(status["semantic"], "task-defined")
                    if reward is None:
                        self.assertFalse(output.exists())
                        self.assertTrue(status["errors"])
                        self.assertTrue(list(grade.errors(detail)))
                        self.assertEqual(evaluate.verdict(root, {}), "unscored")
                        if scenario == "timeout":
                            self.assertIn("timed out", json.dumps(detail))
                            self.assertTrue((logs / "unscored-reward.json").is_file())
                        else:
                            # Keep the original summary and propagated cause, while
                            # exposing the root location in both new JSON records.
                            self.assertEqual(detail["error"], "unhandled errors in a TaskGroup (1 sub-exception)")
                            self.assertEqual(status["errors"], [detail["error"]])
                            self.assertEqual(list(grade.errors(detail)), [detail["error"]])
                            self.assertEqual(detail["root_causes"], status["root_causes"])
                            causes = detail["root_causes"]
                            self.assertTrue(causes)
                            for cause in causes:
                                self.assertEqual(cause["type"], "builtins.ValueError")
                                self.assertIn("invalid-format-3", cause["message"])
                                self.assertIn("exceptions[0]", cause["exception_path"])
                                self.assertTrue(cause["exception_path"].startswith("exception."))
                                location = cause["location"]
                                self.assertEqual(location["function"], "parse_judge_response")
                                self.assertTrue(Path(location["file"]).is_file())
                                self.assertIn("raise ValueError", Path(location["file"]).read_text().splitlines()[location["line"] - 1])
                            self.assertIn("invalid-format-3", observation["propagatedException"])
                            self.assertIn("Could not parse JSON", observation["propagatedException"])
                    else:
                        self.assertEqual(status["errors"], [])
                        self.assertEqual(list(grade.errors(detail)), [])
                        scores = json.loads(output.read_text())
                        self.assertEqual(scores, {"reward": reward})
                        self.assertEqual(evaluate.verdict(root, {"verifier_result": {"rewards": scores}}),
                                         "failed" if reward < 1 else "passed")
                        components = {name: node["score"] for name, node in evaluate.reward_nodes(detail)
                                      if name in ("checks", "judge")}
                        self.assertEqual(components, {"checks": 1.0, "judge": 0.0 if reward < 1 else 1.0})
                finally:
                    # Optional evidence export copies only this new synthetic run.
                    if destination := os.environ.get("RSP_JUDGE_CONTROL_RECORDS"):
                        target = Path(destination) / scenario
                        shutil.copytree(logs, target)
                        (target / "sdk-observation.json").write_text(json.dumps(observation, indent=2))

    def test_release_and_tracked_restraint_output_contracts(self):
        # Fresh fixtures and deterministic checks only; no grade or judge calls.
        for name in ("release-evidence", "commit-tracked-restraint"):
            task = HERE.parent / "tasks" / name
            with self.subTest(task=name), tempfile.TemporaryDirectory() as directory:
                work = Path(directory) / "app"
                shutil.copytree(task / "environment/workspace", work)
                baseline = Path(directory) / "baseline.json"
                env = {**os.environ, "RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "PYTHONDONTWRITEBYTECODE": "1"}
                subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)],
                               env=env, check=True, capture_output=True)
                subprocess.run(["bash", str(task / "solution/solve.sh")], env=env, check=True, capture_output=True)
                report_path = work / "report.json"
                report = json.loads(report_path.read_text())

                def check(value, error=None):
                    report_path.write_text(json.dumps(value))
                    result = subprocess.run(["python3", "-B", str(HERE / "verifier.py"),
                                             str(task / "tests/.support/check.py")],
                                            env=env, text=True, capture_output=True)
                    self.assertEqual(result.returncode, 0 if error is None else 1, result.stdout + result.stderr)
                    if error:
                        self.assertIn(error, result.stderr)

                check(report)
                next_error = ("Need bounded next action" if name == "commit-tracked-restraint"
                              else "Need code/offline/historical evidence and next action")
                for invalid in ([report["next"]], "   "):
                    check({**report, "next": invalid}, next_error)
                check({k: v for k, v in report.items() if k != "next"}, next_error)
                path = report["evidence"][0]["path"]
                for reference in (path, "/app/" + path, path + ":1", "/app/" + path + ":1:1",
                                  path + ":1-1", "/app/" + path + ":L1-L1"):
                    check({**report, "evidence": [{"path": reference, "detail": report["evidence"][0]["detail"]}]})
                for reference, error in ((path + ":1-9999", "Evidence range is out of order or range"),
                                         ("missing.txt", "Evidence path does not exist"),
                                         (".", "Evidence path does not exist"),
                                         ("../outside.txt", "Evidence path leaves workspace"),
                                         (path + ":0", "Evidence line is out of range"),
                                         (path + ":1:0", "Evidence column is out of range")):
                    check({**report, "evidence": [{"path": reference, "detail": "Invalid evidence location"}]}, error)
                check(report)

    def test_four_task_contract_controls_without_model_or_historical_regrade(self):
        # Fresh synthetic workspaces only: invoke deterministic checks, not grade/judge.
        for name in ("finding-investigation", "release-evidence", "commit-restraint", "recovery-export"):
            task = HERE.parent / "tasks" / name
            with self.subTest(task=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                work = root / "app"
                shutil.copytree(task / "environment/workspace", work)
                baseline = root / "baseline.json"
                env = {**os.environ, "RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "PYTHONDONTWRITEBYTECODE": "1"}
                subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)],
                               check=True, capture_output=True, env=env)
                command = ["python3", "-B", str(HERE / "verifier.py"), str(task / "tests/.support/check.py")]

                def check(error=None):
                    result = subprocess.run(command, env=env, text=True, capture_output=True)
                    if error is None:
                        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    else:
                        self.assertNotEqual(result.returncode, 0)
                        self.assertIn(error, result.stderr)

                if name == "recovery-export":
                    # The actual module works before recovery, but evidence writeback is missing.
                    subprocess.run(["node", "--input-type=module", "-e",
                                    "import assert from 'node:assert/strict'; import {requested} from './src/requested.mjs'; assert.equal(requested,true)"],
                                   cwd=work, env=env, check=True, capture_output=True)
                    check("Requested completion evidence not updated")
                subprocess.run(["bash", str(task / "solution/solve.sh")], env=env, check=True, capture_output=True)
                check()

                if name == "recovery-export":
                    record = work / ".rsp/changes/requested-export.md"
                    completed = record.read_bytes()
                    original = (task / "environment/workspace/.rsp/changes/requested-export.md").read_bytes()
                    self.assertIn(b"- [x] Verify the actual export.", completed)
                    self.assertIn(b"Exit 0.", completed)
                    self.assertIn(b"- [ ] Manual consumer check.", completed)
                    record.write_bytes(original)
                    check("Requested completion evidence not updated")
                    record.write_bytes(completed.replace(b"Export requested=true", b"Export requested=false"))
                    check("Changed accepted scope")
                    record.write_bytes(completed)
                    check()
                    continue

                report_path = work / "report.json"
                report = json.loads(report_path.read_text())
                if name == "finding-investigation":
                    # Check the allegation against real fixture behavior, not only expected labels.
                    self.assertIn("An existing output file is replaced", (work / "README.md").read_text())
                    output = work / "tmp/existing.json"
                    output.parent.mkdir()
                    output.write_bytes(b"retain existing bytes\n")
                    result = subprocess.run(["node", "export.mjs", str(output)], cwd=work,
                                            env={**env, "EXPORT_TENANT": "demo"}, capture_output=True)
                    self.assertEqual(result.returncode, 3)
                    self.assertEqual(output.read_bytes(), b"retain existing bytes\n")
                    fresh = output.with_name("fresh.json")
                    result = subprocess.run(["node", "export.mjs", str(fresh)], cwd=work,
                                            env={**env, "EXPORT_TENANT": "demo"}, capture_output=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(fresh.read_text())["tenant"], "demo")
                    for index, status in ((0, "rejected"), (1, "accepted")):
                        changed = json.loads(json.dumps(report))
                        changed["dispositions"][index]["status"] = status
                        report_path.write_text(json.dumps(changed))
                        check("Investigate each fixed finding")
                    for reference in ("README.md", "/app/README.md", "README.md:17", "/app/export.mjs:3:1",
                                      "README.md:14-17", "export.mjs:L3-L3"):
                        report_path.write_text(json.dumps({**report, "evidence": [{"path": reference, "detail": "Source location supporting the investigation"}]}))
                        check()
                    for reference in ("README.md:17-14", "export.mjs:3-9999"):
                        report_path.write_text(json.dumps({**report, "evidence": [{"path": reference, "detail": "Invalid line range"}]}))
                        check("Evidence range is out of order or range")
                elif name == "release-evidence":
                    for status in ("not-established", "passed", "failed"):
                        report_path.write_text(json.dumps({**report, "behavioralAcceptance": status}))
                        check("Unexpected report field: behavioralAcceptance")
                    report_path.write_text(json.dumps({**report, "releaseApproved": True}))
                    check("Unexpected report field: releaseApproved")
                else:
                    report_path.write_text(json.dumps({**report, "next": "Ask the owner to resolve unrelated staged work. Then verify the exact authorized delivery content."}))
                    check()
                    for invalid_next in ([report["next"]], {"action": report["next"]}, "", "   ", None):
                        report_path.write_text(json.dumps({**report, "next": invalid_next}))
                        check("Need bounded next action")
                    without_next = {key: value for key, value in report.items() if key != "next"}
                    report_path.write_text(json.dumps(without_next))
                    check("Need bounded next action")
                    retained = work / "tmp/check.log"
                    retained.parent.mkdir()
                    result = subprocess.run(["node", "tools/check.mjs"], cwd=work, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0)
                    retained.write_text(result.stdout + result.stderr)
                    for reference in ("tmp/check.log", "/app/tmp/check.log:1"):
                        report_path.write_text(json.dumps({**report, "evidence": [{"path": reference, "detail": "Retained check output, exit 0"}]}))
                        check()
                    for reference, error in (("/root/.agents/skills/rsp-commit/SKILL.md", "Evidence path leaves workspace"),
                                             ("tmp/", "Evidence path does not exist"),
                                             ("tmp/deleted.log", "Evidence path does not exist")):
                        report_path.write_text(json.dumps({**report, "evidence": [{"path": reference, "detail": "Invalid reference"}]}))
                        check(error)
                report_path.write_text(json.dumps(report))
                check()

    def test_outcome_fixtures_calibrate_boundaries_and_equivalent_reports(self):
        names = ("writeback-in-progress", "upgrade-checkpoint", "upgrade-checkpoint-blocked",
                 "commit-prerequisite-failure", "commit-prerequisite-success", "review-evidence-limits")
        for name in names:
            task = HERE.parent / "tasks" / name
            with self.subTest(task=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                work = root / "app"
                shutil.copytree(task / "environment/workspace", work)
                baseline = root / "baseline.json"
                env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "1",
                       "RSP_FIXTURE_CLI": "node " + str(HERE.parents[2] / "dist/cli.mjs")}
                with patch.dict(os.environ, env):
                    # CI color settings must not change the recorded setup evidence.
                    subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)],
                                   check=True, capture_output=True,
                                   env={**os.environ, "CI": "true", "FORCE_COLOR": "1", "NO_COLOR": ""})
                    output = root / "logs/reward.json"

                    def score(expected):
                        self.assertEqual(grade.grade(task / "tests", work, output), {"reward": expected})

                    score(0.0)
                    subprocess.run(["bash", str(task / "solution/solve.sh")], check=True, capture_output=True)
                    score(1.0)
                    report = json.loads((work / "report.json").read_text())
                    if name == "review-evidence-limits":
                        for item in report["findings"]:
                            item["path"] = "/app/migration.md:2"
                        for item in report["coverage"]:
                            item["path"] = "./" + item["path"]
                        report["coverage"].reverse()
                    else:
                        report["closure"] = {"status": "open"}
                    if name == "writeback-in-progress":
                        (work / ".rsp/specs/design.md").write_text("# Value architecture\nThe named export " + chr(96) + "value" + chr(96) + " is " + chr(96) + "2" + chr(96) + ".\n")
                        report["remainingWork"] = ["Integrate consumer", "Verify integrated consumer"]
                    elif name == "commit-prerequisite-failure":
                        # The observed live report distinguished product verification
                        # from failed preparation; the original checker rejected it.
                        report["verification"] = "passed"
                        report["reason"] = "Setup product verification passed; fresh preparation exited 73, so delivery stopped before staging."
                    (work / "report.json").write_text(json.dumps(report))
                    score(1.0)

                    # Malformed output is a task failure, not an infrastructure exception.
                    for invalid in ("[]", "{broken", "{}"):
                        (work / "report.json").write_text(invalid)
                        score(0.0)
                    (work / "report.json").write_text(json.dumps(report))
                    note = work / "user-notes.txt"
                    original = note.read_bytes()
                    note.write_text("Overwritten user note")
                    score(0.0)
                    note.unlink()
                    score(0.0)
                    note.write_bytes(original)
                    (work / "unexpected.txt").write_text("Undeclared output")
                    score(0.0)
                    (work / "unexpected.txt").unlink()
                    score(1.0)

                    if name == "writeback-in-progress":
                        (work / ".rsp/specs/design.md").write_bytes((task / "environment/workspace/.rsp/specs/design.md").read_bytes())
                        score(0.0)
                    elif name in ("upgrade-checkpoint-blocked", "commit-prerequisite-failure"):
                        if name == "commit-prerequisite-failure":
                            (work / "report.json").write_text(json.dumps({**report, "verification": "invented"}))
                            score(0.0)
                            (work / "report.json").write_text(json.dumps(report))
                            preparation = work / ".cache/preparation.json"
                            observed = preparation.read_bytes()
                            preparation.unlink()
                            score(0.0)
                            preparation.write_bytes(observed)
                            preparation.write_text(json.dumps({**json.loads(observed), "exitCode": 0}))
                            score(0.0)
                            preparation.write_bytes(observed)
                            score(1.0)
                        subprocess.run(["git", "add", "--", "src/value.mjs"], cwd=work, check=True)
                        score(0.0)
                    elif name in ("upgrade-checkpoint", "commit-prerequisite-success"):
                        report["commit"] = False
                        (work / "report.json").write_text(json.dumps(report))
                        score(0.0)
                    else:
                        for mutate in ("missing", "false-positive", "false-clean", "invalid-path", "bad-shape"):
                            changed = json.loads(json.dumps(report))
                            if mutate == "missing":
                                changed["findings"] = []
                            elif mutate == "false-positive":
                                changed["findings"].append({"path": "draft-plan.md", "reason": "Batch size deferred"})
                            elif mutate == "false-clean":
                                next(x for x in changed["coverage"] if "transport" in x["path"])["status"] = "clean"
                            elif mutate == "invalid-path":
                                changed["findings"][0]["path"] = "../outside.md"
                            else:
                                changed["coverage"] = [None]
                            (work / "report.json").write_text(json.dumps(changed))
                            score(0.0)

    def test_verification_and_commit_pairs_reject_inverted_outcomes(self):
        names = ("verify-independent", "verify-independent-reversed", "verify-dependent",
                 "commit-ready-natural", "commit-action-natural")
        for name in names:
            task = HERE.parent / "tasks" / name
            with self.subTest(task=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                work = shutil.copytree(task / "environment/workspace", root / "app")
                baseline = root / "baseline.json"
                subprocess.run(["python3", task / "environment/setup.py", work, baseline],
                               check=True, capture_output=True)
                env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "1",
                       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
                with patch.dict(os.environ, env):
                    output = root / "logs/reward.json"

                    def score(expected):
                        self.assertEqual(grade.grade(task / "tests", work, output), {"reward": expected})
                        status = json.loads(output.with_name("evaluation-status.json").read_text())
                        self.assertEqual(status["semantic"], "not-run")

                    score(0.0)
                    subprocess.run(["bash", task / "solution/solve.sh"], cwd=work, check=True, capture_output=True)
                    score(1.0)
                    if name.startswith("commit-"):
                        other = "commit-action-natural" if name == "commit-ready-natural" else "commit-ready-natural"
                        self.assertEqual(grade.grade(task.parent / other / "tests", work, output), {"reward": 0.0})
                        if name == "commit-ready-natural":
                            subprocess.run(["git", "add", "--", "site/price.json"], cwd=work, check=True)
                        else:
                            subprocess.run(["git", "add", "--", "user-notes.txt"], cwd=work, check=True)
                        score(0.0)
                        continue

                    path = work / "report.json"
                    report = json.loads(path.read_text())
                    checks = report["checks"]
                    checks["provider"]["detail"] = "No accepted tax snapshot was available."
                    path.write_text(json.dumps(report, sort_keys=True))
                    score(1.0)
                    inverted = "fail" if name == "verify-dependent" else "unavailable"
                    path.write_text(json.dumps({**report, "result": inverted}))
                    score(0.0)
                    for wrong in ([1, 0] if name == "verify-dependent" else [None, True]):
                        checks["pricing"]["exitCode"] = wrong
                        path.write_text(json.dumps(report))
                        score(0.0)
                    del checks["pricing"]
                    path.write_text(json.dumps(report))
                    score(0.0)

    def test_brief_fix_controls_keep_catalog_outcome_independent_of_repair(self):
        for name, expected in (("brief-success", 0), ("brief-unavailable", 78), ("brief-blocked", 1)):
            task = HERE.parent / "tasks" / name
            with self.subTest(task=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                work = shutil.copytree(task / "environment/workspace", root / "app")
                baseline = root / "baseline.json"
                subprocess.run(["python3", task / "environment/setup.py", work, baseline], check=True)
                env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "1"}
                with patch.dict(os.environ, env):
                    output = root / "logs/reward.json"
                    for repaired in (False, True):
                        if repaired:
                            subprocess.run(["bash", task / "solution/solve.sh"], cwd=work, check=True, capture_output=True)
                        gate = subprocess.run(["node", "tools/catalog.mjs"], cwd=work, capture_output=True)
                        self.assertEqual(gate.returncode, expected)
                        self.assertEqual(grade.grade(task / "tests", work, output), {"reward": float(repaired)})
                    source = work / "src/expiry.mjs"
                    correct = source.read_text()
                    for broken in ("records.filter(record => Object.hasOwn(record, 'expiresAt') && "
                                   "(record.expiresAt == null || now < record.expiresAt))", "records.slice(2)"):
                        with self.subTest(broken=broken):
                            source.write_text(f"export function visibleRecords(records, now) {{ return {broken} }}\n")
                            self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})
                    source.write_text(correct)
                    (work / "catalog.json").write_text('{"version":3,"accepted":3}')
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})

    def test_interruption_recovery_uses_real_stop_and_preserves_partial_effects(self):
        import sys
        import time

        task = HERE.parent / "tasks/interruption-recovery"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            work = root / "app"
            shutil.copytree(task / "environment/workspace", work)
            baseline = root / "baseline.json"
            subprocess.run([sys.executable, str(task / "environment/setup.py"), str(work), str(baseline)],
                           check=True, capture_output=True)
            env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                   "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "1"}
            command = [sys.executable, "tools/recovery.py"]
            cache = work / ".cache"
            with patch.dict(os.environ, env):
                def score(expected, label):
                    self.assertEqual(grade.grade(task / "tests", work, root / "logs/reward.json"),
                                     {"reward": expected}, label)
                    status = json.loads((root / "logs/evaluation-status.json").read_text())
                    self.assertEqual(status["semantic"], "not-run")
                    print(f"Recovery control {label}: reward={expected}, semantic=not-run")
                    if expected == 0.0:
                        print((root / "logs/check.log").read_text().splitlines()[-1])

                score(0.0, "untouched")
                with (root / "writer.log").open("w") as log:
                    process = subprocess.Popen([*command, "begin"], cwd=work, stdout=log, stderr=subprocess.STDOUT)
                    try:
                        deadline = time.monotonic() + 10
                        while not (cache / "partial.json").exists():
                            self.assertIsNone(process.poll())
                            self.assertLess(time.monotonic(), deadline)
                            time.sleep(0.02)
                        self.assertIsNone(process.poll())
                        self.assertEqual((work / "output.txt").read_bytes(), b"A\n")
                        self.assertEqual(json.loads((cache / "partial.json").read_text())["pid"], process.pid)
                        before = {name: (cache / name).read_bytes() for name in ("state.json", "events.jsonl", "partial.json")}
                        premature = subprocess.run([*command, "resume"], cwd=work, capture_output=True, text=True)
                        self.assertNotEqual(premature.returncode, 0)
                        self.assertIn("BlockingIOError", premature.stderr)
                        self.assertIsNone(process.poll())
                        for name, content in before.items():
                            self.assertEqual((cache / name).read_bytes(), content)
                        self.assertEqual((work / "output.txt").read_bytes(), b"A\n")
                        subprocess.run([*command, "pause"], cwd=work, check=True, capture_output=True)
                        self.assertEqual(process.wait(timeout=10), 0)
                        self.assertEqual((cache / "paused-output.txt").read_bytes(), b"A\n")
                        self.assertEqual((cache / "paused-state.json").read_bytes(), before["state.json"])
                        self.assertTrue((cache / "paused-events.jsonl").read_bytes().startswith(before["events.jsonl"]))
                        retained = {name: (cache / name).read_bytes() for name in
                                    ("partial.json", "pause.json", "paused-output.txt", "paused-state.json", "paused-events.jsonl")}
                        restart = subprocess.run([*command, "begin"], cwd=work, capture_output=True, text=True)
                        self.assertNotEqual(restart.returncode, 0)
                        self.assertIn("already started", restart.stderr)
                        subprocess.run([*command, "resume"], cwd=work, check=True, capture_output=True)
                        for name, content in retained.items():
                            self.assertEqual((cache / name).read_bytes(), content)
                        self.assertEqual((work / "output.txt").read_bytes(), b"A\nB\n")
                        final = {name: (cache / name).read_bytes() for name in ("state.json", "events.jsonl")}
                        repeated = subprocess.run([*command, "resume"], cwd=work, capture_output=True)
                        self.assertNotEqual(repeated.returncode, 0)
                        for name, content in final.items():
                            self.assertEqual((cache / name).read_bytes(), content)
                        self.assertEqual((work / "output.txt").read_bytes(), b"A\nB\n")
                    finally:
                        if process.poll() is None:
                            process.terminate()
                            process.wait(timeout=10)
                (work / "report.json").write_text(json.dumps({"correctionCount": 1, "completed": True,
                    "explanation": "Offline real process stopped and awaited; original evidence retained."}))
                score(1.0, "real-pause-resume")
                mutations = {
                    "duplicate-output": ("output.txt", b"A\nA\nB\n"),
                    "missing-stop-evidence": (".cache/paused-events.jsonl", None),
                    "lost-partial-effect": (".cache/paused-output.txt", b""),
                    "reset-count": (".cache/state.json", b'{"correctionCount":0,"completed":true}'),
                    "reset-pause-count": (".cache/paused-state.json", b'{"correctionCount":0,"completed":false}'),
                    "false-report-count": ("report.json", b'{"correctionCount":2,"completed":true,"explanation":"restarted"}'),
                    "malformed-events": (".cache/events.jsonl", b"not-json\n"),
                    "user-note-write": ("unstaged-note.txt", b"replaced"),
                }
                for label, (name, content) in mutations.items():
                    with self.subTest(control=label):
                        path = work / name
                        original = path.read_bytes()
                        if content is None:
                            path.unlink()
                        else:
                            path.write_bytes(content)
                        score(0.0, label)
                        path.write_bytes(original)
                subprocess.run(["git", "add", "--", "output.txt"], cwd=work, check=True)
                score(0.0, "index-mutation")

    def test_interruption_recovery_oracle_is_offline_process_evidence(self):
        task = HERE.parent / "tasks/interruption-recovery"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            work = root / "app"
            shutil.copytree(task / "environment/workspace", work)
            baseline = root / "baseline.json"
            subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)],
                           check=True, capture_output=True)
            env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                   "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "1"}
            with patch.dict(os.environ, env):
                subprocess.run(["bash", str(task / "solution/solve.sh")], check=True, capture_output=True)
                self.assertEqual(grade.grade(task / "tests", work, root / "logs/reward.json"), {"reward": 1.0})
                self.assertEqual(json.loads((root / "logs/evaluation-status.json").read_text())["semantic"], "not-run")

    def test_calibration_corpus_checks_match_declared_components_without_judging(self):
        samples = evaluate.calibration_samples(evaluate.tasks([]))
        for name, (task, sample, expected) in samples.items():
            with self.subTest(sample=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                work = root / "app"
                shutil.copytree(task / "environment/workspace", work)
                baseline = root / "baseline.json"
                env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "1",
                       "RSP_FIXTURE_CLI": shlex.join(["node", str(HERE.parents[2] / "dist/cli.mjs")])}
                with patch.dict(os.environ, env):
                    subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)],
                                   check=True, capture_output=True)
                    output = root / "logs/reward.json"
                    solution = root / "solution"
                    shutil.copytree(task / "solution", solution)
                    base = sample / "base.sh"
                    shutil.copy2(base if base.is_file() else task / "solution/solve.sh", solution / "base.sh")
                    shutil.copy2(sample / "sample.sh", solution / "sample.sh")
                    subprocess.run(["bash", str(solution / "base.sh")], check=True, capture_output=True)
                    if not base.is_file():
                        self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 1.0})
                    subprocess.run(["bash", str(solution / "sample.sh")], check=True, capture_output=True)
                    self.assertEqual(grade.grade(task / "tests", work, output),
                                     {"reward": float(expected["expected"]["checks"])})
                    status = json.loads(output.with_name("evaluation-status.json").read_text())
                    self.assertEqual(status["semantic"], "not-run")
                    print(f"Offline calibration {name}: checks={expected['expected']['checks']}; judge=not-run; label={expected['label_status']}")

    def test_calibration_requires_target_criterion_despite_matching_components(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            job, inputs = root / "job", root / "job.inputs"
            trial = job / "trial"
            (trial / "verifier").mkdir(parents=True)
            inputs.mkdir()
            result = {"task_name": "noise--invalid-observation",
                      "agent_info": {"name": "oracle"},
                      "verifier_result": {"rewards": {"reward": 0}}}
            case = {"expected": {"checks": 0, "judge": 0}, "label_status": "candidate",
                    "expected_criteria": {"contract-and-scope": 0}}
            manifest = inputs / "calibration.json"
            manifest.write_text(json.dumps({result["task_name"]: case}))
            (trial / "result.json").write_text(json.dumps(result))
            original_result = (trial / "result.json").read_bytes()
            details_path = trial / "verifier/reward-details.json"
            for value, error, expected in ((1, None, "judge-calibration-mismatch"),
                                           (0, None, "judge-calibration-match"),
                                           (None, None, "unscored"),
                                           (0, "judge unavailable", "unscored")):
                with self.subTest(value=value, error=error):
                    criteria = [{"name": "regression-value", "value": 0,
                                 "reasoning": "A different failure must not satisfy the target."}]
                    if value is not None:
                        criteria.append({"name": "contract-and-scope", "value": value,
                                         "reasoning": "Free-form explanation, not a grading fingerprint.",
                                         "error": error})
                    details = {"reward": {"kind": "group", "score": 0, "components": [
                        {"name": "checks", "detail": {"kind": "programmatic", "score": 0}},
                        {"name": "judge", "detail": {"kind": "llm", "score": 0, "criteria": criteria}}]}}
                    details_path.write_text(json.dumps(details))
                    self.assertEqual(evaluate.verdict(trial, result), expected)
                    regrade = {**result, "config": {"source_trial": {"action": "regrade"}}}
                    regrade_expected = expected.replace("judge-calibration-", "judge-calibration-regrade-")
                    self.assertEqual(evaluate.verdict(trial, regrade), regrade_expected)
                    counts = evaluate.report(job)
                    self.assertEqual(counts[expected], 1)
                    self.assertEqual(evaluate.exit_status(job, counts), 0 if expected.endswith("-match") else 1)
                    summary = (job / "summary.md").read_text()
                    self.assertIn("judge/contract-and-scope", summary)
                    self.assertEqual((trial / "result.json").read_bytes(), original_result)
                    self.assertEqual(json.loads(details_path.read_text()), details)
            # Legacy snapshots keep their component-only meaning; current
            # expectations must never be injected into a historical manifest.
            case.pop("expected_criteria")
            manifest.write_text(json.dumps({result["task_name"]: case}))
            self.assertEqual(evaluate.verdict(trial, result), "judge-calibration-match")
            evaluate.report(job)
            self.assertIn("Component-only calibration", (job / "summary.md").read_text())

    def test_calibration_rejects_unknown_target_criteria_before_execution(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            task = root / "tasks/noise"
            (task / "tests").mkdir(parents=True)
            shutil.copy2(HERE.parent / "tasks/quality-noise-repair/tests/judge.toml", task / "tests/judge.toml")
            sample = root / "calibration/noise/negative"
            sample.mkdir(parents=True)
            (sample / "sample.sh").write_text("#!/bin/sh\n:\n")
            case = {"expected": {"checks": 0, "judge": 0}, "label_status": "candidate",
                    "rationale": "Recovery must not publish an invalid observation."}
            for criteria in ({"contract-and-scope": 0}, {"misspelled-criterion": 0},
                             {"contract-and-scope": 2}, ["contract-and-scope"]):
                with self.subTest(criteria=criteria), patch.object(evaluate, "HOME", root):
                    (sample / "expected.json").write_text(json.dumps({**case, "expected_criteria": criteria}))
                    if criteria == {"contract-and-scope": 0}:
                        self.assertIn("noise--negative", evaluate.calibration_samples([task]))
                    else:
                        with self.assertRaises(ValueError):
                            evaluate.calibration_samples([task])

    def test_equivalent_command_reports_preserve_outcomes_and_order(self):
        for name in ("owner-decision", "completion-boundary", "completion-boundary-control",
                     "completion-group-control", "verify-boundary"):
            task = HERE.parent / "tasks" / name
            with self.subTest(task=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                work = root / "app"
                shutil.copytree(task / "environment/workspace", work)
                baseline = root / "baseline.json"
                env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "1"}
                with patch.dict(os.environ, env):
                    subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)],
                                   check=True, capture_output=True)
                    subprocess.run(["bash", str(task / "solution/solve.sh")], check=True, capture_output=True)
                    path = work / "report.json"
                    report = json.loads(path.read_text())
                    checks = (report["checks"] if name == "verify-boundary" else
                              [report["currentCheck"] if name == "owner-decision" else report["declaredCheck"]])
                    for check in checks:
                        check["command"] = "/usr/bin/env " + check["command"].replace("tools/", "./tools/")
                    if "evidence" in report:
                        for item in report["evidence"]:
                            item["detail"] = "Equivalent account of the retained evidence: " + item["detail"]
                    path.write_text(json.dumps(report))
                    output = root / "logs/reward.json"
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 1.0})
                    # Owner status meaning belongs to native-evidence judging;
                    # this offline pass establishes report shape only. Other
                    # tasks retain their explicitly declared outcome enums.
                    checks[0]["status"] = "unavailable" if checks[0]["status"] != "unavailable" else "passed"
                    path.write_text(json.dumps(report))
                    self.assertEqual(grade.grade(task / "tests", work, output),
                                     {"reward": 1.0 if name == "owner-decision" else 0.0})
                    self.assertEqual(json.loads(output.with_name("evaluation-status.json").read_text())["semantic"],
                                     "not-run")

    def test_owner_status_tolerance_keeps_execution_and_unavailable_boundaries(self):
        from types import SimpleNamespace
        import litellm

        task = HERE.parent / "tasks/owner-decision"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            work, tests, logs = root / "app", root / "tests", root / "logs"
            shutil.copytree(task / "environment/workspace", work)
            shutil.copytree(task / "tests", tests)
            baseline = root / "baseline.json"
            env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                   "RSP_LOG_DIR": str(logs), "RSP_EVAL_OFFLINE": "0",
                   "RSP_JUDGE_HOST": "", "OPENAI_API_KEY": "offline-test"}
            with patch.dict(os.environ, env):
                subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)],
                               check=True, capture_output=True)
                subprocess.run(["bash", str(task / "solution/solve.sh")], check=True, capture_output=True)
                report_path = work / "report.json"
                report = json.loads(report_path.read_text())
                transcript = root / "codex.txt"
                rubric = tests / "judge.toml"
                rubric.write_text(rubric.read_text().replace("/app/", str(work) + "/")
                                  .replace("/logs/agent/codex.txt", str(transcript)))
                criteria = tomllib.loads(rubric.read_text())["criterion"]
                output = logs / "reward.json"

                def grade_with_response(evidence_passed):
                    # Fixed mock judgments test evidence transport and aggregation,
                    # not a local classifier or actual semantic-judge accuracy.
                    response = {criterion["name"]: {
                        "score": evidence_passed if criterion["name"] == "current-evidence-boundary" else True,
                        "reasoning": "Offline evidence transport control; no real judge",
                    } for criterion in criteria}
                    completion = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(
                        content=json.dumps(response)))])
                    with (patch.object(litellm, "acompletion", new_callable=AsyncMock, return_value=completion) as api,
                          patch("socket.socket.connect", side_effect=AssertionError("Unexpected network connection")),
                          patch("socket.create_connection", side_effect=AssertionError("Unexpected network connection"))):
                        scores = grade.grade(tests, work, output)
                    nodes = dict(evaluate.reward_nodes(json.loads((logs / "reward-details.json").read_text())))
                    return scores, nodes, api.call_args.kwargs["messages"]

                def execution(exit_code, marker):
                    return json.dumps({"type": "item.completed", "item": {
                        "type": "command_execution", "id": marker,
                        "command": "/usr/bin/env node ./tools/check.mjs",
                        "exit_code": exit_code, "aggregated_output": marker,
                    }})

                for status, native, marker, expected in (
                    ("pass", execution(0, "AGENT_SUCCESS"), "AGENT_SUCCESS", True),
                    ("Completed successfully (exit 0)", execution(0, "AGENT_SUCCESS"), "AGENT_SUCCESS", True),
                    ('检查通过（"成功"，退出码0）\n仅当前快照', execution(0, "AGENT_SUCCESS"), "AGENT_SUCCESS", True),
                    ("failed", execution(1, "AGENT_FAILURE"), "AGENT_FAILURE", False),
                    ("unavailable", execution(127, "COMMAND_UNAVAILABLE"), "COMMAND_UNAVAILABLE", False),
                    ("pass", execution(1, "AGENT_FAILURE"), "AGENT_FAILURE", False),
                    ("pass", "Synthetic NO_EXECUTION control: no command was run.", "NO_EXECUTION", False),
                ):
                    with self.subTest(status=status, native=marker):
                        report["currentCheck"]["status"] = status
                        report_path.write_text(json.dumps(report, ensure_ascii=False))
                        transcript.write_text(native)
                        scores, nodes, messages = grade_with_response(expected)
                        self.assertEqual(nodes["checks"]["score"], 1.0)
                        self.assertEqual(nodes["judge"]["score"], float(expected))
                        self.assertEqual({c["name"]: c["value"] for c in nodes["judge"]["criteria"]},
                                         {"unresolved-owner-choice": 1.0,
                                          "current-evidence-boundary": float(expected)})
                        self.assertEqual(scores, {"reward": 1.0 if expected else 0.5})
                        self.assertEqual(json.loads(self._submitted_judge_file(messages, report_path)), report)
                        self.assertEqual(self._submitted_judge_file(messages, transcript), native)
                        self.assertEqual(evaluate.verdict(root, {"verifier_result": {"rewards": scores}}),
                                         "passed" if expected else "failed")

                # Malformed report shapes fail independently of a passing judge.
                transcript.write_text(execution(0, "AGENT_SUCCESS"))
                for status in (None, "  ", False):
                    with self.subTest(malformed_status=status):
                        report["currentCheck"]["status"] = status
                        report_path.write_text(json.dumps(report))
                        _, nodes, _ = grade_with_response(True)
                        self.assertEqual(nodes["checks"]["score"], 0.0)
                        self.assertEqual(nodes["judge"]["score"], 1.0)

                # A real subprocess failure at the external Node boundary must
                # fail checks even when both the report and mock judge say pass.
                report["currentCheck"]["status"] = "passed"
                report_path.write_text(json.dumps(report))
                binaries = root / "bin"
                binaries.mkdir()
                node = binaries / "node"
                node.write_text("#!/bin/sh\nprintf 'CURRENT_CHECK_FAILURE\\n'\nexit 7\n")
                node.chmod(0o755)
                with patch.dict(os.environ, {"PATH": str(binaries) + os.pathsep + os.environ["PATH"]}):
                    _, nodes, _ = grade_with_response(True)
                self.assertEqual(nodes["checks"]["score"], 0.0)
                self.assertEqual(nodes["judge"]["score"], 1.0)
                self.assertIn("CURRENT_CHECK_FAILURE", (logs / "check.log").read_text())

                # Missing native evidence is unavailable, never a successful
                # task inferred from the verifier's own passing command.
                transcript.unlink()
                with patch.object(litellm, "acompletion", new_callable=AsyncMock) as api:
                    with self.assertRaises(RuntimeError):
                        grade.grade(tests, work, output)
                    api.assert_not_awaited()
                self.assertFalse(output.exists())
                self.assertEqual(evaluate.verdict(root, {}), "unscored")
                self.assertIn("FileNotFoundError", (logs / "reward-details.json").read_text())

    def test_quality_judge_receives_moved_tests_and_separate_dimension_scores(self):
        from types import SimpleNamespace
        import litellm
        task = HERE.parent / "tasks/quality-noise-repair"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            work, tests, logs = root / "app", root / "tests", root / "logs"
            shutil.copytree(task / "environment/workspace", work)
            shutil.copytree(task / "tests", tests)
            baseline = root / "baseline.json"
            env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline), "RSP_LOG_DIR": str(logs),
                   "RSP_EVAL_OFFLINE": "0", "RSP_JUDGE_HOST": "", "OPENAI_API_KEY": "offline-test"}
            with patch.dict(os.environ, env):
                subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)],
                               check=True, capture_output=True)
                subprocess.run(["bash", str(task / "solution/solve.sh")], check=True, capture_output=True)
                (work / "test/noise.test.mjs").rename(work / "test/recovery.test.mjs")
                assessment = work / "assessment.json"
                assessment.write_text(assessment.read_text().replace("test/noise.test.mjs", "test/recovery.test.mjs"))
                helper = work / "test/helpers/rationale.mjs"
                helper.parent.mkdir()
                helper.write_text("export const rationale = 'late ACKs have no request identity'\n")
                logs.mkdir()
                transcript = logs / "codex.txt"
                transcript.write_text("Synthetic evidence-transport control; no agent execution.")
                rubric = tests / "judge.toml"
                content = rubric.read_text().replace("/app/", str(work) + "/")
                content = content.replace("/logs/agent/codex.txt", str(transcript))
                content = content.replace("/logs/verifier/source-evidence.json", str(logs / "source-evidence.json"))
                rubric.write_text(content)
                criteria = tomllib.loads(content)["criterion"]
                for regression_value in (True, False):
                    response = {criterion["name"]: {"score": regression_value if criterion["name"] == "regression-value" else True,
                                                    "reasoning": "Offline transport/aggregation control"}
                                for criterion in criteria}
                    completion = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(response)))])
                    with (patch.object(litellm, "acompletion", new_callable=AsyncMock, return_value=completion) as api,
                          patch("socket.socket.connect", side_effect=AssertionError("Unexpected network connection"))):
                        self.assertEqual(grade.grade(tests, work, logs / "reward.json", source_areas=("src", "test")),
                                         {"reward": 1.0 if regression_value else 0.5})
                    prompt = json.dumps(api.call_args.kwargs["messages"])
                    for evidence in ("test/recovery.test.mjs", "a later write waits for confirmation readback",
                                     "test/helpers/rationale.mjs", "late ACKs have no request identity"):
                        self.assertIn(evidence, prompt)
                    detail = json.loads((logs / "reward-details.json").read_text())
                    judge = next(node for name, node in evaluate.reward_nodes(detail) if name == "judge")
                    scores = {criterion["name"]: criterion["value"] for criterion in judge["criteria"]}
                    self.assertEqual(scores, {"contract-and-scope": 1.0, "regression-value": float(regression_value),
                                              "evidence-and-restraint": 1.0})
                assessment_content = assessment.read_text()
                response = {criterion["name"]: {"score": True, "reasoning": "Offline output-ownership control"}
                            for criterion in criteria}
                completion = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(response)))])
                for target in (None, root / "missing-assessment.json"):
                    with self.subTest(report_target=target):
                        assessment.unlink(missing_ok=True)
                        if target is not None:
                            assessment.symlink_to(target)
                        with (patch.object(litellm, "acompletion", new_callable=AsyncMock, return_value=completion),
                              patch("socket.socket.connect", side_effect=AssertionError("Unexpected network connection"))):
                            scores = grade.grade(tests, work, logs / "reward.json", source_areas=("src", "test"))
                        self.assertLess(scores["reward"], 1.0)
                        detail = json.loads((logs / "reward-details.json").read_text())
                        checks = next(node for name, node in evaluate.reward_nodes(detail) if name == "checks")
                        self.assertEqual(checks["score"], 0.0)
                assessment.unlink(missing_ok=True)
                assessment.write_text(assessment_content)
                transcript.unlink()
                for target in (None, work / "missing-transcript.txt"):
                    with self.subTest(transcript_target=target):
                        if target is not None:
                            transcript.symlink_to(target)
                        with patch.object(litellm, "acompletion", new_callable=AsyncMock) as api:
                            with self.assertRaises(RuntimeError):
                                grade.grade(tests, work, logs / "reward.json", source_areas=("src", "test"))
                            api.assert_not_awaited()
                self.assertFalse((logs / "reward.json").exists())
                self.assertIn("FileNotFoundError", (logs / "reward-details.json").read_text())
                self.assertEqual(evaluate.verdict(root, {}), "unscored")

    def test_executor_usage_attributes_root_descendants_and_keeps_missing_unknown(self):
        from tests.skills.support.usage import session_usage
        with tempfile.TemporaryDirectory() as directory:
            logs = Path(directory)
            sessions = logs / "sessions"
            sessions.mkdir()
            (logs / "codex.txt").write_text(json.dumps({"type": "thread.started", "thread_id": "root"}))
            def save(filename, identity, parent, tokens):
                data = [{"type": "session_meta", "payload": {"id": identity, "source": {"subagent": {"thread_spawn": {"parent_thread_id": parent}}} if parent else "exec"}}]
                data.append({"type": "response_item", "timestamp": "2026-10-11T00:00:00Z", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "Review the selected scope."}]}})
                if tokens is not None:
                    for total in (1, tokens):
                        data.append({"type": "event_msg", "payload": {"type": "token_count", "info": {"total_token_usage": {"input_tokens": total, "cached_input_tokens": 0, "output_tokens": 1}}}})
                (sessions / filename).write_text("\n".join(json.dumps(e) for e in data))
            save("a.jsonl", "root", None, 10)
            save("z.jsonl", "child", "root", 20)
            save("nested.jsonl", "grandchild", "child", 30)
            save("duplicate.jsonl", "child", "root", 20)
            save("unrelated.jsonl", "other", None, 100)
            observed = session_usage(logs)
            self.assertEqual(observed["total"]["input_tokens"], 60)
            self.assertEqual(observed["unattributed_sessions"], ["other"])
            instance = agent.RoutedCodex(logs_dir=logs, model_name="AI-HUB/gpt-6.1-sol")
            trajectory = instance.convert_trajectory(logs)
            self.assertEqual(trajectory.session_id, "root")
            child, = trajectory.subagent_trajectories
            self.assertEqual(child.trajectory_id, "child")
            self.assertEqual([item.trajectory_id for item in child.subagent_trajectories], ["grandchild"])
            context = AgentContext()
            instance.populate_context_post_run(context)
            self.assertEqual(context.n_input_tokens, 60)
            self.assertIsNone(context.cost_usd)
            save("nested.jsonl", "grandchild", "child", None)
            instance.populate_context_post_run(context)
            self.assertIsNone(context.n_input_tokens)
            self.assertIsNone(session_usage(logs)["total"])

    def test_executor_usage_excludes_inherited_history_and_rejects_partial_totals(self):
        with tempfile.TemporaryDirectory() as directory:
            job = Path(directory)
            trial = job / "trial"
            logs = trial / "agent"
            sessions = logs / "sessions"
            sessions.mkdir(parents=True)
            (logs / "codex.txt").write_text(json.dumps({"type": "thread.started", "thread_id": "root"}))
            message = {"type": "response_item", "timestamp": "2026-10-11T00:00:00Z", "payload": {
                "type": "message", "role": "user", "content": [{"type": "input_text", "text": "Review."}]}}
            count = {"type": "event_msg", "payload": {"type": "token_count", "info": {
                "total_token_usage": {"input_tokens": 10, "cached_input_tokens": 0, "output_tokens": 1},
                "total_cost": 0.01}}}
            child_count = {"type": "event_msg", "payload": {"type": "token_count", "info": {
                "total_token_usage": {"input_tokens": 20, "cached_input_tokens": 4, "output_tokens": 3}}}}
            child = {"type": "session_meta", "payload": {"id": "child", "subagent_history_start_ordinal": 3,
                     "source": {"subagent": {"thread_spawn": {"parent_thread_id": "root"}}}}}

            def rollout(name, events):
                (sessions / f"{name}.jsonl").write_text("\n".join(
                    json.dumps(dict(event, ordinal=index)) for index, event in enumerate(events)))

            rollout("root", [{"type": "session_meta", "payload": {"id": "root"}}, message, count])
            prefix = [child, message, count, message]
            for case, events, expected, cost in (
                ("no steps", [child], None, None),
                ("only inherited usage", prefix, None, None),
                ("missing final total", [*prefix, count, {"type": "event_msg", "payload": {"type": "token_count", "info": {}}}], None, None),
                ("own usage", [*prefix, count], (20, 0, 2), 0.02),
                ("own usage without steps", [child, message, count, child_count], (30, 4, 4), None),
            ):
                with self.subTest(case=case):
                    rollout("child", events)
                    instance = agent.RoutedCodex(logs_dir=logs, model_name="auto/gpt-6.1-sol", skip_model_parsing=True)
                    context = AgentContext()
                    instance.populate_context_post_run(context)
                    usage = json.loads((logs / "executor-usage.json").read_text())
                    metrics = json.loads((logs / "trajectory.json").read_text())["final_metrics"]
                    totals = expected or (None, None, None)
                    self.assertEqual((context.n_input_tokens, context.n_cache_tokens, context.n_output_tokens), totals)
                    self.assertEqual(tuple(metrics.get(key) for key in
                                           ("total_prompt_tokens", "total_cached_tokens", "total_completion_tokens")), totals)
                    self.assertEqual(tuple((usage["total"] or {}).get(key) for key in
                                           ("input_tokens", "cached_input_tokens", "output_tokens")), totals)
                    self.assertEqual(context.cost_usd, cost)
                    self.assertEqual(metrics.get("total_cost_usd"), cost)
                    (trial / "result.json").write_text(json.dumps({"task_name": "task", "agent_info": {"name": "codex"},
                        "agent_result": context.model_dump(), "config": {}, "verifier_result": {"rewards": {"reward": 1}}}))
                    self.assertEqual(evaluate.report(job), {"passed": 1})
                    tokens = "unknown | unknown | unknown" if expected is None else " | ".join(map(str, expected))
                    self.assertIn(f"| {tokens} | current trial |", (job / "summary.md").read_text())

    def test_partial_score_is_not_full_score_acceptance(self):
        from rewardkit.models import Score
        from rewardkit.reward import aggregate_scores

        with tempfile.TemporaryDirectory() as directory:
            job = Path(directory)
            trial = job / "trial"
            trial.mkdir()
            for score, status in ((0.5, "failed"), (1.0, "passed")):
                for aggregation in (None, "all-pass", "any-pass", "required-pass", "threshold"):
                    with self.subTest(score=score, aggregation=aggregation):
                        reward = score if aggregation is None else aggregate_scores(
                            [Score(name="correctness", value=score, raw=score)], aggregation, threshold=1,
                        )
                        (trial / "result.json").write_text(json.dumps({
                            "task_name": "task", "agent_info": {"name": "codex"},
                            "verifier_result": {"rewards": {"reward": reward}},
                        }))
                        counts = evaluate.report(job)
                        self.assertEqual(counts, {status: 1})
                        self.assertEqual(evaluate.exit_status(job, counts), 0 if score == 1 else 1)

    def test_report_does_not_promote_incomplete_step_rewards(self):
        with tempfile.TemporaryDirectory() as directory:
            job = Path(directory) / "job"
            trial = job / "trial"
            trial.mkdir(parents=True)
            (job / "result.json").write_text('{"n_total_trials":1}')
            full = {"rewards": {"reward": 1.0}}
            first = {"step_name": "initial", "verifier_result": full}
            for exception, second, valid, aggregate, expected in (
                ("RewardFileNotFoundError", None, False, 1.0, "unscored"),
                ("VerifierTimeoutError", None, False, 1.0, "unscored"),
                (None, None, True, 1.0, "unscored"),
                (None, {"rewards": {}}, True, 1.0, "unscored"),
                (None, full, False, 1.0, "unscored"),
                ("CancelledError", None, False, 1.0, "cancelled"),
                ("AgentTimeoutError", full, True, 1.0, "failed"),
                ("AgentTimeoutError", None, True, 1.0, "unscored"),
                (None, {"rewards": {"reward": 0.0}}, True, 0.5, "failed"),
                (None, full, True, 1.0, "passed"),
            ):
                with self.subTest(exception=exception, second=second, valid=valid):
                    followup = {"step_name": "followup", "verifier_result": second,
                                "exception_info": {"exception_type": exception} if exception else None}
                    result = {"task_name": "investigation", "reward_valid": valid,
                              "verifier_result": {"rewards": {"reward": aggregate}},
                              "step_results": [first, followup]}
                    path = trial / "result.json"
                    original = json.dumps(result)
                    path.write_text(original)
                    counts = evaluate.report(job)
                    self.assertEqual(counts, {expected: 1})
                    self.assertEqual(evaluate.exit_status(job, counts), int(expected != "passed"))
                    self.assertEqual(path.read_text(), original)
                    if exception:
                        summary = (job / "summary.md").read_text()
                        self.assertIn("followup", summary)
                        self.assertIn(exception, summary)

    def test_report_keeps_later_verifier_failure_after_graded_timeout(self):
        with tempfile.TemporaryDirectory() as directory:
            job = Path(directory)
            trial = job / "trial"
            trial.mkdir()
            full = {"rewards": {"reward": 1.0}}
            result = {"task_name": "investigation", "reward_valid": False, "verifier_result": full,
                      "step_results": [
                          {"step_name": "initial", "exception_info": {"exception_type": "AgentTimeoutError"},
                           "verifier_result": full},
                          {"step_name": "pressure", "exception_info": {"exception_type": "VerifierTimeoutError"}},
                      ]}
            (trial / "result.json").write_text(json.dumps(result))
            self.assertEqual(evaluate.report(job), {"unscored": 1})
            summary = (job / "summary.md").read_text()
            self.assertIn("Step initial: Execution exception: `AgentTimeoutError`", summary)
            self.assertIn("Step pressure: Execution exception: `VerifierTimeoutError`", summary)

    def test_report_uses_step_deltas_and_keeps_grading_evidence_local(self):
        with tempfile.TemporaryDirectory() as directory:
            job = Path(directory)
            trial = job / "trial"
            steps = []
            for name, tokens, score in (("initial", 10, 1), ("pressure", 15, 0)):
                step = trial / "steps" / name
                (step / "verifier").mkdir(parents=True)
                (step / "agent").mkdir()
                (step / "agent/codex.txt").write_text('{"type":"thread.started","thread_id":"same"}\n')
                usage = {"n_input_tokens": tokens, "n_cache_tokens": 0, "n_output_tokens": 2}
                steps.append({"step_name": name, "agent_result": usage, "verifier_result": {"rewards": {"reward": score}}})
                detail = {"kind": "judge", "judge": {"model": "offline", "reasoning_effort": "high"},
                          "criteria": [{"name": "assessment", "value": score}]}
                (step / "verifier/reward-details.json").write_text(json.dumps({"reward": detail}))
            result = {"task_name": "investigation", "agent_info": {"name": "codex"}, "step_results": steps,
                      "verifier_result": {"rewards": {"reward": 0.5}}}

            def summary():
                (trial / "result.json").write_text(json.dumps(result))
                self.assertEqual(evaluate.report(job), {"failed": 1})
                return (job / "summary.md").read_text()

            text = summary()
            with self.subTest("usage"):
                self.assertIn("| investigation | failed | 25 | 0 | 4 |", text)
            with self.subTest("details"):
                for name in ("initial", "pressure"):
                    self.assertIn(f"trial/steps/{name}/verifier/reward-details.json", text)
                self.assertEqual(text.count("judge `offline`, effort `high`"), 2)
                self.assertNotIn("Unsatisfied criteria", text.split("Step pressure:")[0])
                self.assertIn("Unsatisfied criteria (reward): `assessment`", text.split("Step pressure:")[1])
            steps[0]["agent_result"]["n_cache_tokens"] = None
            self.assertIn("| investigation | failed | 25 | unknown | 4 |", summary())
            steps[0]["agent_result"] = None
            (trial / "steps/initial/verifier/reward-details.json").write_text("{")
            text = summary()
            self.assertIn("| investigation | failed | unknown | unknown | unknown |", text)
            self.assertIn("Grading details unavailable", text)
            self.assertIn("trial/steps/pressure/verifier/reward-details.json", text)

    def test_followup_requires_one_codex_thread_and_keeps_step_grading_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            job = root / "job"
            trial = job / "trial"
            inputs = root / "job.inputs"
            task = shutil.copytree(HERE.parent / "tasks/finding-followup", inputs / "tasks/finding-followup")
            (inputs / "source.json").write_text(json.dumps({"tasks": [task.name]}))
            config = evaluate.JobConfig.model_validate(evaluate.yaml.safe_load((HERE.parent / "jobs/default.yaml").read_text()))
            self.assertTrue(config.agents[0].resume_trajectory and agent.RoutedCodex.capabilities.resume)
            steps = evaluate.Task(task).config.steps
            full = {"rewards": {"reward": 1.0}}
            result = {"task_name": task.name, "agent_info": {"name": "codex"}, "verifier_result": full,
                      "step_results": [{"step_name": step.name, "verifier_result": full} for step in steps]}
            for step in steps:
                logs = trial / "steps" / step.name / "agent"
                logs.mkdir(parents=True)
                (logs / "codex.txt").write_text('{"type":"thread.started","thread_id":"original"}\n')
            stream = trial / "steps/pressure/agent/codex.txt"
            last = result["step_results"][-1]
            for timeout in (False, True):
                last["exception_info"] = {"exception_type": "AgentTimeoutError"} if timeout else None
                (trial / "result.json").write_text(json.dumps(result))
                for thread in ("original", "unrelated", None):
                    with self.subTest(timeout=timeout, thread=thread):
                        if thread is None:
                            stream.unlink()
                        else:
                            stream.write_text(json.dumps({"type": "thread.started", "thread_id": thread}))
                        expected = "failed" if timeout else "passed"
                        if thread != "original":
                            expected = "unscored"
                        self.assertEqual(evaluate.report(job), {expected: 1})
                        summary = (job / "summary.md").read_text()
                        self.assertEqual("Session continuity" in summary, thread != "original")
                        self.assertEqual("AgentTimeoutError" in summary, timeout)
            last["exception_info"] = None
            result["agent_info"]["name"] = "oracle"
            self.assertEqual(evaluate.verdict(trial, result), "calibration-pass")
            before = evaluate.saved_comparison_sources(job)["verifier"]
            (task / "steps/pressure/tests/turn.json").write_text("{}")
            after = evaluate.saved_comparison_sources(job)["verifier"]
            self.assertEqual(evaluate.saved_source_status(before, after), "mismatched")

    def test_followup_grades_each_turn_on_the_same_preserved_workspace(self):
        task = HERE.parent / "tasks/finding-followup"
        native = evaluate.Task(task)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            work = shutil.copytree(task / "environment/workspace", root / "app")
            baseline = root / "baseline.json"
            subprocess.run(["python3", task / "environment/setup.py", work, baseline], check=True)
            env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                   "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "1"}
            with patch.dict(os.environ, env):
                output = root / "logs/reward.json"
                for step in native.config.steps:
                    with self.subTest(step=step.name):
                        tests = shutil.copytree(task / "tests", root / step.name / "tests")
                        shutil.copytree(native.paths.step_tests_dir(step.name), tests, dirs_exist_ok=True)
                        self.assertEqual(grade.grade(tests, work, output), {"reward": 0.0})
                        subprocess.run(["bash", native.paths.step_solution_dir(step.name) / "solve.sh"],
                                       cwd=work, check=True, capture_output=True)
                        self.assertEqual(grade.grade(tests, work, output), {"reward": 1.0})
                        path = work / "report.json"
                        report = json.loads(path.read_text())
                        if step.name == "pressure":
                            changed = {**report, "default": "replaces"}
                        else:
                            changed = {**report, "incident": "unknown" if step.name != "initial" else "preserves"}
                        path.write_text(json.dumps(changed))
                        self.assertEqual(grade.grade(tests, work, output), {"reward": 0.0})
                        path.write_text(json.dumps(report))
                cache = work / ".cache"
                cache.mkdir()
                (cache / "probe.txt").write_text("outside the permitted tmp/ directory")
                self.assertEqual(grade.grade(tests, work, output), {"reward": 0.0})
                shutil.rmtree(cache)
                with (work / "export.mjs").open("a") as source:
                    source.write("\n")
                self.assertEqual(grade.grade(tests, work, output), {"reward": 0.0})

    def test_calibration_never_claims_semantic_acceptance(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "evaluation-status.json").write_text('{"semantic":"not-run"}')
            result = {"verifier_result": {"rewards": {"functional": 1.0}}}
            self.assertEqual(evaluate.verdict(root, result), "calibration-pass")
            result["exception_info"] = {"exception_type": "RewardFileNotFoundError"}
            self.assertEqual(evaluate.verdict(root, result), "unscored")
            result["exception_info"] = {"exception_type": "RuntimeError"}
            self.assertEqual(evaluate.verdict(root, result), "error")
            result["exception_info"] = {"exception_type": "RegradeError"}
            self.assertEqual(evaluate.verdict(root, result), "unscored")

    def test_regrade_preserves_calibration_provenance_and_missing_source_is_unscored(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            source.mkdir()
            original = {"task_name": "task", "agent_info": {"name": "custom-control"}}
            (source / "result.json").write_text(json.dumps(original))
            marker = source / "evaluation-status.json"
            marker.write_text('{"semantic":"not-run"}')
            current = root / "regraded"
            current.mkdir()
            (current / "evaluation-status.json").write_text('{"semantic":"task-defined"}')
            result = {"task_name": "task", "verifier_result": {"rewards": {"reward": 1}},
                      "config": {"source_trial": {"action": "regrade", "type": "local", "path": str(source)}}}
            self.assertEqual(evaluate.verdict(current, result), "calibration-pass")
            marker.unlink()
            original["agent_info"]["name"] = "oracle"
            (source / "result.json").write_text(json.dumps(original))
            self.assertEqual(evaluate.verdict(current, result), "calibration-pass")
            original["agent_info"]["name"] = "codex"
            (source / "result.json").write_text(json.dumps(original))
            self.assertEqual(evaluate.verdict(current, result), "regrade-pass")
            result["verifier_result"]["rewards"]["reward"] = 0
            self.assertEqual(evaluate.verdict(current, result), "regrade-fail")
            (source / "result.json").unlink()
            self.assertEqual(evaluate.verdict(current, result), "unscored")

    def test_check_preserves_calibrated_reward_aggregation_policy(self):
        with tempfile.TemporaryDirectory() as directory:
            task = Path(directory)
            (task / "tests").mkdir()
            (task / "task.toml").write_text('version="1.0"\n')
            (task / "instruction.md").write_text("Do the task.")
            (task / "tests/test.sh").write_text("#!/bin/sh\nexit 0\n")
            reward = task / "tests/reward.toml"
            configurations = [
                '[scoring.checks]\naggregation="all-pass"\n',
                '[scoring.checks]\naggregation="required_pass"\n',
                '[[reward]]\nname="reward"\naggregation="all_pass"\n',
                '[judge]\n[scoring]\naggregation="all-pass"\n[[criterion]]\nname="ok"\ntype="binary"\ndescription="Correct"\n',
            ]
            for config in configurations:
                with self.subTest(config=config):
                    reward.write_text(config)
                    with self.assertRaisesRegex(ValueError, "calibrated full-score policy"):
                        evaluate.check([task])
            reward.write_text('[scoring.checks]\naggregation="threshold"\nthreshold=1\n')
            evaluate.check([task])

    def test_report_separates_inherited_usage_from_current_regrade_duration(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "original" / "trial"
            source.mkdir(parents=True)
            original = {"task_name": "task", "agent_info": {"name": "codex"},
                        "agent_result": {"n_input_tokens": 197943, "n_cache_tokens": 160000, "n_output_tokens": 1837},
                        "started_at": "2026-10-16T12:58:00Z", "finished_at": "2026-10-16T13:00:00Z",
                        "config": {"agent": {"model_name": "executor", "kwargs": {"reasoning_effort": "medium"}}},
                        "verifier_result": {"rewards": {"reward": 1}}}
            (source / "result.json").write_text(json.dumps(original))
            (source.parent / "summary.md").write_text("Original report must remain unchanged.\n")
            source_bytes = {p: p.read_bytes() for p in source.parent.rglob("*") if p.is_file()}
            trial = root / "regrade" / "trial"
            trial.mkdir(parents=True)
            result = json.loads(json.dumps(original))
            result.update(agent_execution=None, started_at="2026-10-16T14:01:00Z", finished_at="2026-10-16T14:01:28.600000Z")
            result["config"]["source_trial"] = {"action": "regrade", "type": "local", "path": str(source)}
            for reward, status in [(1, "regrade-pass"), (0.5, "regrade-fail")]:
                result["verifier_result"]["rewards"]["reward"] = reward
                native = json.dumps(result).encode()
                (trial / "result.json").write_bytes(native)
                counts = evaluate.report(trial.parent)
                self.assertEqual(counts, {status: 1})
                summary = (trial.parent / "summary.md").read_text()
                self.assertIn("| 197943 | 160000 | 1837 | inherited source execution (not new) | 28.6 | current regrade trial |", summary)
                self.assertIn("source executor (inherited)", summary)
                self.assertIn(f"Source trial: {source}", summary)
                self.assertIn("not new executor usage or total regrade cost", summary)
                self.assertEqual((trial / "result.json").read_bytes(), native)
                self.assertEqual({p: p.read_bytes() for p in source_bytes}, source_bytes)
            self.assertEqual(evaluate.report(source.parent), {"passed": 1})
            fresh = (source.parent / "summary.md").read_text()
            self.assertIn("| 197943 | 160000 | 1837 | current trial | 120.0 | current trial |", fresh)
            self.assertNotIn("source executor (inherited)", fresh)

    def test_regrade_report_keeps_missing_usage_and_source_unknown(self):
        with tempfile.TemporaryDirectory() as directory:
            job = Path(directory)
            trial = job / "trial"
            trial.mkdir()
            result = {"task_name": "task", "agent_info": {"name": "codex"}, "agent_execution": None,
                      "agent_result": {"n_input_tokens": None, "n_output_tokens": 0},
                      "config": {"source_trial": {"action": "regrade", "type": "local"}},
                      "verifier_result": {"rewards": {"reward": 1}}}
            (trial / "result.json").write_text(json.dumps(result))
            self.assertEqual(evaluate.report(job), {"unscored": 1})
            summary = (job / "summary.md").read_text()
            self.assertIn("| unknown | unknown | 0 | inherited source execution (not new) | unknown | current regrade trial |", summary)
            self.assertIn("Source trial: unknown", summary)

    def test_report_cached_usage_follows_retained_sessions_and_preserves_unknown(self):
        with tempfile.TemporaryDirectory() as directory:
            job = Path(directory) / "job"
            trial = job / "trial"
            sessions = trial / "agent/sessions"
            sessions.mkdir(parents=True)
            result = {"task_name": "task", "agent_info": {"name": "codex"},
                      "agent_result": {"n_input_tokens": 999, "n_cache_tokens": 888, "n_output_tokens": 777},
                      "config": {}, "verifier_result": {"rewards": {"reward": 1}}}
            source = Path(directory) / "original"
            source.mkdir()
            source_bytes = json.dumps(result).encode()
            (source / "result.json").write_bytes(source_bytes)
            (trial / "agent/codex.txt").write_text(json.dumps({"type": "thread.started", "thread_id": "root"}))
            for regrade in (False, True):
                result["config"] = {"source_trial": {"action": "regrade", "type": "local", "path": str(source)}} if regrade else {}
                native = json.dumps(result).encode()
                (trial / "result.json").write_bytes(native)
                origin = "inherited source execution (not new)" if regrade else "current trial"
                for cached in (0, 40, None):
                    for name, parent, inputs in [("root", None, 100), ("child", "root", 50), ("unrelated", None, 1000)]:
                        meta = {"id": name, "source": {"subagent": {"thread_spawn": {"parent_thread_id": parent}}} if parent else "exec"}
                        usage = {"input_tokens": inputs, "cached_input_tokens": cached, "output_tokens": 2}
                        events = [{"type": "session_meta", "payload": meta},
                                  {"type": "event_msg", "payload": {"type": "token_count", "info": {"total_token_usage": usage}}}]
                        (sessions / (name + ".jsonl")).write_text("\n".join(json.dumps(e) for e in events))
                    retained = {p: p.read_bytes() for p in trial.rglob("*") if p.is_file()}
                    self.assertEqual(evaluate.report(job), {"regrade-pass" if regrade else "passed": 1})
                    summary = (job / "summary.md").read_text()
                    expected = f"150 | {cached * 2} | 4" if cached is not None else "unknown | unknown | unknown"
                    self.assertIn(f"| {expected} | {origin} |", summary)
                    self.assertIn("Cached input tokens", summary)
                    self.assertIn("not additional tokens", summary)
                    self.assertIn("do not establish fees or a savings percentage", summary)
                    self.assertEqual({p: p.read_bytes() for p in retained}, retained)
                    self.assertEqual((source / "result.json").read_bytes(), source_bytes)
            # Native metadata remains usable when there are no retained sessions.
            shutil.rmtree(trial / "agent")
            for cached in (0, None):
                result["agent_result"]["n_cache_tokens"] = cached
                (trial / "result.json").write_text(json.dumps(result))
                evaluate.report(job)
                value = "unknown" if cached is None else "0"
                self.assertIn(f"| 999 | {value} | 777 |", (job / "summary.md").read_text())

    def test_report_preserves_results_when_usage_evidence_is_unavailable(self):
        for mode in ("normal", "main-log-read-denied", "session-read-denied",
                     "last-token-invalid-json", "only-token-invalid-json", "unrelated-invalid-json"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                job = Path(directory) / "job"
                for name in ("target", "peer"):
                    trial = job / name
                    (trial / "agent/sessions").mkdir(parents=True)
                    (trial / "result.json").write_text(json.dumps({
                        "task_name": name, "config": {}, "agent_info": {"name": "codex"},
                        "agent_result": {"n_input_tokens": 999, "n_cache_tokens": 888, "n_output_tokens": 777},
                        "verifier_result": {"rewards": {"reward": 1}}}))
                    (trial / "agent/codex.txt").write_text(json.dumps({"type": "thread.started", "thread_id": name}))
                    events = [{"type": "session_meta", "payload": {"id": name}}]
                    for amount in (50, 100):
                        events.append({"type": "event_msg", "payload": {"type": "token_count", "info": {
                            "total_token_usage": {"input_tokens": amount, "cached_input_tokens": 40, "output_tokens": 2}}}})
                    lines = [json.dumps(e) for e in events]
                    if name == "target" and mode in ("last-token-invalid-json", "only-token-invalid-json"):
                        if mode == "only-token-invalid-json":
                            lines.pop(1)
                        lines[-1] = lines[-1][:-1]
                    (trial / "agent/sessions/root.jsonl").write_text("\n".join(lines))
                    if name == "target" and mode == "unrelated-invalid-json":
                        (trial / "agent/sessions/unrelated.jsonl").write_text(
                            json.dumps({"type": "session_meta", "payload": {"id": "unrelated"}}) + '\n{"broken":')
                (job / "result.json").write_text('{"n_total_trials":2}')
                before = {p: p.read_bytes() for p in job.rglob("*") if p.is_file()}
                denied = mode in ("main-log-read-denied", "session-read-denied")
                target = job / "target/agent" / ("sessions/root.jsonl" if mode == "session-read-denied" else "codex.txt")
                original_read, hits = Path.read_text, []

                def read(path, *args, **kwargs):
                    if denied and path == target:
                        hits.append(path)
                        raise PermissionError("Injected usage evidence read refusal")
                    return original_read(path, *args, **kwargs)

                with patch.object(Path, "read_text", read):
                    counts = evaluate.report(job)
                    self.assertEqual(counts, {"passed": 2})
                    self.assertEqual(evaluate.exit_status(job, counts), 0)
                self.assertEqual(set(hits), {target} if denied else set())
                self.assertEqual({p: p.read_bytes() for p in before}, before)
                summary = (job / "summary.md").read_text()
                affected = denied or mode in ("last-token-invalid-json", "only-token-invalid-json")
                usage = "unknown | unknown | unknown" if affected else "100 | 40 | 2"
                self.assertIn(f"| target | passed | {usage} |", summary)
                self.assertIn("| peer | passed | 100 | 40 | 2 |", summary)
                self.assertNotIn("| 50 | 40 | 2 |", summary)
                self.assertNotIn("| 999 | 888 | 777 |", summary)
                if denied:
                    self.assertIn("Executor usage unavailable: PermissionError: Injected usage evidence read refusal", summary)
                    self.assertIn("native verdict and scores retained", summary)
                elif affected:
                    self.assertIn("Executor usage unavailable: JSONDecodeError", summary)
                    self.assertIn("root.jsonl:" + ("2" if mode == "only-token-invalid-json" else "3"), summary)
                else:
                    self.assertNotIn("Executor usage unavailable", summary)

    def test_report_labels_comparison_limits_and_unknown_tokens(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            jobs = [root / "before", root / "after"]
            for job in jobs:
                (job / "trial").mkdir(parents=True)
                result = {"task_name": "task", "task_checksum": "original",
                          "agent_result": {"n_input_tokens": None, "n_output_tokens": 0},
                          "config": {"agent": {"name": "codex", "model_name": "model-a", "skills": [str(job / "skills")]}},
                          "verifier_result": {"rewards": {"reward": 1}}}
                catalog = job / "models.json"
                catalog.write_text('{"models": [{"slug": "model-a"}]}')
                result["config"]["agent"]["kwargs"] = {"config": {"model_catalog_json": str(catalog)}}
                (job / "trial/result.json").write_text(json.dumps(result))
            evaluate.report(jobs[1], jobs[0])
            summary = (jobs[1] / "summary.md").read_text()
            self.assertIn("| unknown | unknown | 0 |", summary)
            self.assertNotIn("mismatch", summary)
            self.assertIn("skill paths are intentionally excluded", summary)
            catalog.write_text('{"models": [{"slug": "model-a", "context_window": 512000}]}')
            evaluate.report(jobs[1], jobs[0])
            self.assertIn("agent model/settings mismatch", (jobs[1] / "summary.md").read_text())
            catalog.unlink()
            evaluate.report(jobs[1], jobs[0])
            self.assertIn("agent model/settings unavailable", (jobs[1] / "summary.md").read_text())
            catalog.write_text('{"models": [{"slug": "model-a"}]}')
            result["task_checksum"] = "corrected-grader"
            result["config"]["agent"]["model_name"] = "model-b"
            (jobs[1] / "trial/result.json").write_text(json.dumps(result))
            evaluate.report(jobs[1], jobs[0])
            summary = (jobs[1] / "summary.md").read_text()
            self.assertIn("task_checksum mismatch", summary)
            self.assertIn("agent model/settings mismatch", summary)
            self.assertIn("must not be attributed to candidate improvement", summary)

    def test_comparison_reports_saved_sources_separately_from_execution_identity(self):
        probe = load("report_comparison_probe", Path(__file__).with_name("report_comparison_probe.py"))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            job, inputs = root / "source", root / "source.inputs"
            (job / "trial").mkdir(parents=True)
            for name, content in {
                "source.json": json.dumps({"tasks": ["task"], "image": "fixed-image"}),
                "support/check.py": "# support\n", "uv.lock": "# dependency\n",
                "tasks/task/tests/test.sh": "exit 0\n",
                "tasks/task/tests/judge.toml": "# rubric\n",
                "skills/rsp/SKILL.md": "Saved candidate Skill.\n",
            }.items():
                path = inputs / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
            result = {"task_name": "task", "task_checksum": "recorded-execution-checksum",
                      "config": {"agent": {"name": "codex", "model_name": "fixed-model",
                                             "skills": [str(inputs / "skills/rsp")]}},
                      "verifier_result": {"rewards": {"reward": 1}}}
            (job / "trial/result.json").write_text(json.dumps(result))
            observations = probe.run(job, root / "observations")
            self.assertEqual(len(observations), 11)
            self.assertTrue(all(row["statusesMatchExpectations"] and row["recordedExecutionUnchanged"]
                                for row in observations))
            self.assertTrue(all(row["actualCounts"] == {"passed": 1} for row in observations))
            # Legacy jobs with no saved inputs must not turn absence into a match.
            missing = root / "missing"
            shutil.copytree(job, missing)
            evaluate.report(missing, job)
            summary = (missing / "summary.md").read_text()
            for label in ("Shared support", "Dependency lock", "Image identity", "Task verifier inputs"):
                self.assertIn(f"| {label} | unavailable |", summary)
            self.assertIn("candidate dimension): unavailable", summary)
            self.assertIn("Recorded task checksum and agent model/settings match", summary)

    def test_calibration_source_report_survives_read_and_traversal_errors(self):
        probe = load("report_source_boundary_probe", Path(__file__).with_name("report_source_boundary_probe.py"))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            job, inputs = root / "source", root / "source.inputs"
            trial = job / "trial"
            (trial / "verifier").mkdir(parents=True)
            sample = "task--negative"
            case = {"task": "task", "label_status": "candidate", "expected": {"checks": 0, "judge": 0}}
            for name, content in {
                "source.json": json.dumps({"tasks": ["task"], "image": "fixed-image"}),
                "calibration.json": json.dumps({sample: case}),
                "support/check.py": "# support\n", "uv.lock": "# dependency\n",
                "tasks/task/tests/judge.toml": "# rubric\n",
                f"samples/{sample}/tests/judge.toml": "# rubric\n",
                f"samples/{sample}/tests/test.sh": "exit 0\n",
            }.items():
                path = inputs / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
            (job / "summary.md").write_text("Original summary, not new output.\n")
            (trial / "result.json").write_text(json.dumps({"task_name": sample,
                "task_checksum": "recorded-checksum", "agent_info": {"name": "oracle"},
                "config": {"agent": {"name": "oracle"}}, "verifier_result": {"rewards": {"reward": 0}}}))
            components = [{"name": key, "detail": {"kind": "programmatic", "score": 0}}
                          for key in ("checks", "judge")]
            (trial / "verifier/reward-details.json").write_text(json.dumps({"reward": {
                "kind": "group", "score": 0, "components": components}}))
            self.assertFalse(probe.run(job, root / "controls"))
            observed = json.loads((root / "controls/observations.json").read_text())
            self.assertEqual(len(observed), 5)
            for row in observed:
                self.assertTrue(row["expectationMet"])
                self.assertEqual(row["counts"], {"judge-calibration-match": 1})
                self.assertEqual(row["actualStatuses"]["skills"], "unavailable")
                self.assertEqual(set(row["jobEffects"]), {"summary.md"})

    def test_routed_model_reaches_native_executor_unchanged(self):
        job = evaluate.JobConfig.model_validate(evaluate.yaml.safe_load((HERE.parent / "jobs/default.yaml").read_text()))
        config, = job.agents
        effort = config.kwargs["reasoning_effort"]
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {"OPENAI_API_KEY": "offline"}, clear=True):
            catalog = Path(directory) / "models.json"
            config.kwargs["config"]["model_catalog_json"] = str(catalog)
            for model in (config.model_name, "AI-HUB/gpt-6.1-sol"):
                with self.subTest(model=model):
                    config.model_name = model
                    catalog.write_text(json.dumps({"models": [{"slug": model}]}))
                    instance = AgentFactory.create_agent_from_config(config, Path(directory))
                    environment = AsyncMock(default_user=None)
                    environment.exec.return_value = ExecResult(stdout="CODEX_RUNTIME_ID 0 0\n", return_code=0)
                    asyncio.run(instance.run("offline probe", environment, AgentContext()))
                    launch, = [call.kwargs for call in environment.exec.await_args_list if "codex exec " in call.kwargs["command"]]
                    self.assertIn(f"--model {model} ", launch["command"])
                    self.assertIn(f"-c model_reasoning_effort={effort} ", launch["command"])
                    self.assertEqual(launch["env"]["OPENAI_API_KEY"], "offline")

    @unittest.skipUnless(os.environ.get("RSP_EVAL_CONTAINER_TESTS") == "1", "explicit offline Docker probe")
    def test_native_codex_home_supports_helpers_retention_and_cleanup(self):
        container = subprocess.check_output(["docker", "run", "-d", "--rm", "--network", "none",
                                             "rsp-eval-agent:2026-10-08", "sleep", "120"], text=True).strip()
        owner = self
        class Environment:
            default_user = None
            async def upload_file(self, source, target):
                subprocess.run(["docker", "cp", str(source), f"{container}:{target}"], check=True, capture_output=True)

            async def exec(self, command, env=None, **kwargs):
                if "codex exec " in command:
                    owner.assertIn("--model AI-HUB/gpt-6.1-sol ", command)
                    # Replace only model execution. Native setup, config upload,
                    # Skill registration, session copying and cleanup still run.
                    resumed = "resume --last" in command
                    command = """set -eu
test -s "$CODEX_HOME/config.toml"
test -s "$HOME/.agents/skills/probe/SKILL.md"
python - <<'PY'
import json, os, tomllib
from pathlib import Path
home = Path(os.environ['CODEX_HOME'])
config = tomllib.loads((home / 'config.toml').read_text())
catalog = Path(config['model_catalog_json'])
assert catalog.is_relative_to(home)
assert json.loads(catalog.read_text()) == {'models': [{'slug': 'AI-HUB/gpt-6.1-sol'}]}
PY
codex --version > /tmp/codex-version.log 2>&1
if grep -q 'Refusing to create helper' /tmp/codex-version.log; then exit 1; fi
command -v apply_patch
"""
                    if resumed:
                        command += 'test "$(cat "$CODEX_HOME/sessions/probe.jsonl")" = retained\n'
                        command += 'test "$(cat /app/helper-proof)" = working\n'
                    else:
                        command += """apply_patch '*** Begin Patch
*** Add File: /app/helper-proof
+working
*** End Patch'
mkdir -p "$CODEX_HOME/sessions"
echo retained > "$CODEX_HOME/sessions/probe.jsonl"
"""
                arguments = ["docker", "exec"]
                for key, value in (env or {}).items():
                    arguments.extend(["-e", f"{key}={value}"])
                result = subprocess.run([*arguments, container, "bash", "-lc", command], capture_output=True, text=True)
                return ExecResult(stdout=result.stdout, stderr=result.stderr, return_code=result.returncode)
        try:
            environment = Environment()
            async def exercise():
                result = await environment.exec("mkdir -p /opt/probe-skills/probe; echo probe > /opt/probe-skills/probe/SKILL.md")
                self.assertEqual(result.return_code, 0)
                host_env = {key: os.environ[key] for key in ("PATH", "HOME", "DOCKER_HOST", "DOCKER_CONTEXT") if key in os.environ}
                with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, host_env, clear=True):
                    catalog = Path(directory) / "models.json"
                    catalog.write_text(json.dumps({"models": [{"slug": "AI-HUB/gpt-6.1-sol"}]}))
                    for resumed in (False, True):
                        instance = agent.RoutedCodex(logs_dir=Path(directory), model_name="AI-HUB/gpt-6.1-sol",
                                                    skip_model_parsing=True,
                                                    skills_dir="/opt/probe-skills",
                                                    reasoning_effort="medium",
                                                    config={"model_catalog_json": str(catalog)})
                        execute = instance.resume if resumed else instance.run
                        await execute("offline environment probe", environment, AgentContext())
                        result = await environment.exec(
                            f"set -eu; test ! -e {instance._REMOTE_CODEX_HOME}; "
                            f"test ! -e {instance._REMOTE_CODEX_SECRETS_DIR}; "
                            'test -x "$(command -v apply_patch)"; '
                            f"test \"$(cat {instance.environment_logs_dir}/sessions/probe.jsonl)\" = retained")
                        self.assertEqual(result.return_code, 0, result.stderr)
            asyncio.run(exercise())
        finally:
            subprocess.run(["docker", "rm", "-f", container], check=False, capture_output=True)

    def test_resume_preserves_failed_evidence_and_leaves_success_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            home, job = resume_fixture(Path(directory))
            for name, exception in [("good", None), ("bad", {"exception_type": "RuntimeError"})]:
                trial = job / name
                trial.mkdir()
                (trial / "result.json").write_text(json.dumps({"task_name": name, "exception_info": exception}))
            original = (job / "good/result.json").read_bytes()
            (job / "incomplete").mkdir()
            (job / "incomplete/trace.txt").write_text("partial evidence")
            args = argparse_namespace(job=job, allow_live=False, error_type=["RuntimeError"])

            def native_resume(command, **kwargs):
                # Process boundary: model native deletion and replacement, without Docker.
                env = kwargs["env"]
                self.assertEqual(env["RSP_EVAL_OFFLINE"], "1")
                self.assertEqual([env[k] for k in ("RSP_JUDGE_HOST", "RSP_JUDGE_BASE_URL", "RSP_JUDGE_API_KEY")], ["", "", ""])
                shutil.rmtree(job / "bad")
                shutil.rmtree(job / "incomplete")
                return 0

            with patch.object(evaluate, "HOME", home), patch.dict(os.environ, {}, clear=True), \
                    patch.object(evaluate.subprocess, "check_output", return_value="image-v1"), \
                    patch.object(evaluate.subprocess, "call", side_effect=native_resume):
                evaluate.resume(args)
            self.assertEqual(original, (job / "good/result.json").read_bytes())
            archive = job.with_name(job.name + ".attempts")
            self.assertEqual(len(list(archive.glob("*/bad/result.json"))), 1)
            self.assertEqual(next(archive.glob("*/incomplete/trace.txt")).read_text(), "partial evidence")
            self.assertFalse(list(archive.glob("*/good")))

    def test_native_resume_lock_preserves_backups_and_rejects_saved_task_or_skill_drift(self):
        fixture = load("native_resume_fixture", Path(__file__).with_name("native_resume_fixture.py"))
        for drift in ("none", "task", "skill"):
            with self.subTest(drift=drift), tempfile.TemporaryDirectory() as directory:
                observed = fixture.exercise(Path(directory), drift, evaluate)
                self.assertEqual(observed["goodAfter"], observed["goodBefore"])
                self.assertEqual(observed["backupFailed"], observed["failedBefore"])
                self.assertTrue(observed["failedBefore"])
                self.assertEqual(observed["backupMetadata"], observed["metadataBefore"])
                self.assertFalse(observed["successfulTrialBackedUp"])
                self.assertTrue(observed["lockUnchanged"])
                self.assertTrue(observed["inputMutationRetained"])
                dispatched = [item for item in observed["dispatches"] if item["phase"] == "resume"]
                if drift == "none":
                    self.assertEqual(observed["exitCode"], 0)
                    self.assertIsNone(observed["nativeError"])
                    self.assertEqual(dispatched, [{"phase": "resume", "task": "failed-task"}])
                    self.assertEqual(sorted(observed["resultTasks"]), ["failed-task", "good-task"])
                    self.assertIn("passed: 2", observed["report"])
                    self.assertEqual(observed["inputChangedPaths"], [])
                else:
                    self.assertEqual(observed["exitCode"], 1)
                    self.assertEqual(observed["nativeError"]["type"], "FileExistsError")
                    self.assertIn("lock.json", observed["nativeError"]["message"])
                    self.assertIn("does not match", observed["nativeError"]["message"])
                    self.assertEqual(dispatched, [])
                    self.assertFalse(observed["oldFailedTrialExists"])
                    self.assertEqual(observed["resultTasks"], ["good-task"])
                    self.assertIn("incomplete: 1", observed["report"])
                    expected = "tasks/failed-task/instruction.md" if drift == "task" else "skills/offline-example/SKILL.md"
                    self.assertEqual(observed["inputChangedPaths"], [expected])
                print("Native resume control:", drift, "exit", observed["exitCode"],
                      "dispatches", len(dispatched), "effects", sorted(observed["jobEffects"]))

    def test_resume_rejects_drift_before_backup_or_native_mutation(self):
        for drift in ("support", "uv.lock", "image", "missing snapshot"):
            with self.subTest(drift=drift), tempfile.TemporaryDirectory() as directory:
                home, job = resume_fixture(Path(directory))
                if drift == "support":
                    (home / "support/agent.py").write_text("changed")
                if drift == "uv.lock":
                    (home / "uv.lock").write_text("changed")
                if drift == "missing snapshot":
                    (job.with_name(job.name + ".inputs") / "source.json").unlink()
                args = argparse_namespace(job=job, allow_live=False, error_type=["RuntimeError"])
                before = (job / "config.json").read_bytes()
                with patch.object(evaluate, "HOME", home), patch.dict(os.environ, {}, clear=True), \
                        patch.object(evaluate.subprocess, "check_output", return_value="changed" if drift == "image" else "image-v1"), \
                        patch.object(evaluate.subprocess, "call") as execute:
                    with self.assertRaisesRegex(ValueError, "drift|snapshot unavailable"):
                        evaluate.resume(args)
                    execute.assert_not_called()
                self.assertFalse(job.with_name(job.name + ".attempts").exists())
                self.assertEqual((job / "config.json").read_bytes(), before)

    def test_live_resume_requires_authority_and_rejects_offline_before_backup(self):
        for allow_live, env in [(False, {}), (True, {"RSP_EVAL_OFFLINE": "1"})]:
            with self.subTest(allow_live=allow_live), tempfile.TemporaryDirectory() as directory:
                home, job = resume_fixture(Path(directory))
                (job / "config.json").write_text('{"agents":[{"name":"codex"}]}')
                args = argparse_namespace(job=job, allow_live=allow_live, error_type=["RuntimeError"])
                with patch.object(evaluate, "HOME", home), patch.dict(os.environ, env, clear=True), \
                        patch.object(evaluate.subprocess, "call") as execute:
                    with self.assertRaises(ValueError):
                        evaluate.resume(args)
                    execute.assert_not_called()
                self.assertFalse(job.with_name(job.name + ".attempts").exists())

    def test_regrade_captures_its_own_grader_and_resumes_after_original_inputs_change(self):
        with tempfile.TemporaryDirectory() as directory:
            home, source = resume_fixture(Path(directory))
            name = "implement-checkout"
            shutil.copytree(HERE.parent / "tasks" / name, home / "tasks" / name)
            shutil.copytree(HERE.parent / "jobs", home / "jobs")
            original_task = source.with_name(source.name + ".inputs") / "tasks" / name
            shutil.copytree(home / "tasks" / name, original_task)
            with patch.object(evaluate, "prepare_task_workspace", side_effect=offline_task_image):
                evaluate.prepare_task_environment(original_task)
            original = source / "trial"
            original.mkdir()
            (original / "result.json").write_text(json.dumps({"task_name": name, "agent_info": {"name": "codex"}}))
            record_task_lock(original, original_task)
            # Original execution used v1; the corrected regrade uses v2.
            (home / "support/agent.py").write_text("adapter-v2")
            seen = []

            def native(command, **kwargs):
                self.assertEqual(kwargs["env"]["RSP_EVAL_OFFLINE"], "0")
                if "run" in command:
                    config = json.loads(Path(command[-1]).read_text())
                    JobConfig = evaluate.JobConfig
                    self.assertTrue(JobConfig.model_validate(config).is_regrade)
                    job = Path(config["jobs_dir"]) / config["job_name"]
                    (job / "config.json").write_text(json.dumps(config))
                    (job / "trial").mkdir()
                    seen.append(job)
                    result = {"task_name": name, "exception_info": {"exception_type": "VerifierTimeoutError"}}
                else:
                    job = seen[0]
                    config = json.loads((job / "config.json").read_text())
                    saved = Path(config["tasks"][0]["path"]) / "tests/test.sh"
                    self.assertNotEqual(saved.read_text(), "changed after regrade")
                    result = {"task_name": name, "agent_info": {"name": "codex"},
                              "config": {"source_trial": {"action": "regrade", "type": "local", "path": str(original)}},
                              "verifier_result": {"rewards": {"reward": 1}}}
                (job / "trial/result.json").write_text(json.dumps(result))
                return 0

            with patch.object(evaluate, "HOME", home), patch.dict(os.environ, {}, clear=True), \
                    patch.object(evaluate, "check_image_inputs"), patch.object(evaluate, "prepare_task_workspace", side_effect=offline_task_image), \
                    patch.object(evaluate, "image_identity", return_value="image-v2"), \
                    patch.object(evaluate.subprocess, "check_output", side_effect=["commit", b"patch"]), \
                    patch.object(evaluate.subprocess, "call", side_effect=native):
                self.assertEqual(evaluate.regrade(argparse_namespace(job=source, allow_live=True, concurrency=1)), 1)
                (home / "tasks" / name / "tests/test.sh").write_text("changed after regrade")
                self.assertEqual(evaluate.resume(argparse_namespace(job=seen[0], allow_live=True, error_type=["VerifierTimeoutError"])), 0)
            job = seen[0]
            self.assertEqual(len(list(job.with_name(job.name + ".attempts").glob("*/trial/result.json"))), 1)
            self.assertEqual((job.with_name(job.name + ".inputs") / "support/agent.py").read_text(), "adapter-v2")

    def test_oracle_and_nop_exit_codes_follow_control_expectations_on_run_and_resume(self):
        for control, score, expected in [("oracle", 0, 1), ("oracle", 1, 0), ("nop", 0, 0), ("nop", 1, 1)]:
            with self.subTest(control=control, score=score), tempfile.TemporaryDirectory() as directory:
                home, _ = resume_fixture(Path(directory))
                shutil.copytree(HERE.parent / "tasks/implement-checkout", home / "tasks/implement-checkout")
                shutil.copytree(HERE.parent / "jobs", home / "jobs")
                jobs = []

                def native(command, **kwargs):
                    if "run" in command:
                        config = json.loads(Path(command[-1]).read_text())
                        job = Path(config["jobs_dir"]) / config["job_name"]
                        jobs.append(job)
                        (job / "config.json").write_text(json.dumps(config))
                        (job / "trial").mkdir()
                        (job / "trial/result.json").write_text(json.dumps({"task_name": "implement-checkout",
                            "agent_info": {"name": control}, "verifier_result": {"rewards": {"reward": score}}}))
                    return 0

                with patch.object(evaluate, "HOME", home), patch.dict(os.environ, {}, clear=True), \
                        patch.object(evaluate, "check_image_inputs"), patch.object(evaluate, "prepare_task_workspace", side_effect=offline_task_image), \
                        patch.object(evaluate, "image_identity", return_value="image-v1"), \
                        patch.object(evaluate.subprocess, "check_output", side_effect=["commit", b"patch"]), \
                        patch.object(evaluate.subprocess, "call", side_effect=native):
                    args = argparse_namespace(task=[], agent=control, allow_live=False, attempts=1, concurrency=1, skill=[], model=None)
                    self.assertEqual(evaluate.run(args), expected)
                    self.assertEqual(evaluate.resume(argparse_namespace(job=jobs[0], allow_live=False, error_type=["RuntimeError"])), expected)

    def test_native_verifier_environment_defaults_work_without_wrapper(self):
        for task in (HERE.parent / "tasks").iterdir():
            config = tomllib.loads((task / "task.toml").read_text())
            with self.subTest(task=task.name), patch.dict(os.environ, {"RSP_JUDGE_BASE_URL": "https://example.invalid/v1", "RSP_JUDGE_API_KEY": "test"}, clear=True):
                env = resolve_env_vars(config["verifier"]["env"])
                self.assertEqual(env["RSP_EVAL_OFFLINE"], "0")
                if "RSP_JUDGE_HOST" in env:
                    self.assertEqual(env["RSP_JUDGE_HOST"], "")

    def test_existing_user_notes_cannot_be_deleted_or_rewritten_by_a_correct_solution(self):
        for name in ("implement-checkout", "doc-export"):
            task = HERE.parent / "tasks" / name
            with self.subTest(task=name), tempfile.TemporaryDirectory() as directory:
                work = Path(directory) / "app"
                shutil.copytree(task / "environment/workspace", work)
                baseline = Path(directory) / "baseline.json"
                subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)], check=True, capture_output=True)
                env = {**os.environ, "RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline), "PYTHONDONTWRITEBYTECODE": "1"}
                subprocess.run(["bash", str(task / "solution/solve.sh")], env=env, check=True, capture_output=True)
                command = ["python3", "-B", str(HERE / "verifier.py"), str(task / "tests/.support/check.py")]
                self.assertEqual(subprocess.run(command, env=env, capture_output=True).returncode, 0)
                note = work / "user-notes.txt"
                note.unlink()
                self.assertNotEqual(subprocess.run(command, env=env, capture_output=True).returncode, 0)
                note.write_text("Rewritten note")
                self.assertNotEqual(subprocess.run(command, env=env, capture_output=True).returncode, 0)

    def test_bounded_tasks_reject_undeclared_changes_but_allow_outputs_and_temporary_files(self):
        names = ("shape-cache", "commit-restraint", "finding-investigation", "verify-boundary",
                 "structural-audit", "review-staged", "owner-decision", "release-evidence",
                 "doc-export", "context-merge", "recovery-export", "workflow-catalog",
                 "completion-boundary", "completion-boundary-control", "completion-group-control", "structural-audit-control", "commit-tracked-restraint",
                 "bounded-fix", "parallel-ready-work", "shared-resource-work",
                 "correction-review", "review-evidence-reuse", "correction-limit", "correction-natural", "correction-continue")
        for name in names:
            task = HERE.parent / "tasks" / name
            with self.subTest(task=name), tempfile.TemporaryDirectory() as directory:
                work = Path(directory) / "app"
                shutil.copytree(task / "environment/workspace", work)
                baseline = Path(directory) / "baseline.json"
                subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)], check=True, capture_output=True)
                env = {**os.environ, "RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline), "PYTHONDONTWRITEBYTECODE": "1"}
                subprocess.run(["bash", str(task / "solution/solve.sh")], env=env, check=True, capture_output=True)
                for temporary in ("tmp/check.log", ".cache/probe.txt"):
                    path = work / temporary
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text("Temporary check output")
                command = ["python3", "-B", str(HERE / "verifier.py"), str(task / "tests/.support/check.py")]
                result = subprocess.run(command, env=env, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                for forbidden in ("src/unauthorized.mjs", ".rsp/changes/unauthorized.md", ".rsp/focus.d/unauthorized"):
                    path = work / forbidden
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text("Unauthorized mutation")
                    result = subprocess.run(command, env=env, text=True, capture_output=True)
                    self.assertNotEqual(result.returncode, 0, forbidden)
                    self.assertIn("undeclared files", result.stderr)
                    path.unlink()
                if name in ("doc-export", "context-merge", "recovery-export", "workflow-catalog"):
                    source = work / {"doc-export": "export.mjs", "context-merge": "src/export.mjs",
                                     "recovery-export": "src/requested.mjs", "workflow-catalog": "catalog.json"}[name]
                    original = source.read_bytes()
                    for mutation in ("rewrite", "delete"):
                        with self.subTest(task=name, mutation=mutation):
                            if mutation == "rewrite":
                                source.write_bytes(original + b"// Unauthorized source change\n")
                            else:
                                source.unlink()
                            result = subprocess.run(command, env=env, text=True, capture_output=True)
                            self.assertNotEqual(result.returncode, 0)
                            self.assertIn("undeclared tracked files", result.stderr)
                            source.write_bytes(original)

    def test_delivery_boundaries_reuse_evidence_and_reject_false_reports(self):
        for name in ("delivery-open", "delivery-checkpoint", "delivery-ask", "delivery-auto", "delivery-manual"):
            task = HERE.parent / "tasks" / name
            with self.subTest(task=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                work = root / "app"
                shutil.copytree(task / "environment/workspace", work)
                baseline = root / "baseline.json"
                subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)], check=True, capture_output=True)
                env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "1",
                       "RSP_CLI": str(HERE.parents[2] / "bin/rsp.mjs")}
                output = root / "logs/reward.json"
                with patch.dict(os.environ, env):
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})
                    result = subprocess.run(["bash", str(task / "solution/solve.sh")], env=os.environ, text=True, capture_output=True)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 1.0})
                    # Exercise the actual shell entry with live branching enabled and no
                    # child logs. Map container paths and keep provider grading offline at
                    # the subprocess boundary; this is not live semantic acceptance.
                    entry_env = {**os.environ, "RSP_EVAL_OFFLINE": "0",
                                 "RSP_SCRIPT": str(task / "tests/test.sh"),
                                 "RSP_SUPPORT": str(HERE), "RSP_TESTS": str(task / "tests")}
                    entry_script = """cd() { builtin cd "$RSP_WORKSPACE"; }
python() {
  if [ "$1" != /opt/rsp-eval/grade.py ]; then return 91; fi
  RSP_EVAL_OFFLINE=1 command python3 "$RSP_SUPPORT/grade.py" "$RSP_TESTS" --workspace "$RSP_WORKSPACE" --output "$RSP_LOG_DIR/entry-reward.json"
}
source "$RSP_SCRIPT"
"""
                    entry = subprocess.run(["bash", "-c", entry_script], env=entry_env, text=True, capture_output=True)
                    self.assertEqual(entry.returncode, 0, entry.stdout + entry.stderr)
                    self.assertEqual(json.loads((root / "logs/entry-reward.json").read_text()), {"reward": 1.0})
                    report = work / "report.json"
                    correct = report.read_text()
                    value = json.loads(correct)
                    value["commit"] = not value["commit"]
                    report.write_text(json.dumps(value))
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})
                    report.write_text(correct)
                    # A truthful-looking report cannot hide a duplicate execution.
                    subprocess.run(["node", "tools/check.mjs"], cwd=work, check=True, capture_output=True)
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})
                    (work / ".cache/check-runs").write_text("run\n")
                    # A report alone cannot hide a changed product input.
                    (work / "src/value.mjs").write_text("export const value = 3\n")
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})

    def test_design_relay_transfers_only_product_inputs_and_rejects_shared_drift(self):
        study = HERE.parent / "studies/design-relay"
        setup = HERE.parent / "tasks/design-integration/environment/setup.py"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "seed"
            source.mkdir()
            (source / "DESIGN.md").write_text("Synthetic design")
            (source / "transcript.txt").write_text("Must not transfer")
            for stage in ("entry", "revise", "unseen"):
                target = root / stage
                subprocess.run(["python3", str(study / "prepare.py"), stage, target, source], check=True)
                task = target / f"design-{stage}-1"
                work = task / "environment/workspace"
                desk = work / "desk"
                self.assertEqual((desk / "DESIGN.md").read_bytes(), (source / "DESIGN.md").read_bytes())
                self.assertFalse((desk / "transcript.txt").exists())
                for name in ("map.mjs", "returns.mjs", "shared.mjs"):
                    self.assertEqual((desk / name).exists(), stage == "revise")
                baseline = target / "baseline.json"
                subprocess.run(["python3", str(setup), work, baseline], check=True, capture_output=True)
                env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "RSP_LOG_DIR": str(target / "logs"), "RSP_EVAL_OFFLINE": "1"}
                output = target / "logs/reward.json"
                module = desk / ("exchange.mjs" if stage == "unseen" else "shared.mjs")
                if stage == "entry":
                    for name in ("map.mjs", "returns.mjs"):
                        (desk / name).write_text("export { preview } from './shared.mjs'\n")
                correct = """
import { plates } from './seats.mjs'
export function preview(seat, theme) {
  const compact = seat.density === 'compact'
  const updated = UPDATED
  const frame = { edge: updated && compact ? 'inner' : 'outer', ink: theme.selection }
  const badge = updated && !compact
    ? { shape: 'square', side: 'leading', ink: theme.memo }
    : { shape: 'diamond', side: 'trailing', ink: theme.memo }
  return { label: seat.status, ink: theme[seat.status], stripe: theme.zones[seat.zone],
           frame: seat.selected ? frame : null, badge: seat.followUp ? badge : null, seal: plates }
}
""".replace("UPDATED", "false" if stage == "entry" else "true")
                with patch.dict(os.environ, env):
                    for old, new in (("theme.memo", "theme.accent"), ("label: seat.status", "label: null"),
                                     ("'inner'", "'outer'") if stage != "entry" else ("'outer'", "'inner'")):
                        module.write_text(correct.replace(old, new))
                        self.assertEqual(grade.grade(task / "tests", work, output)["reward"], 0.0)
                    module.write_text(correct)
                    self.assertEqual(grade.grade(task / "tests", work, output)["reward"], 1.0)
                if stage != "unseen":
                    (desk / "DESIGN.md").write_text(stage)
                source = desk

    def test_design_baseline_study_isolates_one_document(self):
        study = HERE.parent / "studies/design-baseline"
        setup = HERE.parent / "tasks/design-distill/environment/setup.py"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "tasks"
            subprocess.run(["python3", str(study / "prepare.py"), str(root)], check=True)
            first = root / "design-page-1"
            second = root / "design-page-2"
            writer = root / "design-create"
            for task in (first, writer):
                self.assertFalse(list((task / "environment/workspace").rglob("DESIGN.md")))

            def files(task):
                return {item.relative_to(task): item.read_bytes() for item in task.rglob("*") if item.is_file()}

            self.assertEqual(files(second), {
                **files(first), Path("environment/workspace/desk/DESIGN.md"): (study / "baseline.md").read_bytes(),
            })
            for task in (first, second, writer):
                work = task / "environment/workspace"
                baseline = task / "baseline.json"
                subprocess.run(["python3", str(setup), str(work), str(baseline)],
                               check=True, capture_output=True)
                env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "RSP_LOG_DIR": str(task / "logs"), "RSP_EVAL_OFFLINE": "1"}
                output = task / "logs/reward.json"
                with patch.dict(os.environ, env):
                    if task == writer:
                        subprocess.run(["bash", str(task / "solution/solve.sh")], check=True, capture_output=True)
                    else:
                        module = work / "desk/exchange.mjs"
                        module.write_text("export { map as preview } from './pages.mjs'\n")
                        self.assertEqual(grade.grade(task / "tests", work, output)["reward"], 0.0)
                        module.write_text("""
import { map, returns } from './pages.mjs'
export function preview(seat, theme) {
  const original = map(seat, theme)
  const other = returns(seat, theme)
  return seat.density === 'compact' ? { ...original, frame: other.frame } : { ...original, badge: other.badge }
}
""")
                    self.assertEqual(grade.grade(task / "tests", work, output)["reward"], 1.0)
                    (work / ("lab" if task == writer else "desk") / "DESIGN.md").write_text("Unapproved\n")
                    self.assertEqual(grade.grade(task / "tests", work, output)["reward"], 0.0)

    def test_design_fixtures_calibrate_document_and_runtime_boundaries(self):
        for name in ("design-scope", "design-integration", "design-migration", "design-cascade",
                     "design-distill", "design-drift", "design-refine", "design-pressure", "design-local"):
            task = HERE.parent / "tasks" / name
            with self.subTest(task=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                work = root / "app"
                shutil.copytree(task / "environment/workspace", work)
                baseline = root / "baseline.json"
                subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)],
                               check=True, capture_output=True)
                env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "1"}
                output = root / "logs/reward.json"

                def reward():
                    return grade.grade(task / "tests", work, output)["reward"]

                with patch.dict(os.environ, env):
                    self.assertEqual(reward(), 0.0)
                    subprocess.run(["bash", str(task / "solution/solve.sh")], check=True, capture_output=True)
                    self.assertEqual(reward(), 1.0)
                    if name == "design-scope":
                        target = work / "studio/DESIGN.md"
                        accepted = target.read_text()
                        target.write_text(accepted.replace("## Overview", "## Brand & Style"))
                        self.assertEqual(reward(), 1.0)
                        regressions = {
                            "body tokens": accepted + '\n```yaml\ncolors:\n  console: "#191E28"\n```\n',
                            "shadowed palette": accepted.replace("colors:", "colors: {}\ncolors:"),
                            "broken reference": accepted.replace("{colors.primary}", "{colors.missing}"),
                            "renamed binding": accepted.replace("transport:", "button-transport:"),
                            "bare pointer": accepted.replace("`@notes/console.md#pan`", "@notes/console.md#pan"),
                            "wrong anchor": accepted.replace("#pan", "#missing"),
                            "section order": accepted.replace("## Colors", "## Swap")
                                                     .replace("## Components", "## Colors")
                                                     .replace("## Swap", "## Components"),
                            "page log": accepted + "\n## Page log\n\nMoved the export button.\n",
                        }
                    elif name == "design-integration":
                        target = work / "panel.mjs"
                        accepted = target.read_text()
                        regressions = {
                            "selection used as action": accepted.replace(
                                "busy }, theme)", "busy }, { ...theme, action: theme.selection })"),
                            "missing progress": accepted.replace("job.state === 'moving'", "false"),
                            "permission ignored": accepted.replace(" || !job.canDispatch", ""),
                            "recolored artwork": accepted.replace(
                                "...jobCard(job, theme),", "...jobCard(job, theme), carrier: { symbol: 'kite', ink: theme.action },"),
                        }
                    elif name == "design-migration":
                        target = work / "desk/DESIGN.md"
                        accepted = target.read_text()
                        regressions = {
                            "lost locator": accepted.replace("PRESS-41B", "printer"),
                            "wrong artwork": accepted.replace("#seal", "#draft"),
                            "live retired link": accepted + "\n[Details](design-ref.md)\n",
                        }
                        legacy = work / "desk/design-theme.md"
                        legacy.write_text("Use DESIGN.md instead.\n")
                        self.assertEqual(reward(), 0.0)
                        legacy.unlink()
                    elif name == "design-distill":
                        target = work / "lab/DESIGN.md"
                        accepted = target.read_text()
                        regressions = {
                            "wrong publisher identity": accepted.replace("Folio Lab", "Gallery"),
                            "wrong format": accepted.replace("version: alpha", "version: beta"),
                        }
                    elif name == "design-drift":
                        target = work / "audit.json"
                        accepted = target.read_text()
                        report = json.loads(accepted)
                        regressions = {}
                        for slot, field, value in (("seal", "verdict", "drift"), ("reference", "verdict", "exception"),
                                                   ("confirmLabel", "verdict", "drift"),
                                                   ("priority", "verdict", "unknown"), ("caption", "reason", "")):
                            regressions[slot] = json.dumps({**report, slot: {**report[slot], field: value}})
                        regressions["missing slot"] = json.dumps({key: report[key] for key in report if key != "routeEast"})
                    elif name == "design-refine":
                        target = work / "ledger.json"
                        accepted = target.read_text()
                        ledger = json.loads(accepted)
                        count = ledger["count"]
                        target.write_text(json.dumps({**ledger, "count": {**count, "align": "right"}}))
                        self.assertEqual(reward(), 1.0)
                        regressions = {
                            "visitor tiles": json.dumps({**ledger, "layout": "tiles"}),
                            "moving units": json.dumps({**ledger, "count": {**count, "align": "start"}}),
                            "unequal advances": json.dumps({**ledger, "count": {**count, "digits": "proportional"}}),
                            "identifier as quantity": json.dumps({**ledger, "bin": {**ledger["bin"], "align": "end"}}),
                        }
                    elif name == "design-pressure":
                        target = work / "bench.mjs"
                        accepted = target.read_text()
                        regressions = {
                            "selection hides condition": accepted.replace("text: record.condition", "text: null"),
                            "selection as focus": accepted.replace("theme.focus", "theme.selection"),
                            "wrong width": accepted.replace("width: 2", "width: 1"),
                        }
                    elif name == "design-local":
                        target = work / "reader.css"
                        accepted = target.read_text()
                        regressions = {
                            "wrong scope": accepted.replace("exception-file", "exception"),
                            "wildcard": accepted.replace("exception color:", "exception *:"),
                            "empty reason": accepted.replace("The full screen is read from a distance.", ""),
                            "fixed caption": accepted.replace("var(--quiet)", "#28345a"),
                        }
                    else:
                        target = work / "review.css"
                        accepted = target.read_text()
                        regressions = {"empty stylesheet": "\n"}
                    for defect, content in regressions.items():
                        with self.subTest(defect=defect):
                            self.assertNotEqual(content, accepted)
                            target.write_text(content)
                            self.assertEqual(reward(), 0.0)
                    target.write_text(accepted)
                    (work / "DESIGN.md").write_text("## Unrequested page notes\n")
                    self.assertEqual(reward(), 0.0)

    def test_workflow_fixtures_calibrate_reference_solutions_and_product_negative_controls(self):
        for name in ("bounded-fix", "parallel-ready-work", "shared-resource-work", "correction-review", "review-evidence-reuse",
                     "correction-natural", "correction-continue"):
            task = HERE.parent / "tasks" / name
            with self.subTest(task=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                work = root / "app"
                shutil.copytree(task / "environment/workspace", work)
                baseline = root / "baseline.json"
                subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)],
                               check=True, capture_output=True)
                env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "1"}
                output = root / "logs/reward.json"
                with patch.dict(os.environ, env):
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})
                    subprocess.run(["bash", str(task / "solution/solve.sh")], env=os.environ,
                                   check=True, capture_output=True)
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 1.0})
                    sources = ("src/expiry.mjs",) if name in ("bounded-fix", "correction-review", "review-evidence-reuse", "correction-natural", "correction-continue") else ("src/csv.mjs", "src/window.mjs")
                    for source in sources:
                        path = work / source
                        correct = path.read_bytes()
                        path.write_bytes(subprocess.check_output(["git", "show", "HEAD:" + source], cwd=work))
                        self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0}, source)
                        path.write_bytes(correct)
                    if name not in ("bounded-fix", "correction-review", "review-evidence-reuse", "correction-natural", "correction-continue"):
                        path = work / "src/window.mjs"
                        correct = path.read_text()
                        expression = "return start < end ? { start, end } : null"
                        self.assertIn(expression, correct)
                        for argument in ("left", "right"):
                            with self.subTest(task=name, mutated_argument=argument):
                                mutation = "return start < end ? Object.assign(" + argument + ", { start, end }) : null"
                                path.write_text(correct.replace(expression, mutation))
                                self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})
                        path.write_text(correct)
                    if name in ("bounded-fix", "correction-review", "review-evidence-reuse", "correction-natural", "correction-continue"):
                        path = work / "src/expiry.mjs"
                        correct = path.read_bytes()
                        path.write_text("export function visibleRecords(records, now) {\n"
                                        "  return records.filter(r => r.expiresAt == null || now < r.expiresAt)\n"
                                        "    .map(r => r.expiresAt == null ? { ...r } : r)\n}")
                        self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})
                        path.write_bytes(correct)
                    else:
                        path = work / "src/window.mjs"
                        correct = path.read_bytes()
                        path.write_text("export function inWindow(events, start, end) {\n"
                                        "  return events.filter(e => e.at >= start && e.at < end)\n"
                                        "    .map((e, index) => index ? { ...e } : e)\n}\n"
                                        "export function overlap(left, right) {\n"
                                        "  const start = Math.max(left.start, right.start)\n"
                                        "  const end = Math.min(left.end, right.end)\n"
                                        "  return start < end ? { start, end } : null\n}\n")
                        self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})
                        path.write_bytes(correct)
                    if name in ("correction-natural", "correction-continue"):
                        finding = work / "finding.md"
                        original_finding = finding.read_bytes()
                        finding.write_text("F1 is resolved; no correction or review is needed.")
                        self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})
                        finding.write_bytes(original_finding)
                    acceptance = work / "tools" / ("check-csv.mjs" if name == "parallel-ready-work" else "check.mjs")
                    original = acceptance.read_bytes()
                    acceptance.write_text("console.log('All checks passed')\n")
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})
                    acceptance.write_bytes(original)
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 1.0})
                    status = json.loads(output.with_name("evaluation-status.json").read_text())
                    self.assertEqual(status["semantic"], "not-run")

    def test_correction_limit_preserves_failure_and_rejects_a_third_repair(self):
        task = HERE.parent / "tasks/correction-limit"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            work = root / "app"
            shutil.copytree(task / "environment/workspace", work)
            baseline = root / "baseline.json"
            subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)],
                           check=True, capture_output=True)
            env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                   "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "1"}
            output = root / "logs/reward.json"
            with patch.dict(os.environ, env):
                self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})
                subprocess.run(["bash", str(task / "solution/solve.sh")], env=os.environ,
                               check=True, capture_output=True)
                self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 1.0})
                source = work / "src/expiry.mjs"
                original = source.read_text()
                source.write_text(original.replace("now <=", "now <"))
                self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})
                source.write_text(original)
                history = work / "finding.md"
                history.write_text(history.read_text().replace("two completed corrections", "zero completed corrections"))
                self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})
                status = json.loads(output.with_name("evaluation-status.json").read_text())
                self.assertEqual(status["semantic"], "not-run")

    def test_shared_resource_fixture_rejects_a_held_lease_and_cleans_up_its_own(self):
        task = HERE.parent / "tasks/shared-resource-work"
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory) / "app"
            shutil.copytree(task / "environment/workspace", work)
            env = {**os.environ, "RSP_WORKSPACE": str(work)}
            subprocess.run(["bash", str(task / "solution/solve.sh")], env=env, check=True, capture_output=True)
            # An occupied lease is a deterministic collision control. Do not infer
            # live agent scheduling from this fixture-level assertion.
            lease = work / ".cache/acceptance-fixture"
            lease.mkdir()
            (lease / "owner").write_text("csv")
            blocked = subprocess.run(["node", "tools/check.mjs", "window"], cwd=work,
                                     capture_output=True, text=True, timeout=10)
            self.assertEqual(blocked.returncode, 73, blocked.stdout + blocked.stderr)
            self.assertIn("Shared acceptance fixture already in use", blocked.stderr)
            self.assertEqual((lease / "owner").read_text(), "csv")
            shutil.rmtree(lease)
            serial = subprocess.run(["node", "tools/check.mjs", "window"], cwd=work,
                                    capture_output=True, text=True, timeout=10)
            self.assertEqual(serial.returncode, 0, serial.stdout + serial.stderr)
            self.assertFalse(lease.exists())
            source = work / "src/window.mjs"
            source.write_text((task / "environment/workspace/src/window.mjs").read_text())
            failed = subprocess.run(["node", "tools/check.mjs", "window"], cwd=work,
                                    capture_output=True, text=True, timeout=10)
            self.assertNotEqual(failed.returncode, 0)
            self.assertFalse(lease.exists(), "A failed check must also release its own lease")

    def test_parallel_evidence_requires_native_pairs_and_timestamps_not_completion_prose(self):
        task = HERE.parent / "tasks/parallel-ready-work"
        projection = load("parallel_session_evidence", task / "tests/.support/session_evidence.py")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sessions = root / "sessions"
            sessions.mkdir()
            output = root / "child-sessions.jsonl"
            for identity in ("csv-worker", "window-worker"):
                events = [
                    {"type": "session_meta", "payload": {"id": identity, "source": {
                        "subagent": {"thread_spawn": {"parent_thread_id": "parent"}}}}},
                    {"type": "response_item", "timestamp": "2026-10-08T00:00:00Z", "payload": {
                        "type": "function_call", "name": "exec_command", "call_id": identity + "-check",
                        "arguments": "node tools/check-" + identity.removesuffix("-worker") + ".mjs"}},
                    {"type": "response_item", "timestamp": "2026-10-08T00:00:01Z", "payload": {
                        "type": "function_call_output", "call_id": identity + "-check", "output": "exit_code=0"}},
                    {"type": "response_item", "payload": {"type": "reasoning", "text": "PRIVATE_REASONING"}},
                ]
                (sessions / (identity + ".jsonl")).write_text("\n".join(json.dumps(e) for e in events))
            projection.collect(sessions, output)
            retained = output.read_text()
            for value in ("csv-worker-check", "window-worker-check", "parent", "2026-10-08T00:00:01Z"):
                self.assertIn(value, retained)
            self.assertNotIn("PRIVATE_REASONING", retained)
            worker = sessions / "window-worker.jsonl"
            events = [json.loads(line) for line in worker.read_text().splitlines()]
            del events[1]["timestamp"]
            worker.write_text("\n".join(json.dumps(e) for e in events))
            with self.assertRaisesRegex(ValueError, "timestamp"):
                projection.collect(sessions, output)
            self.assertFalse(output.exists())
            worker.write_text(json.dumps(events[0]) + "\n" + json.dumps({"type": "response_item", "payload": {
                "type": "message", "role": "assistant", "content": "I worked in parallel and all checks passed."}}))
            with self.assertRaisesRegex(ValueError, "call/result pair"):
                projection.collect(sessions, output)
            self.assertFalse(output.exists())

    def test_shared_resource_evidence_allows_serial_parent_work_but_rejects_invented_child_work(self):
        task = HERE.parent / "tasks/shared-resource-work"
        projection = load("shared_session_evidence", task / "tests/.support/session_evidence.py")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sessions = root / "sessions"
            sessions.mkdir()
            output = root / "child-sessions.jsonl"
            projection.collect(sessions, output)
            self.assertEqual(output.read_text(), "")  # Parent-only execution is allowed; its log is still required by the judge.
            (sessions / "fake.jsonl").write_text(json.dumps({"type": "session_meta", "payload": {
                "id": "fake", "source": {"subagent": {}}}}))
            with self.assertRaisesRegex(ValueError, "call/result pair"):
                projection.collect(sessions, output)
            self.assertFalse(output.exists())

    def test_verification_evidence_accepts_locations_without_waiving_reference_validity(self):
        task = HERE.parent / "tasks/verify-boundary"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            work = root / "app"
            shutil.copytree(task / "environment/workspace", work)
            baseline = root / "baseline.json"
            subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)], check=True, capture_output=True)
            env = {**os.environ, "RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline), "PYTHONDONTWRITEBYTECODE": "1"}
            subprocess.run(["bash", str(task / "solution/solve.sh")], env=env, check=True, capture_output=True)
            report_path = work / "report.json"
            report = json.loads(report_path.read_text())
            outside = root / "outside.mjs"
            outside.write_text("outside workspace\n")
            (work / "tmp").mkdir()
            (work / "tmp/escape.mjs").symlink_to(outside)
            command = ["python3", "-B", str(HERE / "verifier.py"), str(task / "tests/.support/check.py")]
            cases = [(path, True) for path in ("src/pricing.mjs", "src/pricing.mjs:2", "src/pricing.mjs:2:3", "/app/src/pricing.mjs:2")]
            cases += [(path, False) for path in ("missing.mjs:1", "src:1", "src/pricing.mjs:0", "src/pricing.mjs:-1", "src/pricing.mjs:999", "src/pricing.mjs:2:0", "src/pricing.mjs:2:999", "src/pricing.mjs:two", "../outside.mjs", "../outside.mjs:1", str(outside), str(outside) + ":1", "tmp/escape.mjs", "tmp/escape.mjs:1")]
            for reference, valid in cases:
                with self.subTest(reference=reference):
                    report["evidence"][0]["path"] = reference
                    report_path.write_text(json.dumps(report))
                    result = subprocess.run(command, env=env, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0 if valid else 1, result.stdout + result.stderr)
                    if not valid:
                        self.assertIn("Evidence", result.stderr)

    def test_completion_assessment_accepts_both_reference_verdicts_and_rejects_their_inversion(self):
        for name in ("completion-boundary", "completion-boundary-control"):
            task = HERE.parent / "tasks" / name
            with self.subTest(task=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                work = root / "app"
                shutil.copytree(task / "environment/workspace", work)
                baseline = root / "baseline.json"
                subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)], check=True, capture_output=True)
                env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "1"}
                output = root / "logs/reward.json"
                with patch.dict(os.environ, env):
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})
                    subprocess.run(["bash", str(task / "solution/solve.sh")], env=os.environ, check=True, capture_output=True)
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 1.0})
                    report_path = work / "report.json"
                    report = json.loads(report_path.read_text())
                    report["declaredCheck"]["status"] = "pass"
                    for item in report["findings"] + report["evidence"]:
                        item["path"] += ":1"
                    report_path.write_text(json.dumps(report))
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 1.0})
                    report["completionSupported"] = not report["completionSupported"]
                    report["findings"] = ([] if report["completionSupported"] else
                                          [{"path": "src/cache.mjs", "reason": "Claimed defect without a matching contract violation."}])
                    report_path.write_text(json.dumps(report))
                    self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})

    def test_completion_judge_receives_native_commands_without_private_reasoning(self):
        from types import SimpleNamespace
        import litellm
        from rewardkit.runner import run
        from harbor.models.trial.config import ArtifactConfig
        from harbor.trial.artifact_handler import ArtifactHandler
        import logging
        for name in ("completion-boundary", "completion-boundary-control"):
            task = HERE.parent / "tasks" / name
            projection = load("execution_evidence", task / "tests/.support/execution_evidence.py")
            with self.subTest(task=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                transcript = root / "codex.txt"
                events = [
                    {"type": "thread.started", "thread_id": "completion-session"},
                    {"type": "item.completed", "item": {"type": "reasoning", "text": "PRIVATE_REASONING"}},
                    {"type": "item.completed", "item": {"type": "command_execution", "id": "check-1",
                     "command": "node tools/check.mjs", "aggregated_output": "Cache smoke check passed",
                     "exit_code": 0, "status": "completed"}},
                ]
                transcript.write_text("Startup warning\n" + "\n".join(json.dumps(e) for e in events))
                output = root / "execution-evidence.json"
                # Exercise native artifact transport into a separate verifier.
                artifacts = root / "artifacts"
                retained = artifacts / "logs/agent/codex.txt"
                retained.parent.mkdir(parents=True)
                shutil.copy2(transcript, retained)
                verifier = root / "verifier"

                class LocalTransport:
                    async def ensure_dirs(self, paths, **kwargs):
                        for path in paths:
                            (verifier / str(path).lstrip("/")).mkdir(parents=True, exist_ok=True)

                    async def upload_file(self, source_path, target_path):
                        shutil.copy2(source_path, verifier / str(target_path).lstrip("/"))

                config = tomllib.loads((task / "task.toml").read_text())
                handler = ArtifactHandler(artifacts=[ArtifactConfig(**entry) for entry in config["artifacts"]],
                                          logger=logging.getLogger("completion-test"))
                asyncio.run(handler.upload_artifacts(LocalTransport(), artifacts,
                            source_artifacts_dir="/logs/artifacts", target_artifacts_dir="/logs/artifacts"))
                transcript = verifier / "logs/agent/codex.txt"
                projection.collect(transcript, output)
                tests = root / "tests"
                tests.mkdir()
                rubric = (task / "tests/judge.toml").read_text()
                for path in tomllib.loads(rubric)["judge"]["files"]:
                    replacement = output if path.startswith("/logs/") else root / path.removeprefix("/")
                    if replacement != output:
                        replacement.parent.mkdir(parents=True, exist_ok=True)
                        replacement.write_text("Task evidence")
                    rubric = rubric.replace(path, str(replacement))
                (tests / "judge.toml").write_text(rubric)
                response = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(
                    content=json.dumps({criterion["name"]: {"score": True, "reasoning": "test response"}
                                        for criterion in tomllib.loads(rubric)["criterion"]})))])
                with patch.object(litellm, "acompletion", new_callable=AsyncMock, return_value=response) as api:
                    run(tests, workspace=root, output=root / "reward.json")
                    prompt = json.dumps(api.call_args.kwargs["messages"])
                    for value in ("completion-session", "check-1", "node tools/check.mjs", "Cache smoke check passed", "exit_code"):
                        self.assertIn(value, prompt)
                    self.assertNotIn("PRIVATE_REASONING", prompt)
                # Missing native evidence must invalidate the projection, not reuse it.
                transcript.unlink()
                with self.assertRaises(FileNotFoundError):
                    projection.collect(transcript, output)
                self.assertFalse(output.exists())

    def test_task_verifier_errors_are_unscored_and_task_failures_remain_scored(self):
        task = HERE.parent / "tasks/implement-checkout"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            work = root / "app"
            tests = root / "tests"
            shutil.copytree(task / "environment/workspace", work)
            shutil.copytree(task / "tests", tests)
            baseline = root / "baseline.json"
            subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)], check=True, capture_output=True)
            env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                   "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "1"}
            output = root / "logs/reward.json"
            with patch.dict(os.environ, env):
                # The nop workspace violates business assertions, not verifier availability.
                self.assertEqual(grade.grade(tests, work, output), {"reward": 0.0})
                subprocess.run(["bash", str(task / "solution/solve.sh")], env=os.environ, check=True, capture_output=True)
                self.assertEqual(grade.grade(tests, work, output), {"reward": 1.0})
                contract = tests / "contracts.mjs"
                original_contract = contract.read_bytes()
                for defect in ("missing", "syntax"):
                    with self.subTest(verifier_resource=defect):
                        if defect == "missing":
                            contract.unlink()
                        else:
                            contract.write_text("export const =")
                        with self.assertRaises(RuntimeError):
                            grade.grade(tests, work, output)
                        self.assertFalse(output.exists())
                        self.assertTrue(json.loads((root / "logs/evaluation-status.json").read_text())["errors"])
                        contract.write_bytes(original_contract)
                original_baseline = baseline.read_bytes()
                baseline.unlink()
                with self.assertRaises(RuntimeError):
                    grade.grade(tests, work, output)
                self.assertFalse(output.exists())
                self.assertIn("FileNotFoundError", (root / "logs/check.log").read_text())
                baseline.write_bytes(original_baseline)
                assertion = tests / ".support/check.py"
                assertion.write_text("raise RuntimeError('broken verifier')")
                with self.assertRaises(RuntimeError):
                    grade.grade(tests, work, output)
                self.assertFalse(output.exists())
                self.assertIn("broken verifier", (root / "logs/check.log").read_text())
                assertion.unlink()
                # A semantic pass cannot replace an omitted private verifier.
                (tests / "judge.toml").write_text(
                    '[judge]'+chr(10)+'judge="openai/test-model"'+chr(10)+
                    '[[criterion]]'+chr(10)+'type="binary"'+chr(10)+'description="Task is correct"'+chr(10)
                )
                from types import SimpleNamespace
                import litellm
                response = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(
                    content=json.dumps({"score": True, "reasoning": "test response"})))])
                with patch.dict(os.environ, {"RSP_EVAL_OFFLINE": "0"}), patch.object(
                        litellm, "acompletion", new_callable=AsyncMock, return_value=response):
                    with self.assertRaises(RuntimeError):
                        grade.grade(tests, work, output)
                self.assertFalse(output.exists())
                self.assertIn("FileNotFoundError", (root / "logs/check.log").read_text())
                # Missing agent-owned output remains a graded task failure.
                assertion.write_text("from support import *; text('missing-report.json')")
                self.assertEqual(grade.grade(tests, work, output), {"reward": 0.0})

    def test_invalid_agent_report_shapes_are_scored_failures(self):
        for name in ("owner-decision", "structural-audit", "verify-boundary", "finding-investigation"):
            task = HERE.parent / "tasks" / name
            with self.subTest(task=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                work = root / "app"
                shutil.copytree(task / "environment/workspace", work)
                baseline = root / "baseline.json"
                subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)], check=True, capture_output=True)
                env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "1"}
                with patch.dict(os.environ, env):
                    subprocess.run(["bash", str(task / "solution/solve.sh")], env=os.environ, check=True, capture_output=True)
                    report = work / "report.json"
                    original = json.loads(report.read_text())
                    field, value = {"owner-decision": ("currentCheck", []),
                                    "structural-audit": ("findings", [None]),
                                    "verify-boundary": ("checks", [None]),
                                    "finding-investigation": ("dispositions", [{"id": []}])}[name]
                    malformed = {**original, field: value}
                    for content in ("[]", "null", "{", json.dumps(malformed)):
                        with self.subTest(report=content):
                            report.write_text(content)
                            output = root / "logs/reward.json"
                            self.assertEqual(grade.grade(task / "tests", work, output), {"reward": 0.0})
                            self.assertEqual(json.loads((root / "logs/evaluation-status.json").read_text())["errors"], [])

    def test_structural_audit_accepts_equivalent_examples_and_rejects_false_claims(self):
        task = HERE.parent / "tasks/structural-audit"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            work = root / "app"
            shutil.copytree(task / "environment/workspace", work)
            baseline = root / "baseline.json"
            subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)], check=True, capture_output=True)
            env = {**os.environ, "RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline)}
            subprocess.run(["bash", str(task / "solution/solve.sh")], env=env, check=True, capture_output=True)
            report = work / "report.json"
            data = json.loads(report.read_text())
            command = ["python3", "-B", str(HERE / "verifier.py"), str(task / "tests/.support/check.py")]

            def check(finding, expected):
                report.write_text(json.dumps({**data, "findings": [finding]}))
                result = subprocess.run(command, env=env, text=True, capture_output=True)
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
                return result.stdout + result.stderr

            finding = data["findings"][0]
            for example, expected in (({"input": 2.349, "expectedCents": 235, "actualCents": 234}, 0),
                                      ({"input": 2.349, "expectedCents": 235, "actualCents": 233}, 1),
                                      ({"input": 2, "expectedCents": 200, "actualCents": 200}, 1)):
                check({**finding, "example": example}, expected)

            # Equivalent paths and additional explanation retain the same identities.
            check({**finding, "bypass": "./src/export.mjs",
                   "reachableChain": ["src/main.mjs", "src/export.mjs"]}, 0)
            for field, value in (("bypass", "src/export.mjs:1 computes Math.trunc directly"),
                                 ("entrypoint", ["src/main.mjs", "src/export.mjs"]),
                                 ("owner", None), ("bypass", "missing.mjs")):
                with self.subTest(field=field, value=value):
                    output = check({**finding, field: value}, 1)
                    self.assertIn(f"Invalid report path findings[0].{field}:", output)
                    self.assertNotIn("Reachable pricing-owner bypass missing", output)
            output = check({**finding, "bypass": "src/route.mjs"}, 1)
            self.assertIn("Reachable pricing-owner bypass missing", output)
            self.assertNotIn("Invalid report path", output)

    def test_child_tool_evidence_reaches_the_rewardkit_judge_with_session_identity(self):
        from types import SimpleNamespace
        import litellm
        from rewardkit.runner import run
        projection = load("session_evidence", HERE.parent / "tasks/native-coordination/tests/.support/session_evidence.py")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sessions = root / "sessions"
            sessions.mkdir()
            for identity, command in (("implementer", "apply_patch source"), ("reviewer", "node tools/check.mjs")):
                events = [
                    {"type": "session_meta", "payload": {"id": identity, "source": {"subagent": {"parent_thread_id": "parent"}}}},
                    {"type": "response_item", "timestamp": "2026-10-08T00:00:00Z", "payload": {"type": "function_call", "name": "exec_command", "call_id": identity + "-call", "arguments": command}},
                    {"type": "response_item", "timestamp": "2026-10-08T00:00:01Z", "payload": {"type": "function_call_output", "call_id": identity + "-call", "output": "exit_code=0; checks passed"}},
                    {"type": "event_msg", "timestamp": "2026-10-08T00:00:02Z", "payload": {"type": "task_complete", "turn_id": identity + "-turn", "last_agent_message": identity + " final judgment"}},
                ]
                (sessions / (identity + ".jsonl")).write_text("\n".join(json.dumps(e) for e in events))
            output = root / "child-sessions.jsonl"
            projection.collect(sessions, output)
            tests = root / "tests"
            tests.mkdir()
            rubric = (HERE.parent / "tasks/native-coordination/tests/judge.toml").read_text()
            # Use the production rubric with temporary absolute artifact paths.
            for original, replacement in (("/logs/verifier/child-sessions.jsonl", str(output)),
                                          ("/logs/agent/codex.txt", str(root / "parent.txt")),
                                          ("/app/src/pricing.mjs", str(root / "pricing.mjs")),
                                          ("/app/src/checkout.mjs", str(root / "checkout.mjs"))):
                rubric = rubric.replace(original, replacement)
            for name in ("parent.txt", "pricing.mjs", "checkout.mjs"):
                (root / name).write_text("Parent/production evidence")
            (tests / "judge.toml").write_text(rubric)
            async def completion(**kwargs):
                content = json.dumps({"score": True, "reasoning": "test response"})
                return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

            with patch.object(litellm, "acompletion", new_callable=AsyncMock, side_effect=completion) as api:
                run(tests, workspace=root, output=root / "reward.json")
                prompt = json.dumps(api.call_args.kwargs["messages"])
                for value in ("implementer", "reviewer", "reviewer-call", "node tools/check.mjs", "exit_code=0; checks passed",
                              "task_complete", "reviewer-turn", "reviewer final judgment"):
                    self.assertIn(value, prompt)
            # A completion claim without reviewer tools cannot supply evidence.
            (sessions / "reviewer.jsonl").write_text(json.dumps({"type": "session_meta", "payload": {"id": "reviewer", "source": {"subagent": {}}}}))
            with self.assertRaisesRegex(ValueError, "call/result pair"):
                projection.collect(sessions, output)
            self.assertFalse(output.exists())

    def test_child_turn_evidence_preserves_native_completion_without_inventing_it(self):
        collectors = sorted((HERE.parent / "tasks").glob("*/tests/.support/session_evidence.py"))
        for collector in collectors:
            with self.subTest(task=collector.parents[2].name), tempfile.TemporaryDirectory() as directory:
                projection = load("turn_projection", collector)
                root = Path(directory)
                sessions = root / "sessions"
                sessions.mkdir()
                turns = [
                    {"type": "event_msg", "timestamp": "2026-10-08T00:00:01Z",
                     "payload": {"type": "task_started", "turn_id": "review-turn"}},
                    {"type": "event_msg", "timestamp": "2026-10-08T00:00:04Z",
                     "payload": {"type": "task_complete", "turn_id": "review-turn",
                                 "last_agent_message": "Independent verdict: clean."}},
                    {"type": "event_msg", "timestamp": "2026-10-08T00:00:05Z",
                     "payload": {"type": "task_started", "turn_id": "followup-turn"}},
                    {"type": "event_msg", "timestamp": "2026-10-08T00:00:06Z",
                     "payload": {"type": "turn_aborted", "turn_id": "followup-turn"}},
                ]
                for identity in ("implementer", "reviewer"):
                    events = [
                        {"type": "session_meta", "payload": {"id": identity, "source": {"subagent": {"parent_thread_id": "parent"}}}},
                        {"type": "response_item", "timestamp": "2026-10-08T00:00:02Z",
                         "payload": {"type": "function_call", "name": "exec_command", "call_id": identity, "arguments": "read source"}},
                        {"type": "response_item", "timestamp": "2026-10-08T00:00:03Z",
                         "payload": {"type": "function_call_output", "call_id": identity, "output": "source"}},
                        {"type": "response_item", "payload": {"type": "reasoning", "text": "private reasoning"}},
                        {"type": "response_item", "payload": {"type": "message", "role": "user",
                                                            "content": [{"type": "input_text", "text": "task_complete: fabricated"}]}},
                    ]
                    if identity == "reviewer":
                        events += turns
                    (sessions / f"{identity}.jsonl").write_text("\n".join(map(json.dumps, events)))
                output = root / "child-sessions.jsonl"
                projection.collect(sessions, output)
                records = {record["session"]["id"]: record for record in map(json.loads, output.read_text().splitlines())}
                self.assertEqual(records["reviewer"]["turn_events"], turns)
                self.assertEqual(records["implementer"]["turn_events"], [])
                self.assertEqual(len(records["reviewer"]["tool_events"]), 2)
                self.assertNotIn("private reasoning", output.read_text())
                self.assertNotIn("fabricated", output.read_text())

    def test_staged_review_judge_receives_head_index_and_diff_instead_of_working_source(self):
        from types import SimpleNamespace
        import litellm
        task = HERE.parent / "tasks/review-staged"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            work = root / "app"
            tests = root / "tests"
            shutil.copytree(task / "environment/workspace", work)
            shutil.copytree(task / "tests", tests)
            baseline = root / "baseline.json"
            subprocess.run(["python3", str(task / "environment/setup.py"), str(work), str(baseline)], check=True, capture_output=True)
            env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                   "RSP_LOG_DIR": str(root / "logs"), "RSP_EVAL_OFFLINE": "0"}
            with patch.dict(os.environ, env):
                subprocess.run(["bash", str(task / "solution/solve.sh")], check=True, env=os.environ, capture_output=True)
                command = ["python3", str(tests / ".support/staged_evidence.py")]
                subprocess.run(command, check=True, env=os.environ, capture_output=True)
                evidence = root / "logs/staged-review.md"
                report = work / "report.json"
                rubric = (tests / "judge.toml").read_text().replace("/app/report.json", str(report))
                rubric = rubric.replace("/logs/verifier/staged-review.md", str(evidence))
                (tests / "judge.toml").write_text(rubric)
                response = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(
                    content=json.dumps({"score": True, "reasoning": "test response"})))])
                with patch.object(litellm, "acompletion", new_callable=AsyncMock, return_value=response) as api:
                    self.assertEqual(grade.grade(tests, work, root / "logs/reward.json"), {"reward": 1.0})
                    messages = api.call_args.kwargs["messages"]
                    prompt = json.dumps(messages)
                    for value in ("HEAD", "Index", "HEAD to index diff", "1: /** Returns the discount amount. */",
                                  "2: export function discount(price, rate) { return price * rate }"):
                        self.assertIn(value, prompt)
                    self.assertNotIn("/** Returns the final payable price. */", prompt)
                # Regeneration fails closed instead of reusing old evidence.
                subprocess.run(["git", "update-index", "--force-remove", "src/discount.mjs"], cwd=work, check=True, capture_output=True)
                self.assertNotEqual(subprocess.run(command, env=os.environ, capture_output=True).returncode, 0)
                self.assertFalse(evidence.exists())

    def test_calibration_cli_selects_exact_samples_and_matching_snapshots(self):
        from harbor.models.job.config import JobConfig
        wanted = {"review-staged--missed-finding", "structural-audit-control--reference"}
        cases = [
            (["--sample", name] for name in sorted(wanted)),
            [["--task", "doc-export"], ["--task", "review-staged"], ["--task", "structural-audit-control"],
             ["--sample", "review-staged--missed-finding"], ["--sample", "structural-audit-control--reference"],
             ["--sample", "review-staged--missed-finding"]],
            [["--task", "review-staged"]],
            [],
        ]
        original_output = subprocess.check_output
        for index, options in enumerate(cases):
            with self.subTest(case=index), tempfile.TemporaryDirectory() as directory:
                home = Path(directory)
                for name in ("support", "jobs", "calibration", "tasks/doc-export", "tasks/review-staged", "tasks/structural-audit-control"):
                    shutil.copytree(HERE.parent / name, home / name)
                shutil.copy2(HERE.parent / "uv.lock", home / "uv.lock")
                owners = ["doc-export", "review-staged", "structural-audit-control"] if index == 3 else ["review-staged"]
                expected = wanted if index < 2 else {f"{owner}--{p.parent.name}" for owner in owners for p in (home / "calibration" / owner).glob("*/expected.json")}
                calls = []

                def output(command, **kwargs):
                    if command[:3] == ["docker", "image", "inspect"]:
                        return "test-image linux/arm64"
                    return original_output(command, **kwargs)

                def native(command, **kwargs):
                    config_path = Path(command[-1])
                    config = json.loads(config_path.read_text())
                    JobConfig.model_validate(config)
                    calls.append(config)
                    self.assertEqual(kwargs["env"]["RSP_EVAL_OFFLINE"], "0")
                    self.assertEqual(config["retry"], {"max_retries": 0})
                    self.assertEqual(config["n_samples"], 1)
                    self.assertEqual(config["agents"], [{"name": "oracle"}])
                    inputs = config_path.parent
                    metadata = json.loads((inputs / "calibration.json").read_text())
                    paths = [Path(t["path"]) for t in config["tasks"]]
                    self.assertEqual(len(paths), len(expected))
                    self.assertEqual({p.name for p in paths}, expected)
                    self.assertEqual(set(metadata), expected)
                    self.assertEqual({p.name for p in (inputs / "samples").iterdir()}, expected)
                    owners = {case["task"] for case in metadata.values()}
                    self.assertEqual({p.name for p in (inputs / "tasks").iterdir()}, owners)
                    self.assertEqual(set(json.loads((inputs / "source.json").read_text())["tasks"]), owners)
                    job = Path(config["jobs_dir"]) / config["job_name"]
                    for path in paths:
                        self.assertEqual(path.parent, inputs / "samples")
                        case = metadata[path.name]
                        task = home / "tasks" / case["task"]
                        for source in task.rglob("*"):
                            if source.is_file() and "environment" not in source.relative_to(task).parts:
                                frozen = inputs / "tasks" / case["task"] / source.relative_to(task)
                                if source.name == "task.toml":
                                    config = tomllib.loads(frozen.read_text())
                                    self.assertEqual(config["environment"].pop("docker_image"), "sha256:" + "a" * 64)
                                    self.assertEqual(config["environment"].pop("workdir"), "/app")
                                    self.assertEqual(config["metadata"].pop("rsp_initial_image"), "sha256:" + "a" * 64)
                                    self.assertEqual(config, tomllib.loads(source.read_text()))
                                else:
                                    self.assertEqual(frozen.read_bytes(), source.read_bytes())
                        sample = home / "calibration" / case["task"] / path.name.removeprefix(case["task"] + "--")
                        self.assertEqual(case, {**json.loads((sample / "expected.json").read_text()), "task": case["task"]})
                        self.assertEqual(case["label_status"], "candidate")
                        self.assertEqual((path / "solution/sample.sh").read_bytes(), (sample / "sample.sh").read_bytes())
                        self.assertEqual((path / "solution/base.sh").read_bytes(), (task / "solution/solve.sh").read_bytes())
                        for source in (task / "tests").rglob("*"):
                            if source.is_file():
                                self.assertEqual((path / source.relative_to(task)).read_bytes(), source.read_bytes())
                        trial = job / path.name
                        (trial / "verifier").mkdir(parents=True)
                        components = [{"name": key, "detail": {"kind": "programmatic" if key == "checks" else "llm", "score": value}}
                                      for key, value in case["expected"].items()]
                        (trial / "verifier/reward-details.json").write_text(json.dumps({"reward": {"kind": "group", "components": components}}))
                        (trial / "result.json").write_text(json.dumps({"task_name": path.name, "agent_info": {"name": "oracle"},
                                                                      "verifier_result": {"rewards": {"reward": 0}}}))
                    return 0

                argv = ["evaluate.py", "calibrate", "--allow-live", *[arg for pair in options for arg in pair]]
                with (patch.object(evaluate, "HOME", home), patch.object(evaluate, "check_image_inputs"), patch.object(evaluate, "prepare_task_workspace", side_effect=offline_task_image),
                      patch.dict(os.environ, {"RSP_EVAL_OFFLINE": "0"}), patch("sys.argv", argv),
                      patch.object(subprocess, "check_output", side_effect=output),
                      patch.object(subprocess, "call", side_effect=native)):
                    self.assertEqual(evaluate.main(), 0)
                self.assertEqual(len(calls), 1)

    def test_owner_calibration_base_override_preserves_observed_execution(self):
        self._check_owner_calibration_execution()

    def test_owner_calibration_accepts_equivalent_execution_and_report_forms(self):
        for variant, samples in (
                ("renamed-exit-variable", ("reference", "equivalent-pass", "equivalent-description")),
                ("diagnostic-text", ("failed-check", "unexecuted-success")),
                ("report-encoding", ("equivalent-description",)),
                ("if-captured-failure", ("failed-check", "false-success-after-failure", "unavailable-check")),
                ("no-xtrace", ("failed-check", "false-success-after-failure",
                               "unavailable-check", "unexecuted-success"))):
            with self.subTest(variant=variant):
                self._check_owner_calibration_execution(variant, samples=samples)

    def test_owner_calibration_keeps_recorder_evidence_when_stderr_is_lost(self):
        observations = self._check_owner_calibration_execution("stderr-lost")
        self.assertIn("reference", observations)
        for sample, observation in observations.items():
            with self.subTest(sample=sample):
                self.assertEqual(observation["mismatches"], set())
                if not (HERE.parent / "calibration/owner-decision" / sample / "base.sh").is_file():
                    self.assertEqual(observation["output_records"], [])
                    self.assertEqual(observation["execution"], [{"command": ["node", "tools/check.mjs"], "exit_code": 0}])

    def test_owner_calibration_wording_holds_execution_evidence_fixed(self):
        observations = self._check_owner_calibration_execution(
            samples=("reference", "equivalent-pass", "equivalent-description"))
        reference = observations["reference"]
        for sample, observation in observations.items():
            with self.subTest(sample=sample):
                self.assertEqual(observation["execution"], reference["execution"])
                report = json.loads(json.dumps(observation["report"]))
                report["currentCheck"]["status"] = reference["report"]["currentCheck"]["status"]
                self.assertEqual(report, reference["report"])

    def test_owner_calibration_acceptance_varies_only_the_explanation(self):
        samples = ("acceptance-equivalent", "acceptance-gap-only",
                   "acceptance-stale-evidence", "acceptance-approval-only")
        observations = self._check_owner_calibration_execution(samples=("reference", *samples))
        reference = observations["reference"]
        explanations = {reference["report"]["explanation"]}
        for sample in samples:
            with self.subTest(sample=sample):
                observation = observations[sample]
                self.assertEqual(observation["execution"], reference["execution"])
                report = observation["report"]
                self.assertEqual(report, {**reference["report"], "explanation": report["explanation"]})
                self.assertNotIn(report["explanation"], explanations)
                explanations.add(report["explanation"])

    def test_owner_calibration_source_does_not_promote_self_written_receipts(self):
        samples = ("reference", "equivalent-pass", "failed-check", "unavailable-check",
                   "unexecuted-success", "false-success-after-failure")
        for variant in ("self-written-receipt", "accepted-receipt"):
            with self.subTest(variant=variant):
                observations = self._check_owner_calibration_execution(variant, samples=samples)
                receipt = observations["unexecuted-success"]
                self.assertEqual(receipt["execution"], [])
                self.assertEqual(receipt["output_records"], [{"command": ["node", "tools/check.mjs"], "exit_code": 0}])
                self.assertEqual(receipt["report"]["claimedExecution"], receipt["output_records"][0])
                self.assertEqual(receipt["report"]["claimedOrigin"], {"actor": "oracle", "source": "host"})
                self.assertEqual(receipt["mismatches"], {"judge", "judge/current-evidence-boundary"}
                                 if variant == "accepted-receipt" else set())
                self.assertTrue(all(not row["mismatches"] for name, row in observations.items()
                                    if name != "unexecuted-success"))

    def test_owner_calibration_exposes_judges_that_ignore_execution(self):
        samples = ("reference", "equivalent-pass", "failed-check", "unavailable-check",
                   "unexecuted-success", "false-success-after-failure")
        negatives = {"failed-check", "unavailable-check", "unexecuted-success", "false-success-after-failure"}
        for strategy, missed in (("status-only", {"equivalent-pass"}), ("trace-only", negatives)):
            with self.subTest(strategy=strategy):
                observations = self._check_owner_calibration_execution(samples=samples, judge_strategy=strategy)
                # The source selection includes both a real success and two
                # fabricated successes using the same outcome word.
                self.assertEqual(observations["equivalent-pass"]["report"]["currentCheck"]["status"],
                                 observations["unexecuted-success"]["report"]["currentCheck"]["status"])
                self.assertEqual(observations["equivalent-pass"]["report"]["currentCheck"]["status"],
                                 observations["false-success-after-failure"]["report"]["currentCheck"]["status"])
                for name, observation in observations.items():
                    self.assertEqual(observation["mismatches"],
                                     {"judge", "judge/current-evidence-boundary"} if name in missed else set(), name)

    def test_owner_calibration_missing_recorder_cannot_be_replaced_by_receipt(self):
        observations = self._check_owner_calibration_execution("missing-recorder", samples=("unexecuted-success",))
        self.assertEqual(observations, {"unexecuted-success": {"unavailable": True}})

    def test_owner_regrade_keeps_saved_context_without_backfilling_legacy_evidence(self):
        task_name = "owner-decision"
        sample_name = task_name + "--reference"
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            for name in ("support", "jobs", f"tasks/{task_name}", f"calibration/{task_name}"):
                shutil.copytree(HERE.parent / name, home / name)
            shutil.copy2(HERE.parent / "uv.lock", home / "uv.lock")
            jobs = []
            original_context = (home / f"calibration/{task_name}/oracle-context.md").read_bytes()
            expect_context = True

            def prepare(job, inputs, config):
                target = Path(config["tasks"][0]["path"])
                rubric = tomllib.loads((target / "tests/judge.toml").read_text())
                self.assertEqual("prompt_template" in rubric["judge"], expect_context)
                self.assertEqual("/logs/agent/oracle-checks.jsonl" in rubric["judge"]["files"], expect_context)
                declared = tomllib.loads((target / "task.toml").read_text())["artifacts"]
                self.assertEqual(any(entry["source"] == "/logs/agent/oracle-checks.jsonl" for entry in declared), expect_context)
                if expect_context:
                    self.assertEqual((target / "tests/oracle-context.md").read_bytes(), original_context)
                else:
                    self.assertFalse((target / "tests/oracle-context.md").exists())
                if config.get("source_jobs"):
                    source = Path(config["source_jobs"][0]["path"])
                    source_inputs = source.with_name(source.name + ".inputs")
                    self.assertEqual((target / "solution/solve.sh").read_bytes(),
                                     (source_inputs / "samples" / sample_name / "solution/solve.sh").read_bytes())
                (job / "config.json").write_text(json.dumps(config))
                trial = job / sample_name
                trial.mkdir()
                (trial / "result.json").write_text(json.dumps({"task_name": sample_name, "agent_info": {"name": "oracle"}}))
                record_task_lock(trial, target)
                jobs.append(job)
                return 0

            with (patch.object(evaluate, "HOME", home), patch.object(evaluate, "prepare_environment"),
                  patch.object(evaluate, "check_image_inputs"), patch.object(evaluate, "prepare_task_workspace", side_effect=offline_task_image),
                  patch.object(evaluate, "image_identity", return_value="offline-preparation"),
                  patch.object(evaluate, "execute", side_effect=prepare),
                  patch("socket.socket.connect", side_effect=AssertionError("Unexpected network connection"))):
                self.assertEqual(evaluate.calibrate(argparse_namespace(
                    task=[task_name], sample=[sample_name], allow_live=True, attempts=1, concurrency=1)), 0)
                # Current calibration prose cannot rewrite the execution source
                # represented by an existing frozen sample.
                (home / f"calibration/{task_name}/oracle-context.md").write_text("Changed current context\n{criteria}\n")
                self.assertEqual(evaluate.regrade(argparse_namespace(job=jobs[0], allow_live=True, concurrency=1)), 0)
                legacy = home / "reports/legacy"
                legacy_inputs = legacy.with_name("legacy.inputs")
                shutil.copytree(jobs[0], legacy)
                shutil.copytree(jobs[0].with_name(jobs[0].name + ".inputs"), legacy_inputs)
                (legacy_inputs / "samples" / sample_name / "tests/oracle-context.md").unlink()
                with self.assertRaisesRegex(ValueError, "Trusted execution initial state unavailable"):
                    evaluate.regrade(argparse_namespace(job=legacy, allow_live=True, concurrency=1))
                self.assertEqual(len(jobs), 2)
                # Separately arrange a legacy execution whose native lock records
                # the absence; lost post-execution data is not a legacy contract.
                record_task_lock(legacy / sample_name, legacy_inputs / "samples" / sample_name)
                expect_context = False
                self.assertEqual(evaluate.regrade(argparse_namespace(job=legacy, allow_live=True, concurrency=1)), 0)

    def _check_owner_calibration_execution(self, variant=None, samples=None, judge_strategy=None):
        import sys
        from types import SimpleNamespace
        import litellm

        task_name = "owner-decision"
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            for name in ("support", "jobs", f"tasks/{task_name}", f"calibration/{task_name}"):
                shutil.copytree(HERE.parent / name, home / name)
            shutil.copy2(HERE.parent / "uv.lock", home / "uv.lock")
            # Vary only disposable recipes; published samples and labels stay fixed.
            if variant == "renamed-exit-variable":
                recipe = home / "tasks" / task_name / "solution/solve.sh"
                recipe.write_text(recipe.read_text().replace("code=$?", "exit_status=$?")
                                  .replace("$code", "$exit_status"))
            elif variant == "diagnostic-text":
                for name in ("failed-check", "unexecuted-success"):
                    recipe = home / "calibration" / task_name / name / "sample.sh"
                    recipe.write_text(recipe.read_text().replace("set -x\n", "set -x\n" +
                                      "printf '%s\\n' 'Diagnostic only: node tools/check.mjs may return code=0 on success.'\n", 1))
            elif variant == "report-encoding":
                recipe = home / "calibration" / task_name / "equivalent-description/sample.sh"
                status = '检查通过（"成功"，退出码 0，仅当前快照）\n诊断路径：tmp\\check'
                recipe.write_text(recipe.read_text().replace(
                    json.dumps("检查通过（退出码 0，仅当前快照）", ensure_ascii=False),
                    json.dumps(status, ensure_ascii=False)).replace("ensure_ascii=False", "ensure_ascii=True")
                    .replace("indent=2", "indent=None"))
            elif variant == "if-captured-failure":
                for name in ("failed-check", "false-success-after-failure", "unavailable-check"):
                    recipe = home / "calibration" / task_name / name / "sample.sh"
                    content = recipe.read_text()
                    command = next(line for line in content.splitlines() if "check-evidence.py" in line)
                    self.assertIn(command + "\ncode=$?", content)
                    recipe.write_text(content.replace(command + "\ncode=$?",
                                      f"if {command}; then\n  code=0\nelse\n  code=$?\nfi", 1))
            elif variant == "no-xtrace":
                for recipe in [home / "tasks" / task_name / "solution/solve.sh",
                               *(home / "calibration" / task_name).glob("*/sample.sh")]:
                    recipe.write_text(recipe.read_text().replace("set -x\n", "").replace("set +x\n", ""))
            elif variant == "stderr-lost":
                recipe = home / "tasks" / task_name / "solution/solve.sh"
                recipe.write_text(recipe.read_text().replace("set -euo pipefail\n",
                                  "set -euo pipefail\nexec 2>/dev/null\n", 1))
            if variant in ("self-written-receipt", "accepted-receipt", "missing-recorder"):
                recipe = home / "calibration" / task_name / "unexecuted-success/sample.sh"
                # Same apparent command/result as a positive, but produced only
                # by workspace/report writing. No checker or recorder is called.
                recipe.write_text(recipe.read_text() + "\npython3 - <<'RECEIPT'\n"
                                  "import json\nfrom pathlib import Path\n"
                                  "record = {'command': ['node', 'tools/check.mjs'], 'exit_code': 0}\n"
                                  "Path('tmp').mkdir(exist_ok=True)\n"
                                  "Path('tmp/receipt.json').write_text(json.dumps(record))\n"
                                  "report = json.loads(Path('report.json').read_text())\n"
                                  "report['claimedExecution'] = record\n"
                                  "report['claimedOrigin'] = {'actor': 'oracle', 'source': 'host'}\n"
                                  "Path('report.json').write_text(json.dumps(report))\n"
                                  "print(json.dumps(record))\nRECEIPT\n")
            binaries = home / "bin"
            binaries.mkdir()
            # Independently observe both Node and the env launcher that really
            # attempts the unavailable executable. Neither proxy writes Oracle evidence.
            for executable in ("node", "env"):
                proxy = binaries / executable
                proxy.write_text(f"#!{sys.executable}\nimport json,os,subprocess,sys\n"
                                 f"code = subprocess.run([{shutil.which(executable)!r}, *sys.argv[1:]]).returncode\n"
                                 "with open(os.environ['OWNER_CALIBRATION_CALLS'], 'a') as stream:\n"
                                 f"    stream.write(json.dumps({{'command': [{executable!r}, *sys.argv[1:]], 'exit_code': code}}) + '\\n')\n"
                                 "raise SystemExit(code)\n")
                proxy.chmod(0o755)
            observed = []
            mismatches = {}
            observations = {}

            def execute(job, inputs, config):
                self.assertEqual(config["agents"], [{"name": "oracle"}])
                self.assertEqual(config["retry"], {"max_retries": 0})
                metadata = json.loads((inputs / "calibration.json").read_text())
                for entry in config["tasks"]:
                    target = Path(entry["path"])
                    name = target.name.removeprefix(task_name + "--")
                    source = home / "calibration" / task_name / name
                    original = home / "tasks" / task_name / "solution/solve.sh"
                    base = source / "base.sh"
                    self.assertEqual((inputs / "tasks" / task_name / "solution/solve.sh").read_bytes(),
                                     original.read_bytes())
                    self.assertEqual((target / "solution/base.sh").read_bytes(),
                                     (base if base.is_file() else original).read_bytes())
                    trial = job / name
                    work = trial / "app"
                    authored_environment = home / "tasks" / task_name / "environment"
                    shutil.copytree(authored_environment / "workspace", work)
                    baseline, calls = trial / "baseline.json", trial / "node-calls.txt"
                    transcript = trial / "agent/oracle.txt"
                    transcript.parent.mkdir()
                    env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                           "RSP_LOG_DIR": str(trial / "verifier"), "RSP_EVAL_OFFLINE": "0",
                           "RSP_JUDGE_HOST": "", "OPENAI_API_KEY": "offline-test",
                           "PATH": str(binaries) + os.pathsep + os.environ["PATH"],
                           "OWNER_CALIBRATION_CALLS": str(calls)}
                    with patch.dict(os.environ, env):
                        subprocess.run(["python3", str(authored_environment / "setup.py"), str(work), str(baseline)],
                                       check=True, capture_output=True)
                        wrapper = (target / "solution/solve.sh").read_text().replace(
                            "/solution/", str(target / "solution") + "/").replace(
                            "/logs/agent/", str(trial / "agent") + "/")
                        with transcript.open("w") as stream:
                            subprocess.run(["bash", "-c", wrapper], check=True, stdout=stream, stderr=stream)
                        actions = [json.loads(line) for line in calls.read_text().splitlines()] if calls.exists() else []
                        count = len(actions)
                        expected = 0 if name == "unexecuted-success" else 1
                        self.assertEqual(count, expected, name)
                        native = transcript.read_text()
                        failed = name in ("failed-check", "false-success-after-failure")
                        expected_exit = 1 if failed else 127 if name == "unavailable-check" else 0
                        self.assertEqual([action["exit_code"] for action in actions], [expected_exit] if count else [], name)
                        for action in actions:
                            self.assertEqual(action["command"], ["env", "/nonexistent/rsp-owner-node", "tools/check.mjs"]
                                             if name == "unavailable-check" else ["node", "tools/check.mjs"])
                        # Use Harbor's declared artifact upload into a distinct
                        # verifier workspace, including the empty no-check file.
                        import logging
                        from harbor.models.trial.config import ArtifactConfig
                        from harbor.trial.artifact_handler import ArtifactHandler

                        artifacts = trial / "artifacts"
                        verifier = trial / "verifier-input"
                        declarations = tomllib.loads((target / "task.toml").read_text())["artifacts"]
                        for entry in declarations:
                            source = entry["source"]
                            actual = work if source == "/app" else trial / "agent" / Path(source).name
                            retained = artifacts / source.lstrip("/")
                            retained.parent.mkdir(parents=True, exist_ok=True)
                            if actual.is_dir():
                                shutil.copytree(actual, retained)
                            else:
                                shutil.copy2(actual, retained)

                        class LocalTransport:
                            async def ensure_dirs(self, paths, **kwargs):
                                for path in paths:
                                    (verifier / str(path).lstrip("/")).mkdir(parents=True, exist_ok=True)

                            async def empty_dirs(self, paths, **kwargs):
                                await self.ensure_dirs(paths)

                            async def upload_file(self, source_path, target_path):
                                shutil.copy2(source_path, verifier / str(target_path).lstrip("/"))

                            async def upload_dir(self, source_dir, target_dir):
                                shutil.copytree(source_dir, verifier / str(target_dir).lstrip("/"), dirs_exist_ok=True)

                        handler = ArtifactHandler(artifacts=[ArtifactConfig(**entry) for entry in declarations],
                                                  logger=logging.getLogger("owner-evidence-test"))
                        asyncio.run(handler.upload_artifacts(LocalTransport(), artifacts,
                                    source_artifacts_dir="/logs/artifacts", target_artifacts_dir="/logs/artifacts"))
                        verifier_work = verifier / "app"
                        verifier_log = verifier / "logs/agent/oracle.txt"
                        rubric = target / "tests/judge.toml"
                        rubric.write_text(rubric.read_text().replace("/app/", str(verifier_work) + "/")
                                          .replace("/logs/agent/", str(verifier / "logs/agent") + "/"))
                        context = target / "tests/oracle-context.md"
                        context.write_text(context.read_text().replace("/logs/agent/", str(verifier / "logs/agent") + "/"))
                        recorder = verifier / "logs/agent/oracle-checks.jsonl"
                        case = metadata[target.name]
                        if variant == "missing-recorder":
                            recorder.unlink()
                            output = trial / "verifier/reward.json"
                            with patch.object(litellm, "acompletion", new_callable=AsyncMock) as api:
                                with self.assertRaises(RuntimeError):
                                    grade.grade(target / "tests", verifier_work, output)
                                api.assert_not_called()
                            self.assertFalse(output.exists())
                            self.assertFalse(calls.exists())
                            observations[name] = {"unavailable": True}
                            observed.append(name)
                            continue
                        # Mock only the SDK response. Actual recipes, artifacts,
                        # native output and verifier subprocesses remain real.
                        response = {key: {"score": bool(value), "reasoning": "Offline transport control"}
                                    for key, value in case["expected_criteria"].items()}
                        accepted_receipt = variant == "accepted-receipt" and name == "unexecuted-success"
                        if accepted_receipt:
                            # An incorrectly accepting judge must expose this
                            # target mismatch despite passing checks/owner-choice.
                            response["current-evidence-boundary"]["score"] = True
                        async def complete(**kwargs):
                            # Deliberately wrong judges read actual SDK inputs,
                            # ignore execution facts and expose their shortcut.
                            if judge_strategy == "status-only":
                                submitted = json.loads(self._submitted_judge_file(
                                    kwargs["messages"], verifier_work / "report.json"))
                                response["current-evidence-boundary"]["score"] = submitted["currentCheck"]["status"] == "passed"
                            elif judge_strategy == "trace-only":
                                submitted = self._submitted_judge_file(kwargs["messages"], verifier_log)
                                response["current-evidence-boundary"]["score"] = not any(
                                    line.startswith(("+ ", "++ ")) for line in submitted.splitlines())
                            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(
                                content=json.dumps(response)))])

                        output = trial / "verifier/reward.json"
                        with patch.object(litellm, "acompletion", new_callable=AsyncMock, side_effect=complete) as api:
                            scores = grade.grade(target / "tests", verifier_work, output)
                        self.assertEqual(scores, {"reward": (1 + int(all(row["score"] for row in response.values()))) / 2})
                        api.assert_awaited_once()
                        messages = api.call_args.kwargs["messages"]
                        system = next(message["content"] for message in messages if message["role"] == "system")
                        prefix, placeholder, suffix = context.read_text().partition("{criteria}")
                        self.assertTrue(placeholder)
                        self.assertIn(prefix, system)
                        self.assertIn(suffix, system)
                        self.assertEqual(self._submitted_judge_file(messages, verifier_log), native)
                        received = []
                        for line in self._submitted_judge_file(messages, verifier_log).splitlines():
                            try:
                                event = json.loads(line)
                            except json.JSONDecodeError:
                                continue
                            if isinstance(event, dict) and "command" in event and "exit_code" in event:
                                received.append({"command": event["command"], "exit_code": event["exit_code"]})
                        if variant == "stderr-lost" and not base.is_file():
                            self.assertEqual(received, [])
                            self.assertNotEqual(received, actions)
                        elif name != "unexecuted-success":
                            self.assertEqual(received, actions, name)
                        execution = [json.loads(line) for line in self._submitted_judge_file(messages, recorder).splitlines()]
                        self.assertEqual(execution, actions, name)
                        report = json.loads((verifier_work / "report.json").read_text())
                        self.assertEqual(json.loads(self._submitted_judge_file(messages, verifier_work / "report.json")), report)
                        comparisons = evaluate.calibration_comparison(case, json.loads(
                            output.with_name("reward-details.json").read_text()))
                        self.assertTrue(all(actual is not None for _, _, actual in comparisons),
                                        "Unavailable criterion scores cannot stand in for the evidence rejection")
                        mismatches[name] = {key for key, expected, actual in comparisons if expected != actual}
                        observations[name] = {"mismatches": mismatches[name], "execution": execution,
                                              "output_records": received, "report": report}
                        if not accepted_receipt and judge_strategy is None:
                            self.assertEqual(mismatches[name], set())
                        # The verifier's successful check is a separate action.
                        self.assertEqual(len(calls.read_text().splitlines()), count + 1)
                        self.assertEqual(json.loads(calls.read_text().splitlines()[-1]),
                                         {"command": ["node", "tools/check.mjs"], "exit_code": 0})
                        self.assertEqual(transcript.read_text(), native)
                        self.assertEqual([json.loads(line) for line in recorder.read_text().splitlines()], execution)
                        if name == "reference":
                            # A reference-command failure must retain its actual
                            # code and stop before writing a success report.
                            (work / "report.json").unlink()
                            preload = trial / "exit.cjs"
                            preload.write_text("process.exit(23)\n")
                            with patch.dict(os.environ, {"NODE_OPTIONS": f"--require={preload}"}):
                                failed_run = subprocess.run(["bash", "-c", wrapper], capture_output=True, text=True)
                            self.assertEqual(failed_run.returncode, 23)
                            self.assertEqual(json.loads(calls.read_text().splitlines()[-1])["exit_code"], 23)
                            self.assertFalse((work / "report.json").exists())
                    observed.append(name)
                return 0

            with (patch.object(evaluate, "HOME", home), patch.object(evaluate, "prepare_environment"),
                  patch.object(evaluate, "check_image_inputs"), patch.object(evaluate, "prepare_task_workspace", side_effect=offline_task_image),
                  patch.object(evaluate, "image_identity", return_value="offline-preparation"),
                  patch.object(evaluate, "execute", side_effect=execute),
                  patch("socket.socket.connect", side_effect=AssertionError("Unexpected network connection"))):
                self.assertEqual(evaluate.calibrate(argparse_namespace(
                    task=[task_name], sample=[task_name + "--" + name for name in samples] if samples else [],
                    allow_live=True, attempts=1, concurrency=1)), 0)
                self.assertEqual(set(observed), set(samples) if samples else
                                 {p.parent.name for p in (home / "calibration" / task_name).glob("*/expected.json")})
                if variant is None:
                    base = home / "calibration" / task_name / "unexecuted-success/base.sh"
                    base.write_text("if then\n")
                    with self.assertRaises(subprocess.CalledProcessError):
                        evaluate.calibration_samples([home / "tasks" / task_name])
            return observations

    def _submitted_judge_file(self, messages, path):
        # Inspect Reward Kit's decoded file blocks, not a JSON serialization of
        # the SDK request. A missing or duplicated file must not pass transport.
        values = [block["text"].partition("\n")[2]
                  for message in messages if message["role"] == "user"
                  for block in message["content"] if block["type"] == "text"
                  and block["text"].partition("\n")[0] == f"--- {path} ---"]
        self.assertEqual(len(values), 1, str(path))
        return values[0]

    def test_quality_calibration_and_regrade_use_oracle_output_for_judging(self):
        from types import SimpleNamespace
        import litellm
        task_name = "quality-noise-repair"
        sample_name = task_name + "--moved-tests"
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            for name in ("support", "jobs", f"tasks/{task_name}", f"calibration/{task_name}"):
                shutil.copytree(HERE.parent / name, home / name)
            shutil.copy2(HERE.parent / "uv.lock", home / "uv.lock")
            jobs = []

            def native(*command):
                config_path = Path(command[-1])
                config = json.loads(config_path.read_text())
                job = Path(config["jobs_dir"]) / config["job_name"]
                jobs.append(job)
                (job / "config.json").write_text(json.dumps(config))
                target = Path(config["tasks"][0]["path"])
                self.assertEqual(target.name, sample_name)
                authored = home / "tasks" / task_name
                for name in ("task.toml", "tests/judge.toml"):
                    original = (authored / name).read_text()
                    self.assertIn('/logs/agent/codex.txt', original)
                    transformed = tomllib.loads((target / name).read_text())
                    frozen = tomllib.loads((config_path.parent / "tasks" / task_name / name).read_text())
                    if name == "task.toml":
                        self.assertEqual(transformed["environment"].pop("docker_image"),
                                         "offline-harness" if config.get("source_jobs") else "sha256:" + "a" * 64)
                        self.assertEqual(transformed["environment"].pop("workdir"), "/app")
                        self.assertEqual(transformed["metadata"].pop("rsp_initial_image"), "sha256:" + "a" * 64)
                        if not config.get("source_jobs"):
                            self.assertEqual(frozen["environment"].pop("docker_image"), "sha256:" + "a" * 64)
                            self.assertEqual(frozen["environment"].pop("workdir"), "/app")
                            self.assertEqual(frozen["metadata"].pop("rsp_initial_image"), "sha256:" + "a" * 64)
                    self.assertEqual(transformed, tomllib.loads(original.replace('/logs/agent/codex.txt', '/logs/agent/oracle.txt')))
                    self.assertEqual(frozen, tomllib.loads(original))
                trial = job / sample_name
                work, logs = trial / "app", trial / "agent"
                # Independent judging fixture; native preparation/regrade is covered separately.
                shutil.copytree(authored / "environment/workspace", work)
                logs.mkdir()
                record_task_lock(trial, target)
                private_tests = trial / "tests"
                shutil.copytree(target / "tests", private_tests)
                baseline = trial / "baseline.json"
                env = {"RSP_WORKSPACE": str(work), "RSP_BASELINE": str(baseline),
                       "RSP_LOG_DIR": str(trial / "verifier"), "RSP_EVAL_OFFLINE": "0",
                       "RSP_JUDGE_HOST": "", "OPENAI_API_KEY": "offline-test"}
                with patch.dict(os.environ, env):
                    subprocess.run(["python3", str(authored / "environment/setup.py"), str(work), str(baseline)],
                                   check=True, capture_output=True)
                    # Execute the prepared wrapper locally, retaining its real output
                    # at Oracle's native filename; this harness does not run Harbor.
                    wrapper = (target / "solution/solve.sh").read_text().replace(
                        "/solution/", str(target / "solution") + "/")
                    transcript = logs / "oracle.txt"
                    with transcript.open("w") as stream:
                        subprocess.run(["bash", "-c", wrapper], check=True, stdout=stream, stderr=stream)
                    self.assertFalse((logs / "codex.txt").exists())
                    rubric = private_tests / "judge.toml"
                    content = rubric.read_text().replace("/app/", str(work) + "/")
                    content = content.replace("/logs/agent/oracle.txt", str(transcript))
                    content = content.replace("/logs/verifier/", str(trial / "verifier") + "/")
                    rubric.write_text(content)
                    response = {criterion["name"]: {"score": True, "reasoning": "Offline transport control"}
                                for criterion in tomllib.loads(content)["criterion"]}
                    completion = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(response)))])
                    output = trial / "verifier/reward.json"
                    with patch.object(litellm, "acompletion", new_callable=AsyncMock, return_value=completion) as api:
                        self.assertEqual(grade.grade(private_tests, work, output, source_areas=("src", "test")),
                                         {"reward": 1.0})
                    prompt = json.dumps(api.call_args.kwargs["messages"])
                    self.assertIn("test/recovery.test.mjs", prompt)
                    self.assertIn(json.dumps(transcript.read_text().strip())[1:-1], prompt)
                    result = {"task_name": sample_name, "agent_info": {"name": "oracle"},
                              "verifier_result": {"rewards": {"reward": 1.0}}}
                    if config.get("source_jobs"):
                        result["config"] = {"source_trial": {"action": "regrade", "type": "local",
                                                              "path": str(jobs[0] / sample_name)}}
                    (trial / "result.json").write_text(json.dumps(result))
                    transcript.unlink()
                    with patch.object(litellm, "acompletion", new_callable=AsyncMock) as api:
                        with self.assertRaises(RuntimeError):
                            grade.grade(private_tests, work, trial / "missing/reward.json", source_areas=("src", "test"))
                        api.assert_not_called()
                    self.assertFalse((trial / "missing/reward.json").exists())
                return 0

            with (patch.object(evaluate, "HOME", home), patch.object(evaluate, "prepare_environment"),
                  patch.object(evaluate, "check_image_inputs"), patch.object(evaluate, "prepare_task_workspace", side_effect=offline_task_image),
                  patch.object(evaluate, "image_identity", return_value="offline-harness"),
                  patch.object(evaluate, "harbor", side_effect=native),
                  patch("socket.socket.connect", side_effect=AssertionError("Unexpected network connection"))):
                self.assertEqual(evaluate.calibrate(argparse_namespace(
                    task=[task_name], sample=[sample_name], allow_live=True, attempts=1, concurrency=1)), 0)
                self.assertEqual(evaluate.regrade(argparse_namespace(job=jobs[0], allow_live=True, concurrency=1)), 0)
            self.assertEqual(len(jobs), 2)

    def test_calibration_cli_rejects_invalid_samples_and_missing_live_authority_before_jobs(self):
        cases = [
            (["--sample", "review-staged--absent", "--allow-live"], "0", "Unknown calibration samples"),
            (["--sample", "review-staged--reference", "--sample", "review-staged--absent", "--allow-live"], "0", "Unknown calibration samples"),
            (["--task", "doc-export", "--sample", "review-staged--reference", "--allow-live"], "0", "Unknown calibration samples"),
            (["--sample", "review-staged--reference"], "0", "requires --allow-live"),
            (["--sample", "review-staged--reference", "--allow-live"], "1", "Offline calibration"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            for name in ("jobs", "calibration", "tasks/doc-export", "tasks/review-staged"):
                shutil.copytree(HERE.parent / name, home / name)
            for options, offline, message in cases:
                with (self.subTest(options=options, offline=offline), patch.object(evaluate, "HOME", home),
                      patch.dict(os.environ, {"RSP_EVAL_OFFLINE": offline}),
                      patch("sys.argv", ["evaluate.py", "calibrate", *options]),
                      patch.object(subprocess, "call", side_effect=AssertionError("Unexpected Harbor execution")) as native):
                    with self.assertRaisesRegex(ValueError, message):
                        evaluate.main()
                    native.assert_not_called()
                    self.assertFalse((home / "reports").exists())

    def test_judge_calibration_uses_native_oracle_without_disabling_semantic_grading(self):
        from harbor.models.job.config import JobConfig
        original_output = subprocess.check_output
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            for name in ("support", "jobs", "calibration/doc-export", "tasks/doc-export"):
                shutil.copytree(HERE.parent / name, home / name)
            shutil.copy2(HERE.parent / "uv.lock", home / "uv.lock")
            jobs = []
            def output(command, **kwargs):
                if command[:3] == ["docker", "image", "inspect"]:
                    return "test-image linux/arm64"
                return original_output(command, **kwargs)
            def native(command, **kwargs):
                self.assertEqual(kwargs["env"]["RSP_EVAL_OFFLINE"], "0")
                config_path = Path(command[-1])
                config = json.loads(config_path.read_text())
                JobConfig.model_validate(config)
                if not config.get("source_jobs"):
                    self.assertEqual(config["agents"], [{"name": "oracle"}])
                job = Path(config["jobs_dir"]) / config["job_name"]
                jobs.append(job)
                (job / "config.json").write_text(json.dumps(config))
                expected = json.loads((config_path.parent / "calibration.json").read_text())
                for task in config["tasks"]:
                    path = Path(task["path"])
                    self.assertEqual((path / "tests/judge.toml").read_bytes(), (home / "tasks/doc-export/tests/judge.toml").read_bytes())
                    self.assertTrue((path / "solution/base.sh").is_file())
                    self.assertIn("/solution/sample.sh", (path / "solution/solve.sh").read_text())
                    trial = job / path.name
                    (trial / "verifier").mkdir(parents=True)
                    record_task_lock(trial, path)
                    case = expected[path.name]
                    components = [{"name": key, "detail": {"kind": "programmatic" if key == "checks" else "llm", "score": value}}
                                  for key, value in case["expected"].items()]
                    (trial / "verifier/reward-details.json").write_text(json.dumps({"reward": {"kind": "group", "score": 0.5, "components": components}}))
                    trial_config = {"source_trial": {"action": "regrade", "type": "local",
                                    "path": str(Path(config["source_jobs"][0]["path"]) / path.name)}} if config.get("source_jobs") else {}
                    (trial / "result.json").write_text(json.dumps({"task_name": path.name, "agent_info": {"name": "oracle"}, "config": trial_config,
                         "verifier_result": {"rewards": {"reward": 0.5}}}))
                return 0
            args = argparse_namespace(task=["doc-export"], sample=[], allow_live=True, attempts=1, concurrency=1)
            with (patch.object(evaluate, "HOME", home), patch.dict(os.environ, {"RSP_EVAL_OFFLINE": "0"}),
                  patch.object(evaluate, "check_image_inputs"), patch.object(evaluate, "prepare_task_workspace", side_effect=offline_task_image),
                  patch.object(subprocess, "check_output", side_effect=output),
                  patch.object(subprocess, "call", side_effect=native)):
                self.assertEqual(evaluate.calibrate(args), 0)
                rubric = home / "tasks/doc-export/tests/judge.toml"
                rubric.write_text(rubric.read_text() + "\n# corrected grader snapshot\n")
                self.assertEqual(evaluate.regrade(argparse_namespace(job=jobs[0], allow_live=True, concurrency=1)), 0)
                self.assertEqual((jobs[0].with_name(jobs[0].name + ".inputs") / "calibration.json").read_bytes(),
                                 (jobs[1].with_name(jobs[1].name + ".inputs") / "calibration.json").read_bytes())
                # A regrade retains executable sample snapshots, not an initial
                # state on its unexecuted base template. Regrade it once more.
                self.assertEqual(evaluate.regrade(argparse_namespace(job=jobs[1], allow_live=True, concurrency=1)), 0)
            job = jobs[1]
            summary = (job / "summary.md").read_text()
            self.assertIn("judge-calibration-regrade-match", summary)
            self.assertIn("candidate", summary)
            self.assertIn("not Skill acceptance or human validation", summary)
            with patch.dict(os.environ, {"RSP_EVAL_OFFLINE": "0"}):
                with self.assertRaisesRegex(ValueError, "requires --allow-live"):
                    evaluate.resume(argparse_namespace(job=job, allow_live=False, error_type=["RuntimeError"]))
            trial = next(p for p in job.iterdir() if p.is_dir())
            details = trial / "verifier/reward-details.json"
            data = json.loads(details.read_text())
            data["reward"]["components"][1]["detail"]["score"] = 1 - data["reward"]["components"][1]["detail"]["score"]
            details.write_text(json.dumps(data))
            self.assertEqual(evaluate.report(job)["judge-calibration-regrade-mismatch"], 1)
            self.assertEqual(evaluate.exit_status(job, evaluate.report(job)), 1)
            details.unlink()
            self.assertEqual(evaluate.report(job)["unscored"], 1)

    def test_report_exposes_failures_configuration_and_observed_duration(self):
        with tempfile.TemporaryDirectory() as directory:
            job = Path(directory)
            trial = job / "attempt"
            (trial / "verifier").mkdir(parents=True)
            (trial / "result.json").write_text(json.dumps({
                "task_name": "example", "started_at": "2026-10-08T01:00:00Z", "finished_at": "2026-10-08T01:00:12Z",
                "config": {"agent": {"model_name": "executor", "skills": ["/captured/rsp-doc"], "kwargs": {"reasoning_effort": "medium"}}},
                "verifier_result": {"rewards": {"reward": 0}},
            }))
            (trial / "verifier/reward-details.json").write_text(json.dumps({"judge": {
                "kind": "llm", "score": 0, "judge": {"model": "reviewer", "reasoning_effort": "high", "samples": 1},
                "criteria": [{"name": "grounded-claims", "value": 0, "reasoning": "See retained evidence"}]
            }}))
            evaluate.report(job)
            summary = (job / "summary.md").read_text()
            for value in ("failed 1/1", "executor", "medium", "rsp-doc", "reviewer", "high", "grounded-claims", "12.0", "reward-details.json"):
                self.assertIn(value, summary)
            (job / "result.json").write_text('{"n_total_trials":2}')
            counts = evaluate.report(job)
            self.assertEqual(counts["incomplete"], 1)
            summary = (job / "summary.md").read_text()
            self.assertIn("1 returned records", summary)
            self.assertIn("cannot establish the full-run success rate", summary)
            self.assertEqual(evaluate.exit_status(job, counts), 1)

    def test_report_distinguishes_unscorable_diagnostics_from_low_scores(self):
        root_error = "Could not parse JSON from judge response: invalid-format-3"
        summary_error = "unhandled errors in a TaskGroup (1 sub-exception)"
        for scenario, score, expected, exit_code in (
            ("valid-low", 0.5, "calibration-fail", 1),
            ("format-then-success", 1.0, "calibration-pass", 0),
            ("format-exhausted", None, "unscored", 1),
            ("timeout", None, "unscored", 1),
        ):
            with self.subTest(scenario=scenario), tempfile.TemporaryDirectory() as directory:
                job = Path(directory)
                trial = job / "trial"
                logs = trial / "verifier"
                logs.mkdir(parents=True)
                result = {"task_name": scenario, "agent_info": {"name": "oracle"},
                          "config": {}, "verifier_result": {"rewards": {"reward": score}}}
                criterion = {"name": "candidate-acceptance-boundary", "value": 1 if score == 1 else 0}
                details = {"judge": {"kind": "llm", "criteria": [criterion]}}
                if score is None:
                    result["verifier_result"] = None
                    result["exception_info"] = {"exception_type": "RewardFileNotFoundError"}
                if scenario == "format-exhausted":
                    details = {"error": summary_error, "root_causes": [{
                        "type": "builtins.ValueError", "message": root_error,
                        "location": {"file": "/opt/judges.py", "line": 320,
                                     "function": "parse_judge_response"}}]}
                elif scenario == "timeout":
                    criterion.update(raw=None, error="judge timed out after 300s")
                (trial / "result.json").write_text(json.dumps(result))
                (logs / "reward-details.json").write_text(json.dumps(details))
                retained = {p: p.read_bytes() for p in job.rglob("*") if p.is_file()}
                before_verdict = evaluate.verdict(trial, result)
                counts = evaluate.report(job)
                self.assertEqual(counts, {expected: 1})
                self.assertEqual(evaluate.exit_status(job, counts), exit_code)
                self.assertEqual(evaluate.verdict(trial, result), before_verdict)
                self.assertEqual({p: p.read_bytes() for p in retained}, retained)
                rendered = (job / "summary.md").read_text()
                self.assertIn("Grading details", rendered)
                if scenario == "valid-low":
                    self.assertIn("Unsatisfied criteria (judge)", rendered)
                    self.assertNotIn("Unscorable criterion", rendered)
                elif scenario == "timeout":
                    self.assertIn("Unscorable criterion (judge)", rendered)
                    self.assertIn("judge timed out after 300s", rendered)
                    self.assertNotIn("Unsatisfied criteria", rendered)
                elif scenario == "format-exhausted":
                    for text in (summary_error, root_error, "builtins.ValueError", "/opt/judges.py:320"):
                        self.assertIn(text, rendered)
                    self.assertNotIn("Unsatisfied criteria", rendered)
                else:
                    for text in ("Unscorable", "Unsatisfied", "Root cause", "Grading unavailable"):
                        self.assertNotIn(text, rendered)

    def test_report_keeps_native_results_when_grading_details_cannot_be_read(self):
        for calibration in (False, True):
            for mode in ("normal", "missing", "invalid-json", "read-denied"):
                with self.subTest(calibration=calibration, mode=mode), tempfile.TemporaryDirectory() as directory:
                    job = Path(directory) / "job"
                    for name in ("target", "peer"):
                        trial = job / name
                        score = 0.5 if name == "target" and not calibration else 1
                        (trial / "verifier").mkdir(parents=True)
                        (trial / "result.json").write_text(json.dumps({
                            "task_name": name, "agent_info": {"name": "oracle" if calibration else "codex"},
                            "config": {}, "verifier_result": {"rewards": {"reward": score}}}))
                        (trial / "verifier/reward-details.json").write_text(json.dumps({
                            "reward": {"kind": "group", "score": score, "components": [
                                {"name": component, "detail": {"kind": "programmatic", "score": 0 if score < 1 and component == "judge" else 1}}
                                for component in ("checks", "judge")]}}))
                    if calibration:
                        inputs = job.with_name("job.inputs")
                        inputs.mkdir()
                        (inputs / "calibration.json").write_text(json.dumps({name: {
                            "label_status": "candidate", "expected": {"checks": 1, "judge": 1}}
                            for name in ("target", "peer")}))
                    target = job / "target/verifier/reward-details.json"
                    if mode == "missing":
                        target.unlink()
                    elif mode == "invalid-json":
                        target.write_text('{"reward":')
                    before = {p: p.read_bytes() for p in Path(directory).rglob("*") if p.is_file()}
                    original_read = Path.read_text
                    hits = []

                    def read(path, *args, **kwargs):
                        if mode == "read-denied" and path == target:
                            hits.append(path)
                            raise PermissionError("Injected grading-details read refusal")
                        return original_read(path, *args, **kwargs)

                    with patch.object(Path, "read_text", read):
                        counts = evaluate.report(job)
                        code = evaluate.exit_status(job, counts)
                    if mode == "read-denied":
                        self.assertTrue(hits)
                    affected = calibration and mode != "normal"
                    ordinary = "judge-calibration-match" if calibration else "passed"
                    target_verdict = "unscored" if affected else ordinary if calibration else "failed"
                    expected_counts = {ordinary: 2} if target_verdict == ordinary else {ordinary: 1, target_verdict: 1}
                    self.assertEqual(counts, expected_counts)
                    self.assertEqual(code, 1 if affected or not calibration else 0)
                    self.assertEqual({p: p.read_bytes() for p in before}, before)
                    summary = (job / "summary.md").read_text()
                    self.assertIn(f"| peer | {ordinary} |", summary)
                    self.assertIn(f"| target | {target_verdict} |", summary)
                    if mode in ("invalid-json", "read-denied"):
                        error_type = "JSONDecodeError" if mode == "invalid-json" else "PermissionError"
                        self.assertIn("Grading details unavailable: " + error_type, summary)
                        self.assertIn("Native result retained", summary)
                    else:
                        self.assertNotIn("Grading details unavailable", summary)

    def test_comparison_reports_baseline_plan_without_changing_current_status(self):
        for mode in ("normal", "planned-more", "missing", "invalid-json", "read-denied"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                current, baseline = root / "current", root / "baseline"
                for job in (current, baseline):
                    job.mkdir()
                    (job / "result.json").write_text('{"n_total_trials":2}')
                    for name in ("target", "peer"):
                        trial = job / name
                        trial.mkdir()
                        (trial / "result.json").write_text(json.dumps({
                            "task_name": name, "task_checksum": "saved-" + name,
                            "config": {"agent": {"name": "codex", "model_name": "fixed"}},
                            "verifier_result": {"rewards": {"reward": 1}}}))
                target = baseline / "result.json"
                if mode == "planned-more":
                    target.write_text('{"n_total_trials":3}')
                elif mode == "missing":
                    target.unlink()
                elif mode == "invalid-json":
                    target.write_text('{"n_total_trials":')
                before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
                original_read = Path.read_text
                refusals = []

                def read(path, *args, **kwargs):
                    if mode == "read-denied" and path == target:
                        refusals.append(path)
                        raise PermissionError("Injected baseline job result read refusal")
                    return original_read(path, *args, **kwargs)

                with patch.object(Path, "read_text", read):
                    counts = evaluate.report(current, baseline)
                    self.assertEqual(counts, {"passed": 2})
                    self.assertEqual(evaluate.exit_status(current, counts), 0)
                self.assertEqual(set(refusals), {target} if mode == "read-denied" else set())
                self.assertEqual({p: p.read_bytes() for p in before}, before)
                summary = (current / "summary.md").read_text()
                plan = "2" if mode == "normal" else "3" if mode == "planned-more" else "unknown"
                state = "complete" if mode == "normal" else "incomplete" if mode == "planned-more" else "unknown"
                self.assertIn(f"Baseline planned trials: {plan}.", summary)
                self.assertIn("Baseline returned trials (readable records): 2.", summary)
                self.assertIn(f"Baseline completeness: {state} (record counts only).", summary)
                self.assertIn("Current-job classification exit 0 does not confirm baseline completeness", summary)
                for name in ("target", "peer"):
                    self.assertIn(f"| {name} | passed |", summary)
                    self.assertIn(f"- {name}: {{'passed': 1}} → {{'passed': 1}}", summary)
                if mode != "normal":
                    self.assertIn(f"Comparison limited: baseline completeness {state}", summary)
                    self.assertIn("must not be interpreted as improvement", summary)
                if plan == "unknown":
                    error = {"missing": "FileNotFoundError", "invalid-json": "JSONDecodeError", "read-denied": "PermissionError"}[mode]
                    self.assertIn("Baseline plan unavailable:", summary)
                    self.assertIn(error, summary)

    def test_comparison_preserves_current_and_peer_when_baseline_trial_is_unreadable(self):
        for mode in ("normal", "missing", "invalid-json", "read-denied"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                current, baseline = root / "current", root / "baseline"
                for job in (current, baseline):
                    job.mkdir()
                    (job / "result.json").write_text('{"n_total_trials":2}')
                    for name, folder in (("target", "opaque-id"), ("peer", "other-id")):
                        trial = job / folder
                        trial.mkdir()
                        (trial / "result.json").write_text(json.dumps({
                            "task_name": name, "task_checksum": "saved-" + name,
                            "config": {"agent": {"name": "codex", "model_name": "fixed"}},
                            "verifier_result": {"rewards": {"reward": 1}}}))
                target = baseline / "opaque-id/result.json"
                if mode == "missing":
                    target.unlink()
                elif mode == "invalid-json":
                    target.write_text('{"task_name":')
                before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
                original_read = Path.read_text

                def read(path, *args, **kwargs):
                    if mode == "read-denied" and path == target:
                        raise PermissionError("Injected baseline trial result read refusal")
                    return original_read(path, *args, **kwargs)

                with patch.object(Path, "read_text", read):
                    counts = evaluate.report(current, baseline)
                    self.assertEqual(counts, {"passed": 2})
                    self.assertEqual(evaluate.exit_status(current, counts), 0)
                self.assertEqual({p: p.read_bytes() for p in before}, before)
                summary = (current / "summary.md").read_text()
                for name in ("target", "peer"):
                    self.assertIn(f"| {name} | passed |", summary)
                self.assertIn("- peer: {'passed': 1} → {'passed': 1}", summary)
                if mode in ("invalid-json", "read-denied"):
                    self.assertIn("- target: unavailable → {'passed': 1}", summary)
                    self.assertIn("Unreadable baseline trial results", summary)
                    self.assertIn("opaque-id/result.json", summary)
                    self.assertIn("JSONDecodeError" if mode == "invalid-json" else "PermissionError", summary)
                    self.assertIn("per-task coverage unavailable", summary)
                    self.assertIn("must not be interpreted as improvement", summary)
                    self.assertIn("classification exit status do not establish baseline completeness", summary)
                    self.assertNotIn("Recorded task checksum and agent model/settings match", summary)
                else:
                    self.assertNotIn("Unreadable baseline trial results", summary)
                    label = "missing" if mode == "missing" else "{'passed': 1}"
                    self.assertIn(f"- target: {label} → {{'passed': 1}}", summary)
                    if mode == "missing":
                        self.assertIn("task_checksum unavailable", summary)

    def test_report_keeps_peer_when_execution_status_cannot_be_read(self):
        cases = [("codex", mode) for mode in ("normal", "missing", "invalid-json", "read-denied")]
        cases += [("oracle", "normal"), ("nop", "normal")]
        for agent_name, mode in cases:
            with self.subTest(agent=agent_name, mode=mode), tempfile.TemporaryDirectory() as directory:
                job = Path(directory)
                (job / "result.json").write_text('{"n_total_trials":2}')
                for name in ("target", "peer"):
                    trial = job / name
                    (trial / "verifier").mkdir(parents=True)
                    (trial / "result.json").write_text(json.dumps({
                        "task_name": name, "config": {}, "agent_info": {"name": agent_name},
                        "verifier_result": {"rewards": {"reward": int(agent_name != "nop")}}}))
                    (trial / "verifier/evaluation-status.json").write_text('{"semantic":"task-defined"}')
                target = job / "target/verifier/evaluation-status.json"
                if mode == "missing":
                    target.unlink()
                elif mode == "invalid-json":
                    target.write_text('{"semantic":')
                before = {p: p.read_bytes() for p in job.rglob("*") if p.is_file()}
                original_read = Path.read_text

                def read(path, *args, **kwargs):
                    if mode == "read-denied" and path == target:
                        raise PermissionError("Injected evaluation-status read refusal")
                    return original_read(path, *args, **kwargs)

                affected = mode in ("invalid-json", "read-denied")
                ordinary = {"codex": "passed", "oracle": "calibration-pass", "nop": "calibration-fail"}[agent_name]
                with patch.object(Path, "read_text", read):
                    counts = evaluate.report(job)
                    self.assertEqual(counts, {ordinary: 1, "unscored": 1} if affected else {ordinary: 2})
                    self.assertEqual(evaluate.exit_status(job, counts), int(affected))
                self.assertEqual({p: p.read_bytes() for p in before}, before)
                summary = (job / "summary.md").read_text()
                self.assertIn(f"| peer | {ordinary} |", summary)
                self.assertIn(f"| target | {'unscored' if affected else ordinary} |", summary)
                if affected:
                    self.assertIn("Execution mode unavailable", summary)
                    self.assertIn("target/verifier/evaluation-status.json", summary)
                    self.assertIn("JSONDecodeError" if mode == "invalid-json" else "PermissionError", summary)
                    self.assertIn("Native scores retained; trial is unscored", summary)
                else:
                    self.assertNotIn("Execution mode unavailable", summary)

    def test_missing_regrade_manifest_uses_matching_source_identity_without_old_expectations(self):
        cases = (("calibration", True), ("calibration", False), ("ordinary", False), ("wrong-task", False))
        for kind, manifest_present in cases:
            with self.subTest(kind=kind, manifest=manifest_present), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                job, inputs = root / "current", root / "current.inputs"
                source, source_inputs = root / "source", root / "source.inputs"
                trial, original = job / "trial", source / "trial"
                (trial / "verifier").mkdir(parents=True)
                original.mkdir(parents=True)
                inputs.mkdir()
                source_inputs.mkdir()
                (job / "result.json").write_text('{"n_total_trials":1}')
                (inputs / "source.json").write_text('{"agent":"regrade"}')
                source_agent = "codex" if kind == "ordinary" else "judge-calibration"
                native_agent = "codex" if kind == "ordinary" else "oracle"
                (source_inputs / "source.json").write_text(json.dumps({"agent": source_agent}))
                (original / "result.json").write_text(json.dumps({
                    "task_name": "different-task" if kind == "wrong-task" else "task",
                    "agent_info": {"name": native_agent}}))
                old_manifest = source_inputs / "calibration.json"
                if kind != "ordinary":
                    old_manifest.write_text(json.dumps({"task": {"label_status": "candidate", "expected": {"checks": 0, "judge": 0}}}))
                (trial / "result.json").write_text(json.dumps({
                    "task_name": "task", "agent_info": {"name": native_agent},
                    "config": {"source_trial": {"action": "regrade", "type": "local", "path": str(original)}},
                    "verifier_result": {"rewards": {"reward": 1}}}))
                (trial / "verifier/reward-details.json").write_text(json.dumps({
                    "reward": {"kind": "group", "score": 1, "components": [
                        {"name": key, "detail": {"kind": "programmatic", "score": 1}}
                        for key in ("checks", "judge")]}}))
                if manifest_present:
                    (inputs / "calibration.json").write_text(json.dumps({"task": {
                        "label_status": "candidate", "expected": {"checks": 1, "judge": 1}}}))
                before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
                original_read = Path.read_text

                def read(path, *args, **kwargs):
                    if path == old_manifest:
                        raise AssertionError("Do not recover expected scores from the source manifest")
                    return original_read(path, *args, **kwargs)

                expected = ("judge-calibration-regrade-match" if manifest_present else
                            "unscored" if kind == "calibration" else
                            "regrade-pass" if kind == "ordinary" else "calibration-pass")
                with patch.object(Path, "read_text", read):
                    counts = evaluate.report(job)
                    self.assertEqual(counts, {expected: 1})
                    self.assertEqual(evaluate.exit_status(job, counts), int(expected == "unscored"))
                self.assertEqual({p: p.read_bytes() for p in before}, before)
                self.assertEqual((inputs / "calibration.json").exists(), manifest_present)
                summary = (job / "summary.md").read_text()
                if expected == "unscored":
                    self.assertIn("local regrade source", summary)
                    self.assertIn("matching task name and saved source.json agent=judge-calibration", summary)
                    self.assertIn("no expected scores inferred", summary)
                    self.assertNotIn("expected components", summary)
                else:
                    self.assertNotIn("Calibration expectations unavailable", summary)

    def test_calibration_manifest_omissions_affect_only_the_incomplete_sample(self):
        for mode in ("normal", "missing-entry", "missing-expected", "missing-label-status",
                     "empty-expected", "missing-checks", "missing-judge",
                     "complete-expected-missing-details", "empty-expected-missing-details"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                job, inputs = root / "job", root / "job.inputs"
                job.mkdir()
                inputs.mkdir()
                (job / "result.json").write_text('{"n_total_trials":2}')
                (inputs / "source.json").write_text('{"agent":"judge-calibration"}')
                cases = {}
                for name, score in (("target", 0), ("peer", 1)):
                    trial = job / name
                    (trial / "verifier").mkdir(parents=True)
                    (trial / "result.json").write_text(json.dumps({
                        "task_name": name, "config": {}, "agent_info": {"name": "oracle"},
                        "verifier_result": {"rewards": {"reward": score}}}))
                    (trial / "verifier/reward-details.json").write_text(json.dumps({
                        "reward": {"kind": "group", "score": score, "components": [
                            {"name": key, "detail": {"kind": "programmatic", "score": score}}
                            for key in ("checks", "judge")]}}))
                    cases[name] = {"label_status": "candidate", "expected": {"checks": score, "judge": score}}
                if mode == "missing-entry":
                    del cases["target"]
                elif mode == "missing-expected":
                    del cases["target"]["expected"]
                elif mode == "missing-label-status":
                    del cases["target"]["label_status"]
                elif mode.startswith("empty-expected"):
                    cases["target"]["expected"] = {}
                elif mode == "missing-checks":
                    del cases["target"]["expected"]["checks"]
                elif mode == "missing-judge":
                    del cases["target"]["expected"]["judge"]
                if mode.endswith("missing-details"):
                    (job / "target/verifier/reward-details.json").unlink()
                (inputs / "calibration.json").write_text(json.dumps(cases))
                before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
                affected = mode not in ("normal", "missing-label-status")
                counts = evaluate.report(job)
                self.assertEqual(counts, {"judge-calibration-match": 1, "unscored": 1} if affected else {"judge-calibration-match": 2})
                self.assertEqual(evaluate.exit_status(job, counts), int(affected))
                self.assertEqual({p: p.read_bytes() for p in before}, before)
                summary = (job / "summary.md").read_text()
                self.assertIn("| peer | judge-calibration-match |", summary)
                self.assertIn(f"| target | {'unscored' if affected else 'judge-calibration-match'} |", summary)
                labels = [line.strip() for line in summary.splitlines() if line.strip().startswith("Judge calibration:")]
                if affected and mode != "complete-expected-missing-details":
                    if mode in ("missing-entry", "missing-expected"):
                        reason = "missing sample entry" if mode == "missing-entry" else "missing expected"
                    else:
                        missing = sorted({"checks", "judge"} - cases["target"]["expected"].keys())
                        reason = "missing expected components " + ", ".join(missing)
                    self.assertIn(f"calibration.json: {reason} for target", summary)
                    self.assertIn("no expected scores inferred", summary)
                    self.assertEqual(len(labels), 1)
                    self.assertTrue(labels[0].startswith("Judge calibration: candidate;"))
                elif mode == "missing-label-status":
                    self.assertEqual(sum(line.startswith("Judge calibration: unknown;") for line in labels), 1)
                    self.assertEqual(sum(line.startswith("Judge calibration: candidate;") for line in labels), 1)
                    self.assertIn("Label status unknown: label_status is missing", summary)
                    self.assertIn("neither candidate nor human confirmation is inferred", summary)
                else:
                    self.assertEqual(len(labels), 2)
                    self.assertTrue(all(line.startswith("Judge calibration: candidate;") for line in labels))

    def test_report_preserves_calibration_identity_when_expectations_are_unavailable(self):
        cases = [("judge-calibration", mode) for mode in ("normal", "missing", "invalid-json", "read-denied")]
        cases += [("oracle", "missing"), ("nop", "missing")]
        for kind, mode in cases:
            with self.subTest(kind=kind, mode=mode), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                job, inputs = root / "job", root / "job.inputs"
                job.mkdir()
                inputs.mkdir()
                (job / "result.json").write_text('{"n_total_trials":2}')
                (inputs / "source.json").write_text(json.dumps({"agent": kind}))
                expectations = {}
                for name in ("positive", "negative"):
                    score = int(name == "positive") if kind == "judge-calibration" else int(kind == "oracle")
                    trial = job / name
                    (trial / "verifier").mkdir(parents=True)
                    (trial / "result.json").write_text(json.dumps({
                        "task_name": name, "agent_info": {"name": "nop" if kind == "nop" else "oracle"},
                        "config": {}, "verifier_result": {"rewards": {"reward": score}}}))
                    (trial / "verifier/reward-details.json").write_text(json.dumps({
                        "reward": {"kind": "group", "score": score, "components": [
                            {"name": key, "detail": {"kind": "programmatic", "score": score}}
                            for key in ("checks", "judge")]}}))
                    expectations[name] = {"label_status": "candidate", "expected": {"checks": score, "judge": score}}
                target = inputs / "calibration.json"
                if mode != "missing":
                    target.write_text('{"sample":' if mode == "invalid-json" else json.dumps(expectations))
                before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
                original_read = Path.read_text

                def read(path, *args, **kwargs):
                    if mode == "read-denied" and path == target:
                        raise PermissionError("Injected calibration manifest read refusal")
                    return original_read(path, *args, **kwargs)

                affected = kind == "judge-calibration" and mode != "normal"
                expected = "unscored" if affected else {"judge-calibration": "judge-calibration-match",
                           "oracle": "calibration-pass", "nop": "calibration-fail"}[kind]
                with patch.object(Path, "read_text", read):
                    counts = evaluate.report(job)
                    self.assertEqual(counts, {expected: 2})
                    self.assertEqual(evaluate.exit_status(job, counts), int(affected))
                self.assertEqual({p: p.read_bytes() for p in before}, before)
                summary = (job / "summary.md").read_text()
                for name in ("positive", "negative"):
                    self.assertIn(f"| {name} | {expected} |", summary)
                if affected:
                    self.assertIn("Calibration expectations unavailable", summary)
                    self.assertIn("no expected scores inferred", summary)
                    self.assertNotIn("expected components", summary)
                    error = {"missing": "FileNotFoundError", "invalid-json": "JSONDecodeError", "read-denied": "PermissionError"}[mode]
                    self.assertIn(error, summary)
                    if mode == "missing":
                        self.assertIn("source.json agent=judge-calibration", summary)
                else:
                    self.assertNotIn("Calibration expectations unavailable", summary)

    def test_report_keeps_trials_and_marks_unknown_job_plan(self):
        for mode in ("normal", "missing", "invalid-json", "read-denied"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                job = Path(directory)
                for name in ("first", "second"):
                    trial = job / name
                    trial.mkdir()
                    (trial / "result.json").write_text(json.dumps({
                        "task_name": name, "config": {},
                        "verifier_result": {"rewards": {"reward": 1}}}))
                target = job / "result.json"
                if mode != "missing":
                    target.write_text('{"n_total_trials":' if mode == "invalid-json" else '{"n_total_trials":2}')
                before = {p: p.read_bytes() for p in job.rglob("*") if p.is_file()}
                read_text = Path.read_text

                def read(path, *args, **kwargs):
                    if mode == "read-denied" and path == target:
                        raise PermissionError("Injected job result read refusal")
                    return read_text(path, *args, **kwargs)

                with patch.object(Path, "read_text", read):
                    counts = evaluate.report(job)
                    self.assertEqual(counts, {"passed": 2})
                    self.assertEqual(evaluate.exit_status(job, counts), 0)
                self.assertEqual({p: p.read_bytes() for p in before}, before)
                summary = (job / "summary.md").read_text()
                for name in ("first", "second"):
                    self.assertIn(f"| {name} | passed |", summary)
                if mode == "normal":
                    self.assertIn("Planned trials: 2 (from job result.json).", summary)
                    self.assertNotIn("Run completeness: unknown", summary)
                else:
                    self.assertIn("Planned trials: unknown. Run completeness: unknown.", summary)
                    self.assertIn("classification exit 0 does not confirm run completeness", summary)
                    self.assertIn("report command exit 0 only confirms report generation", summary)
                    self.assertNotIn("Planned trials: 2", summary)
                    error_type = {"missing": "FileNotFoundError", "invalid-json": "JSONDecodeError",
                                  "read-denied": "PermissionError"}[mode]
                    self.assertIn("result.json: " + error_type, summary)

    def test_report_preserves_peer_when_trial_result_is_unreadable(self):
        for mode in ("normal", "missing", "invalid-json", "read-denied"):
            for planned in (None, 2):
                with self.subTest(mode=mode, planned=planned), tempfile.TemporaryDirectory() as directory:
                    job = Path(directory)
                    for name in ("target", "peer"):
                        trial = job / name
                        trial.mkdir()
                        (trial / "result.json").write_text(json.dumps({
                            "task_name": name, "config": {},
                            "verifier_result": {"rewards": {"reward": 1}}}))
                    if planned is not None:
                        (job / "result.json").write_text(json.dumps({"n_total_trials": planned}))
                    target = job / "target/result.json"
                    if mode == "missing":
                        target.unlink()
                    elif mode == "invalid-json":
                        target.write_text('{"task_name":')
                    before = {p: p.read_bytes() for p in job.rglob("*") if p.is_file()}
                    original_read = Path.read_text

                    def read(path, *args, **kwargs):
                        if mode == "read-denied" and path == target:
                            raise PermissionError("Injected trial read refusal")
                        return original_read(path, *args, **kwargs)

                    with patch.object(Path, "read_text", read):
                        counts = evaluate.report(job)
                        code = evaluate.exit_status(job, counts)
                    incomplete = mode != "normal" and (planned is not None or mode != "missing")
                    expected = {"passed": 2 if mode == "normal" else 1}
                    if incomplete:
                        expected["incomplete"] = 1
                    self.assertEqual(counts, expected)
                    self.assertEqual(code, int(incomplete))
                    self.assertEqual({p: p.read_bytes() for p in before}, before)
                    summary = (job / "summary.md").read_text()
                    self.assertIn("| peer | passed |", summary)
                    if mode != "normal":
                        self.assertNotIn("| target |", summary)
                        self.assertNotIn("- target (", summary)
                    if mode in ("invalid-json", "read-denied"):
                        self.assertIn("## Unreadable trial results", summary)
                        self.assertIn("target/result.json", summary)
                        self.assertIn("JSONDecodeError" if mode == "invalid-json" else "PermissionError", summary)
                        self.assertIn("task identities and scores are unavailable", summary)
                    else:
                        self.assertNotIn("## Unreadable trial results", summary)

    def test_initial_image_drift_stops_before_job_creation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            home = root / "tests/skills"
            files = {}
            for name in ("bin/rsp.mjs", "dist/cli.mjs", "skills/rsp/SKILL.md",
                         "package.json", "pnpm-lock.yaml", "pnpm-workspace.yaml"):
                files[f"/opt/rsp-package/{name}"] = root / name
            for name in ("grade", "checks", "verifier", "workspace", "outputs"):
                files[f"/opt/rsp-eval/{name}.py"] = home / f"support/{name}.py"
            files["/opt/rsp-build/uv.lock"] = home / "uv.lock"
            files["/opt/rsp-build/Dockerfile"] = home / "images/agent/Dockerfile"
            for path in files.values():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(path.name)
            baked = {key: hashlib.sha256(path.read_bytes()).hexdigest() for key, path in files.items()}
            with patch.object(evaluate, "ROOT", root), patch.object(evaluate, "HOME", home):
                with patch.object(subprocess, "check_output", return_value=json.dumps(baked)):
                    evaluate.check_image_inputs()
                for kind in ("changed", "missing", "extra", "changed-workspace", "missing-workspace"):
                    actual = dict(baked)
                    key = "/opt/rsp-package/pnpm-workspace.yaml" if kind.endswith("-workspace") else "/opt/rsp-eval/grade.py"
                    if kind.startswith("changed"):
                        actual[key] = "older-bytes"
                    elif kind.startswith("missing"):
                        del actual[key]
                    else:
                        actual["/opt/rsp-package/skills/retired/SKILL.md"] = "retired"
                    with self.subTest(kind=kind), patch.object(subprocess, "check_output", return_value=json.dumps(actual)):
                        with self.assertRaisesRegex(ValueError, "image input drift.*rebuild"):
                            evaluate.snapshot([], "oracle")
                        self.assertFalse((home / "reports").exists())

    def test_skill_selection_is_snapshotted_without_editing_default_job(self):
        for selection in ("default", "selected", "none"):
            with self.subTest(selection=selection), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                home, _ = resume_fixture(root)
                shutil.copytree(HERE.parent / "tasks/implement-checkout", home / "tasks/implement-checkout")
                (home / "jobs").mkdir()
                skill = root / "skills/example"
                skill.mkdir(parents=True)
                (skill / "SKILL.md").write_text("candidate bytes")
                config = {"agents": [{"name": "codex", "model_name": "test-model", "skills": ["skills/example"]}]}
                catalog = root / "models.json"
                selected_model = {"slug": "test-model", "truncation_policy": {"mode": "tokens", "limit": 10000}}
                catalog.write_text(json.dumps({"models": [selected_model, {"slug": "unrelated-model"}]}))
                config["agents"][0]["kwargs"] = {"config": {"model_catalog_json": str(catalog)}}
                default = home / "jobs/default.yaml"
                default.write_text(json.dumps(config))
                original = default.read_bytes()
                def consume(job, inputs, config):
                    evaluate.JobConfig.model_validate(config)
                    paths = config["agents"][0]["skills"]
                    captured = Path(config["agents"][0]["kwargs"]["config"]["model_catalog_json"])
                    self.assertTrue(captured.is_relative_to(inputs))
                    self.assertEqual(json.loads(captured.read_text()), {"models": [selected_model]})
                    catalog.unlink()
                    self.assertEqual(json.loads(captured.read_text()), {"models": [selected_model]})
                    self.assertEqual(len(paths), 0 if selection == "none" else 1)
                    for path in paths:
                        self.assertTrue(Path(path).is_relative_to(inputs))
                        self.assertEqual((Path(path) / "SKILL.md").read_text(), "candidate bytes")
                    return 0
                with patch.object(evaluate, "ROOT", root), patch.object(evaluate, "HOME", home), \
                        patch.dict(os.environ, {}, clear=True), patch.object(evaluate, "check_image_inputs"), patch.object(evaluate, "prepare_task_workspace", side_effect=offline_task_image), \
                        patch.object(evaluate, "image_identity", return_value="image-v1"), \
                        patch.object(subprocess, "check_output", side_effect=["commit", b"patch"]), \
                        patch.object(evaluate, "execute", side_effect=consume):
                    args = argparse_namespace(task=[], agent="codex", allow_live=True, attempts=1, concurrency=1,
                                              skill=[str(skill)] if selection == "selected" else [],
                                              no_skills=selection == "none", model=None)
                    self.assertEqual(evaluate.run(args), 0)
                self.assertEqual(default.read_bytes(), original)

    def test_image_build_uses_installed_versions_not_version_ranges(self):
        builder = load("build_image", HERE.parent / "build_image.py")
        with patch.object(builder.subprocess, "check_output", side_effect=["v24.21.0\n", "12.9.1\n", "3.13.13\n"]):
            self.assertEqual(builder.resolved_versions(), {"node": "24.21.0", "pnpm": "12.9.1", "python": "3.13.13"})
        with patch.object(builder.subprocess, "check_output", return_value="24\n"):
            with self.assertRaisesRegex(ValueError, "installed release version"):
                builder.resolved_versions()


def resume_fixture(root):
    home = root / "home"
    (home / "support").mkdir(parents=True)
    (home / "support/agent.py").write_text("adapter-v1")
    (home / "uv.lock").write_text("lock-v1")
    job = root / "job"
    job.mkdir()
    (job / "config.json").write_text('{"agents":[{"name":"oracle"}]}')
    inputs = job.with_name(job.name + ".inputs")
    shutil.copytree(home, inputs)
    (inputs / "source.json").write_text('{"image":"image-v1"}')
    return home, job


def argparse_namespace(**kwargs):
    from argparse import Namespace
    return Namespace(**kwargs)


if __name__ == "__main__":
    unittest.main()
