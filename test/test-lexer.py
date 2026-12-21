from TestUtils import TestLexer

def test_101():
    # Keyword fn
    TestLexer.checkLexer("fn", "fn", "1")

def test_102():
    # Identifiers
    TestLexer.checkLexer("main print_i32", "main, print_i32", "1, 1")

def test_103():
    # Basic punctuators
    TestLexer.checkLexer("() {};", "(, ), {, }, ;", "1, 2, 3, 4, 5")

def test_104():
    # Single digit integer literal
    TestLexer.checkLexer("1", "1", "1")

def test_105():
    # Minimal main program
    TestLexer.checkLexer("fn main() { print_i32(1); }", "fn, main, (, ), {, print_i32, (, 1, ), ;, }", "1, 2, 3, 4, 5, 2, 3, 6, 4, 7, 8")

def test_106():
    # Case sensitivity between keywords and identifiers
    TestLexer.checkLexer("let Let fn FN", "let, Let, fn, FN", "1, 2, 3, 2")

def test_107():
    # Identifiers starting with underscore
    TestLexer.checkLexer("_ _hidden _var123 __init__", "_, _hidden, _var123, __init__", "1, 1, 1, 1")

def test_108():
    # Primitive type keywords
    TestLexer.checkLexer("i32 f32 bool string void", "i32, f32, bool, string, void", "1, 2, 3, 4, 5")

def test_109():
    # Sequence of mixed keywords and identifiers
    TestLexer.checkLexer("fn calculate let total i32 return total", 
                         "fn, calculate, let, total, i32, return, total", 
                         "1, 2, 3, 2, 4, 5, 2")

def test_110():
    # Built-in function identifiers
    TestLexer.checkLexer("print_f32 println_bool println_string", 
                         "print_f32, println_bool, println_string", 
                         "1, 1, 1")

# --- 111-120: Integers & Floats ---
def test_111():
    # Valid decimal integers
    TestLexer.checkLexer("0 42 1000000", "0, 42, 1000000", "1, 1, 1")

def test_112():
    # Floats with fractional points
    TestLexer.checkLexer("0.0 3.1415 0.0001", "0.0, 3.1415, 0.0001", "1, 1, 1")

def test_113():
    # Floats with signed exponents
    TestLexer.checkLexer("1.0e1 3.1415e-2 0.003E+5", "1.0e1, 3.1415e-2, 0.003E+5", "1, 1, 1")

def test_114():
    # Integer zero vs various float representations
    TestLexer.checkLexer("0 0.0 0e0 0.000E+0", "0, 0.0, 0e0, 0.000E+0", "1, 2, 2, 2")

def test_115():
    # Large integer and precise float
    TestLexer.checkLexer("2147483647 0.123456789", "2147483647, 0.123456789", "1, 2")

def test_116():
    # Integers with leading zeros
    TestLexer.checkLexer("0 7 9 00123", "0, 7, 9, 00123", "1, 1, 1, 1")

def test_117():
    # Integer-like forms with exponents (treated as floats)
    TestLexer.checkLexer("42e8 7E12 1000e3", "42e8, 7E12, 1000e3", "1, 1, 1")

def test_118():
    # Extreme exponent formats
    TestLexer.checkLexer("3e+38 2E-45 88e+100", "3e+38, 2E-45, 88e+100", "1, 1, 1")

def test_119():
    # Mixed stream of integers and floats
    TestLexer.checkLexer("100 200 300.0 400e1 500", "100, 200, 300.0, 400e1, 500", "1, 1, 2, 2, 1")

def test_120():
    # Large int, float decimal, and negative exponent
    TestLexer.checkLexer("999999 123.0 1e-5", "999999, 123.0, 1e-5", "1, 2, 2")

# --- 121-130: Valid Strings ---
def test_121():
    # Empty string literal
    TestLexer.checkLexer('""', "", "1")

def test_122():
    # String with valid newline escape
    TestLexer.checkLexer('"Line 1\\nLine 2"', "Line 1\\nLine 2", "1")

def test_123():
    # String with printable special characters
    TestLexer.checkLexer('"Special chars: !@#$%^&*()_+=-{}[]:;<>?,./"', "Special chars: !@#$%^&*()_+=-{}[]:;<>?,./", "1")

