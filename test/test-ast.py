import sys
import os
from antlr4 import *

# Add source directory to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

from TestUtils import TestAST

def test_100():
    # Sample test: Minimum program
    TestAST.checkAST(
        "fn main() { print_i32(1); }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([ExprStmt(CallExpr(Id(print_i32), [IntLiteral(1)]))]))])"
    )

def test_101():
    # Implicit void return
    TestAST.checkAST(
        "fn main() {}",
        "Program([FuncDecl(Id(main), [], VoidType, Block([]))])"
    )

def test_102():
    # Explicit void return
    TestAST.checkAST(
        "fn cleanup() -> void {}",
        "Program([FuncDecl(Id(cleanup), [], VoidType, Block([]))])"
    )

def test_103():
    # Single primitive parameter
    TestAST.checkAST(
        "fn inc(x: i32) -> i32 {}",
        "Program([FuncDecl(Id(inc), [VarDecl(Id(x), IntType, None, False)], IntType, Block([]))])"
    )

def test_104():
    # Multiple primitive parameters
    TestAST.checkAST(
        "fn record(id: i32, rate: f32, active: bool, tag: string) -> void {}",
        "Program([FuncDecl(Id(record), [VarDecl(Id(id), IntType, None, False), VarDecl(Id(rate), FloatType, None, False), VarDecl(Id(active), BoolType, None, False), VarDecl(Id(tag), StringType, None, False)], VoidType, Block([]))])"
    )

def test_105():
    # Static array parameter and return
    TestAST.checkAST(
        "fn transform(arr: [i32; 8]) -> [i32; 8] {}",
        "Program([FuncDecl(Id(transform), [VarDecl(Id(arr), ArrayType(IntType, 8), None, False)], ArrayType(IntType, 8), Block([]))])"
    )

def test_106():
    # Single-field struct
    TestAST.checkAST(
        "struct Number { value: i32 }",
        "Program([StructDecl(Id(Number), [VarDecl(Id(value), IntType, None, False)])])"
    )

def test_107():
    # Multi-field struct
    TestAST.checkAST(
        "struct Vector3D { x: f32, y: f32, z: f32 }",
        "Program([StructDecl(Id(Vector3D), [VarDecl(Id(x), FloatType, None, False), VarDecl(Id(y), FloatType, None, False), VarDecl(Id(z), FloatType, None, False)])])"
    )

def test_108():
    # Struct with array and Box fields
    TestAST.checkAST(
        "struct Container { items: [i32; 10], next: Box<Container> }",
        "Program([StructDecl(Id(Container), [VarDecl(Id(items), ArrayType(IntType, 10), None, False), VarDecl(Id(next), BoxType(NamedType(Id(Container))), None, False)])])"
    )

def test_109():
    # Primitive type alias
    TestAST.checkAST(
        "type CoreInt = i32;",
        "Program([TypeAliasDecl(Id(CoreInt), IntType)])"
    )

def test_110():
    # Array type alias
    TestAST.checkAST(
        "type Row = [f32; 4];",
        "Program([TypeAliasDecl(Id(Row), ArrayType(FloatType, 4))])"
    )

def test_111():
    # Immutable global variable
    TestAST.checkAST(
        "let MAX_BUFFER: i32 = 1024;",
        "Program([VarDecl(Id(MAX_BUFFER), IntType, IntLiteral(1024), False)])"
    )

def test_112():
    # Mutable global variable
    TestAST.checkAST(
        "let mut is_running: bool = true;",
        "Program([VarDecl(Id(is_running), BoolType, BoolLiteral(True), True)])"
    )

def test_113():
    # Explicitly typed local variables
    TestAST.checkAST(
        "fn main() { let a: i32 = 10; let mut b: f32 = 2.5; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(a), IntType, IntLiteral(10), False), VarDecl(Id(b), FloatType, FloatLiteral(2.5), True)]))])"
    )

def test_114():
    # Uninitialized and type-inferred variables
    TestAST.checkAST(
        "fn main() { let mut uninit: i32; let auto_var = \"test\"; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(uninit), IntType, None, True), VarDecl(Id(auto_var), None, StringLiteral(\"test\"), False)]))])"
    )

