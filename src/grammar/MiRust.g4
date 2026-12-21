grammar MiRust;

@lexer::header {
from utils.lexerror import ErrorToken, UncloseString, IllegalEscape, UnClosedComment
}

// ====================
// Parser Rules
// ====================


// 1. Program Structure & Global Declarations

program
    : globalDecl+ EOF
    ;

globalDecl
    : typeAliasDecl     # GlobalDeclTypeAlias
    | structDecl        # GlobalDeclStruct
    | globalVarDecl     # GlobalDeclGlobalVar
    | funcDecl          # GlobalDeclFunc
    ;

typeAliasDecl
    : TYPE ID ASSIGN mirustType SEMI
    ;

structDecl
    : STRUCT ID LBRACE fieldDecl (COMMA fieldDecl)* RBRACE
    ;

fieldDecl
    : ID COLON mirustType
    ;

globalVarDecl
    : LET optionalMut ID COLON mirustType (ASSIGN expr)? SEMI
    ;

funcDecl
    : FN ID parenList optionalReturnType block
    ;

parenList
    : LPAREN (param (COMMA param)*)? RPAREN
    ;

param
    : ID COLON mirustType
    ;

optionalReturnType
    : R_ARROW VOID
    | R_ARROW mirustType
    |
    ;


// 2. Type System

mirustType
    : primitiveType     # MirustTypePrimitive
    | arrayType         # MirustTypeArray
    | boxType           # MirustTypeBox
    | ID                # MirustTypeId
    ;

primitiveType
    : I32       # PrimitiveTypeI32
    | F32       # PrimitiveTypeF32
    | BOOL      # PrimitiveTypeBOOL
    | STRING    # PrimitiveTypeSTRING
    | VOID      # PrimitiveTypeVOID
    ;

arrayType
    : LBRACKET mirustType SEMI INT_LIT RBRACKET
    ;

boxType
    : BOX LT mirustType GT
    ;


// 3. Statements & Control Flow

block
    : LBRACE statement* RBRACE
    ;

statement
    : varDeclStmt       # StatementVarDecl
    | block             # StatementBlock
    | ifStmt            # StatementIf
    | whileStmt         # StatementWhile
    | forStmt           # StatementFor
    | switchStmt        # StatementSwitch
    | breakStmt         # StatementBreak
    | continueStmt      # StatementContinue
    | returnStmt        # StatementReturn
    | exprStmt          # StatementExpr
    ;

varDeclStmt
    : LET optionalMut ID COLON mirustType ASSIGN expr SEMI  # VarDeclStmtExInit
    | LET optionalMut ID COLON mirustType SEMI              # VarDeclStmtExUninit
    | LET optionalMut ID ASSIGN expr SEMI                   # VarDeclStmtImInit
    ;

optionalMut
    : MUT?
    ;

exprStmt
    : expr SEMI
    ;

ifStmt
    : IF parenExpr statement (ELSE statement)?
    ;

whileStmt
    : WHILE parenExpr statement
    ;

forStmt
    : FOR LPAREN ID IN expr RANGE expr RPAREN statement
    ;

switchStmt
    : SWITCH parenExpr LBRACE caseClause* optionalDefaultCase RBRACE
    ;

caseClause
    : CASE expr COLON statement*
    ;

optionalDefaultCase
    : defaultClause?
    ;

defaultClause
    : DEFAULT COLON statement*
    ;

breakStmt
    : BREAK SEMI
    ;

continueStmt
    : CONTINUE SEMI
    ;

returnStmt
    : RETURN expr? SEMI
    ;

parenExpr
    : LPAREN expr RPAREN
    ;


// 4. Expression Precedence

expr
    : lvalue ASSIGN expr
    | logicalOrExpr
    ;

lvalue
    : ID                                    # LvalueID
    | postfixExpr LBRACKET expr RBRACKET    # LvalueArrayCell
    | postfixExpr DOT ID                    # LvalueFieldAccess
    | derefLvalue                           # LvalueDerefLvalue
    ;

derefLvalue
    : STAR derefLvalue
    | STAR postfixExpr
    ;

logicalOrExpr
    : logicalOrExpr OR logicalAndExpr
    | logicalAndExpr
    ;

logicalAndExpr
    : logicalAndExpr AND equalityExpr
    | equalityExpr
    ;

equalityExpr
    : relationalExpr equalityCompareOP relationalExpr
    | relationalExpr
    ;

equalityCompareOP
    : EE
    | NE
    ;

relationalExpr
    : additiveExpr relationalCompareOP additiveExpr
    | additiveExpr
    ;

relationalCompareOP
    : LT    # RelationalCompareOpLT
    | LE    # RelationalCompareOpLE
    | GT    # RelationalCompareOpGT
    | GE    # RelationalCompareOpGE
    ;

additiveExpr
    : additiveExpr additiveOP multiplicativeExpr
    | multiplicativeExpr
    ;

