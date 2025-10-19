import re

INSTRUCTIONS = [
    "MOV","ADD","SUB","MUL","DIV","AND","OR","XOR","NOT","SHL","SHR","ROL","ROR",
    "CMP","TEST","LOAD","STORE","INC","DEC","PUSH","POP","NOP","HLT",
    "DIVF","ADDF","SUBF","MULF",
    "VADD","VSUB","VMUL","VDOT",
    "CMOV","ALLOC","FREE","COPY","SET",
    "IN","OUT","JMP","JE","JNE","JNZ","JG","JL","JGE","JLE","JFP","CALL","RET","INT","IRET"
]

TOKEN_SPEC = [
    ("NUMBER", r"\d+(\.\d+)?"),
    ("REGISTER", r"[RFSV]\d(:\w+)?"),       # R0:int32, F0:float, V0, S0
    ("INDIRECT", r"\[[RFSV]\d(:\w+)?\]"),   # [R0:int32], [F0:float]
    ("INSTR", r"\b(?:{})\b".format("|".join(INSTRUCTIONS))),
    ("LABEL_DEF", r"[A-Za-z_][A-Za-z0-9_]*:"),
    ("LABEL", r"[A-Za-z_][A-Za-z0-9_]*"),
    ("SEGMENT", r"(DATA|CODE|STACK|HEAP)"),
    ("COMMA", r","),
    ("NEWLINE", r"\n"),
    ("SKIP", r"[ \t]+"),
    ("COMMENT", r"[;/].*"),
]

token_regex = re.compile("|".join(f"(?P<{name}>{regex})" for name, regex in TOKEN_SPEC), re.IGNORECASE)

def lexer(code):
    for match in token_regex.finditer(code):
        kind = match.lastgroup
        value = match.group()
        if kind in ("SKIP", "COMMENT"):
            continue
        if kind == "INSTR":
            value = value.upper()
        yield kind, value
