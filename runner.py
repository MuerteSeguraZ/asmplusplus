#!/usr/bin/env python3
import sys
import os
from lexer import lexer
from parser import parse
from interpreter import Interpreter

def main():
    if len(sys.argv) < 2:
        print("Usage: asmplusplus <filename>.asmpp")
        sys.exit(1)

    filename = sys.argv[1]

    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found.")
        sys.exit(1)

    with open(filename, "r", encoding="utf-8") as f:
        code = f.read()

    print(f"Running AssemblyPlusPlus program: {filename}\n")

    # Lex + parse + run
    try:
        tokens = lexer(code)
        program = parse(tokens)
        interpreter = Interpreter(program)
        interpreter.run()

        print("\n--- Final State ---")
        print("Registers:")
        for reg, val in interpreter.registers.items():
            print(f"{reg}: {val['value']}")
        print("Flags:", interpreter.flags)

    except Exception as e:
        print(f"\n[Error] {type(e).__name__}: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
