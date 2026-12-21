from checker.StaticChecker import StaticChecker
from checker.StaticError import *
from TestUtils import TestChecker
from utils.AST import *


def test_1():
    source = "fn main() -> void { let x: i32 = 1; let x: i32 = 2; }"
    TestChecker.checkChecker(source, "Redeclared(Variable,x)")

def test_2():
    source = "let a: i32 = 1; let a: i32 = 2; fn main() -> void {}"
    TestChecker.checkChecker(source, "Redeclared(Variable,a)")

def test_3():
    source = "fn foo() -> void {} fn foo() -> void {} fn main() -> void {}"
    TestChecker.checkChecker(source, "Redeclared(Function,foo)")

def test_4():
    source = "fn calculate(a: i32, a: f32) -> void {} fn main() -> void {}"
    TestChecker.checkChecker(source, "Redeclared(Parameter,a)")

def test_5():
    source = "struct Point { x: f32, x: f32 } fn main() -> void {}"
    TestChecker.checkChecker(source, "Redeclared(Field,x)")

def test_6():
    source = "struct Point { x: f32 } struct Point { y: f32 } fn main() -> void {}"
    TestChecker.checkChecker(source, "Redeclared(Struct,Point)")

def test_7():
    source = "type MyInt = i32; type MyInt = f32; fn main() -> void {}"
    TestChecker.checkChecker(source, "Redeclared(TypeAlias,MyInt)")

def test_8():
    source = "fn print_i32() -> void {} fn main() -> void {}"
    TestChecker.checkChecker(source, "Redeclared(Function,print_i32)")

def test_9():
    source = "let println: i32 = 10; fn main() -> void {}"
    TestChecker.checkChecker(source, "Redeclared(Variable,println)")

def test_10():
    source = "fn item() -> void {} struct item { id: i32 } fn main() -> void {}"
    TestChecker.checkChecker(source, "Redeclared(Struct,item)")

def test_11():
    source = "fn main() -> void { let y = x + 1; }"
    TestChecker.checkChecker(source, "Undeclared(Variable,x)")

def test_12():
    source = "fn main() -> void { val = 10; }"
    TestChecker.checkChecker(source, "Undeclared(Variable,val)")

def test_13():
    source = "fn main() -> void { unknown_func(); }"
    TestChecker.checkChecker(source, "Undeclared(Function,unknown_func)")

def test_14():
    source = "fn main() -> void { let x: NonExistentType = 1; }"
    TestChecker.checkChecker(source, "Undeclared(Type,NonExistentType)")

def test_15():
    source = "fn process(data: MissingType) -> void {} fn main() -> void {}"
    TestChecker.checkChecker(source, "Undeclared(Type,MissingType)")

def test_16():
    source = "fn main() -> void { let p = MysteryStruct { a: 1 }; }"
    TestChecker.checkChecker(source, "Undeclared(Struct,MysteryStruct)")

def test_17():
    source = "struct Point { x: f32, y: f32 } fn main() -> void { let p = Point { x: 1.0, y: 2.0 }; let z = p.z; }"
    TestChecker.checkChecker(source, "Undeclared(Field,z)")

def test_18():
    source = "fn main() -> void { let print_i32 = 100; print_i32(100); }"
    TestChecker.checkChecker(source, "Undeclared(Function,print_i32)")

def test_19():
    source = "fn main() -> void { { let temp = 42; } let b = temp; }"
    TestChecker.checkChecker(source, "Undeclared(Variable,temp)")

def test_20():
    source = "fn main() -> void { if (1) {} }"
    TestChecker.checkChecker(source, "TypeMismatchInStatement(If(IntLiteral(1), Block([]), None))")

def test_21():
    source = 'fn main() -> void { if ("true") {} }'
    TestChecker.checkChecker(source, 'TypeMismatchInStatement(If(StringLiteral("true"), Block([]), None))')

def test_22():
    source = "fn main() -> void { while (1) {} }"
    TestChecker.checkChecker(source, "TypeMismatchInStatement(While(IntLiteral(1), Block([])))")

def test_23():
    source = "fn main() -> void { while (1.5) {} }"
    TestChecker.checkChecker(source, "TypeMismatchInStatement(While(FloatLiteral(1.5), Block([])))")

