import sys
import subprocess
import os

def print_usage():
    print("Usage:")
    print("  python src/run.py check <file.mr>             - Check syntax & static semantics of a MiRust file")
    print("  python src/run.py run <file.mr> [--timeout N] - Compile and run a MiRust file on the JVM")
    print("  python src/run.py gen                         - Generate Lexer and Parser using ANTLR4")
    print("  python src/run.py test-lexer [file]           - Run Lexer tests (default: test/test-lexer.py)")
    print("  python src/run.py test-parser [file]          - Run Parser tests (default: test/test-parser.py)")
    print("  python src/run.py test-ast [file]             - Run AST tests (default: test/test-ast.py)")
    print("  python src/run.py test-checker [file]         - Run Checker tests (default: test/test-checker.py)")
    print("  python src/run.py test-codegen [file]         - Run Codegen tests (default: test/test-codegen.py)")

def main():
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)

    # Determine the directory paths relative to the project root
    src_dir = os.path.dirname(os.path.abspath(__file__))
    solution_dir = os.path.dirname(src_dir)
    grammar_dir = os.path.join(src_dir, 'grammar')
    g4_path = os.path.join(grammar_dir, 'MiRust.g4')

    command = sys.argv[1]

    if command == "check":
        if len(sys.argv) < 3:
            print("Error: Missing MiRust source file path.")
            print("Usage: python src/run.py check <file.mr>")
            sys.exit(1)

        if src_dir not in sys.path:
            sys.path.insert(0, src_dir)
        from compiler import check_mirust_file

        file_path = sys.argv[2]
        res = check_mirust_file(file_path)
        if res.ok:
            print(f"[OK] {file_path} passed syntax and static checks.")
            sys.exit(0)
        else:
            loc = f" (line {res.line})" if res.line is not None else ""
            print(f"[{res.stage.upper()} ERROR]{loc}: {res.error}", file=sys.stderr)
            sys.exit(1)

    elif command == "run":
        if len(sys.argv) < 3:
            print("Error: Missing MiRust source file path.")
            print("Usage: python src/run.py run <file.mr> [--timeout N]")
            sys.exit(1)

        if src_dir not in sys.path:
            sys.path.insert(0, src_dir)
        from compiler import run_mirust_file

        file_path = sys.argv[2]
        timeout = 5.0
        if len(sys.argv) >= 5 and sys.argv[3] == "--timeout":
            try:
                timeout = float(sys.argv[4])
            except ValueError:
                print(f"Error: Invalid timeout value '{sys.argv[4]}'", file=sys.stderr)
                sys.exit(1)

        res = run_mirust_file(file_path, timeout=timeout)
        if res.ok:
            if res.stdout:
                print(res.stdout, end="")
            sys.exit(0)
        else:
            if res.stdout:
                print(res.stdout, end="")
            loc = f" (line {res.line})" if res.line is not None else ""
            print(f"[{res.stage.upper()} ERROR]{loc}: {res.error}", file=sys.stderr)
            sys.exit(1)

    elif command == "gen":
        gen_dir = os.path.join(grammar_dir, 'gen')
        print(f"Generating Lexer and Parser from {g4_path} to {gen_dir}...")
        # Check if grammar file exists
        if not os.path.exists(g4_path):
            print(f"Error: Grammar file not found at {g4_path}")
            sys.exit(1)
        
        # Build command: try antlr4 first, then antlr if not found
        success = False
        errors = []
        gen_env = os.environ.copy()
        gen_env.setdefault("ANTLR4_TOOLS_ANTLR_VERSION", "4.13.2")
        for cmd_name in ["antlr4", "antlr"]:
            cmd = [cmd_name, "-Dlanguage=Python3", "-visitor", "-o", gen_dir, g4_path]
            try:
                result = subprocess.run(cmd, env=gen_env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
                print(f"Successfully generated Lexer and Parser using {cmd_name}.")
                if result.stdout:
                    print(result.stdout)
                
                # Create __init__.py in gen_dir so it can be imported as a package
                init_file = os.path.join(gen_dir, '__init__.py')
                open(init_file, 'a').close()
                
                success = True
                break
            except subprocess.CalledProcessError as e:
                print(f"Error occurred while running {cmd_name}:")
                print(e.stderr)
                sys.exit(1)
            except FileNotFoundError:
                errors.append(f"'{cmd_name}' not found")
        
        if not success:
            print("Error: Neither 'antlr4' nor 'antlr' command was found in PATH.")
            print("Please make sure you have activated your virtual environment (venv) and installed all dependencies:")
            print("  pip install -r requirements.txt")
            print("Or install antlr4-tools directly: pip install antlr4-tools")
            sys.exit(1)

    elif command in ["test-lexer", "test-parser", "test-ast", "test-checker", "test-codegen"]:
        print(f"Running {command} tests...")
        
        default_files = {
            "test-lexer": "test-lexer.py",
            "test-parser": "test-parser.py",
            "test-ast": "test-ast.py",
            "test-checker": "test-checker.py",
            "test-codegen": "test-codegen.py"
        }
        
        if len(sys.argv) >= 3 and not sys.argv[2].startswith("-"):
            test_path = sys.argv[2]
            extra_args = sys.argv[3:]
        else:
            test_path = os.path.join(solution_dir, 'test', default_files[command])
            extra_args = sys.argv[2:]
        
        env = os.environ.copy()
        test_dir = os.path.join(solution_dir, 'test')
        src_dir = os.path.join(solution_dir, 'src')
        
        # Add src and its sub-directories to PYTHONPATH so that we don't need conftest.py
        sub_paths = [
            src_dir,
            os.path.join(src_dir, 'grammar', 'gen'),
            os.path.join(src_dir, 'astgen'),
            os.path.join(src_dir, 'checker'),
            os.path.join(src_dir, 'codegen'),
            os.path.join(src_dir, 'utils')
        ]
        
        new_pythonpath = os.pathsep.join([test_dir] + sub_paths)
        if 'PYTHONPATH' in env:
            env['PYTHONPATH'] = new_pythonpath + os.pathsep + env['PYTHONPATH']
        else:
            env['PYTHONPATH'] = new_pythonpath

        cmd = [sys.executable, "-m", "pytest", "-v", test_path] + extra_args
        
        # Run pytest
        subprocess.run(cmd, env=env)

    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)

if __name__ == "__main__":
    main()
