"""Sets and UI for the Lockdown series (cinematic 2.5D)."""
import math, cairo
from engine import *

LOOKS['maya'] = dict(skin='#E0B08A', hair='#3B2416', hairstyle='short', ponytail=True, glasses=True, jacket='#E3B23C',
                     jacket_dark='#C2952E', pants='#3A3F55', shoes='#EDEDED', pack='#B5485D', hood=False)
LOOKS['reyes'] = dict(skin='#B9835C', hair='#3A2E26', hairstyle='short', beard=True, jacket='#8FB3D9', jacket_dark='#7397BD',
                      pants='#3A3A40', shoes='#2A2A2A', pack=None, hood=False)
LOOKS['ty'] = dict(skin='#A7A6A2', hair='#2B2018', hairstyle='short', jacket='#1F5E3A', jacket_dark='#184B2E', sleeve='#E8E4D8',
                   pants='#2E3440', shoes='#DDDDDD', pack=None, hood=False, knocker=True)
LOOKS['jordan'] = dict(skin='#E2B48E', hair='#C9A25A', hairstyle='messy', jacket='#D9772B', jacket_dark='#B45F1F',
                      pants='#2F3646', shoes='#EDEDED', pack='#2F4F7A', hood=True)
LOOKS['jordan_inf'] = dict(LOOKS['jordan'], skin='#A9A7A2', knocker=True)   # Part 2+: infected Jordan
STUDENTS = [
    dict(skin='#8D5A3B', hair='#151010', hairstyle='short', jacket='#4B5D7A', jacket_dark='#3C4B63', pants='#2B2B33', shoes='#DDD', pack=None, hood=True),
    dict(skin='#F1C9A5', hair='#C79A4B', hairstyle='long', jacket='#7A4B8C', jacket_dark='#5F3A6E', pants='#30303A', shoes='#EEE', pack=None, hood=False),
    dict(skin='#C68A5E', hair='#2B1D16', hairstyle='messy', jacket='#3F7A5A', jacket_dark='#33634A', pants='#2A2F3D', shoes='#CCC', pack=None, hood=False),
    dict(skin='#E8B996', hair='#5A2E1A', hairstyle='long', jacket='#B04A3A', jacket_dark='#8E3B2E', pants='#2C3345', shoes='#DDD', pack=None, hood=True),
    dict(skin='#6E4630', hair='#0F0C0A', hairstyle='short', jacket='#6B6F78', jacket_dark='#555963', pants='#22252C', shoes='#BBB', pack=None, hood=False),
]

def classroom(ctx, t, dark=0.0, red=0.0):
    # wall, floor
    vgrad(ctx, 0, 0, W, 1250, '#C9D2D8', '#AEB9C1')
    vgrad(ctx, 0, 1250, W, H - 1250, '#8A7B66', '#5E5245')
    setc(ctx, '#6E7C86'); ctx.rectangle(0, 1235, W, 18); ctx.fill()
    # windows (right) with daylight
    for i in range(2):
        x0 = 700 + i * 200
        setc(ctx, '#5E6A72'); ctx.rectangle(x0 - 10, 300, 180, 520); ctx.fill()
        vgrad(ctx, x0, 310, 160, 500, '#EAF4FF', '#B9D3EA')
        setc(ctx, '#7E8C96')
        for k in range(1, 9):  # blinds
            ctx.rectangle(x0, 310 + k * 55, 160, 9); ctx.fill()
    # blackboard (left) with formulas
    setc(ctx, '#6B5640'); ctx.rectangle(40, 360, 560, 370); ctx.fill()
    setc(ctx, '#2F4A3A'); ctx.rectangle(56, 376, 528, 338); ctx.fill()
    ctx.select_font_face('Patrick Hand'); ctx.set_font_size(46); setc(ctx, '#E9EFE6', 0.85)
    for i, ln in enumerate(['2H2 + O2 -> 2H2O', 'pH = -log[H+]', 'Quiz Friday!']):
        ctx.move_to(90, 450 + i * 80); ctx.show_text(ln)
    # clock + intercom
    setc(ctx, '#F4F4F4'); circle(ctx, 640, 230, 46); ctx.fill()
    setc(ctx, '#333'); ctx.set_line_width(5); circle(ctx, 640, 230, 46); ctx.stroke()
    ctx.move_to(640, 230); ctx.line_to(640 + 28 * math.sin(2.6), 230 - 28 * math.cos(2.6)); ctx.stroke()
    ctx.move_to(640, 230); ctx.line_to(640 + 20 * math.sin(4.4), 230 - 20 * math.cos(4.4)); ctx.stroke()
    setc(ctx, '#D9DDE1'); ctx.rectangle(820, 140, 130, 90); ctx.fill()
    setc(ctx, '#4A5058')
    for k in range(4):
        ctx.rectangle(838, 156 + k * 17, 94, 7); ctx.fill()
    # lab benches (back rows)
    for row in range(2):
        y = 1000 + row * 150
        setc(ctx, '#2E2E33'); ctx.rectangle(80 - row * 40, y, 900 + row * 80, 40); ctx.fill()
        setc(ctx, '#55555C'); ctx.rectangle(110 - row * 40, y + 40, 30, 180); ctx.fill(); ctx.rectangle(930 + row * 40, y + 40, 30, 180); ctx.fill()
        # flasks
        for k in range(4):
            fx = 180 + k * 200 - row * 30
            setc(ctx, '#9FE3C9', 0.8); poly(ctx, [(fx - 18, y), (fx + 18, y), (fx + 6, y - 50), (fx - 6, y - 50)]); ctx.fill()
    if dark > 0:
        setc(ctx, '#050A18', 0.82 * dark); ctx.rectangle(0, 0, W, H); ctx.fill()
        # blinds light stripes stay visible in the dark
        for i in range(2):
            x0 = 700 + i * 200
            setc(ctx, '#BFD6EE', 0.35 * dark)
            for k in range(9):
                ctx.rectangle(x0, 318 + k * 55, 160, 38); ctx.fill()
    if red > 0:
        setc(ctx, '#FF1E1E', 0.18 * red); ctx.rectangle(0, 0, W, H); ctx.fill()