def test_115():
    # Mixed global declarations layout
    TestAST.checkAST(
        "struct Meta { id: i32 } type ID = i32; let GLOBAL_ID: ID = 1; fn run() {}",
        "Program([StructDecl(Id(Meta), [VarDecl(Id(id), IntType, None, False)]), TypeAliasDecl(Id(ID), IntType), VarDecl(Id(GLOBAL_ID), NamedType(Id(ID)), IntLiteral(1), False), FuncDecl(Id(run), [], VoidType, Block([]))])"
    )

def test_116():
    # Box return type
    TestAST.checkAST(
        "fn make_box() -> Box<i32> {}",
        "Program([FuncDecl(Id(make_box), [], BoxType(IntType), Block([]))])"
    )

def test_117():
    # Box parameter
    TestAST.checkAST(
        "fn consume_box(b: Box<f32>) {}",
        "Program([FuncDecl(Id(consume_box), [VarDecl(Id(b), BoxType(FloatType), None, False)], VoidType, Block([]))])"
    )

def test_118():
    # Array pointer return type
    TestAST.checkAST(
        "fn alloc_arr() -> Box<[i32; 10]> {}",
        "Program([FuncDecl(Id(alloc_arr), [], BoxType(ArrayType(IntType, 10)), Block([]))])"
    )

def test_119():
    # Nested box return type
    TestAST.checkAST(
        "fn deep_box() -> Box<Box<i32>> {}",
        "Program([FuncDecl(Id(deep_box), [], BoxType(BoxType(IntType)), Block([]))])"
    )

def test_120():
    # Box of struct return type
    TestAST.checkAST(
        "fn new_node() -> Box<Node> {}",
        "Program([FuncDecl(Id(new_node), [], BoxType(NamedType(Id(Node))), Block([]))])"
    )

def test_121():
    # Box_new allocation return
    TestAST.checkAST(
        "fn wrap(x: i32) -> Box<i32> { return Box_new(x); }",
        "Program([FuncDecl(Id(wrap), [VarDecl(Id(x), IntType, None, False)], BoxType(IntType), Block([Return(CallExpr(Id(Box_new), [Id(x)]))]))])"
    )

def test_122():
    # Multiple box parameters
    TestAST.checkAST(
        "fn swap_boxes(a: Box<i32>, b: Box<i32>) -> void {}",
        "Program([FuncDecl(Id(swap_boxes), [VarDecl(Id(a), BoxType(IntType), None, False), VarDecl(Id(b), BoxType(IntType), None, False)], VoidType, Block([]))])"
    )

def test_123():
    # Box dereference return
    TestAST.checkAST(
        "fn unbox(b: Box<i32>) -> i32 { return *b; }",
        "Program([FuncDecl(Id(unbox), [VarDecl(Id(b), BoxType(IntType), None, False)], IntType, Block([Return(UnaryOp('*', Id(b)))]))])"
    )

def test_124():
    # Array of boxes parameter and return
    TestAST.checkAST(
        "fn process_boxes(arr: [Box<string>; 4]) -> [Box<string>; 4] {}",
        "Program([FuncDecl(Id(process_boxes), [VarDecl(Id(arr), ArrayType(BoxType(StringType), 4), None, False)], ArrayType(BoxType(StringType), 4), Block([]))])"
    )

def test_125():
    # Box of array of box return type
    TestAST.checkAST(
        "fn complex_ptr() -> Box<[Box<f32>; 2]> {}",
        "Program([FuncDecl(Id(complex_ptr), [], BoxType(ArrayType(BoxType(FloatType), 2)), Block([]))])"
    )

def test_126():
    # If without else, single statement body
    TestAST.checkAST(
        "fn main() { if (x > 0) return; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([If(BinaryOp('>', Id(x), IntLiteral(0)), Return(None), None)]))])"
    )