def test_124():
    # Multiple consecutive string literals
    TestLexer.checkLexer('"first" "second" "third"', "first, second, third", "1, 1, 1")

def test_125():
    # String assignment statement
    TestLexer.checkLexer('let msg = "Hello world!\\n";', "let, msg, =, Hello world!\\n, ;", "1, 2, 3, 4, 5")

def test_126():
    # Space-separated valid strings
    TestLexer.checkLexer('"alpha" "beta" "gamma"', "alpha, beta, gamma", "1, 1, 1")

def test_127():
    # String with valid tab escape
    TestLexer.checkLexer('"col1\\tcol2"', "col1\\tcol2", "1")

def test_128():
    # String containing symbols and digits
    TestLexer.checkLexer('"price: $100 & 50%"', "price: $100 & 50%", "1")

def test_129():
    # String containing escaped double quotes
    TestLexer.checkLexer('"say \\"hi\\""', 'say \\"hi\\"', "1")

def test_130():
    # Simple ASCII string literal
    TestLexer.checkLexer('"hello"', "hello", "1")

# --- 131-140: Unclosed Strings ---
def test_131():
    # Unclosed string reaching EOF directly
    TestLexer.checkLexer('"', "Unclosed String: ")

def test_132():
    # Unclosed string with text reaching EOF
    TestLexer.checkLexer('"hello world', "Unclosed String: hello world")

def test_133():
    # Unclosed string interrupted by raw newline
    TestLexer.checkLexer('"hello\nworld', "Unclosed String: hello")

def test_134():
    # Unclosed string interrupted by raw tab
    TestLexer.checkLexer('"start\tmiddle"', "Unclosed String: start")

def test_135():
    # Unclosed string with valid escape before EOF
    TestLexer.checkLexer('"path\\npart', "Unclosed String: path\\npart")

def test_136():
    # Unclosed string following statement prefix
    TestLexer.checkLexer('let msg = "unfinished', "let, msg, =, Unclosed String: unfinished")

def test_137():
    # Unclosed string after a valid string on previous line
    TestLexer.checkLexer('"valid"\n"unclosed', "valid, Unclosed String: unclosed")

def test_138():
    # Unclosed string containing an escaped quote
    TestLexer.checkLexer('"escaped \\" quote still open', 'Unclosed String: escaped \\" quote still open')

def test_139():
    # Empty unclosed string terminated by newline
    TestLexer.checkLexer('"\nlet x = 1;', "Unclosed String: ")

def test_140():
    # Unclosed string with symbols reaching EOF
    TestLexer.checkLexer('"MiRust 2026: + - * / !', "Unclosed String: MiRust 2026: + - * / !")

# --- 141-150: Illegal Escapes ---
def test_141():
    # Illegal escape \a
    TestLexer.checkLexer('"hello \\a world"', "Illegal Escape In String: hello \\a")

def test_142():
    # Illegal escape single quote \'
    TestLexer.checkLexer('"invalid \\\' quote"', "Illegal Escape In String: invalid \\'")

def test_143():
    # Illegal escape \m following a valid \n
    TestLexer.checkLexer('"first line\\nsecond \\m third"', "Illegal Escape In String: first line\\nsecond \\m")

def test_144():
    # Illegal escape with symbol \$
    TestLexer.checkLexer('"cost is \\$500"', "Illegal Escape In String: cost is \\$")

def test_145():
    # Illegal escape bell character \b
    TestLexer.checkLexer('"sound\\balert"', "Illegal Escape In String: sound\\b")

def test_146():
    # Illegal escape \d following valid tab \t
    TestLexer.checkLexer('"tab\\tcol\\dextra"', "Illegal Escape In String: tab\\tcol\\d")

def test_147():
    # Illegal escape colon \:
    TestLexer.checkLexer('"label\\:value"', "Illegal Escape In String: label\\:")

def test_148():
    # Illegal escape backslash followed by 's'
    TestLexer.checkLexer('let path = "folder\\sub";', "let, path, =, Illegal Escape In String: folder\\s")

def test_149():
    # Illegal escape precedence over unclosed string
    TestLexer.checkLexer('"bad escape \\k without closing quote', "Illegal Escape In String: bad escape \\k")

def test_150():
    # Illegal escape followed by space
    TestLexer.checkLexer('"escaped space\\ here"', "Illegal Escape In String: escaped space\\ ")

