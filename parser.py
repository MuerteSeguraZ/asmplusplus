from ast_nodes import *

def parse(tokens):
    tokens = list(tokens)
    i = 0
    instructions = []

    while i < len(tokens):
        kind, value = tokens[i]

        # -----------------
        # Instructions
        # -----------------
        if kind == "INSTR":
            instr = value.upper()

            # Unary
            if instr in ["INC","DEC","NOT","PUSH","POP"]:
                operand_kind, operand_val = tokens[i+1]
                indirect = operand_kind == "INDIRECT"
                instructions.append(UnaryOp(instr, operand_val, indirect))
                i += 2

            # Float operations
            elif instr in ["DIVF","ADDF","SUBF","MULF"]:
                dest_val = tokens[i+1][1]
                src_val = tokens[i+3][1]
                instructions.append(FloatOp(instr, dest_val, src_val))
                i += 4

            # Vector operations
            elif instr in ["VADD","VSUB","VMUL","VDOT"]:
                dest_val = tokens[i+1][1]
                src1_val = tokens[i+3][1]
                src2_val = tokens[i+5][1]
                instructions.append(VectorOp(instr, dest_val, src1_val, src2_val))
                i += 6

            # Conditional move
            elif instr == "CMOV":
                dest_val = tokens[i+1][1]
                src_val = tokens[i+3][1]
                condition_val = tokens[i+5][1]
                instructions.append(ConditionalMoveOp(dest_val, src_val, condition_val))
                i += 6

            # Memory operations
            elif instr in ["ALLOC", "STORE", "LOAD", "FREE", "COPY", "SET"]:
              args = []
              j = i + 1
              while j < len(tokens) and tokens[j][0] != "NEWLINE":
                  if tokens[j][0] != "COMMA":  # skip commas
                      args.append(tokens[j][1])
                  j += 1

              if instr == "ALLOC":
                  segment = args[0]
                  instructions.append(MemoryOp(instr, segment, args[1:]))
              elif instr == "STORE":
                  # STORE INT 10, R0  -> args=['INT', '10', 'R0']
                  if args[0] in ["INT", "FLOAT", "VECTOR"]:
                      args = args[1:]  # strip type
                  # normalize to [address, value]
                  instructions.append(MemoryOp(instr, "HEAP", [args[0], args[1]]))
              elif instr == "LOAD":
                  # LOAD R4, INT 10 -> args=['R4', 'INT', '10']
                  if args[1] in ["INT", "FLOAT", "VECTOR"]:
                      args = [args[2], args[0]]  # swap to [address, dest]
                  instructions.append(MemoryOp(instr, "HEAP", args))
              else:
                  instructions.append(MemoryOp(instr, None, args))
              i = j

            # Binary operations (excluding memory)
            elif instr in ["MOV","ADD","SUB","MUL","DIV","AND","OR","XOR","SHL","SHR","ROL","ROR","CMP","TEST"]:
                dest_kind, dest_val = tokens[i+1]
                src_kind, src_val = tokens[i+3]  # skip comma
                dest_indirect = dest_kind == "INDIRECT"
                src_indirect = src_kind == "INDIRECT"
                instructions.append(BinaryOp(instr, dest_val, src_val, dest_indirect, src_indirect))
                i += 4

            # I/O
            elif instr in ["IN","OUT"]:
                port_token = tokens[i+1]
                port_val = int(port_token[1]) if port_token[0] == "NUMBER" else port_token[1]
                # get register
                if tokens[i+2][0] == "COMMA":
                    reg_val = tokens[i+3][1]
                    i += 4
                else:
                    reg_val = tokens[i+2][1]
                    i += 3
                instructions.append(IOOp(instr, port_val, reg_val))

            # Jumps
            elif instr in ["JMP","JE","JNE","JNZ","JG","JL","JGE","JLE","CALL","JFP"]:
                label_val = tokens[i+1][1]
                instructions.append(JumpOp(instr, label_val))
                i += 2
            elif instr == "RET":
                instructions.append(JumpOp("RET"))
                i += 1

            # Single instructions
            elif instr == "NOP":
                instructions.append(Nop())
                i += 1
            elif instr == "HLT":
                instructions.append(Hlt())
                i += 1
            # Interrupts
            elif instr == "INT":
                number = int(tokens[i+1][1])
                instructions.append(Interrupt("INT", number))
                i += 2
            elif instr == "IRET":
                instructions.append(Interrupt("IRET"))
                i += 1

            else:
                raise ValueError(f"Unknown instruction: {instr}")

        elif kind == "LABEL_DEF":
            instructions.append(Label(value[:-1]))  # strip trailing ':'
            i += 1
        else:
            i += 1

    return Program(instructions)