def test_127():
    # If without else, block body
    TestAST.checkAST(
        "fn main() { if (x > 0) { x = 1; } }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([If(BinaryOp('>', Id(x), IntLiteral(0)), Block([ExprStmt(Assign(Id(x), IntLiteral(1)))]), None)]))])"
    )

def test_128():
    # If-else statement with block bodies
    TestAST.checkAST(
        "fn main() { if (flag) { x = 1; } else { x = 2; } }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([If(Id(flag), Block([ExprStmt(Assign(Id(x), IntLiteral(1)))]), Block([ExprStmt(Assign(Id(x), IntLiteral(2)))]))]))])"
    )

def test_129():
    # Dangling else binding to nearest if
    TestAST.checkAST(
        "fn main() { if (a) if (b) x = 1; else x = 2; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([If(Id(a), If(Id(b), ExprStmt(Assign(Id(x), IntLiteral(1))), ExprStmt(Assign(Id(x), IntLiteral(2)))), None)]))])"
    )

def test_130():
    # If-else-if ladder
    TestAST.checkAST(
        "fn main() { if (a) x = 1; else if (b) x = 2; else x = 3; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([If(Id(a), ExprStmt(Assign(Id(x), IntLiteral(1))), If(Id(b), ExprStmt(Assign(Id(x), IntLiteral(2))), ExprStmt(Assign(Id(x), IntLiteral(3)))))]))])"
    )

def test_131():
    # While loop with block body
    TestAST.checkAST(
        "fn main() { while (i < 10) { i = i + 1; } }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([While(BinaryOp('<', Id(i), IntLiteral(10)), Block([ExprStmt(Assign(Id(i), BinaryOp('+', Id(i), IntLiteral(1))))]))]))])"
    )

def test_132():
    # While loop with single statement body
    TestAST.checkAST(
        "fn main() { while (running) check(); }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([While(Id(running), ExprStmt(CallExpr(Id(check), [])))]))])"
    )

def test_133():
    # Range-based for loop with block body
    TestAST.checkAST(
        "fn main() { for (i in 0..10) { print_i32(i); } }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([For(Id(i), IntLiteral(0), IntLiteral(10), Block([ExprStmt(CallExpr(Id(print_i32), [Id(i)]))]))]))])"
    )

def test_134():
    # Range-based for loop with single statement body
    TestAST.checkAST(
        "fn main() { for (idx in 1..n) sum = sum + idx; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([For(Id(idx), IntLiteral(1), Id(n), ExprStmt(Assign(Id(sum), BinaryOp('+', Id(sum), Id(idx)))))]))])"
    )

def test_135():
    # Loop jump controls: break and continue
    TestAST.checkAST(
        "fn main() { while (true) { if (flag) break; continue; } }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([While(BoolLiteral(True), Block([If(Id(flag), Break(), None), Continue()]))]))])"
    )

def test_136():
    # Return void without expression
    TestAST.checkAST(
        "fn main() { return; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([Return(None)]))])"
    )

def test_137():
    # Return statement with expression
    TestAST.checkAST(
        "fn get_val() -> i32 { return 42; }",
        "Program([FuncDecl(Id(get_val), [], IntType, Block([Return(IntLiteral(42))]))])"
    )

def test_138():
    # Standalone nested block scope
    TestAST.checkAST(
        "fn main() { { let x: i32 = 1; } }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([Block([VarDecl(Id(x), IntType, IntLiteral(1), False)])]))])"
    )

def test_139():
    # Deeply nested scopes
    TestAST.checkAST(
        "fn main() { { { { let mut a: i32 = 0; } } } }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([Block([Block([Block([VarDecl(Id(a), IntType, IntLiteral(0), True)])])])]))])"
    )

def test_140():
    # Nested loops with conditional branching and break
    TestAST.checkAST(
        "fn main() { while (running) { for (i in 0..5) { if (i == 2) break; else continue; } } }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([While(Id(running), Block([For(Id(i), IntLiteral(0), IntLiteral(5), Block([If(BinaryOp('==', Id(i), IntLiteral(2)), Break(), Continue())]))]))]))])"
    )

