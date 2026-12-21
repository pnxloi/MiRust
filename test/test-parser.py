from TestUtils import TestParser

def test_201():
    # Missing function name
    TestParser.checkParser("fn() { print_i32(1); }", 1)

def test_202():
    # Missing parameter parentheses
    TestParser.checkParser("fn main { print_i32(1); }", 1)

def test_203():
    # Missing body block braces
    TestParser.checkParser("fn main() print_i32(1);", 1)

def test_204():
    # Missing statement semicolon
    TestParser.checkParser("fn main() { print_i32(1) }", 1)

def test_205():
    # Missing fn keyword
    TestParser.checkParser("main() { print_i32(1); }", 1)

def test_206():
    # Valid struct with one field
    TestParser.checkParser("struct Point { x: i32 }", "Successful")

def test_207():
    # Empty struct (minimum one field required according to spec)
    TestParser.checkParser("struct Empty {}", 1)

def test_208():
    # Trailing comma in struct fields (Syntax Error)
    TestParser.checkParser("struct Point { x: i32, }", 1)

def test_209():
    # Missing colon in field declaration
    TestParser.checkParser("struct Point { x i32 }", 1)

def test_210():
    # Semicolon separator instead of comma
    TestParser.checkParser("struct Point { x: i32; y: i32 }", 1)

def test_211():
    # Missing struct name
    TestParser.checkParser("struct { x: i32 }", 1)

def test_212():
    # Valid struct with multiple fields
    TestParser.checkParser("struct Vector3D { x: f32, y: f32, z: f32 }", "Successful")

def test_213():
    # Missing braces
    TestParser.checkParser("struct Point x: i32", 1)

def test_214():
    # Missing type in field declaration
    TestParser.checkParser("struct Point { x: }", 1)

def test_215():
    # Field without name
    TestParser.checkParser("struct Point { : i32 }", 1)

def test_216():
    # Valid basic function implicitly returning void
    TestParser.checkParser("fn run() { }", "Successful")

def test_217():
    # Valid function with explicit return type
    TestParser.checkParser("fn get_value() -> i32 { return 5; }", "Successful")

def test_218():
    # Valid function with multiple parameters
    TestParser.checkParser("fn add(a: i32, b: i32) -> i32 { return a + b; }", "Successful")

def test_219():
    # Trailing comma in parameters (Syntax Error)
    TestParser.checkParser("fn add(a: i32,) { }", 1)

def test_220():
    # Parameter missing type
    TestParser.checkParser("fn process(a) { }", 1)

def test_221():
    # Parameter missing colon
    TestParser.checkParser("fn process(a i32) { }", 1)

def test_222():
    # Missing return type after arrow ->
    TestParser.checkParser("fn get_value() -> { }", 1)

def test_223():
    # Nested function definition (Functions must be global)
    TestParser.checkParser("fn main() { fn nested() {} }", 1)

def test_224():
    # Valid function with Box pointer parameter
    TestParser.checkParser("fn process_vector(v: Box<Vector3D>) -> f32 { return 1.0; }", "Successful")

def test_225():
    # Invalid syntax: multiple parameter lists
    TestParser.checkParser("fn func()(a: i32) { }", 1)

def test_226():
    # Valid global type alias for primitive type
    TestParser.checkParser("type MyInt = i32;", "Successful")

def test_227():
    # Valid global type alias for static array type
    TestParser.checkParser("type IntArray = [i32; 10];", "Successful")

def test_228():
    # Invalid type alias: Missing assignment operator '='
    TestParser.checkParser("type MyInt i32;", 1)

def test_229():
    # Invalid type alias: Missing semicolon
    TestParser.checkParser("type MyInt = i32", 1)

def test_230():
    # Invalid type alias: Missing target type
    TestParser.checkParser("type MyInt = ;", 1)

def test_231():
    # Valid local variable: Explicitly typed with initializer
    TestParser.checkParser("fn main() { let x: i32 = 5; }", "Successful")

def test_232():
    # Valid local variable: Explicitly typed, uninitialized (MUST be mut according to your grammar & spec)
    TestParser.checkParser("fn main() { let mut x: i32; }", "Successful")

def test_233():
    # Valid local variable: Implicitly typed with initializer
    TestParser.checkParser("fn main() { let mut x = 5.5; }", "Successful")

def test_234():
    # Valid local variable: Array type declaration
    TestParser.checkParser("fn main() { let arr: [i32; 5] = [1, 2, 3]; }", "Successful")

def test_235():
    # Valid local variable: Box type declaration
    TestParser.checkParser("fn main() { let ptr: Box<i32> = nil; }", "Successful")

def test_236():
    # Valid syntax: Uninitialized variable declaration (mutability/init validated by StaticChecker)
    TestParser.checkParser("fn main() { let x: i32; }", "Successful")

def test_237():
    # Invalid local variable: Multi-variable declaration is strictly forbidden by spec
    TestParser.checkParser("fn main() { let x = 1, y = 2; }", 1)

def test_238():
    # Invalid local variable: Missing 'let' keyword
    TestParser.checkParser("fn main() { mut x = 5; }", 1)

