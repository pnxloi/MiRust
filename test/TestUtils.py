import sys
import os
from antlr4 import *
from antlr4.error.ErrorListener import ErrorListener

# Add src to python path to import generated grammar and utils
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

class TestErrorListener(ErrorListener):
    def __init__(self):
        super(TestErrorListener, self).__init__()
        self.error_message = None
        self.error_line = None

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        if not self.error_message:
            symbol_text = offendingSymbol.text if offendingSymbol else ""
            self.error_message = f"Error on line {line} col {column}: {symbol_text}"
            self.error_line = line

class TestLexer:
    @staticmethod
    def checkLexer(input_str, expected_output, expected_types=None):
        from grammar.gen.MiRustLexer import MiRustLexer
        from utils.lexerror import ErrorToken, UncloseString, IllegalEscape, UnClosedComment

        input_stream = InputStream(input_str)
        lexer = MiRustLexer(input_stream)
        lexer.removeErrorListeners()

        tokens = []
        token_objects = []
        try:
            while True:
                token = lexer.nextToken()
                if token.type == Token.EOF:
                    break
                lexeme = token.text
                tokens.append(lexeme)
                token_objects.append(token)
        except (ErrorToken, UncloseString, IllegalEscape, UnClosedComment) as err:
            tokens.append(err.message)
            
        actual_result = ", ".join(tokens)
        assert actual_result == expected_output, f"expected '{expected_output}' but got '{actual_result}'"

        if expected_types is not None:
            type_map = {}
            next_id = 1
            normalized_types = []
            for token in token_objects:
                if token.type not in type_map:
                    type_map[token.type] = next_id
                    next_id += 1
                normalized_types.append(str(type_map[token.type]))
            
            actual_types = ", ".join(normalized_types)
            if isinstance(expected_types, (list, tuple)):
                assert actual_types in expected_types, f"expected one of types {expected_types} but got '{actual_types}'"
            else:
                assert actual_types == expected_types, f"expected types '{expected_types}' but got '{actual_types}'"

class TestParser:
    @staticmethod
    def checkParser(input_str, expected_error_line):
        from grammar.gen.MiRustLexer import MiRustLexer
        from grammar.gen.MiRustParser import MiRustParser
        from utils.lexerror import ErrorToken, UncloseString, IllegalEscape

        input_stream = InputStream(input_str)
        lexer = MiRustLexer(input_stream)
        lexer.removeErrorListeners()

        token_stream = CommonTokenStream(lexer)
        parser = MiRustParser(token_stream)
        parser.removeErrorListeners()

        error_listener = TestErrorListener()
        parser.addErrorListener(error_listener)

        error_line = None
        error_msg = None

        try:
            parser.program()
            if error_listener.error_message:
                error_line = error_listener.error_line
                error_msg = error_listener.error_message
        except (ErrorToken, UncloseString, IllegalEscape) as e:
            error_line = e.line
            error_msg = e.message
            
        if error_msg is not None or error_listener.error_line is not None:
            actual_error_line = error_line if error_line is not None else error_listener.error_line
            actual_result = str(actual_error_line)
        else:
            actual_result = "Successful"
            
        expected_str = str(expected_error_line)
        if expected_str in ("Success", "Successful"):
            assert actual_result == "Successful", (
                f"expected parsing to succeed, but failed on line {actual_result} ({error_msg or error_listener.error_message})"
            )
        else:
            assert actual_result != "Successful", f"expected parsing to fail on line {expected_str}, but it succeeded"
            assert actual_result == expected_str, (
                f"expected result {expected_str} "
                f"but got {actual_result} ({error_msg or error_listener.error_message})"
            )

class TestAST:
    @staticmethod
    def checkAST(input_str, expected_str):
        from grammar.gen.MiRustLexer import MiRustLexer
        from grammar.gen.MiRustParser import MiRustParser
        from astgen.ASTGenerator import ASTGenerator

        input_stream = InputStream(input_str)
        lexer = MiRustLexer(input_stream)
        stream = CommonTokenStream(lexer)
        parser = MiRustParser(stream)
        tree = parser.program()
        visitor = ASTGenerator()
        ast = visitor.visit(tree)
        
        actual_result = str(ast)
        
        res = "".join(actual_result.split())
        exp = "".join(expected_str.split())
        assert res == exp, f"Expected:\n{expected_str}\nGot:\n{actual_result}"

