from utils.AST import *
from utils.Visitor import BaseVisitor
from checker.StaticError import *
from typing import Any, Optional, Union, Callable
from dataclasses import dataclass, field, replace
from functools import reduce


# ============================================================================
# PHẦN 1: KHAI BÁO DATACLASS
# ============================================================================
@dataclass
class VarSym:
    name: str
    typ: Any
    is_mut: bool
    is_init: bool = True
    is_moved: bool = False

@dataclass
class FuncSym:
    name: str
    param_types: list[Any]
    return_type: Any
    is_builtin: bool = False
    ast_node: Any = None

@dataclass
class StructSym: 
    name: str
    fields: dict[str, Any]
    ast_node: Any = None
    order: int = 0

@dataclass
class AliasSym: 
    name: str
    origin_type: Any
    ast_node: Any = None
    resolved_type: Any = None
    order: int = 0

@dataclass
class Env:
    globals: dict[str, Any] = field(default_factory=dict)
    scopes: list[dict[str, VarSym]] = field(default_factory=list)
    return_type: Any = None
    in_loop: bool = False
    in_switch: bool = False

    def lookup_var(self, name: str) -> Optional[VarSym]:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        sym = self.globals.get(name)
        if isinstance(sym, VarSym):
            return sym
        return None
    
    def enter_scope(self, in_loop: Optional[bool] = None, in_switch: Optional[bool] = None) -> 'Env':
        return Env(
            globals=self.globals,
            scopes=self.scopes +[{}],
            return_type=self.return_type,
            in_loop=self.in_loop if in_loop is None else in_loop,
            in_switch=self.in_switch if in_switch is None else in_switch,
        )

    def snapshot_var_states(self):
        local_snaps = [
            {name: (var.is_init, var.is_moved) for name, var in scope.items()}
            for scope in self.scopes
        ]
        global_snap = {
            name: (var.is_init, var.is_moved)
            for name, var in self.globals.items()
            if isinstance(var, VarSym)
        }
        return (local_snaps, global_snap)

    def restore_var_states(self, snapshot):
        local_snaps, global_snap = snapshot
        for scope, snap in zip(self.scopes, local_snaps):
            for name, (is_init, is_moved) in snap.items():
                if name in scope:
                    scope[name].is_init = is_init
                    scope[name].is_moved = is_moved

        for name, (is_init, is_moved) in global_snap.items():
            if name in self.globals and isinstance(self.globals[name], VarSym):
                self.globals[name].is_init = is_init
                self.globals[name].is_moved = is_moved

    def merge_branch_states(self, snap_list):
        if not snap_list:
            return
        
        for i, scope in enumerate(self.scopes):
            for name, var in scope.items():
                moved_in_any = any(snap[0][i].get(name, (True, False))[1] for snap in snap_list if i < len(snap[0]))
                init_in_all = all(snap[0][i].get(name, (False, False))[0] for snap in snap_list if i < len(snap[0]))
                var.is_moved = moved_in_any
                var.is_init = init_in_all

        for name, var in self.globals.items():
            if isinstance(var, VarSym):
                moved_in_any = any(snap[1].get(name, (True, False))[1] for snap in snap_list)
                init_in_all = all(snap[1].get(name, (False, False))[0] for snap in snap_list)
                var.is_moved = moved_in_any
                var.is_init = init_in_all


# ============================================================================
# PHẦN 2: CÁC HÀM HELPER
# ============================================================================
def is_constant_expr(expr: Expr) -> bool:
    if isinstance(expr, (IntLiteral, FloatLiteral, BoolLiteral, StringLiteral, NilLiteral)):
        return True

    if isinstance(expr, UnaryOp) and expr.op in ('-', '!'):
        return is_constant_expr(expr.body)

    if isinstance(expr, BinaryOp):
        return is_constant_expr(expr.left) and is_constant_expr(expr.right)

    if isinstance(expr, ArrayLiteral):
        return all(is_constant_expr(e) for e in expr.elements)

    if isinstance(expr, StructInit):
        return all(is_constant_expr(f.expr) for f in expr.initializers)

    return False