def intercom_close(ctx, t, talk=0.0, red=0.0, warm=False):
    vgrad(ctx, 0, 0, W, H, '#B6C0C8', '#8E99A2')
    # speaker plate
    cx, cy = W / 2, 820
    setc(ctx, '#000000', 0.25); rrect(ctx, cx - 330 + 18, cy - 250 + 24, 660, 500, 30); ctx.fill()
    setc(ctx, '#DADFE3'); rrect(ctx, cx - 330, cy - 250, 660, 500, 30); ctx.fill()
    setc(ctx, '#C4CACF'); rrect(ctx, cx - 300, cy - 220, 600, 440, 22); ctx.fill()
    vib = talk * math.sin(t * 90) * 3
    setc(ctx, '#3D434B')
    for k in range(9):
        rrect(ctx, cx - 250 + vib, cy - 180 + k * 42, 500, 18, 9); ctx.fill()
    # sound rings
    if talk > 0:
        for r in range(3):
            ph = (t * 1.6 + r / 3) % 1
            ctx.set_line_width(10 * (1 - ph))
            setc(ctx, '#FFF2C4' if warm else '#FFFFFF', 0.6 * (1 - ph) * talk)
            ctx.arc(cx, cy, 360 + ph * 300, -0.6, 0.6); ctx.stroke()
            ctx.arc(cx, cy, 360 + ph * 300, math.pi - 0.6, math.pi + 0.6); ctx.stroke()
    # alarm light
    glow(ctx, 860, 330, 380, '#FF2A2A', 0.55 * red)
    setc(ctx, '#B3121A'); circle(ctx, 860, 330, 46); ctx.fill()
    setc(ctx, '#FF6B6B', 0.4 + 0.6 * red); circle(ctx, 850, 318, 16); ctx.fill()