# --- 151-160: Error Tokens ---
def test_151():
    # Invalid character @
    TestLexer.checkLexer("@", "Error Token @")

def test_152():
    # Invalid character #
    TestLexer.checkLexer("#", "Error Token #")

def test_153():
    # Invalid character $
    TestLexer.checkLexer("$", "Error Token $")

def test_154():
    # Invalid character ?
    TestLexer.checkLexer("?", "Error Token ?")

def test_155():
    # Invalid character ~
    TestLexer.checkLexer("~", "Error Token ~")

def test_156():
    # Invalid character backtick `
    TestLexer.checkLexer("`", "Error Token `")

def test_157():
    # Invalid character caret ^
    TestLexer.checkLexer("^", "Error Token ^")

def test_158():
    # Invalid character after keyword
    TestLexer.checkLexer("let @", "let, Error Token @")

def test_159():
    # Invalid character inside expression
    TestLexer.checkLexer("x = 10 # 20", "x, =, 10, Error Token #")

def test_160():
    # Invalid character attached to identifier
    TestLexer.checkLexer("counter?", "counter, Error Token ?")

# --- 161-170: Operators & Punctuators ---
def test_161():
    # Arithmetic operators
    TestLexer.checkLexer("+ - * / %", "+, -, *, /, %", "1, 2, 3, 4, 5")

def test_162():
    # Relational operators
    TestLexer.checkLexer("< <= > >=", "<, <=, >, >=", "1, 2, 3, 4")

def test_163():
    # Equality operators
    TestLexer.checkLexer("== !=", "==, !=", "1, 2")

def test_164():
    # Boolean logic operators
    TestLexer.checkLexer("&& || !", "&&, ||, !", "1, 2, 3")

def test_165():
    # Assignment and arrow operators
    TestLexer.checkLexer("= ->", "=, ->", "1, 2")

def test_166():
    # Range and member access operators
    TestLexer.checkLexer(".. .", ".., .", "1, 2")

def test_167():
    # Bracket delimiters
    TestLexer.checkLexer("( ) [ ] { }", "(, ), [, ], {, }", "1, 2, 3, 4, 5, 6")

def test_168():
    # Separators and semicolons
    TestLexer.checkLexer(", : ;", ",, :, ;", "1, 2, 3")

def test_169():
    # Dense punctuators without spaces
    TestLexer.checkLexer("->;(){}[],:", "->, ;, (, ), {, }, [, ], ,, :", "1, 2, 3, 4, 5, 6, 7, 8, 9, 10")

def test_170():
    # Mixed compound operators
    TestLexer.checkLexer("<= != == && || ..", "<=, !=, ==, &&, ||, ..", "1, 2, 3, 4, 5, 6")

# --- 171-175: Comments & Whitespaces ---
def test_171():
    # Pure whitespace characters skipped
    TestLexer.checkLexer("   \t  \r\n \n\t  ", "")

def test_172():
    # Single-line comments skipped
    TestLexer.checkLexer("// This is a comment\n// Another comment", "")

def test_173():
    # Closed block comments skipped
    TestLexer.checkLexer("/* This is a \n multi-line comment \n */", "")

def test_174():
    # Trailing line comment after statement
    TestLexer.checkLexer("let x = 10; // assign 10 to x\nlet y = 20;", "let, x, =, 10, ;, let, y, =, 20, ;")

def test_175():
    # Inline block comments between tokens
    TestLexer.checkLexer("fn /* function name */ main() /* body */ { }", "fn, main, (, ), {, }")

# --- 176-180: Unclosed Comments ---
def test_176():
    # Immediate unclosed comment reaching EOF
    TestLexer.checkLexer("/*", "Unclosed Comment")

def test_177():
    # Unclosed comment with text reaching EOF
    TestLexer.checkLexer("/* This comment is never closed", "Unclosed Comment")

def test_178():
    # Multi-line unclosed comment reaching EOF
    TestLexer.checkLexer("/* Line 1\nLine 2\nLine 3", "Unclosed Comment")

def test_179():
    # Unclosed comment following valid statement
    TestLexer.checkLexer("let x = 10; /* unterminated note", "let, x, =, 10, ;, Unclosed Comment")

