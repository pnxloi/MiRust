"""
Code Generator skeleton for MiRust.
"""

from typing import Any
from utils.AST import *
from utils.Visitor import BaseVisitor
from codegen.Emitter import Emitter
from codegen.Frame import Frame
from codegen.Io import IO_SYMBOL_LIST
from codegen.Utils import Symbol, FunctionType, CName, SubBody, Access, Index, StructType
from functools import reduce

class StringArrayType:
    """Marker type for JVM main(String[] args)."""
    pass

class CodeGenerator(BaseVisitor):
    def __init__(self):
        self.emit = None
        self.class_name = "MiRustProgram"
        self.functions = {}
        self.type_aliases = {}
        self.struct_fields = {}

    def resolve_type(self, typ):
        if isinstance(typ, NamedType):
            name = typ.name.name if isinstance(typ.name, Id) else str(typ.name)
            if name in self.type_aliases:
                return self.resolve_type(self.type_aliases[name])
            if name in self.struct_fields:
                return StructType(name)
            return typ
        if isinstance(typ, ArrayType):
            return ArrayType(self.resolve_type(typ.element_type), typ.size)
        if isinstance(typ, BoxType):
            return BoxType(self.resolve_type(typ.element_type))
        return typ

    def visitProgram(self, node: Program, o: Any = None):
        self.emit = Emitter(f"{self.class_name}.j")
        self.emit.print_out(self.emit.emit_prolog(self.class_name))
        self.functions = {}
        self.type_aliases = {}
        self.struct_fields = {}
        list(map(lambda sym: self.functions.update({sym.name: sym}), IO_SYMBOL_LIST))
        type_decls = [d for d in node.decls if isinstance(d, TypeAliasDecl)]
        struct_decls = [d for d in node.decls if isinstance(d, StructDecl)]
        func_decls = [d for d in node.decls if isinstance(d, FuncDecl)]
        var_decls = [d for d in node.decls if isinstance(d, VarDecl)]
        list(map(lambda d: self.type_aliases.update({d.name.name: d.origin_type}), type_decls))
        list(map(lambda d: self.struct_fields.update({d.name.name: {}}), struct_decls))
        for d in struct_decls:
            self.struct_fields[d.name.name] = {
                f.name.name: self.resolve_type(f.var_type) for f in d.fields
            }
        for d in func_decls:
            if d.name.name == "main":
                mtype = FunctionType([StringArrayType()], VoidType())
            else:
                param_types = [self.resolve_type(p.var_type) for p in d.params]
                ret_type = self.resolve_type(d.return_type)
                mtype = FunctionType(param_types, ret_type)
            self.functions[d.name.name] = Symbol(d.name.name, mtype, CName(self.class_name))
        global_env = []
        clinit_frame = Frame("<clinit>", VoidType())
        clinit_frame.enter_scope(True)
        clinit_code = ""
        for d in var_decls:
            init_code = ""
            init_type = None
            if d.init is not None:
                init_code, init_type = self.visit(d.init, Access(clinit_frame, global_env, False))
            vtype = self.resolve_type(d.var_type) if d.var_type is not None else init_type
            self.emit.print_out(self.emit.emit_attribute(d.name.name, vtype, is_static=True))
            if d.init is not None:
                if isinstance(vtype, FloatType) and isinstance(init_type, IntType):
                    init_code += self.emit.emit_i2f(clinit_frame)
                init_code += self.emit_copy_value(vtype, clinit_frame)
                lexeme = f"{self.class_name}/{d.name.name}"
                clinit_code += init_code + self.emit.emit_put_static(lexeme, vtype, clinit_frame)
            global_env = [Symbol(d.name.name, vtype, CName(self.class_name))] + global_env
        if clinit_code:
            clinit_type = FunctionType([], VoidType())
            self.emit.print_out(self.emit.emit_method("<clinit>", clinit_type, True))
            start_lbl = clinit_frame.get_start_label()
            end_lbl = clinit_frame.get_end_label()
            self.emit.print_out(self.emit.emit_label(start_lbl, clinit_frame))
            self.emit.print_out(clinit_code)
            self.emit.print_out(self.emit.emit_return(VoidType(), clinit_frame))
            self.emit.print_out(self.emit.emit_label(end_lbl, clinit_frame))
            clinit_frame.exit_scope()
            self.emit.print_out(self.emit.emit_end_method(clinit_frame))
        for d in func_decls:
            self.visit(d, SubBody(None, global_env))
        self.emit.emit_epilog()
        for d in struct_decls:
            self.visit(d, None)

    def visitTypeAliasDecl(self, node: TypeAliasDecl, o: Any = None):
        return o

    def visitFuncDecl(self, node: FuncDecl, o: Any = None):
        fn_sym = self.functions[node.name.name]
        mtype = fn_sym.type
        frame = Frame(node.name.name, mtype.return_type)
        frame.enter_scope(True)
        self.emit.print_out(self.emit.emit_method(node.name.name, mtype, True))
        start_label = frame.get_start_label()
        end_label = frame.get_end_label()
        self.emit.print_out(self.emit.emit_label(start_label, frame))
        local_env = o.sym
        if node.name.name == "main":
            args_idx = frame.get_new_index()
            self.emit.print_out(
                self.emit.emit_var(args_idx, "args", StringArrayType(), start_label, end_label)
            )
        else:
            for param, ptype in zip(node.params, mtype.param_types):
                idx = frame.get_new_index()
                self.emit.print_out(
                    self.emit.emit_var(idx, param.name.name, ptype, start_label, end_label)
                )
                local_env = [Symbol(param.name.name, ptype, Index(idx))] + local_env
        self.visit(node.body, SubBody(frame, local_env))
        if isinstance(mtype.return_type, VoidType):
            self.emit.print_out(self.emit.emit_return(VoidType(), frame))
        else:
            if isinstance(mtype.return_type, (IntType, BoolType)):
                default_code = self.emit.emit_push_iconst(0, frame)
            elif isinstance(mtype.return_type, FloatType):
                default_code = self.emit.emit_push_fconst("0.0", frame)
            else:
                default_code = self.emit.emit_push_null(frame)
            self.emit.print_out(default_code + self.emit.emit_return(mtype.return_type, frame))
        self.emit.print_out(self.emit.emit_label(end_label, frame))
        frame.exit_scope()
        self.emit.print_out(self.emit.emit_end_method(frame))

    def visitExprStmt(self, node: ExprStmt, o: SubBody = None):
        expr_code, expr_type = self.visit(node.expr, Access(o.frame, o.sym, is_left=False))
        if type(expr_type) is not VoidType:
            expr_code += self.emit.emit_pop(o.frame)
        self.emit.print_out(expr_code)
        return o

    def visitCallExpr(self, node: CallExpr, o: Access = None):
        frame = o.frame
        if node.name.name == "Box_new":
            c1 = self.emit.emit_push_iconst(1, frame)
            c2 = self.emit.emit_dup(frame)
            c3 = self.emit.emit_push_iconst(0, frame)
            arg_code, arg_type = self.visit(node.args[0], o)
            arg_code += self.emit_copy_value(arg_type, frame)
            code = (
                c1
                + self.emit.emit_new_array(arg_type, frame)
                + c2
                + c3
                + arg_code
                + self.emit.emit_array_store(arg_type, frame)
            )
            return code, BoxType(arg_type)
        fn_sym = self.functions[node.name.name]
        args_code = ""
        for arg_expr, param_type in zip(node.args, fn_sym.type.param_types):
            arg_code, arg_type = self.visit(arg_expr, o)
            if isinstance(param_type, FloatType) and isinstance(arg_type, IntType):
                arg_code += self.emit.emit_i2f(frame)
            arg_code += self.emit_copy_value(param_type, frame)
            args_code += arg_code
        invoke_code = self.emit.emit_invoke_static(
            f"{fn_sym.value.value}/{node.name.name}", fn_sym.type, frame
        )
        return args_code + invoke_code, fn_sym.type.return_type

    def visitIntLiteral(self, node: IntLiteral, o: Access = None):
        return self.emit.emit_push_iconst(node.value, o.frame), IntType()




    # =========================================================================
    # CỤM 1: LÀM VIỆC VỚI HẰNG SỐ (LITERALS)
    # =========================================================================

    def visitFloatLiteral(self, node: FloatLiteral, o: Access = None):
        return self.emit.emit_push_fconst(str(node.value), o.frame), FloatType()

    def visitBoolLiteral(self, node: BoolLiteral, o: Access = None):
        return self.emit.emit_push_iconst(1 if node.value else 0, o.frame), BoolType()

    def visitStringLiteral(self, node: StringLiteral, o: Access = None):
        return self.emit.emit_push_const(node.value, StringType(), o.frame), StringType()

    def visitNilLiteral(self, node: NilLiteral, o: Access = None):
        return self.emit.emit_push_null(o.frame), NilType()




    # =========================================================================
    # CỤM 2: KHỐI LỆNH, BIẾN CỤC BỘ & PHÉP GÁN
    # =========================================================================

    def visitBlock(self, node: Block, o: SubBody = None):
        o.frame.enter_scope(False)
        start_lbl = o.frame.get_start_label()
        end_lbl = o.frame.get_end_label()
        self.emit.print_out(self.emit.emit_label(start_lbl, o.frame))
        reduce(lambda acc, stmt: self.visit(stmt, acc), node.stmts, o)
        self.emit.print_out(self.emit.emit_label(end_lbl, o.frame))
        o.frame.exit_scope()
        return o


    def visitVarDecl(self, node: VarDecl, o: SubBody = None):
        if o is None:
            return None

        if node.init is not None:
            init_code, init_type = self.visit(node.init, Access(o.frame, o.sym, is_left=False))
        else:
            init_code, init_type = "", None

        var_type = self.resolve_type(node.var_type) if node.var_type is not None else init_type

        idx = o.frame.get_new_index()
        self.emit.print_out(
            self.emit.emit_var(
                idx, node.name.name, var_type, o.frame.get_start_label(), o.frame.get_end_label()
            )
        )

        if node.init is not None:
            if type(var_type) is FloatType and type(init_type) is IntType:
                init_code += self.emit.emit_i2f(o.frame)
            init_code += self.emit_copy_value(var_type, o.frame)
            write_code = self.emit.emit_write_var(node.name.name, var_type, idx, o.frame)
            self.emit.print_out(init_code + write_code)

        new_sym = Symbol(node.name.name, var_type, Index(idx))
        return SubBody(o.frame, [new_sym] + o.sym)


    def visitAssign(self, node: Assign, o: Access = None):
        frame = o.frame
        prep_rhs = (
            lambda r_type, l_type: (
                self.emit.emit_i2f(frame)
                if isinstance(l_type, FloatType) and isinstance(r_type, IntType)
                else ""
            )
            + self.emit_copy_value(l_type, frame)
        )
        if isinstance(node.lhs, Id):
            sym = next(s for s in o.sym if s.name == node.lhs.name)
            lhs_type = sym.type
            r_code, r_type = self.visit(node.rhs, Access(frame, o.sym, False))
            r_code += prep_rhs(r_type, lhs_type)
            dup_code = self.emit.emit_dup(frame)
            store_code, _ = self.visit(node.lhs, Access(frame, o.sym, True))
            return r_code + dup_code + store_code, lhs_type
        if isinstance(node.lhs, (ArrayCell, UnaryOp)):
            if isinstance(node.lhs, ArrayCell):
                ref_code, ref_type = self.visit(node.lhs.arr, Access(frame, o.sym, False))
                idx_code, _ = self.visit(node.lhs.idx, Access(frame, o.sym, False))
            else:
                ref_code, ref_type = self.visit(node.lhs.body, Access(frame, o.sym, False))
                idx_code = self.emit.emit_push_iconst(0, frame)
            lhs_type = ref_type.element_type
            r_code, r_type = self.visit(node.rhs, Access(frame, o.sym, False))
            r_code += prep_rhs(r_type, lhs_type)
            code = (
                ref_code
                + idx_code
                + r_code
                + self.emit.emit_dup_x2(frame)
                + self.emit.emit_array_store(lhs_type, frame)
            )
            return code, lhs_type
        obj_code, obj_type = self.visit(node.lhs.obj, Access(frame, o.sym, False))
        struct_name = obj_type.struct_name
        field_name = node.lhs.field.name
        lhs_type = self.struct_fields[struct_name][field_name]
        r_code, r_type = self.visit(node.rhs, Access(frame, o.sym, False))
        r_code += prep_rhs(r_type, lhs_type)
        code = (
            obj_code
            + r_code
            + self.emit.emit_dup_x1(frame)
            + self.emit.emit_put_field(f"{struct_name}/{field_name}", lhs_type, frame)
        )
        return code, lhs_type
    

    def visitId(self, node: Id, o: Access = None):
        sym = next(s for s in o.sym if s.name == node.name)
        if isinstance(sym.value, Index):
            if o.is_left:
                code = self.emit.emit_write_var(sym.name, sym.type, sym.value.value, o.frame)
            else:
                code = self.emit.emit_read_var(sym.name, sym.type, sym.value.value, o.frame)
        else:
            lexeme = f"{sym.value.value}/{sym.name}"
            if o.is_left:
                code = self.emit.emit_put_static(lexeme, sym.type, o.frame)
            else:
                code = self.emit.emit_get_static(lexeme, sym.type, o.frame)
        return code, sym.type






    # =========================================================================
    # CỤM 3: TOÁN TỬ VÀ BIỂU THỨC (OPERATORS)
    # =========================================================================

    def visitUnaryOp(self, node: UnaryOp, o: Access = None):
        code, typ = self.visit(node.body, o)
        op = node.op
        if op == "-":
            op_code = self.emit.emit_neg_op(typ, o.frame)
        elif op == "!":
            op_code = self.emit.emit_not_op(o.frame)
        elif op == "*":
            inner_type = typ.element_type
            op_code = self.emit.emit_push_iconst(0, o.frame) + self.emit.emit_array_load(inner_type, o.frame)
            return code + op_code, inner_type
        return code + op_code, typ


    def visitBinaryOp(self, node: BinaryOp, o: Access = None):
        op = node.op
        frame = o.frame
        if op == "&&":
            label_false = frame.get_new_label()
            label_end = frame.get_new_label()
            l_code, _ = self.visit(node.left, o)
            r_code, _ = self.visit(node.right, o)
            code = (
                l_code
                + self.emit.emit_if_false(label_false, frame)
                + r_code
                + self.emit.emit_goto(label_end, frame)
                + self.emit.emit_label(label_false, frame)
                + self.emit.jvm.emitICONST(0)
                + self.emit.emit_label(label_end, frame)
            )
            return code, BoolType()
        if op == "||":
            label_true = frame.get_new_label()
            label_end = frame.get_new_label()
            l_code, _ = self.visit(node.left, o)
            r_code, _ = self.visit(node.right, o)
            code = (
                l_code
                + self.emit.emit_if_true(label_true, frame)
                + r_code
                + self.emit.emit_goto(label_end, frame)
                + self.emit.emit_label(label_true, frame)
                + self.emit.jvm.emitICONST(1)
                + self.emit.emit_label(label_end, frame)
            )
            return code, BoolType()
        l_code, l_type = self.visit(node.left, o)
        r_code, r_type = self.visit(node.right, o)
        if isinstance(l_type, FloatType) and isinstance(r_type, IntType):
            r_code += self.emit.emit_i2f(frame)
            op_type = FloatType()
        elif isinstance(l_type, IntType) and isinstance(r_type, FloatType):
            l_code += self.emit.emit_i2f(frame)
            op_type = FloatType()
        else:
            op_type = l_type
        if op in ["+", "-"]:
            code = l_code + r_code + self.emit.emit_add_op(op, op_type, frame)
            return code, op_type
        if op in ["*", "/"]:
            code = l_code + r_code + self.emit.emit_mul_op(op, op_type, frame)
            return code, op_type
        if op == "%":
            code = l_code + r_code + self.emit.emit_mod(frame)
            return code, IntType()
        code = l_code + r_code + self.emit.emit_re_op(op, op_type, frame)
        return code, BoolType()






    # =========================================================================
    # CỤM 4: CÂU LỆNH ĐIỀU KHIỂN LUỒNG (CONTROL FLOW)
    # =========================================================================

    def visitIf(self, node: If, o: SubBody = None):
        cond_code, _ = self.visit(node.cond, Access(o.frame, o.sym, is_left=False))
        self.emit.print_out(cond_code)

        if node.else_stmt is not None:
            false_lbl = o.frame.get_new_label()
            end_lbl = o.frame.get_new_label()
            self.emit.print_out(self.emit.emit_if_false(false_lbl, o.frame))
            self.visit(node.then_stmt, o)
            self.emit.print_out(self.emit.emit_goto(end_lbl, o.frame))
            self.emit.print_out(self.emit.emit_label(false_lbl, o.frame))
            self.visit(node.else_stmt, o)
            self.emit.print_out(self.emit.emit_label(end_lbl, o.frame))
        else:
            end_lbl = o.frame.get_new_label()
            self.emit.print_out(self.emit.emit_if_false(end_lbl, o.frame))
            self.visit(node.then_stmt, o)
            self.emit.print_out(self.emit.emit_label(end_lbl, o.frame))
        return o
    

    def visitWhile(self, node: While, o: SubBody = None):
        o.frame.enter_loop()
        con_lbl = o.frame.get_continue_label()
        brk_lbl = o.frame.get_break_label()
        self.emit.print_out(self.emit.emit_label(con_lbl, o.frame))
        cond_code, _ = self.visit(node.cond, Access(o.frame, o.sym, is_left=False))
        self.emit.print_out(cond_code)
        self.emit.print_out(self.emit.emit_if_false(brk_lbl, o.frame))
        self.visit(node.body, o)
        self.emit.print_out(self.emit.emit_goto(con_lbl, o.frame))
        self.emit.print_out(self.emit.emit_label(brk_lbl, o.frame))
        o.frame.exit_loop()
        return o

    def visitFor(self, node: For, o: SubBody = None):
        o.frame.enter_scope(False)
        start_lbl = o.frame.get_start_label()
        end_lbl = o.frame.get_end_label()
        self.emit.print_out(self.emit.emit_label(start_lbl, o.frame))
        o.frame.enter_loop()
        con_lbl = o.frame.get_continue_label()
        brk_lbl = o.frame.get_break_label()
        loop_lbl = o.frame.get_new_label()
        start_code, _ = self.visit(node.start, Access(o.frame, o.sym, is_left=False))
        i_idx = o.frame.get_new_index()
        self.emit.print_out(self.emit.emit_var(i_idx, node.var_name.name, IntType(), start_lbl, end_lbl))
        self.emit.print_out(start_code + self.emit.emit_write_var(node.var_name.name, IntType(), i_idx, o.frame))
        end_code, _ = self.visit(node.end, Access(o.frame, o.sym, is_left=False))
        end_idx = o.frame.get_new_index()
        self.emit.print_out(end_code + self.emit.emit_write_var("$for_end", IntType(), end_idx, o.frame))
        loop_o = SubBody(o.frame, [Symbol(node.var_name.name, IntType(), Index(i_idx))] + o.sym)
        self.emit.print_out(self.emit.emit_label(loop_lbl, o.frame))
        cond_code = (
            self.emit.emit_read_var(node.var_name.name, IntType(), i_idx, o.frame)
            + self.emit.emit_read_var("$for_end", IntType(), end_idx, o.frame)
            + self.emit.emit_re_op("<", IntType(), o.frame)
        )
        self.emit.print_out(cond_code)
        self.emit.print_out(self.emit.emit_if_false(brk_lbl, o.frame))
        self.visit(node.body, loop_o)
        self.emit.print_out(self.emit.emit_label(con_lbl, o.frame))
        self.emit.print_out(self.emit.emit_iinc(i_idx, 1, o.frame))
        self.emit.print_out(self.emit.emit_goto(loop_lbl, o.frame))
        self.emit.print_out(self.emit.emit_label(brk_lbl, o.frame))
        o.frame.exit_loop()
        self.emit.print_out(self.emit.emit_label(end_lbl, o.frame))
        o.frame.exit_scope()
        return o

    def visitBreak(self, node: Break, o: SubBody = None):
        self.emit.print_out(self.emit.emit_goto(o.frame.brk_label[-1], o.frame))
        return o

    def visitContinue(self, node: Continue, o: SubBody = None):
        self.emit.print_out(self.emit.emit_goto(o.frame.con_label[-1], o.frame))
        return o

    def visitReturn(self, node: Return, o: SubBody = None):
        if node.expr is not None:
            expr_code, expr_type = self.visit(node.expr, Access(o.frame, o.sym, is_left=False))
            ret_type = o.frame.return_type
            if type(ret_type) is FloatType and type(expr_type) is IntType:
                expr_code += self.emit.emit_i2f(o.frame)
            expr_code += self.emit_copy_value(ret_type, o.frame)
            expr_code += self.emit.emit_return(ret_type, o.frame)
            self.emit.print_out(expr_code)
        else:
            self.emit.print_out(self.emit.emit_return(VoidType(), o.frame))
        return o


    def visitSwitch(self, node: Switch, o: SubBody = None):
        o.frame.enter_scope(False)
        start_lbl = o.frame.get_start_label()
        end_lbl = o.frame.get_end_label()
        self.emit.print_out(self.emit.emit_label(start_lbl, o.frame))
        exit_lbl = o.frame.get_new_label()
        o.frame.brk_label.append(exit_lbl)
        expr_code, expr_type = self.visit(node.expr, Access(o.frame, o.sym, is_left=False))
        switch_idx = o.frame.get_new_index()
        self.emit.print_out(expr_code + self.emit.emit_write_var("$switch_val", expr_type, switch_idx, o.frame))
        case_labels = [o.frame.get_new_label() for _ in node.cases]
        default_lbl = o.frame.get_new_label() if node.default_stmt is not None else exit_lbl
        for case, case_lbl in zip(node.cases, case_labels):
            read_code = self.emit.emit_read_var("$switch_val", expr_type, switch_idx, o.frame)
            val_code, _ = self.visit(case.val, Access(o.frame, o.sym, is_left=False))
            cmp_code = (
                read_code
                + val_code
                + self.emit.emit_re_op("==", IntType(), o.frame)
            )
            self.emit.print_out(cmp_code)
            self.emit.print_out(self.emit.emit_if_true(case_lbl, o.frame))
        self.emit.print_out(self.emit.emit_goto(default_lbl, o.frame))
        cur_o = o
        for case, case_lbl in zip(node.cases, case_labels):
            self.emit.print_out(self.emit.emit_label(case_lbl, o.frame))
            cur_o = reduce(lambda acc, stmt: self.visit(stmt, acc), case.body, cur_o)
        if node.default_stmt is not None:
            self.emit.print_out(self.emit.emit_label(default_lbl, o.frame))
            cur_o = reduce(lambda acc, stmt: self.visit(stmt, acc), node.default_stmt, cur_o)
        self.emit.print_out(self.emit.emit_label(exit_lbl, o.frame))
        o.frame.brk_label.pop()
        self.emit.print_out(self.emit.emit_label(end_lbl, o.frame))
        o.frame.exit_scope()
        return o

    def visitCase(self, node: Case, o: SubBody = None):
        return None






    # =========================================================================
    # CỤM 5: CẤU TRÚC DỮ LIỆU PHỨC HỢP (MẢNG, STRUCT, CON TRỎ)
    # =========================================================================

    def visitArrayLiteral(self, node: ArrayLiteral, o: Access = None):
        frame = o.frame
        n = len(node.elements)
        c_size = self.emit.emit_push_iconst(n, frame)
        elem_steps = []
        for i, el in enumerate(node.elements):
            c_dup = self.emit.emit_dup(frame)
            c_idx = self.emit.emit_push_iconst(i, frame)
            e_code, e_type = self.visit(el, o)
            e_code += self.emit_copy_value(e_type, frame)
            frame.pop()
            frame.pop()
            frame.pop()
            elem_steps.append((c_dup, c_idx, e_code, e_type))
        has_float = any(isinstance(t, FloatType) for _, _, _, t in elem_steps)
        non_nil_type = next((t for _, _, _, t in elem_steps if not isinstance(t, NilType)), elem_steps[0][3])
        elem_type = FloatType() if has_float else non_nil_type
        code = c_size + self.emit.emit_new_array(elem_type, frame)
        for c_dup, c_idx, e_code, e_type in elem_steps:
            if isinstance(elem_type, FloatType) and isinstance(e_type, IntType):
                e_code += self.emit.emit_i2f(frame)
            frame.push()
            frame.push()
            frame.push()
            code += c_dup + c_idx + e_code + self.emit.emit_array_store(elem_type, frame)
        return code, ArrayType(elem_type, n)

    def visitArrayCell(self, node: ArrayCell, o: Access = None):
        arr_code, arr_type = self.visit(node.arr, o)
        idx_code, _ = self.visit(node.idx, o)
        elem_type = arr_type.element_type
        aload_code = self.emit.emit_array_load(elem_type, o.frame)
        return arr_code + idx_code + aload_code, elem_type

    def visitStructDecl(self, node: StructDecl, o: Any = None):
        struct_name = node.name.name
        struct_emit = Emitter(f"{struct_name}.j")
        struct_emit.print_out(struct_emit.emit_prolog(struct_name))
        for fname, ftype in self.struct_fields[struct_name].items():
            struct_emit.print_out(struct_emit.emit_attribute(fname, ftype, is_static=False))
        frame = Frame("<init>", VoidType())
        frame.enter_scope(True)
        struct_emit.print_out(
            struct_emit.emit_method("<init>", FunctionType([], VoidType()), is_static=False)
        )
        start_lbl = frame.get_start_label()
        end_lbl = frame.get_end_label()
        struct_emit.print_out(struct_emit.emit_label(start_lbl, frame))
        this_idx = frame.get_new_index()
        struct_emit.print_out(
            struct_emit.emit_var(this_idx, "this", StructType(struct_name), start_lbl, end_lbl)
        )
        struct_emit.print_out(
            struct_emit.emit_read_var("this", StructType(struct_name), this_idx, frame)
        )
        struct_emit.print_out(struct_emit.emit_invoke_special(frame))
        struct_emit.print_out(struct_emit.emit_return(VoidType(), frame))
        struct_emit.print_out(struct_emit.emit_label(end_lbl, frame))
        frame.exit_scope()
        struct_emit.print_out(struct_emit.emit_end_method(frame))
        struct_emit.emit_epilog()

    def visitStructInit(self, node: StructInit, o: Access = None):
        frame = o.frame
        struct_name = self.resolve_type(NamedType(node.name)).struct_name
        code = self.emit.emit_new_instance(struct_name, frame)
        for init in node.initializers:
            field_name = init.name.name
            field_type = self.struct_fields[struct_name][field_name]
            dup_code = self.emit.emit_dup(frame)
            val_code, val_type = self.visit(init.expr, o)
            if isinstance(field_type, FloatType) and isinstance(val_type, IntType):
                val_code += self.emit.emit_i2f(frame)
            val_code += self.emit_copy_value(field_type, frame)
            code += (
                dup_code
                + val_code
                + self.emit.emit_put_field(f"{struct_name}/{field_name}", field_type, frame)
            )
        return code, StructType(struct_name)

    def visitFieldInit(self, node: FieldInit, o: Access = None):
        return None

    def visitFieldAccess(self, node: FieldAccess, o: Access = None):
        obj_code, obj_type = self.visit(node.obj, o)
        struct_name = obj_type.struct_name
        field_name = node.field.name
        field_type = self.struct_fields[struct_name][field_name]
        get_code = self.emit.emit_get_field(f"{struct_name}/{field_name}", field_type, o.frame)
        return obj_code + get_code, field_type


    def emit_copy_value(self, typ, frame) -> str:
        if not isinstance(typ, (StructType, ArrayType)):
            return ""

        frame.enter_scope(False)
        src_idx = frame.get_new_index()
        code = self.emit.emit_write_var("_copy_src", typ, src_idx, frame)

        if isinstance(typ, StructType):
            struct_name = typ.struct_name
            code += self.emit.emit_new_instance(struct_name, frame)
            for fname, ftype in self.struct_fields[struct_name].items():
                code += (
                    self.emit.emit_dup(frame)
                    + self.emit.emit_read_var("_copy_src", typ, src_idx, frame)
                    + self.emit.emit_get_field(f"{struct_name}/{fname}", ftype, frame)
                    + self.emit_copy_value(ftype, frame)
                    + self.emit.emit_put_field(f"{struct_name}/{fname}", ftype, frame)
                )
        else:
            elem_type = typ.element_type
            code += (
                self.emit.emit_push_iconst(typ.size, frame)
                + self.emit.emit_new_array(elem_type, frame)
            )
            for i in range(typ.size):
                code += (
                    self.emit.emit_dup(frame)
                    + self.emit.emit_push_iconst(i, frame)
                    + self.emit.emit_read_var("_copy_src", typ, src_idx, frame)
                    + self.emit.emit_push_iconst(i, frame)
                    + self.emit.emit_array_load(elem_type, frame)
                    + self.emit_copy_value(elem_type, frame)
                    + self.emit.emit_array_store(elem_type, frame)
                )

        frame.exit_scope()
        return code





    # =========================================================================
    # CỤM 6: CÁC NODE KIỂU DỮ LIỆU (TYPES)
    # =========================================================================

    def visitIntType(self, node: IntType, o: Any = None):
        return None

    def visitFloatType(self, node: FloatType, o: Any = None):
        return None

    def visitBoolType(self, node: BoolType, o: Any = None):
        return None

    def visitStringType(self, node: StringType, o: Any = None):
        return None

    def visitVoidType(self, node: VoidType, o: Any = None):
        return None

    def visitNilType(self, node: NilType, o: Any = None):
        return None

    def visitArrayType(self, node: ArrayType, o: Any = None):
        return None

    def visitNamedType(self, node: NamedType, o: Any = None):
        return None

    def visitBoxType(self, node: BoxType, o: Any = None):
        return None