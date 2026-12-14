"""Bind Harbor's Codex agent to the selected catalog and recorded executor tree."""
from pathlib import Path
import json
import tempfile

from tests.skills.support.usage import session_usage

from harbor.agents.installed.codex import Codex
from harbor.models.trajectories.final_metrics import FinalMetrics


class RoutedCodex(Codex):
    _post_run_usage = None

    def convert_trajectory(self, logs_dir):
        usage = self._post_run_usage or session_usage(logs_dir)
        if not usage["sessions"]:
            return None
        trajectory = self._convert_executor_tree(logs_dir, usage)
        if trajectory is None:
            return None
        metrics = trajectory.final_metrics
        total = usage["total"] or {}
        if not total or metrics is None or (
            metrics.total_prompt_tokens != total["input_tokens"]
            or metrics.total_cached_tokens != total["cached_input_tokens"]
            or metrics.total_completion_tokens != total["output_tokens"]
        ):
            trajectory.final_metrics = FinalMetrics(
                total_steps=len(trajectory.steps),
                total_prompt_tokens=total.get("input_tokens"),
                total_cached_tokens=total.get("cached_input_tokens"),
                total_completion_tokens=total.get("output_tokens"),
            )
        return trajectory

    def _convert_executor_tree(self, logs_dir, usage):
        if not usage["unattributed_sessions"]:
            return super().convert_trajectory(logs_dir)
        with tempfile.TemporaryDirectory() as directory:
            sessions = Path(directory) / "sessions"
            sessions.mkdir()
            for index, session in enumerate(usage["sessions"]):
                (sessions / f"{index}.jsonl").symlink_to(Path(session["path"]).resolve())
            return super().convert_trajectory(Path(directory))

    def populate_context_post_run(self, context):
        usage = self._post_run_usage = session_usage(self.logs_dir)
        try:
            super().populate_context_post_run(context)
        finally:
            self._post_run_usage = None
        (self.logs_dir / "executor-usage.json").write_text(json.dumps(usage, indent=2) + "\n")

    async def _upload_effective_config(self, environment, config, remote_path):
        # Harbor uploads config.toml, but not files referenced by that config.
        # The runner has already retained the selected model in immutable inputs.
        if catalog := config.get("model_catalog_json"):
            remote_catalog = self._REMOTE_CODEX_HOME / "models.json"
            await environment.upload_file(Path(catalog), remote_catalog.as_posix())
            config = {**config, "model_catalog_json": remote_catalog.as_posix()}
        await super()._upload_effective_config(environment, config, remote_path)
