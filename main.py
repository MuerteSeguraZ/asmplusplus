from interpreter import Interpreter
from parser import parse
from lexer import lexer

code = """
MOV R0:int32, 10
MOV R1:int32, 20
ADD R0:int32, R1:int32

MOV F0:float, 3.14
MOV F1:float, 2.0
ADDF F0:float, F1:float

MOV V0, 1
MOV V1, 2
MOV V2, 3
VADD V3, V0, V1

MOV S0, 100
PUSH S0
POP S1

MOV R2:int32, 5
CMOV R3:int32, R2:int32, R2>0

ALLOC HEAP, 64, 0, 0
STORE INT[10], R0:int32
LOAD R4:int32, INT[10]

MOV R5:int32, 123
OUT 16, R5
MOV R6:int32, 0
IN 16, R6

INT 0
HLT
"""

# Run program
instructions = parse(lexer(code))
interp = Interpreter(instructions)
interp.run()

# Print final state
print("--- Final State ---")
print("Flags:", interp.flags)
print("Memory:", getattr(interp, "memory", {}))
print("Ports:", getattr(interp, "ports", {}))
print("Stack:", getattr(interp, "stack", []))