def test_141():
    # Switch with case arms and default clause
    TestAST.checkAST(
        "fn main() { switch (x) { case 1: break; default: break; } }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([Switch(Id(x), [Case(IntLiteral(1), [Break()])], [Break()])]))])"
    )

def test_142():
    # Switch without default clause
    TestAST.checkAST(
        "fn main() { switch (val) { case 0: return; case 1: x = 10; } }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([Switch(Id(val), [Case(IntLiteral(0), [Return(None)]), Case(IntLiteral(1), [ExprStmt(Assign(Id(x), IntLiteral(10)))])], None)]))])"
    )

def test_143():
    # Multiple statements in case arm
    TestAST.checkAST(
        "fn main() { switch (x) { case 1: let y = 2; print_i32(y); break; default: print_i32(0); } }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([Switch(Id(x), [Case(IntLiteral(1), [VarDecl(Id(y), None, IntLiteral(2), False), ExprStmt(CallExpr(Id(print_i32), [Id(y)])), Break()])], [ExprStmt(CallExpr(Id(print_i32), [IntLiteral(0)]))])]))])"
    )

def test_144():
    # Empty case arm and empty default
    TestAST.checkAST(
        "fn main() { switch (c) { case 1: case 2: count = count + 1; break; default: } }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([Switch(Id(c), [Case(IntLiteral(1), []), Case(IntLiteral(2), [ExprStmt(Assign(Id(count), BinaryOp('+', Id(count), IntLiteral(1)))), Break()])], [])]))])"
    )

def test_145():
    # Boolean switch expression and nested block in case
    TestAST.checkAST(
        "fn main() { switch (flag) { case true: { let mut a: i32 = 1; } break; case false: break; } }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([Switch(Id(flag), [Case(BoolLiteral(True), [Block([VarDecl(Id(a), IntType, IntLiteral(1), True)]), Break()]), Case(BoolLiteral(False), [Break()])], None)]))])"
    )

def test_146():
    # 1D array literal
    TestAST.checkAST(
        "fn main() { let arr = [1, 2, 3]; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(arr), None, ArrayLiteral([IntLiteral(1), IntLiteral(2), IntLiteral(3)]), False)]))])"
    )

def test_147():
    # Typed array declaration
    TestAST.checkAST(
        "fn main() { let arr: [f32; 2] = [1.0, 2.0]; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(arr), ArrayType(FloatType, 2), ArrayLiteral([FloatLiteral(1.0), FloatLiteral(2.0)]), False)]))])"
    )

def test_148():
    # Multidimensional array type alias
    TestAST.checkAST(
        "type Matrix = [[i32; 2]; 3];",
        "Program([TypeAliasDecl(Id(Matrix), ArrayType(ArrayType(IntType, 2), 3))])"
    )

def test_149():
    # Nested array literal
    TestAST.checkAST(
        "fn main() { let grid = [[1, 2], [3, 4]]; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(grid), None, ArrayLiteral([ArrayLiteral([IntLiteral(1), IntLiteral(2)]), ArrayLiteral([IntLiteral(3), IntLiteral(4)])]), False)]))])"
    )

def test_150():
    # Single-field struct instantiation
    TestAST.checkAST(
        "fn main() { let p = Point { x: 10 }; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(p), None, StructInit(Id(Point), [FieldInit(Id(x), IntLiteral(10))]), False)]))])"
    )

def test_151():
    # Multi-field struct instantiation
    TestAST.checkAST(
        "fn main() { let p = Point { y: 2.5, x: 1.0 }; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(p), None, StructInit(Id(Point), [FieldInit(Id(y), FloatLiteral(2.5)), FieldInit(Id(x), FloatLiteral(1.0))]), False)]))])"
    )

def test_152():
    # Array element update
    TestAST.checkAST(
        "fn main() { arr[0] = 5; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([ExprStmt(Assign(ArrayCell(Id(arr), IntLiteral(0)), IntLiteral(5)))]))])"
    )

def test_153():
    # Struct field update
    TestAST.checkAST(
        "fn main() { p.x = 42; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([ExprStmt(Assign(FieldAccess(Id(p), Id(x)), IntLiteral(42)))]))])"
    )

