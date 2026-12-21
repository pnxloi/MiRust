"""
MiRust Compiler Engine API.

Provides clean, deterministic entry points for checking and executing MiRust
source code (both strings and `.mr` files):
  - check_mirust(code) -> CheckResult
  - run_mirust(code, timeout=5.0) -> RunResult
  - check_mirust_file(path) -> CheckResult
  - run_mirust_file(path, timeout=5.0) -> RunResult
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from typing import Any, Dict, Optional, Tuple


_SRC_DIR = os.path.dirname(os.path.abspath(__file__))
_RUNTIME_DIR = os.path.join(_SRC_DIR, "runtime")
_CODEGEN_LOCK = threading.Lock()


def _ensure_src_on_path() -> None:
    """Ensure MiRust's src directory and subpackages are importable."""
    for path in (
        _SRC_DIR,
        os.path.join(_SRC_DIR, "grammar"),
        os.path.join(_SRC_DIR, "grammar", "gen"),
        os.path.join(_SRC_DIR, "astgen"),
        os.path.join(_SRC_DIR, "checker"),
        os.path.join(_SRC_DIR, "codegen"),
        os.path.join(_SRC_DIR, "utils"),
    ):
        if os.path.isdir(path) and path not in sys.path:
            sys.path.insert(0, path)


_ensure_src_on_path()

from antlr4 import CommonTokenStream, InputStream  # noqa: E402
from antlr4.error.ErrorListener import ErrorListener  # noqa: E402
from astgen.ASTGenerator import ASTGenerator  # noqa: E402
from checker.StaticChecker import StaticChecker  # noqa: E402
from checker.StaticError import StaticError  # noqa: E402
from codegen.CodeGen import CodeGenerator  # noqa: E402
from grammar.gen.MiRustLexer import MiRustLexer  # noqa: E402
from grammar.gen.MiRustParser import MiRustParser  # noqa: E402
from utils.lexerror import (  # noqa: E402
    ErrorToken,
    IllegalEscape,
    UnClosedComment,
    UncloseString,
)


@dataclass
class CheckResult:
    """Structured result of checking MiRust code (lexing, parsing, static semantics)."""

    ok: bool
    stage: str
    error: Optional[str] = None
    error_type: Optional[str] = None
    line: Optional[int] = None
    column: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class RunResult:
    """Structured result of compiling and running MiRust code on the JVM."""

    ok: bool
    stage: str
    stdout: str = ""
    stderr: str = ""
    error: Optional[str] = None
    error_type: Optional[str] = None
    line: Optional[int] = None
    column: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class _SyntaxErrorListener(ErrorListener):
    def __init__(self) -> None:
        super().__init__()
        self.error_message: Optional[str] = None
        self.line: Optional[int] = None
        self.column: Optional[int] = None

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e) -> None:
        if self.error_message is None:
            symbol_text = offendingSymbol.text if offendingSymbol is not None else ""
            self.line = line
            self.column = column
            self.error_message = (
                f"Syntax error on line {line}, col {column} near '{symbol_text}': {msg}"
            )


def _parse_and_check(code: str) -> Tuple[CheckResult, Any]:
    """Run Lexer -> Parser -> ASTGenerator -> StaticChecker and return (CheckResult, AST)."""
    try:
        input_stream = InputStream(code)
        lexer = MiRustLexer(input_stream)
        lexer.removeErrorListeners()

        token_stream = CommonTokenStream(lexer)
        parser = MiRustParser(token_stream)
        parser.removeErrorListeners()

        error_listener = _SyntaxErrorListener()
        parser.addErrorListener(error_listener)

        tree = parser.program()
        if error_listener.error_message is not None:
            return (
                CheckResult(
                    ok=False,
                    stage="parser",
                    error=error_listener.error_message,
                    error_type="SyntaxError",
                    line=error_listener.line,
                    column=error_listener.column,
                ),
                None,
            )
    except (ErrorToken, UncloseString, IllegalEscape, UnClosedComment) as err:
        return (
            CheckResult(
                ok=False,
                stage="lexer",
                error=err.message,
                error_type=type(err).__name__,
                line=err.line,
            ),
            None,
        )

    try:
        ast = ASTGenerator().visit(tree)
    except Exception as err:
        return (
            CheckResult(
                ok=False,
                stage="ast",
                error=str(err),
                error_type=type(err).__name__,
            ),
            None,
        )

    try:
        StaticChecker(ast).check()
    except StaticError as err:
        return (
            CheckResult(
                ok=False,
                stage="checker",
                error=str(err),
                error_type=type(err).__name__,
            ),
            None,
        )

    return CheckResult(ok=True, stage="ok"), ast


def _terminate_process_tree(proc: subprocess.Popen) -> None:
    """Terminate a subprocess and all of its child processes (important for Windows java shims)."""
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
            capture_output=True,
            check=False,
        )
    else:
        try:
            os.killpg(os.getpgid(proc.pid), 9)
        except OSError:
            proc.kill()


def _ensure_io_runtime() -> None:
    """Compile io.java to io.class if io.class does not exist yet."""
    io_java = os.path.join(_RUNTIME_DIR, "io.java")
    io_class = os.path.join(_RUNTIME_DIR, "io.class")
    if not os.path.exists(io_class):
        proc = subprocess.run(
            ["javac", "-d", _RUNTIME_DIR, io_java],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"Failed to compile io.java: {proc.stderr.strip()}")