def test_24():
    source = "fn main() -> void { for (i in 1.0..10) {} }"
    TestChecker.checkChecker(source, "TypeMismatchInStatement(For(Id(i), FloatLiteral(1.0), IntLiteral(10), Block([])))")

def test_25():
    source = "fn main() -> void { for (i in 0..10.5) {} }"
    TestChecker.checkChecker(source, "TypeMismatchInStatement(For(Id(i), IntLiteral(0), FloatLiteral(10.5), Block([])))")

def test_26():
    source = "fn main() -> void { switch (1.5) { case 1: break; } }"
    TestChecker.checkChecker(source, "TypeMismatchInStatement(Switch(FloatLiteral(1.5), [Case(IntLiteral(1), [Break()])], None))")

def test_27():
    source = 'fn main() -> void { switch ("text") { case 1: break; } }'
    TestChecker.checkChecker(source, 'TypeMismatchInStatement(Switch(StringLiteral("text"), [Case(IntLiteral(1), [Break()])], None))')

def test_28():
    source = "fn main() -> void { switch (1) { case true: break; } }"
    TestChecker.checkChecker(source, "TypeMismatchInStatement(Switch(IntLiteral(1), [Case(BoolLiteral(True), [Break()])], None))")

def test_29():
    source = "fn main() -> void { switch (true) { case 1: break; } }"
    TestChecker.checkChecker(source, "TypeMismatchInStatement(Switch(BoolLiteral(True), [Case(IntLiteral(1), [Break()])], None))")

def test_30():
    source = "fn main() -> void { return 1; }"
    TestChecker.checkChecker(source, "TypeMismatchInStatement(Return(IntLiteral(1)))")

def test_31():
    source = "fn foo() -> i32 { return; } fn main() -> void {}"
    TestChecker.checkChecker(source, "TypeMismatchInStatement(Return(None))")

def test_32():
    source = "fn foo() -> i32 { return 1.5; } fn main() -> void {}"
    TestChecker.checkChecker(source, "TypeMismatchInStatement(Return(FloatLiteral(1.5)))")

def test_33():
    source = 'fn foo() -> bool { return "hello"; } fn main() -> void {}'
    TestChecker.checkChecker(source, 'TypeMismatchInStatement(Return(StringLiteral("hello")))')

def test_34():
    source = "fn foo() -> [i32; 2] { return [1, 2, 3]; } fn main() -> void {}"
    TestChecker.checkChecker(source, "TypeMismatchInStatement(Return(ArrayLiteral([IntLiteral(1), IntLiteral(2), IntLiteral(3)])))")

def test_35():
    source = "fn main() -> void { let x: i32; }"
    TestChecker.checkChecker(source, "TypeMismatchInStatement(VarDecl(Id(x), IntType, None, False))")

def test_36():
    source = "fn main() -> void { let x: i32 = 1.5; }"
    TestChecker.checkChecker(source, "TypeMismatchInStatement(VarDecl(Id(x), IntType, FloatLiteral(1.5), False))")

def test_37():
    source = 'fn main() -> void { let b: bool = "true"; }'
    TestChecker.checkChecker(source, 'TypeMismatchInStatement(VarDecl(Id(b), BoolType, StringLiteral("true"), False))')

def test_38():
    source = "let g: i32 = 2.5; fn main() -> void {}"
    TestChecker.checkChecker(source, "TypeMismatchInStatement(VarDecl(Id(g), IntType, FloatLiteral(2.5), False))")

def test_39():
    source = "fn main() -> void { let x = -(true); }"
    TestChecker.checkChecker(source, """TypeMismatchInExpression(UnaryOp('-', BoolLiteral(True)))""")

def test_40():
    source = 'fn main() -> void { let x = -("abc"); }'
    TestChecker.checkChecker(source, """TypeMismatchInExpression(UnaryOp('-', StringLiteral("abc")))""")

def test_41():
    source = "fn main() -> void { let x = !(1); }"
    TestChecker.checkChecker(source, """TypeMismatchInExpression(UnaryOp('!', IntLiteral(1)))""")