def classroom_door(ctx, t, dark=0.0, red=0.0):
    vgrad(ctx, 0, 0, W, 1270, '#BFC9D0', '#A3AFB8')
    vgrad(ctx, 0, 1270, W, H - 1270, '#857662', '#584D41')
    # door frame + door (center-right)
    setc(ctx, '#55606A'); ctx.rectangle(470, 330, 470, 950); ctx.fill()
    setc(ctx, '#8C6A4A'); ctx.rectangle(495, 355, 420, 915); ctx.fill()
    # narrow window
    setc(ctx, '#3A434C'); ctx.rectangle(560, 420, 110, 330); ctx.fill()
    vgrad(ctx, 570, 430, 90, 310, '#D5DEE6', '#AEBBC6')
    setc(ctx, '#3A434C', 0.6)
    for k in range(10):   # wire glass
        ctx.rectangle(570, 440 + k * 30, 90, 2); ctx.fill()
    # handle + deadbolt
    setc(ctx, '#C9CED6'); rrect(ctx, 840, 820, 50, 22, 8); ctx.fill()
    setc(ctx, '#C9CED6'); circle(ctx, 860, 740, 20); ctx.fill()
    # poster
    setc(ctx, '#E9E2D0'); ctx.rectangle(90, 470, 260, 340); ctx.fill()
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(30)
    setc(ctx, '#B3261E'); ctx.move_to(112, 530); ctx.show_text('LOCKDOWN')
    setc(ctx, '#333333'); ctx.set_font_size(24)
    for i, ln in enumerate(['1. Lock door', '2. Lights off', '3. Out of sight', '4. Stay silent']):
        ctx.move_to(112, 590 + i * 46); ctx.show_text(ln)
    if dark > 0:
        setc(ctx, '#050A18', 0.82 * dark); ctx.rectangle(0, 0, W, H); ctx.fill()
        setc(ctx, '#9FB4CC', 0.35 * dark); ctx.rectangle(570, 430, 90, 310); ctx.fill()   # window still lit from hall
    if red > 0:
        setc(ctx, '#FF1E1E', 0.15 * red); ctx.rectangle(0, 0, W, H); ctx.fill()

def dark_corner(ctx, t):
    vgrad(ctx, 0, 0, W, H, '#141B2A', '#070A11')
    setc(ctx, '#1C2434'); poly(ctx, [(0, 0), (520, 160), (520, 1300), (0, 1700)]); ctx.fill()
    setc(ctx, '#111827'); poly(ctx, [(520, 160), (W, 0), (W, 1700), (520, 1300)]); ctx.fill()
    setc(ctx, '#0B0F17'); poly(ctx, [(0, 1700), (520, 1300), (W, 1700), (W, H), (0, H)]); ctx.fill()
    # blinds light stripes across the corner
    for k in range(7):
        y = 300 + k * 120 + math.sin(t * 0.5) * 4
        setc(ctx, '#9FB8D8', 0.10)
        poly(ctx, [(520, y), (W, y - 90), (W, y - 40), (520, y + 40)]); ctx.fill()

def window_pov(ctx, inner_draw, t, frame_col='#2A2F36'):
    """inside looking through the narrow door window into the hallway"""
    wx, wy, ww, wh = 300, 260, 480, 1240
    ctx.save()
    ctx.rectangle(wx, wy, ww, wh); ctx.clip()
    inner_draw(ctx, wx, wy, ww, wh)
    # wire glass grid + reflection
    setc(ctx, '#000000', 0.35)
    for k in range(int(wh / 60)):
        ctx.rectangle(wx, wy + k * 60, ww, 3); ctx.fill()
    g = cairo.LinearGradient(wx, wy, wx + ww, wy + wh)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.08); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.0); g.add_color_stop_rgba(0.6, 1, 1, 1, 0.06)
    ctx.rectangle(wx, wy, ww, wh); ctx.set_source(g); ctx.fill()
    ctx.restore()
    # door around the window (dark, inside room)
    setc(ctx, '#2B2219')
    ctx.rectangle(0, 0, W, wy); ctx.fill(); ctx.rectangle(0, wy + wh, W, H); ctx.fill()
    ctx.rectangle(0, wy, wx, wh); ctx.fill(); ctx.rectangle(wx + ww, wy, W, wh); ctx.fill()
    setc(ctx, frame_col); ctx.set_line_width(26); ctx.rectangle(wx, wy, ww, wh); ctx.stroke()

def phone_frame(ctx, t, shake=0.0):
    ox = math.sin(t * 90) * shake * 10; oy = math.cos(t * 75) * shake * 6
    px, py, pw, ph = 150 + ox, 210 + oy, 780, 1560
    vgrad(ctx, 0, 0, W, H, '#05060A', '#0B0E16')
    glow(ctx, W / 2, H / 2, 900, '#3A5CA8', 0.18)
    setc(ctx, '#0D0F14'); rrect(ctx, px - 16, py - 16, pw + 32, ph + 32, 92); ctx.fill()
    return px, py, pw, ph

