from dataclasses import dataclass
from typing import List, Optional

# -----------------
# Base instructions
# -----------------
@dataclass
class Program:
    instructions: List

@dataclass
class Label:
    name: str

@dataclass
class UnaryOp:
    op: str
    dest: str
    indirect: bool = False

@dataclass
class BinaryOp:
    op: str
    dest: str
    src: str
    dest_indirect: bool = False
    src_indirect: bool = False

@dataclass
class JumpOp:
    op: str
    label: Optional[str] = None

@dataclass
class Nop:
    pass

@dataclass
class Hlt:
    pass

# -----------------
# New supercharged
# -----------------
@dataclass
class FloatOp:
    op: str
    dest: str
    src: str

@dataclass
class VectorOp:
    op: str
    dest: str
    src1: str
    src2: str

@dataclass
class ConditionalMoveOp:
    dest: str
    src: str
    condition: str

@dataclass
class MemoryOp:
    op: str
    segment: str
    args: List

@dataclass
class IOOp:
    op: str
    port: int
    reg: str

@dataclass
class Interrupt:
    op: str
    number: Optional[int] = None
