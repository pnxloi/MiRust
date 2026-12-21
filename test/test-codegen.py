from utils.AST import FuncDecl
import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

from utils.AST import *
from TestUtils import CodeGenerator

def test_001():
    """Test 1: Minimal main printing 1 using raw source string"""
    raw_code = "fn main() { print_i32(1); }"
    expected = "1"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_002():
    """Test 2: Minimal main printing 1 using AST format"""
    ast = Program([
        FuncDecl(
            Id("main"),
            [],
            VoidType(),
            Block([
                ExprStmt(CallExpr(Id("print_i32"), [IntLiteral(1)]))
            ])
        )
    ])
    expected = "1"
    result = CodeGenerator().generate_and_run(ast)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_003():
    """Test 3: Print integer constants with println_i32"""
    raw_code = "fn main() { println_i32(0); println_i32(100); println_i32(40000); }"
    expected = "0\n100\n40000\n"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_004():
    """Test 4: Print float literals with print_f32 and println_f32"""
    raw_code = "fn main() { println_f32(0.0); println_f32(1.0); print_f32(2.5); }"
    expected = "0.0\n1.0\n2.5"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_005():
    """Test 5: Print boolean literals true and false"""
    raw_code = "fn main() { println_bool(true); print_bool(false); }"
    expected = "true\nfalse"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_006():
    """Test 6: Print string literals with escape sequences"""
    raw_code = 'fn main() { println_string("Hello"); print_string("MiRust\\t1.0"); }'
    expected = "Hello\nMiRust\t1.0"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_007():
    """Test 7: Print newline using println()"""
    raw_code = "fn main() { print_i32(1); println(); print_i32(2); }"
    expected = "1\n2"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_008():
    """Test 8: Explicitly typed local variables"""
    raw_code = """
    fn main() {
        let a: i32 = 10;
        let b: f32 = 2.0;
        let c: bool = true;
        let d: string = "ok";
        println_i32(a);
        println_f32(b);
        println_bool(c);
        print_string(d);
    }
    """
    expected = "10\n2.0\ntrue\nok"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_009():
    """Test 9: Implicitly typed local variables (type inference)"""
    raw_code = """
    fn main() {
        let a = 42;
        let b = 3.5;
        let c = false;
        let d = "inferred";
        println_i32(a);
        println_f32(b);
        println_bool(c);
        print_string(d);
    }
    """
    expected = "42\n3.5\nfalse\ninferred"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_010():
    """Test 10: Mutable local variable reassignment"""
    raw_code = """
    fn main() {
        let mut x = 5;
        println_i32(x);
        x = 20;
        print_i32(x);
    }
    """
    expected = "5\n20"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_011():
    """Test 11: Uninitialized mutable local variable assigned later"""
    raw_code = """
    fn main() {
        let mut x: i32;
        x = 77;
        print_i32(x);
    }
    """
    expected = "77"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_012():
    """Test 12: Chained assignment expression value"""
    raw_code = """
    fn main() {
        let mut a = 0;
        let mut b = 0;
        a = b = 15;
        println_i32(a);
        print_i32(b);
    }
    """
    expected = "15\n15"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_013():
    """Test 13: Global immutable and mutable variables"""
    raw_code = """
    let G_CONST: i32 = 50;
    let mut G_COUNT: i32 = 1;
    fn main() {
        println_i32(G_CONST);
        G_COUNT = G_COUNT + 9;
        print_i32(G_COUNT);
    }
    """
    expected = "50\n10"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_014():
    """Test 14: Nested block scopes"""
    raw_code = """
    fn main() {
        let x = 1;
        {
            let y = 2;
            println_i32(x + y);
        }
        print_i32(x);
    }
    """
    expected = "3\n1"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_015():
    """Test 15: Variable shadowing across nested blocks"""
    raw_code = """
    fn main() {
        let x = 10;
        println_i32(x);
        {
            let x = 20;
            println_i32(x);
            {
                let x = 30;
                println_i32(x);
            }
            println_i32(x);
        }
        print_i32(x);
    }
    """
    expected = "10\n20\n30\n20\n10"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_016():
    """Test 16: Local variable shadowing a global variable"""
    raw_code = """
    let x: i32 = 100;
    fn main() {
        println_i32(x);
        let x = 5;
        print_i32(x);
    }
    """
    expected = "100\n5"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_017():
    """Test 17: Implicit coercion i32 to f32 in variable declaration"""
    raw_code = """
    let G_F: f32 = 4;
    fn main() {
        let f: f32 = 9;
        println_f32(G_F);
        print_f32(f);
    }
    """
    expected = "4.0\n9.0"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_018():
    """Test 18: Implicit coercion i32 to f32 in variable assignment"""
    raw_code = """
    fn main() {
        let mut f: f32 = 1.5;
        f = 12;
        print_f32(f);
    }
    """
    expected = "12.0"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_019():
    """Test 19: Implicit coercion i32 to f32 in function call argument"""
    raw_code = """
    fn main() {
        print_f32(25);
    }
    """
    expected = "25.0"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_020():
    """Test 20: Type aliases for primitive types and chained aliases"""
    raw_code = """
    type Int1 = i32;
    type Int2 = Int1;
    fn main() {
        let x: Int2 = 88;
        print_i32(x);
    }
    """
    expected = "88"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_021():
    """Test 21: Struct instantiation and field access"""
    raw_code = """
    struct Point { x: i32, y: i32 }
    fn main() {
        let p = Point { x: 3, y: 7 };
        println_i32(p.x);
        print_i32(p.y);
    }
    """
    expected = "3\n7"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_022():
    """Test 22: Struct unordered field initialization and i32 to f32 coercion"""
    raw_code = """
    struct Point { x: f32, y: f32 }
    fn main() {
        let p = Point { y: 2.0, x: 1 };
        println_f32(p.x);
        print_f32(p.y);
    }
    """
    expected = "1.0\n2.0"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_023():
    """Test 23: Mutable struct field reassignment"""
    raw_code = """
    struct Counter { val: i32, active: bool }
    fn main() {
        let mut c = Counter { val: 10, active: false };
        c.val = c.val + 5;
        c.active = true;
        println_i32(c.val);
        print_bool(c.active);
    }
    """
    expected = "15\ntrue"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_024():
    """Test 24: Struct copy semantics on assignment"""
    raw_code = """
    struct Pair { a: i32, b: i32 }
    fn main() {
        let p1 = Pair { a: 1, b: 2 };
        let mut p2 = p1;
        p2.a = 99;
        println_i32(p1.a);
        print_i32(p2.a);
    }
    """
    expected = "1\n99"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_025():
    """Test 25: Nested structs and deep copy semantics"""
    raw_code = """
    struct Point { x: i32, y: i32 }
    struct Segment { start: Point, end: Point }
    fn main() {
        let s1 = Segment { start: Point { x: 1, y: 2 }, end: Point { x: 3, y: 4 } };
        let mut s2 = s1;
        s2.start.x = 50;
        println_i32(s1.start.x);
        print_i32(s2.start.x);
    }
    """
    expected = "1\n50"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_026():
    """Test 26: 1D static array literal and indexing"""
    raw_code = """
    fn main() {
        let arr: [i32; 4] = [10, 20, 30, 40];
        println_i32(arr[0]);
        print_i32(arr[3]);
    }
    """
    expected = "10\n40"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_027():
    """Test 27: Mutable 1D array element assignment"""
    raw_code = """
    fn main() {
        let mut arr = [1, 2, 3];
        arr[1] = arr[0] + arr[2];
        println_i32(arr[0]);
        println_i32(arr[1]);
        print_i32(arr[2]);
    }
    """
    expected = "1\n4\n3"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_028():
    """Test 28: Static array copy semantics on assignment"""
    raw_code = """
    fn main() {
        let a = [5, 6, 7];
        let mut b = a;
        b[0] = 100;
        println_i32(a[0]);
        print_i32(b[0]);
    }
    """
    expected = "5\n100"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_029():
    """Test 29: Multidimensional array [[i32; 2]; 3] access and mutation"""
    raw_code = """
    fn main() {
        let mut mat: [[i32; 2]; 3] = [[1, 2], [3, 4], [5, 6]];
        mat[2][1] = 99;
        println_i32(mat[0][1]);
        println_i32(mat[1][0]);
        print_i32(mat[2][1]);
    }
    """
    expected = "2\n3\n99"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_030():
    """Test 30: Multidimensional array deep copy semantics"""
    raw_code = """
    fn main() {
        let m1: [[i32; 2]; 2] = [[1, 2], [3, 4]];
        let mut m2 = m1;
        m2[1][1] = 88;
        println_i32(m1[1][1]);
        print_i32(m2[1][1]);
    }
    """
    expected = "4\n88"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_031():
    """Test 31: Array of structs and field mutation"""
    raw_code = """
    struct Item { id: i32, price: f32 }
    fn main() {
        let mut list: [Item; 2] = [
            Item { id: 1, price: 10.5 },
            Item { id: 2, price: 20.0 }
        ];
        list[0].price = 15;
        println_i32(list[1].id);
        print_f32(list[0].price);
    }
    """
    expected = "2\n15.0"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_032():
    """Test 32: Struct containing a static array field"""
    raw_code = """
    struct Vec3 { coords: [i32; 3] }
    fn main() {
        let v1 = Vec3 { coords: [4, 5, 6] };
        let mut v2 = v1;
        v2.coords[2] = 90;
        println_i32(v1.coords[2]);
        print_i32(v2.coords[2]);
    }
    """
    expected = "6\n90"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_033():
    """Test 33: Heap allocation with Box_new and dereference operator"""
    raw_code = """
    fn main() {
        let b: Box<i32> = Box_new(42);
        print_i32(*b);
    }
    """
    expected = "42"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_034():
    """Test 34: Pointer dereference assignment *b = val"""
    raw_code = """
    fn main() {
        let mut b = Box_new(10);
        *b = *b + 25;
        print_i32(*b);
    }
    """
    expected = "35"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_035():
    """Test 35: Box move ownership and reinitialization (Spec section 4.3)"""
    raw_code = """
    fn main() {
        let mut b = Box_new(10);
        let c = b;
        b = Box_new(20);
        println_i32(*c);
        print_i32(*b);
    }
    """
    expected = "10\n20"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_036():
    """Test 36: Box containing a struct and explicit dereference (*b).field"""
    raw_code = """
    struct Point { x: i32, y: i32 }
    fn main() {
        let p = Point { x: 5, y: 8 };
        let mut bp = Box_new(p);
        (*bp).x = 99;
        println_i32(p.x);
        print_i32((*bp).x);
    }
    """
    expected = "5\n99"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_037():
    """Test 37: Nested Box<Box<i32>> double dereference and mutation"""
    raw_code = """
    fn main() {
        let mut pp: Box<Box<i32>> = Box_new(Box_new(7));
        **pp = 77;
        print_i32(**pp);
    }
    """
    expected = "77"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_038():
    """Test 38: Recursive struct definition using Box<Node> and nil (Spec section 3.4)"""
    raw_code = """
    struct Node {
        data: i32,
        next: Box<Node>
    }
    fn main() {
        let n2 = Box_new(Node { data: 20, next: nil });
        let n1 = Node { data: 10, next: n2 };
        println_i32(n1.data);
        print_i32((*n1.next).data);
    }
    """
    expected = "10\n20"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_039():
    """Test 39: Type alias for struct and static array (Spec section 3.3)"""
    raw_code = """
    struct Point { x: i32, y: i32 }
    type Pt = Point;
    type PointPair = [Pt; 2];
    fn main() {
        let pts: PointPair = [Pt { x: 1, y: 2 }, Point { x: 3, y: 4 }];
        println_i32(pts[0].x);
        print_i32(pts[1].y);
    }
    """
    expected = "1\n4"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_040():
    """Test 40: Passing struct and Box<Struct> to functions (Spec section 10.2)"""
    raw_code = """
    struct Vector3D { x: f32, y: f32, z: f32 }
    fn process_vector(v: Box<Vector3D>) -> f32 {
        return (*v).x + (*v).y + (*v).z;
    }
    fn main() -> void {
        let mut my_vec = Vector3D { x: 1.0e0, y: 2.0e0, z: 3.0e0 };
        let boxed_vec = Box_new(my_vec);
        println_f32(my_vec.x);
        let sum = process_vector(boxed_vec);
        print_f32(sum);
    }
    """
    expected = "1.0\n6.0"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_041():
    """Test 41: Integer arithmetic operators +, -, *, /, %"""
    raw_code = """
    fn main() {
        println_i32(15 + 7);
        println_i32(15 - 7);
        println_i32(15 * 3);
        println_i32(17 / 5);
        print_i32(17 % 5);
    }
    """
    expected = "22\n8\n45\n3\n2"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_042():
    """Test 42: Float arithmetic operators +, -, *, /"""
    raw_code = """
    fn main() {
        println_f32(2.5 + 1.5);
        println_f32(5.0 - 1.25);
        println_f32(2.5 * 4.0);
        print_f32(9.0 / 2.0);
    }
    """
    expected = "4.0\n3.75\n10.0\n4.5"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_043():
    """Test 43: Mixed i32 and f32 binary arithmetic promotion"""
    raw_code = """
    fn main() {
        println_f32(3 + 0.5);
        println_f32(2.5 * 4);
        print_f32(10 - 2.5);
    }
    """
    expected = "3.5\n10.0\n7.5"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_044():
    """Test 44: Unary minus on i32 and f32 and logical NOT"""
    raw_code = """
    fn main() {
        let a = 10;
        let b = 2.5;
        println_i32(-a);
        println_f32(-b);
        println_bool(!true);
        print_bool(!!true);
    }
    """
    expected = "-10\n-2.5\nfalse\ntrue"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_045():
    """Test 45: Integer relational and equality comparisons"""
    raw_code = """
    fn main() {
        println_bool(5 < 10);
        println_bool(10 <= 10);
        println_bool(7 > 9);
        println_bool(7 >= 7);
        println_bool(4 == 4);
        print_bool(4 != 4);
    }
    """
    expected = "true\ntrue\nfalse\ntrue\ntrue\nfalse"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_046():
    """Test 46: Float and mixed i32-f32 relational comparisons"""
    raw_code = """
    fn main() {
        println_bool(1.5 < 2);
        println_bool(3 > 2.5);
        println_bool(4 == 4.0);
        print_bool(4 != 4.5);
    }
    """
    expected = "true\ntrue\ntrue\ntrue"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_047():
    """Test 47: String content equality and inequality"""
    raw_code = """
    fn main() {
        let s1 = "rust";
        let s2 = "rust";
        let s3 = "java";
        println_bool(s1 == s2);
        println_bool(s1 != s2);
        print_bool(s1 != s3);
    }
    """
    expected = "true\nfalse\ntrue"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_048():
    """Test 48: Boolean equality and inequality comparisons"""
    raw_code = """
    fn main() {
        println_bool(true == true);
        println_bool(true == false);
        print_bool(true != false);
    }
    """
    expected = "true\nfalse\ntrue"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_049():
    """Test 49: Box pointer reference equality vs value equality (Spec section 8.4)"""
    raw_code = """
    fn main() {
        let b1 = Box_new(10);
        let b2 = Box_new(10);
        println_bool(b1 == b2);
        println_bool(*b1 == *b2);
        println_bool(b1 != nil);
        let b3: Box<i32> = nil;
        print_bool(b3 == nil);
    }
    """
    expected = "false\ntrue\ntrue\ntrue"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_050():
    """Test 50: Short-circuit && avoiding division by zero"""
    raw_code = """
    fn main() {
        let x = 0;
        let ok = (x != 0) && (10 / x > 1);
        print_bool(ok);
    }
    """
    expected = "false"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_051():
    """Test 51: Short-circuit || skipping right-hand side function call with side effect"""
    raw_code = """
    let mut COUNTER: i32 = 0;
    fn bump() -> bool {
        COUNTER = COUNTER + 1;
        return true;
    }
    fn main() {
        let r1 = true || bump();
        println_bool(r1);
        println_i32(COUNTER);
        let r2 = false || bump();
        println_bool(r2);
        print_i32(COUNTER);
    }
    """
    expected = "true\n0\ntrue\n1"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_052():
    """Test 52: Short-circuit && skipping right-hand side function call with side effect"""
    raw_code = """
    let mut COUNTER: i32 = 0;
    fn bump() -> bool {
        COUNTER = COUNTER + 1;
        return true;
    }
    fn main() {
        let r1 = false && bump();
        println_bool(r1);
        println_i32(COUNTER);
        let r2 = true && bump();
        println_bool(r2);
        print_i32(COUNTER);
    }
    """
    expected = "false\n0\ntrue\n1"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_053():
    """Test 53: Operator precedence in arithmetic and boolean expressions (Spec section 8.3)"""
    raw_code = """
    fn main() {
        let res = 2 + 3 * 4 - 10 / 2;
        println_i32(res);
        let cond = 1 + 2 == 3 && 4 * 2 > 7 || false;
        print_bool(cond);
    }
    """
    expected = "9\ntrue"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_054():
    """Test 54: Complex nested expressions with unary, array index, and struct access"""
    raw_code = """
    struct Holder { nums: [i32; 3] }
    fn main() {
        let h = Holder { nums: [10, 20, 30] };
        let val = -h.nums[1] + h.nums[0] * 3;
        print_i32(val);
    }
    """
    expected = "10"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_055():
    """Test 55: Simple if statement when condition is true"""
    raw_code = """
    fn main() {
        if (5 > 2) {
            print_i32(1);
        }
    }
    """
    expected = "1"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_056():
    """Test 56: Simple if statement when condition is false"""
    raw_code = """
    fn main() {
        if (5 < 2) {
            print_i32(1);
        }
        print_i32(2);
    }
    """
    expected = "2"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_057():
    """Test 57: If-else statement taking then branch and else branch"""
    raw_code = """
    fn main() {
        let x = 10;
        if (x == 10) {
            println_string("ten");
        } else {
            println_string("other");
        }
        if (x != 10) {
            print_string("other");
        } else {
            print_string("ten");
        }
    }
    """
    expected = "ten\nten"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_058():
    """Test 58: Single-statement if-else without curly braces"""
    raw_code = """
    fn main() {
        let x = 3;
        if (x > 5)
            print_i32(1);
        else
            print_i32(0);
    }
    """
    expected = "0"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_059():
    """Test 59: Dangling else resolution (Spec section 6.4)"""
    raw_code = """
    fn main() {
        let x = 1;
        let y = -1;
        if (x > 0)
            if (y > 0)
                print_string("Both positive");
            else
                print_string("x positive, y non-positive");
    }
    """
    expected = "x positive, y non-positive"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_060():
    """Test 60: Chained if - else if - else ladder"""
    raw_code = """
    fn grade(score: i32) -> string {
        if (score >= 90) {
            return "A";
        } else if (score >= 75) {
            return "B";
        } else if (score >= 60) {
            return "C";
        } else {
            return "F";
        }
    }
    fn main() {
        println_string(grade(95));
        println_string(grade(80));
        println_string(grade(65));
        print_string(grade(40));
    }
    """
    expected = "A\nB\nC\nF"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_061():
    """Test 61: Switch statement with break on each case"""
    raw_code = """
    fn main() {
        let x = 2;
        switch (x) {
            case 1:
                print_string("one");
                break;
            case 2:
                print_string("two");
                break;
            case 3:
                print_string("three");
                break;
            default:
                print_string("other");
        }
    }
    """
    expected = "two"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_062():
    """Test 62: Switch statement hitting default branch"""
    raw_code = """
    fn main() {
        let x = 99;
        switch (x) {
            case 1:
                print_i32(1);
                break;
            default:
                print_i32(0);
        }
    }
    """
    expected = "0"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_063():
    """Test 63: Switch statement with implicit fall-through (Spec section 6.6)"""
    raw_code = """
    fn main() {
        let x = 1;
        switch (x) {
            case 1:
                println_i32(1);
            case 2:
                println_i32(2);
                break;
            case 3:
                println_i32(3);
        }
    }
    """
    expected = "1\n2\n"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_064():
    """Test 64: Switch fall-through into default arm"""
    raw_code = """
    fn main() {
        let x = 2;
        switch (x) {
            case 1:
                println_i32(1);
                break;
            case 2:
                println_i32(2);
            default:
                print_i32(99);
        }
    }
    """
    expected = "2\n99"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_065():
    """Test 65: Switch statement on boolean condition"""
    raw_code = """
    fn main() {
        let flag = false;
        switch (flag) {
            case true:
                print_string("yes");
                break;
            case false:
                print_string("no");
                break;
        }
    }
    """
    expected = "no"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_066():
    """Test 66: Switch unified lexical scope across case arms (Spec section 6.6)"""
    raw_code = """
    fn main() {
        let value = 2;
        switch (value) {
            case 1:
                let mut x = 42;
                print_i32(x);
                break;
            case 2:
                x = 99;
                print_i32(x);
                break;
            default:
                print_i32(0);
        }
    }
    """
    expected = "99"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_067():
    """Test 67: Switch without default when no case matches"""
    raw_code = """
    fn main() {
        let x = 5;
        switch (x) {
            case 1:
                print_i32(1);
            case 2:
                print_i32(2);
        }
        print_i32(10);
    }
    """
    expected = "10"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_068():
    """Test 68: Basic while loop counting from 0 to 4"""
    raw_code = """
    fn main() {
        let mut i = 0;
        while (i < 5) {
            print_i32(i);
            i = i + 1;
        }
    }
    """
    expected = "01234"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_069():
    """Test 69: While loop with initially false condition executes zero times"""
    raw_code = """
    fn main() {
        while (false) {
            print_i32(1);
        }
        print_i32(9);
    }
    """
    expected = "9"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_070():
    """Test 70: Iterative Fibonacci using while loop and type alias (Spec section 10.1)"""
    raw_code = """
    type CoreInt = i32;
    fn main() -> void {
        let mut a: CoreInt = 0;
        let mut b: CoreInt = 1;
        let mut i: CoreInt = 0;
        while (i < 10) {
            let temp = a + b;
            a = b;
            b = temp;
            i = i + 1;
        }
        print_i32(a);
    }
    """
    expected = "55"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_071():
    """Test 71: While loop with break statement"""
    raw_code = """
    fn main() {
        let mut i = 0;
        while (i < 10) {
            if (i == 4) {
                break;
            }
            print_i32(i);
            i = i + 1;
        }
    }
    """
    expected = "0123"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_072():
    """Test 72: While loop with continue statement"""
    raw_code = """
    fn main() {
        let mut i = 0;
        while (i < 6) {
            i = i + 1;
            if (i % 2 == 0) {
                continue;
            }
            print_i32(i);
        }
    }
    """
    expected = "135"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_073():
    """Test 73: Basic range-based for loop over half-open interval"""
    raw_code = """
    fn main() {
        for (i in 0..5) {
            print_i32(i);
        }
    }
    """
    expected = "01234"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_074():
    """Test 74: For loop with empty range when start >= end"""
    raw_code = """
    fn main() {
        for (i in 5..5) {
            print_i32(i);
        }
        for (i in 10..2) {
            print_i32(i);
        }
        print_i32(0);
    }
    """
    expected = "0"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_075():
    """Test 75: For loop start and end evaluated exactly once before loop (Spec section 6.5)"""
    raw_code = """
    let mut CALLS: i32 = 0;
    fn get_end() -> i32 {
        CALLS = CALLS + 1;
        return 4;
    }
    fn main() {
        for (i in 0..get_end()) {
            print_i32(i);
        }
        println();
        print_i32(CALLS);
    }
    """
    expected = "0123\n1"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_076():
    """Test 76: For loop with break statement"""
    raw_code = """
    fn main() {
        for (i in 1..10) {
            if (i == 5) {
                break;
            }
            print_i32(i);
        }
    }
    """
    expected = "1234"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_077():
    """Test 77: For loop with continue statement advancing loop counter"""
    raw_code = """
    fn main() {
        for (i in 0..6) {
            if (i % 2 == 1) {
                continue;
            }
            print_i32(i);
        }
    }
    """
    expected = "024"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_078():
    """Test 78: Shadowing implicit loop variable inside for loop body (Spec section 6.5)"""
    raw_code = """
    fn main() {
        for (i in 0..3) {
            let i = i * 10;
            println_i32(i);
        }
    }
    """
    expected = "0\n10\n20\n"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_079():
    """Test 79: Single-statement for and while loops without braces"""
    raw_code = """
    fn main() {
        let mut sum = 0;
        for (i in 1..5)
            sum = sum + i;
        print_i32(sum);
    }
    """
    expected = "10"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_080():
    """Test 80: Nested for loops computing 2D grid sum"""
    raw_code = """
    fn main() {
        let mut total = 0;
        for (r in 1..4) {
            for (c in 1..3) {
                total = total + r * 10 + c;
            }
        }
        print_i32(total);
    }
    """
    expected = "129"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_081():
    """Test 81: Break and continue in inner loop do not affect outer loop"""
    raw_code = """
    fn main() {
        for (i in 0..3) {
            for (j in 0..5) {
                if (j == 1) {
                    continue;
                }
                if (j == 3) {
                    break;
                }
                print_i32(j);
            }
            print_string("-");
        }
    }
    """
    expected = "02-02-02-"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_082():
    """Test 82: Switch inside a for loop with break exiting only switch"""
    raw_code = """
    fn main() {
        for (i in 0..4) {
            switch (i) {
                case 0:
                    print_string("Z");
                    break;
                case 1:
                case 2:
                    print_string("M");
                    break;
                default:
                    print_string("E");
            }
        }
    }
    """
    expected = "ZMME"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_083():
    """Test 83: Continue inside switch inside for loop jumps to loop increment"""
    raw_code = """
    fn main() {
        for (i in 0..4) {
            switch (i) {
                case 1:
                    continue;
                default:
                    print_i32(i);
            }
        }
    }
    """
    expected = "023"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_084():
    """Test 84: Early return from inside nested loops"""
    raw_code = """
    fn find_first_divisible(limit: i32, div: i32) -> i32 {
        for (i in 1..limit) {
            if (i % div == 0) {
                return i;
            }
        }
        return -1;
    }
    fn main() {
        println_i32(find_first_divisible(20, 7));
        print_i32(find_first_divisible(5, 7));
    }
    """
    expected = "7\n-1"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_085():
    """Test 85: Return without value in void function"""
    raw_code = """
    fn show_positive(x: i32) -> void {
        if (x <= 0) {
            return;
        }
        print_i32(x);
    }
    fn main() {
        show_positive(-5);
        show_positive(12);
    }
    """
    expected = "12"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_086():
    """Test 86: Implicit i32 to f32 coercion in return statement"""
    raw_code = """
    fn as_float(x: i32) -> f32 {
        return x * 2;
    }
    fn main() {
        print_f32(as_float(6));
    }
    """
    expected = "12.0"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_087():
    """Test 87: Forward reference to function declared below main"""
    raw_code = """
    fn main() {
        print_i32(add_three(1, 2, 3));
    }
    fn add_three(a: i32, b: i32, c: i32) -> i32 {
        return a + b + c;
    }
    """
    expected = "6"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_088():
    """Test 88: Forward reference to global variable declared at bottom of file"""
    raw_code = """
    fn main() {
        print_i32(G_BOTTOM + 5);
    }
    let G_BOTTOM: i32 = 20;
    """
    expected = "25"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_089():
    """Test 89: Passing static array by value (Copy semantics) to function"""
    raw_code = """
    fn modify_arr(a: [i32; 3]) -> i32 {
        let mut local_a = a;
        local_a[0] = 99;
        return local_a[0] + local_a[1] + local_a[2];
    }
    fn main() {
        let orig = [1, 2, 3];
        println_i32(modify_arr(orig));
        print_i32(orig[0]);
    }
    """
    expected = "104\n1"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_090():
    """Test 90: Returning struct from function and mutating returned copy"""
    raw_code = """
    struct Pair { x: i32, y: i32 }
    fn make_pair(a: i32, b: i32) -> Pair {
        return Pair { x: a, y: b };
    }
    fn main() {
        let mut p = make_pair(8, 9);
        println_i32(p.x + p.y);
        p.x = 10;
        print_i32(p.x + p.y);
    }
    """
    expected = "17\n19"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_091():
    """Test 91: Linked list traversal using while loop and Box<Node>"""
    raw_code = """
    struct Node { val: i32, next: Box<Node> }
    fn main() {
        let n3 = Box_new(Node { val: 30, next: nil });
        let n2 = Box_new(Node { val: 20, next: n3 });
        let n1 = Box_new(Node { val: 10, next: n2 });
        let mut cur = n1;
        let mut sum = 0;
        while (cur != nil) {
            sum = sum + (*cur).val;
            cur = (*cur).next;
        }
        print_i32(sum);
    }
    """
    expected = "60"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_092():
    """Test 92: Bubble sort on 1D static array of 5 elements"""
    raw_code = """
    fn main() {
        let mut a = [5, 1, 4, 2, 3];
        for (i in 0..5) {
            for (j in 0..4) {
                if (a[j] > a[j + 1]) {
                    let tmp = a[j];
                    a[j] = a[j + 1];
                    a[j + 1] = tmp;
                }
            }
        }
        for (k in 0..5) {
            print_i32(a[k]);
        }
    }
    """
    expected = "12345"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_093():
    """Test 93: Prime number check using while loop"""
    raw_code = """
    fn is_prime(n: i32) -> bool {
        if (n < 2) {
            return false;
        }
        let mut d = 2;
        while (d * d <= n) {
            if (n % d == 0) {
                return false;
            }
            d = d + 1;
        }
        return true;
    }
    fn main() {
        for (x in 1..10) {
            if (is_prime(x)) {
                print_i32(x);
            }
        }
    }
    """
    expected = "2357"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_094():
    """Test 94: Greatest common divisor (Euclidean algorithm) with while loop"""
    raw_code = """
    fn gcd(a: i32, b: i32) -> i32 {
        let mut x = a;
        let mut y = b;
        while (y != 0) {
            let r = x % y;
            x = y;
            y = r;
        }
        return x;
    }
    fn main() {
        println_i32(gcd(48, 18));
        print_i32(gcd(100, 25));
    }
    """
    expected = "6\n25"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_095():
    """Test 95: FizzBuzz from 1 to 15"""
    raw_code = """
    fn main() {
        for (i in 1..16) {
            if (i % 15 == 0) {
                println_string("FizzBuzz");
            } else if (i % 3 == 0) {
                println_string("Fizz");
            } else if (i % 5 == 0) {
                println_string("Buzz");
            } else {
                println_i32(i);
            }
        }
    }
    """
    expected = "1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_096():
    """Test 96: Recursive factorial function"""
    raw_code = """
    fn fact(n: i32) -> i32 {
        if (n <= 1) {
            return 1;
        }
        return n * fact(n - 1);
    }
    fn main() {
        println_i32(fact(0));
        println_i32(fact(5));
        print_i32(fact(7));
    }
    """
    expected = "1\n120\n5040"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_097():
    """Test 97: Recursive fibonacci function"""
    raw_code = """
    fn fib(n: i32) -> i32 {
        if (n <= 0) {
            return 0;
        }
        if (n == 1) {
            return 1;
        }
        return fib(n - 1) + fib(n - 2);
    }
    fn main() {
        println_i32(fib(0));
        println_i32(fib(1));
        println_i32(fib(6));
        print_i32(fib(10));
    }
    """
    expected = "0\n1\n8\n55"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_098():
    """Test 98: Mutual recursion with is_even and is_odd"""
    raw_code = """
    fn is_even(n: i32) -> bool {
        if (n == 0) {
            return true;
        }
        return is_odd(n - 1);
    }
    fn is_odd(n: i32) -> bool {
        if (n == 0) {
            return false;
        }
        return is_even(n - 1);
    }
    fn main() {
        println_bool(is_even(10));
        println_bool(is_even(7));
        println_bool(is_odd(9));
        print_bool(is_odd(4));
    }
    """
    expected = "true\nfalse\ntrue\nfalse"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_099():
    """Test 99: Recursive binary search tree (BST) with Box<Node>"""
    raw_code = """
    struct Node {
        key: i32,
        left: Box<Node>,
        right: Box<Node>
    }
    fn insert(root: Box<Node>, key: i32) -> Box<Node> {
        if (root == nil) {
            return Box_new(Node { key: key, left: nil, right: nil });
        }
        let mut r = root;
        if (key < (*r).key) {
            (*r).left = insert((*r).left, key);
        } else {
            (*r).right = insert((*r).right, key);
        }
        return r;
    }
    fn inorder(root: Box<Node>) -> void {
        if (root == nil) {
            return;
        }
        let r = root;
        inorder((*r).left);
        print_i32((*r).key);
        print_string(" ");
        inorder((*r).right);
    }
    fn main() {
        let mut tree: Box<Node> = nil;
        tree = insert(tree, 5);
        tree = insert(tree, 2);
        tree = insert(tree, 8);
        tree = insert(tree, 1);
        tree = insert(tree, 3);
        inorder(tree);
    }
    """
    expected = "1 2 3 5 8 "
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"

def test_100():
    """Test 100: Multi-way tree traversal with Box<MultiNode> children array"""
    raw_code = """
    struct MultiNode {
        val: i32,
        children: [Box<MultiNode>; 3]
    }
    fn leaf(v: i32) -> Box<MultiNode> {
        return Box_new(MultiNode { val: v, children: [nil, nil, nil] });
    }
    fn sum_tree(node: Box<MultiNode>) -> i32 {
        if (node == nil) {
            return 0;
        }
        let n = node;
        let mut total = (*n).val;
        for (i in 0..3) {
            total = total + sum_tree((*n).children[i]);
        }
        return total;
    }
    fn main() {
        let c1 = leaf(2);
        let c2 = Box_new(MultiNode { val: 3, children: [leaf(4), nil, leaf(5)] });
        let c3 = leaf(6);
        let root = Box_new(MultiNode { val: 1, children: [c1, c2, c3] });
        print_i32(sum_tree(root));
    }
    """
    expected = "21"
    result = CodeGenerator().generate_and_run(raw_code)
    assert result == expected, f"Expected '{expected}', got '{result}'"