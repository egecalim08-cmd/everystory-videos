"""Sets for the POV series "Would You Open The Door?" (cinematic 2.5D).

You are alone in a school art room during a lockdown. Everything is seen through your eyes.
Reusable pieces:
  door_unit(ctx, t, x, y, s, ...)   the art-room door (narrow wired-glass window, lever, thumb-turn deadbolt,
                                    light gap underneath) with whoever is standing in the hallway behind it
  art_room(ctx, t, dark, red)       wide shot of the art room (door, student paintings, clock, easels, kiln)
  art_door(ctx, t, ...)             the door from inside, filling the frame (switch + lockdown poster beside it)
  kiln_pov(ctx, t, ...)             floor-level POV from behind the kiln across the dark room to the door
  deadbolt_close(ctx, t, ...)       extreme close on the thumb-turn and lever, your hand on it
  light_switch(ctx, t, flip, finger) wall switch close, your finger flicks it off
  time_tag(ctx, label, a)           small timestamp tag at the top of the frame
"""
import math, cairo
from engine import *
from lock_sets import text_c
from engine import _darken

LOOKS['jayden'] = dict(skin='#8D5A3B', hair='#16100C', hairstyle='short', jacket='#D9A930', jacket_dark='#B88C22',
                       pants='#2B2F3A', shoes='#EDEDED', pack=None, hood=True)
YOU_SKIN = LOOKS['you']['skin']
YOU_SLEEVE = LOOKS['you']['jacket']
HOODIE = LOOKS['jayden']['jacket']

DOOR_W, DOOR_H = 680, 1440              # local size of door_unit (frame included)
WIN = (100, 150, 150, 560)              # narrow window, local coords
LEVER = (560, 800)                      # lever rose centre, local
TURN = (575, 690)                       # deadbolt thumb-turn centre, local


def time_tag(ctx, label, a=1.0, y=150):
    if a <= 0:
        return
    ctx.save()
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(44)
    ext = ctx.text_extents(label)
    setc(ctx, '#000000', 0.55 * a); rrect(ctx, W / 2 - ext.x_advance / 2 - 34, y, ext.x_advance + 68, 78, 16); ctx.fill()
    setc(ctx, '#FFFFFF', a); ctx.move_to(W / 2 - ext.x_advance / 2, y + 55); ctx.show_text(label)
    ctx.restore()


def _hall(ctx, x, y, w, h, dark, red, t):
    """the hallway seen through glass: lockers + ceiling light; dark -> cold emergency light"""
    vgrad(ctx, x, y, w, h, '#DCE2E6', '#AEB8C0')
    setc(ctx, '#7D8C99')
    for k in range(-2, 6):                                   # lockers on the far wall
        ctx.rectangle(x + k * 70 + 10, y + h * 0.42, 60, h * 0.5); ctx.fill()
    setc(ctx, '#64717D')
    for k in range(-2, 6):
        ctx.rectangle(x + k * 70 + 18, y + h * 0.47, 44, 6); ctx.fill()
    setc(ctx, '#9C9283'); ctx.rectangle(x, y + h * 0.92, w, h * 0.08); ctx.fill()
    if dark > 0:
        setc(ctx, '#1C3442', 0.78 * dark); ctx.rectangle(x, y, w, h); ctx.fill()
        glow(ctx, x + w / 2, y + 30, w * 1.3, '#BFE0EE', 0.35 * dark)
    if red > 0:
        pulse = 0.6 + 0.4 * math.sin(t * 2 * math.pi * 1.2)
        setc(ctx, '#FF2020', 0.28 * red * pulse); ctx.rectangle(x, y, w, h); ctx.fill()


def _silhouette(ctx, cx, cy, s, a, hoodie=0.0, tilt=0.0, tall=False):
    """a teenager backlit in the hallway: short hair, hood bunched behind the neck, shoulders"""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    body = '#0B1014'
    setc(ctx, body, a)
    rrect(ctx, -105, 110, 210, 560, 80); ctx.fill()                 # shoulders / torso
    ellipse(ctx, 0, 110, 70, 34); ctx.fill()                        # hood bunched at the neck
    ctx.rectangle(-26, 50, 52, 70); ctx.fill()                      # neck
    ctx.save(); ctx.rotate(tilt)
    ellipse(ctx, 0, -6, 54, 66); ctx.fill()                         # head
    ellipse(ctx, 0, -36, 58, 46); ctx.fill()                        # short hair, close to the head
    ellipse(ctx, -55, 2, 10, 18); ctx.fill(); ellipse(ctx, 55, 2, 10, 18); ctx.fill()   # ears
    ctx.restore()
    if hoodie > 0:                                                  # the colour of his hoodie, caught in the rim light
        setc(ctx, HOODIE, 0.55 * hoodie * a)
        ctx.set_line_width(9)
        rrect(ctx, -101, 114, 202, 552, 78); ctx.stroke()
        setc(ctx, HOODIE, 0.18 * hoodie * a); rrect(ctx, -100, 116, 200, 550, 76); ctx.fill()
        setc(ctx, '#E9EEF2', 0.55 * hoodie * a); ctx.set_line_width(5)   # drawstrings
        ctx.move_to(-22, 128); ctx.line_to(-26, 250); ctx.stroke(); ctx.move_to(22, 128); ctx.line_to(26, 250); ctx.stroke()
    ctx.restore()


def _silhouette_woman(ctx, cx, cy, s, a, tilt=0.0):
    """Part 5: an adult woman backlit in the hallway: shoulder-length hair, coat shoulders (your mom's shape)"""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    setc(ctx, '#0B1014', a)
    ctx.move_to(-60, 100); ctx.curve_to(-120, 110, -135, 160, -135, 240); ctx.line_to(-135, 680); ctx.line_to(135, 680)
    ctx.line_to(135, 240); ctx.curve_to(135, 160, 120, 110, 60, 100); ctx.close_path(); ctx.fill()   # coat shoulders
    ctx.rectangle(-24, 50, 48, 70); ctx.fill()                                                    # neck
    ctx.save(); ctx.rotate(tilt)
    ellipse(ctx, 0, -4, 52, 64); ctx.fill()                                                       # head
    ctx.move_to(-62, -30); ctx.curve_to(-70, -110, 70, -110, 62, -30)                             # hair: crown ...
    ctx.curve_to(78, 30, 80, 90, 88, 120); ctx.line_to(40, 112); ctx.curve_to(52, 60, 50, 20, 40, -10)
    ctx.line_to(-40, -10); ctx.curve_to(-50, 20, -52, 60, -40, 112); ctx.line_to(-88, 120)
    ctx.curve_to(-80, 90, -78, 30, -62, -30); ctx.close_path(); ctx.fill()                         # ... down to the shoulders
    ctx.restore()
    setc(ctx, '#D9C3A0', 0.25 * a); ctx.set_line_width(6)                                           # warm rim of a lit coat
    ctx.move_to(-135, 400); ctx.line_to(-135, 240); ctx.curve_to(-135, 160, -120, 110, -60, 100); ctx.stroke()
    ctx.restore()


def _silhouette_police(ctx, cx, cy, s, a, tilt=0.0):
    """Part 6: a police officer backlit in the hallway: peaked cap, broad shoulders, a radio on the shoulder,
    a badge catching the light (no weapon shown)"""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    setc(ctx, '#0B1014', a)
    rrect(ctx, -135, 100, 270, 580, 70); ctx.fill()                                   # broad shoulders / torso
    ctx.rectangle(-28, 50, 56, 70); ctx.fill()                                        # neck
    ctx.save(); ctx.rotate(tilt)
    ellipse(ctx, 0, -4, 54, 64); ctx.fill()                                           # head
    ellipse(ctx, 0, -52, 70, 30); ctx.fill()                                          # cap crown
    rrect(ctx, -74, -40, 148, 18, 8); ctx.fill()                                      # cap band
    ellipse(ctx, 0, -20, 66, 14); ctx.fill()                                          # brim
    setc(ctx, '#D8C68A', 0.55 * a); ellipse(ctx, 0, -52, 10, 8); ctx.fill()           # cap badge glint
    ctx.restore()
    setc(ctx, '#0B1014', a); rrect(ctx, 70, 130, 34, 60, 8); ctx.fill()               # shoulder radio
    setc(ctx, '#7FB2FF', 0.7 * a); circle(ctx, 87, 142, 5); ctx.fill()                # its little LED
    setc(ctx, '#D8C68A', 0.5 * a); poly(ctx, [(-70, 230), (-50, 220), (-30, 230), (-36, 262), (-64, 262)]); ctx.fill()   # badge
    setc(ctx, '#BFD3E0', 0.25 * a); ctx.set_line_width(6)                             # cold rim light
    ctx.move_to(-135, 420); ctx.line_to(-135, 170); ctx.curve_to(-135, 120, -110, 100, -60, 100); ctx.stroke()
    ctx.restore()


def _palm(ctx, x, y, s, a):
    """a hand pressed flat on the glass from the hallway side (dark, with a halo of breath/fog)"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    glow(ctx, 0, -20, 190, '#E8F2F8', 0.55 * a)                         # breath fog on the glass around it
    glow(ctx, 0, 10, 120, '#FFFFFF', 0.25 * a)
    setc(ctx, '#10161B', 0.97 * a)
    rrect(ctx, -50, -30, 100, 115, 38); ctx.fill()                      # palm
    for k, (fx, fl, ang) in enumerate(((-40, 92, -0.28), (-14, 118, -0.09), (14, 122, 0.08), (40, 98, 0.27))):
        ctx.save(); ctx.translate(fx, -18); ctx.rotate(ang)
        rrect(ctx, -12, -fl, 24, fl + 6, 12); ctx.fill(); ctx.restore()   # fingers, spread on the glass
    ctx.save(); ctx.translate(-46, 30); ctx.rotate(-1.0)
    rrect(ctx, -13, -78, 26, 84, 13); ctx.fill(); ctx.restore()          # thumb

    ctx.restore()


def door_unit(ctx, t, x=0, y=0, s=1.0, dark=0.0, red=0.0, sil=0.0, sil_x=0.0, sil_s=1.0, lean=0.0, tilt=0.0,
              hoodie=0.0, palm=0.0, feet=0.0, talk=0.0, knock=0.0, turn=0.0, tone=None, sil_kind='teen'):
    """The art-room door in local coords (DOOR_W x DOOR_H) placed at x, y with scale s.
    dark 0..1 = room lights off (door goes dark; window + gap stay lit by the hallway); red = alarm tint in the hall;
    sil 0..1 = someone behind the window (sil_x shifts them sideways, sil_s scales: smaller = further away);
    lean 0..1 = they come right up to the glass; hoodie = yellow rim on the silhouette; palm = hand pressed on glass;
    feet 0..1 = two shadows in the light under the door; talk = sound rings from the gap; knock = door jolts;
    turn 0..1 = the thumb-turn rotates from unlocked (horizontal) to locked (vertical)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    kj = knock * 5 * math.sin(t * 70) if knock > 0 else 0.0
    wx, wy, ww, wh = WIN
    # frame + leaf
    setc(ctx, '#4E5862'); ctx.rectangle(0, 0, DOOR_W, DOOR_H); ctx.fill()
    ctx.save(); ctx.translate(kj, 0)
    g = cairo.LinearGradient(30, 0, 650, 0)
    if tone:                                                     # Part 5: painted steel (nurse's office door)
        r_, g_, b_ = tone
        g.add_color_stop_rgb(0, r_, g_, b_); g.add_color_stop_rgb(1, r_ * 0.82, g_ * 0.82, b_ * 0.82)
    else:
        g.add_color_stop_rgb(0, 0.56, 0.42, 0.29); g.add_color_stop_rgb(1, 0.47, 0.34, 0.23)
    ctx.rectangle(30, 30, 620, 1395); ctx.set_source(g); ctx.fill()
    if not tone:
        setc(ctx, '#000000', 0.10)                               # wood grain
        for k in range(9):
            ctx.rectangle(30, 120 + k * 150 + 20 * math.sin(k), 620, 3); ctx.fill()
    setc(ctx, '#3A3F46'); ctx.rectangle(wx - 14, wy - 14, ww + 28, wh + 28); ctx.fill()     # window frame
    # kick plate
    setc(ctx, '#A6ADB4'); ctx.rectangle(30, 1270, 620, 150); ctx.fill()
    setc(ctx, '#C3C9CE'); ctx.rectangle(30, 1270, 620, 8); ctx.fill()
    # hardware: deadbolt rose + thumb-turn, lever rose + lever
    tx, ty = TURN
    setc(ctx, '#000000', 0.3); circle(ctx, tx + 6, ty + 8, 46); ctx.fill()
    setc(ctx, '#B7BEC5'); circle(ctx, tx, ty, 46); ctx.fill()
    ctx.save(); ctx.translate(tx, ty); ctx.rotate((1 - turn) * math.pi / 2)
    setc(ctx, '#8D959D'); rrect(ctx, -13, -40, 26, 80, 12); ctx.fill()
    setc(ctx, '#D9DEE2'); rrect(ctx, -8, -36, 8, 72, 4); ctx.fill()
    ctx.restore()
    lx, ly = LEVER
    setc(ctx, '#000000', 0.3); circle(ctx, lx + 6, ly + 8, 50); ctx.fill()
    setc(ctx, '#B7BEC5'); circle(ctx, lx, ly, 50); ctx.fill()
    setc(ctx, '#000000', 0.3); rrect(ctx, lx - 205, ly - 6, 220, 40, 18); ctx.fill()
    setc(ctx, '#C9CED4'); rrect(ctx, lx - 210, ly - 16, 225, 38, 18); ctx.fill()
    setc(ctx, '#EEF1F3'); rrect(ctx, lx - 205, ly - 13, 215, 9, 4); ctx.fill()
    ctx.restore()
    # room lights off: everything dark except what the hallway lights
    if dark > 0:
        setc(ctx, '#050A16', 0.84 * dark); ctx.rectangle(0, 0, DOOR_W, DOOR_H); ctx.fill()
        glow(ctx, wx + ww / 2, wy + wh / 2, 420, '#9FC4D8', 0.10 * dark)              # spill on the leaf
        setc(ctx, '#9FB9C9', 0.35 * dark)                                              # glints on the hardware
        ctx.save(); ctx.translate(kj, 0)
        ctx.arc(tx, ty, 44, math.pi * 1.1, math.pi * 1.6); ctx.set_line_width(4); ctx.stroke(); ctx.new_path()
        rrect(ctx, lx - 205, ly - 14, 215, 6, 3); ctx.fill()
        ctx.restore()
    # the window onto the hallway
    ctx.save(); ctx.translate(kj, 0)
    ctx.save(); ctx.rectangle(wx, wy, ww, wh); ctx.clip()
    _hall(ctx, wx - 80, wy, ww + 160, wh, dark, red, t)
    if sil > 0:
        sc = sil_s * (1.0 + 0.6 * ease(lean))
        if sil_kind == 'woman':
            _silhouette_woman(ctx, wx + ww / 2 + sil_x, wy + 190 + 60 * ease(lean), sc, 0.94 * sil, tilt)
        elif sil_kind == 'police':
            _silhouette_police(ctx, wx + ww / 2 + sil_x, wy + 190 + 60 * ease(lean), sc, 0.94 * sil, tilt)
        else:
            _silhouette(ctx, wx + ww / 2 + sil_x, wy + 190 + 60 * ease(lean), sc, 0.94 * sil, hoodie, tilt)
    if palm > 0:
        _palm(ctx, wx + ww / 2 + 6, wy + wh * 0.6, 1.0, ease(palm))
    setc(ctx, '#000000', 0.32); ctx.set_line_width(2)               # wired glass
    for k in range(1, 12):
        ctx.move_to(wx, wy + k * wh / 12); ctx.line_to(wx + ww, wy + k * wh / 12); ctx.stroke()
    for k in range(1, 4):
        ctx.move_to(wx + k * ww / 4, wy); ctx.line_to(wx + k * ww / 4, wy + wh); ctx.stroke()
    gg = cairo.LinearGradient(wx, wy, wx + ww, wy + wh)
    gg.add_color_stop_rgba(0, 1, 1, 1, 0.10); gg.add_color_stop_rgba(0.45, 1, 1, 1, 0.0); gg.add_color_stop_rgba(0.6, 1, 1, 1, 0.07)
    ctx.rectangle(wx, wy, ww, wh); ctx.set_source(gg); ctx.fill()
    ctx.restore()
    ctx.restore()
    # light gap under the door + feet
    gy = DOOR_H - 16
    if dark > 0:
        glow(ctx, DOOR_W / 2, gy + 10, 360, '#CFE6F0', 0.22 * dark)
    vgrad(ctx, 30, gy, 620, 14, '#EAF3F7', '#A9BEC9') if dark > 0 else None
    if red > 0 and dark > 0:
        setc(ctx, '#FF2A2A', 0.2 * red); ctx.rectangle(30, gy, 620, 14); ctx.fill()
    if feet > 0:
        setc(ctx, '#05070A', 0.95 * feet)
        for fx in (250, 360):
            rrect(ctx, fx - 38 + 4 * math.sin(t * 2.1 + fx), gy - 1, 76, 16, 5); ctx.fill()
    if talk > 0:
        for r in range(3):
            ph = (t * 1.4 + r / 3) % 1
            ctx.set_line_width(8 * (1 - ph)); setc(ctx, '#DDEBF5', 0.55 * (1 - ph) * talk)
            ctx.save(); ctx.translate(DOOR_W / 2, gy + 6); ctx.scale(1.0, 0.45)
            ctx.arc(0, 0, 80 + ph * 420, math.pi, 2 * math.pi); ctx.stroke(); ctx.new_path(); ctx.restore()
    if knock > 0:
        for r in range(3):
            ph = (t * 2.2 + r / 3) % 1
            ctx.set_line_width(9 * (1 - ph)); setc(ctx, '#FFFFFF', 0.5 * (1 - ph) * knock)
            circle(ctx, DOOR_W / 2, 640, 120 + ph * 360); ctx.stroke()
    ctx.restore()


def _cinder_wall(ctx, x, y, w, h, base='#C9C3B5'):
    setc(ctx, base); ctx.rectangle(x, y, w, h); ctx.fill()
    setc(ctx, '#000000', 0.07); ctx.set_line_width(3)
    bh, bw = 72, 190
    for r in range(int(h / bh) + 1):
        yy = y + r * bh
        ctx.move_to(x, yy); ctx.line_to(x + w, yy); ctx.stroke()
        off = (r % 2) * bw / 2
        k = -1
        while x + off + k * bw < x + w:
            xx = x + off + k * bw
            ctx.move_to(xx, yy); ctx.line_to(xx, yy + bh); ctx.stroke()
            k += 1