def is_nil_compatible(target_type: Type, value_type: Type):
    if target_type == value_type:
        return True

    if isinstance(target_type, BoxType) and isinstance(value_type, NilType):
        return True

    if isinstance(target_type, BoxType) and isinstance(value_type, BoxType):
        return is_nil_compatible(target_type.element_type, value_type.element_type)

    if isinstance(target_type, ArrayType) and isinstance(value_type, ArrayType):
        return target_type.size == value_type.size and \
        is_nil_compatible(target_type.element_type, value_type.element_type)

    return False

def is_compatible_type(target_type, value_type):
    if isinstance(target_type, FloatType) and isinstance(value_type, IntType):
        return True
    return is_nil_compatible(target_type, value_type)

def has_nil_type(t: Type) -> bool:
    if isinstance(t, NilType):
        return True
    if isinstance(t, (ArrayType, BoxType)):
        return has_nil_type(t.element_type)
    return False

def can_compare_equality(l_type: Type, r_type: Type) -> bool:
    if isinstance(l_type, (IntType, FloatType)) and isinstance(r_type, (IntType, FloatType)):
        return True

    if isinstance(l_type, (BoolType, StringType)) and type(l_type) is type(r_type):
        return True

    if isinstance(l_type, NilType) and isinstance(r_type, NilType):
        return True

    if (isinstance(l_type, BoxType) and isinstance(r_type, NilType)) or \
       (isinstance(l_type, NilType) and isinstance(r_type, BoxType)):
        return True

    if isinstance(l_type, BoxType) and isinstance(r_type, BoxType):
        return l_type.element_type == r_type.element_type
    
    return False

def merge_elem_types(t1: Type, t2: Type) -> Optional[Type]:
    if t1 == t2:
        return t1
    if isinstance(t1, NilType) and isinstance(t2, BoxType):
        return t2
    if isinstance(t1, BoxType) and isinstance(t2, NilType):
        return t1
    if isinstance(t1, BoxType) and isinstance(t2, BoxType):
        merged_inner = merge_elem_types(t1.element_type, t2.element_type)
        return BoxType(merged_inner) if merged_inner is not None else None
    if isinstance(t1, ArrayType) and isinstance(t2, ArrayType) and t1.size == t2.size:
        merged_inner = merge_elem_types(t1.element_type, t2.element_type)
        return ArrayType(merged_inner, t1.size) if merged_inner is not None else None
    return None

def get_base_id(expr: Expr) -> Optional[Id]:
    if isinstance(expr, Id):
        return expr
    elif isinstance(expr, ArrayCell):
        return get_base_id(expr.arr)
    elif isinstance(expr, FieldAccess):
        return get_base_id(expr.obj)
    elif isinstance(expr, UnaryOp) and expr.op == '*':
        return get_base_id(expr.body)
    return None

def stmt_list_ends_with_jump(stmts: list[Stmt]) -> bool:
    if not stmts:
        return False
    last = stmts[-1]
    if isinstance(last, (Break, Continue, Return)):
        return True
    if isinstance(last, Block):
        return stmt_list_ends_with_jump(last.stmts)
    return False


