#!/usr/bin/env python3

# 16 December
# Editor by Bear

import os
import select
import termios
from contextlib import contextmanager

# -- Mnemonics (ECMA-48) --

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

# -- A Coordinate System (Normalised) --

TOP = LEFT = 0
CENTRE = 500
BOTTOM = RIGHT = 1000

TOPLEFT      = TOP, LEFT
TOPCENTRE    = TOP, CENTRE
TOPRIGHT     = TOP, RIGHT
CENTRELEFT   = CENTRE, LEFT
CENTRECENTRE = CENTRE, CENTRE
CENTRERIGHT  = CENTRE, RIGHT
BOTTOMLEFT   = BOTTOM, LEFT
BOTTOMCENTRE = BOTTOM, CENTRE
BOTTOMRIGHT  = BOTTOM, RIGHT

# -- TTY Attribute Indices (Termios) --

IFLAG = 0  # INPUT   MODES
OFLAG = 1  # OUTPUT  ""
LFLAG = 3  # LOCAL   ""
CCHAR = 6  # CONTROL CHARACTERS

# -- Other Symbolic Constants --

STDIN = 0
STDOUT = 1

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

def draw_box (size, colour, rc=TOPLEFT, /, *, offset=(0,0), content=None):

    box_size = size
    surface_size = CONSTANT
    reference_coordinates = rc

    b_r, b_c = box_size
    s_r, s_c = surface_size
    r_v, r_h = reference_coordinates

    draw_procedure_start_row = (s_r - b_r) * r_v // 1000
    draw_procedure_start_column = (s_c - b_c) * r_h // 1000

    c_v, c_h = CENTRECENTRE

    direction_to_centre_row = 1 if (r_v <= c_v) else -1
    direction_to_centre_column = 1 if (r_h <= c_h) else -1

    o_r, o_c = offset

    draw_procedure_start_row += o_r * direction_to_centre_row + 1
    draw_procedure_start_column += o_c * direction_to_centre_column + 1

    match colour:
        case [R, G, B]: box_colour = CRB, R, G, B
        case index: box_colour = CIB, index

    first, *remainder = content or [" " * b_c] * b_r

    write(encode((POS, draw_procedure_start_row, draw_procedure_start_column)))
    write(encode(box_colour))

    move_to_next_row = encode(DN, (COL, draw_procedure_start_column))

    write(first)

    for row in remainder:
        write(move_to_next_row)
        write(row)

    box_start = draw_procedure_start_row, draw_procedure_start_column
    box_end = box_start[0] + b_r - 1, box_start[1] + b_c - 1

    return box_start, box_end

def conform (size, colour, r_v=TOP, h=LEFT, /, *, margin=(0,0), message):

    box_size = size
    box_margin = margin

    b_r, b_c = box_size
    n_r, n_c = box_margin

    inner_size = (b_r - 2 * n_r), (b_c - 2 * n_c)

    i_r, i_c = inner_size

    match message:
        case [*rows]: v_fit_message = rows[:i_r]
        case row: v_fit_message = [row][:i_r]

    message_rows = len(v_fit_message)

    m_r = message_rows

    message_start_row = n_r + (i_r - m_r) * r_v // 1000

    match colour:
        case [R, G, B]: message_colour = CRD, R, G, B
        case index: message_colour = CID, index

    align = {LEFT: "<", CENTRE: "^", RIGHT: ">"}[h]

    content = [" " * b_c] * b_r

    for i, row in enumerate(v_fit_message, start = message_start_row):
        content[i] = f"{'':{n_c}}{row[:i_c]:{align}{i_c}}{'':{n_c}}"

    content[0] = encode(message_colour).decode() + content[0]

    return content

def _ascii (character):

    if character[0] != 0x1b:
        return character

    more_comes_quickly = select.select([STDIN], [], [], 0.025)[0]

    if not more_comes_quickly:
        return character

    character_two = os.read(STDIN, 1)
    characters = bytearray(character + character_two)

    if not (character_two[0] in (0x4f, 0x50, 0x58, 0x5b, 0x5d, 0x5e, 0x5f)
            or 0x20 <= character_two[0] <= 0x2f):
        return characters

    more_comes_quickly = select.select([STDIN], [], [], 0.025)[0]

    if not more_comes_quickly:
        return characters

    match character_two[0]:
        case 0x4f: # SS3
            return characters + os.read(STDIN, 1)
        case 0x5b: # CSI
            for _ in range(64):
                characters += os.read(STDIN, 1)
                if 0x40 <= characters[-1] <= 0x7e:
                    return characters
        case 0x50|0x58|0x5d|0x5e|0x5f as c: # DCS/SOS/OSC/PM/APC
            for _ in range(64):
                characters += os.read(STDIN, 1)
                if (characters[-2:None] == STM.encode("ascii")
                    or (c == 0x5d and characters[-1] == 0x07)):
                    return characters
        case intermediate if 0x20 <= intermediate <= 0x2f:
            for _ in range(4):
                characters += os.read(STDIN, 1)
                if 0x30 <= characters[-1] <= 0x7e:
                    return characters

def _unicode (character):

    characters = bytearray(character)

    match ord(character):
        case c1 if 0b110_00010 <= c1 <= 0b110_11111:
            characters += os.read(STDIN, 1)
        case c2 if 0b1110_0000 <= c2 <= 0b1110_1111:
            for _ in range(2):
                characters += os.read(STDIN, 1)
        case c3 if 0b11110_000 <= c3 <= 0b11110_100:
            for _ in range(3):
                characters += os.read(STDIN, 1)
        case x if not (0b110_00010 <= x <= 0b11110_100):
            raise ValueError

    return characters

def read ():
    character = os.read(STDIN, 1)
    if 0x00 <= ord(character) <= 0x7f: return _ascii(character)
    if 0x80 <= ord(character) <= 0xff: return _unicode(character)

def write (message):
    match message:
        case str(m): n = os.write(STDOUT, m.encode())
        case bytes()|bytearray()|memoryview() as b: n = os.write(STDOUT, b)
        case _: raise TypeError
    return n

@contextmanager
def begin_program ():

    fd = STDIN
    device = termios.tcgetattr(fd)
    save_state = termios.tcgetattr(fd)

    device[IFLAG] &= ~(termios.IGNCR|termios.ICRNL|termios.INLCR|termios.IXON)
    device[OFLAG] &= ~(termios.OCRNL|termios.ONLCR)
    device[LFLAG] &= ~(termios.ECHO|termios.ICANON|termios.IEXTEN)

    device[CCHAR][termios.VMIN] = 1
    device[CCHAR][termios.VTIME] = 0

    colours = bytearray()

    try:

        termios.tcsetattr(fd, termios.TCSAFLUSH, device)

        write(encode((CDD, "?"), (CDB, "?"), (CDC, "?"), (CDH, "?")))
        colours += read() + read() + read() + read()

        write(encode(MBA))
        write(encode(SGR, EDC, (POS, 1, 1)))

        yield

    finally:

        termios.tcsetattr(fd, termios.TCSAFLUSH, save_state)

        write(encode(MBN, MCS))
        write(colours)

if __name__ == "__main__":
    ...