def _lockdown_poster(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    setc(ctx, '#000000', 0.25); ctx.rectangle(8, 10, 170, 250); ctx.fill()
    setc(ctx, '#F2EEE4'); ctx.rectangle(0, 0, 170, 250); ctx.fill()
    setc(ctx, '#C62828'); ctx.rectangle(0, 0, 170, 54); ctx.fill()
    text_c(ctx, 'LOCKDOWN', 85, 38, 27, '#FFFFFF', True)
    for i, ln in enumerate(('Locks', 'Lights', 'Out of Sight')):
        text_c(ctx, ln, 85, 104 + i * 46, 25, '#2A2A2A', True)
    setc(ctx, '#C62828'); ctx.rectangle(20, 225, 130, 6); ctx.fill()
    ctx.restore()


def _switch_plate(ctx, x, y, s=1.0, flip=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    setc(ctx, '#000000', 0.25); rrect(ctx, 6, 8, 70, 112, 8); ctx.fill()
    setc(ctx, '#EDE7D8'); rrect(ctx, 0, 0, 70, 112, 8); ctx.fill()
    setc(ctx, '#CFC8B6'); rrect(ctx, 25, 34, 20, 44, 4); ctx.fill()
    ty_ = lerp(34, 56, ease(flip))
    setc(ctx, '#F8F4EA'); rrect(ctx, 27, ty_, 16, 22, 4); ctx.fill()
    ctx.restore()


def _painting(ctx, x, y, w, h, kind, seed=0):
    """a student painting pinned to the wall (generic abstract/landscape shapes)"""
    setc(ctx, '#000000', 0.22); ctx.rectangle(x + 5, y + 6, w, h); ctx.fill()
    setc(ctx, '#F4F0E6'); ctx.rectangle(x, y, w, h); ctx.fill()
    ix, iy, iw, ih = x + 8, y + 8, w - 16, h - 16
    ctx.save(); ctx.rectangle(ix, iy, iw, ih); ctx.clip()
    if kind == 0:      # sunset over hills
        vgrad(ctx, ix, iy, iw, ih, '#F29E4C', '#F7D774')
        setc(ctx, '#E85D3A'); circle(ctx, ix + iw * 0.6, iy + ih * 0.55, iw * 0.18); ctx.fill()
        setc(ctx, '#5B7F3A'); ellipse(ctx, ix + iw * 0.3, iy + ih, iw * 0.7, ih * 0.38); ctx.fill()
        setc(ctx, '#3E6230'); ellipse(ctx, ix + iw * 0.9, iy + ih, iw * 0.6, ih * 0.3); ctx.fill()
    elif kind == 1:    # blue abstract circles
        setc(ctx, '#2E4A7A'); ctx.rectangle(ix, iy, iw, ih); ctx.fill()
        for k, (cx, cy, r, c) in enumerate(((0.3, 0.3, 0.22, '#5FA8D3'), (0.65, 0.6, 0.28, '#F2C14E'), (0.4, 0.75, 0.15, '#E76F51'))):
            setc(ctx, c); circle(ctx, ix + iw * cx, iy + ih * cy, iw * r); ctx.fill()
    elif kind == 2:    # still life: vase + fruit
        setc(ctx, '#D9C9A8'); ctx.rectangle(ix, iy, iw, ih); ctx.fill()
        setc(ctx, '#8E5A3C'); ctx.rectangle(ix, iy + ih * 0.7, iw, ih * 0.3); ctx.fill()
        setc(ctx, '#3D6E8C'); ellipse(ctx, ix + iw * 0.45, iy + ih * 0.52, iw * 0.16, ih * 0.22); ctx.fill()
        ctx.rectangle(ix + iw * 0.4, iy + ih * 0.22, iw * 0.1, ih * 0.15); ctx.fill()
        setc(ctx, '#D94F3B'); circle(ctx, ix + iw * 0.72, iy + ih * 0.68, iw * 0.08); ctx.fill()
        setc(ctx, '#E9B949'); circle(ctx, ix + iw * 0.22, iy + ih * 0.69, iw * 0.07); ctx.fill()
    else:              # self-portrait-ish face, very simple
        setc(ctx, '#9BC1BC'); ctx.rectangle(ix, iy, iw, ih); ctx.fill()
        setc(ctx, '#E3A87C'); ellipse(ctx, ix + iw / 2, iy + ih * 0.48, iw * 0.25, ih * 0.27); ctx.fill()
        setc(ctx, '#3B2416'); ellipse(ctx, ix + iw / 2, iy + ih * 0.28, iw * 0.27, ih * 0.12); ctx.fill()
        setc(ctx, '#222'); circle(ctx, ix + iw * 0.42, iy + ih * 0.47, 4); ctx.fill(); circle(ctx, ix + iw * 0.58, iy + ih * 0.47, 4); ctx.fill()
        setc(ctx, '#B8475A'); ctx.rectangle(ix, iy + ih * 0.8, iw, ih * 0.2); ctx.fill()
    ctx.restore()
    setc(ctx, '#C0392B'); circle(ctx, x + w / 2, y + 6, 6); ctx.fill()      # push pin


def _easel(ctx, x, floor_y, s, canvas_kind=None, back=False):
    """wooden easel standing on the floor at x (centre), scale s; canvas_kind -> painting on it (None = blank)"""
    ctx.save(); ctx.translate(x, floor_y); ctx.scale(s, s)
    wood, wood_d = '#A57A4E', '#7D5A37'
    setc(ctx, wood_d); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(0, -620); ctx.line_to(0, 0); ctx.stroke()                         # back leg
    setc(ctx, wood); ctx.set_line_width(20)
    ctx.move_to(-20, -760); ctx.line_to(-150, 0); ctx.stroke()
    ctx.move_to(20, -760); ctx.line_to(150, 0); ctx.stroke()
    ctx.set_line_width(18); ctx.move_to(-110, -250); ctx.line_to(110, -250); ctx.stroke()   # canvas ledge
    if not back:
        cw, ch = 280, 340
        setc(ctx, '#000000', 0.25); ctx.rectangle(-cw / 2 + 8, -250 - ch + 6, cw, ch); ctx.fill()
        if canvas_kind is None:
            setc(ctx, '#F5F2EA'); ctx.rectangle(-cw / 2, -250 - ch, cw, ch); ctx.fill()
        else:
            _painting(ctx, -cw / 2, -250 - ch, cw, ch, canvas_kind)
            setc(ctx, '#F5F2EA'); ctx.rectangle(-cw / 2, -250 - ch, cw, 8); ctx.fill()
    else:
        setc(ctx, '#C9BFA9'); ctx.rectangle(-140, -590, 280, 340); ctx.fill()     # canvas back
        setc(ctx, '#9A8F78'); ctx.set_line_width(6); ctx.rectangle(-130, -580, 260, 320); ctx.stroke()
    ctx.restore()


def _kiln(ctx, x, floor_y, s, lit=0.0):
    """front-loading-ish top-loading electric kiln on its stand (octagonal steel drum, control box)"""
    ctx.save(); ctx.translate(x, floor_y); ctx.scale(s, s)
    setc(ctx, '#000000', 0.3); ellipse(ctx, 0, 0, 230, 30); ctx.fill()
    setc(ctx, '#3C4148'); ctx.set_line_width(14)
    for lx in (-170, -60, 60, 170):
        ctx.move_to(lx, -150); ctx.line_to(lx * 1.05, 0); ctx.stroke()
    g = cairo.LinearGradient(-210, 0, 210, 0)
    g.add_color_stop_rgb(0, 0.33, 0.36, 0.40); g.add_color_stop_rgb(0.35, 0.62, 0.66, 0.70)
    g.add_color_stop_rgb(0.6, 0.48, 0.52, 0.56); g.add_color_stop_rgb(1, 0.24, 0.27, 0.30)
    ctx.rectangle(-210, -560, 420, 410); ctx.set_source(g); ctx.fill()
    ellipse(ctx, 0, -150, 210, 30); ctx.set_source(g); ctx.fill()
    setc(ctx, '#2A2E33', 0.6); ctx.set_line_width(5)
    for k in range(4):
        ctx.move_to(-210, -500 + k * 100); ctx.line_to(210, -500 + k * 100); ctx.stroke()
    for vx in (-105, 0, 105):
        setc(ctx, '#000000', 0.10); ctx.rectangle(vx - 2, -560, 4, 410); ctx.fill()
    for k in range(3):                                                               # ceramic peephole plugs
        setc(ctx, '#2A2E33'); circle(ctx, -150 + k * 150, -450 + (k % 2) * 100, 15); ctx.fill()
        setc(ctx, '#D8CFC0'); circle(ctx, -150 + k * 150, -450 + (k % 2) * 100, 9); ctx.fill()
    setc(ctx, '#1E2226'); ctx.set_line_width(10); ctx.move_to(200, -250); ctx.curve_to(260, -200, 250, -60, 300, 0); ctx.stroke()  # cord
    setc(ctx, '#7A8189'); ellipse(ctx, 0, -560, 210, 34); ctx.fill()                # lid
    setc(ctx, '#5E656D'); ellipse(ctx, 0, -568, 190, 26); ctx.fill()
    setc(ctx, '#2C3036'); rrect(ctx, -30, -600, 60, 26, 8); ctx.fill()                # lid handle
    # control box
    setc(ctx, '#23272C'); rrect(ctx, -90, -430, 180, 130, 10); ctx.fill()
    setc(ctx, '#0E1A12'); rrect(ctx, -70, -410, 100, 40, 6); ctx.fill()
    setc(ctx, '#5BE07A', 0.25 + 0.75 * lit); ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(28); ctx.move_to(-62, -380); ctx.show_text('OFF' if lit < 0.5 else '1250')
    setc(ctx, '#C9A227'); circle(ctx, 60, -390, 14); ctx.fill()
    setc(ctx, '#F2D23C'); poly(ctx, [(-60, -350), (-30, -350), (-45, -322)]); ctx.fill()       # caution triangle
    text_c(ctx, 'HOT', 10, -324, 24, '#F2D23C', True)
    ctx.restore()


def art_room(ctx, t, dark=0.0, red=0.0, clock=(10, 14)):
    """wide shot of the art room at eye level: door (left), student paintings, clock, windows with blinds (right),
    easels mid-floor, the kiln front-right, a paint table with jars. dark = lights off, red = alarm wash."""
    floor_y = 1360
    _cinder_wall(ctx, 0, 0, W, floor_y, '#D6CFC0')
    vgrad(ctx, 0, floor_y, W, H - floor_y, '#9C9283', '#6D6558')
    setc(ctx, '#000000', 0.06)
    for k in range(-6, 12):                                          # floor tile seams in perspective
        ctx.set_line_width(3); ctx.move_to(540 + k * 70, floor_y); ctx.line_to(540 + k * 260, H); ctx.stroke()
    for k in range(6):
        yy = floor_y + (k + 1) ** 1.6 * 22
        ctx.move_to(0, yy); ctx.line_to(W, yy); ctx.stroke()
    setc(ctx, '#5E6670'); ctx.rectangle(0, floor_y - 14, W, 14); ctx.fill()        # baseboard
    # windows with blinds (right)
    for i in range(2):
        x0 = 760 + i * 160
        setc(ctx, '#7B858E'); ctx.rectangle(x0 - 10, 360, 160, 560); ctx.fill()
        vgrad(ctx, x0, 370, 140, 540, '#EAF4FF', '#B9D3EA')
        setc(ctx, '#C9CFD4')
        for k in range(1, 12):
            ctx.rectangle(x0, 370 + k * 45, 140, 14); ctx.fill()
    # clock
    hx, hy = 900, 240
    setc(ctx, '#000000', 0.25); circle(ctx, hx + 6, hy + 8, 62); ctx.fill()
    setc(ctx, '#FAFAFA'); circle(ctx, hx, hy, 62); ctx.fill()
    setc(ctx, '#2B2B2B'); ctx.set_line_width(7); circle(ctx, hx, hy, 62); ctx.stroke()
    for k in range(12):
        a_ = k * math.pi / 6
        ctx.set_line_width(4); ctx.move_to(hx + 50 * math.sin(a_), hy - 50 * math.cos(a_)); ctx.line_to(hx + 56 * math.sin(a_), hy - 56 * math.cos(a_)); ctx.stroke()
    h_, m_ = clock
    am = m_ / 60 * 2 * math.pi; ah = ((h_ % 12) + m_ / 60) / 12 * 2 * math.pi
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(8); ctx.move_to(hx, hy); ctx.line_to(hx + 28 * math.sin(ah), hy - 28 * math.cos(ah)); ctx.stroke()
    ctx.set_line_width(5); ctx.move_to(hx, hy); ctx.line_to(hx + 44 * math.sin(am), hy - 44 * math.cos(am)); ctx.stroke()
    setc(ctx, '#C0392B'); ctx.set_line_width(2)
    sa = (t % 60) / 60 * 2 * math.pi
    ctx.move_to(hx, hy); ctx.line_to(hx + 50 * math.sin(sa), hy - 50 * math.cos(sa)); ctx.stroke()
    # intercom speaker above the door
    setc(ctx, '#D9DDE1'); rrect(ctx, 150, 330, 120, 80, 8); ctx.fill()
    setc(ctx, '#4A5058')
    for k in range(4):
        ctx.rectangle(166, 344 + k * 15, 88, 6); ctx.fill()
    # student paintings
    for (px_, py_, pw_, ph_, kd) in ((440, 430, 130, 160, 0), (590, 420, 120, 150, 1), (450, 620, 120, 150, 2),
                                     (590, 600, 130, 170, 3), (470, 810, 110, 120, 1), (600, 800, 110, 120, 0)):
        _painting(ctx, px_, py_, pw_, ph_, kd)
    # the door (left wall, facing us)
    door_unit(ctx, t, 50, floor_y - DOOR_H * 0.6, 0.6, dark=0.0)
    _switch_plate(ctx, 20, 900, 0.7)
    # sink counter under the windows
    setc(ctx, '#5C6670'); ctx.rectangle(740, 1000, 340, 360); ctx.fill()
    setc(ctx, '#8C969F'); ctx.rectangle(730, 980, 350, 30); ctx.fill()
    setc(ctx, '#3E4750'); ctx.rectangle(800, 1060, 230, 8); ctx.fill()
    for k, c in enumerate(('#E76F51', '#2A9D8F', '#F2C14E', '#5FA8D3')):           # paint splatters
        setc(ctx, c, 0.7); circle(ctx, 780 + k * 70, 1150 + 30 * math.sin(k * 2.1), 10 + 4 * k % 9); ctx.fill()
    # mid-ground easels
    # paint table front-left with jars and brushes
    setc(ctx, '#7D5A37'); ctx.rectangle(-20, 1500, 420, 34); ctx.fill()
    setc(ctx, '#5E4429'); ctx.rectangle(10, 1534, 24, 330); ctx.fill(); ctx.rectangle(340, 1534, 24, 330); ctx.fill()
    for k, c in enumerate(('#E63946', '#F4A261', '#2A9D8F', '#457B9D', '#FFFFFF')):
        jx = 40 + k * 70
        setc(ctx, '#D9E6EA', 0.8); rrect(ctx, jx, 1430, 50, 70, 10); ctx.fill()
        setc(ctx, c); rrect(ctx, jx + 4, 1460, 42, 36, 8); ctx.fill()
    for k in range(4):                                                               # brushes in a cup
        setc(ctx, '#8E5A3C'); ctx.set_line_width(7); ctx.move_to(370 + k * 8, 1440); ctx.line_to(355 + k * 14, 1360); ctx.stroke()
    setc(ctx, '#6E7C86'); rrect(ctx, 345, 1420, 60, 82, 10); ctx.fill()
    # your easel, front-centre: half-finished painting
    _easel(ctx, 600, 1830, 1.15, canvas_kind=0)
    # the kiln front-right
    _kiln(ctx, 930, 1800, 0.95)
    if dark > 0:
        setc(ctx, '#050A16', 0.84 * dark); ctx.rectangle(0, 0, W, H); ctx.fill()
        for i in range(2):                                            # blinds glow
            x0 = 760 + i * 160
            setc(ctx, '#BFD6EE', 0.30 * dark)
            for k in range(12):
                ctx.rectangle(x0, 384 + k * 45, 140, 26); ctx.fill()
        # door window stays lit from the hallway
        sx, sy = 50 + WIN[0] * 0.6, floor_y - DOOR_H * 0.6 + WIN[1] * 0.6
        setc(ctx, '#7FA3B4', 0.55 * dark); ctx.rectangle(sx, sy, WIN[2] * 0.6, WIN[3] * 0.6); ctx.fill()
    if red > 0:
        pulse = 0.6 + 0.4 * math.sin(t * 2 * math.pi * 1.2)
        setc(ctx, '#FF1E1E', 0.34 * red * pulse); ctx.rectangle(0, 0, W, H); ctx.fill()


def art_door(ctx, t, dark=1.0, red=0.0, flip=1.0, **kw):
    """the door from inside, filling the frame: cinder-block wall, the light switch left, the lockdown poster right.
    kw are passed to door_unit (sil, lean, palm, feet, talk, knock, turn, ...)."""
    _cinder_wall(ctx, 0, 0, W, 1712, '#CFC8B9')
    vgrad(ctx, 0, 1712, W, H - 1712, '#8E8576', '#5E574C')
    setc(ctx, '#5E6670'); ctx.rectangle(0, 1698, W, 14); ctx.fill()
    _switch_plate(ctx, 70, 930, 1.0, flip)
    _lockdown_poster(ctx, 900, 560, 0.95)
    if dark > 0:
        setc(ctx, '#050A16', 0.86 * dark); ctx.rectangle(0, 0, W, H); ctx.fill()
    door_unit(ctx, t, 200, 272, 1.0, dark=dark, red=red, **kw)
    if dark > 0:
        g = cairo.LinearGradient(0, 1712, 0, H)                      # hallway light spilling across the floor
        g.add_color_stop_rgba(0, 0.75, 0.86, 0.92, 0.28 * dark); g.add_color_stop_rgba(1, 0.75, 0.86, 0.92, 0.0)
        poly(ctx, [(230, 1712), (850, 1712), (1080, H), (0, H)]); ctx.set_source(g); ctx.fill()
        if red > 0:
            setc(ctx, '#FF2020', 0.06 * red); ctx.rectangle(0, 0, W, H); ctx.fill()


def kiln_pov(ctx, t, door=None, crouch=1.0, push=0.0):
    """floor-level POV from behind the kiln: the dark room, the door far across it (lit window, light under it),
    easel and table silhouettes between, the kiln's steel side looming on the right, a table leg on the left.
    door = dict of door_unit kwargs (sil, feet, knock, talk, ...); push 0..1 = we lean out a little (kiln slides right)."""
    door = door or {}
    hor = 1180
    vgrad(ctx, 0, 0, W, hor, '#121A26', '#0C121B')
    vgrad(ctx, 0, hor, W, H - hor, '#0D1118', '#06080C')
    setc(ctx, '#FFFFFF', 0.025)
    for k in range(-8, 14):
        ctx.set_line_width(3); ctx.move_to(470 + k * 40, hor); ctx.line_to(470 + k * 260, H); ctx.stroke()
    # window blinds glow far right wall (faint)
    for k in range(9):
        setc(ctx, '#9FB8D8', 0.06)
        ctx.rectangle(820, 520 + k * 50, 260, 22); ctx.fill()
    # the door, far
    ds = 0.44
    dx, dy = 330, hor - DOOR_H * ds
    door_unit(ctx, t, dx, dy, ds, dark=1.0, **door)
    # light from under the door across the floor toward us
    g = cairo.LinearGradient(0, hor, 0, H)
    g.add_color_stop_rgba(0, 0.75, 0.86, 0.92, 0.20); g.add_color_stop_rgba(0.6, 0.75, 0.86, 0.92, 0.0)
    poly(ctx, [(dx + 14, hor), (dx + DOOR_W * ds - 14, hor), (dx + DOOR_W * ds + 420, H), (dx - 380, H)]); ctx.set_source(g); ctx.fill()
    if door.get('feet', 0) > 0:                                      # two long shadows cut into that light
        setc(ctx, '#05070A', 0.55 * door['feet'])
        for fx in (dx + 110 * ds * 2.2, dx + 160 * ds * 2.2):
            poly(ctx, [(fx - 8, hor), (fx + 8, hor), (fx + 70 + (fx - 470) * 0.8, H), (fx - 30 + (fx - 470) * 0.8, H)]); ctx.fill()
    # easel + table silhouettes between us and the door
    ctx.save()
    setc(ctx, '#05070B', 0.92)
    ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for ex, top in ((160, 860), (700, 900)):
        ctx.move_to(ex, top); ctx.line_to(ex - 70, hor + 60); ctx.stroke()
        ctx.move_to(ex, top); ctx.line_to(ex + 70, hor + 60); ctx.stroke()
        ctx.rectangle(ex - 95, top + 40, 190, 200); ctx.fill()
    ctx.restore()
    setc(ctx, '#9FC4D8', 0.12); ctx.set_line_width(3)                # rim of hallway light on the easels
    for ex, top in ((160, 860), (700, 900)):
        ctx.move_to(ex - 95, top + 40); ctx.line_to(ex + 95, top + 40); ctx.stroke()
    # foreground: table leg + cabinet edge on the left
    vgrad(ctx, 0, 0, 120, H, '#07090D', '#030405')
    setc(ctx, '#0B0E14'); ctx.rectangle(120, 1250, 38, 670); ctx.fill()
    setc(ctx, '#9FC4D8', 0.10); ctx.rectangle(154, 1250, 4, 670); ctx.fill()
    # foreground: the kiln's side, right
    kx = 760 + 120 * ease(push)
    g = cairo.LinearGradient(kx, 0, kx + 520, 0)
    g.add_color_stop_rgb(0, 0.16, 0.18, 0.21); g.add_color_stop_rgb(0.25, 0.26, 0.29, 0.33); g.add_color_stop_rgb(1, 0.05, 0.06, 0.07)
    ctx.save()
    ctx.move_to(kx + 30, 560); ctx.line_to(W + 10, 540); ctx.line_to(W + 10, 1700); ctx.line_to(kx + 30, 1700)
    ctx.curve_to(kx - 10, 1500, kx - 10, 760, kx + 30, 560); ctx.close_path()
    ctx.set_source(g); ctx.fill()
    ctx.restore()
    setc(ctx, '#000000', 0.45); ctx.set_line_width(7)
    for k in range(5):
        yy = 680 + k * 220
        ctx.move_to(kx + 5, yy); ctx.curve_to(kx + 120, yy - 18, W - 100, yy - 24, W + 10, yy - 22); ctx.stroke()
    setc(ctx, '#A8CAD9', 0.35); ctx.set_line_width(4)                # rim light on the kiln's edge
    ctx.move_to(kx + 30, 560); ctx.curve_to(kx - 10, 760, kx - 10, 1500, kx + 30, 1700); ctx.stroke()
    setc(ctx, '#0A0C10'); ctx.set_line_width(26)
    for lx in (kx + 60, kx + 260):                                   # stand legs
        ctx.move_to(lx, 1690); ctx.line_to(lx - 10, H); ctx.stroke()
    setc(ctx, '#2A1D08'); rrect(ctx, kx + 150, 980, 60, 40, 8); ctx.fill()       # warning label, unreadable in the dark
    setc(ctx, '#F2D23C', 0.25); poly(ctx, [(kx + 165, 1012), (kx + 195, 1012), (kx + 180, 988)]); ctx.fill()
    # bottom: the floor right under us, darker
    g = cairo.LinearGradient(0, 1500, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.6)
    ctx.rectangle(0, 1500, W, H - 1500); ctx.set_source(g); ctx.fill()


def _hand_on_turn(ctx, s=1.0, skin=YOU_SKIN, sleeve=YOU_SLEEVE, dark=1.0, cuff='#7A2424'):
    """your right hand pinching a thumb-turn at the origin: fingers curled over it from the right, back of the hand
    toward you, wrist and hoodie sleeve going off to the lower right. Drawn around (0, 0) = the knob centre."""
    ctx.save(); ctx.scale(s, s)
    shade = '#9A6844'
    # sleeve + forearm
    setc(ctx, sleeve); poly(ctx, [(170, 120), (300, 40), (760, 700), (560, 900)]); ctx.fill()
    setc(ctx, '#000000', 0.25); poly(ctx, [(300, 40), (760, 700), (700, 760), (260, 90)]); ctx.fill()
    setc(ctx, cuff); ctx.set_line_width(10); ctx.move_to(170, 120); ctx.line_to(300, 40); ctx.stroke()   # cuff
    setc(ctx, skin); poly(ctx, [(120, 40), (250, -30), (310, 40), (180, 125)]); ctx.fill()                     # wrist
    # back of the hand
    setc(ctx, skin); rrect(ctx, 30, -120, 210, 200, 70); ctx.fill()
    setc(ctx, shade, 0.5); ctx.set_line_width(5)
    for k in range(3):                                                   # tendons
        ctx.move_to(200, -10 + k * 22); ctx.line_to(80, -70 + k * 36); ctx.stroke()
    # four curled fingers lying over the knob, tips on its far side
    for k, (fy, fl) in enumerate(((-108, 150), (-62, 165), (-16, 160), (30, 135))):
        setc(ctx, skin); rrect(ctx, 60 - fl, fy, fl + 20, 44, 22); ctx.fill()
        setc(ctx, shade, 0.55); ctx.set_line_width(4)
        ctx.move_to(60 - fl * 0.45, fy + 8); ctx.line_to(60 - fl * 0.45, fy + 36); ctx.stroke()   # knuckle crease
        setc(ctx, '#E9C2A2', 0.8); rrect(ctx, 60 - fl + 6, fy + 8, 26, 26, 10); ctx.fill()           # nail
        setc(ctx, '#000000', 0.18); ctx.rectangle(60 - fl + 20, fy + 40, fl - 20, 4); ctx.fill()     # gap shadow
    # thumb underneath, its tip showing below the knob
    setc(ctx, skin); ctx.save(); ctx.translate(40, 70); ctx.rotate(0.35)
    rrect(ctx, -120, -22, 150, 50, 25); ctx.fill()
    setc(ctx, '#E9C2A2', 0.8); rrect(ctx, -112, -12, 30, 30, 11); ctx.fill()
    ctx.restore()
    if dark > 0:                                                         # cold light from the door gap, right side
        setc(ctx, '#050A16', 0.45 * dark); ctx.rectangle(-200, -200, 1000, 1200); ctx.fill()
    ctx.restore()


def deadbolt_close(ctx, t, turn=1.0, hand=0.0, tremble=0.0, dark=1.0, gap_light=1.0, red=0.0, tone=None, who='you', lever=0.0):
    """extreme close on the inside of the door: the deadbolt's thumb-turn (turn 0 horizontal/unlocked .. 1 vertical/
    locked) above the lever. hand 0..1 = your hand comes in from the lower right and grips the thumb-turn (it turns
    with it); tremble = small shake; the latch edge on the right shows a sliver of hallway light."""
    g = cairo.LinearGradient(0, 0, W, 0)
    if tone:                                                       # Part 5: a painted steel door (nurse's office)
        r_, g_, b_ = tone
        g.add_color_stop_rgb(0, r_ * 0.8, g_ * 0.8, b_ * 0.8); g.add_color_stop_rgb(1, r_, g_, b_)
    else:
        g.add_color_stop_rgb(0, 0.40, 0.29, 0.20); g.add_color_stop_rgb(1, 0.52, 0.38, 0.26)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    if not tone:
        setc(ctx, '#000000', 0.10)
        for k in range(12):
            ctx.rectangle(0, 60 + k * 160 + 30 * math.sin(k * 1.7), W, 4); ctx.fill()
    # latch edge + frame + light gap on the right
    setc(ctx, '#2E2A26'); ctx.rectangle(925, 0, 155, H); ctx.fill()
    vgrad(ctx, 905, 0, 22, H, '#DDEBF2', '#9FB4C0')
    if red > 0:
        setc(ctx, '#FF2A2A', 0.3 * red); ctx.rectangle(905, 0, 22, H); ctx.fill()
    setc(ctx, '#4E5862'); ctx.rectangle(927, 0, 153, H); ctx.fill()
    tx, ty = 540, 760
    # deadbolt rose + thumb-turn
    setc(ctx, '#000000', 0.35); circle(ctx, tx + 14, ty + 18, 150); ctx.fill()
    rg = cairo.RadialGradient(tx - 50, ty - 60, 20, tx, ty, 150)
    rg.add_color_stop_rgb(0, 0.86, 0.88, 0.90); rg.add_color_stop_rgb(1, 0.55, 0.59, 0.63)
    circle(ctx, tx, ty, 150); ctx.set_source(rg); ctx.fill()
    setc(ctx, '#3E444A', 0.5); ctx.set_line_width(4); circle(ctx, tx, ty, 150); ctx.stroke()
    ang = (1 - turn) * math.pi / 2
    ox, oy = (math.sin(t * 41) * 4 + math.sin(t * 67) * 2) * tremble, math.cos(t * 53) * 3 * tremble
    ctx.save(); ctx.translate(tx + ox * 0.3, ty + oy * 0.3); ctx.rotate(ang)
    setc(ctx, '#000000', 0.35); rrect(ctx, -36 + 10, -130 + 14, 72, 260, 34); ctx.fill()
    kg = cairo.LinearGradient(-36, 0, 36, 0)
    kg.add_color_stop_rgb(0, 0.52, 0.56, 0.60); kg.add_color_stop_rgb(0.4, 0.90, 0.92, 0.94); kg.add_color_stop_rgb(1, 0.45, 0.49, 0.53)
    rrect(ctx, -36, -130, 72, 260, 34); ctx.set_source(kg); ctx.fill()
    ctx.restore()
    # lever below
    lx, ly = 600, 1290
    setc(ctx, '#000000', 0.35); circle(ctx, lx + 14, ly + 18, 120); ctx.fill()
    circle(ctx, lx, ly, 120); ctx.set_source(rg); ctx.fill()
    ctx.save(); ctx.translate(lx, ly); ctx.rotate(-0.38 * ease(lever)); ctx.translate(-lx, -ly)   # Part 6: lever pressed down
    lg = cairo.LinearGradient(0, ly - 40, 0, ly + 40)
    lg.add_color_stop_rgb(0, 0.92, 0.94, 0.95); lg.add_color_stop_rgb(1, 0.50, 0.54, 0.58)
    setc(ctx, '#000000', 0.35); rrect(ctx, 40, ly - 22, 600, 90, 44); ctx.fill()
    rrect(ctx, 30, ly - 40, 610, 84, 42); ctx.set_source(lg); ctx.fill()
    ctx.restore()
    # the hand
    if hand > 0:
        hx = lerp(tx + 700, tx + ox, ease_out(hand)); hy = lerp(ty + 700, ty + oy, ease_out(hand))
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang)
        if who == 'jayden':
            _hand_on_turn(ctx, 1.25, skin=LOOKS['jayden']['skin'], sleeve=HOODIE, dark=0.0, cuff=LOOKS['jayden']['jacket_dark'])
        elif who == 'corner':                                      # Part 6: the corner kid's gray, too-still hand
            _hand_on_turn(ctx, 1.32, skin='#A9A6A0', sleeve=LOOKS['corner']['jacket'], dark=0.0, cuff=LOOKS['corner']['jacket_dark'])
        else:
            _hand_on_turn(ctx, 1.25, dark=0.0)
        ctx.restore()
    if dark > 0:
        setc(ctx, '#050A16', 0.62 * dark); ctx.rectangle(0, 0, W, H); ctx.fill()
        g = cairo.LinearGradient(905, 0, 300, 0)                       # cold light raking from the gap
        g.add_color_stop_rgba(0, 0.75, 0.86, 0.92, 0.22 * gap_light * dark); g.add_color_stop_rgba(1, 0.75, 0.86, 0.92, 0.0)
        ctx.rectangle(0, 0, 927, H); ctx.set_source(g); ctx.fill()
        setc(ctx, '#E6F2F8', 0.9 * gap_light); ctx.rectangle(905, 0, 22, H); ctx.fill()
        if red > 0:
            setc(ctx, '#FF2A2A', 0.35 * red); ctx.rectangle(905, 0, 22, H); ctx.fill()


def light_switch(ctx, t, flip=0.0, finger=0.0):
    """close on the wall switch beside the door; finger 0..1 = your index finger comes down from the upper right
    and pushes the toggle (flip 0 = ON/up .. 1 = OFF/down). The room goes dark as it flips."""
    _cinder_wall(ctx, 0, 0, W, H, '#CFC8B9')
    glow(ctx, 540, 400, 900, '#FFF6E0', 0.18)
    px, py, pw, ph = 380, 640, 320, 520
    setc(ctx, '#000000', 0.28); rrect(ctx, px + 16, py + 22, pw, ph, 26); ctx.fill()
    vgrad(ctx, px, py, pw, ph, '#F3EEE2', '#DDD5C2'); rrect(ctx, px, py, pw, ph, 26)
    setc(ctx, '#BFB7A3'); ctx.set_line_width(4); rrect(ctx, px, py, pw, ph, 26); ctx.stroke()
    for sy in (py + 50, py + ph - 50):                                   # screws
        setc(ctx, '#B9B2A0'); circle(ctx, px + pw / 2, sy, 14); ctx.fill()
        setc(ctx, '#8F8876'); ctx.set_line_width(4); ctx.move_to(px + pw / 2 - 9, sy); ctx.line_to(px + pw / 2 + 9, sy); ctx.stroke()
    setc(ctx, '#CFC7B3'); rrect(ctx, px + 110, py + 150, 100, 220, 14); ctx.fill()
    u = ease(flip)
    ty_ = lerp(py + 150, py + 270, u)
    setc(ctx, '#000000', 0.25); rrect(ctx, px + 122, ty_ + 18, 76, 100, 12); ctx.fill()
    setc(ctx, '#FBF8F0'); rrect(ctx, px + 118, ty_ + (0 if u < 0.5 else 4), 84, 100, 14); ctx.fill()
    if finger > 0:
        # your hand comes in from the right, index finger pointing left, pressing the top of the toggle down
        tip_x = lerp(W + 520, px + 168, ease_out(finger))
        tip_y = ty_ + 18
        ctx.save()
        setc(ctx, YOU_SLEEVE); rrect(ctx, tip_x + 330, tip_y - 70, 900, 260, 60); ctx.fill()           # sleeve
        setc(ctx, '#7A2424'); ctx.rectangle(tip_x + 330, tip_y - 70, 18, 260); ctx.fill()               # cuff
        setc(ctx, YOU_SKIN); rrect(ctx, tip_x + 130, tip_y - 50, 230, 210, 80); ctx.fill()             # back of hand
        rrect(ctx, tip_x - 8, tip_y - 30, 190, 60, 30); ctx.fill()                                      # index finger
        setc(ctx, '#E9C2A2', 0.85); rrect(ctx, tip_x + 2, tip_y - 22, 42, 40, 14); ctx.fill()           # nail
        setc(ctx, '#9A6844', 0.5); ctx.set_line_width(4)
        ctx.move_to(tip_x + 92, tip_y - 24); ctx.line_to(tip_x + 92, tip_y + 22); ctx.stroke()          # knuckle crease
        for k in range(3):                                                                              # curled fingers
            setc(ctx, YOU_SKIN); rrect(ctx, tip_x + 95, tip_y + 32 + k * 42, 120, 46, 23); ctx.fill()
            setc(ctx, '#9A6844', 0.35); ctx.rectangle(tip_x + 110, tip_y + 74 + k * 42, 100, 3); ctx.fill()
        setc(ctx, YOU_SKIN); ctx.save(); ctx.translate(tip_x + 170, tip_y - 40); ctx.rotate(-0.5)       # thumb
        rrect(ctx, -60, -26, 130, 50, 25); ctx.fill(); ctx.restore()
        ctx.restore()
    if flip > 0:
        setc(ctx, '#050A16', 0.7 * ease(prog(flip, 0.55, 1.0))); ctx.rectangle(0, 0, W, H); ctx.fill()


# ---------------------------------------------------------------- Part 2 additions
JW = (300, 110, 480, 1700)               # jayden_window: the narrow window on screen (x, y, w, h)


def _hall_close(ctx, x, y, w, h, t, red=0.0):
    """the hallway right behind the glass, out of focus: big soft lockers, a ceiling light, cold emergency light"""
    vgrad(ctx, x, y, w, h, '#4D6573', '#22323C')
    for k in range(-1, 5):                                      # lockers, blurred (soft edges = low contrast)
        lx = x + k * 170 - 40
        setc(ctx, '#3C5260', 0.9); rrect(ctx, lx, y + h * 0.36, 150, h * 0.62, 18); ctx.fill()
        setc(ctx, '#2C3E49', 0.8); rrect(ctx, lx + 20, y + h * 0.42, 110, 16, 8); ctx.fill()
        setc(ctx, '#5B7383', 0.35); rrect(ctx, lx + 6, y + h * 0.36, 8, h * 0.62, 4); ctx.fill()
    glow(ctx, x + w * 0.5, y - 40, w * 1.1, '#CFEAF5', 0.45)      # ceiling light above him
    if red > 0:
        pulse = 0.6 + 0.4 * math.sin(t * 2 * math.pi * 1.2)
        setc(ctx, '#FF2020', 0.26 * red * pulse); ctx.rectangle(x, y, w, h); ctx.fill()


def _scratched_arm(ctx, t, a):
    """Jayden lifts his forearm to the glass: hoodie sleeve pushed up, three thin scratches (no blood)"""
    if a <= 0:
        return
    dy = (1 - ease_out(a)) * 800
    ctx.save(); ctx.translate(0, dy)
    sk = LOOKS['jayden']['skin']
    sk_d = _darken(sk, 0.78)
    # pushed-up sleeve (darker yellow, outlined so it reads against his chest)
    thick_line(ctx, (40, 2080), (300, 1700), 236, (0, 0, 0, 0.35))
    thick_line(ctx, (40, 2080), (300, 1700), 220, LOOKS['jayden']['jacket_dark'])
    setc(ctx, '#7E6418'); ctx.set_line_width(10)
    for k in range(3):                                                                # bunched folds
        ctx.move_to(170 + k * 45, 1960 - k * 75); ctx.curve_to(230 + k * 45, 1990 - k * 75, 300 + k * 45, 1975 - k * 75, 350 + k * 45, 1930 - k * 75); ctx.stroke()
    # forearm: tapers from the elbow to the wrist
    ctx.move_to(240, 1650); ctx.line_to(360, 1760); ctx.line_to(640, 1395); ctx.line_to(560, 1330); ctx.close_path()
    setc(ctx, sk); ctx.fill()
    thick_line(ctx, (300, 1705), (600, 1362), 120, sk)
    thick_line(ctx, (345, 1745), (625, 1395), 26, sk_d)                                # underside shade
    # fist, knuckles toward us
    setc(ctx, sk); rrect(ctx, 560, 1180, 170, 170, 60); ctx.fill()
    setc(ctx, sk_d)
    for k in range(4):
        rrect(ctx, 572 + k * 38, 1188, 34, 70, 16); ctx.fill()
    setc(ctx, sk)
    for k in range(4):
        rrect(ctx, 575 + k * 38, 1192, 28, 60, 13); ctx.fill()
    setc(ctx, sk_d); rrect(ctx, 548, 1265, 90, 44, 22); ctx.fill()                     # thumb across
    setc(ctx, sk); rrect(ctx, 552, 1268, 82, 36, 18); ctx.fill()
    # the scratch: three thin pale lines across the forearm (no blood)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(3):
        ox = k * 30
        for col, wdt in (('#E7B7A6', 11), ('#7A3A2C', 4)):
            setc(ctx, col, 0.9); ctx.set_line_width(wdt)
            ctx.move_to(360 + ox, 1600 + ox * 0.4); ctx.curve_to(400 + ox, 1585, 440 + ox, 1560, 500 + ox, 1505 - ox * 0.1); ctx.stroke()
    ctx.restore()


def jayden_window(ctx, t, cry=1.0, arm=0.0, talk=0.0, look=(0.0, 0.0), lean=0.0, fog=0.0, red=0.0, glance_up=0.0,
                  sway=1.0, wipe=0.0, bg=None, door_tone=None, palms=0.0, shout=0.0):
    """POV with your face at the door's narrow wired-glass window: Jayden on the other side, close, lit by the
    hallway. cry = wet eyes + tear streaks; arm 0..1 = he lifts his scratched forearm; talk = mouth moves;
    look = his pupils; lean 0..1 = he comes closer; fog = your breath fogging the glass; red = alarm in the hall;
    glance_up 0..1 = he looks up at the speaker.
    Part 4: bg = fn(ctx, x, y, w, h, t) draws what is behind the glass instead of the hallway (e.g. nurse_room_bg);
    door_tone = (r, g, b) base colour of the door around the window; palms 0..1 = his palms slap the glass
    (they jolt with it); shout 0..1 = mouth wide open, brows hard."""
    wx, wy, ww, wh = JW
    # the door around the window, from the dark room
    g = cairo.LinearGradient(0, 0, W, 0)
    if door_tone:
        r_, g_, b_ = door_tone
        g.add_color_stop_rgb(0, r_ * 0.7, g_ * 0.7, b_ * 0.7); g.add_color_stop_rgb(0.5, r_, g_, b_); g.add_color_stop_rgb(1, r_ * 0.6, g_ * 0.6, b_ * 0.6)
    else:
        g.add_color_stop_rgb(0, 0.07, 0.05, 0.04); g.add_color_stop_rgb(0.5, 0.11, 0.08, 0.06); g.add_color_stop_rgb(1, 0.06, 0.045, 0.035)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    setc(ctx, '#000000', 0.25)
    for k in range(12):
        ctx.rectangle(0, 40 + k * 170 + 30 * math.sin(k * 1.3), W, 4); ctx.fill()
    setc(ctx, '#2A2F36'); ctx.rectangle(wx - 40, wy - 40, ww + 80, wh + 80); ctx.fill()     # steel window frame
    setc(ctx, '#7FA0B2', 0.25); ctx.rectangle(wx - 40, wy - 40, ww + 80, 6); ctx.fill()
    # behind the glass
    ctx.save(); ctx.rectangle(wx, wy, ww, wh); ctx.clip()
    if bg is None:
        _hall_close(ctx, wx - 60, wy, ww + 120, wh, t, red)
    else:
        bg(ctx, wx - 60, wy, ww + 120, wh, t)
    s = 2.35 * (1 + 0.28 * ease(lean))
    R = 70 * s
    hx = 540 + sway * 10 * math.sin(t * 0.9)
    hy = 760 + 30 * ease(lean) + 14 * math.sin(t * 1.7) * sway
    tilt = -0.10 * ease(glance_up) + 0.03 * math.sin(t * 1.1) * sway
    jk, jd = HOODIE, LOOKS['jayden']['jacket_dark']
    setc(ctx, jd); ellipse(ctx, hx, hy + R * 1.05, R * 1.15, R * 0.5); ctx.fill()            # hood bunched behind
    ctx.move_to(hx - R * 0.55, hy + R * 0.95)                                                # shoulders: one smooth shape
    ctx.curve_to(hx - R * 1.4, hy + R * 1.0, hx - R * 2.2, hy + R * 1.3, hx - R * 2.5, hy + R * 2.2)
    ctx.line_to(hx - R * 2.6, hy + R * 8); ctx.line_to(hx + R * 2.6, hy + R * 8); ctx.line_to(hx + R * 2.5, hy + R * 2.2)
    ctx.curve_to(hx + R * 2.2, hy + R * 1.3, hx + R * 1.4, hy + R * 1.0, hx + R * 0.55, hy + R * 0.95)
    ctx.close_path(); setc(ctx, jk); ctx.fill()
    g2 = cairo.LinearGradient(hx - R * 2.5, 0, hx + R * 2.5, 0)                              # soft side shading
    g2.add_color_stop_rgba(0, 0, 0, 0, 0.35); g2.add_color_stop_rgba(0.3, 0, 0, 0, 0.0)
    g2.add_color_stop_rgba(0.7, 0, 0, 0, 0.0); g2.add_color_stop_rgba(1, 0, 0, 0, 0.35)
    ctx.rectangle(hx - R * 2.6, hy + R * 0.9, R * 5.2, R * 8); ctx.set_source(g2); ctx.fill()
    setc(ctx, jd); ctx.set_line_width(R * 0.22)                                              # hood rim around the neck
    ctx.save(); ctx.translate(hx, hy + R * 1.1); ctx.scale(1, 0.38); ctx.arc(0, 0, R * 0.85, 0.05 * math.pi, 0.95 * math.pi); ctx.restore(); ctx.stroke()
    setc(ctx, _darken(LOOKS['jayden']['skin'], 0.82)); ctx.rectangle(hx - R * 0.3, hy + R * 0.6, R * 0.6, R * 0.55); ctx.fill()  # neck
    setc(ctx, '#E9EEF2', 0.8); ctx.set_line_width(R * 0.06)                                 # drawstrings
    ctx.move_to(hx - R * 0.35, hy + R * 1.45); ctx.line_to(hx - R * 0.42, hy + R * 2.8); ctx.stroke()
    ctx.move_to(hx + R * 0.35, hy + R * 1.45); ctx.line_to(hx + R * 0.42, hy + R * 2.8); ctx.stroke()
    pose = default_pose()
    lk = (look[0], look[1] - 0.9 * ease(glance_up))
    pose.update(tilt=tilt, brow=min(1.0, 0.9 * cry + 0.3 * ease(glance_up) + 0.6 * shout),
                mouth=max(talk_at(t, talk > 0) * talk, shout * (0.75 + 0.25 * abs(math.sin(t * 11)))),
                look=lk, blink=blink_at(t, 2, 3.1))
    draw_head(ctx, hx, hy, s, LOOKS['jayden'], pose, 0)
    if cry > 0:                                                    # red-rimmed eyes, tear streaks, a drop sliding
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(tilt)
        er = R * 0.2
        for side in (-1, 1):
            ex, ey = side * R * 0.36, -R * 0.02
            setc(ctx, '#C9605A', 0.45 * cry); ctx.set_line_width(R * 0.035)
            ctx.arc(ex, ey + er * 0.15, er * 1.08, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke(); ctx.new_path()
            setc(ctx, '#DFF1FA', 0.75 * cry)                       # wet glint on the lower lid
            ellipse(ctx, ex + side * er * 0.25, ey + er * 0.95, er * 0.45, er * 0.12); ctx.fill()
            setc(ctx, '#D7EDF8', 0.45 * cry); ctx.set_line_width(R * 0.04); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(ex + side * er * 0.3, ey + er * 1.05)
            ctx.curve_to(ex + side * er * 0.4, ey + R * 0.3, ex + side * er * 0.2, ey + R * 0.45, ex + side * er * 0.5, ey + R * 0.62)
            ctx.stroke()
            ph = ((t * 0.45 + (0.5 if side > 0 else 0)) % 1)
            setc(ctx, '#F2FAFF', 0.9 * cry * (1 - ph))
            ellipse(ctx, ex + side * er * (0.3 + 0.2 * ph), ey + er * 1.05 + ph * R * 0.55, R * 0.04, R * 0.06); ctx.fill()
        ctx.restore()
    _scratched_arm(ctx, t, arm)
    if palms > 0:
        _glass_palms(ctx, t, hx, hy, R, palms)
    # cold hallway light on him, rim from above (a lit room behind him: warmer and lighter)
    if bg is None:
        setc(ctx, '#1C3442', 0.30); ctx.rectangle(wx, wy, ww, wh); ctx.fill()
        glow(ctx, hx, hy - R * 1.3, R * 1.6, '#CFEAF5', 0.22)
    else:
        setc(ctx, '#2A3238', 0.12); ctx.rectangle(wx, wy, ww, wh); ctx.fill()
        glow(ctx, hx, hy - R * 1.3, R * 1.6, '#FFF6E6', 0.18)
    if red > 0:
        pulse = 0.6 + 0.4 * math.sin(t * 2 * math.pi * 1.2)
        setc(ctx, '#FF2020', 0.16 * red * pulse); ctx.rectangle(wx, wy, ww, wh); ctx.fill()
    # the glass: wire mesh, reflection, your breath
    setc(ctx, '#000000', 0.38 if bg is None else 0.2); ctx.set_line_width(4)
    for k in range(1, 12):
        ctx.move_to(wx, wy + k * wh / 12); ctx.line_to(wx + ww, wy + k * wh / 12); ctx.stroke()
    for k in range(1, 4):
        ctx.move_to(wx + k * ww / 4, wy); ctx.line_to(wx + k * ww / 4, wy + wh); ctx.stroke()
    gg = cairo.LinearGradient(wx, wy, wx + ww, wy + wh)
    gg.add_color_stop_rgba(0, 1, 1, 1, 0.10); gg.add_color_stop_rgba(0.4, 1, 1, 1, 0.0); gg.add_color_stop_rgba(0.55, 1, 1, 1, 0.07)
    gg.add_color_stop_rgba(0.62, 1, 1, 1, 0.0)
    ctx.rectangle(wx, wy, ww, wh); ctx.set_source(gg); ctx.fill()
    if fog > 0:
        pulse = 0.75 + 0.25 * math.sin(t * 2 * math.pi * 0.45)
        glow(ctx, 540, 1250, 330, '#E8F2F8', 0.55 * fog * pulse)
        glow(ctx, 540, 1250, 170, '#FFFFFF', 0.25 * fog * pulse)
    ctx.restore()
    # spill of hallway light onto the door around the window
    glow(ctx, wx + ww / 2, wy + wh / 2, 900, '#9FC4D8', 0.08)


def lake_memory(ctx, t, fall=0.0, laugh=1.0):
    """last summer, your birthday at the lake: a wooden dock at sunset, balloons on the post, you laughing,
    Jayden reaching as his phone flips into the water (fall 0..1: in the air .. splash)."""
    hor = 900
    vgrad(ctx, 0, 0, W, hor, '#F2A35E', '#FBD9A0')
    glow(ctx, 760, hor - 40, 420, '#FFF1C8', 0.8)
    setc(ctx, '#FFE7B0'); circle(ctx, 760, hor - 40, 70); ctx.fill()
    setc(ctx, '#5E6B4A')                                            # far treeline
    for k in range(24):
        x = k * 50 - 20
        ellipse(ctx, x, hor - 30 - 25 * abs(math.sin(k * 1.9)), 46, 70 + 30 * abs(math.sin(k * 2.7))); ctx.fill()
    ctx.rectangle(0, hor - 40, W, 40); ctx.fill()
    vgrad(ctx, 0, hor, W, H - hor, '#D98C55', '#3E5A6B')
    for k in range(30):                                             # sun glitter on the water
        yy = hor + 20 + k * 30
        w_ = 160 - k * 3 + 30 * math.sin(t * 3 + k)
        setc(ctx, '#FFE6B5', 0.35 - k * 0.01); rrect(ctx, 760 - w_ / 2 + 20 * math.sin(k * 1.3 + t), yy, w_, 6, 3); ctx.fill()
    # the dock, from the lower left into the lake
    setc(ctx, '#6B4A2E'); poly(ctx, [(-40, H), (520, H), (430, 1250), (130, 1250)]); ctx.fill()
    setc(ctx, '#4E3420', 0.8); ctx.set_line_width(4)
    for k in range(12):
        yy = 1250 + (k ** 1.35) * 22
        ctx.move_to(0, yy); ctx.line_to(560, yy); ctx.stroke()
    setc(ctx, '#3E2A1A'); ctx.rectangle(120, 1250, 320, 26); ctx.fill()
    for px_ in (130, 420):                                          # posts
        setc(ctx, '#4E3420'); ctx.rectangle(px_ - 14, 1060, 28, 230); ctx.fill()
    for k, (bx, by, c) in enumerate(((60, 700, '#E63946'), (150, 640, '#4CC9F0'), (230, 720, '#FFD166'))):   # balloons
        setc(ctx, '#FFFFFF', 0.7); ctx.set_line_width(2); ctx.move_to(130, 1070)
        ctx.curve_to(120, 950, bx + 10 * math.sin(t * 2 + k), by + 160, bx + 6 * math.sin(t * 2 + k), by + 70); ctx.stroke()
        setc(ctx, c); ellipse(ctx, bx + 6 * math.sin(t * 2 + k), by, 52, 64); ctx.fill()
        setc(ctx, '#FFFFFF', 0.45); ellipse(ctx, bx - 16 + 6 * math.sin(t * 2 + k), by - 22, 12, 18); ctx.fill()
    # you (laughing) and Jayden (reaching for it) at the end of the dock
    you = default_pose(); you.update(smile=1.0 * laugh, mouth=0.4 + 0.3 * abs(math.sin(t * 9)) * laugh, arm_f=0.4,
                                     elbow_f=1.6, arm_b=0.1, tilt=0.08 * math.sin(t * 9) * laugh)
    draw_character(ctx, 230, 1250, 0.95, 'you', you, facing=1)
    jay = default_pose(); jay.update(arm_f=1.7, elbow_f=0.1, arm_b=1.2, elbow_b=0.4, mouth=0.7, brow=0.6, lean=0.15)
    draw_character(ctx, 400, 1250, 0.95, 'jayden', jay, facing=1)
    # the phone, flipping through the air into the water
    u = clamp(fall)
    if u < 0.75:
        k = u / 0.75
        px_, py_ = lerp(560, 760, k), 1010 - 260 * math.sin(k * math.pi) + 240 * k
        ctx.save(); ctx.translate(px_, py_); ctx.rotate(k * 9)
        setc(ctx, '#1B1E25'); rrect(ctx, -22, -40, 44, 80, 8); ctx.fill()
        setc(ctx, '#8DB8FF', 0.9); rrect(ctx, -17, -34, 34, 68, 5); ctx.fill()
        ctx.restore()
    else:
        k = (u - 0.75) / 0.25
        for r in range(3):
            rr = 30 + (k * 160 + r * 40)
            setc(ctx, '#FFF4DE', 0.7 * (1 - k) * (1 - r * 0.25)); ctx.set_line_width(6)
            ctx.save(); ctx.translate(760, 1250); ctx.scale(1, 0.3); circle(ctx, 0, 0, rr); ctx.restore(); ctx.stroke()
        for d in range(7):                                          # droplets
            a_ = math.pi * (0.15 + 0.7 * d / 6)
            dx, dy = math.cos(a_) * 120 * k, -math.sin(a_) * 200 * k + 260 * k * k
            setc(ctx, '#FFF4DE', 0.85 * (1 - k)); circle(ctx, 760 + dx, 1240 + dy, 9); ctx.fill()


# ---------------------------------------------------------------- Part 3 additions
GAP = (760, 1200)                        # under_door: the strip under the door on screen (top, bottom)


def _sneaker_front(ctx, cx, by, s, a=1.0, tremble=0.0, t=0.0):
    """Jayden's white sneaker seen from the front (toe toward us), with the pants hem above. by = sole bottom."""
    ox = tremble * 3 * math.sin(t * 47 + cx)
    ctx.save(); ctx.translate(cx + ox, by); ctx.scale(s, s)
    setc(ctx, LOOKS['jayden']['pants'], a); rrect(ctx, -70, -560, 140, 470, 20); ctx.fill()          # leg + hem
    setc(ctx, '#000000', 0.35 * a); ctx.rectangle(-70, -110, 140, 12); ctx.fill()
    setc(ctx, '#BFC6CC', a); rrect(ctx, -46, -140, 92, 60, 18); ctx.fill()                            # ankle sock
    setc(ctx, '#EDEDED', a); rrect(ctx, -86, -112, 172, 104, 46); ctx.fill()                          # upper
    setc(ctx, '#FFFFFF', a); ellipse(ctx, 0, -40, 74, 38); ctx.fill()                                 # toe cap
    setc(ctx, '#A9B1B8', a); ctx.set_line_width(5)
    for k in range(3):                                                                               # laces
        ctx.move_to(-26, -96 + k * 16); ctx.line_to(26, -96 + k * 16); ctx.stroke()
    setc(ctx, '#8E979F', a); rrect(ctx, -92, -26, 184, 26, 12); ctx.fill()                            # sole
    setc(ctx, '#000000', 0.5 * a); ellipse(ctx, 0, 2, 110, 10); ctx.fill()                            # contact shadow
    ctx.restore()


def _gray_foot(ctx, hx, by, s, a=1.0, curl=0.0, t=0.0, shade=0.0):
    """a bare, gray, far-too-long foot in profile (heel at hx, toes pointing right), a bony shin going up out of frame.
    The toes are long like fingers, jointed, pale nails; curl 0..1 = they slowly lift and grip the floor.
    shade darkens it (the foot further back). No blood, no wounds."""
    ctx.save(); ctx.translate(hx, by); ctx.scale(s, s)
    skin = _darken('#8C9398', 1 - 0.25 * shade); sh = _darken('#8C9398', 0.78 - 0.2 * shade); dk = '#41474B'
    setc(ctx, '#000000', 0.45 * a); ellipse(ctx, 170, 4, 300, 14); ctx.fill()                         # contact shadow
    # shin (thin, bony) up into the dark
    setc(ctx, sh, a); poly(ctx, [(-28, -900), (34, -900), (46, -150), (-34, -150)]); ctx.fill()
    setc(ctx, skin, a); poly(ctx, [(-16, -900), (30, -900), (40, -150), (-20, -150)]); ctx.fill()
    setc(ctx, dk, 0.5 * a); ctx.set_line_width(5); ctx.move_to(34, -880); ctx.line_to(42, -170); ctx.stroke()  # shin bone edge
    # the foot: heel, high arch, long top sloping to the toes
    ctx.move_to(-34, -160); ctx.curve_to(-70, -110, -78, -40, -58, -6)
    ctx.curve_to(-40, 4, 10, 2, 40, -2)                                     # heel pad
    ctx.curve_to(80, -24, 130, -26, 170, -6)                                # arch (lifted)
    ctx.line_to(250, -4); ctx.curve_to(250, -40, 220, -60, 170, -78)        # ball of the foot -> top
    ctx.curve_to(110, -100, 70, -130, 44, -165); ctx.close_path()
    setc(ctx, skin, a); ctx.fill()
    setc(ctx, sh, 0.8 * a); ellipse(ctx, -20, -70, 34, 22); ctx.fill()     # ankle bone
    setc(ctx, dk, 0.45 * a); ctx.set_line_width(4)                          # tendons on top
    for k in range(3):
        ctx.move_to(50 + k * 10, -150 + k * 8); ctx.curve_to(110, -110 + k * 10, 170, -80 + k * 12, 230, -40 + k * 12); ctx.stroke()
    # four long toes (far ones first, darker), each three segments with knuckle bumps, bulbous tips
    for k, (dy, tl, dark_) in enumerate(((-58, 190, 0.38), (-42, 225, 0.26), (-26, 245, 0.13), (-10, 225, 0.0))):
        ctx.save(); ctx.translate(226, dy)
        c = ease(curl) * (0.25 + 0.15 * math.sin(t * 1.4 + k))
        col = _darken('#8C9398', 1 - 0.25 * shade - dark_)
        seg = tl / 3
        ctx.rotate(0.08 + 0.02 * k)
        for j in range(3):
            if j:
                ctx.rotate(c if j == 2 else 0.4 * c)
            setc(ctx, '#000000', 0.25 * a); rrect(ctx, -6, -14, seg + 14, 32, 15); ctx.fill()
            setc(ctx, col, a); rrect(ctx, -6, -16, seg + 12, 30, 15); ctx.fill()
            setc(ctx, _darken(col, 1.12), 0.6 * a); ellipse(ctx, seg - 2, -10, 12, 7); ctx.fill()   # knuckle bump
            setc(ctx, dk, 0.5 * a); ctx.rectangle(seg - 1, -2, 3, 10); ctx.fill()                     # joint crease
            ctx.translate(seg, 0)
        setc(ctx, col, a); circle(ctx, 0, -1, 17); ctx.fill()                                         # fat tip
        setc(ctx, '#C3C8CA', 0.85 * a); rrect(ctx, -16, -16, 20, 11, 5); ctx.fill()                  # pale nail
        ctx.restore()
    ctx.restore()


def under_door(ctx, t, jay=1.0, second=0.0, shake=0.0, curl=0.0, red=0.0):
    """POV lying flat on the floor, cheek on the tiles, looking through the gap under the door: the bottom of the dark
    door above, the lit hallway floor in the strip (GAP), Jayden's sneakers right at the door (cut off by the door
    edge), and with second 0..1 a pair of bare gray feet (profile, toes far too long) standing right behind him.
    shake = his feet tremble; curl = the gray toes grip; red = alarm in the hall."""
    gt, gb = GAP
    # hallway floor seen through the gap
    vgrad(ctx, 0, gt, W, gb - gt, '#A3B8C4', '#E6F0F4')
    setc(ctx, '#7E93A0', 0.4); ctx.set_line_width(3)
    for k in range(-12, 20):                                         # tile seams converging to the far end
        ctx.move_to(540 + k * 26, gt); ctx.line_to(540 + k * 230, gb); ctx.stroke()
    for k in range(7):
        yy = gt + (k + 1) ** 1.8 * 8
        ctx.move_to(0, yy); ctx.line_to(W, yy); ctx.stroke()
    setc(ctx, '#4F6876', 0.7); ctx.rectangle(0, gt, W, 40); ctx.fill()                 # far lockers' bases
    glow(ctx, 540, gt + 60, 760, '#FFFFFF', 0.35)
    if second > 0:
        a2 = ease(second)
        _gray_foot(ctx, 520, 1005, 0.52, a2, curl, t + 0.7, shade=1.0)                 # far foot
        _gray_foot(ctx, 425, 1030, 0.6, a2, curl, t)                                   # near foot
    if jay > 0:
        _sneaker_front(ctx, 250, gb - 8, 1.55, jay, shake, t)
        _sneaker_front(ctx, 840, gb - 12, 1.55, jay, shake, t + 0.4)
    if red > 0:
        pulse = 0.6 + 0.4 * math.sin(t * 2 * math.pi * 1.2)
        setc(ctx, '#FF2020', 0.22 * red * pulse); ctx.rectangle(0, gt, W, gb - gt); ctx.fill()
    # the bottom of the door (dark, from inside the dark room) with its kick plate edge
    g = cairo.LinearGradient(0, 0, 0, gt)
    g.add_color_stop_rgb(0, 0.03, 0.025, 0.025); g.add_color_stop_rgb(1, 0.09, 0.08, 0.08)
    ctx.rectangle(0, 0, W, gt); ctx.set_source(g); ctx.fill()
    setc(ctx, '#22272C'); ctx.rectangle(0, gt - 260, W, 260); ctx.fill()               # kick plate
    setc(ctx, '#9FC4D8', 0.4); ctx.rectangle(0, gt - 6, W, 6); ctx.fill()              # rim light on its edge
    setc(ctx, '#9FC4D8', 0.10); ctx.rectangle(0, gt - 260, W, 4); ctx.fill()
    # the room floor right under your face: dark, with the gap's light spilling toward you
    vgrad(ctx, 0, gb, W, H - gb, '#1E262C', '#040506')
    setc(ctx, '#9FC4D8', 0.6); ctx.rectangle(0, gb, W, 4); ctx.fill()                  # threshold edge
    g = cairo.LinearGradient(0, gb, 0, H)
    g.add_color_stop_rgba(0, 0.8, 0.9, 0.95, 0.22); g.add_color_stop_rgba(1, 0.8, 0.9, 0.95, 0.0)
    ctx.rectangle(0, gb, W, H - gb); ctx.set_source(g); ctx.fill()
    setc(ctx, '#000000', 0.35); ctx.set_line_width(4)
    for k in range(-6, 12):
        ctx.move_to(540 + k * 240, gb); ctx.line_to(540 + k * 800, H); ctx.stroke()


def _gray_figure(ctx, cx, top, s, a, reach=0.0, t=0.0, part='all'):
    """the thing: very tall and thin, gray, head bent under the ceiling, a smooth face with two dark hollows,
    one long arm reaching forward-down (reach 0..1) with long fingers. Silhouette-like, no gore."""
    if a <= 0:
        return
    ctx.save(); ctx.translate(cx, top); ctx.scale(s, s)
    body, dk = '#7D858A', '#565D62'
    sway = 6 * math.sin(t * 0.8)
    if part == 'arm':
        _figure_arm(ctx, body, a, reach, sway)
        ctx.restore(); return
    setc(ctx, dk, a)                                                       # torso, narrow, too long
    poly(ctx, [(-105 + sway, 160), (105 + sway, 160), (70, 1300), (-70, 1300)]); ctx.fill()
    setc(ctx, body, a)
    poly(ctx, [(-95 + sway, 165), (70 + sway, 165), (45, 1290), (-60, 1290)]); ctx.fill()
    setc(ctx, '#CFE6F0', 0.35 * a); ctx.set_line_width(5)                  # cold rim light on its edge
    ctx.move_to(-103 + sway, 170); ctx.line_to(-70, 1290); ctx.stroke()
    setc(ctx, dk, a); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND)       # the hanging arm
    ctx.move_to(-100 + sway, 190); ctx.curve_to(-150, 500, -140, 800, -130, 1060); ctx.stroke()
    ctx.save(); ctx.translate(sway, 70); ctx.rotate(0.35 + 0.03 * math.sin(t * 0.6))         # head, tilted hard
    setc(ctx, dk, a); ctx.rectangle(-18, 20, 36, 90); ctx.fill()
    setc(ctx, body, a); ellipse(ctx, 0, -20, 80, 108); ctx.fill()
    setc(ctx, '#CFE6F0', 0.3 * a); ctx.set_line_width(5); ctx.arc(0, -20, 78, math.pi * 1.05, math.pi * 1.6); ctx.stroke(); ctx.new_path()
    setc(ctx, '#000000', 0.18 * a); ellipse(ctx, -46, 10, 18, 40); ctx.fill(); ellipse(ctx, 46, 10, 18, 40); ctx.fill()   # hollow cheeks
    setc(ctx, '#050607', 0.97 * a); ellipse(ctx, -28, -30, 20, 34); ctx.fill(); ellipse(ctx, 28, -30, 20, 34); ctx.fill()
    setc(ctx, '#000000', 0.55 * a); ellipse(ctx, 0, 48, 26, 5); ctx.fill()
    ctx.restore()
    if part == 'all':
        _figure_arm(ctx, body, a, reach, sway)
    ctx.restore()


def _figure_arm(ctx, body, a, reach, sway):
    """the reaching arm in figure-local coords: shoulder -> elbow -> long hand coming down over the viewer's shoulder"""
    u = ease(reach)
    sh = (95 + sway, 200)
    el = (lerp(130, 250, u), lerp(620, 560, u))
    wr = (lerp(60, 150, u), lerp(1000, 900, u))
    setc(ctx, body, a); ctx.set_line_width(24); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(*sh); ctx.line_to(*el); ctx.line_to(*wr); ctx.stroke()
    ang = math.atan2(wr[1] - el[1], wr[0] - el[0])
    ctx.save(); ctx.translate(*wr); ctx.rotate(ang - math.pi / 2)
    setc(ctx, body, a); ellipse(ctx, 0, 30, 34, 48); ctx.fill()
    for k, (fx, fl) in enumerate(((-26, 190), (-9, 230), (9, 225), (26, 180))):
        ctx.save(); ctx.translate(fx, 60); ctx.rotate((k - 1.5) * 0.08)
        setc(ctx, body, a); ctx.set_line_width(10); ctx.move_to(0, 0); ctx.line_to(0, fl * 0.6); ctx.stroke()
        ctx.move_to(0, fl * 0.6); ctx.line_to(4 * (k - 1.5), fl); ctx.stroke()
        ctx.restore()
    ctx.restore()


def kiln_mirror(ctx, t, fig=0.0, reach=0.0, red=0.0):
    """close on the polished steel of the kiln: the dark room behind you reflected and bent by the curved metal --
    you (crouched, staring), the door far back with its lit window, and with fig 0..1 a tall gray figure standing right
    behind you; reach 0..1 = its long hand comes down toward your shoulder."""
    # the reflection (drawn squeezed sideways, like a convex surface)
    vgrad(ctx, 0, 0, W, H, '#1A232D', '#0A0E13')
    ctx.save(); ctx.translate(540, 960); ctx.scale(0.86, 1.0); ctx.translate(-540, -960)
    setc(ctx, '#0E141B'); ctx.rectangle(-200, 1250, W + 400, 700); ctx.fill()                  # floor
    door_unit(ctx, t, 760, 520, 0.42, dark=1.0, red=red, feet=1.0)                             # the door, far back right
    glow(ctx, 760 + 0.42 * DOOR_W / 2, 1120, 300, '#CFE6F0', 0.12)
    _gray_figure(ctx, 290, 230, 1.25, 0.95 * ease(fig), reach, t, part='body')
    # you, close to the steel: head + shoulders, cold rim light, eyes wide
    pose = default_pose(); pose.update(look=(0.0, 0.0), brow=1.0, mouth=0.25, blink=blink_at(t, 5, 3.3))
    yx, yy, ys = 720, 1330, 2.5
    R = 70 * ys
    setc(ctx, LOOKS['you']['jacket_dark']); ctx.move_to(yx - R * 2.4, H + 200)
    ctx.curve_to(yx - R * 2.3, yy + R * 1.3, yx - R * 1.2, yy + R * 0.95, yx, yy + R * 0.95)
    ctx.curve_to(yx + R * 1.2, yy + R * 0.95, yx + R * 2.3, yy + R * 1.3, yx + R * 2.4, H + 200); ctx.close_path(); ctx.fill()
    draw_head(ctx, yx, yy, ys, LOOKS['you'], pose, 0)
    _gray_figure(ctx, 290, 230, 1.25, 0.95 * ease(fig), reach, t, part='arm')
    ctx.restore()
    setc(ctx, '#0B1622', 0.25); ctx.rectangle(0, 0, W, H); ctx.fill()                        # steel tints it all
    # steel: vertical cylinder bands, horizontal rings, a hard highlight
    g = cairo.LinearGradient(0, 0, W, 0)
    for st, a in ((0, 0.55), (0.12, 0.15), (0.3, 0.0), (0.55, 0.05), (0.78, 0.0), (0.9, 0.3), (1, 0.6)):
        g.add_color_stop_rgba(st, 0.02, 0.03, 0.04, a)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    g = cairo.LinearGradient(0, 0, W, 0)
    g.add_color_stop_rgba(0.14, 1, 1, 1, 0.0); g.add_color_stop_rgba(0.19, 0.85, 0.92, 0.96, 0.22); g.add_color_stop_rgba(0.24, 1, 1, 1, 0.0)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    for yy_ in (150, 760, 1700):                                                               # band seams
        setc(ctx, '#05080B', 0.85); ctx.rectangle(0, yy_, W, 22); ctx.fill()
        setc(ctx, '#A8CAD9', 0.25); ctx.rectangle(0, yy_ + 22, W, 3); ctx.fill()
    for k, (px_, py_) in enumerate(((180, 460), (900, 1200))):                                  # peephole plugs
        setc(ctx, '#1A1E22'); circle(ctx, px_, py_, 30); ctx.fill()
        setc(ctx, '#B9B1A2'); circle(ctx, px_, py_, 18); ctx.fill()
    setc(ctx, '#FFFFFF', 0.025)                                                                # brushed-steel streaks
    for k in range(40):
        x = (k * 97) % W
        ctx.rectangle(x, 0, 2, H); ctx.fill()
    if red > 0:
        pulse = 0.6 + 0.4 * math.sin(t * 2 * math.pi * 1.2)
        setc(ctx, '#FF2020', 0.10 * red * pulse); ctx.rectangle(0, 0, W, H); ctx.fill()


# ---------------------------------------------------------------- Part 4 additions
JSKIN = LOOKS['jayden']['skin']
JSKIN_D = _darken(JSKIN, 0.78)


def _glass_palms(ctx, t, hx, hy, R, a):
    """Jayden's two palms slapped flat on the glass either side of his face (skin, lit from his side)"""
    for side in (-1, 1):
        px = hx + side * R * 1.22
        py = hy + R * 0.2 + R * 0.08 * math.sin(t * 9 + side)
        sl = (1 - ease_out(a)) * 600
        ctx.save(); ctx.translate(px, py + sl); ctx.scale(R / 185, R / 185); ctx.rotate(side * 0.18)
        thick_line(ctx, (0, 120), (side * 40, 600), 120, (0.85, 0.66, 0.19, 1.0))       # hoodie sleeve going down
        setc(ctx, JSKIN_D); rrect(ctx, -62, -40, 124, 150, 44); ctx.fill()             # palm (pressed: flat + pale)
        setc(ctx, JSKIN); rrect(ctx, -56, -34, 112, 138, 40); ctx.fill()
        for k, (fx, fl, ang) in enumerate(((-44, 105, -0.22), (-15, 132, -0.07), (15, 136, 0.07), (44, 110, 0.22))):
            ctx.save(); ctx.translate(fx, -26); ctx.rotate(ang)
            setc(ctx, JSKIN_D); rrect(ctx, -16, -fl, 32, fl + 8, 16); ctx.fill()
            setc(ctx, JSKIN); rrect(ctx, -13, -fl + 3, 26, fl + 2, 13); ctx.fill()
            setc(ctx, '#E9C2A2', 0.35); rrect(ctx, -9, -fl + 6, 18, 18, 7); ctx.fill()  # fingertip flattened on glass
            ctx.restore()
        ctx.save(); ctx.translate(-side * 56, 40); ctx.rotate(-side * 0.9)
        setc(ctx, JSKIN); rrect(ctx, -15, -90, 30, 96, 15); ctx.fill(); ctx.restore()   # thumb
        setc(ctx, '#FFFFFF', 0.10); ellipse(ctx, 0, 30, 70, 90); ctx.fill()             # pressure blanch / glass fog
        ctx.restore()


def nurse_room_bg(ctx, x, y, w, h, t):
    """behind the nurse's-office glass: a lit room, pale green walls, a cot with a paper sheet, a cabinet,
    out of focus (soft shapes), warm ceiling light"""
    vgrad(ctx, x, y, w, h, '#DDE6DC', '#B9C6BA')
    glow(ctx, x + w * 0.5, y - 60, w * 1.2, '#FFF8E8', 0.55)
    setc(ctx, '#A9B8AC', 0.9); rrect(ctx, x + w * 0.62, y + h * 0.28, w * 0.5, h * 0.5, 20); ctx.fill()   # cabinet
    setc(ctx, '#93A396', 0.8)
    for k in range(3):
        rrect(ctx, x + w * 0.66, y + h * (0.32 + k * 0.14), w * 0.4, h * 0.1, 14); ctx.fill()
    setc(ctx, '#7E8E86', 0.9); rrect(ctx, x - 30, y + h * 0.6, w * 0.6, h * 0.08, 20); ctx.fill()       # cot
    setc(ctx, '#F4F4EE', 0.9); rrect(ctx, x - 30, y + h * 0.56, w * 0.58, h * 0.05, 16); ctx.fill()     # paper sheet
    setc(ctx, '#C8473F', 0.7); rrect(ctx, x + w * 0.1, y + h * 0.12, 70, 70, 10); ctx.fill()             # first-aid box
    setc(ctx, '#FFFFFF', 0.8); ctx.rectangle(x + w * 0.1 + 28, y + h * 0.12 + 12, 14, 46); ctx.fill()
    ctx.rectangle(x + w * 0.1 + 12, y + h * 0.12 + 28, 46, 14); ctx.fill()


# ------------------------------------------------ the hallway (true perspective)
HV = (540, 860)                         # vanishing point
HK = 460.0                              # px per metre at 1 m
EYE = 1.6                               # eye height (m)


def _hp(X, Y, Z):
    return HV[0] + X * HK / Z, HV[1] + (EYE - Y) * HK / Z


def _quad(ctx, pts):
    ctx.move_to(*pts[0])
    for p_ in pts[1:]:
        ctx.line_to(*p_)
    ctx.close_path()


def _mixc(c, fog, f):
    a = hexc(c) if isinstance(c, str) else c; b = hexc(fog) if isinstance(fog, str) else fog
    return tuple(a[i] * (1 - f) + b[i] * f for i in range(3))


def hall_light(t, seed=0):
    """flicker 0..1 of the hallway's fluorescent tubes: mostly on, with stutters and short drop-outs"""
    ph = (t * 1.0 + seed * 0.37) % 2.9
    v = 1.0
    if 1.05 < ph < 1.13 or 1.2 < ph < 1.24:
        v = 0.15
    if 2.3 < ph < 2.55:
        v = 0.35 + 0.3 * (math.sin(t * 90) > 0)
    return v


LOCKER_OPEN = {3: 1.15, 8: 0.7, 13: 1.4, 21: 0.9, 26: 1.3}      # locker index -> door angle (rad), both walls


def hallway(ctx, t, cam_z=0.0, flicker=1.0, red=0.0, backpack=1.0, gym=1.0, roll=0.0, look_down=0.0, bag_z=4.2):
    """POV down a long school hallway: speckled tile floor, cinder walls, blue lockers both sides (some hanging open),
    a row of fluorescent panels (flicker 0..1 = how hard they stutter), a dropped backpack mid-floor, the gym's double
    doors far at the end. cam_z = how far you've run (m). look_down shifts the view toward the floor."""
    lv = 1.0 - flicker * (1.0 - hall_light(t))
    fog = '#1A2630'
    dy = -look_down * 520
    ctx.save(); ctx.translate(0, dy)
    ZEND = 26.0 - cam_z
    # base: ceiling, walls, floor as big planes
    vgrad(ctx, 0, -600, W, HV[1] + 600, '#9DA7AE', '#56616A')
    vgrad(ctx, 0, HV[1], W, H - HV[1] + 700, '#6A6E6B', '#B8B6AC')
    for side in (-1, 1):                                                    # side walls
        X = side * 1.5
        pts = [_hp(X, 2.8, 0.35), _hp(X, 2.8, ZEND), _hp(X, 0.0, ZEND), _hp(X, 0.0, 0.35)]
        _quad(ctx, pts); setc(ctx, '#CFC9BB'); ctx.fill()
    # floor tile lines (receding)
    setc(ctx, '#000000', 0.10); ctx.set_line_width(2)
    for k in range(-5, 6):
        X = k * 0.3
        a_ = _hp(X, 0, 0.35); b_ = _hp(X, 0, ZEND)
        ctx.move_to(*a_); ctx.line_to(*b_); ctx.stroke()
    z = 0.6 - (cam_z % 0.6)
    while z < ZEND:
        if z > 0.35:
            a_ = _hp(-1.5, 0, z); b_ = _hp(1.5, 0, z)
            ctx.move_to(*a_); ctx.line_to(*b_); ctx.stroke()
        z += 0.6
    # floor shine under each light
    # the gym doors at the end
    if gym > 0:
        _quad(ctx, [_hp(-1.5, 2.8, ZEND), _hp(1.5, 2.8, ZEND), _hp(1.5, 0, ZEND), _hp(-1.5, 0, ZEND)]); setc(ctx, '#BDB6A6'); ctx.fill()
        for dx_ in (-0.62, 0.02):
            _quad(ctx, [_hp(dx_, 2.2, ZEND), _hp(dx_ + 0.6, 2.2, ZEND), _hp(dx_ + 0.6, 0, ZEND), _hp(dx_, 0, ZEND)])
            setc(ctx, '#7A2E2E'); ctx.fill()
            _quad(ctx, [_hp(dx_ + 0.2, 1.9, ZEND), _hp(dx_ + 0.4, 1.9, ZEND), _hp(dx_ + 0.4, 1.4, ZEND), _hp(dx_ + 0.2, 1.4, ZEND)])
            setc(ctx, '#E9F0E8', 0.8); ctx.fill()
        sx, sy = _hp(0, 2.45, ZEND)
        sc = HK / ZEND
        setc(ctx, '#1E3A5F'); rrect(ctx, sx - 0.42 * sc, sy - 0.12 * sc, 0.84 * sc, 0.24 * sc, 0.03 * sc); ctx.fill()
        if sc * 0.16 > 9:
            text_c(ctx, 'GYM', sx, sy + 0.06 * sc, max(10, int(0.17 * sc)), '#FFFFFF')
    # lockers, far to near, both walls
    items = []
    for i in range(60):
        zw = 1.0 + i * 0.42
        z0 = zw - cam_z; z1 = z0 + 0.4
        if z1 < 0.4 or z0 > ZEND - 0.3:
            continue
        items.append((z0, i))
    items.sort(reverse=True)
    for z0, i in items:
        z0c = max(z0, 0.38); z1 = z0 + 0.4
        f = min(1.0, max(0.0, (z0 - 2) / 18))
        for side in (-1, 1):
            X = side * 1.5
            body = _mixc('#2F5F8E' if side < 0 else '#2C5A86', fog, f * 0.6)
            pts = [_hp(X, 1.95, z0c), _hp(X, 1.95, z1), _hp(X, 0.12, z1), _hp(X, 0.12, z0c)]
            _quad(ctx, pts); ctx.set_source_rgb(*body); ctx.fill()
            setc(ctx, '#0E1A26', 0.55); ctx.set_line_width(max(1, 3 * HK / z1 / 460))
            a_ = _hp(X, 1.95, z1); b_ = _hp(X, 0.12, z1); ctx.move_to(*a_); ctx.line_to(*b_); ctx.stroke()
            for vy in (1.75, 1.68, 1.61):                                       # vents
                a_ = _hp(X, vy, z0c + 0.08); b_ = _hp(X, vy, z1 - 0.08)
                ctx.set_line_width(max(1, 4 / max(z0c, 0.4))); setc(ctx, '#0E1A26', 0.45); ctx.move_to(*a_); ctx.line_to(*b_); ctx.stroke()
            hx_, hy_ = _hp(X, 1.05, z1 - 0.07)                                 # handle
            setc(ctx, '#C9D2DA', 0.8); circle(ctx, hx_, hy_, max(1.5, 9 / max(z1, 0.4))); ctx.fill()
            key = i + (0 if side < 0 else 2)
            if key in LOCKER_OPEN and z0 > 0.55:
                ang = LOCKER_OPEN[key]
                # dark inside of the locker
                _quad(ctx, pts); setc(ctx, '#0A1016', 0.85); ctx.fill()
                # the door, hinged at the far edge (z1), swung out into the hall
                ex = X - side * 0.4 * math.sin(ang); ez = z1 - 0.4 * math.cos(ang)
                if ez > 0.38:
                    dp = [_hp(X, 1.95, z1), _hp(ex, 1.95, ez), _hp(ex, 0.12, ez), _hp(X, 0.12, z1)]
                    _quad(ctx, dp); ctx.set_source_rgb(*_mixc('#3A6E9F', fog, f * 0.6)); ctx.fill()
                    setc(ctx, '#0E1A26', 0.5); ctx.set_line_width(2); _quad(ctx, dp); ctx.stroke()
        # ceiling lights every ~2.5 m
    zl = 1.5 - (cam_z % 2.5)
    lights = []
    while zl < ZEND - 0.5:
        if zl > 0.45:
            lights.append(zl)
        zl += 2.5
    for k, zl in enumerate(sorted(lights, reverse=True)):
        idx = int((zl + cam_z) / 2.5)
        on = lv if idx % 3 != 1 else lv * (0.25 + 0.75 * hall_light(t + 0.6, idx))
        pts = [_hp(-0.35, 2.8, zl), _hp(0.35, 2.8, zl), _hp(0.35, 2.8, zl + 1.2), _hp(-0.35, 2.8, zl + 1.2)]
        _quad(ctx, pts); setc(ctx, '#F4FBFF', 0.25 + 0.75 * on); ctx.fill()
        cx_, cy_ = _hp(0, 2.8, zl + 0.6)
        glow(ctx, cx_, cy_, 300 / zl + 40, '#E6F4FF', 0.35 * on)
        fx_, fy_ = _hp(0, 0, zl + 0.6)                                          # reflection on the waxed floor
        setc(ctx, '#F4FBFF', 0.12 * on); ellipse(ctx, fx_, fy_, 180 / zl, 40 / zl); ctx.fill()
    # the dropped backpack on the floor
    if backpack > 0:
        bz = bag_z - cam_z
        if bz > 0.6:
            bx, by = _hp(0.35, 0.0, bz); sc = HK / bz
            ctx.save(); ctx.translate(bx, by); ctx.scale(sc / 460, sc / 460); ctx.rotate(-0.25)
            setc(ctx, '#000000', 0.3 * backpack); ellipse(ctx, 0, 6, 190, 40); ctx.fill()
            setc(ctx, '#5B3E8A', backpack); rrect(ctx, -150, -95, 300, 110, 46); ctx.fill()      # body, lying on its side
            setc(ctx, '#46306C', backpack); rrect(ctx, -120, -70, 170, 70, 26); ctx.fill()       # front pocket
            setc(ctx, '#2A1E40', backpack); ctx.set_line_width(10); ctx.move_to(-140, -60)
            ctx.curve_to(-60, -150, 60, -150, 140, -50); ctx.stroke()                            # zip
            setc(ctx, '#2A1E40', backpack); ctx.set_line_width(16)
            ctx.move_to(60, -10); ctx.curve_to(150, 10, 210, -10, 230, 20); ctx.stroke()          # a strap flung out
            setc(ctx, '#F4F4EE', 0.9 * backpack); ctx.save(); ctx.rotate(0.4)                     # papers spilled
            ctx.rectangle(-260, -20, 70, 90); ctx.fill(); ctx.rotate(-0.7); ctx.rectangle(160, 40, 80, 60); ctx.fill(); ctx.restore()
            ctx.restore()
    ctx.restore()
    # light level + atmosphere
    setc(ctx, '#0A121A', 0.40 + 0.45 * (1 - lv)); ctx.rectangle(0, 0, W, H); ctx.fill()
    g = cairo.RadialGradient(HV[0], HV[1] + dy, 40, HV[0], HV[1] + dy, 520)                      # haze toward the end
    g.add_color_stop_rgba(0, 0.6, 0.7, 0.75, 0.18); g.add_color_stop_rgba(1, 0.6, 0.7, 0.75, 0.0)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    if red > 0:
        pulse = 0.6 + 0.4 * math.sin(t * 2 * math.pi * 1.2)
        setc(ctx, '#FF2020', 0.18 * red * pulse); ctx.rectangle(0, 0, W, H); ctx.fill()


# ------------------------------------------------ Jayden from behind, pulling you by the wrist
def _your_forearm(ctx, wrist, elbow_off, s=1.0, a=1.0):
    """your right forearm in a red hoodie sleeve, from below the frame up to the wrist; hand open, fingers forward"""
    wx_, wy_ = wrist
    ex, ey = wx_ + elbow_off[0], wy_ + elbow_off[1]
    thick_line(ctx, (ex, ey), (wx_ + (ex - wx_) * 0.22, wy_ + (ey - wy_) * 0.22), 190 * s, hexc(YOU_SLEEVE, a))
    thick_line(ctx, (ex + 30 * s, ey), (wx_ + (ex - wx_) * 0.25 + 30 * s, wy_ + (ey - wy_) * 0.25), 40 * s, (0, 0, 0, 0.22 * a))
    cx_, cy_ = wx_ + (ex - wx_) * 0.22, wy_ + (ey - wy_) * 0.22
    setc(ctx, '#7A2424', a); ctx.set_line_width(26 * s)                                   # cuff
    ang = math.atan2(ey - wy_, ex - wx_)
    nx, ny = -math.sin(ang) * 95 * s, math.cos(ang) * 95 * s
    ctx.move_to(cx_ - nx, cy_ - ny); ctx.line_to(cx_ + nx, cy_ + ny); ctx.stroke()
    thick_line(ctx, (cx_, cy_), (wx_, wy_), 120 * s, hexc(YOU_SKIN, a))              # bare wrist
    # the hand, beyond the wrist, pointing forward (away from you): back of the hand + fingers
    fx, fy = wx_ - math.cos(ang) * 120 * s, wy_ - math.sin(ang) * 120 * s
    thick_line(ctx, (wx_, wy_), (fx, fy), 135 * s, hexc(YOU_SKIN, a))
    for k in range(4):
        o = (k - 1.5) * 30 * s
        thick_line(ctx, (fx + nx / 95 * o, fy + ny / 95 * o), (fx - math.cos(ang) * 70 * s + nx / 95 * o * 0.9, fy - math.sin(ang) * 70 * s + ny / 95 * o * 0.9),
                   28 * s, hexc(YOU_SKIN, a))


def _jayden_grip(ctx, wrist, ang, s=1.0, frost=0.0, squeeze=0.0, t=0.0, a=1.0):
    """Jayden's hand wrapped round your wrist: four fingers across the top, the thumb hooked under.
    frost 0..1 = the skin goes gray-blue and ice feathers spread from his fingertips onto your skin."""
    ctx.save(); ctx.translate(*wrist); ctx.rotate(ang); ctx.scale(s, s)
    sk = _mixc(JSKIN, '#9AA7B0', 0.45 * frost)
    skd = _mixc(JSKIN_D, '#6E7C86', 0.45 * frost)
    sq = 1 - 0.08 * squeeze
    # back of his hand, above the wrist (the wrist runs left-right in local coords)
    setc(ctx, '#000000', 0.25 * a); rrect(ctx, -70, -150, 150, 120, 50); ctx.fill()
    ctx.set_source_rgba(*skd, a); rrect(ctx, -78, -160, 150, 115, 50); ctx.fill()
    ctx.set_source_rgba(*sk, a); rrect(ctx, -72, -156, 138, 104, 46); ctx.fill()
    for k in range(4):                                                      # fingers wrapping over the wrist
        x0 = -60 + k * 36
        ctx.set_source_rgba(*skd, a); rrect(ctx, x0 - 2, -70, 36, 130 * sq, 17); ctx.fill()
        ctx.set_source_rgba(*sk, a); rrect(ctx, x0, -68, 31, 124 * sq, 15); ctx.fill()
        setc(ctx, '#000000', 0.18 * a); ctx.rectangle(x0 + 4, -20, 24, 3); ctx.fill()     # knuckle crease
        ctx.set_source_rgba(*_mixc('#E2B79B', '#DDE8EE', frost), 0.6 * a); rrect(ctx, x0 + 5, 30 * sq, 21, 24, 8); ctx.fill()   # nails
        setc(ctx, '#000000', 0.25 * squeeze * a); ellipse(ctx, x0 + 15, 62 * sq + 6, 18, 6); ctx.fill()   # skin pressed in
    if frost > 0:
        # ice feathers creeping out from both edges of his grip, along your wrist (local x = along your forearm)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(10):
            side = -1 if k % 2 == 0 else 1
            y0 = -30 + (k * 23) % 100
            x0 = -78 if side < 0 else 82
            L = (90 + (k * 37) % 70) * ease(prog(frost, k * 0.05, k * 0.05 + 0.5))
            if L <= 0:
                continue
            dy_ = ((k * 13) % 9 - 4) * 4
            ex_, ey_ = x0 + side * L, y0 + dy_
            setc(ctx, '#EAF6FF', 0.85 * a); ctx.set_line_width(4)
            ctx.move_to(x0, y0); ctx.line_to(ex_, ey_); ctx.stroke()
            for j in range(1, 4):
                px_, py_ = x0 + (ex_ - x0) * j / 4, y0 + (ey_ - y0) * j / 4
                for sd in (-1, 1):
                    ctx.move_to(px_, py_); ctx.line_to(px_ + side * 12, py_ + sd * 16 * (1 - j / 5)); ctx.stroke()
        setc(ctx, '#DDF2FF', 0.5 * frost * a)                               # rime on his knuckles
        for k in range(4):
            ellipse(ctx, -44 + k * 36, -40, 12, 5); ctx.fill()
        glow(ctx, 0, 40, 220, '#CFEFFF', 0.25 * frost * a)
    ctx.restore()


def _jayden_back(ctx, t, cx, top, s, run=1.0, turn=0.0, stop=0.0, talk=0.0, arm_to=None):
    """Jayden from behind, running (run = stride phase speed), hood bunched at the neck, short black hair.
    turn 0..1 = he looks back over his left shoulder (profile, shouting with talk); stop 0..1 = he freezes, upright.
    arm_to = (x, y) screen point his right hand reaches back to."""
    jk, jd = HOODIE, LOOKS['jayden']['jacket_dark']
    ph = t * 9.0 * run
    st = 1 - ease(stop)
    bob = -abs(math.cos(ph)) * 14 * s * st
    sway = math.sin(ph) * 10 * s * st
    ctx.save(); ctx.translate(cx + sway, top + bob)
    R = 62 * s
    # legs (dark jeans), alternating; white sneakers soles show when kicked back
    for k, sgn in enumerate((-1, 1)):
        lift = max(0.0, math.sin(ph + k * math.pi)) * st
        lx = sgn * 52 * s
        ly0 = R * 6.2
        ly1 = R * 10.6 - lift * R * 1.6
        thick_line(ctx, (lx, ly0), (lx * 1.1, ly1), 74 * s, hexc(LOOKS['jayden']['pants']))
        setc(ctx, '#EDEDED'); rrect(ctx, lx * 1.1 - 40 * s, ly1 - 10 * s, 80 * s, 40 * s + lift * 26 * s, 16 * s); ctx.fill()
        setc(ctx, '#B9B9B9'); ctx.rectangle(lx * 1.1 - 40 * s, ly1 + 22 * s + lift * 26 * s, 80 * s, 8 * s); ctx.fill()
    # torso: hoodie from behind
    ctx.move_to(-R * 0.5, R * 0.95)
    ctx.curve_to(-R * 1.5, R * 1.0, -R * 2.0, R * 1.3, -R * 2.05, R * 2.2)
    ctx.curve_to(-R * 1.95, R * 4.0, -R * 1.85, R * 5.6, -R * 1.7, R * 6.6); ctx.line_to(R * 1.7, R * 6.6)
    ctx.curve_to(R * 1.85, R * 5.6, R * 1.95, R * 4.0, R * 2.05, R * 2.2)
    ctx.curve_to(R * 2.0, R * 1.3, R * 1.5, R * 1.0, R * 0.5, R * 0.95); ctx.close_path()
    setc(ctx, jk); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    g = cairo.LinearGradient(-R * 2, 0, R * 2, 0)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.35); g.add_color_stop_rgba(0.35, 0, 0, 0, 0.0); g.add_color_stop_rgba(1, 0, 0, 0, 0.3)
    ctx.rectangle(-R * 2.1, R * 0.9, R * 4.2, R * 5.8); ctx.set_source(g); ctx.fill()
    glow(ctx, 0, -R * 0.5, R * 3.2, '#E6F4FF', 0.18)                                          # ceiling light on his shoulders
    ctx.restore()
    setc(ctx, jd); rrect(ctx, -R * 1.8, R * 6.1, R * 3.6, R * 0.55, R * 0.2); ctx.fill()         # waistband
    setc(ctx, jd); ctx.set_line_width(4 * s)                                                      # fold creases
    ctx.move_to(-R * 0.8, R * 3.2); ctx.curve_to(-R * 0.3, R * 3.6, R * 0.3, R * 3.5, R * 0.9, R * 3.0); ctx.stroke()
    # left arm swinging (screen left)
    sw = math.sin(ph + math.pi) * st
    thick_line(ctx, (-R * 1.85, R * 1.7), (-R * 2.3 - sw * R * 0.3, R * 4.3 + sw * R * 0.6), 56 * s, hexc(jd))
    # hood bunched at the neck + neck
    setc(ctx, _darken(JSKIN, 0.85)); ctx.rectangle(-R * 0.32, R * 0.55, R * 0.64, R * 0.6); ctx.fill()
    setc(ctx, jd); ellipse(ctx, 0, R * 1.15, R * 1.1, R * 0.5); ctx.fill()
    setc(ctx, jk); ellipse(ctx, 0, R * 1.05, R * 0.95, R * 0.36); ctx.fill()
    # head: back view, or profile looking back
    if turn < 0.5:
        setc(ctx, _darken(JSKIN, 0.9)); ellipse(ctx, -R * 0.9, R * 0.05, R * 0.17, R * 0.24); ctx.fill(); ellipse(ctx, R * 0.9, R * 0.05, R * 0.17, R * 0.24); ctx.fill()
        setc(ctx, LOOKS['jayden']['hair']); ellipse(ctx, 0, -R * 0.05, R * 0.92, R * 1.0); ctx.fill()
        setc(ctx, '#3A2E26', 0.5); ctx.set_line_width(3 * s); ctx.arc(0, -R * 0.1, R * 0.8, math.pi * 1.15, math.pi * 1.5); ctx.stroke(); ctx.new_path()
        setc(ctx, _darken(JSKIN, 0.85)); ellipse(ctx, 0, R * 0.78, R * 0.42, R * 0.18); ctx.fill()     # nape
    else:
        pose = default_pose(); pose.update(look=(-1.0, 0.1), brow=0.8, mouth=talk_at(t, talk > 0) * talk, blink=blink_at(t, 2, 3.1))
        draw_head(ctx, 0, 0, s * 0.95, LOOKS['jayden'], pose, -1)
    ctx.restore()
    # right arm reaching back to you (drawn last, in screen space: shoulder -> elbow -> his wrist at arm_to)
    if arm_to:
        shx, shy = cx + sway + R * 1.75, top + bob + R * 1.7
        wx_, wy_ = arm_to
        elx, ely = (shx + wx_) / 2 + 70 * s, (shy + wy_) / 2 + 10 * s
        thick_line(ctx, (shx, shy), (elx, ely), 62 * s, hexc(jk))
        thick_line(ctx, (elx, ely), (wx_, wy_), 80 * s, hexc(jk))
        thick_line(ctx, (elx + 12 * s, ely), (wx_ + 14 * s, wy_), 18 * s, (0, 0, 0, 0.2))


