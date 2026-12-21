import os
import sys

# Determine the absolute path of the project root directory
_root_dir = os.path.abspath(os.path.dirname(__file__))
_src_dir = os.path.join(_root_dir, "src")

# Ensure src and its sub-packages are on sys.path for convenient imports
for _path in [
    _src_dir,
    os.path.join(_src_dir, "grammar"),
    os.path.join(_src_dir, "grammar", "gen"),
    os.path.join(_src_dir, "astgen"),
    os.path.join(_src_dir, "checker"),
    os.path.join(_src_dir, "codegen"),
    os.path.join(_src_dir, "utils"),
]:
    if os.path.isdir(_path) and _path not in sys.path:
        sys.path.append(_path)

from compiler import (  # noqa: E402
    CheckResult,
    RunResult,
    check_mirust,
    check_mirust_file,
    run_mirust,
    run_mirust_file,
)

__all__ = [
    "CheckResult",
    "RunResult",
    "check_mirust",
    "check_mirust_file",
    "run_mirust",
    "run_mirust_file",
]
