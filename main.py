from interpreter import Interpreter
from parser import parse
from lexer import lexer

code = """
MOV F0:float, 3.14
JFP skip
MOV R0:int32, 0   ; This will be skipped
skip:
MOV R0:int32, 1
HLT
"""

instructions = parse(lexer(code))
interp = Interpreter(instructions)
interp.run()

print("--- Final State ---")
print("Registers:")
for reg, val in interp.registers.items():
    print(f"{reg}: {val['value']}")
print("Flags:", interp.flags)
