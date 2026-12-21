class StaticError(Exception):
    pass

class TypeMismatchInStatement(StaticError):
    def __init__(self, stmt):
        self.stmt = stmt
    def __str__(self):
        return f"TypeMismatchInStatement({self.stmt})"

class TypeMismatchInExpression(StaticError):
    def __init__(self, expr):
        self.expr = expr
    def __str__(self):
        return f"TypeMismatchInExpression({self.expr})"

class CannotAssignToConstant(StaticError):
    def __init__(self, expr):
        self.expr = expr
    def __str__(self):
        return f"CannotAssignToConstant({self.expr})"

class Undeclared(StaticError):
    def __init__(self, kind: str, name: str):
        self.kind = kind
        self.name = name
    def __str__(self):
        return f"Undeclared({self.kind},{self.name})"

class Redeclared(StaticError):
    def __init__(self, kind: str, name: str):
        self.kind = kind
        self.name = name
    def __str__(self):
        return f"Redeclared({self.kind},{self.name})"

class UseAfterMoveOrUninitialized(StaticError):
    def __init__(self, name: str):
        self.name = name
    def __str__(self):
        return f"UseAfterMoveOrUninitialized({self.name})"

class NoEntryPoint(StaticError):
    def __str__(self):
        return "NoEntryPoint()"

class TypeResolutionError(StaticError):
    def __init__(self, decl):
        self.decl = decl
    def __str__(self):
        return f"TypeResolutionError({self.decl})"

class InvalidControlFlow(StaticError):
    def __init__(self, stmt):
        self.stmt = stmt
    def __str__(self):
        return f"InvalidControlFlow({self.stmt})"

class StructInitializationError(StaticError):
    def __init__(self, name: str):
        self.name = name
    def __str__(self):
        return f"StructInitializationError({self.name})"

class GlobalInitializationError(StaticError):
    def __init__(self, name: str):
        self.name = name
    def __str__(self):
        return f"GlobalInitializationError({self.name})"