def jayden_pull(ctx, t, cam_z=0.0, run=1.0, turn=0.0, stop=0.0, talk=0.0, frost=0.0, flicker=1.0, red=0.0,
                backpack=0.0, tug=0.0):
    """POV running down the hallway: Jayden a step ahead, from behind, his right arm back, his hand clamped round your
    wrist (your forearm coming up from the bottom of the frame). turn/talk = he looks back and shouts; stop = he stops."""
    hallway(ctx, t, cam_z=cam_z, flicker=flicker, red=red, backpack=backpack)
    st = 1 - ease(stop)
    ph = t * 9.0 * run * st
    jx, jy = 600, 520
    wrist = (590 + 14 * math.sin(ph) * st - 30 * tug, 1340 + 10 * math.cos(ph * 2) * st + 40 * tug)
    eo = (330, 900)
    gc = (wrist[0] + eo[0] * 0.11, wrist[1] + eo[1] * 0.11)
    L = math.hypot(*eo); fx_, fy_ = -eo[0] / L, -eo[1] / L                 # forearm direction (toward the hand)
    px_, py_ = -fy_, fx_                                                   # perpendicular, pointing right
    if px_ < 0:
        px_, py_ = -px_, -py_
    ang = math.atan2(px_, -py_)                                            # local +y = -perp (fingers wrap to the left)
    _jayden_back(ctx, t, jx, jy, 1.55, run=run, turn=turn, stop=stop, talk=talk,
                 arm_to=(gc[0] + px_ * 150, gc[1] + py_ * 150))
    _your_forearm(ctx, wrist, eo, 1.0)
    _jayden_grip(ctx, gc, ang, 0.95, frost=frost, squeeze=tug, t=t)
    # motion: dark edges while running
    if st > 0:
        g = cairo.LinearGradient(0, 0, W, 0)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.35 * st); g.add_color_stop_rgba(0.2, 0, 0, 0, 0)
        g.add_color_stop_rgba(0.8, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.35 * st)
        ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()


