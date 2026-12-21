import sys
import os
from antlr4 import *

# Add grammar path to sys.path so we can import grammar classes cleanly
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "grammar", "gen"))

from MiRustVisitor import MiRustVisitor
from MiRustParser import MiRustParser
from utils.AST import *

class ASTGenerator(MiRustVisitor):

    def visitProgram(self, ctx: MiRustParser.ProgramContext):
        return Program([self.visit(decl) for decl in ctx.globalDecl()])


    def visitGlobalDeclTypeAlias(self, ctx:MiRustParser.GlobalDeclTypeAliasContext):
        return self.visit(ctx.typeAliasDecl())


    def visitGlobalDeclStruct(self, ctx:MiRustParser.GlobalDeclStructContext):
        return self.visit(ctx.structDecl())


    def visitGlobalDeclGlobalVar(self, ctx:MiRustParser.GlobalDeclGlobalVarContext):
        return self.visit(ctx.globalVarDecl())


    def visitGlobalDeclFunc(self, ctx:MiRustParser.GlobalDeclFuncContext):
        return self.visit(ctx.funcDecl())


    def visitTypeAliasDecl(self, ctx:MiRustParser.TypeAliasDeclContext):
        return TypeAliasDecl(Id(ctx.ID().getText()),
                             self.visit(ctx.mirustType()))


    def visitStructDecl(self, ctx:MiRustParser.StructDeclContext):
        return StructDecl(Id(ctx.ID().getText()),
                          [self.visit(decl) for decl in ctx.fieldDecl()])


    def visitFieldDecl(self, ctx:MiRustParser.FieldDeclContext):
        return VarDecl(Id(ctx.ID().getText()),
                       self.visit(ctx.mirustType()),
                       None,
                       False)


    def visitGlobalVarDecl(self, ctx:MiRustParser.GlobalVarDeclContext):
        init_expr = self.visit(ctx.expr()) if ctx.expr() else None
        return VarDecl(Id(ctx.ID().getText()),
                       self.visit(ctx.mirustType()),
                       init_expr,
                       self.visit(ctx.optionalMut()))


    def visitFuncDecl(self, ctx:MiRustParser.FuncDeclContext):
        return FuncDecl(Id(ctx.ID().getText()),
                        self.visit(ctx.parenList()),
                        self.visit(ctx.optionalReturnType()),
                        self.visit(ctx.block()))


    def visitParenList(self, ctx:MiRustParser.ParenListContext):
        return [self.visit(par) for par in ctx.param()]


    def visitParam(self, ctx:MiRustParser.ParamContext):
        return VarDecl(Id(ctx.ID().getText()),
                       self.visit(ctx.mirustType()),
                       None,
                       False)


    def visitOptionalReturnType(self, ctx:MiRustParser.OptionalReturnTypeContext):
        if ctx.mirustType():
            return self.visit(ctx.mirustType())
        else:
            return VoidType()


    def visitMirustTypePrimitive(self, ctx:MiRustParser.MirustTypePrimitiveContext):
        return self.visit(ctx.primitiveType())


    def visitMirustTypeArray(self, ctx:MiRustParser.MirustTypeArrayContext):
        return self.visit(ctx.arrayType())


    def visitMirustTypeBox(self, ctx:MiRustParser.MirustTypeBoxContext):
        return self.visit(ctx.boxType())


    def visitMirustTypeId(self, ctx:MiRustParser.MirustTypeIdContext):
        return NamedType(Id(ctx.ID().getText()))


    def visitPrimitiveTypeI32(self, ctx:MiRustParser.PrimitiveTypeI32Context):
        return IntType()


    def visitPrimitiveTypeF32(self, ctx:MiRustParser.PrimitiveTypeF32Context):
        return FloatType()


    def visitPrimitiveTypeBOOL(self, ctx:MiRustParser.PrimitiveTypeBOOLContext):
        return BoolType()


    def visitPrimitiveTypeSTRING(self, ctx:MiRustParser.PrimitiveTypeSTRINGContext):
        return StringType()


    def visitPrimitiveTypeVOID(self, ctx: MiRustParser.PrimitiveTypeVOIDContext):
        return VoidType()
    

    def visitArrayType(self, ctx:MiRustParser.ArrayTypeContext):
        return ArrayType(self.visit(ctx.mirustType()), int(ctx.INT_LIT().getText()))


    def visitBoxType(self, ctx:MiRustParser.BoxTypeContext):
        return BoxType(self.visit(ctx.mirustType()))


    def visitBlock(self, ctx:MiRustParser.BlockContext):
        return Block([self.visit(stmt) for stmt in ctx.statement()])


    def visitStatementVarDecl(self, ctx:MiRustParser.StatementVarDeclContext):
        return self.visit(ctx.varDeclStmt())


    def visitStatementBlock(self, ctx:MiRustParser.StatementBlockContext):
        return self.visit(ctx.block())


    def visitStatementIf(self, ctx:MiRustParser.StatementIfContext):
        return self.visit(ctx.ifStmt())


    def visitStatementWhile(self, ctx:MiRustParser.StatementWhileContext):
        return self.visit(ctx.whileStmt())


    def visitStatementFor(self, ctx:MiRustParser.StatementForContext):
        return self.visit(ctx.forStmt())


    def visitStatementSwitch(self, ctx:MiRustParser.StatementSwitchContext):
        return self.visit(ctx.switchStmt())


    def visitStatementBreak(self, ctx:MiRustParser.StatementBreakContext):
        return self.visit(ctx.breakStmt())


    def visitStatementContinue(self, ctx:MiRustParser.StatementContinueContext):
        return self.visit(ctx.continueStmt())


    def visitStatementReturn(self, ctx:MiRustParser.StatementReturnContext):
        return self.visit(ctx.returnStmt())


    def visitStatementExpr(self, ctx:MiRustParser.StatementExprContext):
        return self.visit(ctx.exprStmt())


    def visitVarDeclStmtExInit(self, ctx:MiRustParser.VarDeclStmtExInitContext):
        return VarDecl(Id(ctx.ID().getText()),
                       self.visit(ctx.mirustType()),
                       self.visit(ctx.expr()),
                       self.visit(ctx.optionalMut()))


    def visitVarDeclStmtExUninit(self, ctx:MiRustParser.VarDeclStmtExUninitContext):
        return VarDecl(Id(ctx.ID().getText()),
                       self.visit(ctx.mirustType()),
                       None,
                       self.visit(ctx.optionalMut()))


    def visitVarDeclStmtImInit(self, ctx:MiRustParser.VarDeclStmtImInitContext):
        return VarDecl(Id(ctx.ID().getText()),
                       None,
                       self.visit(ctx.expr()),
                       self.visit(ctx.optionalMut()))


    def visitOptionalMut(self, ctx:MiRustParser.OptionalMutContext):
        return True if ctx.MUT() else False


    def visitExprStmt(self, ctx:MiRustParser.ExprStmtContext):
        return ExprStmt(self.visit(ctx.expr()))


    def visitIfStmt(self, ctx:MiRustParser.IfStmtContext):
        cond = self.visit(ctx.parenExpr())
        then_stmt = self.visit(ctx.statement(0))
        else_stmt = self.visit(ctx.statement(1)) if ctx.ELSE() else None
        return If(cond, then_stmt, else_stmt)


    def visitWhileStmt(self, ctx:MiRustParser.WhileStmtContext):
        return While(self.visit(ctx.parenExpr()),
                     self.visit(ctx.statement()))


    def visitForStmt(self, ctx:MiRustParser.ForStmtContext):
        return For(Id(ctx.ID().getText()),
                   self.visit(ctx.expr(0)),
                   self.visit(ctx.expr(1)),
                   self.visit(ctx.statement()))


    def visitSwitchStmt(self, ctx:MiRustParser.SwitchStmtContext):
        return Switch(self.visit(ctx.parenExpr()),
                      [self.visit(clause) for clause in ctx.caseClause()],
                      self.visit(ctx.optionalDefaultCase()))


    def visitCaseClause(self, ctx:MiRustParser.CaseClauseContext):
        return Case(self.visit(ctx.expr()),
                    [self.visit(stmt) for stmt in ctx.statement()])


    def visitOptionalDefaultCase(self, ctx:MiRustParser.OptionalDefaultCaseContext):
        if ctx.defaultClause():
            return self.visit(ctx.defaultClause())
        else:
            return None


    def visitDefaultClause(self, ctx:MiRustParser.DefaultClauseContext):
        return [self.visit(clause) for clause in ctx.statement()]


    def visitBreakStmt(self, ctx:MiRustParser.BreakStmtContext):
        return Break()


    def visitContinueStmt(self, ctx:MiRustParser.ContinueStmtContext):
        return Continue()


    def visitReturnStmt(self, ctx:MiRustParser.ReturnStmtContext):
        return Return(self.visit(ctx.expr()) if ctx.expr() else None)


    def visitParenExpr(self, ctx:MiRustParser.ParenExprContext):
        return self.visit(ctx.expr())


    def visitExpr(self, ctx:MiRustParser.ExprContext):
        if ctx.expr():
            return Assign(self.visit(ctx.lvalue()), self.visit(ctx.expr()))
        else:
            return self.visit(ctx.logicalOrExpr())


    def visitLvalueID(self, ctx:MiRustParser.LvalueIDContext):
        return Id(ctx.ID().getText())


    def visitLvalueArrayCell(self, ctx:MiRustParser.LvalueArrayCellContext):
        return ArrayCell(self.visit(ctx.postfixExpr()), self.visit(ctx.expr()))


    def visitLvalueFieldAccess(self, ctx:MiRustParser.LvalueFieldAccessContext):
        return FieldAccess(self.visit(ctx.postfixExpr()), Id(ctx.ID().getText()))


    def visitLvalueDerefLvalue(self, ctx:MiRustParser.LvalueDerefLvalueContext):
        return self.visit(ctx.derefLvalue())


    def visitDerefLvalue(self, ctx:MiRustParser.DerefLvalueContext):
        if ctx.derefLvalue():
            return UnaryOp('*', self.visit(ctx.derefLvalue()))
        else:
            return UnaryOp('*', self.visit(ctx.postfixExpr()))


    def visitLogicalOrExpr(self, ctx:MiRustParser.LogicalOrExprContext):
        if ctx.logicalOrExpr():
            return BinaryOp("||",
                            self.visit(ctx.logicalOrExpr()),
                            self.visit(ctx.logicalAndExpr()))
        else:
            return self.visit(ctx.logicalAndExpr())


    def visitLogicalAndExpr(self, ctx:MiRustParser.LogicalAndExprContext):
        if ctx.logicalAndExpr():
            return BinaryOp("&&",
                            self.visit(ctx.logicalAndExpr()),
                            self.visit(ctx.equalityExpr()))
        else:
            return self.visit(ctx.equalityExpr())


    def visitEqualityExpr(self, ctx:MiRustParser.EqualityExprContext):
        if ctx.equalityCompareOP():
            return BinaryOp(self.visit(ctx.equalityCompareOP()),
                            self.visit(ctx.relationalExpr(0)),
                            self.visit(ctx.relationalExpr(1)))
        else:
            return self.visit(ctx.relationalExpr(0))


    def visitEqualityCompareOP(self, ctx:MiRustParser.EqualityCompareOPContext):
        if ctx.EE():
            return "=="
        else:
            return "!="


    def visitRelationalExpr(self, ctx:MiRustParser.RelationalExprContext):
        if ctx.relationalCompareOP():
            return BinaryOp(self.visit(ctx.relationalCompareOP()),
                            self.visit(ctx.additiveExpr(0)),
                            self.visit(ctx.additiveExpr(1)))
        else:
            return self.visit(ctx.additiveExpr(0))


    def visitRelationalCompareOpLT(self, ctx:MiRustParser.RelationalCompareOpLTContext):
        return '<'


    def visitRelationalCompareOpLE(self, ctx:MiRustParser.RelationalCompareOpLEContext):
        return "<="


    def visitRelationalCompareOpGT(self, ctx:MiRustParser.RelationalCompareOpGTContext):
        return '>'


    def visitRelationalCompareOpGE(self, ctx:MiRustParser.RelationalCompareOpGEContext):
        return ">="


    def visitAdditiveExpr(self, ctx:MiRustParser.AdditiveExprContext):
        if ctx.additiveExpr():
            return BinaryOp(self.visit(ctx.additiveOP()),
                            self.visit(ctx.additiveExpr()),
                            self.visit(ctx.multiplicativeExpr()))
        else:
            return self.visit(ctx.multiplicativeExpr())


    def visitAdditiveOP(self, ctx:MiRustParser.AdditiveOPContext):
        if ctx.PLUS():
            return '+'
        else:
            return '-'


    def visitMultiplicativeExpr(self, ctx:MiRustParser.MultiplicativeExprContext):
        if ctx.multiplicativeExpr():
            return BinaryOp(self.visit(ctx.multiplicativeOP()), 
                            self.visit(ctx.multiplicativeExpr()), 
                            self.visit(ctx.unaryExpr()))
        else:
            return self.visit(ctx.unaryExpr())


    def visitMultiplicativeOpSTAR(self, ctx:MiRustParser.MultiplicativeOpSTARContext):
        return '*'


    def visitMultiplicativeOpDIV(self, ctx:MiRustParser.MultiplicativeOpDIVContext):
        return '/'


    def visitMultiplicativeOpMOD(self, ctx:MiRustParser.MultiplicativeOpMODContext):
        return '%'


    def visitUnaryExpr(self, ctx:MiRustParser.UnaryExprContext):
        if ctx.unaryExpr():
            return UnaryOp(self.visit(ctx.unaryOP()), self.visit(ctx.unaryExpr()))
        else:
            return self.visit(ctx.postfixExpr())


    def visitUnaryOpMINUS(self, ctx:MiRustParser.UnaryOpMINUSContext):
        return '-'


    def visitUnaryOpNOT(self, ctx:MiRustParser.UnaryOpNOTContext):
        return '!'


    def visitUnaryOpSTAR(self, ctx:MiRustParser.UnaryOpSTARContext):
        return '*'
    

    def visitPostfixExprArrayCell(self, ctx:MiRustParser.PostfixExprArrayCellContext):
        return ArrayCell(self.visit(ctx.postfixExpr()), self.visit(ctx.expr()))


    def visitPostfixExprFieldAccess(self, ctx:MiRustParser.PostfixExprFieldAccessContext):
        return FieldAccess(self.visit(ctx.postfixExpr()), Id(ctx.ID().getText()))


    def visitPostfixExprPrimary(self, ctx:MiRustParser.PostfixExprPrimaryContext):
        return self.visit(ctx.primaryExpr())


    def visitPrimaryExprINT_LIT(self, ctx:MiRustParser.PrimaryExprINT_LITContext):
        return IntLiteral(int(ctx.INT_LIT().getText()))


    def visitPrimaryExprFLOAT_LIT(self, ctx:MiRustParser.PrimaryExprFLOAT_LITContext):
        return FloatLiteral(float(ctx.FLOAT_LIT().getText()))


    def visitPrimaryExprSTRING_LIT(self, ctx:MiRustParser.PrimaryExprSTRING_LITContext):
        raw = ctx.STRING_LIT().getText()
        chars = []
        i = 0
        n = len(raw)
        while i < n:
            if raw[i] == '\\' and i + 1 < n:
                nxt = raw[i + 1]
                if nxt == 'n':
                    chars.append('\n')
                elif nxt == 't':
                    chars.append('\t')
                elif nxt == '\\':
                    chars.append('\\')
                elif nxt == '"':
                    chars.append('"')
                i += 2
            else:
                chars.append(raw[i])
                i += 1
        return StringLiteral("".join(chars))


    def visitPrimaryExprTRUE(self, ctx:MiRustParser.PrimaryExprTRUEContext):
        return BoolLiteral(True)


    def visitPrimaryExprFALSE(self, ctx:MiRustParser.PrimaryExprFALSEContext):
        return BoolLiteral(False)


    def visitPrimaryExprNIL(self, ctx:MiRustParser.PrimaryExprNILContext):
        return NilLiteral()


    def visitPrimaryExprArgs(self, ctx:MiRustParser.PrimaryExprArgsContext):
        return CallExpr(Id(ctx.ID().getText()), self.visit(ctx.args()))


    def visitPrimaryExprID(self, ctx:MiRustParser.PrimaryExprIDContext):
        return Id(ctx.ID().getText())


    def visitPrimaryExprStructLiteral(self, ctx:MiRustParser.PrimaryExprStructLiteralContext):
        return self.visit(ctx.structLiteral())


    def visitPrimaryExprArrayLiteral(self, ctx:MiRustParser.PrimaryExprArrayLiteralContext):
        return self.visit(ctx.arrayLiteral())


    def visitPrimaryExprExpr(self, ctx:MiRustParser.PrimaryExprExprContext):
        return self.visit(ctx.expr())


    def visitArgs(self, ctx:MiRustParser.ArgsContext):
        return [self.visit(arg) for arg in ctx.expr()]


    def visitStructLiteral(self, ctx:MiRustParser.StructLiteralContext):
        return StructInit(Id(ctx.ID().getText()),
                          [self.visit(field) for field in ctx.fieldInit()])


    def visitFieldInit(self, ctx:MiRustParser.FieldInitContext):
        return FieldInit(Id(ctx.ID().getText()), self.visit(ctx.expr()))


    def visitArrayLiteral(self, ctx:MiRustParser.ArrayLiteralContext):
        return ArrayLiteral([self.visit(exp) for exp in ctx.expr()])