def test_239():
    # Invalid local variable: Missing variable name
    TestParser.checkParser("fn main() { let : i32 = 5; }", 1)

def test_240():
    # Invalid array type syntax: Missing semicolon between type and size
    TestParser.checkParser("fn main() { let arr: [i32 5] = [1]; }", 1)

def test_241():
    # Invalid Box type syntax: Missing angle brackets <>
    TestParser.checkParser("fn main() { let ptr: Box(i32) = nil; }", 1)

def test_242():
    # Invalid global variable: Missing explicit type annotation (Required by globalVarDecl)
    TestParser.checkParser("let x = 5;", 1)

def test_243():
    # Valid syntax: Uninitialized global variable declaration (validated by StaticChecker)
    TestParser.checkParser("let mut x: i32;", "Successful")

def test_244():
    # Invalid local variable: Keyword typo / unexpected identifier
    TestParser.checkParser("fn main() { let mutable x = 5; }", 1)

def test_245():
    # Invalid local variable: Numbers cannot be used as type identifiers
    TestParser.checkParser("fn main() { let x: 123 = 5; }", 1)

def test_246():
    # Valid if statement with block
    TestParser.checkParser("fn main() { if (x > 0) { print_i32(x); } }", "Successful")

def test_247():
    # Valid if-else with single statements (no braces)
    TestParser.checkParser("fn main() { if (x > 0) print_i32(1); else print_i32(0); }", "Successful")

def test_248():
    # Invalid if: Missing parentheses around condition
    TestParser.checkParser("fn main() { if x > 0 { print_i32(x); } }", 1)

def test_249():
    # Invalid if: Missing statement/block after condition
    TestParser.checkParser("fn main() { if (x > 0) }", 1)

def test_250():
    # Valid while loop with block
    TestParser.checkParser("fn main() { while (x < 10) { x = x + 1; } }", "Successful")

def test_251():
    # Invalid while: Missing parentheses around condition
    TestParser.checkParser("fn main() { while x < 10 { x = x + 1; } }", 1)

def test_252():
    # Valid for loop using range operator (..)
    TestParser.checkParser("fn main() { for (i in 0 .. 10) { print_i32(i); } }", "Successful")

def test_253():
    # Invalid for loop: Missing 'in' keyword
    TestParser.checkParser("fn main() { for (i 0 .. 10) { print_i32(i); } }", 1)

def test_254():
    # Invalid for loop: Missing range operator '..'
    TestParser.checkParser("fn main() { for (i in 0, 10) { print_i32(i); } }", 1)

def test_255():
    # Invalid for loop: Missing loop variable identifier
    TestParser.checkParser("fn main() { for (in 0 .. 10) { } }", 1)

def test_256():
    # Valid break and continue statements inside loops
    TestParser.checkParser("fn main() { while (true) { if (x) break; else continue; } }", "Successful")

def test_257():
    # Invalid control flow syntax: Missing semicolon for break
    TestParser.checkParser("fn main() { while (true) { break } }", 1)

def test_258():
    # Valid return statement with an expression
    TestParser.checkParser("fn main() -> i32 { return 10 + 5; }", "Successful")

def test_259():
    # Valid return statement without an expression (void)
    TestParser.checkParser("fn main() { return; }", "Successful")

def test_260():
    # Invalid return syntax: Missing semicolon
    TestParser.checkParser("fn main() -> i32 { return 10 }", 1)

def test_261():
    # Valid switch statement with multiple cases and a default clause
    TestParser.checkParser("fn main() { switch (val) { case 1: print_i32(1); break; case 2: print_i32(2); default: print_i32(0); } }", "Successful")

def test_262():
    # Valid switch statement with cases only (default is optional)
    TestParser.checkParser("fn main() { switch (val) { case 1: x = 1; case 2: x = 2; } }", "Successful")

def test_263():
    # Valid switch statement with only default (caseClause is *)
    TestParser.checkParser("fn main() { switch (val) { default: print_i32(0); } }", "Successful")

def test_264():
    # Valid empty switch block (both caseClause* and defaultClause? allow zero occurrences)
    TestParser.checkParser("fn main() { switch (val) { } }", "Successful")

def test_265():
    # Invalid switch: Missing parentheses around control expression
    TestParser.checkParser("fn main() { switch val { case 1: break; } }", 1)

def test_266():
    # Invalid switch: Missing curly braces for the switch body
    TestParser.checkParser("fn main() { switch (val) case 1: break; }", 1)

def test_267():
    # Invalid case: Missing colon ':' after the case expression
    TestParser.checkParser("fn main() { switch (val) { case 1 break; } }", 1)

def test_268():
    # Invalid default: Missing colon ':' after default keyword
    TestParser.checkParser("fn main() { switch (val) { default break; } }", 1)

def test_269():
    # Invalid switch: Multiple default blocks (grammar only allows defaultClause?)
    TestParser.checkParser("fn main() { switch (val) { default: x = 1; default: x = 2; } }", 1)