def test_42():
    source = "fn main() -> void { let x = !(1.5); }"
    TestChecker.checkChecker(source, """TypeMismatchInExpression(UnaryOp('!', FloatLiteral(1.5)))""")

def test_43():
    source = "fn main() -> void { let x = *(10); }"
    TestChecker.checkChecker(source, """TypeMismatchInExpression(UnaryOp('*', IntLiteral(10)))""")

def test_44():
    source = 'fn main() -> void { let x = 1 + "hello"; }'
    TestChecker.checkChecker(source, """TypeMismatchInExpression(BinaryOp('+', IntLiteral(1), StringLiteral("hello")))""")

def test_45():
    source = "fn main() -> void { let x = 1.5 - true; }"
    TestChecker.checkChecker(source, """TypeMismatchInExpression(BinaryOp('-', FloatLiteral(1.5), BoolLiteral(True)))""")

def test_46():
    source = 'fn main() -> void { let x = "a" * "b"; }'
    TestChecker.checkChecker(source, """TypeMismatchInExpression(BinaryOp('*', StringLiteral("a"), StringLiteral("b")))""")

def test_47():
    source = "fn main() -> void { let x = true / false; }"
    TestChecker.checkChecker(source, """TypeMismatchInExpression(BinaryOp('/', BoolLiteral(True), BoolLiteral(False)))""")

def test_48():
    source = "fn main() -> void { let x = 1.5 % 2; }"
    TestChecker.checkChecker(source, """TypeMismatchInExpression(BinaryOp('%', FloatLiteral(1.5), IntLiteral(2)))""")

def test_49():
    source = "fn main() -> void { let x = 10 % 2.5; }"
    TestChecker.checkChecker(source, """TypeMismatchInExpression(BinaryOp('%', IntLiteral(10), FloatLiteral(2.5)))""")

def test_50():
    source = "fn main() -> void { let x = 1 && true; }"
    TestChecker.checkChecker(source, """TypeMismatchInExpression(BinaryOp('&&', IntLiteral(1), BoolLiteral(True)))""")

def test_51():
    source = "fn main() -> void { let x = false || 0.0; }"
    TestChecker.checkChecker(source, """TypeMismatchInExpression(BinaryOp('||', BoolLiteral(False), FloatLiteral(0.0)))""")

def test_52():
    source = 'fn main() -> void { let x = "a" < "b"; }'
    TestChecker.checkChecker(source, """TypeMismatchInExpression(BinaryOp('<', StringLiteral("a"), StringLiteral("b")))""")

def test_53():
    source = "fn main() -> void { let x = true >= false; }"
    TestChecker.checkChecker(source, """TypeMismatchInExpression(BinaryOp('>=', BoolLiteral(True), BoolLiteral(False)))""")

def test_54():
    source = "fn main() -> void { let x = 1 == true; }"
    TestChecker.checkChecker(source, """TypeMismatchInExpression(BinaryOp('==', IntLiteral(1), BoolLiteral(True)))""")

def test_55():
    source = 'fn main() -> void { let x = 10 != "10"; }'
    TestChecker.checkChecker(source, """TypeMismatchInExpression(BinaryOp('!=', IntLiteral(10), StringLiteral("10")))""")

def test_56():
    source = "fn main() -> void { let a = [1, 2]; let x = a[1.0]; }"
    TestChecker.checkChecker(source, "TypeMismatchInExpression(ArrayCell(Id(a), FloatLiteral(1.0)))")

def test_57():
    source = "fn main() -> void { let x = 10; let y = x[0]; }"
    TestChecker.checkChecker(source, "TypeMismatchInExpression(ArrayCell(Id(x), IntLiteral(0)))")

def test_58():
    source = "fn main() -> void { print_i32(1, 2); }"
    TestChecker.checkChecker(source, "TypeMismatchInExpression(CallExpr(Id(print_i32), [IntLiteral(1), IntLiteral(2)]))")

def test_59():
    source = "fn main() -> void { print_i32(1.5); }"
    TestChecker.checkChecker(source, "TypeMismatchInExpression(CallExpr(Id(print_i32), [FloatLiteral(1.5)]))")