def phone_alert(ctx, t, appear=0.2, shake=0.0):
    px, py, pw, ph = phone_frame(ctx, t, shake)
    vgrad(ctx, px, py, pw, ph, '#1A1D26', '#0E1016')
    rrect(ctx, px, py, pw, ph, 78)
    a = ease_out(prog(t, appear, appear + 0.3))
    ctx.save(); ctx.translate(0, (1 - a) * -80)
    cx, cy, cw = px + 40, py + 260, pw - 80
    setc(ctx, '#2A2D36', a); rrect(ctx, cx, cy, cw, 900, 40); ctx.fill()
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    setc(ctx, '#FF453A', a); poly(ctx, [(cx + 58, cy + 40), (cx + 82, cy + 80), (cx + 34, cy + 80)]); ctx.fill()
    setc(ctx, '#2A2D36', a); ctx.rectangle(cx + 55, cy + 52, 6, 16); ctx.fill(); ctx.rectangle(cx + 55, cy + 71, 6, 5); ctx.fill()
    setc(ctx, '#FF453A', a); ctx.set_font_size(30); ctx.move_to(cx + 100, cy + 76); ctx.show_text('EMERGENCY ALERT')
    setc(ctx, '#FFFFFF', a); ctx.set_font_size(40); ctx.move_to(cx + 40, cy + 140); ctx.show_text('Civil Danger Warning')
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    body = ["Ridge County Sheriff: Violent", "individuals reported near", "Ridgeview High School.", "",
            "Shelter in place. Lock doors.", "Do not approach anyone who", "appears confused or aggressive.", "",
            "Updates: ridgecounty.gov/alerts"]
    ctx.set_font_size(42)
    for i, ln in enumerate(body):
        setc(ctx, '#E6E6E6' if 'Updates' not in ln else '#8FB8FF', a)
        ctx.move_to(cx + 40, cy + 230 + i * 62); ctx.show_text(ln)
    setc(ctx, '#3A3D47', a); ctx.rectangle(cx, cy + 790, cw, 2); ctx.fill()
    setc(ctx, '#0A84FF', a); ctx.set_font_size(40); ctx.move_to(cx + cw / 2 - 25, cy + 860); ctx.show_text('OK')
    ctx.restore()
    hands(ctx, px, py, pw, ph)

def phone_chat(ctx, t, contact, msgs, shake=0.0, sender=None):
    """msgs: list of (appear_time, text, mine, typing_before[, sender]); sender = name shown above incoming bubbles
    (group chat; a 5th tuple item overrides it per message). text may be a cairo.ImageSurface -> photo bubble."""
    px, py, pw, ph = phone_frame(ctx, t, shake)
    setc(ctx, '#000000'); rrect(ctx, px, py, pw, ph, 78); ctx.fill()
    # header
    setc(ctx, '#1C1C1E'); ctx.rectangle(px + 20, py + 90, pw - 40, 170); ctx.fill()
    setc(ctx, '#6E6E73'); circle(ctx, px + pw / 2, py + 150, 42); ctx.fill()
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(34)
    setc(ctx, '#FFFFFF'); ctx.move_to(px + pw / 2 - 18, py + 162); ctx.show_text(contact[0].upper())
    ctx.set_font_size(28); ext = ctx.text_extents(contact)
    setc(ctx, '#FFFFFF'); ctx.move_to(px + pw / 2 - ext.x_advance / 2, py + 235); ctx.show_text(contact)
    y = py + 340
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(58)
    for m_ in msgs:
        ap, text, mine, typing = m_[:4]
        snd = m_[4] if len(m_) > 4 else sender
        if typing and ap - 0.9 <= t < ap:
            setc(ctx, '#2C2C2E'); rrect(ctx, px + 50, y, 200, 120, 60); ctx.fill()
            for k in range(3):
                b = 0.4 + 0.6 * abs(math.sin(t * 6 + k))
                setc(ctx, '#8E8E93', b); circle(ctx, px + 100 + k * 50, y + 60, 14); ctx.fill()
            break
        if t < ap:
            break
        a = ease_out(prog(t, ap, ap + 0.2))
        if isinstance(text, cairo.ImageSurface):
            bw = pw - 180; sc = bw / text.get_width(); bh = text.get_height() * sc
            bx = px + 50
            if snd:
                ctx.save(); ctx.set_font_size(30); setc(ctx, '#8E8E93', a); ctx.move_to(bx + 30, y + 6); ctx.show_text(snd); ctx.restore()
                y += 30
            ctx.save(); rrect(ctx, bx, y, bw, bh, 40); ctx.clip()
            ctx.translate(bx, y); ctx.scale(sc, sc); ctx.set_source_surface(text, 0, 0); ctx.paint_with_alpha(a)
            ctx.restore()
            setc(ctx, '#3A3A3C', a); ctx.set_line_width(4); rrect(ctx, bx, y, bw, bh, 40); ctx.stroke()
            y += bh + 35
            continue
        max_tw = pw - 200                      # text must stay well inside the phone
        words, lines, cur = text.split(), [], ''
        for w_ in words:
            tst = (cur + ' ' + w_).strip()
            if ctx.text_extents(tst).x_advance <= max_tw or not cur:
                cur = tst
            else:
                lines.append(cur); cur = w_
        if cur:
            lines.append(cur)
        tw = max(ctx.text_extents(l).x_advance for l in lines)
        bw = tw + 80
        bh = 58 + 72 * len(lines)
        bx = px + pw - 50 - bw if mine else px + 50
        if snd and not mine:
            ctx.save(); ctx.set_font_size(30); setc(ctx, '#8E8E93', a); ctx.move_to(bx + 30, y + 6); ctx.show_text(snd); ctx.restore()
            y += 30
        setc(ctx, '#0A84FF' if mine else '#2C2C2E', a); rrect(ctx, bx, y, bw, bh, 60); ctx.fill()
        setc(ctx, '#FFFFFF', a)
        for li, ln in enumerate(lines):
            ctx.move_to(bx + 40, y + 86 + li * 72); ctx.show_text(ln)
        y += bh + 35
    hands(ctx, px, py, pw, ph)