def test_270():
    # Invalid case: Missing expression between 'case' and ':'
    TestParser.checkParser("fn main() { switch (val) { case : break; } }", 1)

def test_271():
    # Valid precedence: Multiplicative (*) has higher precedence than Additive (+)
    TestParser.checkParser("fn main() { let x = a + b * c; }", "Successful")

def test_272():
    # Valid precedence: Parentheses override default precedence
    TestParser.checkParser("fn main() { let x = (a + b) * c; }", "Successful")

def test_273():
    # Valid unary operators: Right-to-Left associativity for -, !, *
    TestParser.checkParser("fn main() { let x = -a + !b * *c; }", "Successful")

def test_274():
    # Valid logical operators: Logical AND (&&) binds tighter than Logical OR (||)
    TestParser.checkParser("fn main() { let x = a || b && c; }", "Successful")

def test_275():
    # Valid relational expression
    TestParser.checkParser("fn main() { let x = a < b; }", "Successful")

def test_276():
    # Invalid relational: Non-associative operators cannot be chained
    TestParser.checkParser("fn main() { let x = a < b < c; }", 1)

def test_277():
    # Valid equality expression
    TestParser.checkParser("fn main() { let x = a == b; }", "Successful")

def test_278():
    # Invalid equality: Non-associative operators cannot be chained
    TestParser.checkParser("fn main() { let x = a == b == c; }", 1)

def test_279():
    # Valid mixed relational and equality: evaluates to (a < b) == (c > d)
    TestParser.checkParser("fn main() { let x = a < b == c > d; }", "Successful")

def test_280():
    # Invalid sequence of binary operators without operands
    TestParser.checkParser("fn main() { let x = a + / b; }", 1)

def test_281():
    # Valid assignment: Right-to-Left associativity allows chaining
    TestParser.checkParser("fn main() { a = b = c; }", "Successful")

def test_282():
    # Invalid assignment: Left hand side (1) is not an LValue
    TestParser.checkParser("fn main() { 1 = a; }", 1)

def test_283():
    # Valid Left-to-Right associativity for multiplicative operators
    TestParser.checkParser("fn main() { let x = a % b / c; }", "Successful")

def test_284():
    # Invalid expression: Missing right operand for binary operator
    TestParser.checkParser("fn main() { let x = a + ; }", 1)

def test_285():
    # Valid complex expression mixing precedence levels
    TestParser.checkParser("fn main() { a = -b[0].c * (d + e) / func(g, h) || !i; }", "Successful")

def test_286():
    # Valid array literal with multiple expressions
    TestParser.checkParser("fn main() { let arr = [1, 2 + 3, a * b]; }", "Successful")

def test_287():
    # Invalid array literal: Empty array literals are not allowed by grammar
    TestParser.checkParser("fn main() { let arr = []; }", 1)

def test_288():
    # Valid struct literal (instantiation)
    TestParser.checkParser("fn main() { let p = Point { x: 1.0, y: 2.0 }; }", "Successful")

def test_289():
    # Invalid struct literal: Empty struct literals are not allowed by grammar
    TestParser.checkParser("fn main() { let p = Point { }; }", 1)

def test_290():
    # Valid array index access
    TestParser.checkParser("fn main() { let x = arr[0]; arr[i + 1] = 5; }", "Successful")

def test_291():
    # Valid struct field access (chained)
    TestParser.checkParser("fn main() { let x = obj.field1.field2; }", "Successful")

def test_292():
    # Valid complex access: Mixing array indexing, field access, and dereferencing
    TestParser.checkParser("fn main() { let x = (*boxes[0]).x; }", "Successful")

def test_293():
    # Valid function call with arguments
    TestParser.checkParser("fn main() { process(1, arr[0], obj.x); }", "Successful")

def test_294():
    # Invalid syntax: Trailing comma in function arguments
    TestParser.checkParser("fn main() { process(1, 2, ); }", 1)

def test_295():
    # Invalid field access: Missing identifier after the dot
    TestParser.checkParser("fn main() { let x = obj.; }", 1)

def test_296():
    # Valid full program layout: type alias, struct, global var, and function
    TestParser.checkParser("""
        type MyInt = i32;
        struct Point { x: MyInt, y: MyInt }
        let mut g_count: MyInt = 0;
        fn main() { 
            let p = Point { x: 1, y: 2 }; 
            g_count = g_count + 1;
        }
    """, "Successful")

def test_297():
    # Invalid layout: Executable statements are not allowed at the global scope
    TestParser.checkParser("""
        fn main() {}
        print_i32(10);
    """, 3)

def test_298():
    # Invalid layout: Struct declarations must be global, not inside functions
    TestParser.checkParser("""
        fn main() {
            struct Point { x: i32 }
        }
    """, 3)

def test_299():
    # Invalid program: Program must contain at least one global declaration (empty file is invalid)
    TestParser.checkParser("// Just comments and whitespaces here", 1)

def test_300():
    # Valid layout: Declarations can appear in any physical order (forward referencing)
    TestParser.checkParser("""
        fn main() { 
            let p = Point { x: 10 }; 
        }
        struct Point { x: i32 }
    """, "Successful")