def test_154():
    # Struct with array field initialization
    TestAST.checkAST(
        "fn main() { let b = Buffer { data: [1, 2] }; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(b), None, StructInit(Id(Buffer), [FieldInit(Id(data), ArrayLiteral([IntLiteral(1), IntLiteral(2)]))]), False)]))])"
    )

def test_155():
    # Multidimensional array cell assignment
    TestAST.checkAST(
        "fn main() { matrix[1][2] = 99; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([ExprStmt(Assign(ArrayCell(ArrayCell(Id(matrix), IntLiteral(1)), IntLiteral(2)), IntLiteral(99)))]))])"
    )

def test_156():
    # Zero argument function call
    TestAST.checkAST(
        "fn main() { run(); }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([ExprStmt(CallExpr(Id(run), []))]))])"
    )

def test_157():
    # Single argument function call
    TestAST.checkAST(
        "fn main() { print_i32(42); }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([ExprStmt(CallExpr(Id(print_i32), [IntLiteral(42)]))]))])"
    )

def test_158():
    # Multiple arguments function call
    TestAST.checkAST(
        "fn main() { set_pos(10, 20, 30); }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([ExprStmt(CallExpr(Id(set_pos), [IntLiteral(10), IntLiteral(20), IntLiteral(30)]))]))])"
    )

def test_159():
    # Nested function call as argument
    TestAST.checkAST(
        "fn main() { process(eval(x)); }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([ExprStmt(CallExpr(Id(process), [CallExpr(Id(eval), [Id(x)])]))]))])"
    )

def test_160():
    # Multiple nested function calls as arguments
    TestAST.checkAST(
        "fn main() { add(get_x(), get_y()); }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([ExprStmt(CallExpr(Id(add), [CallExpr(Id(get_x), []), CallExpr(Id(get_y), [])]))]))])"
    )

def test_161():
    # Function call in binary expression
    TestAST.checkAST(
        "fn main() { let res = get_base() + 5; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(res), None, BinaryOp('+', CallExpr(Id(get_base), []), IntLiteral(5)), False)]))])"
    )

def test_162():
    # Complex expressions as call arguments
    TestAST.checkAST(
        "fn main() { compute(a + 1, b * 2); }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([ExprStmt(CallExpr(Id(compute), [BinaryOp('+', Id(a), IntLiteral(1)), BinaryOp('*', Id(b), IntLiteral(2))]))]))])"
    )

def test_163():
    # Function call in return statement
    TestAST.checkAST(
        "fn forward() -> i32 { return calculate(); }",
        "Program([FuncDecl(Id(forward), [], IntType, Block([Return(CallExpr(Id(calculate), []))]))])"
    )

def test_164():
    # Function call in condition expression
    TestAST.checkAST(
        "fn main() { if (is_ready()) { start(); } }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([If(CallExpr(Id(is_ready), []), Block([ExprStmt(CallExpr(Id(start), []))]), None)]))])"
    )

def test_165():
    # Deeply nested function invocation chain
    TestAST.checkAST(
        "fn main() { f(g(h(x))); }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([ExprStmt(CallExpr(Id(f), [CallExpr(Id(g), [CallExpr(Id(h), [Id(x)])])]))]))])"
    )

def test_166():
    # Unary minus operator
    TestAST.checkAST(
        "fn main() { let x = -a; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, UnaryOp('-', Id(a)), False)]))])"
    )

def test_167():
    # Logical NOT operator
    TestAST.checkAST(
        "fn main() { let x = !flag; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, UnaryOp('!', Id(flag)), False)]))])"
    )

def test_168():
    # Unary pointer dereference
    TestAST.checkAST(
        "fn main() { let x = *ptr; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, UnaryOp('*', Id(ptr)), False)]))])"
    )

def test_169():
    # Chained unary operators right-to-left associativity
    TestAST.checkAST(
        "fn main() { let x = - -y; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, UnaryOp('-', UnaryOp('-', Id(y))), False)]))])"
    )