def hands(ctx, px, py, pw, ph):
    setc(ctx, '#B57D55')
    ellipse(ctx, px + 30, py + ph + 40, 120, 95); ctx.fill()
    ellipse(ctx, px + pw - 30, py + ph + 40, 120, 95); ctx.fill()
    setc(ctx, '#9E6A45')
    ellipse(ctx, px + 70, py + ph - 10, 55, 40); ctx.fill()
    ellipse(ctx, px + pw - 70, py + ph - 10, 55, 40); ctx.fill()


def door_gap_pov(ctx, inner_draw, t, gap=0.4, door_col='#3A2C20'):
    """inside the dark room looking out through a door opened `gap` (0..1) — the hallway is visible in the gap."""
    gx0 = 300; gw = 30 + 540 * gap
    ctx.save(); ctx.rectangle(gx0, 0, gw, H); ctx.clip()
    inner_draw(ctx, gx0, 0, gw, H)
    ctx.restore()
    setc(ctx, '#07090E'); ctx.rectangle(0, 0, gx0, H); ctx.fill()          # frame side, dark room
    vgrad(ctx, gx0 + gw, 0, W - gx0 - gw, H, door_col, '#1E160F')          # the door panel
    setc(ctx, '#000000', 0.5); ctx.rectangle(gx0 + gw, 0, 22, H); ctx.fill()
    setc(ctx, '#C9CED6', 0.8); rrect(ctx, gx0 + gw + 60, 1080, 26, 90, 8); ctx.fill()   # handle
    glow(ctx, gx0 + gw / 2, H / 2, 500, '#BFD6FF', 0.12)

def door_edge_close(ctx, t, gap=0.25, hand=1.0, red=0.6):
    """extreme close-up of the door edge: hallway light in the gap, optional gray fingers curling around it."""
    vgrad(ctx, 0, 0, W, H, '#0A0D14', '#050608')
    ex = 470
    gw = 20 + 260 * gap
    vgrad(ctx, ex - gw, 0, gw, H, '#C9D4E0', '#7F8A96')                    # light through the gap
    setc(ctx, '#FF1E1E', 0.25 * red); ctx.rectangle(ex - gw, 0, gw, H); ctx.fill()
    vgrad(ctx, ex, 0, W - ex, H, '#4A3828', '#2A1F16')                      # door face
    setc(ctx, '#6B5440'); ctx.rectangle(ex, 0, 26, H); ctx.fill()           # edge
    setc(ctx, '#8E959E'); rrect(ctx, ex + 4, 700, 18, 260, 6); ctx.fill()   # latch plate
    if hand > 0:
        ctx.save(); ctx.translate((1 - hand) * -260, 0)
        skin = '#A7A6A2'
        setc(ctx, '#1F5E3A'); rrect(ctx, ex - gw - 200, 860, gw + 220, 200, 50); ctx.fill()   # sleeve in the gap
        setc(ctx, skin); rrect(ctx, ex - 60, 870, 120, 170, 40); ctx.fill()                  # back of hand on the edge
        for k in range(4):                                                                   # fingers over the door face
            y = 860 + k * 46
            fl = 120 + 30 * math.sin(k * 1.7 + t * 9) * 0.3
            setc(ctx, skin); rrect(ctx, ex + 10, y, fl, 38, 19); ctx.fill()
            setc(ctx, '#6E6C68'); rrect(ctx, ex + fl - 18, y + 6, 22, 26, 8); ctx.fill()       # dark nails
        setc(ctx, '#7D7B77', 0.7)
        for k in range(3):
            ctx.set_line_width(4); ctx.move_to(ex - 40 + k * 30, 900); ctx.line_to(ex - 30 + k * 30, 1010); ctx.stroke()   # veins
        ctx.restore()