def test_180():
    # Unclosed comment containing inner asterisk
    TestLexer.checkLexer("/* almost closed * but not quite", "Unclosed Comment")

# --- 181-190: Mixed Streams (Full Programs) ---
def test_181():
    # Mutable variable declaration
    TestLexer.checkLexer("let mut count: i32 = 0;", 
                         "let, mut, count, :, i32, =, 0, ;")

def test_182():
    # Function declaration with parameters and return type
    TestLexer.checkLexer("fn add(a: i32, b: i32) -> i32 { return a + b; }", 
                         "fn, add, (, a, :, i32, ,, b, :, i32, ), ->, i32, {, return, a, +, b, ;, }")

def test_183():
    # Struct definition
    TestLexer.checkLexer("struct Point { x: f32, y: f32, active: bool }", 
                         "struct, Point, {, x, :, f32, ,, y, :, f32, ,, active, :, bool, }")

def test_184():
    # If-else conditional branching
    TestLexer.checkLexer("if (x >= 10 && x <= 20) { status = true; } else { status = false; }", 
                         "if, (, x, >=, 10, &&, x, <=, 20, ), {, status, =, true, ;, }, else, {, status, =, false, ;, }")

def test_185():
    # For-in loop with range operator
    TestLexer.checkLexer("for i in 0..10 { total = total + i; }", 
                         "for, i, in, 0, .., 10, {, total, =, total, +, i, ;, }")

def test_186():
    # While loop with embedded comments
    TestLexer.checkLexer("while (n > 0) { // loop body\n n = n - 1; /* decrement */ }", 
                         "while, (, n, >, 0, ), {, n, =, n, -, 1, ;, }")

def test_187():
    # Switch-case-default block
    TestLexer.checkLexer("switch (mode) { case 1: break; default: return nil; }", 
                         "switch, (, mode, ), {, case, 1, :, break, ;, default, :, return, nil, ;, }")

def test_188():
    # String manipulation with escape sequences
    TestLexer.checkLexer('let greeting: string = "Hello\\nWorld"; print_string(greeting);', 
                         "let, greeting, :, string, =, Hello\\nWorld, ;, print_string, (, greeting, ), ;")

def test_189():
    # Struct field access and float arithmetic
    TestLexer.checkLexer("let scale = obj.factor * 1.5e2 + 0.05;", 
                         "let, scale, =, obj, ., factor, *, 1.5e2, +, 0.05, ;")

def test_190():
    # Complete main program with function invocation
    TestLexer.checkLexer("fn main() -> void { println_string(\"Done!\"); }", 
                         "fn, main, (, ), ->, void, {, println_string, (, Done!, ), ;, }")

# --- 191-200: Tricky Edge Cases ---
def test_191():
    # Maximal munch spec rule: int literal followed by identifier
    TestLexer.checkLexer("13ee345", "13, ee345")

def test_192():
    # Number immediately glued to identifier
    TestLexer.checkLexer("100var_name 0x_val", "100, var_name, 0, x_val")

def test_193():
    # Float exponent immediately followed by string and int
    TestLexer.checkLexer('1.5e-3"seconds"42', "1.5e-3, seconds, 42")

def test_194():
    # Compact string assignment and method call
    TestLexer.checkLexer('let msg="val: 12.5";msg.len()', "let, msg, =, val: 12.5, ;, msg, ., len, (, )")

def test_195():
    # Range operator glued between integers with float addition
    TestLexer.checkLexer("1..10+0.5e2", "1, .., 10, +, 0.5e2")

def test_196():
    # Triple dot: int 1, range .., access dot ., int 2
    TestLexer.checkLexer("1...2", "1, .., ., 2")

def test_197():
    # Escaped quote at end causing unclosed string
    TestLexer.checkLexer('"abc\\"', 'Unclosed String: abc\\"')

def test_198():
    # Illegal escape precedence before unclosed quote at EOF
    TestLexer.checkLexer('"abc\\x', "Illegal Escape In String: abc\\x")

def test_199():
    # Code block interrupted by unclosed comment
    TestLexer.checkLexer("let x = /* comment\n 10;", "let, x, =, Unclosed Comment")

def test_200():
    # Unrecognized symbol glued inside expression
    TestLexer.checkLexer("val@2", "val, Error Token @")