def check_mirust(code: str) -> CheckResult:
    """Check MiRust source code for lexical, syntax, and static semantic errors."""
    result, _ = _parse_and_check(code)
    return result


def run_mirust(code: str, timeout: float = 5.0) -> RunResult:
    """Check, compile to JVM bytecode via Jasmin, and execute MiRust source code."""
    check_res, ast = _parse_and_check(code)
    if not check_res.ok:
        return RunResult(
            ok=False,
            stage=check_res.stage,
            error=check_res.error,
            error_type=check_res.error_type,
            line=check_res.line,
            column=check_res.column,
        )

    jasmin_jar = os.path.join(_RUNTIME_DIR, "jasmin.jar")

    with tempfile.TemporaryDirectory(prefix="mirust_run_") as temp_dir:
        j_files_in_temp = []

        # CodeGenerator emits `.j` files into src/runtime; serialize emission and move them out.
        with _CODEGEN_LOCK:
            try:
                _ensure_io_runtime()
                # Clear any stray .j files before emission
                for fname in os.listdir(_RUNTIME_DIR):
                    if fname.endswith(".j"):
                        os.remove(os.path.join(_RUNTIME_DIR, fname))

                CodeGenerator().visit(ast, None)

                for fname in os.listdir(_RUNTIME_DIR):
                    if fname.endswith(".j"):
                        src_j = os.path.join(_RUNTIME_DIR, fname)
                        dst_j = os.path.join(temp_dir, fname)
                        shutil.move(src_j, dst_j)
                        j_files_in_temp.append(dst_j)
            except Exception as err:
                # Best-effort cleanup of any partially emitted .j files
                for fname in os.listdir(_RUNTIME_DIR):
                    if fname.endswith(".j"):
                        try:
                            os.remove(os.path.join(_RUNTIME_DIR, fname))
                        except OSError:
                            pass
                return RunResult(
                    ok=False,
                    stage="codegen",
                    error=str(err),
                    error_type=type(err).__name__,
                )

        if not j_files_in_temp:
            return RunResult(
                ok=False,
                stage="codegen",
                error="No Jasmin (.j) files were generated.",
                error_type="CodeGenError",
            )

        # Assemble `.j` files into `.class` files inside temp_dir
        for j_path in j_files_in_temp:
            try:
                proc = subprocess.run(
                    ["java", "-jar", jasmin_jar, "-d", temp_dir, j_path],
                    capture_output=True,
                    text=True,
                    check=False,
                )
            except FileNotFoundError:
                return RunResult(
                    ok=False,
                    stage="assemble",
                    error="'java' executable not found in PATH. Please install JRE/JDK 11+.",
                    error_type="EnvironmentError",
                )

            if proc.returncode != 0:
                return RunResult(
                    ok=False,
                    stage="assemble",
                    stderr=proc.stderr,
                    error=f"Jasmin assembly failed for {os.path.basename(j_path)}: {proc.stderr.strip()}",
                    error_type="JasminError",
                )

        # Execute compiled MiRustProgram on the JVM with process-tree timeout cleanup
        classpath = os.pathsep.join([temp_dir, _RUNTIME_DIR])
        popen_kwargs: Dict[str, Any] = {
            "stdout": subprocess.PIPE,
            "stderr": subprocess.PIPE,
            "text": True,
        }
        if os.name != "nt":
            popen_kwargs["start_new_session"] = True

        proc = subprocess.Popen(
            ["java", "-Xlog:disable", "-cp", classpath, "MiRustProgram"],
            **popen_kwargs,
        )
        try:
            stdout, stderr = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            _terminate_process_tree(proc)
            try:
                stdout, stderr = proc.communicate(timeout=2)
            except subprocess.TimeoutExpired:
                proc.kill()
                stdout, stderr = "", ""
            return RunResult(
                ok=False,
                stage="timeout",
                stdout=stdout or "",
                stderr=stderr or "",
                error=f"Execution timed out after {timeout}s (possible infinite loop).",
                error_type="TimeoutError",
            )

        if proc.returncode != 0:
            err_type = "NullPointerException" if "NullPointerException" in stderr else "RuntimeError"
            return RunResult(
                ok=False,
                stage="runtime",
                stdout=stdout,
                stderr=stderr,
                error=stderr.strip() or f"JVM exited with status {proc.returncode}",
                error_type=err_type,
            )

        return RunResult(
            ok=True,
            stage="ok",
            stdout=stdout,
            stderr=stderr,
        )


def check_mirust_file(path: str) -> CheckResult:
    """Read a `.mr` source file and run check_mirust on its contents."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            code = f.read()
    except OSError as err:
        return CheckResult(ok=False, stage="io", error=str(err), error_type=type(err).__name__)
    return check_mirust(code)


def run_mirust_file(path: str, timeout: float = 5.0) -> RunResult:
    """Read a `.mr` source file and run run_mirust on its contents."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            code = f.read()
    except OSError as err:
        return RunResult(ok=False, stage="io", error=str(err), error_type=type(err).__name__)
    return run_mirust(code, timeout=timeout)
