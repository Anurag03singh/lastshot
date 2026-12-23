"""Release and CI topology checks owned by the Python SDK lane."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]


def test_sdk_release_is_manual_and_lastshot_release_triggered() -> None:
    package = (_ROOT / "sdks/python/pyproject.toml").read_text(encoding="utf-8")
    workflow = (_ROOT / ".github/workflows/release-python.yml").read_text(encoding="utf-8")
    lastshot_workflow = (_ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    assert "workflow_dispatch:" in workflow
    assert "workflow_call:" not in workflow
    assert 'name = "the-open-engine-lastshot"' in package
    assert "glob(f'the_open_engine_lastshot-{version}-py3-none-*.whl')" in workflow
    assert 'lastshot_tag="v$LASTSHOT_VERSION"' in workflow
    assert 'sdk_tag="lastshot-python-v${LASTSHOT_VERSION}_${SDK_REVISION}"' in workflow
    assert 'package_version="${LASTSHOT_VERSION}.post${SDK_REVISION}"' in workflow
    release_targets = json.loads(
        (_ROOT / "distribution/lastshot-targets.json").read_text(encoding="utf-8")
    )
    targets = {entry["target"] for entry in release_targets}
    assert workflow.count("wheel-platform:") == len(targets)
    assert all(f"- target: {target}" in workflow for target in targets)
    assert "--pattern SHA256SUMS" in workflow
    assert "checksum mismatch for {archive}" in workflow
    assert '[[ "$reported_version" == "lastshot $LASTSHOT_VERSION" ]]' in workflow
    assert '[[ "$restic_version" == "restic 0.19.1 compiled with "* ]]' in workflow
    assert 'echo "LASTSHOT_RESTIC_BINARY=$restic_path"' in workflow
    assert "pypa/gh-action-pypi-publish@" in workflow
    assert "python-sdk-release:" in lastshot_workflow
    assert "inputs[sdk_revision]=1" in lastshot_workflow
    assert "actions/workflows/release-python.yml/dispatches" in lastshot_workflow
    assert 'gh run watch "$run_id" --exit-status' in lastshot_workflow
    assert "uses: ./.github/workflows/release-python.yml" not in lastshot_workflow


def test_python_ci_is_selected_without_native_for_sdk_only_changes() -> None:
    workflow = (_ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    script = """
const { classifyPaths } = require('./.github/ci-path-classifier');
process.stdout.write(JSON.stringify(classifyPaths(['sdks/python/src/lastshot/client.py'])));
"""
    classified = json.loads(
        subprocess.run(
            ["node", "-e", script],
            cwd=_ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
    )
    assert {lane: classified[lane] for lane in ("native", "python", "tooling", "npm", "docs")} == {
        "native": False,
        "python": True,
        "tooling": False,
        "npm": False,
        "docs": True,
    }
    assert "python-check:" in workflow
    assert "needs.classify.outputs.python == 'true'" in workflow