def cold_grip(ctx, t, frost=1.0, squeeze=0.0, tug=0.0, flicker=1.0, red=0.0, free=0.0):
    """extreme close on his hand round your wrist, the hallway soft behind; frost spreads from his fingertips;
    tug 0..1 = you pull your arm back (it slides down-right, his fingers dig in)."""
    lv = 1.0 - flicker * (1.0 - hall_light(t, 2))
    vgrad(ctx, 0, 0, W, H, '#33444F', '#141C22')
    for k in range(5):                                                  # out-of-focus lockers
        setc(ctx, '#2C4F70', 0.55); rrect(ctx, -120 + k * 270, 120, 230, 1400, 40); ctx.fill()
    glow(ctx, 540, -100, 900, '#E6F4FF', 0.35 * lv)
    setc(ctx, '#0A121A', 0.35 + 0.4 * (1 - lv)); ctx.rectangle(0, 0, W, H); ctx.fill()
    u = ease(tug)
    wr = (500 + 60 * u + 4 * math.sin(t * 37) * tug, 1000 + 70 * u)
    eo = (720, 900)
    gc = (wr[0] + eo[0] * 0.11, wr[1] + eo[1] * 0.11)
    L = math.hypot(*eo); fx_, fy_ = -eo[0] / L, -eo[1] / L
    px_, py_ = -fy_, fx_
    if px_ < 0:
        px_, py_ = -px_, -py_
    ang = math.atan2(px_, -py_)
    fr = ease_out(free)                                                 # Part 5: you rip your arm out of his grip
    if fr > 0:
        ctx.save(); ctx.translate(-260 * fr, 1500 * fr)
        for k in range(1, 4):                                           # motion trail
            ctx.save(); ctx.translate(40 * k * fr, -190 * k * fr)
            _your_forearm(ctx, wr, eo, 2.0, a=0.18 / k)
            ctx.restore()
    _your_forearm(ctx, wr, eo, 2.0)
    if fr > 0:
        ctx.restore()
    # his arm coming in from the top-right to the back of his hand
    bh = (gc[0] + px_ * 230, gc[1] + py_ * 230)
    sk = _mixc(JSKIN, '#9AA7B0', 0.45 * frost) + (1.0,)
    thick_line(ctx, (bh[0] + px_ * 160, bh[1] + py_ * 160), bh, 200, sk)                       # his wrist
    thick_line(ctx, (W + 300, -300), (bh[0] + px_ * 190, bh[1] + py_ * 190), 300, hexc(HOODIE))
    thick_line(ctx, (W + 330, -240), (bh[0] + px_ * 210 + 30, bh[1] + py_ * 210 + 30), 60, (0, 0, 0, 0.22))
    setc(ctx, '#7E6418'); ctx.set_line_width(12)
    ctx.move_to(bh[0] + px_ * 190 - py_ * 140, bh[1] + py_ * 190 + px_ * 140); ctx.line_to(bh[0] + px_ * 190 + py_ * 140, bh[1] + py_ * 190 - px_ * 140); ctx.stroke()
    if fr > 0:                                                          # his fingers close on nothing
        ctx.save(); ctx.translate(gc[0], gc[1]); ctx.scale(1.0, 1.0 - 0.35 * fr); ctx.translate(-gc[0], -gc[1])
        _jayden_grip(ctx, gc, ang, 2.0, frost=frost, squeeze=1.0, t=t)
        ctx.restore()
    else:
        _jayden_grip(ctx, gc, ang, 2.0, frost=frost, squeeze=max(squeeze, u), t=t)
    if frost > 0:                                                       # cold breath of air
        glow(ctx, wr[0], wr[1] - 100, 500, '#CFEFFF', 0.12 * frost)
    if red > 0:
        pulse = 0.6 + 0.4 * math.sin(t * 2 * math.pi * 1.2)
        setc(ctx, '#FF2020', 0.12 * red * pulse); ctx.rectangle(0, 0, W, H); ctx.fill()


def jayden_stare(ctx, t, smile=1.0, flicker=1.0, lean=0.0, red=0.0, tilt=0.0):
    """the Jayden who pulled you out, turned to face you in the hallway: his face perfect, the smile too wide and too
    still, pupils pinpoint, and he never blinks (no blink at all)."""
    lv = 1.0 - flicker * (1.0 - hall_light(t, 1))
    _hall_close(ctx, -60, 0, W + 120, H, t, red)
    setc(ctx, '#0A121A', 0.25 + 0.5 * (1 - lv)); ctx.rectangle(0, 0, W, H); ctx.fill()
    s = 2.6 * (1 + 0.25 * ease(lean))
    R = 70 * s
    hx, hy = 540, 820 + 20 * ease(lean)
    jk, jd = HOODIE, LOOKS['jayden']['jacket_dark']
    setc(ctx, jd); ellipse(ctx, hx, hy + R * 1.05, R * 1.15, R * 0.5); ctx.fill()
    ctx.move_to(hx - R * 0.55, hy + R * 0.95)
    ctx.curve_to(hx - R * 1.4, hy + R * 1.0, hx - R * 2.2, hy + R * 1.3, hx - R * 2.5, hy + R * 2.2)
    ctx.line_to(hx - R * 2.6, hy + R * 8); ctx.line_to(hx + R * 2.6, hy + R * 8); ctx.line_to(hx + R * 2.5, hy + R * 2.2)
    ctx.curve_to(hx + R * 2.2, hy + R * 1.3, hx + R * 1.4, hy + R * 1.0, hx + R * 0.55, hy + R * 0.95)
    ctx.close_path(); setc(ctx, jk); ctx.fill()
    setc(ctx, _darken(JSKIN, 0.82)); ctx.rectangle(hx - R * 0.3, hy + R * 0.6, R * 0.6, R * 0.55); ctx.fill()
    setc(ctx, '#E9EEF2', 0.8); ctx.set_line_width(R * 0.06)
    ctx.move_to(hx - R * 0.35, hy + R * 1.45); ctx.line_to(hx - R * 0.42, hy + R * 2.8); ctx.stroke()
    ctx.move_to(hx + R * 0.35, hy + R * 1.45); ctx.line_to(hx + R * 0.42, hy + R * 2.8); ctx.stroke()
    pose = default_pose(); pose.update(look=(0.0, 0.0), blink=0.0, brow=-0.2, mouth=0.0)
    ctx.save(); ctx.translate(hx, hy + R * 0.95); ctx.rotate(tilt); ctx.translate(-hx, -(hy + R * 0.95))   # Part 5: head tilts
    draw_head(ctx, hx, hy, s, LOOKS['jayden'], pose, 0)
    # paint over the normal eyes + mouth: wide whites, pinpoint pupils, a smile far too wide
    ctx.save(); ctx.translate(hx, hy)
    sm = ease(smile)
    for side in (-1, 1):
        ex, ey = side * R * 0.36, -R * 0.02
        er = R * 0.2
        setc(ctx, '#F7F3EC'); ellipse(ctx, ex, ey, er * 1.12, er * (1.05 + 0.15 * sm)); ctx.fill()
        setc(ctx, '#1A1410'); circle(ctx, ex, ey, er * (0.48 - 0.26 * sm)); ctx.fill()
        setc(ctx, '#FFFFFF', 0.6); circle(ctx, ex + er * 0.08, ey - er * 0.1, er * 0.06); ctx.fill()
    setc(ctx, JSKIN); ctx.rectangle(-R * 0.4, R * 0.36, R * 0.8, R * 0.3); ctx.fill()   # erase the neutral mouth
    mw = R * (0.28 + 0.34 * sm); my = R * 0.48
    setc(ctx, '#2A1512'); ctx.move_to(-mw, my - R * 0.06 * sm)
    ctx.curve_to(-mw * 0.5, my + R * 0.26 * sm, mw * 0.5, my + R * 0.26 * sm, mw, my - R * 0.06 * sm)
    ctx.curve_to(mw * 0.5, my + R * 0.08 * sm, -mw * 0.5, my + R * 0.08 * sm, -mw, my - R * 0.06 * sm)
    ctx.close_path(); ctx.fill()
    if sm > 0.2:                                                         # a strip of even teeth
        setc(ctx, '#EFEDE6', sm); ctx.move_to(-mw * 0.85, my - R * 0.02 * sm)
        ctx.curve_to(-mw * 0.4, my + R * 0.1 * sm, mw * 0.4, my + R * 0.1 * sm, mw * 0.85, my - R * 0.02 * sm)
        ctx.curve_to(mw * 0.4, my + R * 0.16 * sm, -mw * 0.4, my + R * 0.16 * sm, -mw * 0.85, my - R * 0.02 * sm)
        ctx.close_path(); ctx.fill()
    setc(ctx, _darken(JSKIN, 0.75), 0.6 * sm); ctx.set_line_width(R * 0.03)            # cheeks pushed up, too hard
    for side in (-1, 1):
        ctx.move_to(side * mw * 1.05, my - R * 0.12); ctx.curve_to(side * mw * 1.15, my, side * mw * 1.1, my + R * 0.1, side * mw * 0.95, my + R * 0.16); ctx.stroke()
    ctx.restore()
    ctx.restore()
    setc(ctx, '#1C3442', 0.28); ctx.rectangle(0, 0, W, H); ctx.fill()
    glow(ctx, hx, hy - R * 1.3, R * 1.6, '#CFEAF5', 0.22 * lv)
    if red > 0:
        pulse = 0.6 + 0.4 * math.sin(t * 2 * math.pi * 1.2)
        setc(ctx, '#FF2020', 0.12 * red * pulse); ctx.rectangle(0, 0, W, H); ctx.fill()


def door_swing(ctx, t, open_=0.0, jay=1.0, flash_=0.0):
    """the art-room door from inside (as art_door), swinging away from you into the hallway (hinge left):
    open_ 0..1; behind it the lit hallway and Jayden standing right there, reaching for you."""
    _cinder_wall(ctx, 0, 0, W, 1712, '#CFC8B9')
    vgrad(ctx, 0, 1712, W, H - 1712, '#8E8576', '#5E574C')
    _switch_plate(ctx, 70, 930, 1.0, 1.0)
    _lockdown_poster(ctx, 900, 560, 0.95)
    setc(ctx, '#050A16', 0.86); ctx.rectangle(0, 0, W, H); ctx.fill()
    ox, oy = 200 + 30, 272 + 30                                           # the opening (inside the frame)
    ow, oh = DOOR_W - 60, DOOR_H - 30
    setc(ctx, '#4E5862'); ctx.rectangle(200, 272, DOOR_W, DOOR_H); ctx.fill()
    ctx.save(); ctx.rectangle(ox, oy, ow, oh); ctx.clip()
    ctx.save(); ctx.translate(ox, oy); ctx.scale(ow / W, oh / H * 1.0)
    hallway(ctx, t, cam_z=0.0, flicker=0.4, backpack=0.0)
    ctx.restore()
    if jay > 0:                                                           # Jayden in the doorway, close, hand out
        u = ease(open_)
        cx_ = ox + ow * 0.52
        pose = default_pose(); pose.update(arm_f=0.9, elbow_f=0.5, look=(0.0, 0.1), brow=0.6, mouth=0.15)
        draw_character(ctx, cx_, oy + oh + 120, 2.1, 'jayden', pose, facing=0)
    ctx.restore()
    # the door leaf swinging away (squeezed toward the hinge on the left)
    u = ease(open_)
    c = math.cos(u * math.pi * 0.47)
    ctx.save(); ctx.translate(200, 272); ctx.scale(max(c, 0.02), 1.0 - 0.06 * u)
    door_unit(ctx, t, 0, 0, 1.0, dark=1.0 - 0.6 * u, turn=0.0)
    setc(ctx, '#000000', 0.5 * u); ctx.rectangle(0, 0, DOOR_W, DOOR_H); ctx.fill()
    ctx.restore()
    g = cairo.LinearGradient(0, 1712, 0, H)                              # hallway light pours in across the floor
    g.add_color_stop_rgba(0, 0.85, 0.92, 0.95, 0.15 + 0.35 * u); g.add_color_stop_rgba(1, 0.85, 0.92, 0.95, 0.0)
    poly(ctx, [(230, 1712), (850, 1712), (1080 + 300 * u, H), (-300 * u, H)]); ctx.set_source(g); ctx.fill()
    if flash_ > 0:
        setc(ctx, '#EAF6FF', 0.5 * flash_); ctx.rectangle(0, 0, W, H); ctx.fill()


def doorway_back(ctx, t, push=0.0, flicker=1.0):
    """looking back from the hallway through the open art-room door: hallway wall + door frame around, the dark empty
    room inside; push 0..1 = the view pushes in toward the kiln (its steel shows nothing)."""
    u = ease(push)
    _cinder_wall(ctx, 0, 0, W, H, '#C9C3B5')
    vgrad(ctx, 0, 1640, W, H - 1640, '#9C9283', '#6D6558')
    lv = 1.0 - flicker * (1.0 - hall_light(t, 3))
    fx, fy, fw, fh = 170, 220, 740, 1440
    setc(ctx, '#4E5862'); ctx.rectangle(fx - 34, fy - 34, fw + 68, fh + 34); ctx.fill()
    ctx.save(); ctx.rectangle(fx, fy, fw, fh); ctx.clip()
    sc = lerp(0.95, 1.7, u)
    ctx.translate(fx + fw / 2, fy + fh / 2); ctx.scale(sc, sc); ctx.translate(-lerp(620, 930, u), -lerp(1100, 1450, u))
    art_room(ctx, t, dark=0.7)
    ctx.restore()
    ctx.save(); ctx.rectangle(fx, fy, fw, fh); ctx.clip()                 # hallway light spilling in through the door
    g = cairo.LinearGradient(0, fy + fh, 0, fy + fh * 0.4)
    g.add_color_stop_rgba(0, 0.85, 0.92, 0.95, 0.22); g.add_color_stop_rgba(1, 0.85, 0.92, 0.95, 0.0)
    ctx.rectangle(fx, fy, fw, fh); ctx.set_source(g); ctx.fill()
    ctx.restore()
    setc(ctx, '#0A121A', 0.25 + 0.4 * (1 - lv)); ctx.rectangle(0, 0, W, H); ctx.fill()
    # the open door leaf, seen edge-on against the frame's left side
    setc(ctx, '#3B2C1E'); poly(ctx, [(fx - 34, fy - 10), (fx + 40, fy + 40), (fx + 40, fy + fh - 10), (fx - 34, fy + fh)]); ctx.fill()
    glow(ctx, 540, -200, 1100, '#E6F4FF', 0.25 * lv)


def nurse_door(ctx, t, slide=0.0, jay=1.0, bang=0.0, red=0.0, flicker=1.0):
    """the nurse's office from the hallway: cinder wall, a blue steel door with a lit narrow window and a NURSE sign
    with a red cross; jay = a yellow-hooded figure pressed to the glass; bang = the door jolts.
    slide = the camera dollies past (running) and stops."""
    lv = 1.0 - flicker * (1.0 - hall_light(t, 4))
    dx = (1 - ease_out(slide)) * 700
    ctx.save(); ctx.translate(dx, 0)
    _cinder_wall(ctx, -800, 0, W + 1600, 1650, '#CBC5B7')
    vgrad(ctx, -800, 1650, W + 1600, H - 1650, '#A39A8A', '#6D6558')
    setc(ctx, '#5E6670'); ctx.rectangle(-800, 1636, W + 1600, 14); ctx.fill()
    for k in range(-3, 0):                                               # lockers to the left
        setc(ctx, '#2F5F8E'); ctx.rectangle(k * 190 + 60, 560, 180, 1076); ctx.fill()
        setc(ctx, '#0E1A26', 0.5)
        for v in range(3):
            ctx.rectangle(k * 190 + 90, 620 + v * 22, 120, 8); ctx.fill()
    kj = 8 * math.sin(t * 70) * bang
    x0, y0 = 300 + kj, 330
    setc(ctx, '#4E5862'); ctx.rectangle(x0 - 26, y0 - 26, 560, 1330); ctx.fill()
    vgrad(ctx, x0, y0, 508, 1304, '#5D7F9E', '#456583')
    setc(ctx, '#3A3F46'); ctx.rectangle(x0 + 80, y0 + 110, 150, 560); ctx.fill()
    ctx.save(); ctx.rectangle(x0 + 92, y0 + 122, 126, 536); ctx.clip()
    nurse_room_bg(ctx, x0 + 40, y0 + 122, 230, 536, t)
    if jay > 0:
        setc(ctx, HOODIE, jay); rrect(ctx, x0 + 95, y0 + 380, 140, 300, 50); ctx.fill()
        setc(ctx, JSKIN, jay); ellipse(ctx, x0 + 158, y0 + 300, 50, 58); ctx.fill()
        setc(ctx, LOOKS['jayden']['hair'], jay); ellipse(ctx, x0 + 158, y0 + 262, 52, 30); ctx.fill()
        setc(ctx, '#2A1512', jay); ellipse(ctx, x0 + 158, y0 + 325, 14, 10 + 6 * abs(math.sin(t * 11))); ctx.fill()
        for side in (-1, 1):
            setc(ctx, JSKIN, jay); ellipse(ctx, x0 + 158 + side * 52, y0 + 360 + 6 * math.sin(t * 9 + side), 22, 30); ctx.fill()
    setc(ctx, '#000000', 0.3); ctx.set_line_width(2)
    for k in range(1, 10):
        ctx.move_to(x0 + 92, y0 + 122 + k * 54); ctx.line_to(x0 + 218, y0 + 122 + k * 54); ctx.stroke()
    ctx.restore()
    glow(ctx, x0 + 155, y0 + 390, 320, '#FFF6E2', 0.18)
    setc(ctx, '#C9CED4'); rrect(ctx, x0 + 330, y0 + 640, 150, 34, 16); ctx.fill()     # lever
    setc(ctx, '#B7BEC5'); circle(ctx, x0 + 470, y0 + 657, 34); ctx.fill()
    # sign on the wall beside the door
    sx, sy = x0 + 104, y0 - 196
    setc(ctx, '#000000', 0.3); rrect(ctx, sx + 8, sy + 10, 300, 120, 14); ctx.fill()
    setc(ctx, '#F4F4EE'); rrect(ctx, sx, sy, 300, 120, 14); ctx.fill()
    setc(ctx, '#C8302C'); ctx.rectangle(sx + 30, sy + 46, 64, 28); ctx.fill(); ctx.rectangle(sx + 48, sy + 28, 28, 64); ctx.fill()
    text_c(ctx, 'NURSE', sx + 195, sy + 78, 46, '#1E2A36')
    ctx.restore()
    setc(ctx, '#0A121A', 0.30 + 0.4 * (1 - lv)); ctx.rectangle(0, 0, W, H); ctx.fill()
    glow(ctx, 540, -200, 1000, '#E6F4FF', 0.3 * lv)
    if red > 0:
        pulse = 0.6 + 0.4 * math.sin(t * 2 * math.pi * 1.2)
        setc(ctx, '#FF2020', 0.14 * red * pulse); ctx.rectangle(0, 0, W, H); ctx.fill()


