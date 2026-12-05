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
              hoodie=0.0, palm=0.0, feet=0.0, talk=0.0, knock=0.0, turn=0.0):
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
    g.add_color_stop_rgb(0, 0.56, 0.42, 0.29); g.add_color_stop_rgb(1, 0.47, 0.34, 0.23)
    ctx.rectangle(30, 30, 620, 1395); ctx.set_source(g); ctx.fill()
    setc(ctx, '#000000', 0.10)                                   # wood grain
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


def _hand_on_turn(ctx, s=1.0, skin=YOU_SKIN, sleeve=YOU_SLEEVE, dark=1.0):
    """your right hand pinching a thumb-turn at the origin: fingers curled over it from the right, back of the hand
    toward you, wrist and hoodie sleeve going off to the lower right. Drawn around (0, 0) = the knob centre."""
    ctx.save(); ctx.scale(s, s)
    shade = '#9A6844'
    # sleeve + forearm
    setc(ctx, sleeve); poly(ctx, [(170, 120), (300, 40), (760, 700), (560, 900)]); ctx.fill()
    setc(ctx, '#000000', 0.25); poly(ctx, [(300, 40), (760, 700), (700, 760), (260, 90)]); ctx.fill()
    setc(ctx, '#7A2424'); ctx.set_line_width(10); ctx.move_to(170, 120); ctx.line_to(300, 40); ctx.stroke()   # cuff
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


def deadbolt_close(ctx, t, turn=1.0, hand=0.0, tremble=0.0, dark=1.0, gap_light=1.0, red=0.0):
    """extreme close on the inside of the door: the deadbolt's thumb-turn (turn 0 horizontal/unlocked .. 1 vertical/
    locked) above the lever. hand 0..1 = your hand comes in from the lower right and grips the thumb-turn (it turns
    with it); tremble = small shake; the latch edge on the right shows a sliver of hallway light."""
    g = cairo.LinearGradient(0, 0, W, 0)
    g.add_color_stop_rgb(0, 0.40, 0.29, 0.20); g.add_color_stop_rgb(1, 0.52, 0.38, 0.26)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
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
    lg = cairo.LinearGradient(0, ly - 40, 0, ly + 40)
    lg.add_color_stop_rgb(0, 0.92, 0.94, 0.95); lg.add_color_stop_rgb(1, 0.50, 0.54, 0.58)
    setc(ctx, '#000000', 0.35); rrect(ctx, 40, ly - 22, 600, 90, 44); ctx.fill()
    rrect(ctx, 30, ly - 40, 610, 84, 42); ctx.set_source(lg); ctx.fill()
    # the hand
    if hand > 0:
        hx = lerp(tx + 700, tx + ox, ease_out(hand)); hy = lerp(ty + 700, ty + oy, ease_out(hand))
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang)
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
                  sway=1.0, wipe=0.0):
    """POV with your face at the door's narrow wired-glass window: Jayden on the other side, close, lit by the
    hallway. cry = wet eyes + tear streaks; arm 0..1 = he lifts his scratched forearm; talk = mouth moves;
    look = his pupils; lean 0..1 = he comes closer; fog = your breath fogging the glass; red = alarm in the hall;
    glance_up 0..1 = he looks up at the speaker."""
    wx, wy, ww, wh = JW
    # the door around the window, from the dark room
    g = cairo.LinearGradient(0, 0, W, 0)
    g.add_color_stop_rgb(0, 0.07, 0.05, 0.04); g.add_color_stop_rgb(0.5, 0.11, 0.08, 0.06); g.add_color_stop_rgb(1, 0.06, 0.045, 0.035)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    setc(ctx, '#000000', 0.25)
    for k in range(12):
        ctx.rectangle(0, 40 + k * 170 + 30 * math.sin(k * 1.3), W, 4); ctx.fill()
    setc(ctx, '#2A2F36'); ctx.rectangle(wx - 40, wy - 40, ww + 80, wh + 80); ctx.fill()     # steel window frame
    setc(ctx, '#7FA0B2', 0.25); ctx.rectangle(wx - 40, wy - 40, ww + 80, 6); ctx.fill()
    # behind the glass
    ctx.save(); ctx.rectangle(wx, wy, ww, wh); ctx.clip()
    _hall_close(ctx, wx - 60, wy, ww + 120, wh, t, red)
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
    pose.update(tilt=tilt, brow=0.9 * cry + 0.3 * ease(glance_up), mouth=talk_at(t, talk > 0) * talk,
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
    # cold hallway light on him, rim from above
    setc(ctx, '#1C3442', 0.30); ctx.rectangle(wx, wy, ww, wh); ctx.fill()
    glow(ctx, hx, hy - R * 1.3, R * 1.6, '#CFEAF5', 0.22)
    if red > 0:
        pulse = 0.6 + 0.4 * math.sin(t * 2 * math.pi * 1.2)
        setc(ctx, '#FF2020', 0.16 * red * pulse); ctx.rectangle(wx, wy, ww, wh); ctx.fill()
    # the glass: wire mesh, reflection, your breath
    setc(ctx, '#000000', 0.38); ctx.set_line_width(4)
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