def test_60():
    source = "fn main() -> void { let x = 10; let y = x.f; }"
    TestChecker.checkChecker(source, "TypeMismatchInExpression(FieldAccess(Id(x), Id(f)))")

def test_61():
    source = "fn main() -> void { let x = 5; x = 6; }"
    TestChecker.checkChecker(source, "CannotAssignToConstant(Assign(Id(x), IntLiteral(6)))")

def test_62():
    source = "let g: i32 = 10; fn main() -> void { g = 20; }"
    TestChecker.checkChecker(source, "CannotAssignToConstant(Assign(Id(g), IntLiteral(20)))")

def test_63():
    source = "fn foo(x: i32) -> void { x = 10; } fn main() -> void {}"
    TestChecker.checkChecker(source, "CannotAssignToConstant(Assign(Id(x), IntLiteral(10)))")

def test_64():
    source = "fn main() -> void { for (i in 0..10) { i = 5; } }"
    TestChecker.checkChecker(source, "CannotAssignToConstant(Assign(Id(i), IntLiteral(5)))")

def test_65():
    source = "fn main() -> void { let arr = [1, 2]; arr[0] = 10; }"
    TestChecker.checkChecker(source, "CannotAssignToConstant(Assign(ArrayCell(Id(arr), IntLiteral(0)), IntLiteral(10)))")

def test_66():
    source = "struct Point { x: i32 } fn main() -> void { let p = Point { x: 1 }; p.x = 2; }"
    TestChecker.checkChecker(source, "CannotAssignToConstant(Assign(FieldAccess(Id(p), Id(x)), IntLiteral(2)))")

def test_67():
    source = "fn main() -> void { let b = Box_new(10); *b = 20; }"
    TestChecker.checkChecker(source, """CannotAssignToConstant(Assign(UnaryOp('*', Id(b)), IntLiteral(20)))""")

def test_68():
    source = "fn main() -> void { let arr = [[1, 2], [3, 4]]; arr[0][1] = 5; }"
    TestChecker.checkChecker(source, "CannotAssignToConstant(Assign(ArrayCell(ArrayCell(Id(arr), IntLiteral(0)), IntLiteral(1)), IntLiteral(5)))")

def test_69():
    source = "struct Point { x: i32 } fn main() -> void { let arr = [Point { x: 1 }]; arr[0].x = 2; }"
    TestChecker.checkChecker(source, "CannotAssignToConstant(Assign(FieldAccess(ArrayCell(Id(arr), IntLiteral(0)), Id(x)), IntLiteral(2)))")

def test_70():
    source = "struct Node { next: Node } fn main() -> void {}"
    TestChecker.checkChecker(source, "TypeResolutionError(StructDecl(Id(Node), [VarDecl(Id(next), NamedType(Id(Node)), None, False)]))")

def test_71():
    source = "struct A { b: B } struct B { a: A } fn main() -> void {}"
    TestChecker.checkChecker(source, "TypeResolutionError(StructDecl(Id(B), [VarDecl(Id(a), NamedType(Id(A)), None, False)]))")

def test_72():
    source = "type A = A; fn main() -> void {}"
    TestChecker.checkChecker(source, "TypeResolutionError(TypeAliasDecl(Id(A), NamedType(Id(A))))")

def test_73():
    source = "type A = B; type B = A; fn main() -> void {}"
    TestChecker.checkChecker(source, "TypeResolutionError(TypeAliasDecl(Id(B), NamedType(Id(A))))")

def test_74():
    source = "type T = Box<T>; fn main() -> void {}"
    TestChecker.checkChecker(source, "TypeResolutionError(TypeAliasDecl(Id(T), BoxType(NamedType(Id(T)))))")

def test_75():
    source = "fn main() -> void { let x = nil; }"
    TestChecker.checkChecker(source, "TypeResolutionError(VarDecl(Id(x), None, NilLiteral(), False))")

def test_76():
    source = "let mut g: i32; fn main() -> void {}"
    TestChecker.checkChecker(source, "GlobalInitializationError(g)")

def test_77():
    source = "fn get_val() -> i32 { return 10; } let g: i32 = get_val(); fn main() -> void {}"
    TestChecker.checkChecker(source, "GlobalInitializationError(g)")

