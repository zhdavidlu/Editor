## Ideas Showcase

### Mnemonics

I created these mnemonics as intermediate representations of ECMA-48
style control functions (commands to the terminal). A short `encode()`
function optionally inserts any provided parameters in their correct
places and translates the command mnemonic into its ECMA-48 coded
representation (a sequence of bytes). My hope with this system is to
make sending commands to the terminal easier and more readable.

```python3
ESC = '\x1b'        # ESCAPE
CSI = '\x1b\x5b'    # CONTROL SEQUENCE INTRODUCER
OSC = '\x1b\x5d'    # OPERATING SYSTEM COMMAND
STM = '\x1b\x5c'    # STRING TERMINATOR
DEC = '\x1b\x5b?'   # DEC CONTROL SEQUENCE

UP  = CSI, 'A'        # UP
DN  = CSI, 'B'        # DOWN
RT  = CSI, 'C'        # RIGHT
LT  = CSI, 'D'        # LEFT
NL  = CSI, 'E'        # NEXT LINE
PL  = CSI, 'F'        # PREVIOUS LINE
POS = CSI, 'H'        # SET      POSITION
ROW = CSI, 'd'        # ROW      ""
COL = CSI, 'G'        # COLUMN   ""
SAV = ESC, '7'        # SAVE     ""
RST = ESC, '8'        # RESTORE  ""
REP = CSI, 'n', 6     # REPORT   ""
EBF = CSI, 'J', 3     # ERASE  BUFFER
EDA = CSI, 'J', 0     # ERASE  DISPLAY AFTER
EDB = CSI, 'J', 1     # ""     ""      BEFORE
EDC = CSI, 'J', 2     # ""     ""      COMPLETE
ELA = CSI, 'K', 0     # ERASE  LINE    AFTER
ELB = CSI, 'K', 1     # ""     ""      BEFORE
ELC = CSI, 'K', 2     # ""     ""      COMPLETE
ECA = CSI, 'X'        # ERASE  CHAR    AFTER
ECS = CSI, 'P'        # ""     ""      SHIFT
CDD = OSC, STM, 10    # COLOUR DYNAMIC DISPLAY
CDB = OSC, STM, 11    # ""     ""      BACKGROUND
CDC = OSC, STM, 12    # ""     ""      CURSOR
CDH = OSC, STM, 17    # ""     ""      HIGHLIGHT
CID = CSI, 'm', 38, 5 # COLOUR INDEXED DISPLAY
CIB = CSI, 'm', 48, 5 # ""     ""      BACKGROUND
CRD = CSI, 'm', 38, 2 # COLOUR RGB     DISPLAY
CRB = CSI, 'm', 48, 2 # ""     ""      BACKGROUND
SGR = CSI, 'm'        # SELECT GRAPHIC RENDITION
MCS = DEC, 'h', 25    # MODE   CURSOR  SHOW
MCH = DEC, 'l', 25    # ""     ""      HIDE
MBA = DEC, 'h', 1049  # ""     BUFFER  ALTERNATE
MBN = DEC, 'l', 1049  # ""     ""      NORMAL

# -----

def _encode_cmd (identity, modifier=()):
    start, end, *between = *identity, *modifier
    return start + ";".join(map(str, between)) + end

def encode (*commands):
    code = ""
    for cmd in commands:
        match cmd:
            case [*ident], *modifier: code += _encode_cmd(ident, modifier)
            case [*identity]: code += _encode_cmd(identity)
            case _: raise ValueError
    return code.encode("ascii")
```

```python3
>>> encode((RT, 42))
b'\x1b[42C'
>>> encode(SGR, EDC, (POS, 1, 1))
b'\x1b[m\x1b[2J\x1b[1;1H'
>>> encode((CRB, 233, 104, 68), (CRD, 251, 250, 249))
b'\x1b[48;2;233;104;68m\x1b[38;2;251;250;249m'
```

### Boxes

Imagine a point set adrift on a rectangular surface. Its position
is described by the coordinates (v, h), each normalised to a range
between 0 and 1000. A box rests also on the surface, and within the
box is another point, bearing the same coordinates in relation to
its own boundaries. The distance between these two points I define
as the offset.

<div align = "center">
    <img src = "./media/box.png" width = "100%">
</div>