class StaticChecker(BaseVisitor):
    def __init__(self, ast_obj=None):
        self.ast = ast_obj

    def check(self):
        # Call the program visitor directly
        self.visitProgram(self.ast, None)

    # ========================================================================
    # KHU VỰC 1: CÁC HÀM HELPER NỘI BỘ CHO MULTI-PASS & MOVE SEMANTICS
    # ========================================================================
    def _init_builtins(self, globals_dict: dict[str, Any]):
        builtins = [
            ("print_i32", [IntType()], VoidType()),
            ("println_i32", [IntType()], VoidType()),
            ("print_f32", [FloatType()], VoidType()),
            ("println_f32", [FloatType()], VoidType()),
            ("print_bool", [BoolType()], VoidType()),
            ("println_bool", [BoolType()], VoidType()),
            ("print_string", [StringType()], VoidType()),
            ("println_string", [StringType()], VoidType()),
            ("println", [], VoidType()),
            ("Box_new", [], VoidType()),  # Sẽ được xử lý đặc biệt trong visitCallExpr
        ]
        for name, p_types, ret_type in builtins:
            globals_dict[name] = FuncSym(
                name=name,
                param_types=p_types,
                return_type=ret_type,
                is_builtin=True
            )

    def _collect_global_declarations(self, decls: list[Decl], env: Env):
        for idx, decl in enumerate(decls):
            name = decl.name.name
            if name in env.globals:
                if isinstance(decl, FuncDecl):
                    raise Redeclared('Function', name)
                elif isinstance(decl, VarDecl):
                    raise Redeclared('Variable', name)
                elif isinstance(decl, StructDecl):
                    raise Redeclared('Struct', name)
                elif isinstance(decl, TypeAliasDecl):
                    raise Redeclared('TypeAlias', name)

            if isinstance(decl, FuncDecl):
                env.globals[name] = FuncSym(
                    name=name,
                    param_types=[p.var_type for p in decl.params],
                    return_type=decl.return_type,
                    ast_node=decl,
                )
            elif isinstance(decl, VarDecl):
                env.globals[name] = VarSym(
                    name=name,
                    typ=decl.var_type,
                    is_mut=decl.is_mut,
                    is_init=(decl.init is not None),
                )
            elif isinstance(decl, StructDecl):
                fields_dict = {}
                for f in decl.fields:
                    f_name = f.name.name
                    if f_name in fields_dict:
                        raise Redeclared('Field', f_name)
                    fields_dict[f_name] = f.var_type

                env.globals[name] = StructSym(
                    name=name,
                    fields=fields_dict,
                    ast_node=decl,
                    order=idx,
                )
            elif isinstance(decl, TypeAliasDecl):
                env.globals[name] = AliasSym(
                    name=name,
                    origin_type=decl.origin_type,
                    ast_node=decl,
                    order=idx,
                )

    def _check_alias_cycle(self, current_name: str, path: list[str], env: Env):
        sym = env.globals.get(current_name)
        if not isinstance(sym, AliasSym):
            return

        def get_alias_deps(t):
            if isinstance(t, NamedType):
                return [t.name.name]
            elif isinstance(t, (ArrayType, BoxType)):
                return get_alias_deps(t.element_type)
            return []

        for next_name in get_alias_deps(sym.origin_type):
            next_sym = env.globals.get(next_name)
            if isinstance(next_sym, AliasSym):
                if next_name in path:
                    cycle_names = path[path.index(next_name):]
                    max_decl = max(
                        (env.globals[name].ast_node for name in cycle_names if name in env.globals),
                        key=lambda d: env.globals[d.name.name].order
                    )
                    raise TypeResolutionError(max_decl)

                self._check_alias_cycle(next_name, path + [next_name], env)

    def _get_storage_deps(self, t):
        if isinstance(t, BoxType):
            return []
        elif isinstance(t, ArrayType):
            return self._get_storage_deps(t.element_type)
        elif isinstance(t, NamedType):
            return [t.name.name]
        return []

    def _check_struct_cycle(self, current_name: str, path: list[str], env: Env):
        sym = env.globals.get(current_name)
        if not isinstance(sym, (StructSym, AliasSym)):
            return

        deps = []
        if isinstance(sym, StructSym):
            for f_type in sym.fields.values():
                deps.extend(self._get_storage_deps(f_type))
        elif isinstance(sym, AliasSym):
            deps.extend(self._get_storage_deps(sym.origin_type))

        for next_name in deps:
            if next_name in path:
                cycle_names = path[path.index(next_name):]
                max_decl = max(
                    (env.globals[name].ast_node for name in cycle_names if name in env.globals),
                    key=lambda d: env.globals[d.name.name].order
                )
                raise TypeResolutionError(max_decl)

            self._check_struct_cycle(next_name, path + [next_name], env)

    def _resolve_types_and_cycles(self, decls: list[Decl], env: Env):
        for decl in decls:
            if isinstance(decl, TypeAliasDecl):
                self._check_alias_cycle(decl.name.name, [decl.name.name], env)

        for decl in decls:
            if isinstance(decl, StructDecl):
                self._check_struct_cycle(decl.name.name, [decl.name.name], env)

        for decl in decls:
            if isinstance(decl, TypeAliasDecl):
                env.globals[decl.name.name].resolved_type = self.visit(decl.origin_type, env)
            elif isinstance(decl, StructDecl):
                struct_fields = env.globals[decl.name.name].fields
                for f_name, f_type in struct_fields.items():
                    struct_fields[f_name] = self.visit(f_type, env)
            elif isinstance(decl, FuncDecl):
                func_info = env.globals[decl.name.name]
                func_info.param_types = [self.visit(p, env) for p in func_info.param_types]
                if isinstance(func_info.return_type, Type):
                    func_info.return_type = self.visit(func_info.return_type, env)

    def _check_entry_point(self, env: Env):
        if "main" not in env.globals:
            raise NoEntryPoint()

        sym = env.globals["main"]
        if not isinstance(sym, FuncSym):
            raise NoEntryPoint()
        
        is_void = isinstance(sym.return_type, VoidType) or sym.return_type is VoidType
        if len(sym.param_types) != 0 or not is_void:
            raise NoEntryPoint()

    def _check_global_var(self, decl: VarDecl, env: Env):
        if decl.var_type is None:
            raise GlobalInitializationError(decl.name.name)

        if decl.init is None:
            raise GlobalInitializationError(decl.name.name)

        if not is_constant_expr(decl.init):
            raise GlobalInitializationError(decl.name.name)

        declared_type = self.visit(decl.var_type, env)
        if isinstance(declared_type, VoidType):
            raise TypeMismatchInStatement(decl)
        init_type = self.visit(decl.init, env)
        if isinstance(init_type, VoidType) or not is_compatible_type(declared_type, init_type):
            raise TypeMismatchInStatement(decl)

        env.globals[decl.name.name].typ = declared_type

    def _consume_expr(self, expr: Expr, env: Env) -> Any:
        expr_type = self.visit(expr, env)
        if isinstance(expr_type, BoxType) and isinstance(expr, Id):
            var_sym = env.lookup_var(expr.name)
            if var_sym is not None:
                var_sym.is_moved = True
        return expr_type

    # ========================================================================
    # KHU VỰC 2: CÁC HÀM VISIT ĐƠN GIẢN
    # ========================================================================

    # --- 2.1. Khai báo đã xử lý ở Global Pass (No-op) ---
    def visitStructDecl(self, ast: StructDecl, o: Any):
        pass

    def visitTypeAliasDecl(self, ast: TypeAliasDecl, o: Any):
        pass

    def visitCase(self, ast: Case, o: Any):
        pass

    # --- 2.2. Kiểu nguyên thủy (Primitive Types) ---
    def visitIntType(self, ast: IntType, o: Any) -> IntType:
        return ast

    def visitFloatType(self, ast: FloatType, o: Any) -> FloatType:
        return ast

    def visitBoolType(self, ast: BoolType, o: Any) -> BoolType:
        return ast

    def visitStringType(self, ast: StringType, o: Any) -> StringType:
        return ast

    def visitVoidType(self, ast: VoidType, o: Any) -> VoidType:
        return ast

    def visitNilType(self, ast: NilType, o: Any) -> NilType:
        return ast

    # --- 2.3. Hằng giá trị (Literals) ---
    def visitIntLiteral(self, ast: IntLiteral, o: Any) -> IntType:
        return IntType()

    def visitFloatLiteral(self, ast: FloatLiteral, o: Any) -> FloatType:
        return FloatType()

    def visitBoolLiteral(self, ast: BoolLiteral, o: Any) -> BoolType:
        return BoolType()

    def visitStringLiteral(self, ast: StringLiteral, o: Any) -> StringType:
        return StringType()

    def visitNilLiteral(self, ast: NilLiteral, o: Any) -> NilType:
        return NilType()

    # --- 2.4. Wrapper đơn giản ---
    def visitExprStmt(self, ast: ExprStmt, o: Any):
        self.visit(ast.expr, o)

    def visitFieldInit(self, ast: FieldInit, o: Any) -> Any:
        return self.visit(ast.expr, o)


    # ========================================================================
    # KHU VỰC 3: CÁC HÀM VISIT MỨC ĐỘ TRUNG BÌNH
    # ========================================================================

    # --- 3.1. Kiểu phức hợp & Định danh kiểu ---
    def visitArrayType(self, ast: ArrayType, o: Any) -> ArrayType:
        ele_type = self.visit(ast.element_type, o)
        return ArrayType(ele_type, ast.size)

    def visitBoxType(self, ast: BoxType, o: Any) -> BoxType:
        ele_type = self.visit(ast.element_type, o)
        return BoxType(ele_type)

    def visitNamedType(self, ast: NamedType, o: Any) -> Type:
        name = ast.name.name
        if name in o.globals:
            sym = o.globals[name]
            if isinstance(sym, StructSym):
                return NamedType(ast.name)
            elif isinstance(sym, AliasSym):
                return self.visit(sym.origin_type, o)
        raise Undeclared('Type', name)

    # --- 3.2. Câu lệnh nhảy & Khối lệnh đơn giản ---
    def visitBlock(self, ast: Block, o: Any):
        block_env = o.enter_scope()
        for stmt in ast.stmts:
            self.visit(stmt, block_env)
        return None

    def visitBreak(self, ast: Break, o: Any):
        if not o.in_loop and not o.in_switch:
            raise InvalidControlFlow(ast)
        return None

    def visitContinue(self, ast: Continue, o: Any):
        if not o.in_loop:
            raise InvalidControlFlow(ast)
        return None

    def visitReturn(self, ast: Return, o: Any):
        expected_ret = o.return_type
        is_expected_void = isinstance(expected_ret, VoidType) or expected_ret is VoidType

        if ast.expr is not None:
            ret_type = self._consume_expr(ast.expr, o)
            if is_expected_void or not is_compatible_type(expected_ret, ret_type):
                raise TypeMismatchInStatement(ast)
        else:
            if not is_expected_void:
                raise TypeMismatchInStatement(ast)
            
        return None

    # --- 3.3. Biểu thức toán tử & Truy cập cơ bản ---
    def visitUnaryOp(self, ast: UnaryOp, o: Any) -> Any:
        op = ast.op
        expr_type = self.visit(ast.body, o)

        if op == '-':
            if isinstance(expr_type, IntType):
                return IntType()
            elif isinstance(expr_type, FloatType):
                return FloatType()

        elif op == '!':
            if isinstance(expr_type, BoolType):
                return BoolType()
            
        elif op == '*':
            if isinstance(expr_type, BoxType):
                return expr_type.element_type

        raise TypeMismatchInExpression(ast)

    def visitBinaryOp(self, ast: BinaryOp, o: Any) -> Any:
        l_type = self.visit(ast.left, o)
        op = ast.op
        r_type = self.visit(ast.right, o)
        if op in ('+', '-', '*', '/'):
            if isinstance(l_type, IntType) and isinstance(r_type, IntType):
                return IntType()
            elif (isinstance(l_type, (IntType, FloatType)) and isinstance(r_type, (IntType, FloatType))) and \
                 (isinstance(l_type, FloatType) or isinstance(r_type, FloatType)):
                return FloatType()
        elif op == '%':
            if isinstance(l_type, IntType) and isinstance(r_type, IntType):
                return IntType()
        elif op in ('&&', '||'):
            if isinstance(l_type, BoolType) and isinstance(r_type, BoolType):
                return BoolType()
        elif op in ('<', '<=', '>', '>='):
            if isinstance(l_type, (IntType, FloatType)) and isinstance(r_type, (IntType, FloatType)):
                return BoolType()
        elif op in ('==', '!='):
            if can_compare_equality(l_type, r_type):
                return BoolType()
        raise TypeMismatchInExpression(ast)

    def visitId(self, ast: Id, o: Any) -> Any:
        name = ast.name
        var_sym = o.lookup_var(name)
        if var_sym is None:
            raise Undeclared('Variable', name)
        if not var_sym.is_init or var_sym.is_moved:
            raise UseAfterMoveOrUninitialized(name)
        return var_sym.typ

    def visitArrayCell(self, ast: ArrayCell, o: Any) -> Any:
        arr_type = self.visit(ast.arr, o)
        idx_type = self.visit(ast.idx, o)
        if not (isinstance(arr_type, ArrayType) and isinstance(idx_type, IntType)):
            raise TypeMismatchInExpression(ast)
        return arr_type.element_type

    def visitFieldAccess(self, ast: FieldAccess, o: Any) -> Any:
        field_name = ast.field.name
        obj_type = self.visit(ast.obj, o)
        if not isinstance(obj_type, NamedType):
            raise TypeMismatchInExpression(ast)
        struct_name = obj_type.name.name
        sym = o.globals.get(struct_name)
        if not isinstance(sym, StructSym):
            raise TypeMismatchInExpression(ast)
        if field_name not in sym.fields:
            raise Undeclared('Field', field_name)
        return sym.fields[field_name]

    def visitArrayLiteral(self, ast: ArrayLiteral, o: Any) -> ArrayType:
        elem_types = [self._consume_expr(ele, o) for ele in ast.elements]
        target_type = elem_types[0]
        for t in elem_types[1:]:
            target_type = merge_elem_types(target_type, t)
            if target_type is None:
                raise TypeMismatchInExpression(ast)
        return ArrayType(target_type, len(ast.elements))

    # ========================================================================
    # KHU VỰC 4: CÁC HÀM VISIT PHỨC TẠP
    # ========================================================================

    # --- 4.1. Điều phối chương trình & Khai báo hàm/biến ---
    def visitProgram(self, ast: Program, o: Any) -> Any:
        env = Env()

        self._init_builtins(env.globals)
        self._collect_global_declarations(ast.decls, env)
        self._resolve_types_and_cycles(ast.decls, env)
        self._check_entry_point(env)

        for decl in ast.decls:
            if isinstance(decl, VarDecl):
                self._check_global_var(decl, env)

        for decl in ast.decls:
            if isinstance(decl, FuncDecl):
                self.visit(decl, env)

        return None

    def visitFuncDecl(self, ast: FuncDecl, o: Any):
        param_scope = {}
        for param in ast.params:
            p_name = param.name.name
            if p_name in param_scope:
                raise Redeclared('Parameter', p_name)
            p_type = self.visit(param.var_type, o)
            param_scope[p_name] = VarSym(name=p_name, typ=p_type, is_mut=False, is_init=True)

        func_env = Env(
            globals=o.globals,
            scopes=[param_scope],
            return_type=self.visit(ast.return_type, o) if isinstance(ast.return_type, Type) else ast.return_type,
            in_loop=False,
            in_switch=False
        )

        self.visit(ast.body, func_env)
        return None

    def visitVarDecl(self, ast: VarDecl, o: Any):
        name = ast.name.name
        current_scope = o.scopes[-1]

        if name in current_scope:
            raise Redeclared('Variable', name)
        
        var_type = None
        is_init = False

        if ast.var_type is not None:
            var_type = self.visit(ast.var_type, o)
            if isinstance(var_type, VoidType):
                raise TypeMismatchInStatement(ast)
            if ast.init is not None:
                init_type = self._consume_expr(ast.init, o)
                if isinstance(init_type, VoidType) or not is_compatible_type(var_type, init_type):
                    raise TypeMismatchInStatement(ast)
                is_init = True
            else:
                if not ast.is_mut:
                    raise TypeMismatchInStatement(ast)
                is_init = False
        else:
            init_type = self._consume_expr(ast.init, o)
            if isinstance(init_type, VoidType):
                raise TypeMismatchInStatement(ast)
            if has_nil_type(init_type):
                raise TypeResolutionError(ast)
            var_type = init_type
            is_init = True

        current_scope[name] = VarSym(name=name, typ=var_type, is_mut=ast.is_mut, is_init=is_init)
        return None

    # --- 4.2. Luồng điều khiển có rẽ nhánh ---
    def visitIf(self, ast: If, o: Any):
        cond_type = self.visit(ast.cond, o)
        if not isinstance(cond_type, BoolType):
            raise TypeMismatchInStatement(ast)
        
        snap_before = o.snapshot_var_states()

        self.visit(ast.then_stmt, o)
        snap_then = o.snapshot_var_states()

        if ast.else_stmt is not None:
            o.restore_var_states(snap_before)
            self.visit(ast.else_stmt, o)
            snap_else = o.snapshot_var_states()
            o.merge_branch_states([snap_then, snap_else])
        else:
            o.merge_branch_states([snap_then, snap_before])

        return None

    def visitWhile(self, ast: While, o: Any):
        cond_type = self.visit(ast.cond, o)
        if not isinstance(cond_type, BoolType):
            raise TypeMismatchInStatement(ast)
        
        snap_before = o.snapshot_var_states()
        loop_env = Env(
            globals=o.globals,
            scopes=o.scopes,
            return_type=o.return_type,
            in_loop=True,
            in_switch=o.in_switch
        )
        self.visit(ast.body, loop_env)
        snap_body = o.snapshot_var_states()

        o.merge_branch_states([snap_body, snap_before])
        return None

    def visitFor(self, ast: For, o: Any):
        start_type = self.visit(ast.start, o)
        if not isinstance(start_type, IntType):
            raise TypeMismatchInStatement(ast)
        end_type = self.visit(ast.end, o)
        if not isinstance(end_type, IntType):
            raise TypeMismatchInStatement(ast)
        
        snap_before = o.snapshot_var_states()

        for_scope = {
            ast.var_name.name: VarSym(name=ast.var_name.name, typ=IntType(), is_mut=False, is_init=True)
        }
        for_env = Env(
            globals=o.globals,
            scopes=o.scopes + [for_scope],
            return_type=o.return_type,
            in_loop=True,
            in_switch=o.in_switch
        )

        self.visit(ast.body, for_env)

        snap_body = o.snapshot_var_states()
        o.merge_branch_states([snap_body, snap_before])
        return None

    def visitSwitch(self, ast: Switch, o: Any):
        expr_type = self.visit(ast.expr, o)
        if not (isinstance(expr_type, IntType) or isinstance(expr_type, BoolType)):
            raise TypeMismatchInStatement(ast)
        
        switch_scope = {}
        switch_env = Env(
            globals=o.globals,
            scopes=o.scopes + [switch_scope],
            return_type=o.return_type,
            in_loop=o.in_loop,
            in_switch=True
        )

        snap_before = switch_env.snapshot_var_states()
        branch_snaps = []
        prev_snap = None

        for case in ast.cases:
            if not is_constant_expr(case.val):
                raise TypeMismatchInStatement(ast)
            case_val_type = self.visit(case.val, o)
            if type(case_val_type) is not type(expr_type):
                raise TypeMismatchInStatement(ast)
            
            if prev_snap is not None:
                switch_env.merge_branch_states([snap_before, prev_snap])
            else:
                switch_env.restore_var_states(snap_before)

            for var in switch_scope.values():
                var.is_init = False

            for stmt in case.body:
                self.visit(stmt, switch_env)

            cur_snap = switch_env.snapshot_var_states()
            ends_with_jump = stmt_list_ends_with_jump(case.body)
            if ends_with_jump:
                branch_snaps.append(cur_snap)
                prev_snap = None
            else:
                prev_snap = cur_snap

        if ast.default_stmt is not None:
            if prev_snap is not None:
                switch_env.merge_branch_states([snap_before, prev_snap])
            else:
                switch_env.restore_var_states(snap_before)

            for var in switch_scope.values():
                var.is_init = False

            for stmt in ast.default_stmt:
                self.visit(stmt, switch_env)

            branch_snaps.append(switch_env.snapshot_var_states())
        else:
            if prev_snap is not None:
                branch_snaps.append(prev_snap)
            branch_snaps.append(snap_before)

        if branch_snaps:
            switch_env.merge_branch_states(branch_snaps)

        return None

    # --- 4.3. Biểu thức phức tạp ---
    def visitCallExpr(self, ast: CallExpr, o: Any) -> Any:
        fn_name = ast.name.name

        if any(fn_name in scope for scope in o.scopes):
            raise Undeclared('Function', fn_name)
        
        func_info = o.globals.get(fn_name)
        if not isinstance(func_info, FuncSym):
            raise Undeclared('Function', fn_name)
        
        if func_info.name == "Box_new":
            if len(ast.args) != 1:
                raise TypeMismatchInExpression(ast)
            arg_type = self._consume_expr(ast.args[0], o)
            return BoxType(arg_type)
        
        params = func_info.param_types
        if len(params) != len(ast.args):
            raise TypeMismatchInExpression(ast)
        
        for idx, arg in enumerate(ast.args):
            arg_type = self._consume_expr(arg, o)
            if not is_compatible_type(params[idx], arg_type):
                raise TypeMismatchInExpression(ast)
            
        return func_info.return_type

    def visitStructInit(self, ast: StructInit, o: Any) -> NamedType:
        raw_name = ast.name.name
        if raw_name not in o.globals:
            raise Undeclared('Struct', raw_name)
        
        sym = o.globals[raw_name]
        if isinstance(sym, AliasSym):
            resolved = sym.resolved_type
            if isinstance(resolved, NamedType) and resolved.name.name in o.globals:
                sym = o.globals[resolved.name.name]

        if not isinstance(sym, StructSym):
            raise Undeclared('Struct', raw_name)
        
        struct_name = sym.name
        expected_fields = sym.fields

        seen_fields = set()
        for field_init in ast.initializers:
            f_name = field_init.name.name
            if f_name not in expected_fields:
                raise Undeclared('Field', f_name)
            if f_name in seen_fields:
                raise StructInitializationError(struct_name)
            seen_fields.add(f_name)

            expr_type = self._consume_expr(field_init.expr, o)
            declared_type = expected_fields[f_name]
            if not is_compatible_type(declared_type, expr_type):
                raise TypeMismatchInExpression(ast)

        if len(seen_fields) != len(expected_fields):
            raise StructInitializationError(struct_name)
        
        return NamedType(Id(struct_name))

    def visitAssign(self, ast: Assign, o: Any) -> Any:
        var_info = None

        if isinstance(ast.lhs, Id):
            name = ast.lhs.name
            var_info = o.lookup_var(name)
            if var_info is None:
                raise Undeclared('Variable', name)
            if not var_info.is_mut:
                raise CannotAssignToConstant(ast)
            lhs_type = var_info.typ
        else:
            lhs_type = self.visit(ast.lhs, o)

            base_id = get_base_id(ast.lhs)
            if base_id is None:
                raise CannotAssignToConstant(ast)
            var_info = o.lookup_var(base_id.name)
            if var_info is None:
                raise Undeclared('Variable', base_id.name)
            if not var_info.is_mut:
                raise CannotAssignToConstant(ast)
            
        rhs_type = self._consume_expr(ast.rhs, o)

        if not is_compatible_type(lhs_type, rhs_type):
            raise TypeMismatchInExpression(ast)
        
        if isinstance(ast.lhs, Id) and var_info is not None:
            var_info.is_init = True
            var_info.is_moved = False

        return lhs_type