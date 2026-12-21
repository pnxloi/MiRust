# MiRust Compiler

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![Java](https://img.shields.io/badge/Java-11%2B-ED8B00?logo=openjdk&logoColor=white)
![ANTLR4](https://img.shields.io/badge/ANTLR-4.13.2-D32F2F)
![Target](https://img.shields.io/badge/Target-JVM%20Bytecode%20(Jasmin)-007396)
![Tests](https://img.shields.io/badge/Tests-501%20passing-22C55E?logo=pytest&logoColor=white)
[![Live Playground](https://img.shields.io/badge/Live%20Playground-mirustassistant.onrender.com-22C55E)](https://mirustassistant.onrender.com)

A complete compiler for **MiRust** — a statically-typed procedural programming language combining Rust-inspired syntax with C-style program structure — targeting **JVM Bytecode** (via Jasmin `.j` assembly).

> **Try MiRust Online:** [mirustassistant.onrender.com](https://mirustassistant.onrender.com)  
> **Companion AI Assistant Repository:** [pnxloi/MiRustAssistant](https://github.com/pnxloi/MiRustAssistant)

---

## Overview & Compiler Pipeline

MiRust supports primitive types (`i32`, `f32`, `bool`, `string`, `void`), immutability by default (`let` / `let mut`), fixed-size arrays `[T; N]` with copy semantics, structs, heap allocation via `Box<T>` and `nil` with move semantics, `type` aliases, recursion, and C-style control flow (`if/else`, `while`, `for (i in a .. b)`, `switch/case`).

The compiler executes 4 deterministic stages:
1. **Lexical & Syntax Analysis** (`src/grammar/MiRust.g4`) — ANTLR4 Lexer & Parser.
2. **AST Generation** (`src/astgen/ASTGenerator.py`) — Parse tree to typed AST (`src/utils/AST.py`).
3. **Static Semantic Analysis** (`src/checker/StaticChecker.py`) — Type checking, mutability, ownership/move checks, struct/array validation, and control-flow checks.
4. **JVM Code Generation** (`src/codegen/CodeGen.py`, `src/codegen/Emitter.py`) — Emits Jasmin `.j` assembly, assembled into `.class` via `jasmin.jar` and executed on the JVM with `src/runtime/io.class`.

---

## Dependencies

| Dependency | Version | Purpose |
| :--- | :--- | :--- |
| **Java (JRE/JDK)** | 11+ | Running ANTLR4, Jasmin assembler, and executing compiled JVM bytecode |
| **Python** | 3.8+ | Running compiler stages, CLI, and Python API |
| `antlr4-python3-runtime` | `4.13.2` | ANTLR4 Python runtime |
| `antlr4-tools` | `>=0.2.1` | Generating Lexer/Parser from `MiRust.g4` |
| `pytest` | `8.2.2` | Running the 501-test compiler verification suite |

---

## Installation & Setup

### 1. Clone and Create Virtual Environment
```bash
git clone https://github.com/pnxloi/MiRust.git
cd MiRust
python -m venv venv
```

Activate `venv` and install dependencies:
- **Windows (PowerShell):**
  ```powershell
  .\venv\Scripts\Activate.ps1
  pip install -r requirements.txt
  ```
- **macOS / Linux:**
  ```bash
  source venv/bin/activate
  pip install -r requirements.txt
  ```

### 2. Generate Lexer & Parser
```bash
python src/run.py gen
```

---

## Usage & Examples

### CLI (Check & Run `.mr` Files)
```bash
# Check syntax and static semantics
python src/run.py check examples/01_hello_io.mr

# Compile to JVM bytecode and execute
python src/run.py run examples/09_recursive_struct_linked_list.mr

# Custom JVM execution timeout (default: 5s)
python src/run.py run examples/05_arrays_algorithms.mr --timeout 10
```

### Python Compiler API
```python
import sys
sys.path.insert(0, "src")

from compiler import check_mirust, run_mirust

code = """
fn main() {
    println_string("Hello from MiRust!");
}
"""

print(check_mirust(code))  # CheckResult(ok=True, stage='ok', ...)
print(run_mirust(code))    # RunResult(ok=True, stdout='Hello from MiRust!\n', ...)
```

### Verified Example Programs (`examples/`)
- `01_hello_io.mr` — Primitives, string escapes, built-in `io` functions
- `02_variables_types_coercion.mr` — Globals, `let`/`let mut`, chained assignment, `i32 -> f32` coercion, short-circuiting
- `03_control_flow.mr` — `if`/`else`, `while`, `for (i in a .. b)`, `switch`/`case`/`default`, `break`/`continue`
- `04_functions_recursion.mr` — Functions, forward calls, recursion (`fib`, `gcd`)
- `05_arrays_algorithms.mr` — `[T; N]` arrays, copy semantics, Bubble Sort, Binary Search
- `06_multidim_arrays.mr` — 2D arrays `[[i32; 3]; 2]` and matrix transpose
- `07_structs_copy_semantics.mr` — Structs, nested structs, copy semantics
- `08_box_heap_ownership.mr` — `Box<T>`, `Box_new`, `*b`, `**pp`, `(*bp).field`, `nil`, move semantics
- `09_recursive_struct_linked_list.mr` — Recursive `Node` struct with `Box<Node>` and `nil`
- `10_type_alias_scope_toolkit.mr` — `type` aliases, block scoping/shadowing, integrated mini program

### Running Tests (501 Unit Tests)
```bash
python src/run.py test-lexer     # 100 tests
python src/run.py test-parser    # 100 tests
python src/run.py test-ast       # 101 tests
python src/run.py test-checker   # 100 tests
python src/run.py test-codegen   # 100 tests
```

---

## Troubleshooting & FAQ

- **`ModuleNotFoundError: No module named 'grammar.gen.MiRustLexer'`**: Run `python src/run.py gen` first (generated parser files are excluded from Git).
- **`'java' executable not found`**: Install JDK/JRE 11+ and ensure `java` is on your `PATH`.
- **`antlr4` fails with Maven Central HTTP 400**: `src/run.py` automatically pins `ANTLR4_TOOLS_ANTLR_VERSION=4.13.2`. Always run generation via `python src/run.py gen`.

---

## Known Limitations

- MiRust is an academic/educational language (v1.0) with no standard library beyond built-in I/O (`src/runtime/io.java`) and heap boxing (`Box_new`).
- No interactive stdin input functions are defined in `io.java` v1.0.

---

## Project Structure

```text
MiRust/
├── examples/                    # 10 verified MiRust (.mr) programs
├── specification/
│   └── language_spec_v1.0.pdf   # Formal MiRust v1.0 language specification
├── src/
│   ├── compiler.py              # High-level Compiler API (check_mirust / run_mirust)
│   ├── grammar/MiRust.g4        # ANTLR4 Lexer & Parser grammar
│   ├── astgen/ASTGenerator.py   # Parse tree -> AST visitor
│   ├── checker/                 # StaticChecker.py & StaticError.py
│   ├── codegen/                 # JVM Jasmin code generator & Emitter
│   ├── runtime/                 # jasmin.jar, io.java, io.class
│   ├── utils/                   # AST.py, Visitor.py, lexerror.py
│   └── run.py                   # CLI dispatcher (check, run, gen, test-*)
├── test/                        # 501 unit tests across all compiler stages
└── requirements.txt
```

---

## Contributing & Support

- **Issues / Questions:** Open an issue at [github.com/pnxloi/MiRust/issues](https://github.com/pnxloi/MiRust/issues).
- **Pull Requests:** Fork the repo, create a feature branch, ensure all 5 test suites pass (`python src/run.py test-*`), and open a PR with a clear description.

---

## Origin, Attribution & License

The **MiRust** language design, formal specification ([specification/language_spec_v1.0.pdf](specification/language_spec_v1.0.pdf)), compiler scaffolding (`src/utils/`, `src/runtime/`, `src/checker/StaticError.py`, `src/codegen/` base helpers), and test harness originate from the **Principles of Programming Languages (CO3005)** course. All credit for the language specification and course framework belongs to the CO3005 course authors and instructors.

The compiler implementation (`MiRust.g4`, `ASTGenerator.py`, `StaticChecker.py`, `CodeGen.py`, `Emitter.py`), standalone Compiler API (`src/compiler.py`), CLI runner, and `examples/*.mr` are published for educational and non-commercial academic reference.

---

## Changelog

- **v1.0.0** — Complete MiRust v1.0 JVM compiler (501/501 tests), standalone `check_mirust` / `run_mirust` API with process-tree JVM timeout handling, CLI `check`/`run` commands, and 10 verified `.mr` examples.