# ================================================================ Part 5 additions
# nurse_office(ctx, t, pan, ...)   POV sitting on the floor inside the nurse's office: cot, eye chart, blinds, cabinet,
#                                  the nurse (scrubs, counting with her finger), Jayden by the door, a girl hugging her
#                                  knees and a hooded student in the dark corner who never moves; badges = count tags
# jayden_whisper(ctx, t, talk)     Jayden crouched beside you in the nurse's office, whispering, scared
# nurse_door_in(ctx, t, ...)       the nurse's-office door from inside (steel blue, wired window onto the hallway)
# corner_kid(ctx, t, lift)         close on the hooded student in the corner; lift 0..1 = he slowly raises his head
LOOKS['nurse'] = dict(skin='#E0B08A', hair='#4A2E1C', hairstyle='long', jacket='#4FA3A5',
                      jacket_dark='#3E8486', pants='#4A9A9C', shoes='#EDEDED', pack=None, hood=False)
LOOKS['girl'] = dict(skin='#E2B48F', hair='#3B2618', hairstyle='long', jacket='#6B4E9B', jacket_dark='#563E7E',
                     pants='#2B2F3A', shoes='#EDEDED', pack=None, hood=True)
LOOKS['corner'] = dict(skin='#B7B0A8', hair='#1C1612', hairstyle='short', jacket='#5C6670', jacket_dark='#47505A',
                       pants='#2A2D33', shoes='#D9D9D9', pack=None, hood=True)
NURSE_TONE = (0.36, 0.50, 0.63)          # the nurse's-office door paint


def _sitting_kid(ctx, cx, fy, s, look, head_down=0.0, hood_up=False, blink=0.0, look_dir=(0.0, 0.0), brow=0.6,
                 eyes='normal', lift=0.0, t=0.0):
    """a student sitting on the floor against the wall, front view, hugging their knees.
    head_down 0..1 = head lowered onto the knees (face hidden); hood_up = hood over the head;
    eyes 'stare' = wide unblinking whites with pinpoint pupils (used when the hooded one lifts his head)."""
    R = 70 * s
    tw = 140 * s
    top = fy - 300 * s
    jk, jd = look['jacket'], look['jacket_dark']
    # torso against the wall
    setc(ctx, '#000000', 0.25); ellipse(ctx, cx, fy + 6 * s, tw * 1.1, 26 * s); ctx.fill()
    setc(ctx, jk); rrect(ctx, cx - tw / 2, top, tw, 300 * s, 46 * s); ctx.fill()
    setc(ctx, jd); ctx.rectangle(cx - 3 * s, top + 40 * s, 6 * s, 220 * s); ctx.fill()
    # head: up (face) or down on the knees
    hd = ease(head_down)
    hx, hy = cx, top - 50 * s + hd * 120 * s
    if hood_up:
        setc(ctx, jd); ellipse(ctx, hx, hy - 6 * s, R * 1.22, R * 1.25); ctx.fill()           # hood (back)
    if hd < 0.98:
        pose = default_pose(); pose.update(look=look_dir, blink=blink, brow=brow)
        draw_head(ctx, hx, hy, s, look, pose, 0)
        if eyes == 'stare':
            ctx.save(); ctx.translate(hx, hy)
            for side in (-1, 1):
                ex, ey, er = side * R * 0.36, -R * 0.02, R * 0.2
                setc(ctx, '#F4F2EC'); ellipse(ctx, ex, ey, er * 1.15, er * 1.2); ctx.fill()
                setc(ctx, '#0E0B09'); circle(ctx, ex, ey, er * 0.2); ctx.fill()
            ctx.restore()
    if hood_up:                                                                                  # hood rim over the face
        ctx.save()
        ctx.rectangle(hx - R * 1.4, hy - R * 1.5, R * 2.8, R * 3.0)
        ellipse(ctx, hx, hy + R * 0.12, R * 0.86, R * 0.98)
        ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); ctx.clip()
        setc(ctx, jk); ellipse(ctx, hx, hy - 4 * s, R * 1.15, R * 1.2); ctx.fill()
        ctx.restore()
        g = cairo.RadialGradient(hx, hy - R * 0.6, R * 0.2, hx, hy, R * 1.0)                     # shadow inside the hood
        g.add_color_stop_rgba(0, 0, 0, 0, 0.75); g.add_color_stop_rgba(1, 0, 0, 0, 0.15)
        ellipse(ctx, hx, hy + R * 0.12, R * 0.86, R * 0.98); ctx.set_source(g); ctx.fill()
        if eyes == 'stare':                                                                      # the eyes catch the light
            for side in (-1, 1):
                ex, ey, er = hx + side * R * 0.36, hy - R * 0.02, R * 0.2
                glow(ctx, ex, ey, er * 2.4, '#FFFFFF', 0.18 * lift)
                setc(ctx, '#F4F2EC', 0.9 * lift); ellipse(ctx, ex, ey, er * 1.15, er * 1.2); ctx.fill()
                setc(ctx, '#0E0B09'); circle(ctx, ex, ey, er * 0.2); ctx.fill()
    # knees up in front, shins down to the floor
    for side in (-1, 1):
        kx = cx + side * 42 * s
        ky = fy - 205 * s
        setc(ctx, _darken(look['pants'], 0.85)); rrect(ctx, kx - 36 * s, ky, 72 * s, 200 * s, 30 * s); ctx.fill()
        setc(ctx, look['pants']); ellipse(ctx, kx, ky + 8 * s, 50 * s, 44 * s); ctx.fill()
        setc(ctx, look['shoes']); ellipse(ctx, kx + side * 6 * s, fy - 6 * s, 44 * s, 20 * s); ctx.fill()
    # arms wrapped around the knees, hands locked in front
    for side in (-1, 1):
        sh = (cx + side * tw * 0.42, top + 40 * s)
        el = (cx + side * tw * 0.62, fy - 160 * s)
        hd_ = (cx + side * 14 * s, fy - 150 * s)
        thick_line(ctx, sh, el, 40 * s, hexc(jd))
        thick_line(ctx, el, hd_, 36 * s, hexc(jk))
    setc(ctx, look['skin']); ellipse(ctx, cx - 14 * s, fy - 150 * s, 20 * s, 17 * s); ctx.fill()
    ellipse(ctx, cx + 14 * s, fy - 152 * s, 20 * s, 17 * s); ctx.fill()
    if hd >= 0.98 and not hood_up:                                                              # head resting on knees
        setc(ctx, look['hair']); ellipse(ctx, hx, hy - 10 * s, R * 0.95, R * 0.8); ctx.fill()
    return (hx, hy - R * 1.3)


def _badge(ctx, x, y, label, a=1.0, red=0.0, pop=1.0):
    if a <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(pop, pop)
    col = _mixc('#FFFFFF', '#FF3B30', red)
    setc(ctx, '#000000', 0.55 * a); circle(ctx, 0, 0, 62); ctx.fill()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(7); circle(ctx, 0, 0, 58); ctx.stroke()
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(64)
    ext = ctx.text_extents(label); ctx.set_source_rgba(*col, a)
    ctx.move_to(-ext.x_advance / 2 - ext.x_bearing, 23); ctx.show_text(label)
    ctx.restore()


def nurse_office(ctx, t, pan=0.0, nurse_talk=0.0, point=0.0, jay=1.0, dark=0.35, badges=None, corner_dark=1.0,
                 girl_look=(0.3, 0.1), zoom_corner=0.0, police=0.0, stand=0.0, walk=0.0, jay_look=(0.6, 0.0)):
    """POV sitting on the floor of the nurse's office with your back to the door. pan 0..1 slides the view right
    toward the corner. badges = {'nurse'|'jayden'|'girl'|'corner'|'you': (label, alpha, red, pop)}."""
    ctx.save()
    ctx.translate(-260 * ease(pan), 0)
    # back wall + right side wall (corner at x=1230) + floor
    vgrad(ctx, -400, -400, 1630, 1730, '#C9D6C8', '#AFBFB0')
    poly(ctx, [(1230, -400), (1800, -600), (1800, 1600), (1230, 1330)]); setc(ctx, '#9FB0A2'); ctx.fill()
    vgrad(ctx, -400, 1330, 2200, H + 400 - 1330, '#9AA39A', '#727B73')
    setc(ctx, '#000000', 0.08); ctx.set_line_width(3)
    for k in range(-6, 14):                                             # floor tiles converging to the room
        ctx.move_to(540 + k * 160, 1330); ctx.line_to(540 + k * 420, H); ctx.stroke()
    for y_ in (1420, 1540, 1700, 1900):
        ctx.move_to(-300, y_); ctx.line_to(1800, y_); ctx.stroke()
    setc(ctx, '#7E8E80'); ctx.rectangle(-300, 1316, 1530, 16); ctx.fill()  # baseboard
    poly(ctx, [(1230, 1316), (1700, 1560), (1700, 1580), (1230, 1332)]); ctx.fill()
    # window with closed blinds, cold light leaking between slats
    bx, by, bw, bh = 520, 260, 360, 480
    setc(ctx, '#E6ECEA'); ctx.rectangle(bx - 20, by - 20, bw + 40, bh + 40); ctx.fill()
    for k in range(16):
        yy = by + k * bh / 16
        setc(ctx, '#DCE6EE'); ctx.rectangle(bx, yy, bw, bh / 16 * 0.78); ctx.fill()
        setc(ctx, '#F6FBFF', 0.9); ctx.rectangle(bx, yy + bh / 16 * 0.78, bw, bh / 16 * 0.22); ctx.fill()
    glow(ctx, bx + bw / 2, by + bh / 2, 420, '#EAF6FF', 0.18)
    if police > 0:                                                      # Part 6: cruiser lights outside, through the slats
        on = (t * 2.6) % 1 < 0.5
        col = '#FF3030' if on else '#3A7BFF'
        for k in range(16):
            setc(ctx, col, 0.35 * police); ctx.rectangle(bx, by + k * bh / 16 + bh / 16 * 0.78, bw, bh / 16 * 0.22); ctx.fill()
        glow(ctx, bx + bw / 2, by + bh / 2, 520, col, 0.16 * police)
    # eye chart
    setc(ctx, '#000000', 0.2); ctx.rectangle(118, 388, 190, 300); ctx.fill()
    setc(ctx, '#F7F6F0'); ctx.rectangle(110, 380, 190, 300); ctx.fill()
    for i, (row, sz) in enumerate((('E', 80), ('F P', 44), ('T O Z', 32), ('L P E D', 24), ('P E C F D', 18))):
        text_c(ctx, row, 205, 462 + sum((80, 52, 42, 34, 28)[:i]) + (0 if i == 0 else 14), sz, '#1A1A1A')
    # first-aid box on the wall + cabinet with glass doors
    setc(ctx, '#C8473F'); rrect(ctx, 960, 520, 120, 100, 10); ctx.fill()
    setc(ctx, '#FFFFFF'); ctx.rectangle(1008, 538, 24, 64); ctx.fill(); ctx.rectangle(988, 558, 64, 24); ctx.fill()
    setc(ctx, '#8FA096'); ctx.rectangle(880, 720, 300, 600); ctx.fill()
    setc(ctx, '#B9CCC4', 0.8); ctx.rectangle(900, 740, 125, 260); ctx.fill(); ctx.rectangle(1035, 740, 125, 260); ctx.fill()
    for k in range(4):
        setc(ctx, ('#E8E2D6', '#D9573F', '#FFFFFF', '#6FA7C9')[k], 0.85); ctx.rectangle(915 + k * 30, 900, 22, 90); ctx.fill()
    setc(ctx, '#7D8D84'); ctx.rectangle(900, 1020, 260, 280); ctx.fill()
    # the cot along the left wall
    setc(ctx, '#6E7A80'); ctx.rectangle(-120, 1160, 560, 30); ctx.fill()
    for lx in (-80, 400):
        ctx.rectangle(lx, 1190, 16, 150); ctx.fill()
    setc(ctx, '#3E5A6E'); rrect(ctx, -130, 1090, 580, 80, 20); ctx.fill()
    setc(ctx, '#F4F4EE'); rrect(ctx, -110, 1078, 520, 40, 14); ctx.fill()                    # paper sheet
    setc(ctx, '#E9E4D8'); rrect(ctx, -110, 1040, 150, 56, 20); ctx.fill()                    # pillow
    # the nurse, standing between the cot and the window, counting with her finger
    pose = default_pose()
    pose.update(arm_f=lerp(0.1, 1.45, ease(point)), elbow_f=lerp(0.15, 0.05, ease(point)), brow=0.7,
                mouth=talk_at(t, nurse_talk > 0) * nurse_talk * 0.6, look=(1.0, 0.2), blink=blink_at(t, 5, 3.3))
    draw_character(ctx, 470, 1470, 1.5, 'nurse', pose, facing=1)
    setc(ctx, '#FFFFFF'); rrect(ctx, 470 + 14, 1470 - 390 * 1.5 + 120, 34, 46, 6); ctx.fill()     # ID badge
    setc(ctx, '#2A6F9E'); ctx.rectangle(470 + 18, 1470 - 390 * 1.5 + 124, 26, 10); ctx.fill()
    nurse_head = (470 + 10 * 1.5, 1470 - 390 * 1.5 - 60 * 1.5 - 130)
    # the girl against the cabinet, hugging her knees
    girl_head = _sitting_kid(ctx, 960, 1450, 1.15, LOOKS['girl'], blink=blink_at(t, 7, 2.9), look_dir=girl_look, brow=0.9)
    # the corner: darker, the hooded one who never moves
    g = cairo.RadialGradient(1230, 1150, 60, 1230, 1150, 520)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.55 * corner_dark); g.add_color_stop_rgba(1, 0, 0, 0, 0.0)
    ctx.rectangle(700, 500, 1000, 1300); ctx.set_source(g); ctx.fill()
    if stand <= 0:
        corner_head = _sitting_kid(ctx, 1250, 1400, 1.05, LOOKS['corner'], head_down=1.0, hood_up=True)
    else:
        corner_head = _corner_standing(ctx, t, stand, walk)
    # Jayden, standing by the door on your left, close
    jhead = None
    if jay > 0:
        pose = default_pose(); pose.update(arm_f=0.15, arm_b=0.15, brow=0.9, look=jay_look, blink=blink_at(t, 2, 3.1))
        draw_character(ctx, 70, 1780, 2.0, 'jayden', pose, facing=0)
        jhead = (70, 1780 - 390 * 2.0 - 62 * 2.0 - 160)
    ctx.restore()
    # room lights low (lockdown): cool dim overlay, the blinds the brightest thing
    setc(ctx, '#0B1622', dark); ctx.rectangle(-400, -400, W + 800, H + 800); ctx.fill()
    # your knees at the bottom of the frame (you're sitting on the floor)
    for side, kx in ((-1, 360), (1, 700)):
        setc(ctx, _darken(LOOKS['you']['pants'], 0.9)); ellipse(ctx, kx, 1990, 200, 210); ctx.fill()
        setc(ctx, '#FFFFFF', 0.06); ellipse(ctx, kx - side * 30, 1880, 120, 60); ctx.fill()
    you_pt = (530, 1900)
    if badges:
        off = -260 * ease(pan)
        pts = {'nurse': (nurse_head[0] + off, nurse_head[1]), 'girl': (girl_head[0] + off, girl_head[1] - 20),
               'corner': (corner_head[0] + off, corner_head[1] - 40), 'you': you_pt}
        if jhead:
            pts['jayden'] = (max(120, jhead[0] + off + 90), jhead[1])
        for k, v in badges.items():
            if k in pts:
                lab, a, red, pop = v
                _badge(ctx, pts[k][0], pts[k][1], lab, a, red, pop)


def jayden_whisper(ctx, t, talk=0.0, look=(0.15, 0.05), lean=0.0, glance=0.0):
    """Jayden crouched right beside you in the nurse's office, whispering, eyes wet; the room soft behind him.
    glance 0..1 = his eyes flick to the door."""
    nurse_room_bg(ctx, -80, 0, W + 160, H, t)
    setc(ctx, '#0B1622', 0.45); ctx.rectangle(0, 0, W, H); ctx.fill()
    s = 2.5 * (1 + 0.15 * ease(lean))
    R = 70 * s
    hx, hy = 560 + 6 * math.sin(t * 0.8), 860 + 8 * math.sin(t * 1.3)
    jk, jd = HOODIE, LOOKS['jayden']['jacket_dark']
    setc(ctx, jd); ellipse(ctx, hx, hy + R * 1.05, R * 1.15, R * 0.5); ctx.fill()
    ctx.move_to(hx - R * 0.55, hy + R * 0.95)
    ctx.curve_to(hx - R * 1.4, hy + R * 1.0, hx - R * 2.2, hy + R * 1.3, hx - R * 2.5, hy + R * 2.2)
    ctx.line_to(hx - R * 2.6, hy + R * 8); ctx.line_to(hx + R * 2.6, hy + R * 8); ctx.line_to(hx + R * 2.5, hy + R * 2.2)
    ctx.curve_to(hx + R * 2.2, hy + R * 1.3, hx + R * 1.4, hy + R * 1.0, hx + R * 0.55, hy + R * 0.95)
    ctx.close_path(); setc(ctx, jk); ctx.fill()
    g2 = cairo.LinearGradient(hx - R * 2.5, 0, hx + R * 2.5, 0)
    g2.add_color_stop_rgba(0, 0, 0, 0, 0.4); g2.add_color_stop_rgba(0.35, 0, 0, 0, 0.0); g2.add_color_stop_rgba(1, 0, 0, 0, 0.35)
    ctx.rectangle(hx - R * 2.6, hy + R * 0.9, R * 5.2, R * 8); ctx.set_source(g2); ctx.fill()
    setc(ctx, _darken(JSKIN, 0.82)); ctx.rectangle(hx - R * 0.3, hy + R * 0.6, R * 0.6, R * 0.55); ctx.fill()
    setc(ctx, '#E9EEF2', 0.8); ctx.set_line_width(R * 0.06)
    ctx.move_to(hx - R * 0.35, hy + R * 1.45); ctx.line_to(hx - R * 0.42, hy + R * 2.8); ctx.stroke()
    ctx.move_to(hx + R * 0.35, hy + R * 1.45); ctx.line_to(hx + R * 0.42, hy + R * 2.8); ctx.stroke()
    lk = (lerp(look[0], -0.9, ease(glance)), look[1])
    pose = default_pose(); pose.update(look=lk, brow=1.0, mouth=talk_at(t, talk > 0) * talk * 0.45, blink=blink_at(t, 2, 3.1),
                                       tilt=0.04 * math.sin(t * 1.1))
    draw_head(ctx, hx, hy, s, LOOKS['jayden'], pose, 0)
    ctx.save(); ctx.translate(hx, hy)                                   # wet eyes, dried tear streaks
    er = R * 0.2
    for side in (-1, 1):
        ex, ey = side * R * 0.36, -R * 0.02
        setc(ctx, '#C9605A', 0.4); ctx.set_line_width(R * 0.035)
        ctx.arc(ex, ey + er * 0.15, er * 1.08, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke(); ctx.new_path()
        setc(ctx, '#DFF1FA', 0.7); ellipse(ctx, ex + side * er * 0.25, ey + er * 0.95, er * 0.45, er * 0.12); ctx.fill()
        setc(ctx, '#D7EDF8', 0.35); ctx.set_line_width(R * 0.04); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(ex + side * er * 0.3, ey + er * 1.05)
        ctx.curve_to(ex + side * er * 0.4, ey + R * 0.3, ex + side * er * 0.2, ey + R * 0.45, ex + side * er * 0.5, ey + R * 0.62); ctx.stroke()
    ctx.restore()
    glow(ctx, hx + R * 1.6, hy - R * 0.6, R * 2.2, '#EAF6FF', 0.16)       # light from the blinds on his cheek
    setc(ctx, '#0B1622', 0.12); ctx.rectangle(0, 0, W, H); ctx.fill()


def nurse_door_in(ctx, t, dark=0.45, lock_turn=1.0, **kw):
    """the nurse's-office door from inside, filling the frame: pale green wall, steel-blue door with the wired window
    onto the hallway (flickering). kw go to door_unit (sil, sil_kind='woman', hoodie, tilt, lean, knock, palm, feet, talk)."""
    vgrad(ctx, -300, -600, W + 600, 2312, '#C9D6C8', '#AFBFB0')
    vgrad(ctx, -300, 1712, W + 600, H + 600 - 1712, '#9AA39A', '#727B73')
    setc(ctx, '#7E8E80'); ctx.rectangle(-300, 1698, W + 600, 14); ctx.fill()
    setc(ctx, '#F2EEE4'); ctx.rectangle(860, 560, 160, 230); ctx.fill()                     # "wash your hands" sign
    setc(ctx, '#2A6F9E'); ctx.rectangle(860, 560, 160, 50); ctx.fill()
    text_c(ctx, 'WASH', 940, 596, 30, '#FFFFFF')
    for i in range(4):
        setc(ctx, '#9AA6B0'); ctx.rectangle(880, 640 + i * 34, 120, 12); ctx.fill()
    if dark > 0:
        setc(ctx, '#050A16', 0.8 * dark); ctx.rectangle(-300, -600, W + 600, H + 1200); ctx.fill()
    lv = hall_light(t, 4)
    door_unit(ctx, t, 200, 272, 1.0, dark=dark * (0.6 + 0.4 * (1 - lv)), turn=lock_turn, tone=NURSE_TONE, **kw)
    if dark > 0:
        g = cairo.LinearGradient(0, 1712, 0, H)
        g.add_color_stop_rgba(0, 0.75, 0.86, 0.92, 0.25 * dark * lv); g.add_color_stop_rgba(1, 0.75, 0.86, 0.92, 0.0)
        poly(ctx, [(230, 1712), (850, 1712), (1080, H), (0, H)]); ctx.set_source(g); ctx.fill()


def corner_kid(ctx, t, lift=0.0, dark=1.0):
    """close on the hooded student in the corner of the nurse's office, knees up, head down; lift 0..1 = he raises his
    head very slowly: a pale face in the hood's shadow, eyes wide open, pupils like pinpricks, no blink."""
    vgrad(ctx, 0, 0, 540, 1500, '#9FB0A2', '#7E8E80')                     # two walls meeting
    vgrad(ctx, 540, 0, 540, 1500, '#B3C2B3', '#93A396')
    setc(ctx, '#000000', 0.18); ctx.rectangle(536, 0, 8, 1500); ctx.fill()
    vgrad(ctx, 0, 1500, W, H - 1500, '#8A938A', '#5E665F')
    setc(ctx, '#6E7E70'); ctx.rectangle(0, 1486, W, 16); ctx.fill()
    u = ease(lift)
    s = 2.7
    # head goes from resting on the knees (hidden) to fully up
    _sitting_kid_close(ctx, 540, 1880, s, u, t)
    g = cairo.RadialGradient(540, 900, 200, 540, 900, 1100)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.15); g.add_color_stop_rgba(1, 0, 0, 0, 0.8)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    setc(ctx, '#0B1622', 0.35 * dark); ctx.rectangle(0, 0, W, H); ctx.fill()
    if u > 0.55:                                                         # the eyes catch the light last
        R = 70 * s
        hx, hy = 540, 1880 - 300 * s - 50 * s + (1 - u) * 120 * s
        a = prog(u, 0.55, 1.0)
        for side in (-1, 1):
            ex, ey, er = hx + side * R * 0.36, hy - R * 0.02, R * 0.2
            glow(ctx, ex, ey, er * 3.0, '#FFFFFF', 0.12 * a)
            setc(ctx, '#F4F2EC', 0.95 * a); ellipse(ctx, ex, ey, er * 1.15, er * 1.2); ctx.fill()
            setc(ctx, '#0E0B09', a); circle(ctx, ex, ey, er * 0.18); ctx.fill()


def _sitting_kid_close(ctx, cx, fy, s, u, t):
    look = LOOKS['corner']
    R = 70 * s
    tw = 140 * s
    top = fy - 300 * s
    jk, jd = look['jacket'], look['jacket_dark']
    setc(ctx, jk); rrect(ctx, cx - tw / 2, top, tw, 300 * s, 46 * s); ctx.fill()
    hx, hy = cx, top - 50 * s + (1 - u) * 120 * s
    setc(ctx, jd); ellipse(ctx, hx, hy - 6 * s, R * 1.22, R * 1.25); ctx.fill()                   # hood back
    # the face: pale, still, only shows as he lifts (the hood's shadow covers the top)
    sk = look['skin']
    setc(ctx, sk); ellipse(ctx, hx, hy, R * 0.86, R * 0.98); ctx.fill()
    setc(ctx, _darken(sk, 0.8)); ctx.set_line_width(R * 0.05); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(hx - R * 0.22, hy + R * 0.5); ctx.line_to(hx + R * 0.22, hy + R * 0.5); ctx.stroke()  # a flat, closed mouth
    for side in (-1, 1):                                                                          # dark sockets (eyes drawn on top later)
        setc(ctx, '#2A2622', 0.55); ellipse(ctx, hx + side * R * 0.36, hy - R * 0.02, R * 0.27, R * 0.26); ctx.fill()
    ctx.save()                                                                                     # hood rim
    ctx.rectangle(hx - R * 1.5, hy - R * 1.6, R * 3.0, R * 3.2)
    ellipse(ctx, hx, hy + R * 0.12, R * 0.82, R * 0.95)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); ctx.clip()
    setc(ctx, jk); ellipse(ctx, hx, hy - 4 * s, R * 1.15, R * 1.2); ctx.fill()
    ctx.restore()
    g = cairo.LinearGradient(0, hy - R, 0, hy + R)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.85); g.add_color_stop_rgba(0.55, 0, 0, 0, 0.45); g.add_color_stop_rgba(1, 0, 0, 0, 0.2)
    ellipse(ctx, hx, hy + R * 0.12, R * 0.82, R * 0.95); ctx.set_source(g); ctx.fill()
    # knees + arms in front (they hide the face while the head is down)
    for side in (-1, 1):
        kx = cx + side * 50 * s
        ky = fy - 215 * s
        setc(ctx, _darken(look['pants'], 0.85)); rrect(ctx, kx - 40 * s, ky, 80 * s, 240 * s, 34 * s); ctx.fill()
        setc(ctx, look['pants']); ellipse(ctx, kx, ky + 8 * s, 58 * s, 50 * s); ctx.fill()
    for side in (-1, 1):
        sh = (cx + side * tw * 0.42, top + 40 * s)
        el = (cx + side * tw * 0.66, fy - 170 * s)
        hd_ = (cx + side * 16 * s, fy - 175 * s)
        thick_line(ctx, sh, el, 42 * s, hexc(jd))
        thick_line(ctx, el, hd_, 38 * s, hexc(jk))
    setc(ctx, look['skin']); ellipse(ctx, cx - 16 * s, fy - 175 * s, 22 * s, 18 * s); ctx.fill()
    ellipse(ctx, cx + 16 * s, fy - 177 * s, 22 * s, 18 * s); ctx.fill()
    # fingers dig into his sleeves: completely still


# ================================================================ Part 6 additions
# door_unit(sil_kind='police')       a backlit officer (peaked cap, shoulder radio) behind the wired glass
# deadbolt_close(who='corner', lever) the corner kid's gray hand unlocks the thumb-turn; lever 0..1 = pressed down
# nurse_office(police, stand, walk)  cruiser lights through the blinds; the corner kid stands up and walks to the door
# door_daylight(ctx, t, open_)       the nurse's door swings open onto a sunlit hallway: police + parents backlit
# school_front(ctx, t, ...)          outside, daylight: the school, cruisers, families; Jayden beside you; the nurse window
# nurse_window_out(ctx, t, ...)      close on the nurse's-office window from outside: you, sitting alone, not blinking
YOU_COPY = dict(LOOKS['you'])


def _corner_standing(ctx, t, stand, walk):
    """the hooded corner kid rising to his feet, then walking (side view, facing left) toward the door behind you.
    His face stays in the hood's shadow. Returns the head point."""
    u = ease(stand); w = clamp(walk)
    x = lerp(1250, -260, ease(w) * 0.85 + 0.15 * w)
    s = lerp(1.3, 2.6, ease(w))
    fy = lerp(1400, 1930, ease(w))
    look = dict(LOOKS['corner'])
    if w <= 0:
        pose = default_pose(); pose.update(arm_f=0.05, arm_b=0.05, look=(0.0, 0.2), tilt=0.06)
        facing = 0
    else:
        pose = walk_pose(w * 9.0); pose.update(look=(-1.0, 0.25), tilt=0.05)
        pose['bob'] *= 0.4
        facing = -1
    rise = (1 - u) * 300 * s
    ctx.save()
    ctx.rectangle(-600, -600, 2400, fy + 620); ctx.clip()           # hide what's still below the floor while rising
    ctx.translate(0, rise)
    pts = draw_character(ctx, x, fy, s, look, pose, facing=facing)
    # the hood up over his head and its shadow over the face
    hx, hy = x, fy - 390 * s - 60 * s + rise * 0
    R = 70 * s
    hy = fy - (190 + 200) * s - 62 * s
    if isinstance(pts, dict) and pts.get('head'):
        hx, hy = pts['head']
    ctx.save(); ctx.translate(hx, hy)
    setc(ctx, look['jacket_dark']); ctx.set_line_width(R * 0.22)
    ctx.arc(-facing * R * 0.15, -R * 0.05, R * 1.02, math.pi * 0.95, math.pi * 2.05); ctx.stroke(); ctx.new_path()
    g = cairo.LinearGradient(0, -R, 0, R)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.9); g.add_color_stop_rgba(0.6, 0, 0, 0, 0.6); g.add_color_stop_rgba(1, 0, 0, 0, 0.35)
    ellipse(ctx, 0, 0, R * 0.95, R * 1.02); ctx.set_source(g); ctx.fill()
    ctx.restore()
    ctx.restore()
    return (hx, hy + rise - R * 1.3)


def _backlit_person(ctx, cx, fy, s, kind='adult', a=1.0, sway=0.0, hug=0.0, rim='#FFE2B0'):
    """a figure standing in strong sunlight from behind: a dark shape with a warm rim. kind: 'police' (peaked cap,
    broad), 'adult', 'woman' (long hair), 'kid' (smaller, hoodie). hug 0..1 leans the top toward the left."""
    ctx.save(); ctx.translate(cx, fy); ctx.scale(s, s); ctx.rotate(-0.08 * hug + 0.01 * math.sin(sway))
    body = '#14100E'
    sh = {'police': 150, 'adult': 128, 'woman': 118, 'kid': 104}[kind]
    hgt = {'police': 1780, 'adult': 1720, 'woman': 1660, 'kid': 1450}[kind]
    setc(ctx, body, a)
    rrect(ctx, -sh * 0.42, -hgt * 0.48, sh * 0.36, hgt * 0.48, 20); ctx.fill()        # legs
    rrect(ctx, sh * 0.06, -hgt * 0.48, sh * 0.36, hgt * 0.48, 20); ctx.fill()
    rrect(ctx, -sh * 0.5 - 20, -hgt * 0.84, sh + 40, hgt * 0.4, 60); ctx.fill()        # torso + shoulders
    rrect(ctx, -sh * 0.62, -hgt * 0.80, 40, hgt * 0.34, 20); ctx.fill()                # arms
    rrect(ctx, sh * 0.62 - 40, -hgt * 0.80, 40, hgt * 0.34, 20); ctx.fill()
    hy = -hgt * 0.92
    ellipse(ctx, 0, hy, 62, 72); ctx.fill()                                            # head
    if kind == 'police':
        ellipse(ctx, 0, hy - 54, 78, 32); ctx.fill(); rrect(ctx, -82, hy - 44, 164, 20, 8); ctx.fill()
        ellipse(ctx, 0, hy - 22, 74, 14); ctx.fill()
        setc(ctx, '#E8D49A', 0.6 * a); poly(ctx, [(-70, -hgt * 0.74), (-48, -hgt * 0.745), (-30, -hgt * 0.74), (-36, -hgt * 0.715), (-64, -hgt * 0.715)]); ctx.fill()
    elif kind == 'woman':
        ctx.move_to(-70, hy - 30); ctx.curve_to(-80, hy - 120, 80, hy - 120, 70, hy - 30)
        ctx.curve_to(86, hy + 40, 90, hy + 100, 96, hy + 130); ctx.line_to(-96, hy + 130); ctx.curve_to(-90, hy + 100, -86, hy + 40, -70, hy - 30)
        ctx.close_path(); ctx.fill()
    elif kind == 'kid':
        ellipse(ctx, 0, hy + 70, 80, 34); ctx.fill()                                   # hood at the neck
    # warm rim light on the edges
    setc(ctx, rim, 0.55 * a); ctx.set_line_width(7)
    ctx.arc(0, hy, 66, math.pi * 1.05, math.pi * 1.75); ctx.stroke(); ctx.new_path()
    ctx.move_to(-sh * 0.5 - 20, -hgt * 0.5); ctx.line_to(-sh * 0.5 - 20, -hgt * 0.78); ctx.stroke()
    ctx.move_to(sh * 0.5 + 20, -hgt * 0.5); ctx.line_to(sh * 0.5 + 20, -hgt * 0.78); ctx.stroke()
    ctx.restore()