def test_170():
    # Multiplicative precedence over additive
    TestAST.checkAST(
        "fn main() { let x = a + b * c; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('+', Id(a), BinaryOp('*', Id(b), Id(c))), False)]))])"
    )

def test_171():
    # Multiplicative left-to-right associativity
    TestAST.checkAST(
        "fn main() { let x = a * b / c % d; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('%', BinaryOp('/', BinaryOp('*', Id(a), Id(b)), Id(c)), Id(d)), False)]))])"
    )

def test_172():
    # Additive left-to-right associativity
    TestAST.checkAST(
        "fn main() { let x = a - b + c - d; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('-', BinaryOp('+', BinaryOp('-', Id(a), Id(b)), Id(c)), Id(d)), False)]))])"
    )

def test_173():
    # Additive precedence over relational
    TestAST.checkAST(
        "fn main() { let x = a + b < c - d; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('<', BinaryOp('+', Id(a), Id(b)), BinaryOp('-', Id(c), Id(d))), False)]))])"
    )

def test_174():
    # Relational comparison operators
    TestAST.checkAST(
        "fn main() { let x = a <= b + 1; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('<=', Id(a), BinaryOp('+', Id(b), IntLiteral(1))), False)]))])"
    )

def test_175():
    # Relational precedence over equality
    TestAST.checkAST(
        "fn main() { let x = a > b == c <= d; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('==', BinaryOp('>', Id(a), Id(b)), BinaryOp('<=', Id(c), Id(d))), False)]))])"
    )

def test_176():
    # Equality operator not equal
    TestAST.checkAST(
        "fn main() { let x = a != b + 2; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('!=', Id(a), BinaryOp('+', Id(b), IntLiteral(2))), False)]))])"
    )

def test_177():
    # Equality precedence over logical AND
    TestAST.checkAST(
        "fn main() { let x = a == b && c != d; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('&&', BinaryOp('==', Id(a), Id(b)), BinaryOp('!=', Id(c), Id(d))), False)]))])"
    )

def test_178():
    # Logical AND left-to-right associativity
    TestAST.checkAST(
        "fn main() { let x = a && b && c; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('&&', BinaryOp('&&', Id(a), Id(b)), Id(c)), False)]))])"
    )

def test_179():
    # Logical AND precedence over logical OR
    TestAST.checkAST(
        "fn main() { let x = a || b && c; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('||', Id(a), BinaryOp('&&', Id(b), Id(c))), False)]))])"
    )

def test_180():
    # Logical OR left-to-right associativity
    TestAST.checkAST(
        "fn main() { let x = a || b || c; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('||', BinaryOp('||', Id(a), Id(b)), Id(c)), False)]))])"
    )

def test_181():
    # Unary operators precedence over multiplicative
    TestAST.checkAST(
        "fn main() { let x = -a * *b; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('*', UnaryOp('-', Id(a)), UnaryOp('*', Id(b))), False)]))])"
    )

def test_182():
    # Parentheses overriding operator precedence
    TestAST.checkAST(
        "fn main() { let x = (a + b) * c; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('*', BinaryOp('+', Id(a), Id(b)), Id(c)), False)]))])"
    )

def test_183():
    # Deeply nested parenthesized arithmetic
    TestAST.checkAST(
        "fn main() { let x = ((a + b) * (c - d)) / e; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('/', BinaryOp('*', BinaryOp('+', Id(a), Id(b)), BinaryOp('-', Id(c), Id(d))), Id(e)), False)]))])"
    )

def test_184():
    # Mixed boolean logic with negation and grouping
    TestAST.checkAST(
        "fn main() { let x = !(a == b) || c && d; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('||', UnaryOp('!', BinaryOp('==', Id(a), Id(b))), BinaryOp('&&', Id(c), Id(d))), False)]))])"
    )

def test_185():
    # Complex expression across full operator spectrum
    TestAST.checkAST(
        "fn main() { let x = a + b * c > d && !e == false; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, BinaryOp('&&', BinaryOp('>', BinaryOp('+', Id(a), BinaryOp('*', Id(b), Id(c))), Id(d)), BinaryOp('==', UnaryOp('!', Id(e)), BoolLiteral(False))), False)]))])"
    )

