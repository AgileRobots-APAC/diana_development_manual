#!/usr/bin/env python3
"""Thin wrapper: run theme/tools/build_versioned_site.py against this project.

Releases before 1.2.0 still contain the old, unpublished Jazzy chapter, so their builds
hide it. The development build and releases from 1.2.0 on publish Jazzy.
"""
import os
import re
import runpy
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIRST_JAZZY_RELEASE = (1, 2, 0)
_real_run = subprocess.run


def _hides_jazzy(version_id: str) -> bool:
    match = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", version_id)
    return bool(match) and tuple(map(int, match.groups())) < FIRST_JAZZY_RELEASE


def _run(command, *args, **kwargs):
    env = kwargs.get("env")
    if env is not None and command == ["./scripts/build_docs.sh"]:
        env = dict(env)
        if _hides_jazzy(env.get("DIANA_DOCS_VERSION", "")):
            env["DIANA_BUILD_ROS2_JAZZY"] = "0"
        kwargs["env"] = env
    return _real_run(command, *args, **kwargs)


subprocess.run = _run
os.environ.setdefault("AGILE_DOCS_ROOT", str(ROOT))
sys.argv[0] = str(ROOT / "theme" / "tools" / "build_versioned_site.py")
runpy.run_path(sys.argv[0], run_name="__main__")