def _sun_hall(ctx, t, ox, oy, ow, oh, kid=0.0, people=1.0):
    """inside the open doorway: the hallway with the far doors thrown open onto sunlight, officers and parents
    backlit, dust in the beams; kid 0..1 = the corner kid's dark shape still in the doorway (fading into the light)"""
    ctx.save(); ctx.rectangle(ox, oy, ow, oh); ctx.clip()
    ctx.save(); ctx.translate(ox, oy); ctx.scale(ow / W, oh / H)
    hallway(ctx, t, cam_z=0.0, flicker=0.0, backpack=0.0, gym=1.0)
    setc(ctx, '#FFE9C4', 0.32); ctx.rectangle(0, 0, W, H); ctx.fill()               # daylight floods the hall
    glow(ctx, HV[0], HV[1] + 80, 900, '#FFF4DC', 0.95)                             # the far doors: open, pure sunlight
    glow(ctx, HV[0], HV[1] + 80, 420, '#FFFFFF', 0.9)
    for k in range(5):                                                             # light shafts
        a0 = -0.5 + k * 0.25
        g = cairo.LinearGradient(HV[0], HV[1], HV[0] + 900 * math.sin(a0), HV[1] + 1400)
        g.add_color_stop_rgba(0, 1, 0.96, 0.86, 0.22); g.add_color_stop_rgba(1, 1, 0.96, 0.86, 0.0)
        poly(ctx, [(HV[0] - 20, HV[1]), (HV[0] + 20, HV[1]), (HV[0] + 1100 * math.sin(a0) + 160, HV[1] + 1500),
                   (HV[0] + 1100 * math.sin(a0) - 160, HV[1] + 1500)]); ctx.set_source(g); ctx.fill()
    if people > 0:
        for (x, f, s_, kind, hug) in ((300, 1500, 0.42, 'woman', 1.0), (370, 1500, 0.30, 'kid', 0.0),
                                      (760, 1560, 0.48, 'police', 0.0), (610, 1240, 0.24, 'police', 0.0),
                                      (470, 1230, 0.22, 'adult', 0.0), (880, 1290, 0.26, 'adult', 0.5)):
            _backlit_person(ctx, x, f, s_, kind, people, t * 1.5 + x, hug)
    for k in range(40):                                                            # dust motes
        px_ = (k * 137.5 + t * (12 + k % 5)) % W; py_ = (k * 271.3 + t * (6 + k % 3) * (1 if k % 2 else -1)) % H
        setc(ctx, '#FFF4DC', 0.25 + 0.2 * math.sin(t * 2 + k)); circle(ctx, px_, py_, 3 + k % 3); ctx.fill()
    ctx.restore()
    if kid > 0:                                                                    # the corner kid, a shape in the door
        _backlit_person(ctx, ox + ow * 0.5, oy + oh + 40, 0.92, 'kid', kid, t, 0.0, rim='#FFFFFF')
    ctx.restore()


def door_daylight(ctx, t, open_=0.0, kid=1.0, people=1.0):
    """the nurse's-office door from inside (as nurse_door_in) swinging open, hinge left, onto a sunlit hallway;
    the room behind you lifts out of the dark as the light pours in."""
    u = ease(open_)
    vgrad(ctx, -300, -600, W + 600, 2312, '#C9D6C8', '#AFBFB0')
    vgrad(ctx, -300, 1712, W + 600, H + 600 - 1712, '#9AA39A', '#727B73')
    setc(ctx, '#7E8E80'); ctx.rectangle(-300, 1698, W + 600, 14); ctx.fill()
    setc(ctx, '#F2EEE4'); ctx.rectangle(860, 560, 160, 230); ctx.fill()
    setc(ctx, '#2A6F9E'); ctx.rectangle(860, 560, 160, 50); ctx.fill()
    text_c(ctx, 'WASH', 940, 596, 30, '#FFFFFF')
    setc(ctx, '#050A16', 0.8 * 0.45 * (1 - 0.8 * u)); ctx.rectangle(-300, -600, W + 600, H + 1200); ctx.fill()
    ox, oy, ow, oh = 230, 302, DOOR_W - 60, DOOR_H - 30
    setc(ctx, '#4E5862'); ctx.rectangle(200, 272, DOOR_W, DOOR_H); ctx.fill()
    _sun_hall(ctx, t, ox, oy, ow, oh, kid=kid, people=people)
    c = math.cos(u * math.pi * 0.47)
    ctx.save(); ctx.translate(200, 272); ctx.scale(max(c, 0.02), 1.0 - 0.06 * u)
    door_unit(ctx, t, 0, 0, 1.0, dark=0.45 * (1 - u), turn=0.0, tone=NURSE_TONE)
    setc(ctx, '#000000', 0.45 * u); ctx.rectangle(0, 0, DOOR_W, DOOR_H); ctx.fill()
    ctx.restore()
    g = cairo.LinearGradient(0, 1712, 0, H)                                        # sunlight across the floor
    g.add_color_stop_rgba(0, 1.0, 0.94, 0.80, 0.25 + 0.45 * u); g.add_color_stop_rgba(1, 1.0, 0.94, 0.80, 0.0)
    poly(ctx, [(230, 1712), (850, 1712), (1080 + 400 * u, H), (-400 * u, H)]); ctx.set_source(g); ctx.fill()
    glow(ctx, 540, 1000, 900, '#FFF1D6', 0.25 * u)


def _sky(ctx, y0, y1):
    vgrad(ctx, -400, y0, W + 800, y1 - y0, '#8DB8DE', '#DCE9F2')
    for (cx, cy, r) in ((150, y0 + 200, 120), (300, y0 + 170, 150), (820, y0 + 300, 130), (960, y0 + 270, 100)):
        setc(ctx, '#FFFFFF', 0.75); ellipse(ctx, cx, cy, r * 1.6, r * 0.6); ctx.fill()


NW = (640, 1040, 300, 330)          # school_front: the nurse's-office window on the facade (x, y, w, h)


def school_front(ctx, t, jay=1.0, walk=0.0, people=1.0, lights=1.0, window_lit=1.0, copy=0.0, cruisers=True):
    """outside, a bright cold morning: the single-storey brick school, a row of windows (one is the nurse's office, a red-cross sticker in the corner), cruisers with lights, families
    hugging on the lot; jay = Jayden walking right beside you (close, right side of frame); copy = a tiny seated shape
    behind the nurse window."""
    _sky(ctx, -600, 900)
    setc(ctx, '#3F5A3A'); ctx.rectangle(-400, 820, W + 800, 140); ctx.fill()            # trees behind
    for k in range(9):
        setc(ctx, '#355032'); circle(ctx, k * 150 - 40, 830 + 20 * math.sin(k), 110); ctx.fill()
    vgrad(ctx, -400, 880, W + 800, 640, '#9A5A44', '#7E4636')                           # brick facade
    setc(ctx, '#5E3428', 0.45)
    for k in range(22):
        yy = 900 + k * 28; ctx.rectangle(-400, yy, W + 800, 3); ctx.fill()
    setc(ctx, '#D9D4C8'); ctx.rectangle(-400, 870, W + 800, 30); ctx.fill()             # roof cap
    for k in range(-1, 5):                                                             # windows
        x = 40 + k * 300
        wx, wy, ww, wh = (x, 1040, 220, 330) if k != 2 else NW
        setc(ctx, '#E4E0D6'); ctx.rectangle(wx - 14, wy - 14, ww + 28, wh + 28); ctx.fill()
        vgrad(ctx, wx, wy, ww, wh, '#4C5E6C', '#2C3A46')
        if k == 2:
            setc(ctx, '#B9C9BC', 0.55 * window_lit); ctx.rectangle(wx, wy, ww, wh); ctx.fill()   # dim pale-green room
            for j in range(5):                                                                    # blinds pulled up
                setc(ctx, '#DCE6EE', 0.9); ctx.rectangle(wx, wy + j * 14, ww, 10); ctx.fill()
            if copy > 0:                                                                          # someone sitting there
                setc(ctx, '#7A2424', copy); rrect(ctx, wx + ww * 0.62, wy + wh * 0.55, 70, 120, 26); ctx.fill()
                setc(ctx, YOU_SKIN, copy); circle(ctx, wx + ww * 0.62 + 35, wy + wh * 0.5, 26); ctx.fill()
                setc(ctx, LOOKS['you']['hair'], copy); ctx.arc(wx + ww * 0.62 + 35, wy + wh * 0.5 - 4, 27, math.pi, 2 * math.pi); ctx.fill()
            setc(ctx, '#FFFFFF'); circle(ctx, wx + ww - 34, wy + wh - 34, 22); ctx.fill()         # red-cross sticker
            setc(ctx, '#C8302C'); ctx.rectangle(wx + ww - 40, wy + wh - 48, 12, 28); ctx.fill(); ctx.rectangle(wx + ww - 48, wy + wh - 40, 28, 12); ctx.fill()
        g = cairo.LinearGradient(wx, wy, wx + ww, wy + wh)                              # sky reflection on the glass
        g.add_color_stop_rgba(0, 1, 1, 1, 0.28); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.04); g.add_color_stop_rgba(1, 1, 1, 1, 0.12)
        ctx.rectangle(wx, wy, ww, wh); ctx.set_source(g); ctx.fill()
        setc(ctx, '#E4E0D6'); ctx.rectangle(wx + ww / 2 - 4, wy, 8, wh); ctx.fill()
    vgrad(ctx, -400, 1500, W + 800, H - 1500 + 400, '#5E6266', '#3E4246')               # parking lot
    setc(ctx, '#E8E6DA', 0.6)
    for k in range(-2, 9):
        poly(ctx, [(k * 170, 1540), (k * 170 + 8, 1540), (k * 260 - 300 + 12, H + 100), (k * 260 - 300, H + 100)]); ctx.fill()
    on = (t * 3) % 1 < 0.5
    for (cx, flip) in (((150, False), (930, True)) if cruisers else ()):                # cruisers
        setc(ctx, '#15181F'); rrect(ctx, cx - 190, 1460, 380, 130, 28); ctx.fill()
        setc(ctx, '#E4E6EA'); rrect(ctx, cx - 120, 1405, 240, 80, 24); ctx.fill()
        setc(ctx, '#1E2A3A'); rrect(ctx, cx - 100, 1418, 200, 40, 10); ctx.fill()
        setc(ctx, '#0E1014'); circle(ctx, cx - 110, 1592, 36); ctx.fill(); circle(ctx, cx + 110, 1592, 36); ctx.fill()
        a = on != flip
        setc(ctx, '#FF2A2A' if a else '#5A1010'); rrect(ctx, cx - 64, 1386, 60, 22, 6); ctx.fill()
        setc(ctx, '#2A6BFF' if not a else '#0F2A66'); rrect(ctx, cx + 4, 1386, 60, 22, 6); ctx.fill()
        glow(ctx, cx - 32 if a else cx + 32, 1396, 320, '#FF2A2A' if a else '#2A6BFF', 0.4 * lights)
    if people > 0:                                                                      # families on the lot
        pals = [('#3E5C76', '#E2B48E', '#5A3A22', 'short'), ('#7A4B8C', '#F1C9A5', '#C79A4B', 'long'),
                ('#6B6F78', '#8D5A3B', '#151010', 'short'), ('#B08A62', '#C68A5E', '#3A271C', 'long')]
        for i, (x, s_) in enumerate(((330, 0.55), (420, 0.42), (700, 0.5), (780, 0.4), (560, 0.36))):
            jk, sk, hr, hs = pals[i % 4]
            lk = dict(skin=sk, hair=hr, hairstyle=hs, jacket=jk, jacket_dark=_darken(jk, 0.8), pants='#2A2F3D',
                      shoes='#222222', pack=None, hood=False)
            p = default_pose(); p.update(arm_f=1.2 if i in (0, 2) else 0.3, elbow_f=0.9 if i in (0, 2) else 0.2,
                                         look=(1 if i % 2 == 0 else -1, 0.1), blink=blink_at(t, i), tilt=0.1 * (i % 2))
            draw_character(ctx, x + 6 * math.sin(t * 0.7 + i), 1640 + (i % 3) * 10, s_, lk, p, facing=1 if i % 2 == 0 else -1)
    glow(ctx, 900, 200, 900, '#FFF6E2', 0.25)                                         # sun, upper right
    if jay > 0:                                                                         # Jayden right beside you
        ph = walk * 7.0
        p = walk_pose(ph); p.update(look=(-1.0, 0.05), brow=0.5, mouth=0.0, blink=blink_at(t, 2, 3.4))
        p['arm_b'] = 0.1
        draw_character(ctx, 860, 2420 + 10 * math.sin(ph * 2), 2.7, 'jayden', p, facing=-1)


def nurse_window_out(ctx, t, glare=0.0, smile=0.0, palm=0.0, push=0.0):
    """close on the nurse's-office window from outside: brick around the frame, the sky reflected in the glass;
    inside, sitting alone on the cot by the window, YOU (your red hoodie, your face), perfectly still, eyes wide open,
    never blinking. glare 0..1 = the sky's reflection hides the face; smile 0..1 = the corners of the mouth lift;
    palm 0..1 = it raises a hand flat against the glass."""
    vgrad(ctx, 0, 0, W, H, '#9A5A44', '#7E4636')
    setc(ctx, '#5E3428', 0.45)
    for k in range(80):
        yy = k * 28; ctx.rectangle(0, yy, W, 3); ctx.fill()
        off = 0 if k % 2 else 60
        for j in range(10):
            ctx.rectangle(off + j * 120, yy, 3, 28); ctx.fill()
    fx, fy, fw, fh = 110, 330, 860, 1300
    setc(ctx, '#000000', 0.25); ctx.rectangle(fx - 30, fy - 20, fw + 80, fh + 70); ctx.fill()
    setc(ctx, '#E4E0D6'); ctx.rectangle(fx - 40, fy - 40, fw + 80, fh + 80); ctx.fill()
    setc(ctx, '#CFCAC0'); ctx.rectangle(fx - 60, fy + fh + 30, fw + 120, 40); ctx.fill()  # sill
    ctx.save(); ctx.rectangle(fx, fy, fw, fh); ctx.clip()
    # the room inside: dim, pale green, the blinds pulled up, the cot
    vgrad(ctx, fx, fy, fw, fh, '#8C9C90', '#5E6C62')
    setc(ctx, '#DCE6EE', 0.8)
    for j in range(6):
        ctx.rectangle(fx, fy + j * 22, fw, 15); ctx.fill()
    setc(ctx, '#3E5A6E'); rrect(ctx, fx - 60, fy + 1040, fw + 120, 90, 20); ctx.fill()    # cot
    setc(ctx, '#E9E4D8'); rrect(ctx, fx - 40, fy + 1024, fw + 80, 36, 12); ctx.fill()
    # you, sitting on the cot facing the window
    s = 2.55 * (1 + 0.06 * push)
    R = 70 * s
    hx, hy = 540, 780
    lk = dict(LOOKS['you'])
    setc(ctx, lk['jacket']); rrect(ctx, hx - R * 1.55, hy + R * 0.9, R * 3.1, R * 5, R * 0.9); ctx.fill()   # hoodie
    setc(ctx, lk['jacket_dark']); ellipse(ctx, hx, hy + R * 1.0, R * 1.0, R * 0.42); ctx.fill()              # hood at the neck
    setc(ctx, '#000000', 0.25); ctx.rectangle(hx - 3, hy + R * 1.4, 6, R * 3); ctx.fill()
    setc(ctx, '#E9EEF2', 0.7); ctx.set_line_width(R * 0.05)
    ctx.move_to(hx - R * 0.3, hy + R * 1.3); ctx.line_to(hx - R * 0.34, hy + R * 2.4); ctx.stroke()
    ctx.move_to(hx + R * 0.3, hy + R * 1.3); ctx.line_to(hx + R * 0.34, hy + R * 2.4); ctx.stroke()
    setc(ctx, _darken(lk['skin'], 0.82)); ctx.rectangle(hx - R * 0.3, hy + R * 0.6, R * 0.6, R * 0.5); ctx.fill()
    pose = default_pose(); pose.update(look=(0.0, 0.0), blink=0.0, brow=0.0, mouth=0.0)
    draw_head(ctx, hx, hy, s, lk, pose, 0)
    ctx.save(); ctx.translate(hx, hy)                                              # the stare: wide, pinpoint pupils
    for side in (-1, 1):
        ex, ey, er = side * R * 0.36, -R * 0.02, R * 0.2
        setc(ctx, '#F4F2EC'); ellipse(ctx, ex, ey, er * 1.12, er * 1.18); ctx.fill()
        setc(ctx, '#0E0B09'); circle(ctx, ex, ey, er * 0.17); ctx.fill()
        glow(ctx, ex, ey, er * 2.2, '#FFFFFF', 0.08)
    sm = ease(smile)                                                               # a flat mouth that slowly curves up
    setc(ctx, '#5A2E22'); ctx.set_line_width(R * 0.06); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-R * 0.28 - R * 0.06 * sm, R * 0.5 - R * 0.10 * sm)
    ctx.curve_to(-R * 0.1, R * 0.5 + R * 0.10 * sm, R * 0.1, R * 0.5 + R * 0.10 * sm, R * 0.28 + R * 0.06 * sm, R * 0.5 - R * 0.10 * sm)
    ctx.stroke()
    ctx.restore()
    if palm > 0:                                                                   # its hand flat on the glass
        pa = ease(palm)
        px_, py_ = hx + R * 1.9, lerp(hy + R * 4.5, hy + R * 0.6, pa)
        setc(ctx, lk['jacket']); thick_line(ctx, (hx + R * 1.2, hy + R * 2.2), (px_, py_ + R * 1.2), R * 0.55, hexc(lk['jacket']))
        ctx.save(); ctx.translate(px_, py_); ctx.scale(1.5, 1.5)
        setc(ctx, lk['skin']); rrect(ctx, -50, -30, 100, 115, 38); ctx.fill()
        for (fxx, fl, ang) in ((-40, 92, -0.28), (-14, 118, -0.09), (14, 122, 0.08), (40, 98, 0.27)):
            ctx.save(); ctx.translate(fxx, -18); ctx.rotate(ang); rrect(ctx, -12, -fl, 24, fl + 6, 12); ctx.fill(); ctx.restore()
        ctx.save(); ctx.translate(-46, 30); ctx.rotate(-1.0); rrect(ctx, -13, -78, 26, 84, 13); ctx.fill(); ctx.restore()
        setc(ctx, '#FFFFFF', 0.18); rrect(ctx, -50, -30, 100, 115, 38); ctx.fill()
        ctx.restore()
    setc(ctx, '#1E2A26', 0.28); ctx.rectangle(fx, fy, fw, fh); ctx.fill()          # the room is dim
    # glass: sky + clouds reflected, strong where glare is high
    g = cairo.LinearGradient(fx, fy, fx + fw, fy + fh)
    ga = 0.18 + 0.7 * glare
    g.add_color_stop_rgba(0, 0.86, 0.92, 0.97, ga); g.add_color_stop_rgba(0.45, 0.86, 0.92, 0.97, ga * 0.35)
    g.add_color_stop_rgba(0.6, 0.86, 0.92, 0.97, ga * 0.8); g.add_color_stop_rgba(1, 0.86, 0.92, 0.97, ga * 0.25)
    ctx.rectangle(fx, fy, fw, fh); ctx.set_source(g); ctx.fill()
    for (cx, cy, r) in ((300 + 10 * math.sin(t * 0.2), 520, 160), (780, 760, 120)):
        setc(ctx, '#FFFFFF', 0.12 + 0.3 * glare); ellipse(ctx, cx, cy, r * 1.7, r * 0.55); ctx.fill()
    ctx.restore()
    setc(ctx, '#FFFFFF'); circle(ctx, fx + fw - 70, fy + fh - 70, 44); ctx.fill()        # red-cross sticker
    setc(ctx, '#C8302C'); ctx.rectangle(fx + fw - 82, fy + fh - 98, 24, 56); ctx.fill(); ctx.rectangle(fx + fw - 98, fy + fh - 82, 56, 24); ctx.fill()


# ================================================================ Part 7 additions
# house_front(ctx, t, door=, mom=)      your house at dusk, warm windows, Mom in the open doorway
# mom_hug(ctx, t, squeeze=)             POV hug: Mom's cheek against yours, eyes shut, her arms around you
# dinner_table(ctx, t, talk=, smile=)   POV at the kitchen table: spaghetti, Mom across from you under a warm lamp
# teacher_class(ctx, t, talk=, smile=, stare=)  your homeroom teacher in the daylit classroom, smiling at you
# bedroom(ctx, t, night=, knock=, feet=, clock=)  POV from your bed: the bedroom door, window, nightstand clock
# bedroom_door_close(ctx, t, ...)       close on the bedroom door: the knob, the hallway light under it, feet shadows,
#                                       your hand rising toward the knob
LOOKS['mom_f'] = dict(skin='#C68A5E', hair='#3A271C', hairstyle='short', jacket='#B08A62', jacket_dark='#94724F',
                      pants='#2E3440', shoes='#3A2E26', pack=None, hood=False)      # front view: side locks drawn separately
LOOKS['teacher'] = dict(skin='#E8B996', hair='#6B3A22', hairstyle='short', jacket='#5E7F6A', jacket_dark='#4C6957',
                        sleeve='#5E7F6A', pants='#2E3440', shoes='#2A2A2A', pack=None, hood=False, glasses=True)


def _side_hair(ctx, hx, hy, R, col, tilt=0.0, length=1.7):
    """shoulder-length hair for a front-view head, drawn BEFORE the head/body: two locks framing the face (the
    engine's 'long' style is a block behind the head that shows under the chin like a beard in front view)"""
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(tilt); setc(ctx, col)
    for side in (-1, 1):
        ctx.move_to(side * R * 0.55, -R * 0.75)
        ctx.curve_to(side * R * 1.2, -R * 0.5, side * R * 1.15, R * 0.6, side * R * 1.08, R * length)
        ctx.line_to(side * R * 0.62, R * length * 0.92)
        ctx.curve_to(side * R * 0.75, R * 0.5, side * R * 0.7, -R * 0.2, side * R * 0.3, -R * 0.6)
        ctx.close_path(); ctx.fill()
    ctx.restore()


def _closed_eyes(ctx, hx, hy, R, tilt=0.0, col='#3A2418'):
    """happy closed eyes (downward arcs) over a front-view head drawn with blink=1"""
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(tilt)
    setc(ctx, LOOKS['mom_f']['skin'])
    for side in (-1, 1):
        ellipse(ctx, side * R * 0.36, -R * 0.02, R * 0.24, R * 0.1); ctx.fill()
    setc(ctx, col); ctx.set_line_width(R * 0.06); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for side in (-1, 1):
        ctx.arc(side * R * 0.36, -R * 0.08, R * 0.17, math.pi * 0.15, math.pi * 0.85); ctx.stroke(); ctx.new_path()
    ctx.restore()


def house_front(ctx, t, door=1.0, mom=1.0, walk=0.0):
    """your house at dusk: violet-orange sky, a two-storey house with warm windows, the porch light on, the front
    door open and Mom standing in the doorway, backlit, arms out. walk = seconds walking up the path (camera bob)."""
    vgrad(ctx, -400, -600, W + 800, 1600, '#2B2546', '#D98250')
    glow(ctx, 200, 980, 600, '#FFB070', 0.35)
    setc(ctx, '#1A1A24')                                                             # trees
    for k in range(10):
        circle(ctx, k * 130 - 100, 930 + 30 * math.sin(k * 1.7), 120); ctx.fill()
    hx0, hy0, hw, hh = 140, 560, 800, 820                                            # house body
    setc(ctx, '#C9BBA6'); ctx.rectangle(hx0, hy0, hw, hh); ctx.fill()
    setc(ctx, '#B3A48E', 0.6)
    for k in range(30):
        ctx.rectangle(hx0, hy0 + k * 28, hw, 3); ctx.fill()                         # siding
    setc(ctx, '#3A2E34'); poly(ctx, [(hx0 - 60, hy0 + 10), (hx0 + hw / 2, 250), (hx0 + hw + 60, hy0 + 10)]); ctx.fill()   # roof
    setc(ctx, '#2A2128'); ctx.rectangle(hx0 - 60, hy0, hw + 120, 26); ctx.fill()
    for (wx, wy) in ((200, 640), (700, 640), (200, 1000)):                           # warm windows
        setc(ctx, '#EDE6DA'); ctx.rectangle(wx - 12, wy - 12, 204, 244); ctx.fill()
        vgrad(ctx, wx, wy, 180, 220, '#FFD58A', '#F0A858')
        setc(ctx, '#EDE6DA'); ctx.rectangle(wx + 86, wy, 8, 220); ctx.fill(); ctx.rectangle(wx, wy + 106, 180, 8); ctx.fill()
        glow(ctx, wx + 90, wy + 110, 220, '#FFC878', 0.3)
    dx, dy, dw, dh = 600, 1000, 220, 380                                             # front door
    setc(ctx, '#EDE6DA'); ctx.rectangle(dx - 18, dy - 18, dw + 36, dh + 18); ctx.fill()
    u = ease(door)
    vgrad(ctx, dx, dy, dw, dh, '#FFE4AE', '#F6B868')                                 # warm hallway light
    glow(ctx, dx + dw / 2, dy + dh / 2, 420, '#FFD89A', 0.45 * u)
    if mom > 0:
        ctx.save(); ctx.translate(dx + dw / 2, 0); ctx.scale(1.75, 1); ctx.translate(-dx - dw / 2, 0)
        _backlit_person(ctx, dx + dw / 2, dy + dh - 6, 0.205, 'woman', mom, t, 0.0, rim='#FFF0D0')
        ctx.restore()
    ctx.save(); ctx.translate(dx, dy); ctx.scale(max(0.05, 1 - 0.85 * u), 1)          # the door, swung in
    setc(ctx, '#7A2E2A'); ctx.rectangle(0, 0, dw, dh); ctx.fill()
    setc(ctx, '#5E2220'); ctx.rectangle(24, 30, dw - 48, 140); ctx.fill(); ctx.rectangle(24, 200, dw - 48, 150); ctx.fill()
    ctx.restore()
    glow(ctx, dx - 50, dy + 40, 120, '#FFE6B0', 0.8)                                # porch light
    setc(ctx, '#FFF2D0'); circle(ctx, dx - 50, dy + 40, 14); ctx.fill()
    setc(ctx, '#7C7466'); poly(ctx, [(dx - 40, dy + dh), (dx + dw + 40, dy + dh), (dx + dw + 40, dy + dh + 40), (dx - 40, dy + dh + 40)]); ctx.fill()  # step
    vgrad(ctx, -400, 1380, W + 800, H - 1380 + 400, '#2E3A28', '#1C2418')            # lawn
    vgrad(ctx, 0, 1420, W, 600, '#8E8678', '#6E6658')                               # the path to the door
    ctx.save(); ctx.new_path()
    poly(ctx, [(dx - 10, 1420), (dx + dw + 10, 1420), (W + 200, H + 100), (-100, H + 100)]); ctx.clip()
    vgrad(ctx, -200, 1420, W + 400, 600, '#9A9284', '#5E584C')
    setc(ctx, '#4E483E', 0.6)
    for k in range(8):
        yy = 1420 + (k / 8) ** 1.6 * 560; ctx.rectangle(-200, yy, W + 400, 4 + k); ctx.fill()
    ctx.restore()
    g = cairo.LinearGradient(0, 1380, 0, H)                                          # warm spill down the path
    g.add_color_stop_rgba(0, 1, 0.85, 0.55, 0.35 * u); g.add_color_stop_rgba(1, 1, 0.85, 0.55, 0.0)
    poly(ctx, [(dx, 1400), (dx + dw, 1400), (dx + dw + 250, H), (dx - 250, H)]); ctx.set_source(g); ctx.fill()
    setc(ctx, '#2A2A30'); ctx.rectangle(110, 1300, 14, 260); ctx.fill()               # mailbox
    setc(ctx, '#3E4048'); rrect(ctx, 60, 1250, 120, 70, 30); ctx.fill()
    setc(ctx, '#C8302C'); ctx.rectangle(160, 1225, 10, 50); ctx.fill()


