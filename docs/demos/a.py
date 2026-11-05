#!/usr/bin/env python3

# 28 June [E. 15 December]
# Demo A - draw_box() & conform()

from editor import *

NOMINAL_WINSIZE = (18, 60)

write(encode(SGR, EDC))
draw_box(NOMINAL_WINSIZE, (248, 245, 242))

r  = (1, 2)
m  = ("AB", "012345")

c1 = conform((5, 17), 251, TOP,    LEFT,   margin = r, message = m)
c2 = conform((5, 18), 251, TOP,    CENTRE, margin = r, message = m)
c3 = conform((5, 17), 251, TOP,    RIGHT,  margin = r, message = m)
c4 = conform((4, 17), 253, CENTRE, LEFT,   margin = r, message = m)
c5 = conform((4, 18), 253, CENTRE, CENTRE, margin = r, message = m)
c6 = conform((4, 17), 253, CENTRE, RIGHT,  margin = r, message = m)
c7 = conform((5, 17), 255, BOTTOM, LEFT,   margin = r, message = m)
c8 = conform((5, 18), 255, BOTTOM, CENTRE, margin = r, message = m)
c9 = conform((5, 17), 255, BOTTOM, RIGHT,  margin = r, message = m)

draw_box((5, 17), 235, TOPLEFT,      offset = (1, 2), content = c1)
draw_box((5, 18), 236, TOPCENTRE,    offset = (1, 0), content = c2)
draw_box((5, 17), 237, TOPRIGHT,     offset = (1, 2), content = c3)
draw_box((4, 17), 238, CENTRELEFT,   offset = (0, 2), content = c4)
draw_box((4, 18), 239, CENTRECENTRE, offset = (0, 0), content = c5)
draw_box((4, 17), 240, CENTRERIGHT,  offset = (0, 2), content = c6)
draw_box((5, 17), 241, BOTTOMLEFT,   offset = (1, 2), content = c7)
draw_box((5, 18), 242, BOTTOMCENTRE, offset = (1, 0), content = c8)
draw_box((5, 17), 243, BOTTOMRIGHT,  offset = (1, 2), content = c9)

write(encode((SGR, 39, 49), (POS, NOMINAL_WINSIZE[0] + 1, 1)))