# ---------------------------------------------------------------- Part 3 additions
LOOKS['dawson_inf'] = dict(skin='#A9A7A2', hair='#8E8E8E', hairstyle='short', jacket='#5C626B', jacket_dark='#4A4F57',
                           pants='#4A4F57', shoes='#1E1E1E', pack=None, hood=False, knocker=True)

def lcd_text(ctx, text, x, y, size, col='#1E2A22'):
    ctx.save()
    ctx.select_font_face('DejaVu Sans Mono', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    ext = ctx.text_extents(text)
    setc(ctx, col); ctx.move_to(x - ext.x_advance / 2, y); ctx.show_text(text)
    ctx.restore()

def lab_timer(ctx, cx, cy, s, secs, led=0.0, press=0.0):
    """white digital lab timer (front), centred at cx, cy. secs -> MM:SS on the LCD."""
    w, h = 420 * s, 300 * s
    setc(ctx, '#000000', 0.35); rrect(ctx, cx - w / 2 + 14 * s, cy - h / 2 + 18 * s, w, h, 40 * s); ctx.fill()
    vgrad(ctx, cx - w / 2, cy - h / 2, w, h, '#F2F2EE', '#C9CBC6')
    rrect(ctx, cx - w / 2, cy - h / 2, w, h, 40 * s); ctx.set_source_rgba(0, 0, 0, 0); ctx.fill()
    setc(ctx, '#E9EAE5'); rrect(ctx, cx - w / 2, cy - h / 2, w, h, 40 * s); ctx.fill()
    setc(ctx, '#B8BBB4'); ctx.set_line_width(5 * s); rrect(ctx, cx - w / 2, cy - h / 2, w, h, 40 * s); ctx.stroke()
    # LCD
    setc(ctx, '#9FB59A'); rrect(ctx, cx - 170 * s, cy - 115 * s, 340 * s, 130 * s, 14 * s); ctx.fill()
    setc(ctx, '#000000', 0.12); rrect(ctx, cx - 170 * s, cy - 115 * s, 340 * s, 16 * s, 8 * s); ctx.fill()
    secs = max(0, int(math.ceil(secs)))
    lcd_text(ctx, f'{secs // 60:02d}:{secs % 60:02d}', cx, cy - 10 * s, 96 * s)
    # buttons
    for k, lab in enumerate(('MIN', 'SEC', 'START')):
        bx = cx - 130 * s + k * 130 * s
        dn = press if k == 2 else 0
        setc(ctx, '#5A6068'); rrect(ctx, bx - 52 * s, cy + 52 * s + 6 * s * dn, 104 * s, 54 * s, 14 * s); ctx.fill()
        ctx.save(); ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(24 * s)
        ext = ctx.text_extents(lab); setc(ctx, '#FFFFFF'); ctx.move_to(bx - ext.x_advance / 2, cy + 88 * s + 6 * s * dn); ctx.show_text(lab)
        ctx.restore()
    # red LED
    glow(ctx, cx + 175 * s, cy - 125 * s, 70 * s, '#FF2A2A', 0.7 * led)
    setc(ctx, '#7A1010' if led < 0.5 else '#FF4A4A'); circle(ctx, cx + 175 * s, cy - 125 * s, 11 * s); ctx.fill()

def lab_bench_close(ctx, t):
    """dark lab bench top, close (for prop shots)"""
    vgrad(ctx, 0, 0, W, H, '#0B111C', '#05070C')
    vgrad(ctx, 0, 1080, W, H - 1080, '#23262C', '#121418')
    setc(ctx, '#33363D'); ctx.rectangle(0, 1070, W, 14); ctx.fill()
    # flask + rack silhouettes in the back
    setc(ctx, '#9FE3C9', 0.25); poly(ctx, [(120, 1070), (220, 1070), (190, 880), (150, 880)]); ctx.fill()
    setc(ctx, '#9FE3C9', 0.18); poly(ctx, [(860, 1070), (980, 1070), (940, 840), (900, 840)]); ctx.fill()
    for k in range(7):
        y = 160 + k * 120
        setc(ctx, '#9FB8D8', 0.06); poly(ctx, [(0, y), (W, y - 60), (W, y - 20), (0, y + 40)]); ctx.fill()

def door_bottom(ctx, t, slide=0.0, red=0.6, timer_led=0.0, secs=60):
    """floor-level view of the bottom of the classroom door; a lab timer slides out through the gap (slide 0..1)."""
    vgrad(ctx, 0, 0, W, H, '#1F170F', '#120D08')                  # door face fills the frame
    setc(ctx, '#2A2017'); ctx.rectangle(120, 0, 840, 1180); ctx.fill()
    setc(ctx, '#3A2C1F'); ctx.set_line_width(10); ctx.rectangle(180, 80, 720, 1000); ctx.stroke()
    gy = 1200                                                       # gap under the door
    vgrad(ctx, 0, gy, W, 60, '#D6E0EA', '#8E9AA6')
    setc(ctx, '#FF1E1E', 0.25 * red); ctx.rectangle(0, gy, W, 60); ctx.fill()
    glow(ctx, W / 2, gy + 30, 700, '#C9D8EE', 0.18)
    # floor inside (dark, perspective tiles) with light spill
    vgrad(ctx, 0, gy + 60, W, H - gy - 60, '#2A2620', '#0C0B09')
    g = cairo.LinearGradient(0, gy + 60, 0, gy + 500)
    g.add_color_stop_rgba(0, 0.75, 0.8, 0.9, 0.35); g.add_color_stop_rgba(1, 0.75, 0.8, 0.9, 0)
    ctx.rectangle(0, gy + 60, W, 440); ctx.set_source(g); ctx.fill()
    setc(ctx, '#000000', 0.35)
    for i in range(1, 7):
        y = gy + 60 + (i / 7) ** 1.6 * (H - gy - 60); ctx.rectangle(0, y, W, 4); ctx.fill()
    # the timer lying flat, sliding toward the gap (gets smaller + disappears under the door)
    if slide < 1.0:
        sc = lerp(0.95, 0.32, ease(slide)); y = lerp(1700, gy + 40, ease(slide))
        ctx.save(); ctx.rectangle(0, gy + 8 if slide > 0.75 else 0, W, H); ctx.clip()
        ctx.translate(W / 2, y); ctx.scale(1, 0.42); lab_timer(ctx, 0, 0, sc, secs, led=timer_led)
        ctx.restore()
    # motion streaks
    if 0.05 < slide < 0.9:
        setc(ctx, '#FFFFFF', 0.12)
        for k in range(6):
            x = 330 + k * 85; ctx.rectangle(x, lerp(1750, gy + 60, ease(slide)) + 60, 6, 220); ctx.fill()

def hall_timer(ctx, t, x=540, y=1150, s=0.18, beeping=True):
    """the lab timer lying on the hallway floor, its LED blinking while it beeps"""
    led = 1.0 if (beeping and (t * 2) % 1 < 0.45) else 0.0
    ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.45)
    lab_timer(ctx, 0, 0, s, 0, led=led)
    ctx.restore()
    if led:
        glow(ctx, x, y, 160 * s / 0.18, '#FF2A2A', 0.35)