def mom_hug(ctx, t, squeeze=1.0, warm=1.0):
    """POV hug in the warm hallway: Mom's face right against yours (left of frame), eyes shut, a tired relieved
    smile; her arms wrap around you from both sides at the bottom of the frame."""
    u = ease(squeeze)
    vgrad(ctx, 0, 0, W, H, '#5A3A26', '#2A1A12')                                     # warm hallway, out of focus
    for (x, y, r, c, a) in ((820, 360, 160, '#FFD89A', 0.55), (960, 760, 110, '#FFC070', 0.4), (700, 1180, 200, '#FFB060', 0.3),
                            (180, 260, 90, '#FFE0A8', 0.35), (1000, 1500, 140, '#FFC888', 0.25)):
        glow(ctx, x, y, r * 2.2, c, a * warm)
        setc(ctx, c, 0.18 * warm); circle(ctx, x, y, r * 0.55); ctx.fill()
    setc(ctx, '#C8B49A', 0.25); ctx.rectangle(560, 0, 30, H); ctx.fill()              # a door frame, blurred
    s = 4.6 * (1 + 0.04 * u)
    R = 70 * s
    hx, hy = 330 + 30 * u, 880 + 10 * math.sin(t * 1.3)
    lk = LOOKS['mom_f']
    _side_hair(ctx, hx, hy, R, lk['hair'], 0.22 + 0.04 * u, 2.0)
    setc(ctx, lk['jacket']); rrect(ctx, hx - R * 1.6, hy + R * 0.95, R * 3.4, R * 3.0, R * 0.9); ctx.fill()   # shoulder
    setc(ctx, _darken(lk['skin'], 0.82)); ctx.rectangle(hx - R * 0.32, hy + R * 0.6, R * 0.64, R * 0.55); ctx.fill()
    pose = default_pose(); pose.update(blink=1.0, smile=0.75, mouth=0.0, brow=-0.5, tilt=0.22 + 0.04 * u, look=(0.0, 0.0))
    draw_head(ctx, hx, hy, s, lk, pose, 0)
    _closed_eyes(ctx, hx, hy, R, pose['tilt'])
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(pose['tilt'])                      # a tear on her cheek
    setc(ctx, '#DDEFFF', 0.8); ellipse(ctx, -R * 0.42, R * 0.32, R * 0.05, R * 0.08); ctx.fill()
    ctx.restore()
    for side, sx in ((-1, -80), (1, W + 80)):                                        # her arms around you
        y0 = lerp(H + 300, 1500, u)
        ctx.save(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        setc(ctx, '#9A7650'); ctx.set_line_width(170)
        ctx.move_to(sx, y0 + 200); ctx.curve_to(sx - side * 260, y0, W / 2 - side * 300, y0 + 60, W / 2 + side * 60, y0 + 160 - 40 * u); ctx.stroke()
        setc(ctx, lk['jacket_dark'], 0.5); ctx.set_line_width(14)
        ctx.move_to(sx, y0 + 260); ctx.curve_to(sx - side * 260, y0 + 60, W / 2 - side * 300, y0 + 120, W / 2 + side * 60, y0 + 220 - 40 * u); ctx.stroke()
        ctx.restore()
    glow(ctx, 760, 500, 700, '#FFD9A0', 0.18 * warm)


def dinner_table(ctx, t, talk=0.0, smile=1.0):
    """POV at the kitchen table at night: a plate of spaghetti and a glass in front of you, Mom across the table
    smiling at you under a warm pendant lamp; the window behind her is dark blue."""
    vgrad(ctx, -200, -400, W + 400, 1800, '#C79A6A', '#8E6A48')                       # warm kitchen wall
    setc(ctx, '#1E2A44'); ctx.rectangle(600, 380, 380, 440); ctx.fill()               # night window
    setc(ctx, '#E9E1D2'); ctx.set_line_width(18); ctx.rectangle(600, 380, 380, 440); ctx.stroke()
    ctx.rectangle(784, 380, 12, 440); ctx.fill()
    setc(ctx, '#3A4A6A', 0.6); circle(ctx, 880, 470, 26); ctx.fill()                  # moon
    setc(ctx, '#6E5034'); ctx.rectangle(60, 520, 360, 26); ctx.fill()                 # a shelf with jars
    for k, c in enumerate(('#C8302C', '#E3B23C', '#5E7F6A', '#3E5C76')):
        setc(ctx, c); rrect(ctx, 80 + k * 85, 430, 60, 90, 12); ctx.fill()
    setc(ctx, '#2A2A2A'); ctx.rectangle(538, -100, 4, 330); ctx.fill()                # pendant lamp
    setc(ctx, '#2E3A34'); poly(ctx, [(460, 300), (620, 300), (580, 220), (500, 220)]); ctx.fill()
    glow(ctx, 540, 320, 700, '#FFD39A', 0.5)
    setc(ctx, '#FFF0C8'); ellipse(ctx, 540, 302, 70, 14); ctx.fill()
    # Mom, sitting across the table
    p = default_pose(); p.update(arm_f=0.6, elbow_f=1.4, arm_b=0.6, elbow_b=1.4, smile=smile, mouth=0.25 * talk_at(t, talk > 0) if talk else 0.0,
                                 blink=blink_at(t, 3, 3.1), look=(0.0, 0.05), tilt=0.06 * math.sin(t * 0.8))
    _side_hair(ctx, 420, 1900 - 452 * 2.1, 70 * 2.1, LOOKS['mom_f']['hair'], 0.0, 1.8)
    draw_character(ctx, 420, 1900, 2.1, 'mom_f', p, facing=0)
    # the table
    vgrad(ctx, -200, 1300, W + 400, 800, '#8A5A36', '#5E3C22')
    setc(ctx, '#6E4428'); ctx.rectangle(-200, 1300, W + 400, 14); ctx.fill()
    setc(ctx, '#F2EEE6'); ellipse(ctx, 420, 1390, 150, 34); ctx.fill()                 # Mom's plate
    setc(ctx, '#E8C070'); ellipse(ctx, 420, 1384, 80, 16); ctx.fill()
    setc(ctx, '#F4F2EC'); ellipse(ctx, 540, 1700, 380, 130); ctx.fill()                # your plate
    setc(ctx, '#DCD6CA'); ellipse(ctx, 540, 1700, 300, 98); ctx.fill()
    for k in range(26):                                                               # spaghetti
        a0 = k * 0.6
        setc(ctx, '#F0C878' if k % 3 else '#E2B060'); ctx.set_line_width(9)
        ctx.arc(540 + 70 * math.cos(a0), 1690 + 22 * math.sin(a0), 70 + (k % 5) * 14, a0, a0 + 2.2); ctx.stroke(); ctx.new_path()
    setc(ctx, '#B83A2A'); ellipse(ctx, 540, 1660, 120, 40); ctx.fill()                 # sauce
    setc(ctx, '#8E2A1E'); circle(ctx, 500, 1652, 22); ctx.fill(); circle(ctx, 580, 1668, 20); ctx.fill()
    setc(ctx, '#BFC4CC'); rrect(ctx, 920, 1500, 24, 300, 10); ctx.fill()              # fork
    setc(ctx, '#DDEAF2', 0.45); rrect(ctx, 120, 1420, 130, 230, 18); ctx.fill()        # glass of water
    setc(ctx, '#FFFFFF', 0.5); rrect(ctx, 138, 1440, 18, 180, 8); ctx.fill()
    glow(ctx, 540, 900, 900, '#FFC888', 0.12)


def teacher_class(ctx, t, talk=0.0, smile=1.0, stare=0.0, close=0.0):
    """your homeroom teacher in the daylit classroom (glasses, green cardigan), standing in front of the board and
    smiling at you; stare 0..1 = she stops blinking and the smile holds a beat too long."""
    from lock_sets import classroom
    ctx.save(); ctx.translate(540, 900); ctx.scale(1.15, 1.15); ctx.translate(-540, -900)
    classroom(ctx, t, dark=0.0)
    ctx.restore()
    setc(ctx, '#F4E8D0', 0.18); ctx.rectangle(0, 0, W, H); ctx.fill()                 # soft daylight haze
    setc(ctx, '#2A3A30', 0.25); rrect(ctx, 80, 1060, 920, 60, 10); ctx.fill()          # her desk edge
    p = default_pose()
    p.update(arm_f=0.1, elbow_f=0.2, arm_b=0.1, elbow_b=0.2, smile=smile, mouth=0.3 * talk_at(t, talk > 0) if talk else 0.0,
             blink=0.0 if stare > 0 else blink_at(t, 1, 3.3), look=(0.0, 0.05), brow=-0.2, tilt=0.05 + 0.05 * stare)
    s = lerp(2.5, 3.6, ease(close))
    fy = lerp(2050, 2650, ease(close))
    _side_hair(ctx, 540, fy - 452 * s, 70 * s, LOOKS['teacher']['hair'], p['tilt'], 1.5)
    draw_character(ctx, 540, fy, s, 'teacher', p, facing=0)


def _clock_digits(ctx, x, y, s, txt, col='#FF3B30', a=1.0):
    """seven-segment style digits for the nightstand clock"""
    segs = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc',
            '8': 'abcdefg', '9': 'abcfgd'}
    cx = x
    for ch in txt:
        if ch == ':':
            setc(ctx, col, a); circle(ctx, cx + 6 * s, y + 14 * s, 3.5 * s); ctx.fill(); circle(ctx, cx + 6 * s, y + 34 * s, 3.5 * s); ctx.fill()
            cx += 16 * s; continue
        on = segs.get(ch, '')
        w_, h_ = 22 * s, 24 * s
        pos = {'a': (0, 0, 1), 'g': (0, h_, 1), 'd': (0, 2 * h_, 1), 'f': (0, 0, 0), 'b': (w_, 0, 0), 'e': (0, h_, 0), 'c': (w_, h_, 0)}
        for k, (ox, oy, hor) in pos.items():
            setc(ctx, col, a if k in on else 0.08 * a)
            if hor:
                rrect(ctx, cx + ox + 2 * s, y + oy - 2 * s, w_ - 4 * s, 4.5 * s, 2 * s)
            else:
                rrect(ctx, cx + ox - 2 * s, y + oy + 2 * s, 4.5 * s, h_ - 4 * s, 2 * s)
            ctx.fill()
        glow(ctx, cx + w_ / 2, y + h_, 30 * s, col, 0.12 * a)
        cx += 32 * s


BD = (560, 470, 340, 1080)            # bedroom(): the bedroom door on screen (x, y, w, h)


def _feet_shadows(ctx, x0, x1, gy, a, t, wide=1.0):
    """two dark shapes breaking the strip of hallway light under a door, and their long shadows on the floor"""
    if a <= 0:
        return
    mid = (x0 + x1) / 2
    for side in (-1, 1):
        fx = mid + side * (x1 - x0) * 0.13 * wide + 2 * math.sin(t * 0.7)
        setc(ctx, '#050302', 0.92 * a); rrect(ctx, fx - (x1 - x0) * 0.08, gy - 2, (x1 - x0) * 0.16, 14, 5); ctx.fill()


def bedroom(ctx, t, night=1.0, knock=0.0, feet=0.0, clock='3:04', lamp=0.0, hall=1.0, door_lean=0.0, dawn=0.0):
    """POV from your bed: the end of the bed under the blanket, your bedroom wall with the door (white, closed; the
    hallway light glowing in the gap under it), a window with curtains, posters, the nightstand clock (red digits).
    night 0..1 = daylight -> moonlit dark; knock 0..1 = the door jolts in its frame; feet 0..1 = two shadows stand in
    the gap; lamp 0..1 = the bedside lamp on (warm); hall 0..1 = hallway light under the door;
    dawn 0..1 (Part 8) = sunrise in the window: pink-orange sky, a warm sun shaft across the room."""
    vgrad(ctx, -200, -400, W + 400, 1900, '#7C8FA6', '#62758C')                       # blue-gray walls
    setc(ctx, '#9AA9BA'); ctx.rectangle(-200, 1480, W + 400, 22); ctx.fill()          # skirting
    vgrad(ctx, -200, 1500, W + 400, 600, '#7A6450', '#5A4838')                        # floor
    wx, wy, ww, wh = 70, 420, 360, 520                                                # window
    setc(ctx, '#E6E2D8'); ctx.rectangle(wx - 16, wy - 16, ww + 32, wh + 32); ctx.fill()
    vgrad(ctx, wx, wy, ww, wh, lerp_hex('#BFD8F0', '#0E1A30', night), lerp_hex('#E6F0FA', '#1C2C48', night))
    if night > 0.3 and dawn < 0.5:
        setc(ctx, '#E8EEF8', night * (1 - 2 * dawn)); circle(ctx, wx + 250, wy + 130, 34); ctx.fill()
        glow(ctx, wx + 250, wy + 130, 160, '#CFE0FF', 0.35 * night * (1 - 2 * dawn))
    if dawn > 0:                                                                      # sunrise
        ctx.save(); ctx.rectangle(wx, wy, ww, wh); ctx.clip()
        g = cairo.LinearGradient(0, wy, 0, wy + wh)
        g.add_color_stop_rgba(0, 0.36, 0.42, 0.68, dawn); g.add_color_stop_rgba(0.55, 0.98, 0.62, 0.52, dawn)
        g.add_color_stop_rgba(1, 1.0, 0.84, 0.56, dawn)
        ctx.rectangle(wx, wy, ww, wh); ctx.set_source(g); ctx.fill()
        glow(ctx, wx + 140, wy + wh - 40, 260, '#FFE2A0', 0.9 * dawn)
        setc(ctx, '#FFF4D6', dawn); circle(ctx, wx + 140, wy + wh - 30 + 60 * (1 - dawn), 46); ctx.fill()
        setc(ctx, '#2A2430', 0.85 * dawn)                                             # rooftops across the street
        poly(ctx, [(wx, wy + wh), (wx, wy + wh - 70), (wx + 90, wy + wh - 130), (wx + 180, wy + wh - 70), (wx + 230, wy + wh - 70),
                   (wx + 300, wy + wh - 115), (wx + ww, wy + wh - 60), (wx + ww, wy + wh)]); ctx.fill()
        ctx.restore()
    setc(ctx, '#E6E2D8'); ctx.rectangle(wx + ww / 2 - 6, wy, 12, wh); ctx.fill(); ctx.rectangle(wx, wy + wh / 2 - 6, ww, 12); ctx.fill()
    for (cx_, side) in ((wx - 40, -1), (wx + ww + 40, 1)):                           # curtains
        setc(ctx, '#3E5C76'); poly(ctx, [(cx_ - 50, wy - 60), (cx_ + 50, wy - 60), (cx_ + 30 + side * 10, wy + wh + 80), (cx_ - 60, wy + wh + 80)]); ctx.fill()
    setc(ctx, '#2C2C30'); ctx.rectangle(wx - 110, wy - 70, ww + 220, 12); ctx.fill()
    for (px_, py_, pw_, ph_, c1, c2) in ((470, 360, 140, 200, '#E3B23C', '#9B2F2F'), (930, 420, 120, 170, '#3F7A5A', '#E9E4D8')):
        setc(ctx, c1); ctx.rectangle(px_, py_, pw_, ph_); ctx.fill()                  # posters
        setc(ctx, c2); circle(ctx, px_ + pw_ / 2, py_ + ph_ * 0.42, pw_ * 0.28); ctx.fill()
        setc(ctx, c2); ctx.rectangle(px_ + 14, py_ + ph_ - 40, pw_ - 28, 14); ctx.fill()
    # the door
    dx, dy, dw, dh = BD
    jolt = knock * 6 * math.sin(t * 90)
    setc(ctx, '#E9E4D8'); ctx.rectangle(dx - 26, dy - 26, dw + 52, dh + 26); ctx.fill()     # frame
    setc(ctx, '#C9C3B5'); ctx.rectangle(dx - 6, dy - 6, dw + 12, dh + 6); ctx.fill()
    ctx.save(); ctx.translate(jolt + door_lean * 4, 0)
    setc(ctx, '#F0ECE2'); ctx.rectangle(dx, dy, dw, dh - 12); ctx.fill()
    setc(ctx, '#D8D2C4')
    for (ox, oy, ow, oh) in ((0.12, 0.05, 0.33, 0.38), (0.55, 0.05, 0.33, 0.38), (0.12, 0.5, 0.33, 0.42), (0.55, 0.5, 0.33, 0.42)):
        ctx.set_line_width(6); ctx.rectangle(dx + ox * dw, dy + oy * dh, ow * dw, oh * dh); ctx.stroke()
    kx, ky = dx + dw - 46, dy + dh * 0.52                                             # knob
    setc(ctx, '#B8A070'); circle(ctx, kx, ky, 24); ctx.fill()
    setc(ctx, '#E8D8A8'); circle(ctx, kx - 6, ky - 6, 9); ctx.fill()
    ctx.restore()
    gy = dy + dh - 12                                                                 # the gap under the door
    setc(ctx, '#FFD89A', hall); ctx.rectangle(dx + 4, gy, dw - 8, 12); ctx.fill()
    _feet_shadows(ctx, dx, dx + dw, gy, feet, t)
    g = cairo.LinearGradient(0, gy, 0, gy + 160)                                     # spill on the floor
    g.add_color_stop_rgba(0, 1, 0.85, 0.55, 0.35 * hall); g.add_color_stop_rgba(1, 1, 0.85, 0.55, 0)
    poly(ctx, [(dx, gy + 12), (dx + dw, gy + 12), (dx + dw + 120, gy + 160), (dx - 120, gy + 160)]); ctx.set_source(g); ctx.fill()
    if feet > 0:                                                                      # the shadows they cast
        for side in (-1, 1):
            fx = dx + dw / 2 + side * dw * 0.13
            setc(ctx, '#000000', 0.45 * feet)
            poly(ctx, [(fx - dw * 0.08, gy + 12), (fx + dw * 0.08, gy + 12), (fx + side * 30 + dw * 0.13, gy + 150), (fx + side * 30 - dw * 0.13, gy + 150)]); ctx.fill()
    # nightstand + clock (left, near)
    setc(ctx, '#5A4030'); rrect(ctx, -60, 1280, 300, 420, 12); ctx.fill()
    setc(ctx, '#4A3426'); ctx.rectangle(-60, 1280, 300, 24); ctx.fill()
    setc(ctx, '#1A1A1E'); rrect(ctx, 20, 1170, 200, 112, 16); ctx.fill()
    _clock_digits(ctx, 42, 1192, 1.35, clock)
    setc(ctx, '#C8B49A'); poly(ctx, [(120, 1100), (200, 1100), (230, 1170), (90, 1170)]); ctx.fill()   # lamp shade (over clock)
    ctx.rectangle(150, 1060, 12, 40); ctx.fill()
    if lamp > 0:
        glow(ctx, 160, 1140, 520, '#FFC878', 0.5 * lamp)
    # darkness
    if night > 0:
        setc(ctx, '#06101E', 0.72 * night * (1 - 0.5 * lamp)); ctx.rectangle(-200, -400, W + 400, H + 800); ctx.fill()
        g = cairo.LinearGradient(wx, wy, wx + 700, wy + 1300)                         # moonlight shaft
        g.add_color_stop_rgba(0, 0.75, 0.85, 1, 0.16 * night); g.add_color_stop_rgba(1, 0.75, 0.85, 1, 0)
        poly(ctx, [(wx, wy), (wx + ww, wy), (wx + ww + 700, H), (wx + 200, H)]); ctx.set_source(g); ctx.fill()
        setc(ctx, '#FFD89A', hall * night); ctx.rectangle(dx + 4, gy, dw - 8, 12); ctx.fill()   # the gap still glows
        _feet_shadows(ctx, dx, dx + dw, gy, feet, t)
        glow(ctx, dx + dw / 2, gy, 260, '#FFD08A', 0.22 * hall * night)
        _clock_digits(ctx, 42, 1192, 1.35, clock)
    else:
        setc(ctx, '#FFF6E0', 0.12); ctx.rectangle(-200, -400, W + 400, H + 800); ctx.fill()
    if dawn > 0:                                                                      # warm sun shaft across the room
        g = cairo.LinearGradient(wx, wy, wx + 900, wy + 1200)
        g.add_color_stop_rgba(0, 1, 0.78, 0.5, 0.32 * dawn); g.add_color_stop_rgba(1, 1, 0.78, 0.5, 0)
        poly(ctx, [(wx, wy + 120), (wx + ww, wy), (W + 300, wy + 900), (wx + 500, H)]); ctx.set_source(g); ctx.fill()
        setc(ctx, '#FFB070', 0.08 * dawn); ctx.rectangle(-200, -400, W + 400, H + 800); ctx.fill()
    # the end of your bed, the blanket over your feet
    by = 1640
    ctx.save()
    ctx.move_to(-200, by + 60); ctx.curve_to(150, by - 60, 330, by + 10, 470, by - 20)
    ctx.curve_to(620, by - 70, 760, by + 30, 1280, by + 10); ctx.line_to(1280, H + 200); ctx.line_to(-200, H + 200); ctx.close_path()
    setc(ctx, lerp_hex('#3E6B8A', '#16263A', night)); ctx.fill()
    setc(ctx, lerp_hex('#E9E4D8', '#3A4250', night), 0.5)
    for k in range(4):
        ctx.set_line_width(10); ctx.move_to(-200, by + 140 + k * 70); ctx.curve_to(300, by + 90 + k * 70, 700, by + 160 + k * 70, 1280, by + 120 + k * 70); ctx.stroke()
    ctx.restore()


def lerp_hex(c1, c2, f):
    a, b = hexc(c1), hexc(c2)
    f = clamp(f)
    return '#%02X%02X%02X' % tuple(int(255 * (a[i] + (b[i] - a[i]) * f)) for i in range(3))


def bedroom_door_close(ctx, t, knock=0.0, feet=1.0, hand=0.0, hover=0.0, breath=0.0):
    """close on the lower half of the bedroom door at night: the brass knob, the strip of hallway light under the
    door with two feet standing in it; hand 0..1 = your hand (red sleeve) rises from the bottom right toward the
    knob, hover 0..1 = fingers almost on it, trembling. The knob never turns by itself."""
    jolt = knock * 10 * math.sin(t * 90)
    vgrad(ctx, -200, -200, W + 400, 1800, '#1A2434', '#121A26')                       # wall in the dark
    setc(ctx, '#2A3442'); ctx.rectangle(80, -200, 900, 1800); ctx.fill()              # frame
    ctx.save(); ctx.translate(jolt, 0)
    vgrad(ctx, 110, -200, 840, 1790, '#3A4252', '#2C3442')                            # door face
    setc(ctx, '#232A36'); ctx.set_line_width(12)
    ctx.rectangle(190, -100, 280, 820); ctx.stroke(); ctx.rectangle(590, -100, 280, 820); ctx.stroke()
    ctx.rectangle(190, 860, 280, 640); ctx.stroke(); ctx.rectangle(590, 860, 280, 640); ctx.stroke()
    kx, ky = 820, 900
    setc(ctx, '#3A3020'); circle(ctx, kx, ky, 92); ctx.fill()                          # rose
    setc(ctx, '#8C7448'); circle(ctx, kx, ky, 70); ctx.fill()                          # knob
    setc(ctx, '#C4AA70'); circle(ctx, kx - 18, ky - 20, 26); ctx.fill()
    setc(ctx, '#FFE2A0', 0.25); circle(ctx, kx + 10, ky + 30, 30); ctx.fill()          # hall light catching it
    ctx.restore()
    gy = 1590
    setc(ctx, '#FFD89A'); ctx.rectangle(110, gy, 840, 26); ctx.fill()
    glow(ctx, 530, gy + 13, 520, '#FFD08A', 0.35)
    if feet > 0:
        for side in (-1, 1):
            fx = 530 + side * 120 + 3 * math.sin(t * 0.6)
            setc(ctx, '#040302', feet); rrect(ctx, fx - 80, gy - 4, 160, 34, 10); ctx.fill()
            setc(ctx, '#000000', 0.5 * feet)
            poly(ctx, [(fx - 80, gy + 26), (fx + 80, gy + 26), (fx + side * 60 + 120, H + 50), (fx + side * 60 - 120, H + 50)]); ctx.fill()
    vgrad(ctx, -200, gy + 26, W + 400, H - gy, '#2A2018', '#140E0A')                  # floor
    g = cairo.LinearGradient(0, gy + 26, 0, H)
    g.add_color_stop_rgba(0, 1, 0.85, 0.55, 0.3); g.add_color_stop_rgba(1, 1, 0.85, 0.55, 0)
    poly(ctx, [(110, gy + 26), (950, gy + 26), (1180, H), (-120, H)]); ctx.set_source(g); ctx.fill()
    if feet > 0:
        for side in (-1, 1):
            fx = 530 + side * 120
            setc(ctx, '#000000', 0.55 * feet)
            poly(ctx, [(fx - 80, gy + 26), (fx + 80, gy + 26), (fx + side * 60 + 130, H + 50), (fx + side * 60 - 130, H + 50)]); ctx.fill()
    if breath > 0:                                                                    # the door "breathes": dust in the light
        for k in range(14):
            px_ = 150 + (k * 61 + t * 30) % 760; py_ = gy - 10 - ((k * 37 + t * 50 * (1 + k % 3)) % 120)
            setc(ctx, '#FFE6B0', 0.35 * breath); circle(ctx, px_, py_, 3); ctx.fill()
    if hand > 0:                                                                      # your hand, rising to the knob
        u = ease(hand)
        tx, ty = lerp(1260, 945, u), lerp(2300, 1110, u)
        tr = hover * 5 * math.sin(t * 31)
        tx += tr; ty += tr * 0.6
        thick_line(ctx, (1300, 2400), (tx + 60, ty + 180), 230, hexc(YOU_SLEEVE))
        setc(ctx, LOOKS['you']['jacket_dark']); ctx.set_line_width(26)
        ctx.move_to(tx - 30, ty + 150); ctx.line_to(tx + 150, ty + 210); ctx.stroke()  # cuff
        ctx.save(); ctx.translate(tx, ty); ctx.rotate(-0.4); ctx.scale(1.3, 1.3)
        setc(ctx, YOU_SKIN); rrect(ctx, -70, -60, 140, 160, 50); ctx.fill()           # palm
        for (fxx, fl) in ((-52, 110 - 30 * hover), (-18, 132 - 30 * hover), (16, 128 - 30 * hover), (48, 100 - 26 * hover)):
            ctx.save(); ctx.translate(fxx, -50); ctx.rotate(-0.15 * hover); rrect(ctx, -15, -fl, 30, fl + 10, 15); ctx.fill(); ctx.restore()
        ctx.save(); ctx.translate(-70, 30); ctx.rotate(-0.9); rrect(ctx, -16, -90, 32, 96, 16); ctx.fill(); ctx.restore()
        setc(ctx, '#000000', 0.18); rrect(ctx, -70, -60, 140, 160, 50); ctx.fill()
        ctx.restore()
        glow(ctx, tx, ty, 260, '#FFD08A', 0.08)


# ================================================================ Part 8 additions (series finale)
# note_under_door(ctx, t, slide=, fingers=, feet=)   floor-level POV at the gap under your bedroom door: a folded
#                                       note slides out, pushed by long gray fingertips; handwriting "please"
# upstairs_hall(ctx, t, open_=, prints=, cam_z=, look_down=)  POV out of your bedroom door at sunrise: an empty
#                                       upstairs hallway, a red runner with gray bare footprints to the stairs
# stairs_down(ctx, t, prints=, door=)   POV from the top of the stairs: footprints on every step down to the front
#                                       door, standing open onto the morning
# street_view(ctx, t, prints=, kid_door=)  POV from your front step: frosty lawn, dark footprints across the street
#                                       to the neighbors' blue house
# neighbor_door(ctx, t, open_=, smile=, step=, close=)  the neighbors' porch: their little boy opens the door and
#                                       smiles; the copy (your red hoodie, bare gray feet) steps inside
LOOKS['neighbor_kid'] = dict(skin='#F0C6A0', hair='#B07A3E', hairstyle='messy', jacket='#8EC3E6', jacket_dark='#6FA6CC',
                             sleeve='#8EC3E6', pants='#8EC3E6', shoes='#F0C6A0', pack=None, hood=False)
COPY_FOOT = '#8C9499'