additiveOP
    : PLUS
    | MINUS
    ;

multiplicativeExpr
    : multiplicativeExpr multiplicativeOP unaryExpr
    | unaryExpr
    ;

multiplicativeOP
    : STAR  # MultiplicativeOpSTAR
    | DIV   # MultiplicativeOpDIV
    | MOD   # MultiplicativeOpMOD
    ;

unaryExpr
    : unaryOP unaryExpr
    | postfixExpr
    ;

unaryOP
    : MINUS     # UnaryOpMINUS
    | NOT       # UnaryOpNOT
    | STAR      # UnaryOpSTAR
    ;

postfixExpr
    : postfixExpr LBRACKET expr RBRACKET    # PostfixExprArrayCell
    | postfixExpr DOT ID                    # PostfixExprFieldAccess
    | primaryExpr                           # PostfixExprPrimary
    ;

primaryExpr
    : INT_LIT                   # PrimaryExprINT_LIT
    | FLOAT_LIT                 # PrimaryExprFLOAT_LIT
    | STRING_LIT                # PrimaryExprSTRING_LIT
    | TRUE                      # PrimaryExprTRUE
    | FALSE                     # PrimaryExprFALSE
    | NIL                       # PrimaryExprNIL
    | ID LPAREN args RPAREN     # PrimaryExprArgs
    | ID                        # PrimaryExprID
    | structLiteral             # PrimaryExprStructLiteral
    | arrayLiteral              # PrimaryExprArrayLiteral
    | LPAREN expr RPAREN        # PrimaryExprExpr
    ;


// 5. Expression Arguments & Composite Literals

args
    : (expr (COMMA expr)*)?
    ;

structLiteral
    : ID LBRACE fieldInit (COMMA fieldInit)* RBRACE
    ;

fieldInit
    : ID COLON expr
    ;

arrayLiteral
    : LBRACKET expr (COMMA expr)* RBRACKET
    ;


// ====================
// Lexer Rules
// ====================

// Keywords
LET         : 'let';
MUT         : 'mut';
TYPE        : 'type';
STRUCT      : 'struct';
FN          : 'fn';
VOID        : 'void';
I32         : 'i32';
F32         : 'f32';
BOOL        : 'bool';
STRING      : 'string';
BOX         : 'Box';
TRUE        : 'true';
FALSE       : 'false';
IF          : 'if';
ELSE        : 'else';
SWITCH      : 'switch';
CASE        : 'case';
DEFAULT     : 'default';
WHILE       : 'while';
FOR         : 'for';
IN          : 'in';
BREAK       : 'break';
CONTINUE    : 'continue';
RETURN      : 'return';
NIL         : 'nil';


// Operators
PLUS        : '+';
MINUS       : '-';
STAR        : '*';
DIV         : '/';
MOD         : '%';
EE          : '==';
NE          : '!=';
LT          : '<';
LE          : '<=';
GT          : '>';
GE          : '>=';
AND         : '&&';
OR          : '||';
NOT         : '!';
ASSIGN      : '=';
R_ARROW     : '->';
RANGE       : '..';


// Punctuators & Delimiters
LPAREN      : '(';
RPAREN      : ')';
LBRACE      : '{';
RBRACE      : '}';
LBRACKET    : '[';
RBRACKET    : ']';
SEMI        : ';';
COMMA       : ',';
DOT         : '.';
COLON       : ':';


// Identifier
ID          : [a-zA-Z_][a-zA-Z0-9_]*;


// Literals
fragment Digit     : [0-9];
fragment Exponent   : [eE][+-]?Digit+;

INT_LIT     : Digit+;
FLOAT_LIT   : Digit+('.'Digit+Exponent?|Exponent);
STRING_LIT  : '"' ( ~["\\\r\n\t] | '\\' [nt\\"] )* '"' {
    self.text = self.text[1:-1]
};


ILLEGAL_ESCAPE: '"' ( ~["\\\r\n\t] | '\\' [nt\\"] )* '\\' ~[nt\\"\r\n\t] {
    content = self.text[1:]
    raise IllegalEscape(content, self.line)
};


UNCLOSE_STRING: '"' ( ~["\\\r\n\t] | '\\' [nt\\"] )* '\\'? ( '\r\n' | [\r\n\t] | EOF ) {
    content = self.text[1:]
    while len(content) > 0 and content[-1] in '\r\n\t':
        content = content[:-1]
    raise UncloseString(content, self.line)
};


// Comments & WhiteSpace
LINE_COM    : '//'~[\r\n]* -> skip;
BLOCK_COM   : '/*' .*? '*/' -> skip;
UNCLOSED_COMMENT: '/*' ( ~[*] | '*'+ ~[*/] )* '*'* EOF {
    raise UnClosedComment(self.line) 
};
WS          : [ \t\r\n]+ -> skip;


// Errors
ERROR_TOKEN : . {
    raise ErrorToken(self.text, self.line) 
};