def stairwell(ctx, t, door=0.0, red=0.5):
    """concrete stairwell, roof-access door on the left (door: 0 closed .. 1 open to the red hallway), stairs going up right."""
    vgrad(ctx, 0, 0, W, H, '#3A3E44', '#24272C')
    setc(ctx, '#2E3137')
    for k in range(9):                                             # cinder-block lines
        ctx.rectangle(0, 120 + k * 150, W, 4); ctx.fill()
    # stairs going up to the right
    for k in range(9):
        x0 = 560 + k * 70; y0 = 1500 - k * 95
        setc(ctx, '#4E535B'); ctx.rectangle(x0, y0, W - x0, 22); ctx.fill()
        setc(ctx, '#33373D'); ctx.rectangle(x0, y0 + 22, W - x0, 73); ctx.fill()
        setc(ctx, '#D9B23A', 0.8); ctx.rectangle(x0, y0, 70, 8); ctx.fill()   # yellow nosing
    setc(ctx, '#8E959E'); ctx.set_line_width(14)
    ctx.move_to(560, 1300); ctx.line_to(W + 40, 1300 - 640 * 95 / 70 * 0.6); ctx.stroke()  # handrail
    # floor landing
    vgrad(ctx, 0, 1500, W, H - 1500, '#3B3F45', '#1A1C20')
    # the door we came through
    setc(ctx, '#55606A'); ctx.rectangle(90, 520, 400, 1000); ctx.fill()
    if door > 0:
        vgrad(ctx, 110, 540, 360, 980, '#C9D4E0', '#7F8A96')
        setc(ctx, '#FF1E1E', 0.3 * red); ctx.rectangle(110, 540, 360, 980); ctx.fill()
    dw = 360 * (1 - 0.85 * door)
    vgrad(ctx, 110, 540, dw, 980, '#6E7A84', '#4F5961')
    setc(ctx, '#C9CED6'); rrect(ctx, 110 + dw * 0.12, 1040, dw * 0.76, 34, 10); ctx.fill()        # push bar
    # sign above the door
    setc(ctx, '#0F5132'); rrect(ctx, 150, 390, 280, 100, 10); ctx.fill()
    ctx.save(); ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(34); setc(ctx, '#FFFFFF'); ctx.move_to(172, 437); ctx.show_text('ROOF ACCESS')
    ctx.set_font_size(18); ctx.move_to(176, 470); ctx.show_text('AUTHORIZED PERSONNEL ONLY')
    ctx.restore()
    # emergency light (two lamps)
    setc(ctx, '#D9DDE1'); rrect(ctx, 640, 170, 180, 60, 10); ctx.fill()
    for xx in (665, 795):
        glow(ctx, xx, 200, 260, '#FFF1C2', 0.35)
        setc(ctx, '#FFF6D8'); circle(ctx, xx, 200, 20); ctx.fill()