def test_78():
    source = "let a: i32 = 1; let b: i32 = a; fn main() -> void {}"
    TestChecker.checkChecker(source, "GlobalInitializationError(b)")

def test_79():
    source = "let arr: [i32; 2] = [1, 2]; let g: i32 = arr[0]; fn main() -> void {}"
    TestChecker.checkChecker(source, "GlobalInitializationError(g)")

def test_80():
    source = "struct Point { x: i32, y: i32 } fn main() -> void { let p = Point { x: 1 }; }"
    TestChecker.checkChecker(source, "StructInitializationError(Point)")

def test_81():
    source = "struct Point { x: i32 } fn main() -> void { let p = Point { x: 1, x: 2 }; }"
    TestChecker.checkChecker(source, "StructInitializationError(Point)")

def test_82():
    source = "struct Vec3 { x: f32, y: f32, z: f32 } fn main() -> void { let v = Vec3 { x: 1.0 }; }"
    TestChecker.checkChecker(source, "StructInitializationError(Vec3)")

def test_83():
    source = "struct Point { x: i32, y: i32 } fn main() -> void { let p = Point { y: 2 }; }"
    TestChecker.checkChecker(source, "StructInitializationError(Point)")

def test_84():
    source = "struct Rect { w: i32, h: i32 } fn main() -> void { let r = Rect { w: 1, h: 2, w: 3 }; }"
    TestChecker.checkChecker(source, "StructInitializationError(Rect)")

def test_85():
    source = "fn main() -> void { let mut x: i32; let y = x + 1; }"
    TestChecker.checkChecker(source, "UseAfterMoveOrUninitialized(x)")

def test_86():
    source = "fn main() -> void { let b = Box_new(10); let c = b; let x = *b; }"
    TestChecker.checkChecker(source, "UseAfterMoveOrUninitialized(b)")

def test_87():
    source = "fn take(b: Box<i32>) -> void {} fn main() -> void { let b = Box_new(10); take(b); let x = *b; }"
    TestChecker.checkChecker(source, "UseAfterMoveOrUninitialized(b)")

def test_88():
    source = "fn main() -> void { let b = Box_new(10); let arr = [b]; let x = *b; }"
    TestChecker.checkChecker(source, "UseAfterMoveOrUninitialized(b)")

def test_89():
    source = "fn main() -> void { let b = Box_new(10); if (true) { let c = b; } let x = *b; }"
    TestChecker.checkChecker(source, "UseAfterMoveOrUninitialized(b)")

def test_90():
    source = "fn main() -> void { switch (1) { case 1: let mut x = 42; break; case 2: print_i32(x); break; } }"
    TestChecker.checkChecker(source, "UseAfterMoveOrUninitialized(x)")

def test_91():
    source = "fn foo() -> void {}"
    TestChecker.checkChecker(source, "NoEntryPoint()")

def test_92():
    source = "fn main(x: i32) -> void {}"
    TestChecker.checkChecker(source, "NoEntryPoint()")

def test_93():
    source = "fn main() -> i32 { return 0; }"
    TestChecker.checkChecker(source, "NoEntryPoint()")

def test_94():
    source = "fn main() -> bool { return true; }"
    TestChecker.checkChecker(source, "NoEntryPoint()")

def test_95():
    source = "fn main() -> void { break; }"
    TestChecker.checkChecker(source, "InvalidControlFlow(Break())")

def test_96():
    source = "fn main() -> void { continue; }"
    TestChecker.checkChecker(source, "InvalidControlFlow(Continue())")

def test_97():
    source = "fn main() -> void { if (true) { break; } }"
    TestChecker.checkChecker(source, "InvalidControlFlow(Break())")

def test_98():
    source = "fn main() -> void { switch (1) { case 1: continue; } }"
    TestChecker.checkChecker(source, "InvalidControlFlow(Continue())")

def test_99():
    source = "fn main() -> void { { break; } }"
    TestChecker.checkChecker(source, "InvalidControlFlow(Break())")

def test_100():
    source = "fn main() -> void { { continue; } }"
    TestChecker.checkChecker(source, "InvalidControlFlow(Continue())")