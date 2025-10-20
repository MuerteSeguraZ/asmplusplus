from ast_nodes import *

class Interpreter:
    def __init__(self, program):
        self.program = program.instructions

        # -----------------
        # Registers
        # -----------------
        self.registers = {f"R{i}":{"value":0,"type":"int32"} for i in range(8)}
        self.registers.update({f"F{i}":{"value":0.0,"type":"float"} for i in range(8)})
        self.registers.update({f"V{i}":{"value":[0,0,0,0],"type":"vector4"} for i in range(4)})
        self.registers.update({f"S{i}":{"value":0,"type":"stack"} for i in range(4)})

        self.flags = {"Z":0,"N":0,"C":0,"O":0}
        self.memory = {"DATA":{}, "CODE":{}, "STACK":{}, "HEAP":{}}
        self.stack = []
        self.labels = {}
        self.pc = 0
        self.running = True
        self.ports = {}
        self.interrupt_stack = []
        self.interrupt_vector = {}

        # preprocess labels
        for idx, instr in enumerate(self.program):
            if isinstance(instr, Label):
                self.labels[instr.name] = idx

    # -----------------
    # Main loop
    # -----------------
    def run(self):
        while self.pc < len(self.program) and self.running:
            instr = self.program[self.pc]
            print(f"PC={self.pc}: {instr}")  # debug print

            if isinstance(instr, UnaryOp):
                self.execute_unary(instr)
            elif isinstance(instr, BinaryOp):
                self.execute_binary(instr)
            elif isinstance(instr, FloatOp):
                self.execute_float(instr)
            elif isinstance(instr, VectorOp):
                self.execute_vector(instr)
            elif isinstance(instr, ConditionalMoveOp):
                self.execute_cmov(instr)
            elif isinstance(instr, MemoryOp):
                self.execute_memory(instr)
            elif isinstance(instr, IOOp):
                self.execute_io(instr)
            elif isinstance(instr, JumpOp):
                self.execute_jump(instr)
            elif isinstance(instr, Interrupt):
                self.execute_interrupt(instr)
            elif isinstance(instr, Nop):
                pass
            elif isinstance(instr, Hlt):
                self.running = False

            self.pc += 1

    # -----------------
    # Execution helpers
    # -----------------
    def execute_unary(self, instr: UnaryOp):
      val = self.get_value(instr.dest, instr.indirect)
      if instr.op == "INC":
        val += 1
        self.flags["Z"] = int(val == 0)
        self.flags["N"] = int(val < 0)
      elif instr.op == "DEC":
        val -= 1
        self.flags["Z"] = int(val == 0)
        self.flags["N"] = int(val < 0)
      elif instr.op == "NOT":
          val = ~val
      elif instr.op == "PUSH":
        self.stack.append(val)
        return
      elif instr.op == "POP":
        val = self.stack.pop()
        self.flags["Z"] = int(val == 0)
        self.flags["N"] = int(val < 0)
      self.set_value(instr.dest, val, instr.indirect)

    def execute_binary(self, instr: BinaryOp):
        src_val = self.get_value(instr.src, instr.src_indirect)
        dest_val = self.get_value(instr.dest, instr.dest_indirect)

        if instr.op == "MOV":
            if dest_val is not None and isinstance(dest_val, list) and not isinstance(src_val, list):
                src_val = [src_val,0,0,0]
            dest_val = src_val
        elif instr.op == "ADD":
            dest_val += src_val
            self.flags["Z"] = int(dest_val == 0)
            self.flags["N"] = int(dest_val < 0)
        elif instr.op == "SUB":
            dest_val -= src_val
            self.flags["Z"] = int(dest_val == 0)
            self.flags["N"] = int(dest_val < 0)
        elif instr.op == "MUL":
            dest_val *= src_val
            self.flags["Z"] = int(dest_val == 0)
            self.flags["N"] = int(dest_val < 0)
        elif instr.op == "DIV":
            dest_val //= src_val
            self.flags["Z"] = int(dest_val == 0)
            self.flags["N"] = int(dest_val < 0)
        elif instr.op == "AND":
            dest_val &= src_val
        elif instr.op == "OR":
            dest_val |= src_val
        elif instr.op == "XOR":
            dest_val ^= src_val
        elif instr.op == "SHL":
            dest_val <<= src_val
        elif instr.op == "SHR":
            dest_val >>= src_val
        elif instr.op == "ROL":
            bits = src_val % 32
            dest_val = ((dest_val << bits) | (dest_val >> (32-bits))) & 0xFFFFFFFF
        elif instr.op == "ROR":
            bits = src_val % 32
            dest_val = ((dest_val >> bits) | (dest_val << (32-bits))) & 0xFFFFFFFF
        elif instr.op == "CMP":
            res = dest_val - src_val
            self.flags["Z"] = int(res == 0)
            self.flags["N"] = int(res < 0)
        elif instr.op == "TEST":
            res = dest_val & src_val
            self.flags["Z"] = int(res == 0)
            self.flags["N"] = int(res < 0)
        elif instr.op == "LOAD":
            dest_val = self.memory.get(src_val, 0)
        elif instr.op == "STORE":
            self.memory[src_val] = dest_val

        self.set_value(instr.dest, dest_val, instr.dest_indirect)

    def execute_float(self, instr: FloatOp):
      dest_val = self.get_value(instr.dest)
      src_val = self.get_value(instr.src)
      if instr.op == "DIVF":
        res = dest_val / src_val
      elif instr.op == "ADDF":
        res = dest_val + src_val
      elif instr.op == "SUBF":
        res = dest_val - src_val
      elif instr.op == "MULF":
        res = dest_val * src_val
      self.set_value(instr.dest, res)

    def execute_vector(self, instr: VectorOp):
      s1 = self.get_value(instr.src1)
      s2 = self.get_value(instr.src2)
      if instr.op == "VADD":
        res = [a+b for a,b in zip(s1,s2)]
      elif instr.op == "VSUB":
        res = [a-b for a,b in zip(s1,s2)]
      elif instr.op == "VMUL":
        res = [a*b for a,b in zip(s1,s2)]
      elif instr.op == "VDOT":
        res = sum(a*b for a,b in zip(s1,s2))
      self.set_value(instr.dest, res)

    def execute_cmov(self, instr: ConditionalMoveOp):
      cond_val = self.get_value(instr.condition)
      if cond_val != 0:
        self.set_value(instr.dest, self.get_value(instr.src))

    def execute_memory(self, instr: MemoryOp):
      args = [a for a in instr.args if a != ',']

      if instr.op == "ALLOC":
        segment = instr.segment or "HEAP"
        if len(args) == 0:
            raise ValueError("ALLOC requires at least a size argument")
        size = int(args[0]) if args[0].isdigit() else int(args[1]) if len(args) > 1 else 1
        addr = len(self.memory[segment])
        self.memory[segment][addr] = [0] * size
        print(f"Allocated {size} units at {segment}[{addr}]")

      elif instr.op == "STORE":
        addr = int(args[0])
        val = self.get_value(args[1])
        segment = "HEAP"  # or could be passed in args if you want
        self.memory[segment][addr] = val
        print(f"Stored {val} at {segment}[{addr}]")

      elif instr.op == "LOAD":
        addr = int(args[0])
        dest_reg = args[1]
        segment = "HEAP"  # or passed in args
        self.set_value(dest_reg, self.memory[segment].get(addr, 0))

    def execute_io(self, instr: IOOp):
        if instr.op == "OUT":
            self.ports[instr.port] = self.registers[instr.reg]["value"]
            print(f"Port {instr.port} written with {self.registers[instr.reg]['value']}")
        elif instr.op == "IN":
            self.registers[instr.reg]["value"] = self.ports.get(instr.port,0)

    def execute_jump(self, instr: JumpOp):
        if instr.op == "JMP":
            self.pc = self.labels[instr.label]-1
        elif instr.op == "JE" and self.flags["Z"]:
            self.pc = self.labels[instr.label]-1
        elif instr.op == "JNE" and not self.flags["Z"]:
            self.pc = self.labels[instr.label]-1
        elif instr.op == "JNZ" and not self.flags["Z"]:
           self.pc = self.labels[instr.label]-1
        elif instr.op == "JG" and not self.flags["Z"] and not self.flags["N"]:
            self.pc = self.labels[instr.label]-1
        elif instr.op == "JL" and self.flags["N"]:
            self.pc = self.labels[instr.label]-1
        elif instr.op == "JGE" and not self.flags["N"]:
            self.pc = self.labels[instr.label]-1
        elif instr.op == "JLE" and (self.flags["N"] or self.flags["Z"]):
            self.pc = self.labels[instr.label]-1
        elif instr.op == "JFP":
            jump = any(self.registers[f"F{i}"]["value"] > 0 for i in range(8))
            if jump:
                self.pc = self.labels[instr.label] - 1
        elif instr.op == "CALL":
            self.stack.append(self.pc)
            self.pc = self.labels[instr.label]-1
        elif instr.op == "RET":
            self.pc = self.stack.pop()

    def execute_interrupt(self, instr: Interrupt):
        if instr.op=="INT":
            self.interrupt_stack.append((self.pc, self.flags.copy()))
            if instr.number in self.interrupt_vector:
                self.pc = self.interrupt_vector[instr.number]-1
        elif instr.op=="IRET":
            self.pc, self.flags = self.interrupt_stack.pop()

    # -----------------
    # Helper functions
    # -----------------

    def normalize_register(self, reg):
      """Strip type info from register, e.g., 'R0:int32' -> 'R0'"""
      return reg.split(":")[0]

    def get_value(self, operand, indirect=False):
      base_operand = self.normalize_register(operand)

      if indirect:
        addr = self.registers[base_operand]["value"]
        return self.memory.get(addr, 0)

      if base_operand in self.registers:
        return self.registers[base_operand]["value"]

      try:
        return float(operand) if '.' in operand else int(operand)
      except ValueError:
        raise ValueError(f"Invalid operand: {operand}")
      
    def set_value(self, operand, value, indirect=False):
      base_operand = self.normalize_register(operand)

      if indirect:
        addr = self.registers[base_operand]["value"]
        self.memory[addr] = value
      else:
        self.registers[base_operand]["value"] = value