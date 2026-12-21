# MiRust Compiler

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![Java](https://img.shields.io/badge/Java-11%2B-ED8B00?logo=openjdk&logoColor=white)
![ANTLR4](https://img.shields.io/badge/ANTLR-4.13.2-D32F2F)
![Target](https://img.shields.io/badge/Target-JVM%20Bytecode%20(Jasmin)-007396)
![Tests](https://img.shields.io/badge/Tests-pytest-0A9EDC?logo=pytest&logoColor=white)

A complete compiler for **MiRust** — a statically-typed procedural programming language combining Rust-inspired syntax with C-style program structure — targeting **JVM Bytecode** (via Jasmin `.j` assembly).

> **AI Programming Assistant & Live Web Playground:**  
> Try MiRust directly in the browser at **[mirustassistant.onrender.com](https://mirustassistant.onrender.com)** or explore the companion AI assistant repository at **[pnxloi/MiRustAssistant](https://github.com/pnxloi/MiRustAssistant)**.

## Origin & Attribution

The **MiRust** language specification (`specification/language_spec_v1.0.pdf`), compiler scaffolding (`src/utils/`, `src/runtime/`, `src/checker/StaticError.py`, `src/codegen/` base utilities), and test framework originate from the **Principles of Programming Languages (CO3005)** course.

This repository packages the full compiler implementation developed for that course — including the ANTLR4 grammar, AST generator, static semantic checker, JVM bytecode generator, and unit test suites — as a standalone, self-contained compiler project. All credit for the MiRust language design, specification, and course framework belongs to the CO3005 course instructors and authors.

---

## Compiler Pipeline

1. **Lexical & Syntax Analysis** (`src/grammar/MiRust.g4`) — ANTLR4 grammar for tokenizing and parsing MiRust source code.
2. **AST Generation** (`src/astgen/ASTGenerator.py`) — Transforms ANTLR4 parse trees into typed AST nodes (`src/utils/AST.py`).
3. **Static Semantic Analysis** (`src/checker/StaticChecker.py`) — Performs type checking, scope/mutability resolution, struct/array/`Box<T>` validation, and control-flow checks.
4. **JVM Code Generation** (`src/codegen/CodeGen.py`, `src/codegen/Emitter.py`) — Compiles validated ASTs into Jasmin assembly (`.j`), assembled into JVM `.class` bytecode via `jasmin.jar` and executed with `src/runtime/io.class`.

---

## Project Structure

```text
MiRust/
├── examples/                    # Verified MiRust (.mr) example programs
├── specification/
│   └── language_spec_v1.0.pdf   # Official MiRust language specification
├── src/
│   ├── compiler.py              # High-level Compiler API (check_mirust / run_mirust)
│   ├── grammar/
│   │   ├── MiRust.g4            # ANTLR4 Lexer & Parser grammar
│   │   └── gen/                 # ANTLR4 generated Python files
│   ├── astgen/
│   │   └── ASTGenerator.py      # Parse tree to AST visitor
│   ├── checker/
│   │   ├── StaticChecker.py     # Static semantic & type checker
│   │   └── StaticError.py       # Semantic error definitions
│   ├── codegen/
│   │   ├── CodeGen.py           # JVM Jasmin code generator
│   │   ├── Emitter.py           # Jasmin assembly emitter
│   │   ├── Frame.py             # JVM execution frame helper
│   │   ├── JasminCode.py        # Jasmin instruction builders
│   │   └── ...                  # Codegen utilities (Error.py, Io.py, Utils.py)
│   ├── runtime/
│   │   ├── jasmin.jar           # Jasmin assembler (.j -> .class)
│   │   ├── io.java              # Built-in I/O runtime library source
│   │   └── io.class             # Compiled I/O runtime class
│   ├── utils/
│   │   ├── AST.py               # AST node definitions
│   │   ├── Visitor.py           # Base AST Visitor interface
│   │   └── lexerror.py          # Lexical error classes
│   └── run.py                   # CLI dispatcher (check, run, gen, tests)
├── test/
│   ├── TestUtils.py             # Test harness helpers
│   ├── test-lexer.py            # Lexer unit tests
│   ├── test-parser.py           # Parser unit tests
│   ├── test-ast.py              # AST generator unit tests
│   ├── test-checker.py          # Static checker unit tests
│   └── test-codegen.py          # JVM codegen unit tests
├── requirements.txt             # Python dependencies
└── README.md
```

---

## Prerequisites & Setup

- **Java (JRE/JDK 11+)** — required for ANTLR4 grammar generation, Jasmin assembly, and JVM execution.
- **Python 3.8+**

### 1. Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Generate Lexer & Parser

Generate the Python Lexer/Parser from `src/grammar/MiRust.g4`:

```bash
python src/run.py gen
```

---

## Usage

### Run & Check MiRust Files (CLI)

```bash
# Check syntax and static semantics of a .mr file
python src/run.py check examples/01_hello_io.mr

# Compile to JVM bytecode and execute a .mr file
python src/run.py run examples/01_hello_io.mr

# Optional execution timeout (in seconds, default: 5)
python src/run.py run examples/05_arrays_algorithms.mr --timeout 10
```

### Python Compiler API

Use `src/compiler.py` (also re-exported at the package root) to programmatically check or execute MiRust source code from external tools (such as an AI coding assistant or playground):

```python
import sys
sys.path.insert(0, "src")

from compiler import check_mirust, run_mirust

code = """
fn main() {
    println_string("Hello from MiRust!");
}
"""

check_res = check_mirust(code)
print(check_res.ok, check_res.stage, check_res.error)

run_res = run_mirust(code)
print(run_res.ok, run_res.stdout)
```

### Example Programs

The `examples/` directory contains 10 verified `.mr` programs covering core MiRust features:
- `01_hello_io.mr` — Primitive types, string escapes, built-in `io` functions
- `02_variables_types_coercion.mr` — Globals, `let`/`let mut`, chained assignment, `i32 -> f32` coercion, short-circuiting
- `03_control_flow.mr` — `if`/`else`, `while`, `for (i in a .. b)`, `switch`/`case`/`default`, `break`/`continue`
- `04_functions_recursion.mr` — Functions, forward calls, recursion (`fib`, `gcd`)
- `05_arrays_algorithms.mr` — `[T; N]` arrays, copy semantics, Bubble Sort, Binary Search
- `06_multidim_arrays.mr` — 2D arrays `[[i32; 3]; 2]` and matrix transpose
- `07_structs_copy_semantics.mr` — Structs, nested structs, copy semantics
- `08_box_heap_ownership.mr` — `Box<T>`, `Box_new`, `*b`, `**pp`, `(*bp).field`, `nil`, move semantics
- `09_recursive_struct_linked_list.mr` — Recursive `Node` struct with `Box<Node>` and `nil`
- `10_type_alias_scope_toolkit.mr` — `type` aliases, block scoping/shadowing, integrated mini program

---

## Running Tests

With your virtual environment activated, run each compiler stage's test suite via `src/run.py`:

```bash
python src/run.py test-lexer     # Lexical analysis tests
python src/run.py test-parser    # Syntax analysis tests
python src/run.py test-ast       # AST generation tests
python src/run.py test-checker   # Static semantic checker tests
python src/run.py test-codegen   # JVM code generation & execution tests
```

---

## Language Specification

See [specification/language_spec_v1.0.pdf](specification/language_spec_v1.0.pdf) for the complete formal specification of MiRust, including lexical rules, grammar, type system (`i32`, `f32`, `bool`, `string`, `void`, arrays `[T; N]`, structs, heap-allocated `Box<T>` and `nil`), static semantics, and built-in `io` functions.