_GYM = {}
def gym_photo_surface(w=1000, h=1250):
    """a flash photo of the dark gym: students standing in rows, all facing the camera, white eyes. Cached."""
    if (w, h) in _GYM:
        return _GYM[(w, h)]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    c.scale(w / W, h / (W * 1.25))
    HH = W * 1.25
    vgrad(c, 0, 0, W, HH, '#05070B', '#0C0F15')
    # back wall + bleachers + hoop, barely visible
    setc(c, '#11151C'); c.rectangle(0, 200, W, 420); c.fill()
    for k in range(5):
        setc(c, '#171B23'); c.rectangle(0, 300 + k * 60, W, 30); c.fill()
    setc(c, '#2A2F38'); c.rectangle(440, 120, 200, 130); c.fill()
    setc(c, '#6E2A1A'); c.set_line_width(8); c.move_to(490, 270); c.line_to(590, 270); c.stroke()
    # wooden floor, flash falloff
    vgrad(c, 0, 620, W, HH - 620, '#2E2416', '#6B5432')
    setc(c, '#E0A040', 0.25); c.set_line_width(6); c.move_to(0, 900); c.curve_to(300, 860, 780, 860, W, 900); c.stroke()
    # rows of students (back -> front)
    rng = [STUDENTS[(i * 3) % 5] for i in range(30)]
    rows = [(640, 0.34, 9), (760, 0.44, 7), (900, 0.56, 6), (1080, 0.72, 5)]
    n = 0
    for ri, (fy, sc, cnt) in enumerate(rows):
        for k in range(cnt):
            x = (k + 0.5) / cnt * W + (ri % 2) * 18 - 9
            if ri == 3 and k == 2:
                look = LOOKS['dawson_inf']
            else:
                look = dict(rng[n % len(rng)], skin='#A9A7A2', knocker=True, pack=None); n += 1
            p = default_pose(); p.update(tilt=0.06 * math.sin(k * 2.3 + ri), arm_f=0.05, arm_b=0.05)
            draw_character(c, x, fy + 160 * sc, sc, look, p, facing=0)
        # flash falloff: rows further back darker
        setc(c, '#05070B', 0.55 - ri * 0.15); c.rectangle(0, 0, W, fy + 170 * sc); c.fill()
    # flash hot-spot + grain
    glow(c, W / 2, HH * 0.78, 700, '#FFF4DD', 0.10)
    g = cairo.RadialGradient(W / 2, HH / 2, HH * 0.3, W / 2, HH / 2, HH * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.8)
    c.rectangle(0, 0, W, HH); c.set_source(g); c.fill()
    _GYM[(w, h)] = s
    return s