class TestChecker:
    @staticmethod
    def checkChecker(ast_obj, expected_output):
        if isinstance(ast_obj, str):
            from grammar.gen.MiRustLexer import MiRustLexer
            from grammar.gen.MiRustParser import MiRustParser
            from astgen.ASTGenerator import ASTGenerator
            input_stream = InputStream(ast_obj)
            lexer = MiRustLexer(input_stream)
            stream = CommonTokenStream(lexer)
            parser = MiRustParser(stream)
            tree = parser.program()
            visitor = ASTGenerator()
            ast_obj = visitor.visit(tree)

        from checker.StaticChecker import StaticChecker
        from checker.StaticError import StaticError

        try:
            StaticChecker(ast_obj).check()
            actual_result = "Successful"
        except StaticError as err:
            actual_result = str(err)
            
        assert actual_result == expected_output, f"expected '{expected_output}' but got '{actual_result}'"



class CodeGenerator:
    def generate_and_run(self, ast):
        if isinstance(ast, str):
            from antlr4 import InputStream, CommonTokenStream
            from grammar.gen.MiRustLexer import MiRustLexer
            from grammar.gen.MiRustParser import MiRustParser
            from astgen.ASTGenerator import ASTGenerator
            input_stream = InputStream(ast)
            lexer = MiRustLexer(input_stream)
            stream = CommonTokenStream(lexer)
            parser = MiRustParser(stream)
            tree = parser.program()
            visitor = ASTGenerator()
            ast = visitor.visit(tree)

        import subprocess
        # Get paths relative to solution directory
        base_dir = os.path.dirname(os.path.abspath(__file__)) # solution/test
        solution_dir = os.path.dirname(base_dir) # solution
        runtime_dir = os.path.join(solution_dir, "src", "runtime")

        
        # 1. Compile io.java if io.class doesn't exist
        io_java = os.path.join(runtime_dir, "io.java")
        io_class = os.path.join(runtime_dir, "io.class")
        if not os.path.exists(io_class):
            try:
                subprocess.run(["javac", "-d", runtime_dir, io_java], check=True, capture_output=True)
            except subprocess.CalledProcessError as e:
                raise RuntimeError(f"Failed to compile io.java:\n{e.stderr.decode('utf-8')}")
                
        # 2. Run student's CodeGenerator visitor to generate Jasmin files in solution/src/runtime
        try:
            from codegen.CodeGen import CodeGenerator as StudentCodeGenerator
            student_codegen = StudentCodeGenerator()
            student_codegen.visit(ast, None)
            
            # 3. Assemble generated Jasmin files to class files using jasmin.jar
            j_files = [f for f in os.listdir(runtime_dir) if f.endswith(".j")]
            if not j_files:
                raise RuntimeError("No Jasmin (.j) files generated by CodeGenerator")
                
            jasmin_jar = os.path.join(runtime_dir, "jasmin.jar")
            for j_file in j_files:
                j_path = os.path.join(runtime_dir, j_file)
                try:
                    subprocess.run(["java", "-jar", jasmin_jar, "-d", runtime_dir, j_path], check=True, capture_output=True)
                except subprocess.CalledProcessError as e:
                    # Read the Jasmin file contents for debugging info
                    with open(j_path, "r") as f:
                        j_content = f.read()
                    raise RuntimeError(f"Jasmin assembly failed for {j_file}:\n{e.stderr.decode('utf-8')}\nJasmin File Content:\n{j_content}")
                    
            # 4. Execute the MiRustProgram class and capture stdout
            try:
                result = subprocess.run(
                    ["java", "-cp", runtime_dir, "MiRustProgram"],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                stdout = result.stdout
            except subprocess.TimeoutExpired:
                raise RuntimeError("Execution timed out (potential infinite loop)")
            except subprocess.CalledProcessError as e:
                if "NullPointerException" in e.stderr:
                    return "NullPointerException"
                raise RuntimeError(f"Execution failed:\n{e.stderr}\n{e.stdout}")
        finally:
            # 5. Clean up generated .j and .class files (except jasmin.jar and io.class)
            for f in os.listdir(runtime_dir):
                if f in ["jasmin.jar", "io.class", "io.java"]:
                    continue
                if f.endswith(".j") or f.endswith(".class"):
                    try:
                        os.remove(os.path.join(runtime_dir, f))
                    except OSError:
                        pass
                    
        return stdout


class TestCodeGen:
    @staticmethod
    def checkCodeGen(ast_obj, expected_output, test_name):
        runner = CodeGenerator()
        actual_output = runner.generate_and_run(ast_obj)
        assert actual_output == expected_output, f"expected '{expected_output}' but got '{actual_output}'"
        return True