def _handwriting(ctx, text, x, y, size, col='#2A2A30', a=1.0, seed=3, shake=1.0):
    """shaky pencil handwriting (Patrick Hand), letter by letter around a centre point"""
    ctx.save()
    ctx.select_font_face('Patrick Hand', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(size)
    total = ctx.text_extents(text).x_advance
    cx = x - total / 2
    for i, ch in enumerate(text):
        r1 = math.sin(seed * 12.9898 + i * 78.233) * 43758.5453; r1 -= math.floor(r1)
        r2 = math.sin(seed * 4.1414 + i * 19.19) * 24634.6345; r2 -= math.floor(r2)
        ctx.save(); ctx.translate(cx, y + (r1 - 0.5) * size * 0.12 * shake); ctx.rotate((r2 - 0.5) * 0.18 * shake)
        setc(ctx, col, a); ctx.move_to(0, 0); ctx.show_text(ch)
        ctx.restore()
        cx += ctx.text_extents(ch).x_advance
    ctx.restore()


def note_under_door(ctx, t, slide=0.0, fingers=0.0, feet=1.0, glow_=1.0):
    """floor-level POV at the bottom of your bedroom door at night: the dark door face, the bright strip of hallway
    light in the gap with two feet shadows breaking it, wooden floor boards toward you. slide 0..1 = a folded sheet
    of paper slides out of the gap toward you; fingers 0..1 = long gray fingertips push it through (drawn under the
    gap only). The paper reads "please" in shaky pencil."""
    GY = 980                                                                          # the gap
    vgrad(ctx, -200, -300, W + 400, GY + 300, '#2E3644', '#232A36')                   # door face
    setc(ctx, '#1A2029'); ctx.set_line_width(14)
    ctx.rectangle(120, -200, 360, 1060); ctx.stroke(); ctx.rectangle(600, -200, 360, 1060); ctx.stroke()
    setc(ctx, '#FFE2A0', 0.05); ctx.rectangle(-200, GY - 140, W + 400, 140); ctx.fill()
    # the gap of light + the feet standing in it
    setc(ctx, '#FFD89A', glow_); ctx.rectangle(-200, GY, W + 400, 34); ctx.fill()
    if feet > 0:
        for fx in (330 + 3 * math.sin(t * 0.6), 750 + 3 * math.sin(t * 0.6 + 1)):
            setc(ctx, '#050302', 0.95 * feet); rrect(ctx, fx - 120, GY - 4, 240, 42, 12); ctx.fill()
    # floor boards, receding into the gap
    vgrad(ctx, -200, GY + 34, W + 400, H - GY, '#2C2118', '#120C08')
    setc(ctx, '#000000', 0.35); ctx.set_line_width(4)
    for k in range(-8, 9):
        ctx.move_to(540 + k * 120, GY + 34); ctx.line_to(540 + k * 420, H + 40); ctx.stroke()
    g = cairo.LinearGradient(0, GY + 34, 0, H)
    g.add_color_stop_rgba(0, 1, 0.85, 0.55, 0.42 * glow_); g.add_color_stop_rgba(0.6, 1, 0.85, 0.55, 0.06 * glow_)
    g.add_color_stop_rgba(1, 1, 0.85, 0.55, 0)
    ctx.rectangle(-200, GY + 34, W + 400, H - GY); ctx.set_source(g); ctx.fill()
    if feet > 0:                                                                      # their shadows stretch to you
        for fx in (330, 750):
            setc(ctx, '#000000', 0.5 * feet)
            poly(ctx, [(fx - 120, GY + 34), (fx + 120, GY + 34), (fx + (fx - 540) * 1.4 + 300, H + 40), (fx + (fx - 540) * 1.4 - 300, H + 40)]); ctx.fill()
    glow(ctx, 540, GY + 17, 700, '#FFD08A', 0.28 * glow_)
    # the note (only below the gap)
    u = ease(slide)
    ctx.save(); ctx.rectangle(-200, GY + 30, W + 400, H); ctx.clip()
    py_ = lerp(GY - 230, GY + 470, u)
    ctx.save(); ctx.translate(540, py_); ctx.rotate(-0.05); ctx.scale(1.0, 0.62)
    setc(ctx, '#000000', 0.45); rrect(ctx, -300, -205, 620, 430, 6); ctx.fill()       # shadow
    vgrad(ctx, -310, -215, 620, 430, '#F2EDE0', '#D9D2C2')
    setc(ctx, '#BDB4A2', 0.7); ctx.set_line_width(3); ctx.move_to(-310, 0); ctx.line_to(310, 0); ctx.stroke()  # fold
    setc(ctx, '#9FB6D0', 0.35); ctx.set_line_width(2)
    for k in range(-3, 4):
        ctx.move_to(-280, k * 52 + 20); ctx.line_to(280, k * 52 + 20); ctx.stroke()  # ruled lines
    _handwriting(ctx, 'please', 0, 60, 190, '#2A2A30', 0.92, seed=5, shake=1.2)
    ctx.restore()
    if fingers > 0:                                                                   # gray fingers pushing its far edge
        fu = ease(fingers)
        far = py_ - 215 * 0.62 + 75                                                   # the paper's far edge, on screen
        reach = clamp((far - GY) / 300.0) * 300 * fu
        for k, (fx, fw_, fl) in enumerate(((-150, 46, 0.86), (-52, 52, 1.0), (50, 52, 0.97), (146, 44, 0.8))):
            ln = reach * fl + 24
            x0 = 540 + fx + 4 * math.sin(t * 7 + k)
            ctx.save(); ctx.translate(x0, GY + 6)
            setc(ctx, '#6E767A'); rrect(ctx, -fw_ / 2, 0, fw_, ln, fw_ / 2); ctx.fill()          # finger
            setc(ctx, COPY_FOOT); rrect(ctx, -fw_ / 2 + 4, 0, fw_ - 8, ln - 4, fw_ / 2 - 4); ctx.fill()
            setc(ctx, '#5A6064', 0.6); ctx.set_line_width(3)
            for kk in (0.35, 0.68):                                                   # knuckle creases
                if ln * kk > 20:
                    ctx.move_to(-fw_ * 0.3, ln * kk); ctx.curve_to(-fw_ * 0.1, ln * kk + 5, fw_ * 0.1, ln * kk + 5, fw_ * 0.3, ln * kk); ctx.stroke()
            setc(ctx, '#B4BCC0'); ellipse(ctx, 0, ln - fw_ * 0.42, fw_ * 0.3, fw_ * 0.26); ctx.fill()   # nail
            ctx.restore()
        g = cairo.LinearGradient(0, GY + 6, 0, GY + 90)                                # the fingers come out of the dark gap
        g.add_color_stop_rgba(0, 0, 0, 0, 0.75); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.rectangle(330, GY + 6, 420, 84); ctx.set_source(g); ctx.fill()
    ctx.restore()
    vg = cairo.RadialGradient(540, 1250, 300, 540, 1250, 1100)
    vg.add_color_stop_rgba(0, 0, 0, 0, 0); vg.add_color_stop_rgba(1, 0, 0, 0, 0.6)
    ctx.rectangle(0, 0, W, H); ctx.set_source(vg); ctx.fill()


def _footprint(ctx, P, X, Z, side, s=1.0, a=1.0, col=COPY_FOOT, Y=0.0):
    """a bare footprint on a floor plane, projected with P(X, Y, Z). side -1 left / +1 right; s = size scale"""
    if a <= 0:
        return
    L, Wd = 0.26 * s, 0.10 * s
    pts = []
    for k in range(18):
        ang = 2 * math.pi * k / 18
        lx = math.cos(ang) * Wd * (0.82 if math.sin(ang) < 0 else 1.0)
        lz = math.sin(ang) * L * 0.5
        lx += side * 0.02 * s * math.sin(ang)                                          # arch
        pts.append(P(X + lx, Y, Z + lz))
    setc(ctx, col, a); ctx.move_to(*pts[0])
    for p_ in pts[1:]:
        ctx.line_to(*p_)
    ctx.close_path(); ctx.fill()
    for j, (tx, tr) in enumerate(((-0.065, 0.028), (-0.025, 0.022), (0.012, 0.02), (0.045, 0.018), (0.072, 0.015))):
        cx_, cy_ = P(X + side * tx * s, Y, Z + L * 0.62)
        ex_, _ = P(X + side * tx * s + tr * s, Y, Z + L * 0.62)
        r = max(1.5, abs(ex_ - cx_))
        circle(ctx, cx_, cy_, r); ctx.fill()


def upstairs_hall(ctx, t, open_=1.0, prints=1.0, cam_z=0.0, look_down=0.0, sun=1.0):
    """POV from your bedroom doorway at sunrise: the empty upstairs hallway (cream walls, a red runner on the wood
    floor, Mom's door and the bathroom door shut, family photos), the stairwell at the end with the banister going
    down and a tall window above it full of morning sun. Gray bare footprints walk down the runner and over the top
    step. open_ 0..1 = your white bedroom door swings open toward you; cam_z = metres walked forward."""
    HVy = 860 + look_down * -620
    K = 460.0

    def P(X, Y, Z):
        Z = max(0.08, Z - cam_z)
        return 540 + X * K / Z, HVy + (1.6 - Y) * K / Z
    ZT, ZE = 4.6, 8.6                                                               # stair top, end wall
    vgrad(ctx, -200, -800, W + 400, 3000, '#E8DCC6', '#CDBFA6')
    _quad(ctx, [P(-1.0, 2.5, 0.3), P(1.0, 2.5, 0.3), P(1.0, 2.5, ZE), P(-1.0, 2.5, ZE)]); setc(ctx, '#F1EADC'); ctx.fill()   # ceiling
    for side in (-1, 1):                                                            # side walls (down into the stairwell)
        _quad(ctx, [P(side, 2.5, 0.3), P(side, 2.5, ZE), P(side, -2.7, ZE), P(side, -2.7, ZT), P(side, 0, ZT), P(side, 0, 0.3)])
        setc(ctx, '#E3D5BC' if side < 0 else '#D8C9AE'); ctx.fill()
        _quad(ctx, [P(side, 0.12, 0.3), P(side, 0.12, ZT), P(side, 0, ZT), P(side, 0, 0.3)]); setc(ctx, '#F4EFE6'); ctx.fill()   # skirting
    _quad(ctx, [P(-1, 2.5, ZE), P(1, 2.5, ZE), P(1, -2.7, ZE), P(-1, -2.7, ZE)]); setc(ctx, '#EADFC9'); ctx.fill()           # end wall
    wl = [P(-0.42, 2.2, ZE), P(0.42, 2.2, ZE), P(0.42, -0.4, ZE), P(-0.42, -0.4, ZE)]                                        # window
    _quad(ctx, [P(-0.5, 2.28, ZE), P(0.5, 2.28, ZE), P(0.5, -0.48, ZE), P(-0.5, -0.48, ZE)]); setc(ctx, '#F7F3EA'); ctx.fill()
    _quad(ctx, wl); ctx.save(); ctx.clip()
    g = cairo.LinearGradient(0, wl[0][1], 0, wl[2][1])
    g.add_color_stop_rgb(0, 0.62, 0.74, 0.92); g.add_color_stop_rgb(0.6, 1.0, 0.78, 0.62); g.add_color_stop_rgb(1, 1.0, 0.9, 0.7)
    ctx.rectangle(0, wl[0][1], W, wl[2][1] - wl[0][1]); ctx.set_source(g); ctx.fill()
    ctx.restore()
    mx, my = P(0, 0.9, ZE); mt = P(0, 2.2, ZE); mb = P(0, -0.4, ZE)
    setc(ctx, '#F7F3EA'); ctx.set_line_width(max(2, 0.04 * K / max(0.1, ZE - cam_z)))
    ctx.move_to(mx, mt[1]); ctx.line_to(mx, mb[1]); ctx.stroke()
    glow(ctx, mx, my, 900, '#FFD9A0', 0.45 * sun)
    # sun shaft from the window down the hall
    g = cairo.LinearGradient(mx, my, mx, H)
    g.add_color_stop_rgba(0, 1, 0.86, 0.6, 0.30 * sun); g.add_color_stop_rgba(1, 1, 0.86, 0.6, 0.0)
    poly(ctx, [wl[0], wl[1], P(0.8, 0, 1.0), P(-0.6, 0, 1.0)]); ctx.set_source(g); ctx.fill()
    # doors on the side walls
    for side, z0, z1, col in ((-1, 2.2, 3.1, '#F4F0E8'), (1, 1.0, 1.85, '#F4F0E8')):
        _quad(ctx, [P(side, 2.12, z0 - 0.08), P(side, 2.12, z1 + 0.08), P(side, 0, z1 + 0.08), P(side, 0, z0 - 0.08)]); setc(ctx, '#FFFFFF'); ctx.fill()
        _quad(ctx, [P(side, 2.05, z0), P(side, 2.05, z1), P(side, 0, z1), P(side, 0, z0)]); setc(ctx, col); ctx.fill()
        _quad(ctx, [P(side, 2.05, z0), P(side, 2.05, z1), P(side, 0, z1), P(side, 0, z0)]); setc(ctx, '#000000', 0.06); ctx.fill()
        kx, ky = P(side, 1.0, z1 - 0.1 if side < 0 else z0 + 0.1)
        setc(ctx, '#B8A070'); circle(ctx, kx, ky, max(3, 0.05 * K / max(0.1, (z1 if side < 0 else z0) - cam_z))); ctx.fill()
    for (z0, y0, c) in ((1.0, 1.35, '#6E8FA8'), (1.5, 1.5, '#C88B5A'), (3.6, 1.4, '#7E9A6A')):    # photos (left wall)
        _quad(ctx, [P(-1, y0 + 0.32, z0), P(-1, y0 + 0.32, z0 + 0.36), P(-1, y0, z0 + 0.36), P(-1, y0, z0)]); setc(ctx, '#3A2E26'); ctx.fill()
        _quad(ctx, [P(-1, y0 + 0.28, z0 + 0.04), P(-1, y0 + 0.28, z0 + 0.32), P(-1, y0 + 0.04, z0 + 0.32), P(-1, y0 + 0.04, z0 + 0.04)]); setc(ctx, c); ctx.fill()
    # floor + runner
    _quad(ctx, [P(-1, 0, 0.3), P(1, 0, 0.3), P(1, 0, ZT), P(-1, 0, ZT)]); setc(ctx, '#8A6648'); ctx.fill()
    setc(ctx, '#6E4E36', 0.6); ctx.set_line_width(2)
    for k in range(-4, 5):
        a_ = P(k * 0.25, 0, 0.3); b_ = P(k * 0.25, 0, ZT); ctx.move_to(*a_); ctx.line_to(*b_); ctx.stroke()
    _quad(ctx, [P(-0.48, 0, 0.3), P(0.48, 0, 0.3), P(0.48, 0, ZT), P(-0.48, 0, ZT)]); setc(ctx, '#8E3434'); ctx.fill()
    for xx in (-0.42, 0.42):
        _quad(ctx, [P(xx - 0.02, 0, 0.3), P(xx + 0.02, 0, 0.3), P(xx + 0.02, 0, ZT), P(xx - 0.02, 0, ZT)]); setc(ctx, '#D9B45A', 0.8); ctx.fill()
    g = cairo.LinearGradient(0, P(0, 0, ZT)[1], 0, H)                               # sun on the floor
    g.add_color_stop_rgba(0, 1, 0.85, 0.6, 0.35 * sun); g.add_color_stop_rgba(1, 1, 0.85, 0.6, 0.05 * sun)
    _quad(ctx, [P(-1, 0, 0.3), P(1, 0, 0.3), P(1, 0, ZT), P(-1, 0, ZT)]); ctx.set_source(g); ctx.fill()
    # the stair top: nosing + banister going down on the right
    a_, b_ = P(-1, 0, ZT), P(1, 0, ZT)
    setc(ctx, '#F4EFE6'); ctx.set_line_width(max(3, 0.05 * K / max(0.1, ZT - cam_z))); ctx.move_to(*a_); ctx.line_to(*b_); ctx.stroke()
    np_ = [P(0.92, 1.05, ZT), P(0.92, 0, ZT)]
    for k in range(9):                                                              # balusters down the stairs
        zz = ZT + 0.32 * k; yy = -0.2 * k
        p1, p2 = P(0.92, yy + 0.92, zz), P(0.92, max(yy, -2.7), zz)
        setc(ctx, '#F6F2EA'); ctx.set_line_width(max(2, 0.035 * K / max(0.1, zz - cam_z))); ctx.move_to(*p1); ctx.line_to(*p2); ctx.stroke()
    r1, r2 = P(0.92, 1.0, ZT), P(0.92, 1.0 - 0.2 * 12, ZT + 0.32 * 12)
    setc(ctx, '#5A3A26'); ctx.set_line_width(max(4, 0.07 * K / max(0.1, ZT - cam_z))); ctx.move_to(*r1); ctx.line_to(*r2); ctx.stroke()
    setc(ctx, '#5A3A26'); ctx.set_line_width(max(6, 0.11 * K / max(0.1, ZT - cam_z))); ctx.move_to(*np_[0]); ctx.line_to(*np_[1]); ctx.stroke()
    _quad(ctx, [P(-1, 0, ZT), P(1, 0, ZT), P(1, -0.05, ZT), P(-1, -0.05, ZT)]); setc(ctx, '#000000', 0.2); ctx.fill()
    # footprints: from your door, down the runner, over the top step
    if prints > 0:
        z = 0.75; k = 0
        while z < ZT - 0.15:
            side = -1 if k % 2 == 0 else 1
            if z - cam_z > 0.25:
                _footprint(ctx, P, side * 0.13 + 0.03 * math.sin(k * 1.3), z, side, 1.0, 0.82 * prints)
            z += 0.42; k += 1
    # your bedroom doorway (only while you stand in it)
    if cam_z < 0.35:
        dl, dr = P(-0.46, 2.05, 0.62), P(0.46, 0, 0.62)
        fa = 1 - cam_z / 0.35
        ctx.save(); setc(ctx, '#B9C3CC', fa)                                         # your room's wall around the doorway
        ctx.rectangle(-200, -800, W + 400, 3000); ctx.rectangle(dr[0], dl[1], dl[0] - dr[0], dr[1] - dl[1])
        ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); ctx.fill(); ctx.restore()
        setc(ctx, '#FFF4DE', 0.08 * fa); ctx.rectangle(-200, -800, W + 400, 3000); ctx.fill()
        setc(ctx, '#F2EEE6', fa); ctx.set_line_width(46); ctx.rectangle(dl[0] - 23, dl[1] - 23, dr[0] - dl[0] + 46, dr[1] - dl[1] + 400); ctx.stroke()
        u = ease(open_)
        if u < 0.999:                                                                # the door, swinging toward you
            hx_ = dl[0]
            ex_ = lerp(dr[0], -260, u)
            grow = 1 + 0.55 * u
            top_far, bot_far = lerp(dl[1], dl[1] - 260, u), lerp(dr[1], dr[1] + 400, u)
            poly(ctx, [(hx_, dl[1]), (ex_, top_far), (ex_, bot_far), (hx_, dr[1])])
            setc(ctx, lerp_hex('#F0ECE2', '#D8D2C4', u)); ctx.fill()
            kx_ = lerp(ex_, hx_, 0.12); ky_ = lerp((dl[1] + dr[1]) / 2, (top_far + bot_far) / 2, 0.88)
            setc(ctx, '#B8A070'); circle(ctx, kx_, ky_, 22 * grow); ctx.fill()
            setc(ctx, '#000000', 0.25 * u); poly(ctx, [(hx_, dl[1]), (ex_, top_far), (ex_, bot_far), (hx_, dr[1])]); ctx.fill()


def stairs_down(ctx, t, prints=1.0, door=1.0, sun=1.0):
    """POV from the top of the stairs looking down: carpeted steps, a gray bare footprint on every step, the handrail
    on the right; at the bottom the front door stands wide open and the morning floods in across the hall floor."""
    K, HVy = 900.0, 520.0

    def P(X, Y, Z):
        Z = max(0.1, Z)
        return 540 + X * K / Z, HVy + (1.6 - Y) * K / Z
    N, RZ, RY, Z0 = 9, 0.28, 0.19, 1.15
    ZL = Z0 + N * RZ                                                                # landing starts
    YL = -N * RY
    ZD = ZL + 1.25                                                                  # front wall with the door
    vgrad(ctx, -200, -400, W + 400, 2600, '#D8C9AE', '#B8A88E')
    _quad(ctx, [P(-0.6, 2.5, 0.5), P(0.6, 2.5, 0.5), P(0.6, 2.5 + YL * 0.6, ZD), P(-0.6, 2.5 + YL * 0.6, ZD)]); setc(ctx, '#EFE7D8'); ctx.fill()
    for side in (-1, 1):
        _quad(ctx, [P(side * 0.6, 2.5, 0.5), P(side * 0.6, 2.5 + YL * 0.6, ZD), P(side * 0.6, YL, ZD), P(side * 0.6, YL, ZL), P(side * 0.6, 0, Z0), P(side * 0.6, 0, 0.5)])
        setc(ctx, '#E1D3B9' if side < 0 else '#D3C3A6'); ctx.fill()
    # front wall + the open door
    _quad(ctx, [P(-0.6, 2.5 + YL * 0.6, ZD), P(0.6, 2.5 + YL * 0.6, ZD), P(0.6, YL, ZD), P(-0.6, YL, ZD)]); setc(ctx, '#E6DAC3'); ctx.fill()
    d0, d1 = P(-0.42, YL + 2.05, ZD), P(0.42, YL, ZD)
    setc(ctx, '#F6F2EA'); ctx.rectangle(d0[0] - 14, d0[1] - 14, d1[0] - d0[0] + 28, d1[1] - d0[1] + 14); ctx.fill()
    g = cairo.LinearGradient(0, d0[1], 0, d1[1])
    g.add_color_stop_rgb(0, 1.0, 0.84, 0.66); g.add_color_stop_rgb(0.55, 1.0, 0.94, 0.82); g.add_color_stop_rgb(1, 0.78, 0.84, 0.8)
    ctx.rectangle(d0[0], d0[1], d1[0] - d0[0], d1[1] - d0[1]); ctx.set_source(g); ctx.fill()
    setc(ctx, '#7A8C7E', 0.7); ctx.rectangle(d0[0], d0[1] + (d1[1] - d0[1]) * 0.72, d1[0] - d0[0], (d1[1] - d0[1]) * 0.28); ctx.fill()   # lawn outside
    setc(ctx, '#5E6E8A', 0.55); poly(ctx, [(d0[0], d0[1] + (d1[1] - d0[1]) * 0.72), (d0[0] + (d1[0] - d0[0]) * 0.3, d0[1] + (d1[1] - d0[1]) * 0.5),
                                          (d0[0] + (d1[0] - d0[0]) * 0.7, d0[1] + (d1[1] - d0[1]) * 0.56), (d1[0], d0[1] + (d1[1] - d0[1]) * 0.5),
                                          (d1[0], d0[1] + (d1[1] - d0[1]) * 0.72)]); ctx.fill()                                 # house across the street
    u = ease(door)                                                                  # door panel swung in (left)
    pw_ = (d1[0] - d0[0]) * lerp(1.0, 0.28, u)
    poly(ctx, [(d0[0], d0[1]), (d0[0] + pw_, d0[1] - 10 * u), (d0[0] + pw_, d1[1] + 14 * u), (d0[0], d1[1])]); setc(ctx, '#7A2E2A'); ctx.fill()
    glow(ctx, (d0[0] + d1[0]) / 2, (d0[1] + d1[1]) / 2, 700, '#FFE2B0', 0.5 * sun * u)
    # landing floor + light spilling in
    _quad(ctx, [P(-0.6, YL, ZL), P(0.6, YL, ZL), P(0.6, YL, ZD), P(-0.6, YL, ZD)]); setc(ctx, '#8A6648'); ctx.fill()
    poly(ctx, [(d0[0], d1[1]), (d1[0], d1[1]), P(0.7, YL, ZL), P(-0.5, YL, ZL)]); setc(ctx, '#FFE2B0', 0.45 * sun * u); ctx.fill()
    _quad(ctx, [P(-0.3, YL, ZD - 0.5), P(0.3, YL, ZD - 0.5), P(0.3, YL, ZD - 0.1), P(-0.3, YL, ZD - 0.1)]); setc(ctx, '#5E4A3A'); ctx.fill()    # doormat
    # steps, far to near (treads; risers face away)
    for k in range(N - 1, -1, -1):
        za, zb, yy = Z0 + k * RZ, Z0 + (k + 1) * RZ, -k * RY
        _quad(ctx, [P(-0.6, yy, za), P(0.6, yy, za), P(0.6, yy, zb), P(-0.6, yy, zb)]); setc(ctx, '#B8A68C'); ctx.fill()
        _quad(ctx, [P(-0.36, yy, za), P(0.36, yy, za), P(0.36, yy, zb), P(-0.36, yy, zb)]); setc(ctx, '#8E3434'); ctx.fill()
        _quad(ctx, [P(-0.36, yy, za), P(0.36, yy, za), P(0.36, yy, zb), P(-0.36, yy, zb)])
        g = cairo.LinearGradient(0, P(0, yy, zb)[1], 0, P(0, yy, za)[1])
        g.add_color_stop_rgba(0, 0, 0, 0, 0.25); g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0.12 * sun); ctx.set_source(g); ctx.fill()
        a_, b_ = P(-0.6, yy, za), P(0.6, yy, za)
        setc(ctx, '#F2E8D6'); ctx.set_line_width(max(3, 0.03 * K / za)); ctx.move_to(*a_); ctx.line_to(*b_); ctx.stroke()
        if prints > 0:
            side = -1 if k % 2 == 0 else 1
            _footprint(ctx, P, side * 0.11, (za + zb) / 2 - 0.02, side, 0.82, 0.85 * prints, Y=yy)
    if prints > 0:                                                                  # across the landing, out the door
        for j, zz in enumerate((ZL + 0.25, ZL + 0.6, ZL + 0.95)):
            side = -1 if j % 2 == 0 else 1
            _footprint(ctx, P, side * 0.1, zz, side, 0.85, 0.8 * prints, Y=YL)
    # handrail on the right wall
    r1, r2 = P(0.55, 0.95, 0.6), P(0.55, 0.95 + YL, ZL + 0.1)
    setc(ctx, '#5A3A26'); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.move_to(*r1); ctx.line_to(*r2); ctx.stroke()
    setc(ctx, '#8A5E40'); ctx.set_line_width(8); ctx.move_to(r1[0] - 6, r1[1] - 8); ctx.line_to(r2[0] - 2, r2[1] - 3); ctx.stroke()
    vg = cairo.RadialGradient(540, 1100, 400, 540, 1100, 1200)
    vg.add_color_stop_rgba(0, 0, 0, 0, 0); vg.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    ctx.rectangle(0, 0, W, H); ctx.set_source(vg); ctx.fill()


def _blue_house(ctx, cx, base, s, door_open=0.0, porch=1.0, inside=None):
    """the neighbors' house across the street: pale blue siding, white trim, a white front door with a small window,
    a porch light. door_open 0..1 swings the door in; inside(ctx, x, y, w, h) draws what stands in the doorway."""
    ctx.save(); ctx.translate(cx, base); ctx.scale(s, s)
    w, h = 560, 430
    setc(ctx, '#2E3A4E'); poly(ctx, [(-w / 2 - 40, -h), (0, -h - 230), (w / 2 + 40, -h)]); ctx.fill()          # roof
    setc(ctx, '#8FB0C8'); ctx.rectangle(-w / 2, -h, w, h); ctx.fill()
    setc(ctx, '#7697B0', 0.7)
    for k in range(16):
        ctx.rectangle(-w / 2, -h + k * 27, w, 3); ctx.fill()
    for wx in (-200, 110):                                                            # windows, dark inside
        setc(ctx, '#F4F2EC'); ctx.rectangle(wx - 8, -h + 90 - 8, 106, 136); ctx.fill()
        vgrad(ctx, wx, -h + 90, 90, 120, '#3A4660', '#2A3348')
        setc(ctx, '#FFD8A8', 0.35); ctx.rectangle(wx + 6, -h + 96, 34, 50); ctx.fill()
        setc(ctx, '#F4F2EC'); ctx.rectangle(wx + 42, -h + 90, 6, 120); ctx.fill()
    dx, dw, dh = -55, 120, 230                                                        # front door
    setc(ctx, '#F4F2EC'); ctx.rectangle(dx - 10, -dh - 10, dw + 20, dh + 10); ctx.fill()
    vgrad(ctx, dx, -dh, dw, dh, '#FFDCA4', '#F0B070')
    if inside:
        inside(ctx, dx, -dh, dw, dh)
    u = ease(door_open)
    ctx.save(); ctx.translate(dx + dw, -dh); ctx.scale(-max(0.06, 1 - 0.85 * u), 1)
    setc(ctx, '#F7F5F0'); ctx.rectangle(0, 0, dw, dh); ctx.fill()
    setc(ctx, '#E0DCD2'); ctx.set_line_width(4); ctx.rectangle(16, 110, dw - 32, 100); ctx.stroke()
    setc(ctx, '#BFD0E0'); ctx.rectangle(30, 22, dw - 60, 66); ctx.fill()
    ctx.restore()
    glow(ctx, dx - 30, -dh + 30, 70, '#FFE6B0', 0.9 * porch)
    setc(ctx, '#FFF2D0', porch); circle(ctx, dx - 30, -dh + 30, 8); ctx.fill()
    setc(ctx, '#C9C3B6'); ctx.rectangle(dx - 50, 0, dw + 100, 22); ctx.fill()          # step
    ctx.restore()


def street_view(ctx, t, prints=1.0, porch=1.0):
    """POV from your front step at sunrise: frost on your lawn with a trail of dark bare footprints, the empty street,
    and across it the neighbors' pale blue house with its porch light still on; the prints go up their path."""
    vgrad(ctx, -300, -500, W + 600, 1500, '#5C6A98', '#F2A27A')
    glow(ctx, 900, 980, 700, '#FFD9A0', 0.6)
    setc(ctx, '#FFF0D0'); circle(ctx, 900, 1000, 60); ctx.fill()
    setc(ctx, '#2A2838')                                                              # tree line + other roofs
    for k in range(12):
        circle(ctx, k * 110 - 80, 905 + 25 * math.sin(k * 2.1), 95); ctx.fill()
    poly(ctx, [(-200, 960), (-200, 830), (40, 720), (230, 830), (230, 960)]); ctx.fill()
    poly(ctx, [(880, 960), (880, 820), (1080, 730), (1300, 820), (1300, 960)]); ctx.fill()
    vgrad(ctx, -300, 950, W + 600, 120, '#7C8A8E', '#9AA6A8')                         # their lawn
    _blue_house(ctx, 540, 1000, 1.0, 0.0, porch)
    setc(ctx, '#C9C3B6'); poly(ctx, [(505, 1022), (575, 1022), (600, 1075), (480, 1075)]); ctx.fill()  # their path
    setc(ctx, '#BFC5C6'); ctx.rectangle(-300, 1075, W + 600, 30); ctx.fill()           # far sidewalk
    vgrad(ctx, -300, 1105, W + 600, 150, '#3E4246', '#4A4E52')                         # the street
    setc(ctx, '#E8D27A', 0.8)
    for k in range(-3, 9):
        ctx.rectangle(k * 170 + 20, 1176, 90, 9); ctx.fill()
    setc(ctx, '#C9CDCE'); ctx.rectangle(-300, 1255, W + 600, 46); ctx.fill()           # your sidewalk
    vgrad(ctx, -300, 1300, W + 600, 1400, '#C9D6D8', '#8FA4A8')                       # your frosty lawn
    setc(ctx, '#FFFFFF', 0.35)
    for k in range(260):
        x_ = (k * 137.7) % (W + 200) - 100; y_ = 1310 + ((k * 61.3) % 1000)
        circle(ctx, x_, y_, 1.5 + (y_ - 1300) / 300); ctx.fill()
    glow(ctx, 900, 1300, 600, '#FFC890', 0.18)

    def P(X, Y, Z):
        Z = max(0.2, Z)
        return 540 + X * 520 / Z, 880 + (1.6 - Y) * 520 / Z
    if prints > 0:                                                                    # the trail: your lawn -> street -> their path
        z, k = 0.75, 0
        while z < 6.6:
            side = -1 if k % 2 == 0 else 1
            xl = 0.25 * math.sin(z * 0.9) * clamp((5.0 - z) / 3.0)                     # wanders, then straight up their path
            if z < 2.0:
                col, a = '#3A464A', 0.9                                               # dark prints melted in the frost
            elif z < 2.25:
                col, a = '#8A9092', 0.6
            elif z < 3.7:
                col, a = '#7E8488', 0.45                                              # damp prints on the asphalt
            elif z < 4.3:
                col, a = '#8A9092', 0.6
            else:
                col, a = '#4A5652', 0.75
            _footprint(ctx, P, xl + side * 0.12, z, side, 1.0, a * prints, col=col)
            z += 0.32 * (1 + 0.12 * z); k += 1
    vg = cairo.RadialGradient(540, 1100, 400, 540, 1100, 1250)
    vg.add_color_stop_rgba(0, 0, 0, 0, 0); vg.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    ctx.rectangle(0, 0, W, H); ctx.set_source(vg); ctx.fill()


def _copy_back(ctx, cx, fy, s, t, walk=0.0, a=1.0):
    """the copy seen from behind: your red hoodie (hood down), your dark short hair, jeans, and bare gray feet.
    fy = feet line; walk 0..1 animates a slow step."""
    lk = LOOKS['you']
    R = 62 * s
    ph = walk * math.pi * 2
    ctx.save(); ctx.translate(cx, fy)
    top = -R * 11.2
    for k, sgn in enumerate((-1, 1)):                                                   # legs + gray feet
        lift = max(0.0, math.sin(ph + k * math.pi)) * (1 if walk > 0 else 0)
        lx = sgn * 50 * s
        y0, y1 = top + R * 6.3, -R * 0.35 - lift * R * 0.5
        thick_line(ctx, (lx, y0), (lx * 1.08, y1), 72 * s, hexc(lk['pants']))
        setc(ctx, COPY_FOOT, a); ellipse(ctx, lx * 1.08, y1 + R * 0.12, 36 * s, 22 * s); ctx.fill()   # heel
        setc(ctx, '#6E767A', a); ctx.rectangle(lx * 1.08 - 26 * s, y1 - R * 0.25, 52 * s, R * 0.3); ctx.fill()  # ankle
    ctx.translate(0, top)
    ctx.move_to(-R * 0.5, R * 0.95)                                                    # hoodie from behind
    ctx.curve_to(-R * 1.5, R * 1.0, -R * 2.0, R * 1.3, -R * 2.05, R * 2.2)
    ctx.curve_to(-R * 1.95, R * 4.0, -R * 1.85, R * 5.6, -R * 1.7, R * 6.6); ctx.line_to(R * 1.7, R * 6.6)
    ctx.curve_to(R * 1.85, R * 5.6, R * 1.95, R * 4.0, R * 2.05, R * 2.2)
    ctx.curve_to(R * 2.0, R * 1.3, R * 1.5, R * 1.0, R * 0.5, R * 0.95); ctx.close_path()
    setc(ctx, lk['jacket'], a); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    g = cairo.LinearGradient(-R * 2, 0, R * 2, 0)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.35); g.add_color_stop_rgba(0.4, 0, 0, 0, 0.0); g.add_color_stop_rgba(1, 0, 0, 0, 0.3)
    ctx.rectangle(-R * 2.1, R * 0.9, R * 4.2, R * 5.8); ctx.set_source(g); ctx.fill()
    ctx.restore()
    setc(ctx, lk['jacket_dark'], a); rrect(ctx, -R * 1.8, R * 6.1, R * 3.6, R * 0.55, R * 0.2); ctx.fill()
    for sgn in (-1, 1):                                                                # arms hanging
        thick_line(ctx, (sgn * R * 1.85, R * 1.7), (sgn * R * 2.15, R * 5.0), 54 * s, hexc(lk['jacket_dark']))
        setc(ctx, COPY_FOOT, a); ellipse(ctx, sgn * R * 2.18, R * 5.35, 22 * s, 34 * s); ctx.fill()   # gray hands
    setc(ctx, _darken(lk['skin'], 0.8), a); ctx.rectangle(-R * 0.32, R * 0.55, R * 0.64, R * 0.6); ctx.fill()
    setc(ctx, lk['jacket_dark'], a); ellipse(ctx, 0, R * 1.15, R * 1.1, R * 0.5); ctx.fill()
    setc(ctx, lk['jacket'], a); ellipse(ctx, 0, R * 1.05, R * 0.95, R * 0.36); ctx.fill()
    setc(ctx, _darken(lk['skin'], 0.88), a); ellipse(ctx, -R * 0.9, R * 0.05, R * 0.17, R * 0.24); ctx.fill(); ellipse(ctx, R * 0.9, R * 0.05, R * 0.17, R * 0.24); ctx.fill()
    setc(ctx, lk['hair'], a); ellipse(ctx, 0, -R * 0.05, R * 0.92, R * 1.0); ctx.fill()
    setc(ctx, _darken(lk['skin'], 0.82), a); ellipse(ctx, 0, R * 0.78, R * 0.42, R * 0.18); ctx.fill()
    ctx.restore()


def neighbor_door(ctx, t, open_=0.0, smile=0.0, wave=0.0, step=0.0, close=0.0):
    """the neighbors' porch at sunrise, close: pale blue siding, the white door, porch light, a WELCOME mat. open_
    0..1 = their little boy (light-blue pajamas, messy hair) opens the door; smile 0..1 = he smiles; wave 0..1 = he
    waves someone in; step 0..1 = the copy (from behind: your red hoodie, bare gray feet) walks up and into the house;
    close 0..1 = the door swings shut behind it, leaving a strip of warm light."""
    vgrad(ctx, -200, -300, W + 400, 2400, '#8FB0C8', '#7896AE')                       # siding
    setc(ctx, '#6E8CA4', 0.7)
    for k in range(-4, 80):
        ctx.rectangle(-200, k * 34, W + 400, 4); ctx.fill()
    setc(ctx, '#FFB070', 0.12); ctx.rectangle(-200, -300, W + 400, 2400); ctx.fill()   # sunrise warmth
    dx, dy, dw, dh = 300, 420, 480, 1060                                              # doorway
    setc(ctx, '#F4F2EC'); ctx.rectangle(dx - 40, dy - 40, dw + 80, dh + 40); ctx.fill()
    vgrad(ctx, dx, dy, dw, dh, '#FFDCA4', '#E8A868')                                   # warm hallway behind
    setc(ctx, '#C89060', 0.5); ctx.rectangle(dx + dw * 0.55, dy + 120, 18, dh - 120); ctx.fill()   # a stair rail inside
    glow(ctx, dx + dw / 2, dy + 200, 500, '#FFF0C8', 0.4)
    ctx.save(); ctx.rectangle(dx, dy, dw, dh); ctx.clip()
    st = ease(step)
    inside_now = close > 0                                                            # it is in: the door shuts on it
    cx_ = lerp(330, dx + dw * 0.33, st)
    cfy = lerp(2350, dy + dh + 20, st) - (30 if inside_now else 0)
    cs = lerp(1.9, 1.12, st)
    porch_off = ease(prog(close, 0.8, 1.0))
    # the kid, in the doorway, stepping aside to let it in
    ka = 1.0
    kx, kfy, ks = dx + dw * 0.6 + 70 * st, dy + dh - 10, 1.18
    p = default_pose()
    wv = wave * (0.55 + 0.25 * math.sin(t * 8))
    p.update(arm_f=0.1 + 1.6 * wv, elbow_f=0.2 + 1.2 * wv, arm_b=0.08, elbow_b=0.15, smile=0.2 + 0.8 * smile,
             mouth=0.15 * smile, blink=blink_at(t, 4, 3.3), look=(0.0, 0.08), brow=-0.3 * smile, tilt=0.06 * smile)
    if ka > 0:
        ctx.push_group()
        draw_character(ctx, kx, kfy, ks, 'neighbor_kid', p, facing=0)
        R = 70 * ks; hx, hy = kx, kfy - 452 * ks
        setc(ctx, '#FFFFFF', 0.85)                                                     # little stars on the pajamas
        for (ox, oy) in ((-0.6, 1.9), (0.5, 2.4), (-0.2, 3.1), (0.7, 3.5)):
            circle(ctx, hx + ox * R, hy + oy * R, 7); ctx.fill()
        ctx.pop_group_to_source(); ctx.paint_with_alpha(ka)
    if inside_now:
        _copy_back(ctx, cx_, cfy, cs, t, walk=0.0)
    ctx.restore()
    # the door (hinged on the right, swinging in)
    u = ease(open_) * (1 - ease(close) * 0.97)
    ctx.save(); ctx.translate(dx + dw, dy); ctx.scale(-max(0.03, 1 - 0.86 * u), 1)
    setc(ctx, '#F7F5F0'); ctx.rectangle(0, 0, dw, dh); ctx.fill()
    setc(ctx, '#E2DED4'); ctx.set_line_width(10)
    ctx.rectangle(50, 520, dw - 100, 470); ctx.stroke()
    setc(ctx, '#BFD0E0'); ctx.rectangle(70, 70, dw - 140, 330); ctx.fill()
    setc(ctx, '#FFFFFF', 0.4); poly(ctx, [(90, 90), (200, 90), (110, 380), (90, 380)]); ctx.fill()
    setc(ctx, '#B8A070'); circle(ctx, dw - 60, 560, 26); ctx.fill()
    setc(ctx, '#000000', 0.2 * u); ctx.rectangle(0, 0, dw, dh); ctx.fill()
    ctx.restore()
    # porch light, mat, step
    glow(ctx, dx - 110, dy + 160, 220, '#FFE6B0', 0.8 * (1 - porch_off))
    setc(ctx, '#2E2A26'); rrect(ctx, dx - 150, dy + 100, 80, 130, 14); ctx.fill()
    setc(ctx, lerp_hex('#FFF2D0', '#5A5850', porch_off)); rrect(ctx, dx - 138, dy + 115, 56, 90, 10); ctx.fill()
    vgrad(ctx, -200, dy + dh, W + 400, H - dy - dh + 200, '#9C968A', '#6E685E')        # porch floor
    setc(ctx, '#5E4A3A'); poly(ctx, [(dx + 20, dy + dh + 30), (dx + dw - 20, dy + dh + 30), (dx + dw + 60, dy + dh + 210), (dx - 60, dy + dh + 210)]); ctx.fill()
    text_c(ctx, 'WELCOME', dx + dw / 2, dy + dh + 145, 64, '#C8B08A')
    g = cairo.LinearGradient(0, dy + dh, 0, H)                                        # warm spill from the doorway
    g.add_color_stop_rgba(0, 1, 0.85, 0.55, 0.35 * u); g.add_color_stop_rgba(1, 1, 0.85, 0.55, 0)
    poly(ctx, [(dx, dy + dh), (dx + dw * max(0.04, u), dy + dh), (dx + dw * max(0.04, u) + 250, H), (dx - 250, H)]); ctx.set_source(g); ctx.fill()
    # the copy, walking up from the bottom of the frame to the threshold
    if step > 0 and not inside_now:
        _copy_back(ctx, cx_, cfy, cs, t, walk=(t * 0.9) % 1.0 if st < 0.98 else 0.0)
    if porch_off > 0:
        setc(ctx, '#0A1020', 0.35 * porch_off); ctx.rectangle(-200, -300, W + 400, 2400); ctx.fill()
