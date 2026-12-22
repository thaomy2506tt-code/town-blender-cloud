"""night_market: a Vietnamese night street-market stall, stage in front of it.

The camera stays on +y; the stall, its striped awning, crates and price board
sit behind the actors at negative y. Text is ASCII because the bundled fonts
have no precomposed Vietnamese glyphs.
"""
import math

import sets_school as K
from sets import Batch, mat, emit_mat, plane, concrete_mat, _noise_mat


def build(rng, lk):
    ground = _noise_mat("nm_ground", "#3c4147", "#565c62", scale=34.0, rough=0.85, bump=0.1)
    plane("nm_ground", -900, -900, 900, 900, 0.0, ground)

    # deep night sky behind everything: warm characters read against a cool field
    sky = emit_mat("nm_sky", "#1c2e55", 0.85)
    S0 = Batch("nm_sky")
    S0.box((0, -18, 26), (120, 0.4, 52), sky)
    S0.build()

    wood = mat("nm_wood", "#3d5566", 0.75)          # cool blue-green stall: contrast for warm actors
    darkwood = mat("nm_darkwood", "#243440", 0.8)
    crate = mat("nm_crate", "#6b4226", 0.8)         # produce crates stay warm wood
    red = mat("nm_red", "#d92b2b", 0.6)
    white = mat("nm_white", "#f4f1e8", 0.6)
    green = mat("nm_green", "#3f9c46", 0.7)
    orange = mat("nm_orange", "#e8842a", 0.7)
    board = mat("nm_board", "#18231d", 0.9)
    glow = emit_mat("nm_bulb", "#ffd27a", 2.6)

    B = Batch("nm_stall")
    # counter + posts
    B.box((0, -8.0, 3.5), (15, 1.6, 7), wood)
    B.box((0, -8.85, 3.5), (15.4, 0.2, 7.4), darkwood)
    for x in (-7.2, 7.2):
        B.box((x, -7.0, 8.5), (0.45, 0.45, 17), darkwood)
    # striped awning above the counter
    for i in range(14):
        x = -7.0 + (i + 0.5) * (14.0 / 14)
        B.box((x, -6.4, 12.2), (14.0 / 14 + 0.03, 9.0, 0.28), red if i % 2 else white)
    B.box((0, -10.8, 11.0), (15.4, 0.3, 0.5), darkwood)
    # warm bulbs under the awning
    for i in range(7):
        B.box((-6 + i * 2, -5.6, 10.7), (0.42, 0.42, 0.42), glow)
    # chalkboard price sign: facing the +y camera
    B.box((0, -9.05, 6.2), (11.0, 0.3, 4.4), board)
    B.box((0, -8.86, 6.2), (11.2, 0.16, 4.6), wood)
    # crates of produce on the counter
    for k, (x, col) in enumerate(((-5.2, green), (-2.6, orange), (2.6, green), (5.2, orange))):
        B.box((x, -7.5, 7.6), (2.2, 1.6, 1.5), crate)
        for j in range(6):
            a = j / 6 * math.tau
            B.cone((x + 0.55 * math.cos(a), -7.5 + 0.35 * math.sin(a), 8.35),
                   0.28, 0.12, 0.75, col, sides=7, rot=a)
    # a spare crate on the ground, clear of the stage centre
    B.box((-9.5, -5.5, 1.0), (2.6, 2.2, 2.0), crate)
    B.build()

    K.text("RAU MUONG 1 DONG\nCA CHUA 2 DONG\nHANH 1 DONG", (0, -8.7, 6.4), 1.0, "#f2f2e8", emit=0.0)
    # street lamps give the night scene readable faces
    for x in (-13, 13):
        K.place("lamp", (x, 5.0, 0.05), yaw=180, scale=0.95, occ=True)