def test_186():
    # Chained field access
    TestAST.checkAST(
        "fn main() { let x = a.b.c; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, FieldAccess(FieldAccess(Id(a), Id(b)), Id(c)), False)]))])"
    )

def test_187():
    # Multidimensional array indexing
    TestAST.checkAST(
        "fn main() { let x = arr[i][j][k]; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, ArrayCell(ArrayCell(ArrayCell(Id(arr), Id(i)), Id(j)), Id(k)), False)]))])"
    )

def test_188():
    # Nested array indexing expression
    TestAST.checkAST(
        "fn main() { let x = arr[matrix[0][1]]; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, ArrayCell(Id(arr), ArrayCell(ArrayCell(Id(matrix), IntLiteral(0)), IntLiteral(1))), False)]))])"
    )

def test_189():
    # Field access on array element
    TestAST.checkAST(
        "fn main() { let x = users[0].name; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, FieldAccess(ArrayCell(Id(users), IntLiteral(0)), Id(name)), False)]))])"
    )

def test_190():
    # Array indexing on struct field
    TestAST.checkAST(
        "fn main() { let x = player.scores[i]; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, ArrayCell(FieldAccess(Id(player), Id(scores)), Id(i)), False)]))])"
    )

def test_191():
    # Dereference on struct field
    TestAST.checkAST(
        "fn main() { let x = *node.next; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, UnaryOp('*', FieldAccess(Id(node), Id(next))), False)]))])"
    )

def test_192():
    # Field access on dereferenced pointer
    TestAST.checkAST(
        "fn main() { let x = (*ptr).value; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, FieldAccess(UnaryOp('*', Id(ptr)), Id(value)), False)]))])"
    )

def test_193():
    # Array indexing on function return
    TestAST.checkAST(
        "fn main() { let x = get_items()[0]; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, ArrayCell(CallExpr(Id(get_items), []), IntLiteral(0)), False)]))])"
    )

def test_194():
    # Field access on function return
    TestAST.checkAST(
        "fn main() { let x = get_user().id; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, FieldAccess(CallExpr(Id(get_user), []), Id(id)), False)]))])"
    )

def test_195():
    # Dereference of array element from function return field
    TestAST.checkAST(
        "fn main() { let x = *f().arr[1]; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([VarDecl(Id(x), None, UnaryOp('*', ArrayCell(FieldAccess(CallExpr(Id(f), []), Id(arr)), IntLiteral(1))), False)]))])"
    )

def test_196():
    # Nested complex access assignment target
    TestAST.checkAST(
        "fn main() { (*nodes[0]).next.items[idx] = 10; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([ExprStmt(Assign(ArrayCell(FieldAccess(FieldAccess(UnaryOp('*', ArrayCell(Id(nodes), IntLiteral(0))), Id(next)), Id(items)), Id(idx)), IntLiteral(10)))]))])"
    )

def test_197():
    # Simple right-associative chained assignment
    TestAST.checkAST(
        "fn main() { x = y = 5; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([ExprStmt(Assign(Id(x), Assign(Id(y), IntLiteral(5))))]))])"
    )

def test_198():
    # Multi-variable chained assignment
    TestAST.checkAST(
        "fn main() { a = b = c = 10; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([ExprStmt(Assign(Id(a), Assign(Id(b), Assign(Id(c), IntLiteral(10)))))]))])"
    )

def test_199():
    # Member targets chained assignment
    TestAST.checkAST(
        "fn main() { a.b = c.d = 1; }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([ExprStmt(Assign(FieldAccess(Id(a), Id(b)), Assign(FieldAccess(Id(c), Id(d)), IntLiteral(1))))]))])"
    )

def test_200():
    # Chained assignment in condition expression
    TestAST.checkAST(
        "fn main() { while (x = y = true) {} }",
        "Program([FuncDecl(Id(main), [], VoidType, Block([While(Assign(Id(x), Assign(Id(y), BoolLiteral(True))), Block([]))]))])"
    )