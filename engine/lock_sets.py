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

ALERT_P1 = ('Civil Danger Warning',
            ["Ridge County Sheriff: Violent", "individuals reported near", "Ridgeview High School.", "",
             "Shelter in place. Lock doors.", "Do not approach anyone who", "appears confused or aggressive.", "",
             "Updates: ridgecounty.gov/alerts"])

def phone_alert(ctx, t, appear=0.2, shake=0.0, alert=None):
    """alert = (title, body lines); default is Part 1's sheriff warning."""
    title, body = alert or ALERT_P1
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
    setc(ctx, '#FFFFFF', a); ctx.set_font_size(40); ctx.move_to(cx + 40, cy + 140); ctx.show_text(title)
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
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


# ---------------------------------------------------------------- Part 4 additions
def text_c(ctx, text, x, y, size, col='#FFFFFF', bold=True, a=1.0):
    ctx.save()
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size); ext = ctx.text_extents(text)
    setc(ctx, col, a); ctx.move_to(x - ext.x_advance / 2, y); ctx.show_text(text)
    ctx.restore()

def roof_door(ctx, t, open_=0.0, alarm=0.0, dark=0.0):
    """top landing: grey steel roof door with a push bar and the red alarm sign. open_ 0..1 floods it with daylight."""
    vgrad(ctx, 0, 0, W, H, '#33373D', '#1F2226')
    setc(ctx, '#2A2D32')
    for k in range(12):
        ctx.rectangle(0, 80 + k * 140, W, 4); ctx.fill()
    vgrad(ctx, 0, 1540, W, H - 1540, '#3A3E44', '#17191C')
    # frame + daylight behind
    setc(ctx, '#4E5760'); ctx.rectangle(230, 380, 620, 1180); ctx.fill()
    if open_ > 0:
        vgrad(ctx, 255, 405, 570, 1135, '#FFFFFF', '#CFE3F5')
    dw = 570 * (1 - 0.92 * ease(open_))
    vgrad(ctx, 255, 405, dw, 1135, '#7C8790', '#59626A')
    if dw > 120:
        setc(ctx, '#C9CED6'); rrect(ctx, 255 + dw * 0.1, 1010, dw * 0.8, 46, 14); ctx.fill()   # push bar
        setc(ctx, '#8E959E'); rrect(ctx, 255 + dw * 0.1, 1050, dw * 0.8, 10, 4); ctx.fill()
        # red alarm sign on the door
        sx, sy, sw, sh = 255 + dw * 0.5 - 200 * dw / 570, 640, 400 * dw / 570, 250
        setc(ctx, '#C1121F'); rrect(ctx, sx, sy, sw, sh, 12); ctx.fill()
        setc(ctx, '#FFFFFF'); ctx.set_line_width(5); rrect(ctx, sx + 12, sy + 12, sw - 24, sh - 24, 8); ctx.stroke()
        ctx.save(); ctx.translate(sx + sw / 2, 0); ctx.scale(dw / 570, 1)
        text_c(ctx, 'EMERGENCY EXIT ONLY', 0, sy + 82, 34)
        text_c(ctx, 'ALARM', 0, sy + 158, 66)
        text_c(ctx, 'WILL SOUND', 0, sy + 214, 46)
        ctx.restore()
    if open_ > 0:
        glow(ctx, 255 + dw + (570 - dw) / 2, 900, 900, '#FFFFFF', 0.5 * ease(open_))
    # alarm box above the door
    setc(ctx, '#D9DDE1'); rrect(ctx, 470, 270, 140, 80, 10); ctx.fill()
    on = alarm > 0 and (t * 4) % 1 < 0.5
    glow(ctx, 540, 300, 420, '#FF2A2A', 0.7 * alarm if on else 0.0)
    setc(ctx, '#FF3B3B' if on else '#7A1010'); circle(ctx, 540, 305, 26); ctx.fill()
    if dark > 0:
        setc(ctx, '#050A18', 0.7 * dark); ctx.rectangle(0, 0, W, H); ctx.fill()

def phone_power_off(ctx, t, t0, slide_t=0.9):
    """iOS-style power-off screen: 'slide to power off' slider, then the screen goes black."""
    px, py, pw, ph = phone_frame(ctx, t)
    s = ease(prog(t, t0, t0 + slide_t))
    off = prog(t, t0 + slide_t + 0.15, t0 + slide_t + 0.55)
    vgrad(ctx, px, py, pw, ph, '#2B2F3A', '#0E1016')
    rrect(ctx, px, py, pw, ph, 78)
    sx, sy, sw, sh = px + 70, py + 300, pw - 140, 150
    setc(ctx, '#FFFFFF', 0.22); rrect(ctx, sx, sy, sw, sh, sh / 2); ctx.fill()
    knob = sx + 10 + s * (sw - sh)
    setc(ctx, '#FFFFFF', 0.95); circle(ctx, knob + sh / 2 - 10, sy + sh / 2, sh / 2 - 12); ctx.fill()
    # power glyph
    setc(ctx, '#FF3B30'); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    cx, cy = knob + sh / 2 - 10, sy + sh / 2
    ctx.arc(cx, cy, 30, -math.pi / 2 + 0.6, 3 * math.pi / 2 - 0.6); ctx.stroke()
    ctx.move_to(cx, cy - 40); ctx.line_to(cx, cy - 8); ctx.stroke()
    text_c(ctx, 'slide to power off', sx + sw / 2 + 50, sy + sh / 2 + 14, 40, '#FFFFFF', False, 0.8 * (1 - s))
    setc(ctx, '#FFFFFF', 0.15); circle(ctx, px + pw / 2, py + ph - 330, 70); ctx.fill()
    ctx.set_line_width(6); setc(ctx, '#FFFFFF', 0.9)
    ctx.move_to(px + pw / 2 - 22, py + ph - 352); ctx.line_to(px + pw / 2 + 22, py + ph - 308); ctx.stroke()
    ctx.move_to(px + pw / 2 + 22, py + ph - 352); ctx.line_to(px + pw / 2 - 22, py + ph - 308); ctx.stroke()
    text_c(ctx, 'Cancel', px + pw / 2, py + ph - 220, 34, '#FFFFFF', False, 0.8)
    if off > 0:
        setc(ctx, '#000000', off); rrect(ctx, px, py, pw, ph, 78); ctx.fill()
    hands(ctx, px, py, pw, ph)

def stairwell_down(ctx, t, door_light=0.0, climbers=0.0):
    """looking down the stairwell shaft over the rail: flights spiralling down to a doorway far below.
    door_light 0..1 = the bottom door bangs open (red hall light); climbers 0..1 = shadows/hands coming up."""
    vgrad(ctx, 0, 0, W, H, '#2C3036', '#0A0B0D')
    cx, cy = 560, 1180
    for k in range(7):          # nested flights, getting smaller and darker
        f = k / 7
        w = lerp(1080, 150, f ** 0.8); h = lerp(1500, 210, f ** 0.8)
        x0, y0 = cx - w / 2 + 40 * math.sin(k * 1.3), cy - h / 2 + 150 * f
        sh = lerp(1.0, 0.15, f)
        setc(ctx, _mix('#4E535B', '#0C0D10', 1 - sh)); ctx.set_line_width(lerp(40, 6, f))
        ctx.rectangle(x0, y0, w, h); ctx.stroke()
        setc(ctx, _mix('#D9B23A', '#0C0D10', 1 - sh * 0.8), 0.7); ctx.set_line_width(lerp(8, 2, f))
        ctx.move_to(x0, y0 + h * 0.3); ctx.line_to(x0 + w * 0.5, y0); ctx.stroke()
        # handrail
        setc(ctx, _mix('#8E959E', '#0C0D10', 1 - sh)); ctx.set_line_width(lerp(22, 3, f))
        ctx.rectangle(x0 + 30 * (1 - f), y0 + 30 * (1 - f), w - 60 * (1 - f), h - 60 * (1 - f)); ctx.stroke()
    # the shaft bottom + door
    bx, by = cx - 60, cy + 120
    setc(ctx, '#050506'); ctx.rectangle(bx - 30, by - 40, 180, 140); ctx.fill()
    if door_light > 0:
        setc(ctx, '#FF3B3B', 0.85 * door_light); ctx.rectangle(bx, by - 25, 60 * door_light + 8, 110); ctx.fill()
        glow(ctx, bx + 30, by + 30, 420, '#FF2A2A', 0.45 * door_light)
    if climbers > 0:
        # silhouettes on the lower flights + grey hands sliding up the rails
        for k in range(9):
            ph = (k * 0.37 + climbers * 0.6) % 1
            f = lerp(0.75, 0.35, ph)
            w = lerp(1080, 150, f ** 0.8); h = lerp(1500, 210, f ** 0.8)
            x = cx - w / 2 + (k * 97 % 100) / 100 * w; y = cy - h / 2 + 150 * f + (h if k % 2 else 0) * 0.9
            r = lerp(58, 20, f)
            setc(ctx, '#08090B', 0.9 * min(1, climbers * 2)); circle(ctx, x, y, r); ctx.fill()
            ellipse(ctx, x, y + r * 1.8, r * 1.3, r * 1.4); ctx.fill()
            glow(ctx, x - r * 0.3, y, r * 1.2, '#FFFFFF', 0.25 * climbers)
            setc(ctx, '#F4F6F2', 0.9 * climbers); circle(ctx, x - r * 0.3, y - r * 0.1, r * 0.18); ctx.fill(); circle(ctx, x + r * 0.3, y - r * 0.1, r * 0.18); ctx.fill()
        for k in range(4):     # grey hands gripping the nearest rail, sliding up
            u = (k * 0.29 + climbers * 0.5) % 1
            hx = 120 + u * 840; hy = 1180 + 560 * (1 - abs(2 * u - 1)) * 0.15 + 520
            a = min(1, climbers * 1.5)
            setc(ctx, '#A7A6A2', a); rrect(ctx, hx - 34, hy - 26, 68, 52, 20); ctx.fill()
            for j in range(4):
                setc(ctx, '#A7A6A2', a); rrect(ctx, hx - 32 + j * 17, hy - 52, 14, 40, 7); ctx.fill()
                setc(ctx, '#6E6C68', a); rrect(ctx, hx - 31 + j * 17, hy - 52, 12, 10, 4); ctx.fill()

def _mix(c1, c2, f):
    a, b = hexc(c1), hexc(c2)
    r, g, bb = (a[i] + (b[i] - a[i]) * f for i in range(3))
    return '#%02X%02X%02X' % (int(r * 255), int(g * 255), int(bb * 255))

def rooftop(ctx, t, wind=1.0):
    """flat school roof at mid-morning: overcast sky, distant town, HVAC units, gravel, the open door hut."""
    vgrad(ctx, 0, 0, W, 1100, '#8FA3B5', '#D7DEE3')
    # clouds drifting
    for k in range(5):
        x = (k * 260 + t * 12 * (1 + k * 0.2)) % (W + 400) - 200
        setc(ctx, '#FFFFFF', 0.25); ellipse(ctx, x, 180 + k * 110, 260, 50); ctx.fill()
    # smoke columns on the horizon
    for x0, h in ((180, 380), (820, 300)):
        for j in range(8):
            yy = 980 - j * h / 8; xx = x0 + 18 * math.sin(j * 0.9 + t * 0.6) + j * 10
            setc(ctx, '#4A4F55', 0.35 - j * 0.03); circle(ctx, xx, yy, 38 + j * 8); ctx.fill()
    # town silhouette
    setc(ctx, '#6E7B86')
    for k in range(14):
        x = k * 80; hh = 60 + (k * 37) % 90
        ctx.rectangle(x, 1000 - hh, 70, hh + 20); ctx.fill()
    setc(ctx, '#55616B'); ctx.rectangle(0, 1010, W, 30); ctx.fill()
    # roof surface
    vgrad(ctx, 0, 1040, W, H - 1040, '#8C8C88', '#5E5E5A')
    setc(ctx, '#000000', 0.08)
    for k in range(40):
        ctx.rectangle((k * 131) % W, 1060 + (k * 53) % (H - 1060), 6, 4); ctx.fill()
    # parapet (front edge)
    setc(ctx, '#B9B7AF'); ctx.rectangle(0, 1040, W, 26); ctx.fill()
    # HVAC unit left, door hut right
    setc(ctx, '#A9AFB4'); ctx.rectangle(40, 900, 260, 210); ctx.fill()
    setc(ctx, '#7F868C')
    for k in range(6):
        ctx.rectangle(60, 920 + k * 30, 220, 10); ctx.fill()
    setc(ctx, '#9A9C98'); ctx.rectangle(760, 760, 320, 360); ctx.fill()
    setc(ctx, '#EDEFF0'); ctx.rectangle(820, 840, 160, 280); ctx.fill()          # open door, light inside
    setc(ctx, '#7C8790'); poly(ctx, [(820, 840), (760, 820), (760, 1140), (820, 1120)]); ctx.fill()

def roof_edge_pov(ctx, t, lean=0.0, look_up=0.0):
    """POV walking to the parapet and looking over: lean 0..1 tilts the view down to the parking lot."""
    off = lean * 900
    ctx.save(); ctx.translate(0, -off)
    vgrad(ctx, 0, -200, W, 1100, '#8FA3B5', '#D7DEE3')
    setc(ctx, '#6E7B86')
    for k in range(14):
        x = k * 80; hh = 60 + (k * 37) % 90
        ctx.rectangle(x, 900 - hh, 70, hh + 20); ctx.fill()
    # ground far below (parking lot top), revealed as you lean
    parking_lot(ctx, t, 0, 900, W, 1900, crowd=1.0, look_up=look_up)
    ctx.restore()
    # parapet + your hands on it (foreground)
    py = lerp(1500, 1750, lean)
    vgrad(ctx, 0, py, W, H - py, '#C9C7BF', '#8E8C85')
    setc(ctx, '#6E6C66'); ctx.rectangle(0, py, W, 10); ctx.fill()
    for hx, d in ((300, -1), (780, 1)):
        setc(ctx, '#9B2F2F'); poly(ctx, [(hx - 70, py + 50), (hx + 70, py + 50), (hx + 150 + d * 120, H + 20), (hx - 150 + d * 120, H + 20)]); ctx.fill()
        setc(ctx, '#7A2424'); poly(ctx, [(hx - 70, py + 50), (hx + 70, py + 50), (hx + 80, py + 90), (hx - 80, py + 90)]); ctx.fill()
        setc(ctx, '#C68A5E'); ellipse(ctx, hx, py + 22, 92, 48); ctx.fill()
        for j in range(4):
            setc(ctx, '#B57A50'); rrect(ctx, hx - 70 + j * 38, py - 26, 30, 50, 14); ctx.fill()

def _lot(ctx, t, x0, y0, w, h, crowd, look_up, scale, seed):
    import random as _r
    rng = _r.Random(seed)
    vgrad(ctx, x0, y0, w, h, '#4A4C4F', '#3A3C3F')
    # parking lines
    setc(ctx, '#E8E6DA', 0.7)
    rows = int(h / (360 * scale)) + 1
    for r in range(rows):
        yy = y0 + 120 * scale + r * 360 * scale
        for k in range(int(w / (130 * scale)) + 1):
            ctx.rectangle(x0 + k * 130 * scale, yy, 5 * scale, 170 * scale); ctx.fill()
    # cars
    cols = ['#9E2B25', '#2F4F7A', '#D9D9D9', '#1E1E1E', '#6B6F78', '#3F7A5A']
    cars = []
    for r in range(rows):
        yy = y0 + 125 * scale + r * 360 * scale
        for k in range(int(w / (130 * scale))):
            if rng.random() < 0.55:
                cx = x0 + k * 130 * scale + 65 * scale
                cars.append((cx - 52 * scale, yy, cx + 52 * scale, yy + 170 * scale))
                setc(ctx, rng.choice(cols)); rrect(ctx, cx - 45 * scale, yy + 8 * scale, 90 * scale, 155 * scale, 22 * scale); ctx.fill()
                setc(ctx, '#1A2430', 0.85); rrect(ctx, cx - 36 * scale, yy + 40 * scale, 72 * scale, 40 * scale, 8 * scale); ctx.fill()
    # crowd (heads from above)
    n = int(260 * crowd * (w * h) / (1080 * 1900) / scale ** 2)
    skins = ['#A9A7A2', '#9E9C97', '#B2B0AB', '#8F8D88']
    hairs = ['#151010', '#2B1D16', '#5A2E1A', '#C79A4B', '#3A2E25', '#8E8E8E']
    shirts = ['#4B5D7A', '#7A4B8C', '#3F7A5A', '#B04A3A', '#6B6F78', '#D9772B', '#1F5E3A', '#E3B23C']
    shirts = [_mix(c_, '#2A2C2F', 0.4) for c_ in shirts]
    placed = 0
    while placed < n:
        x = x0 + rng.random() * w; y = y0 + rng.random() * h
        if any(a <= x <= c_ and b <= y <= d for (a, b, c_, d) in cars):
            continue
        placed += 1
        sway = 2 * scale * math.sin(t * 1.3 + placed)
        r = 16 * scale * (0.85 + 0.3 * rng.random())
        setc(ctx, '#000000', 0.25); ellipse(ctx, x + 8 * scale, y + 10 * scale, r * 1.7, r * 1.2); ctx.fill()
        setc(ctx, rng.choice(shirts)); ellipse(ctx, x + sway, y + r * 0.9, r * 1.6, r * 1.05); ctx.fill()     # shoulders
        if look_up > 0.5:
            setc(ctx, rng.choice(skins)); circle(ctx, x + sway, y, r); ctx.fill()
            setc(ctx, rng.choice(hairs)); ctx.arc(x + sway, y, r, math.pi, 2 * math.pi); ctx.fill()
            for ex in (-0.38, 0.38):
                glow(ctx, x + sway + ex * r, y + r * 0.2, r * 0.7, '#FFFFFF', 0.4)
                setc(ctx, '#F4F6F2'); circle(ctx, x + sway + ex * r, y + r * 0.2, r * 0.2); ctx.fill()
        else:
            setc(ctx, rng.choice(hairs)); circle(ctx, x + sway, y, r); ctx.fill()

def parking_lot(ctx, t, x0, y0, w, h, crowd=1.0, look_up=0.0, scale=1.0, seed=5):
    """top-down parking lot with cars and a crowd of infected standing between them; look_up>0.5 shows their faces."""
    _lot(ctx, t, x0, y0, w, h, crowd, look_up, scale, seed)

def faces_up(ctx, t, zoom=1.0, seed=9, mouth=0.0, twitch=0.0):
    """close, high-angle view of the crowd: grey faces tilted up toward the camera, white eyes, mouths slack.
    Part 13: mouth 0..1 = every mouth moves in the same rhythm (whispering together); twitch 0..1 = heads jerk."""
    import random as _r
    rng = _r.Random(seed)
    vgrad(ctx, 0, 0, W, H, '#3A3C3F', '#2A2C2F')
    skins = ['#A9A7A2', '#9E9C97', '#B2B0AB', '#8F8D88']
    hairs = ['#151010', '#2B1D16', '#5A2E1A', '#C79A4B', '#3A2E25', '#8E8E8E']
    shirts = ['#4B5D7A', '#7A4B8C', '#3F7A5A', '#B04A3A', '#6B6F78', '#D9772B', '#1F5E3A', '#E3B23C']
    pts = []
    for row in range(9):
        for k in range(6):
            pts.append(((k + 0.5 + (row % 2) * 0.5) / 6 * W + rng.uniform(-40, 40) - 40, -80 + row * 250 + rng.uniform(-40, 40), rng.uniform(0.85, 1.15)))
    pts.sort(key=lambda p: p[1])
    for (x, y, s) in pts:
        r = 78 * s * zoom
        sway = 4 * math.sin(t * 1.2 + x) + twitch * 14 * math.sin(t * 41 + y * 0.1) * (math.sin(t * 9 + x) > 0.2)
        setc(ctx, '#000000', 0.3); ellipse(ctx, x + 14, y + 20, r * 1.9, r * 1.4); ctx.fill()
        setc(ctx, rng.choice(shirts)); ellipse(ctx, x + sway, y + r * 1.25, r * 1.9, r * 1.0); ctx.fill()
        sk = rng.choice(skins)
        setc(ctx, sk); ellipse(ctx, x + sway, y, r * 0.92, r); ctx.fill()
        hr = rng.choice(hairs)
        setc(ctx, hr); ctx.save(); ellipse(ctx, x + sway, y - r * 0.15, r * 0.98, r * 0.9); ctx.clip()
        ctx.rectangle(x + sway - r * 1.2, y - r * 1.3, r * 2.4, r * 0.75); ctx.fill(); ctx.restore()
        for ex in (-0.36, 0.36):
            glow(ctx, x + sway + ex * r, y + r * 0.05, r * 0.55, '#FFFFFF', 0.35)
            setc(ctx, '#F4F6F2'); ellipse(ctx, x + sway + ex * r, y + r * 0.05, r * 0.19, r * 0.2); ctx.fill()
        mo = 1.0 + 2.6 * mouth * abs(math.sin(t * 11)) * (0.6 + 0.4 * math.sin(t * 4.3))
        setc(ctx, '#3A1E1A'); ellipse(ctx, x + sway, y + r * 0.55, r * 0.17, r * 0.13 * mo); ctx.fill()


# ---------------------------------------------------------------- Part 5 additions
ALERT_QUARANTINE = ('Civil Emergency Message',
                    ["Ridge County Sheriff: By order", "of the County Health Dept.,", "Ridgeview High School is",
                     "under QUARANTINE.", "", "No entry or exit permitted.", "Do not approach the campus.",
                     "Persons inside: stay in place.", "Updates: ridgecounty.gov/alerts"])

def roof_door_out(ctx, t, open_=0.0, hit=0.0, alarm=0.0, eyes=0.0, sky=True):
    """the stair hut seen from the roof: concrete wall, steel door that opens toward the camera, red strobe above.
    open_ 0..1 swings the door out (dark stairwell inside, eyes>0 = white eyes in it); hit 0..1 = door bulges/jolts."""
    if sky:
        vgrad(ctx, 0, 0, W, 700, '#8FA3B5', '#C9D3DA')
    # hut wall
    vgrad(ctx, 0, 180, W, 1420, '#A5A7A3', '#8A8C88')
    setc(ctx, '#000000', 0.06)
    for k in range(14):                     # block courses
        ctx.rectangle(0, 240 + k * 95, W, 4); ctx.fill()
    setc(ctx, '#7C7E7A'); ctx.rectangle(0, 170, W, 30); ctx.fill()          # roof cap
    # roof gravel floor
    vgrad(ctx, 0, 1600, W, H - 1600, '#8C8C88', '#5E5E5A')
    setc(ctx, '#000000', 0.25); ctx.rectangle(0, 1600, W, 14); ctx.fill()
    # door frame + dark doorway
    fx, fy, fw, fh = 250, 420, 580, 1180
    setc(ctx, '#5B636B'); ctx.rectangle(fx - 26, fy - 26, fw + 52, fh + 26); ctx.fill()
    setc(ctx, '#07080A'); ctx.rectangle(fx, fy, fw, fh); ctx.fill()
    if eyes > 0:
        for (ex, ey, s_) in ((420, 820, 1.0), (640, 760, 0.8), (520, 1040, 1.2), (330, 700, 0.7), (720, 980, 0.9)):
            for dx in (-14, 14):
                glow(ctx, ex + dx * s_, ey, 40 * s_, '#FFFFFF', 0.35 * eyes)
                setc(ctx, '#F4F6F2', eyes); circle(ctx, ex + dx * s_, ey, 6 * s_); ctx.fill()
    # door leaf: hinged on the left, swings toward camera (drawn wider + skewed as it opens)
    o = ease(open_)
    jx, jy = math.sin(t * 70) * 10 * hit, math.cos(t * 55) * 6 * hit
    ctx.save(); ctx.translate(jx, jy)
    if o < 0.02:
        bulge = 18 * hit
        vgrad(ctx, fx, fy, fw, fh, '#7C8790', '#59626A')
        setc(ctx, '#FFFFFF', 0.12 * hit); ellipse(ctx, fx + fw / 2, fy + fh * 0.5, fw * 0.3 + bulge, fh * 0.25 + bulge); ctx.fill()
        setc(ctx, '#C9CED6'); rrect(ctx, fx + fw - 90, fy + 600, 44, 120, 12); ctx.fill()       # pull handle
        setc(ctx, '#4A525A'); ctx.set_line_width(6); ctx.rectangle(fx + 4, fy + 4, fw - 8, fh - 8); ctx.stroke()
    else:
        wx = fx + fw * (1 - o) - 240 * o            # free edge swings past the hinge, toward us
        poly(ctx, [(fx, fy), (wx, fy - 120 * o), (wx, fy + fh + 120 * o), (fx, fy + fh)])
        g = cairo.LinearGradient(fx, 0, wx, 0); g.add_color_stop_rgb(0, 0.42, 0.46, 0.50); g.add_color_stop_rgb(1, 0.30, 0.33, 0.37)
        ctx.set_source(g); ctx.fill_preserve()
        setc(ctx, '#3A4046'); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()
    # red strobe above the door
    on = alarm > 0 and (t * 4) % 1 < 0.5
    setc(ctx, '#D9DDE1'); rrect(ctx, 490, 290, 100, 70, 10); ctx.fill()
    glow(ctx, 540, 320, 520, '#FF2A2A', 0.75 * alarm if on else 0.0)
    setc(ctx, '#FF3B3B' if on else '#6A0E0E'); ellipse(ctx, 540, 325, 34, 26); ctx.fill()

def strobe_close(ctx, t, on=1.0):
    """extreme close on the red roof alarm strobe; on 0..1 (flashing while 1, dead at 0)."""
    vgrad(ctx, 0, -600, W, H + 1200, '#A4A6A2', '#666864')
    setc(ctx, '#000000', 0.07)
    for k in range(10):
        ctx.rectangle(0, 120 + k * 200, W, 6); ctx.fill()
    flash = on > 0.5 and (t * 4) % 1 < 0.5
    cx, cy = W / 2, 820
    setc(ctx, '#000000', 0.25); rrect(ctx, cx - 250 + 20, cy - 120 + 26, 500, 380, 40); ctx.fill()
    setc(ctx, '#D9DDE1'); rrect(ctx, cx - 250, cy - 120, 500, 380, 40); ctx.fill()
    setc(ctx, '#B9BEC3'); rrect(ctx, cx - 210, cy + 150, 420, 70, 20); ctx.fill()
    if flash:
        glow(ctx, cx, cy, 1100, '#FF2A2A', 0.8)
    setc(ctx, '#FF3B3B' if flash else '#5A0C0C'); ctx.arc(cx, cy + 60, 190, math.pi, 2 * math.pi); ctx.close_path(); ctx.fill()
    setc(ctx, '#FFFFFF', 0.35 if flash else 0.08); ellipse(ctx, cx - 70, cy - 40, 50, 28); ctx.fill()
    setc(ctx, '#000000', 0.25)
    for k in range(5):
        ctx.rectangle(cx - 180 + k * 80, cy - 120, 8, 180); ctx.fill()

def door_crack(ctx, t, eye=1.0):
    """extreme close on the hinge-side seam of the closed roof door: a sliver of dark with one white eye in it."""
    vgrad(ctx, 0, 0, W, H, '#6F7880', '#4C545B')                       # door steel (left)
    setc(ctx, '#5B636B'); ctx.rectangle(640, 0, W - 640, H); ctx.fill()  # frame (right)
    setc(ctx, '#A5A7A3'); ctx.rectangle(820, 0, W - 820, H); ctx.fill()  # wall
    setc(ctx, '#000000', 0.08)
    for k in range(20):
        ctx.rectangle(820, k * 95, W - 820, 4); ctx.fill()
    # the seam
    gx = 600; gw = 26 + 4 * math.sin(t * 2)
    setc(ctx, '#030304'); ctx.rectangle(gx, 0, gw, H); ctx.fill()
    if eye > 0:
        ey = 860 + 6 * math.sin(t * 1.3)
        glow(ctx, gx + gw / 2, ey, 120, '#FFFFFF', 0.35 * eye)
        setc(ctx, '#F4F6F2', eye); ellipse(ctx, gx + gw / 2, ey, gw * 0.42, 22); ctx.fill()
    # hinges
    for hy in (300, 1500):
        setc(ctx, '#8E959E'); rrect(ctx, gx - 20, hy, 60, 160, 10); ctx.fill()
        setc(ctx, '#5A6068'); circle(ctx, gx + 10, hy + 80, 10); ctx.fill()

def skylight_roof(ctx, t, open_=0.0, zoom_close=False):
    """the library's lower roof seen from the main roof: a long ridged glass skylight. open_ lifts one pane."""
    vgrad(ctx, 0, 0, W, 900, '#8FA3B5', '#D7DEE3')
    setc(ctx, '#6E7B86')
    for k in range(14):
        x = k * 80; hh = 60 + (k * 37) % 90
        ctx.rectangle(x, 860 - hh, 70, hh + 20); ctx.fill()
    for x0, h in ((180, 340), (860, 260)):           # smoke on the horizon
        for j in range(8):
            yy = 860 - j * h / 8; xx = x0 + 18 * math.sin(j * 0.9 + t * 0.6) + j * 10
            setc(ctx, '#4A4F55', 0.3 - j * 0.03); circle(ctx, xx, yy, 34 + j * 7); ctx.fill()
    # lower library roof
    vgrad(ctx, 0, 880, W, H - 880, '#7E7E7A', '#55554F')
    setc(ctx, '#B9B7AF'); ctx.rectangle(0, 880, W, 18); ctx.fill()
    # skylight: a ridge of glass panes in perspective
    x0, x1, y0, y1 = 260, 820, 1020, 1520
    setc(ctx, '#3F4A55'); poly(ctx, [(x0 - 40, y1 + 30), (x1 + 40, y1 + 30), (x1 + 10, y0 - 20), (x0 - 10, y0 - 20)]); ctx.fill()
    n = 5
    for k in range(n):
        ya = lerp(y0, y1, k / n); yb = lerp(y0, y1, (k + 1) / n)
        xa0 = lerp(x0, x0 - 30, k / n); xa1 = lerp(x1, x1 + 30, k / n)
        xb0 = lerp(x0, x0 - 30, (k + 1) / n); xb1 = lerp(x1, x1 + 30, (k + 1) / n)
        dx = ease(open_) * 470 if k == n - 1 else 0     # the pried pane is pushed aside
        g = cairo.LinearGradient(0, ya, 0, yb)
        g.add_color_stop_rgba(0, 0.70, 0.80, 0.88, 0.9); g.add_color_stop_rgba(1, 0.20, 0.26, 0.32, 0.95)
        if dx > 0:        # the dark library below shows through the opening, a faint shelf top inside
            setc(ctx, '#05070A'); poly(ctx, [(xa0, ya), (xa1, ya), (xb1, yb), (xb0, yb)]); ctx.fill()
            setc(ctx, '#3A2A1E', 0.8); ctx.rectangle(lerp(xa0, xa1, 0.15), lerp(ya, yb, 0.55), (xa1 - xa0) * 0.55, 12); ctx.fill()
            setc(ctx, '#000000', 0.35); poly(ctx, [(xa0 + dx + 14, ya + 18), (xa1 + dx + 14, ya + 18), (xb1 + dx + 14, yb + 18), (xb0 + dx + 14, yb + 18)]); ctx.fill()
        poly(ctx, [(xa0 + dx, ya), (xa1 + dx, ya), (xb1 + dx, yb), (xb0 + dx, yb)])
        ctx.set_source(g); ctx.fill_preserve(); setc(ctx, '#2A323A'); ctx.set_line_width(8); ctx.stroke()
        setc(ctx, '#FFFFFF', 0.18); ctx.set_line_width(6)
        ctx.move_to(lerp(xa0, xa1, 0.2) + dx, ya + 14); ctx.line_to(lerp(xa0, xa1, 0.45) + dx, yb - 14); ctx.stroke()
    # ladder down from the parapet (front)
    setc(ctx, '#C9C7BF')
    for xx in (120, 200):
        ctx.rectangle(xx, 880, 14, 520); ctx.fill()
    for k in range(7):
        ctx.rectangle(120, 920 + k * 70, 94, 10); ctx.fill()

def library_dark(ctx, t, beam=1.0, figure=0.0, eyes=0.0, lean=0.0, convulse=0.0, fall=0.0):
    """inside the dark library: tall shelves receding, a shaft of daylight from the skylight, dust in it.
    Part 12: figure 0..1 = a shape standing in the far aisle between the shelves (just outside the daylight);
    eyes 0..1 = its white eyes open; lean 0..1 = it tilts its head out from behind the last shelf.
    Part 13: convulse 0..1 = it jerks and claws at its head; fall 0..1 = it crumples to the carpet."""
    vgrad(ctx, 0, 0, W, H, '#151A24', '#07090D')
    vgrad(ctx, 0, 1380, W, H - 1380, '#1E1A17', '#0C0A09')     # carpet
    cols = ['#6B2E2E', '#2F4F7A', '#3F6B4A', '#8C6A2E', '#4E3A6B', '#7A7A72']
    for side in (-1, 1):
        for k in range(4):                                      # shelves receding to the centre
            f = k / 4
            xo = lerp(0, 380, f) if side < 0 else lerp(W, W - 380, f)
            w = lerp(260, 70, f); top = lerp(260, 820, f); bot = lerp(1700, 1320, f)
            x = xo if side < 0 else xo - w
            setc(ctx, _mix('#3A2A1E', '#07090D', 0.3 + 0.6 * f)); ctx.rectangle(x, top, w, bot - top); ctx.fill()
            rows = 6
            for r in range(rows):
                yy = lerp(top, bot, (r + 0.15) / rows); hh = (bot - top) / rows * 0.7
                bx = x + w * 0.06
                j = 0
                while bx < x + w * 0.94:
                    bw = w * (0.05 + 0.03 * ((k * 7 + r * 3 + j * 5) % 4))
                    setc(ctx, _mix(cols[(k + r + j) % len(cols)], '#07090D', 0.45 + 0.5 * f))
                    ctx.rectangle(bx, yy + hh * (0.1 * (j % 3)), bw * 0.9, hh * (1 - 0.1 * (j % 3))); ctx.fill()
                    bx += bw; j += 1
                setc(ctx, _mix('#2A1E15', '#07090D', 0.4 + 0.5 * f)); ctx.rectangle(x, yy + hh, w, 10 * (1 - f) + 2); ctx.fill()
    # the daylight shaft from the skylight above
    if beam > 0:
        g = cairo.LinearGradient(0, 0, 0, 1700)
        g.add_color_stop_rgba(0, 0.85, 0.92, 1.0, 0.35 * beam); g.add_color_stop_rgba(1, 0.85, 0.92, 1.0, 0.0)
        poly(ctx, [(430, 0), (650, 0), (760, 1700), (330, 1700)]); ctx.set_source(g); ctx.fill()
        setc(ctx, '#DDE8F5', 0.12 * beam); ellipse(ctx, 545, 1640, 260, 50); ctx.fill()
    if figure > 0:
        cx, fy = 585 - 30 * ease(lean), 1335
        jit = convulse * (1 - fall)
        ctx.save(); ctx.translate(cx + 9 * jit * math.sin(t * 53), fy)
        ctx.rotate(-0.18 * ease(lean) + 0.12 * jit * math.sin(t * 31) + 1.25 * ease(fall))
        ctx.scale(1.0, 1.0 - 0.45 * ease(fall)); ctx.translate(-cx, -fy)
        a = 0.95 * figure
        setc(ctx, '#020305', a)
        rrect(ctx, cx - 46, fy - 330, 92, 330, 30); ctx.fill()                   # body
        ellipse(ctx, cx, fy - 362, 30, 38); ctx.fill()                           # head
        ellipse(ctx, cx - 4, fy - 330, 40, 60); ctx.fill()                       # hair to the shoulders
        if convulse > 0:                                                          # hands clawing at its head
            for sd in (-1, 1):
                cu = ease(min(1.0, convulse * 1.5))
                ctx.save(); ctx.translate(cx + sd * 50, fy - 300)
                ctx.rotate(sd * lerp(0.0, 2.55 + 0.12 * math.sin(t * 37 + sd), cu))
                rrect(ctx, -12, 0, 24, lerp(200, 95, cu), 11); ctx.fill()                  # forearm folded up to the skull
                circle(ctx, 0, lerp(200, 95, cu), 17); ctx.fill(); ctx.restore()
        else:
            rrect(ctx, cx - 62, fy - 300, 22, 200, 10); ctx.fill(); rrect(ctx, cx + 40, fy - 300, 22, 210, 10); ctx.fill()
        if eyes > 0:
            e = ease(clamp(eyes))
            for ex in (-11, 11):
                glow(ctx, cx + ex, fy - 366, 26, '#FFFFFF', 0.55 * e)
                setc(ctx, '#F4F7FA', e); ellipse(ctx, cx + ex, fy - 366, 5.5, 4); ctx.fill()
        ctx.restore()

def library_desk(ctx, t, led=0.0, red=0.0, talk=0.0, ripped=0.0, listen=0.0, phone=0.0):
    """library front desk in the dark, 'QUIET PLEASE' sign, a wall PA speaker above it; led 0..1 = speaker on,
    talk 0..1 = sound rings + grille vibration. Part 6: ripped 0..1 pulls the speaker off the wall (hole + wires),
    listen 0..1 = rings flowing INTO the grille, phone 0..1 = the desk phone's screen/ring light glows."""
    vgrad(ctx, 0, -800, W, H + 800, '#1A202B', '#0A0C11')
    setc(ctx, '#232A36'); ctx.rectangle(0, 1250, W, H - 1250); ctx.fill()
    # wall board + sign
    setc(ctx, '#2C3440'); rrect(ctx, 170, 640, 740, 230, 16); ctx.fill()
    text_c(ctx, 'QUIET PLEASE', 540, 790, 84, '#C9D2DC', True, 0.75)
    # desk
    vgrad(ctx, 60, 1180, 960, 420, '#4A3527', '#2A1E16')
    setc(ctx, '#5E4433'); ctx.rectangle(40, 1150, 1000, 50); ctx.fill()
    setc(ctx, '#1A1F27'); rrect(ctx, 700, 1010, 230, 150, 10); ctx.fill()        # monitor
    setc(ctx, '#0A0C10'); ctx.rectangle(712, 1022, 206, 118); ctx.fill()
    for k in range(5):                                                            # returned-books pile
        setc(ctx, ['#6B2E2E', '#2F4F7A', '#3F6B4A', '#8C6A2E', '#4E3A6B'][k]); ctx.rectangle(180 + k * 6, 1150 - (k + 1) * 34, 230 - k * 12, 30); ctx.fill()
    # desk phone (small, between the books and the monitor)
    setc(ctx, '#15181E'); poly(ctx, [(470, 1150), (640, 1150), (625, 1090), (485, 1090)]); ctx.fill()
    setc(ctx, '#0F1115'); rrect(ctx, 470, 1070, 70, 30, 12); ctx.fill()
    setc(ctx, '#2B3A2E' if phone < 0.5 else '#9FD3A8'); ctx.rectangle(560, 1100, 52, 22); ctx.fill()
    if phone > 0:
        glow(ctx, 586, 1110, 160, '#9FD3A8', 0.35 * phone)
        on = (t * 2.5) % 1 < 0.5
        glow(ctx, 625, 1095, 60, '#FF3B30', 0.7 * phone if on else 0.0)
        setc(ctx, '#FF3B30' if on else '#3A0E0C'); circle(ctx, 625, 1095, 6); ctx.fill()
    # PA speaker (round grille) high on the wall
    cx, cy = 540, 360
    r_ = ease(ripped)
    if r_ > 0:                      # the hole it leaves + wires
        setc(ctx, '#050608'); circle(ctx, cx, cy, 128); ctx.fill()
        setc(ctx, '#3A3F46'); ctx.set_line_width(6); circle(ctx, cx, cy, 128); ctx.stroke()
    sx, sy, rot = cx + 130 * r_, cy + 330 * r_, 0.9 * r_
    if r_ > 0:
        for k, col in enumerate(('#C23A2B', '#E0E0E0', '#2F6FBF')):
            ctx.set_line_width(7); setc(ctx, col)
            ctx.move_to(cx - 20 + k * 20, cy + 10)
            ctx.curve_to(cx - 20 + k * 20, cy + 160 * r_, sx - 30 + k * 18, sy - 200 * r_, sx - 30 + k * 18, sy - 40); ctx.stroke()
    ctx.save(); ctx.translate(sx, sy); ctx.rotate(rot)
    setc(ctx, '#000000', 0.3); circle(ctx, 10, 14, 150); ctx.fill()
    setc(ctx, '#C9CED3'); circle(ctx, 0, 0, 150); ctx.fill()
    setc(ctx, '#9AA1A8'); circle(ctx, 0, 0, 120); ctx.fill()
    setc(ctx, '#3D434B')
    vib = talk * math.sin(t * 90) * 2
    for r in range(4):
        ctx.set_line_width(10); ctx.arc(vib, 0, 25 + r * 26, 0, 2 * math.pi); ctx.stroke()
    glow(ctx, 120, 120, 90, '#FF3B30', 0.6 * led)
    setc(ctx, '#FF3B30' if led > 0.5 else '#3A0E0C'); circle(ctx, 120, 120, 12); ctx.fill()
    ctx.restore()
    if talk > 0:
        for r in range(3):
            ph = (t * 1.6 + r / 3) % 1
            ctx.set_line_width(8 * (1 - ph)); setc(ctx, '#FFD9D4', 0.6 * (1 - ph) * talk)
            ctx.arc(cx, cy, 175 + ph * 160, 0, 2 * math.pi); ctx.stroke()
    if listen > 0:                  # sound being pulled into the grille
        for r in range(3):
            ph = 1 - (t * 0.9 + r / 3) % 1
            ctx.set_line_width(6 * ph + 1); setc(ctx, '#BFD6FF', 0.5 * ph * listen)
            ctx.arc(cx, cy, 165 + ph * 420, 0, 2 * math.pi); ctx.stroke()
    if red > 0:
        setc(ctx, '#FF1E1E', 0.15 * red); ctx.rectangle(0, 0, W, H); ctx.fill()


# ---------------------------------------------------------------- Part 6 additions
def library_board(ctx, t, text='', written=0.0, underline=0.0):
    """dark library wall with a small whiteboard on an easel stand; `text` appears letter by letter (written 0..1)
    in marker handwriting, then an underline (0..1)."""
    vgrad(ctx, 0, 0, W, H, '#161B25', '#090B10')
    vgrad(ctx, 0, 1420, W, H - 1420, '#1E1A17', '#0C0A09')
    # shelves behind, dim
    for x0 in (0, 820):
        setc(ctx, '#1F1812'); ctx.rectangle(x0, 200, 260, 1220); ctx.fill()
        for r in range(7):
            yy = 260 + r * 170
            j = 0; bx = x0 + 12
            while bx < x0 + 248:
                bw = 22 + (r * 7 + j * 5) % 20
                setc(ctx, _mix(['#6B2E2E', '#2F4F7A', '#3F6B4A', '#8C6A2E'][(r + j) % 4], '#090B10', 0.7))
                ctx.rectangle(bx, yy, bw - 4, 120 - (j % 3) * 10); ctx.fill(); bx += bw; j += 1
    # easel legs
    setc(ctx, '#3A3F46'); ctx.set_line_width(16)
    for (a, b) in (((300, 1180), (240, 1560)), ((780, 1180), (840, 1560)), ((540, 1180), (540, 1520))):
        ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
    # board
    bx, by, bw, bh = 200, 560, 680, 640
    setc(ctx, '#000000', 0.35); rrect(ctx, bx + 16, by + 20, bw, bh, 14); ctx.fill()
    setc(ctx, '#8E959E'); rrect(ctx, bx - 14, by - 14, bw + 28, bh + 28, 14); ctx.fill()
    vgrad(ctx, bx, by, bw, bh, '#D9DEE3', '#AEB6BE')
    setc(ctx, '#FFFFFF', 0.25); poly(ctx, [(bx + 60, by), (bx + 200, by), (bx + 40, by + bh), (bx, by + bh), (bx, by + 120)]); ctx.fill()
    setc(ctx, '#5A6068'); ctx.rectangle(bx, by + bh, bw, 18); ctx.fill()        # tray
    # handwriting
    if text and written > 0:
        lines = text.split('\n')
        total = sum(len(l) for l in lines)
        n = int(total * clamp(written))
        ctx.save(); ctx.select_font_face('Patrick Hand'); ctx.set_font_size(96)
        setc(ctx, '#1D3E8C')
        y = by + 170
        last = (bx + 60, y)
        for l in lines:
            k = min(len(l), n); n -= k
            ctx.move_to(bx + 50, y); ctx.show_text(l[:k])
            if k:
                last = (bx + 50 + ctx.text_extents(l[:k]).x_advance, y)
            y += 130
        if underline > 0:
            ctx.set_line_width(12); ctx.move_to(bx + 50, y - 95); ctx.line_to(bx + 50 + (bw - 140) * ease(underline), y - 105); ctx.stroke()
        ctx.restore()
        return last
    return None

def marker_hand(ctx, x, y, s=1.0):
    """a hand holding a blue marker, the tip at (x, y)"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    setc(ctx, '#1D3E8C'); poly(ctx, [(-4, 0), (4, 0), (30, 40), (14, 50)]); ctx.fill()
    setc(ctx, '#EDEDED'); rrect(ctx, 14, 30, 34, 150, 10); ctx.fill()
    ctx.save(); ctx.rotate(-0.5); ctx.restore()
    setc(ctx, '#B9835C'); ellipse(ctx, 50, 130, 70, 55); ctx.fill()
    setc(ctx, '#A0704E'); ellipse(ctx, 30, 105, 26, 18); ctx.fill()
    setc(ctx, '#8FB3D9'); rrect(ctx, 50, 150, 150, 120, 40); ctx.fill()           # rolled sleeve
    ctx.restore()

def pa_console(ctx, t, lit=('LIBRARY',), listen=1.0, hand=0.0):
    """the main office's PA console, close: a row of room buttons, TALK / LISTEN keys, a gooseneck mic.
    lit = room labels whose buttons glow; hand 0..1 = a gray infected hand resting on the console."""
    vgrad(ctx, 0, 0, W, H, '#10141B', '#06070A')
    # desk surface
    vgrad(ctx, 0, 1180, W, H - 1180, '#2E2A26', '#141210')
    # console body (slanted panel)
    setc(ctx, '#000000', 0.4); poly(ctx, [(70, 1560), (1010, 1560), (960, 1000), (120, 1000)]); ctx.fill()
    vgrad(ctx, 100, 980, 880, 560, '#C9CCC6', '#8E918B')
    poly(ctx, [(60, 1540), (1020, 1540), (960, 980), (120, 980)]); ctx.set_source_rgba(0, 0, 0, 0); ctx.fill()
    g = cairo.LinearGradient(0, 980, 0, 1540); g.add_color_stop_rgb(0, 0.79, 0.80, 0.78); g.add_color_stop_rgb(1, 0.52, 0.53, 0.51)
    poly(ctx, [(60, 1540), (1020, 1540), (960, 980), (120, 980)]); ctx.set_source(g); ctx.fill()
    text_c(ctx, 'RIDGEVIEW H.S.  -  PUBLIC ADDRESS', 540, 1030, 28, '#3A3F46', True)
    rooms = ['101', '102', '104', '108', '112', '201', '204', '208', '210', '214', 'GYM', 'CAFE', 'LIBRARY', 'ALL CALL']
    for i, rm in enumerate(rooms):
        col, row = i % 5, i // 5
        x = 190 + col * 175 + row * -12; y = 1080 + row * 115
        on = rm in lit
        if on:
            glow(ctx, x + 60, y + 35, 120, '#FF3B30', 0.45 * (0.7 + 0.3 * math.sin(t * 6)))
        setc(ctx, '#FF4A3D' if on else '#3A3F46'); rrect(ctx, x, y, 120, 70, 12); ctx.fill()
        text_c(ctx, rm, x + 60, y + 46, 26 if len(rm) < 6 else 20, '#FFFFFF' if on else '#B9BEC3', True)
    # TALK / LISTEN keys
    for k, (lab, on) in enumerate((('TALK', False), ('LISTEN', listen > 0.5))):
        x = 330 + k * 260; y = 1420
        if on:
            glow(ctx, x + 100, y + 40, 160, '#3BFF6B', 0.4)
        setc(ctx, '#2FD25A' if on else '#2A2F36'); rrect(ctx, x, y, 200, 80, 14); ctx.fill()
        text_c(ctx, lab, x + 100, y + 54, 34, '#08140C' if on else '#9AA1A8', True)
    # gooseneck mic
    setc(ctx, '#1A1C20'); ctx.set_line_width(26)
    ctx.move_to(880, 1000); ctx.curve_to(900, 760, 760, 640, 620, 640); ctx.stroke()
    setc(ctx, '#2A2D33'); rrect(ctx, 520, 600, 140, 80, 34); ctx.fill()
    setc(ctx, '#0E0F12'); rrect(ctx, 820, 980, 130, 50, 14); ctx.fill()
    if hand > 0:
        ctx.save(); ctx.translate(0, (1 - ease(hand)) * 260)
        skin = '#A7A6A2'
        setc(ctx, '#5C626B'); rrect(ctx, -60, 1330, 360, 200, 70); ctx.fill()          # gray suit sleeve
        setc(ctx, '#E9E6DE'); rrect(ctx, 250, 1340, 40, 170, 14); ctx.fill()           # shirt cuff
        setc(ctx, skin); ellipse(ctx, 360, 1420, 110, 80); ctx.fill()
        for k in range(4):
            fy = 1365 + k * 38
            setc(ctx, skin); rrect(ctx, 400, fy, 120 - k * 10, 34, 17); ctx.fill()
            setc(ctx, '#6E6C68'); rrect(ctx, 490 - k * 10, fy + 5, 22, 24, 8); ctx.fill()
        setc(ctx, '#7D7B77', 0.7); ctx.set_line_width(4)
        for k in range(3):
            ctx.move_to(300 + k * 26, 1380); ctx.line_to(330 + k * 26, 1460); ctx.stroke()
        ctx.restore()

def office_dark(ctx, t):
    """the main office in the dark: blinds, a front counter, the PA console glowing on the back desk."""
    vgrad(ctx, 0, 0, W, H, '#151A22', '#07090C')
    for x0 in (90, 600):                                   # windows with blinds
        setc(ctx, '#20262F'); ctx.rectangle(x0, 260, 390, 560); ctx.fill()
        for k in range(12):
            setc(ctx, '#9FB8D8', 0.10); ctx.rectangle(x0 + 10, 280 + k * 45, 370, 18); ctx.fill()
    setc(ctx, '#2A2F38'); ctx.rectangle(0, 1160, W, 30); ctx.fill()
    vgrad(ctx, 0, 1190, W, H - 1190, '#1B1815', '#0B0A09')
    # filing cabinets
    for x0 in (40, 900):
        setc(ctx, '#2C3138'); ctx.rectangle(x0, 860, 150, 330); ctx.fill()
        for k in range(3):
            setc(ctx, '#3A4048'); ctx.rectangle(x0 + 10, 880 + k * 105, 130, 90); ctx.fill()
            setc(ctx, '#8E959E'); ctx.rectangle(x0 + 55, 915 + k * 105, 40, 10); ctx.fill()
    # school crest/clock on the wall
    setc(ctx, '#E9E9E4', 0.6); circle(ctx, 540, 170, 50); ctx.fill()
    setc(ctx, '#222', 0.8); ctx.set_line_width(5); ctx.move_to(540, 170); ctx.line_to(540, 135); ctx.stroke()
    ctx.move_to(540, 170); ctx.line_to(568, 182); ctx.stroke()

def desk_phone(ctx, t, lines=('', ''), ring=0.0, speaker=0.0, talk=0.0, hand=0.0):
    """office IP desk phone, close: LCD with two text lines, red ring light (ring 0..1 blinks), SPEAKER key
    (speaker 0..1 lit green), talk 0..1 = sound rings from the speaker grille; hand 0..1 = a hand hovering over it."""
    vgrad(ctx, 0, 0, W, H, '#0B0E13', '#040506')
    vgrad(ctx, 0, 1500, W, H - 1500, '#3A2A1E', '#1E150F')            # desk wood
    # body
    setc(ctx, '#000000', 0.45); poly(ctx, [(90, 1640), (1010, 1640), (930, 640), (150, 640)]); ctx.fill()
    g = cairo.LinearGradient(0, 600, 0, 1600); g.add_color_stop_rgb(0, 0.16, 0.17, 0.19); g.add_color_stop_rgb(1, 0.08, 0.085, 0.095)
    poly(ctx, [(70, 1600), (1010, 1600), (930, 600), (150, 600)]); ctx.set_source(g); ctx.fill()
    # handset (left)
    setc(ctx, '#121418'); rrect(ctx, 110, 640, 190, 900, 80); ctx.fill()
    setc(ctx, '#1C1F25'); rrect(ctx, 130, 660, 150, 860, 70); ctx.fill()
    setc(ctx, '#0A0B0D')
    for k in range(4):
        circle(ctx, 205, 720 + k * 30, 7); ctx.fill(); circle(ctx, 205, 1460 - k * 30, 7); ctx.fill()
    # LCD
    lit = 1.0 if (lines[0] or lines[1]) else 0.0
    setc(ctx, '#0F1A12'); rrect(ctx, 360, 690, 520, 250, 16); ctx.fill()
    if lit:
        glow(ctx, 620, 815, 420, '#9FD3A8', 0.25)
        vgrad(ctx, 375, 705, 490, 220, '#B9E4C0', '#8FC79A')
        lcd_text(ctx, lines[0], 620, 790, 54 if len(lines[0]) < 15 else 44, '#0E2414')
        lcd_text(ctx, lines[1], 620, 880, 46 if len(lines[1]) < 17 else 38, '#0E2414')
    # keypad
    for r in range(4):
        for c in range(3):
            x = 420 + c * 135; y = 1010 + r * 105
            setc(ctx, '#2A2E35'); rrect(ctx, x, y, 110, 80, 16); ctx.fill()
            lab = '123456789*0#'[r * 3 + c]
            text_c(ctx, lab, x + 55, y + 56, 40, '#C9CED6', True)
    # SPEAKER key + grille
    on = speaker > 0.5
    if on:
        glow(ctx, 470, 1500, 160, '#3BFF6B', 0.45)
    setc(ctx, '#2FD25A' if on else '#2A2E35'); rrect(ctx, 380, 1460, 190, 76, 16); ctx.fill()
    text_c(ctx, 'SPEAKER', 475, 1511, 30, '#08140C' if on else '#9AA1A8', True)
    setc(ctx, '#050607')
    for k in range(5):
        for j in range(3):
            circle(ctx, 700 + k * 38, 1470 + j * 32, 8); ctx.fill()
    if talk > 0:
        for r in range(3):
            ph = (t * 1.6 + r / 3) % 1
            ctx.set_line_width(8 * (1 - ph)); setc(ctx, '#D8FFE0', 0.55 * (1 - ph) * talk)
            ctx.arc(780, 1500, 120 + ph * 300, math.pi * 1.05, math.pi * 1.95); ctx.stroke()
    # ring light (top right corner)
    blink = ring > 0 and (t * 2.5) % 1 < 0.5
    glow(ctx, 860, 640, 260, '#FF3B30', 0.75 * ring if blink else 0.0)
    setc(ctx, '#FF3B30' if blink else '#3A0E0C'); rrect(ctx, 810, 615, 100, 34, 14); ctx.fill()
    if hand > 0:
        ctx.save(); ctx.translate(0, (1 - ease(hand)) * -500)
        setc(ctx, '#8FB3D9'); rrect(ctx, 560, -40, 260, 520, 90); ctx.fill()          # Reyes's rolled sleeve
        setc(ctx, '#B9835C'); rrect(ctx, 580, 360, 220, 220, 90); ctx.fill()           # back of hand
        for k in range(4):
            setc(ctx, '#B9835C'); rrect(ctx, 590 + k * 52, 500, 44, 150 - abs(k - 1.5) * 18, 22); ctx.fill()
        setc(ctx, '#A0704E'); rrect(ctx, 540, 420, 70, 150, 34); ctx.fill()           # thumb
        ctx.restore()


# ---------------------------------------------------------------- Part 7 additions
def front_doors_chained(ctx, t, rattle=0.0, figures=0.0):
    """the school's main entrance from inside: two glass double doors with push bars, daylight outside.
    Seen THROUGH the glass: a heavy chain wrapped around the outside pull handles + padlock (locked from outside).
    rattle 0..1 shakes the chain; figures 0..1 = blurred silhouettes standing outside."""
    vgrad(ctx, 0, 0, W, H, '#1A1F27', '#0B0D11')
    vgrad(ctx, 0, 1500, W, H - 1500, '#2A2622', '#121010')                 # lobby floor
    setc(ctx, '#0E1014'); ctx.rectangle(0, 1490, W, 14); ctx.fill()
    setc(ctx, '#3A3F46'); ctx.rectangle(80, 240, 920, 1260); ctx.fill()      # door frame
    for x0 in (110, 555):
        vgrad(ctx, x0, 270, 415, 1220, '#E6EEF5', '#9FB4C6')              # daylight through glass
        setc(ctx, '#C9D6C0', 0.5); ctx.rectangle(x0, 1050, 415, 440); ctx.fill()
        setc(ctx, '#8E9AA4', 0.7); ctx.rectangle(x0, 980, 415, 70); ctx.fill()
        if figures > 0:
            for k, fx in enumerate((x0 + 110, x0 + 300)):
                setc(ctx, '#2A2F36', 0.55 * figures)
                ellipse(ctx, fx, 760 + k * 30, 42, 52); ctx.fill()
                rrect(ctx, fx - 70, 810 + k * 30, 140, 380, 50); ctx.fill()
    # outside pull handles + chain + padlock (behind the glass)
    for hx in (470, 610):
        setc(ctx, '#7E868F'); rrect(ctx, hx - 14, 700, 28, 360, 12); ctx.fill()
    sh = rattle * 6 * math.sin(t * 34)
    for row in range(3):
        y0 = 800 + row * 70 + sh
        for k in range(9):
            x = 420 + k * 30
            y = y0 + 10 * math.sin(k * 0.8 + row)
            ctx.save(); ctx.translate(x, y); ctx.rotate(0.5 if k % 2 else -0.4)
            setc(ctx, '#1A1C20'); ctx.set_line_width(13); ellipse(ctx, 0, 0, 22, 12); ctx.stroke()
            setc(ctx, '#6E747C'); ctx.set_line_width(7); ellipse(ctx, 0, 0, 22, 12); ctx.stroke()
            ctx.restore()
    for k in range(6):
        y = 1010 + k * 34 + sh
        ctx.save(); ctx.translate(560 + 4 * math.sin(t * 2 + k), y); ctx.rotate(1.57 if k % 2 else 0)
        setc(ctx, '#6E747C'); ctx.set_line_width(7); ellipse(ctx, 0, 0, 18, 10); ctx.stroke()
        ctx.restore()
    px, py = 560 + 4 * math.sin(t * 2 + 6), 1240 + sh
    setc(ctx, '#80868D'); ctx.set_line_width(16); ctx.arc(px, py - 30, 40, math.pi, 2 * math.pi); ctx.stroke()
    setc(ctx, '#A88A40'); rrect(ctx, px - 62, py - 34, 124, 110, 16); ctx.fill()
    setc(ctx, '#6E5420'); circle(ctx, px, py + 14, 13); ctx.fill(); ctx.rectangle(px - 5, py + 14, 10, 30); ctx.fill()
    for x0 in (110, 555):                                                 # glass tint + reflection over it all
        setc(ctx, '#BFD6EA', 0.16); ctx.rectangle(x0, 270, 415, 1220); ctx.fill()
        g = cairo.LinearGradient(x0, 270, x0 + 415, 1490)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.14); g.add_color_stop_rgba(0.45, 1, 1, 1, 0.0); g.add_color_stop_rgba(0.55, 1, 1, 1, 0.09)
        ctx.rectangle(x0, 270, 415, 1220); ctx.set_source(g); ctx.fill()
        setc(ctx, '#2C3138'); ctx.set_line_width(18); ctx.rectangle(x0, 270, 415, 1220); ctx.stroke()
    setc(ctx, '#2C3138'); ctx.rectangle(525, 240, 30, 1260); ctx.fill()     # centre mullion
    setc(ctx, '#0E1014'); rrect(ctx, 430, 130, 220, 90, 10); ctx.fill()     # EXIT sign
    glow(ctx, 540, 175, 160, '#FF3B30', 0.35)
    text_c(ctx, 'EXIT', 540, 200, 64, '#FF4A3D', True)
    for x0 in (130, 575):                                                 # inside push bars (in front of the glass)
        setc(ctx, '#000000', 0.3); rrect(ctx, x0 + 8, 1335, 375, 46, 20); ctx.fill()
        setc(ctx, '#B9C0C8'); rrect(ctx, x0, 1320, 375, 46, 20); ctx.fill()
        setc(ctx, '#7E868F'); rrect(ctx, x0 + 10, 1332, 355, 12, 6); ctx.fill()
    g = cairo.LinearGradient(0, 1300, 0, H); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.6)
    ctx.rectangle(0, 1300, W, H - 1300); ctx.set_source(g); ctx.fill()

def keys_close(ctx, t, grab=0.0, freeze=0.0):
    """close on the library desk top: Reyes's staff key ring on a lanyard; grab 0..1 = his hand comes down and
    closes on it (keys lift slightly); freeze = how still everything is (no jingle)."""
    vgrad(ctx, 0, 0, W, H, '#2C2019', '#140E0A')                         # desk wood fills frame
    for k in range(9):                                                    # wood grain
        setc(ctx, '#3A2A1E', 0.5); ctx.set_line_width(4)
        y = 200 + k * 200
        ctx.move_to(0, y); ctx.curve_to(300, y + 30, 700, y - 40, W, y + 10); ctx.stroke()
    glow(ctx, 900, 300, 600, '#9FD3A8', 0.12)                             # phone glow from off-screen
    g_ = ease(grab)
    lift = -60 * g_
    jit = (1 - freeze) * 3 * math.sin(t * 40) * g_
    kx, ky = 520 + jit, 1080 + lift
    # lanyard
    setc(ctx, '#1F4E8C'); ctx.set_line_width(26)
    ctx.move_to(kx - 20, ky - 40); ctx.curve_to(kx - 200, ky - 300, kx - 520, ky - 200, -40, ky - 420); ctx.stroke()
    ctx.save(); ctx.translate(kx - 330, ky - 300); ctx.rotate(-0.35)
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(18)
    setc(ctx, '#FFFFFF', 0.85); ctx.move_to(-60, 6); ctx.show_text('RIDGEVIEW STAFF'); ctx.restore()
    # ring
    setc(ctx, '#B9BEC4'); ctx.set_line_width(10); circle(ctx, kx, ky, 54); ctx.stroke()
    # keys fanned from the ring
    for k, (ang, ln, col) in enumerate(((0.3, 240, '#D8C27A'), (0.85, 210, '#C9CED6'), (1.4, 260, '#C9CED6'), (2.0, 190, '#D8C27A'))):
        a = ang + 0.03 * math.sin(t * 9 + k) * (1 - freeze)
        ctx.save(); ctx.translate(kx + 54 * math.cos(a), ky + 54 * math.sin(a)); ctx.rotate(a)
        setc(ctx, '#000000', 0.35); rrect(ctx, 8, 10, ln, 46, 12); ctx.fill()
        setc(ctx, col); circle(ctx, 30, 0, 34); ctx.fill()
        setc(ctx, '#2C2019'); circle(ctx, 22, 0, 9); ctx.fill()
        setc(ctx, col); ctx.rectangle(50, -14, ln - 50, 28); ctx.fill()
        for j in range(4):                                                # teeth
            ctx.rectangle(ln - 120 + j * 26, 12, 14, 14 + (j * 7) % 12); ctx.fill()
        ctx.restore()
    # Reyes's hand coming in from the top
    if grab > 0:
        ctx.save(); ctx.translate(0, (1 - g_) * -900)
        setc(ctx, '#8FB3D9'); rrect(ctx, 380, -200, 300, 760, 110); ctx.fill()          # rolled sleeve
        setc(ctx, '#7397BD'); rrect(ctx, 380, 470, 300, 70, 30); ctx.fill()             # cuff fold
        setc(ctx, '#B9835C'); rrect(ctx, 400, 520, 270, 300, 110); ctx.fill()           # back of hand
        for k in range(4):                                                              # fingers curling over the ring
            setc(ctx, '#B9835C'); rrect(ctx, 405 + k * 66, 760, 56, 210 - abs(k - 1.5) * 22, 28); ctx.fill()
            setc(ctx, '#A0704E'); ctx.set_line_width(4); ctx.move_to(415 + k * 66, 880); ctx.line_to(455 + k * 66, 880); ctx.stroke()
        setc(ctx, '#A0704E'); rrect(ctx, 650, 640, 90, 230, 44); ctx.fill()            # thumb
        ctx.restore()

def kitchen_doors(ctx, t, eyes=0.0, swing=0.0, light=1.0):
    """the cafeteria kitchen in the dark: two stainless swinging doors with round porthole windows,
    'KITCHEN - STAFF ONLY'. swing = tiny sway as if just pushed; eyes 0..1 = white eyes behind the left porthole."""
    vgrad(ctx, 0, 0, W, H, '#12161C', '#06070A')
    vgrad(ctx, 0, 1460, W, H - 1460, '#1C1E20', '#0A0B0C')                # tiled floor
    setc(ctx, '#2A2D30', 0.6); ctx.set_line_width(3)
    for k in range(12):
        x = -400 + k * 180
        ctx.move_to(540 + (x - 540) * 0.3, 1460); ctx.line_to(x, H); ctx.stroke()
    for k in range(5):
        y = 1460 + (k + 1) ** 1.6 * 28
        ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()
    # wall tiles
    setc(ctx, '#1A1F26'); ctx.rectangle(0, 300, W, 1160); ctx.fill()
    setc(ctx, '#232A33', 0.7); ctx.set_line_width(2)
    for k in range(20):
        ctx.move_to(0, 300 + k * 60); ctx.line_to(W, 300 + k * 60); ctx.stroke()
    # sign
    setc(ctx, '#C9CED3', 0.85); rrect(ctx, 290, 330, 500, 110, 12); ctx.fill()
    text_c(ctx, 'KITCHEN', 540, 390, 52, '#1A1F26', True)
    text_c(ctx, 'STAFF ONLY', 540, 428, 26, '#B3261E', True)
    # doors
    sw = swing * 0.04 * math.sin(t * 3.2)
    for side in (-1, 1):
        x0 = 170 if side < 0 else 550
        ctx.save(); ctx.translate(540, 0); ctx.scale(1 - abs(sw) * (1 if side < 0 else 0.6), 1); ctx.translate(-540, 0)
        g = cairo.LinearGradient(x0, 0, x0 + 360, 0)
        g.add_color_stop_rgb(0, 0.42, 0.45, 0.48); g.add_color_stop_rgb(0.5, 0.62, 0.65, 0.68); g.add_color_stop_rgb(1, 0.36, 0.39, 0.42)
        ctx.rectangle(x0, 480, 360, 990); ctx.set_source(g); ctx.fill()
        setc(ctx, '#2A2E33'); ctx.set_line_width(8); ctx.rectangle(x0, 480, 360, 990); ctx.stroke()
        setc(ctx, '#7E858C'); ctx.rectangle(x0 + 20, 1260, 320, 190); ctx.fill()          # kick plate
        setc(ctx, '#5A6067', 0.6)
        for k in range(6):
            ctx.rectangle(x0 + 20, 1270 + k * 30, 320, 3); ctx.fill()
        # porthole
        cx, cy = x0 + 180, 720
        setc(ctx, '#2A2E33'); circle(ctx, cx, cy, 104); ctx.fill()
        setc(ctx, '#05070A'); circle(ctx, cx, cy, 86); ctx.fill()
        setc(ctx, '#3A4A58', 0.25 * light); circle(ctx, cx + 10, cy + 10, 70); ctx.fill()
        if side < 0 and eyes > 0:
            a = ease(eyes)
            glow(ctx, cx, cy - 6, 120, '#E9F2FF', 0.25 * a)
            setc(ctx, '#2A2B2E', 0.9 * a); ellipse(ctx, cx, cy + 20, 70, 86); ctx.fill()   # gray face in the dark
            for ex in (-26, 26):
                setc(ctx, '#F4F7FA', a); ellipse(ctx, cx + ex, cy - 6, 15, 10); ctx.fill()
        setc(ctx, '#FFFFFF', 0.10); ctx.arc(cx, cy, 70, math.pi * 1.1, math.pi * 1.6); ctx.set_line_width(10); ctx.stroke()
        ctx.restore()
    # thin line of cold light under the doors
    glow(ctx, 540, 1470, 380, '#BFD6FF', 0.18 * light)
    setc(ctx, '#BFD6FF', 0.35 * light); ctx.rectangle(180, 1464, 720, 6); ctx.fill()

def flashback(ctx, t, amt=1.0, label='THIS MORNING  8:51 AM'):
    """sepia/desaturated memory look + grain + a timestamp tag at the top."""
    if amt <= 0:
        return
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_HSL_SATURATION); setc(ctx, '#808080', 0.8 * amt); ctx.rectangle(0, 0, W, H); ctx.fill()
    ctx.set_operator(cairo.OPERATOR_SOFT_LIGHT); setc(ctx, '#C89A5A', 0.55 * amt); ctx.rectangle(0, 0, W, H); ctx.fill()
    ctx.restore()
    import random as _r
    rng = _r.Random(int(t * 24))
    for _ in range(140):
        setc(ctx, '#FFFFFF' if rng.random() < 0.5 else '#000000', 0.08 * amt)
        ctx.rectangle(rng.uniform(0, W), rng.uniform(0, H), 3, 3); ctx.fill()
    for _ in range(2):
        x = rng.uniform(0, W); setc(ctx, '#FFFFFF', 0.05 * amt); ctx.rectangle(x, 0, 2, H); ctx.fill()
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.7)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.1, 0.06, 0.02, 0.7 * amt)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    if label:
        ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(40)
        ext = ctx.text_extents(label)
        setc(ctx, '#000000', 0.55 * amt); rrect(ctx, W / 2 - ext.x_advance / 2 - 30, 150, ext.x_advance + 60, 72, 14); ctx.fill()
        setc(ctx, '#F1E3C8', amt); ctx.move_to(W / 2 - ext.x_advance / 2, 200); ctx.show_text(label)


# ---------------------------------------------------------------- Part 8 additions
def library_doors(ctx, t, silhouette=1.0, twitch=0.0, lean=0.0, eyes=0.0, talk=0.0, feet=1.0, phone=0.0, crouch=0.0,
                  crowd=0.0, rattle=0.0):
    """the library's double doors from inside, in the dark. Each door has a tall narrow window onto the hallway
    (cold emergency light). silhouette 0..1 = a woman's shape (shoulder-length hair) standing in the left window;
    twitch 0..1 = sudden small head jerks; lean 0..1 = she moves right up to the glass; eyes 0..1 = white eyes;
    talk 0..1 = sound rings leaking through the gap under the doors; feet 0..1 = two shadows in that light strip.
    phone 0..1 (Part 9) = a ringing phone in the silhouette's hand: its screen glows at hip height in the window,
    flickering with the ring, and its light pulses under the doors.
    crouch 0..1 (Part 10) = she sinks down out of the window; her fingers' shadow (and the phone's light) reach into
    the strip of light under the doors.
    Part 12: crowd 0..1 = many heads packed behind both windows, white eyes, jostling; rattle 0..1 = the doors
    shudder against the lock (leaves jump, handles shake, the gap between them flickers)."""
    rj = rattle * (6 * math.sin(t * 47) + 4 * math.sin(t * 71)) if rattle > 0 else 0.0
    vgrad(ctx, 0, 0, W, H, '#121722', '#07090D')
    vgrad(ctx, 0, 1500, W, H - 1500, '#1E1A17', '#0B0A09')               # carpet
    # wall paneling
    setc(ctx, '#161C27'); ctx.rectangle(0, 300, W, 1200); ctx.fill()
    # light spill from under the doors onto the carpet
    g = cairo.LinearGradient(0, 1500, 0, 1900)
    g.add_color_stop_rgba(0, 0.70, 0.82, 0.90, 0.30); g.add_color_stop_rgba(1, 0.70, 0.82, 0.90, 0.0)
    poly(ctx, [(160, 1500), (920, 1500), (1080, 1900), (0, 1900)]); ctx.set_source(g); ctx.fill()
    # frame + doors
    setc(ctx, '#20170F'); ctx.rectangle(130, 360, 820, 1145); ctx.fill()
    ctx.save(); ctx.translate(rj * 0.6, abs(rj) * 0.3)
    for x0 in (160, 545):
        vgrad(ctx, x0, 390, 375, 1105, '#3B2B1F', '#2A1E15')
        setc(ctx, '#2A1E15'); ctx.set_line_width(8); ctx.rectangle(x0 + 30, 1130, 315, 330); ctx.stroke()
    setc(ctx, '#140E09'); ctx.rectangle(535, 390, 10, 1110); ctx.fill()
    if rattle > 0 and abs(rj) > 5:                                       # light flickers through the gap
        setc(ctx, '#CFE6F0', 0.35 * rattle); ctx.rectangle(537, 390, 6, 1110); ctx.fill()
    ctx.restore()
    # windows onto the hallway
    wins = ((265, 560, 165, 520), (650, 560, 165, 520))
    for (wx, wy, ww, wh) in wins:
        vgrad(ctx, wx, wy, ww, wh, '#6F8E9B', '#2C3E48')
        glow(ctx, wx + ww / 2, wy + 60, 200, '#CFE6F0', 0.25)
    setc(ctx, '#FF3B30', 0.10); ctx.rectangle(650, 560, 165, 520); ctx.fill()      # an EXIT sign's glow in the right one
    # the silhouette, clipped to the left window
    if silhouette > 0:
        wx, wy, ww, wh = wins[0]
        ctx.save(); ctx.rectangle(wx, wy, ww, wh); ctx.clip()
        sc = 1.0 + 0.55 * ease(lean)
        jerk = 0.0
        if twitch > 0:
            ph = (t * 1.7) % 1
            jerk = twitch * (0.32 if ph < 0.06 else (-0.18 if 0.5 < ph < 0.54 else 0.0))
        cx, cy = wx + ww / 2 + 4, wy + 210 + 40 * ease(lean) + 620 * ease(crouch)
        a = 0.93 * silhouette
        ctx.translate(cx, cy); ctx.scale(sc, sc)
        setc(ctx, '#0B1014', a)
        rrect(ctx, -95, 95, 190, 500, 70); ctx.fill()                              # shoulders/body
        ctx.save(); ctx.rotate(jerk)
        ellipse(ctx, 0, 30, 70, 120); ctx.fill()                                   # hair, falling to the shoulders
        ellipse(ctx, 0, -10, 52, 64); ctx.fill()                                   # head
        if eyes > 0:
            e = ease(eyes)
            for ex in (-19, 19):
                glow(ctx, ex, -12, 34, '#FFFFFF', 0.45 * e)
                setc(ctx, '#F4F7FA', e); ellipse(ctx, ex, -12, 9, 6); ctx.fill()
        ctx.restore()
        if phone > 0:                                                              # a lit phone in her hand
            ring = 0.75 + 0.25 * math.sin(t * 9)
            glow(ctx, 48, 230, 170, '#BFD6FF', 0.55 * phone * ring)
            setc(ctx, '#0B1014', a); rrect(ctx, 22, 230, 52, 80, 16); ctx.fill()     # the hand around it
            setc(ctx, '#E4EEFF', phone * ring); rrect(ctx, 30, 180, 36, 64, 6); ctx.fill()
            setc(ctx, '#34C759', phone * ring); circle(ctx, 48, 228, 7); ctx.fill()
            for r in range(3):
                ph_ = (t * 1.5 + r / 3) % 1
                ctx.set_line_width(5 * (1 - ph_)); setc(ctx, '#DDEBFF', 0.6 * (1 - ph_) * phone)
                circle(ctx, 48, 212, 50 + ph_ * 130); ctx.stroke()
        ctx.restore()
    if crowd > 0:                                                                  # heads packed behind the glass
        import random as _r
        rng = _r.Random(21)
        for wi, (wx, wy, ww, wh) in enumerate(wins):
            ctx.save(); ctx.rectangle(wx + rj * 0.6, wy, ww, wh); ctx.clip()
            figs = [(rng.uniform(-60, 60), rng.uniform(-40, 220), rng.uniform(0.6, 1.25)) for _ in range(5)]
            figs.sort(key=lambda f: f[2])
            for k, (fx, fy, fs) in enumerate(figs):
                bob = 10 * math.sin(t * (2.3 + k * 0.7) + k * 2 + wi) * crowd
                cx, cy = wx + ww / 2 + fx + rj * 0.6, wy + 150 + fy + bob
                a = crowd * (0.75 + 0.2 * (fs - 0.6) / 0.65)
                setc(ctx, _mix('#0B1014', '#2C3E48', 0.5 - 0.4 * (fs - 0.6) / 0.65), a)
                rrect(ctx, cx - 95 * fs, cy + 70 * fs, 190 * fs, 500 * fs, 70 * fs); ctx.fill()
                ellipse(ctx, cx, cy - 10 * fs, 52 * fs, 64 * fs); ctx.fill()
                e = crowd * (0.5 + 0.5 * (fs - 0.6) / 0.65)
                for ex in (-19, 19):
                    glow(ctx, cx + ex * fs, cy - 12 * fs, 34 * fs, '#FFFFFF', 0.4 * e)
                    setc(ctx, '#F4F7FA', e); ellipse(ctx, cx + ex * fs, cy - 12 * fs, 9 * fs, 6 * fs); ctx.fill()
            ctx.restore()
    for (wx, wy, ww, wh) in wins:                                                  # wired glass + reflection
        setc(ctx, '#FFFFFF', 0.05); ctx.set_line_width(2)
        for k in range(1, 9):
            ctx.move_to(wx, wy + k * wh / 9); ctx.line_to(wx + ww, wy + k * wh / 9); ctx.stroke()
        for k in range(1, 3):
            ctx.move_to(wx + k * ww / 3, wy); ctx.line_to(wx + k * ww / 3, wy + wh); ctx.stroke()
        g = cairo.LinearGradient(wx, wy, wx + ww, wy + wh)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.10); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.0); g.add_color_stop_rgba(0.6, 1, 1, 1, 0.06)
        ctx.rectangle(wx, wy, ww, wh); ctx.set_source(g); ctx.fill()
        setc(ctx, '#140E09'); ctx.set_line_width(14); ctx.rectangle(wx, wy, ww, wh); ctx.stroke()
    # pull handles
    for hx in (490, 590):
        hx = hx + rj * (1.2 if hx < 540 else -1.0)
        setc(ctx, '#000000', 0.35); rrect(ctx, hx - 8, 930, 26, 300, 12); ctx.fill()
        setc(ctx, '#A9AFB6'); rrect(ctx, hx - 13, 920, 26, 300, 12); ctx.fill()
    # the gap under the doors: a strip of hallway light, two feet shadows in it
    gy = 1497
    glow(ctx, 540, gy + 6, 420, '#CFE6F0', 0.22)
    vgrad(ctx, 160, gy, 760, 12, '#E2EEF4', '#9FB4C0'); ctx.rectangle(160, gy, 760, 12); ctx.fill()
    if phone > 0:
        glow(ctx, 350, gy + 10, 380 + 200 * crouch, '#BFD6FF', (0.35 + 0.35 * crouch) * phone * (0.6 + 0.4 * math.sin(t * 9)))
    if crouch > 0.5:                                                           # fingers in the light strip
        k = ease(prog(crouch, 0.5, 1.0))
        setc(ctx, '#05070A', 0.95 * k)
        for i, fx in enumerate((420, 446, 472, 496)):
            rrect(ctx, fx - 9, gy - 2, 18, 8 + 6 * k + (i % 2) * 3, 6); ctx.fill()
    if feet > 0:
        setc(ctx, '#05070A', 0.95 * feet)
        for fx in ((305, 395) if crowd <= 0 else (200, 265, 340, 420, 520, 600, 690, 770, 850)):
            fx = fx + (8 * math.sin(t * 3 + fx) * crowd)
            rrect(ctx, fx - 32, gy - 1, 64, 14, 4); ctx.fill()
    if talk > 0:
        for r in range(3):
            ph = (t * 1.4 + r / 3) % 1
            ctx.set_line_width(7 * (1 - ph)); setc(ctx, '#DDEBF5', 0.55 * (1 - ph) * talk)
            ctx.save(); ctx.translate(350, gy + 6); ctx.scale(1.0, 0.45)
            ctx.arc(0, 0, 80 + ph * 420, math.pi, 2 * math.pi); ctx.stroke(); ctx.new_path(); ctx.restore()
    # EXIT sign over the doors (the library side)
    setc(ctx, '#0E1014'); rrect(ctx, 450, 230, 180, 76, 10); ctx.fill()
    glow(ctx, 540, 268, 140, '#FF3B30', 0.3)
    text_c(ctx, 'EXIT', 540, 290, 54, '#FF4A3D', True)

def _handset(ctx, cx, cy, s, rot, col='#FFFFFF'):
    """a phone-handset glyph (drawn, not an emoji)."""
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(s, s)
    setc(ctx, col); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.arc(0, 12, 34, math.pi * 1.12, math.pi * 1.88); ctx.stroke(); ctx.new_path()
    for sx in (-1, 1):
        rrect(ctx, sx * 32 - 14, -2, 28, 26, 9); ctx.fill()
    ctx.restore()

def phone_incoming(ctx, t, name='Mom', sub='mobile', thumb=0.0, ring=1.0, shake=0.0, side='accept', press=0.0):
    """iOS-style incoming call screen: caller name, a pulsing avatar, Decline / Accept buttons.
    thumb 0..1 = the thumb moves in and hovers just above Accept (side='decline': over Decline, from the left);
    press 0..1 = that button is pressed (darkens, the thumb sinks onto it)."""
    px, py, pw, ph = phone_frame(ctx, t, shake)
    g = cairo.LinearGradient(0, py, 0, py + ph)
    g.add_color_stop_rgb(0, 0.23, 0.25, 0.32); g.add_color_stop_rgb(1, 0.06, 0.07, 0.10)
    rrect(ctx, px, py, pw, ph, 78); ctx.set_source(g); ctx.fill()
    text_c(ctx, '10:34', px + 110, py + 70, 30, '#FFFFFF', True, 0.9)
    text_c(ctx, name, px + pw / 2, py + 330, 96, '#FFFFFF', False)
    text_c(ctx, sub, px + pw / 2, py + 400, 40, '#C7C7CC', False, 0.85)
    ax, ay = px + pw / 2, py + 720
    if ring > 0:
        for r in range(2):
            ph_ = (t * 0.9 + r / 2) % 1
            setc(ctx, '#FFFFFF', 0.25 * (1 - ph_) * ring); ctx.set_line_width(5)
            circle(ctx, ax, ay, 130 + ph_ * 140); ctx.stroke()
    setc(ctx, '#8E8E93'); circle(ctx, ax, ay, 130); ctx.fill()
    text_c(ctx, name[0].upper(), ax, ay + 38, 110, '#FFFFFF', True)
    by = py + ph - 330
    for bx, col, lab, rot in ((px + 190, '#FF3B30', 'Decline', math.pi * 0.75), (px + pw - 190, '#34C759', 'Accept', 0.0)):
        if lab == 'Accept' and ring > 0:
            glow(ctx, bx, by, 170, '#34C759', 0.25 + 0.15 * math.sin(t * 6))
        setc(ctx, col); circle(ctx, bx, by, 95); ctx.fill()
        if press > 0 and lab.lower() == side:
            setc(ctx, '#000000', 0.35 * press); circle(ctx, bx, by, 95); ctx.fill()
        _handset(ctx, bx, by, 1.15, rot)
        text_c(ctx, lab, bx, by + 160, 36, '#FFFFFF', False, 0.9)
    if thumb > 0:
        th = ease(thumb)
        tx0 = px + pw - 150 if side == 'accept' else px + 230
        tx, ty = tx0 + 6 * math.sin(t * 2.3), lerp(py + ph + 420, by + 170 - 110 * press, th) + 4 * math.sin(t * 3.1)
        setc(ctx, '#000000', 0.3 * th); ellipse(ctx, tx - 20, ty - 60, 70, 40); ctx.fill()     # its shadow on the glass
        setc(ctx, '#B57D55'); rrect(ctx, tx - 75, ty - 40, 150, 520, 75); ctx.fill()
        setc(ctx, '#E6C3A8', 0.8); rrect(ctx, tx - 45, ty - 26, 90, 80, 34); ctx.fill()        # thumbnail
    hands(ctx, px, py, pw, ph)

def school_street(ctx, t, lights=1.0, glow_face=1.0):
    """outside the school: overcast daylight, police barricade with a cruiser (red/blue light bar), and in front a
    silver sedan, driver's window showing a woman's silhouette lit by her phone."""
    vgrad(ctx, 0, 0, W, H, '#8C98A3', '#C4CBD0')
    # school in the distance
    setc(ctx, '#6E7378'); ctx.rectangle(0, 640, W, 360); ctx.fill()
    setc(ctx, '#5A5F64')
    for k in range(9):
        ctx.rectangle(40 + k * 118, 700, 70, 90); ctx.fill(); ctx.rectangle(40 + k * 118, 840, 70, 90); ctx.fill()
    text_c(ctx, 'RIDGEVIEW HIGH SCHOOL', 540, 680, 34, '#E6E6E0', True, 0.8)
    vgrad(ctx, 0, 1000, W, H - 1000, '#55595D', '#3A3D40')                    # road
    setc(ctx, '#E8E6DA', 0.6)
    for k in range(6):
        ctx.rectangle(k * 220 - 40, 1230, 130, 12); ctx.fill()
    # police cruiser + barricade
    setc(ctx, '#1E2228'); rrect(ctx, 600, 930, 420, 150, 30); ctx.fill()
    setc(ctx, '#E9ECEF'); rrect(ctx, 640, 880, 300, 90, 26); ctx.fill()
    setc(ctx, '#2A3440'); rrect(ctx, 670, 895, 240, 60, 14); ctx.fill()
    for wx in (680, 950):
        setc(ctx, '#0E1014'); circle(ctx, wx, 1080, 42); ctx.fill()
    on = (t * 3) % 1 < 0.5
    setc(ctx, '#FF2A2A' if on else '#5A1010'); rrect(ctx, 720, 860, 70, 24, 8); ctx.fill()
    setc(ctx, '#2A6BFF' if not on else '#0F2A66'); rrect(ctx, 790, 860, 70, 24, 8); ctx.fill()
    glow(ctx, 755 if on else 825, 870, 380, '#FF2A2A' if on else '#2A6BFF', 0.45 * lights)
    for bx in (120, 380):                                                     # sawhorse barricades
        setc(ctx, '#2A2A2A'); ctx.set_line_width(10)
        ctx.move_to(bx + 10, 1120); ctx.line_to(bx + 40, 1010); ctx.stroke(); ctx.move_to(bx + 200, 1120); ctx.line_to(bx + 170, 1010); ctx.stroke()
        setc(ctx, '#F2F2F2'); ctx.rectangle(bx, 990, 210, 40); ctx.fill()
        setc(ctx, '#E85D24')
        for k in range(4):
            poly(ctx, [(bx + k * 55, 990), (bx + k * 55 + 28, 990), (bx + k * 55 + 8, 1030), (bx + k * 55 - 20, 1030)]); ctx.fill()
    # the silver sedan, close, from the side
    setc(ctx, '#000000', 0.35); ellipse(ctx, 540, 1700, 560, 60); ctx.fill()
    vgrad(ctx, -40, 1350, 1160, 330, '#C9CED3', '#8E959C'); rrect(ctx, -40, 1350, 1160, 330, 60); ctx.fill()
    vgrad(ctx, 120, 1110, 800, 280, '#B9BFC5', '#9AA1A8')
    poly(ctx, [(120, 1380), (260, 1130), (820, 1130), (960, 1380)]); ctx.fill()
    # windows
    setc(ctx, '#1A222B'); poly(ctx, [(190, 1370), (290, 1160), (520, 1160), (520, 1370)]); ctx.fill()
    setc(ctx, '#1A222B'); poly(ctx, [(545, 1370), (545, 1160), (800, 1160), (890, 1370)]); ctx.fill()
    # driver silhouette lit by a phone
    setc(ctx, '#0B0E12'); ellipse(ctx, 400, 1255, 62, 80); ctx.fill(); ellipse(ctx, 400, 1225, 54, 60); ctx.fill()
    rrect(ctx, 320, 1300, 170, 80, 30); ctx.fill()
    if glow_face > 0:
        glow(ctx, 430, 1290, 110, '#BFD6FF', 0.5 * glow_face)
        setc(ctx, '#DDEBFF', 0.9 * glow_face); rrect(ctx, 438, 1290, 26, 44, 6); ctx.fill()
    setc(ctx, '#FFFFFF', 0.10); poly(ctx, [(300, 1160), (360, 1160), (250, 1370), (190, 1370)]); ctx.fill()
    for wx in (230, 850):
        setc(ctx, '#0E1014'); circle(ctx, wx, 1680, 110); ctx.fill()
        setc(ctx, '#8E959C'); circle(ctx, wx, 1680, 55); ctx.fill()
    setc(ctx, '#6E757C'); rrect(ctx, 600, 1420, 70, 16, 6); ctx.fill()        # door handle

def phone_lock(ctx, t, time_str='10:33', date_str='Monday, November 30', notes=(), wake=1.0):
    """iOS-style lock screen: big clock, then notification banners dropping in.
    notes = [(appear_time, app_title, when, text)]; wake 0..1 fades the screen on from black."""
    px, py, pw, ph = phone_frame(ctx, t)
    g = cairo.LinearGradient(0, py, 0, py + ph)
    g.add_color_stop_rgb(0, 0.12, 0.16, 0.26); g.add_color_stop_rgb(1, 0.04, 0.05, 0.08)
    rrect(ctx, px, py, pw, ph, 78); ctx.set_source(g); ctx.fill()
    text_c(ctx, date_str, px + pw / 2, py + 230, 38, '#FFFFFF', False, 0.85)
    text_c(ctx, time_str, px + pw / 2, py + 420, 190, '#FFFFFF', True, 0.95)
    y = py + 560
    for (ap, title, when, text) in notes:
        if t < ap:
            break
        a = ease_out(prog(t, ap, ap + 0.25))
        ctx.save(); ctx.translate(0, (1 - a) * -60)
        ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(46)
        words, lines, cur = text.split(), [], ''
        for w_ in words:
            tst = (cur + ' ' + w_).strip()
            if ctx.text_extents(tst).x_advance <= pw - 150 or not cur:
                cur = tst
            else:
                lines.append(cur); cur = w_
        lines.append(cur)
        bh = 130 + 62 * len(lines)
        setc(ctx, '#3A3F4C', 0.92 * a); rrect(ctx, px + 30, y, pw - 60, bh, 40); ctx.fill()
        setc(ctx, '#34C759', a); rrect(ctx, px + 60, y + 30, 54, 54, 14); ctx.fill()        # Messages app tile
        setc(ctx, '#FFFFFF', a); ellipse(ctx, px + 87, y + 55, 18, 14); ctx.fill()
        poly(ctx, [(px + 76, y + 62), (px + 72, y + 76), (px + 88, y + 66)]); ctx.fill()
        ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(36)
        setc(ctx, '#FFFFFF', a); ctx.move_to(px + 135, y + 70); ctx.show_text(title)
        ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(30)
        ext = ctx.text_extents(when); setc(ctx, '#C7C7CC', a); ctx.move_to(px + pw - 70 - ext.x_advance, y + 70); ctx.show_text(when)
        ctx.set_font_size(46); setc(ctx, '#FFFFFF', a)
        for i, ln in enumerate(lines):
            ctx.move_to(px + 60, y + 150 + i * 62); ctx.show_text(ln)
        ctx.restore()
        y += bh + 24
    if wake < 1:
        setc(ctx, '#000000', 1 - wake); rrect(ctx, px, py, pw, ph, 78); ctx.fill()
    hands(ctx, px, py, pw, ph)


# ---------------------------------------------------------------- Part 9 additions
def phone_thread(ctx, t, contact, items, typing_text='', typed=0.0, scroll=0.0, highlight=(), shake=0.0, clock='10:34', keyboard=0.0):
    """iMessage thread with timestamps and receipts.
    items = list of tuples:
      ('stamp', text)                       centered grey timestamp row
      ('msg', text, mine, appear[, dots])   bubble; dots=True -> 0.9 s of typing dots before it appears
      ('receipt', text, appear)             small grey line under the last outgoing bubble (Delivered / Read 10:34)
    typing_text/typed 0..1 = text being typed in the input bar (cursor blinks); scroll = px the thread is pulled down
    (positive = scrolled up to older messages); highlight = indices of 'msg' items to box in red;
    keyboard 0..1 = the on-screen keyboard slides up and the input bar rides on top of it."""
    px, py, pw, ph = phone_frame(ctx, t, shake)
    setc(ctx, '#000000'); rrect(ctx, px, py, pw, ph, 78); ctx.fill()
    kb_h = 600 * ease(keyboard)
    ctx.save(); rrect(ctx, px, py + 270, pw, ph - 270 - 150 - kb_h, 0); ctx.clip()
    y = py + 330 + scroll
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    for idx, it in enumerate(items):
        kind = it[0]
        if kind == 'stamp':
            text_c(ctx, it[1], px + pw / 2, y + 30, 28, '#8E8E93', False); y += 70; continue
        if kind == 'receipt':
            if t >= it[2]:
                ctx.save(); ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
                ctx.set_font_size(28); ext = ctx.text_extents(it[1]); setc(ctx, '#8E8E93', ease_out(prog(t, it[2], it[2] + 0.2)))
                ctx.move_to(px + pw - 60 - ext.x_advance, y - 10); ctx.show_text(it[1]); ctx.restore()
                y += 34
            continue
        _, text, mine, ap = it[:4]
        dots = it[4] if len(it) > 4 else False
        if dots and ap - 1.4 <= t < ap:
            setc(ctx, '#2C2C2E'); rrect(ctx, px + 50, y, 200, 110, 55); ctx.fill()
            for k in range(3):
                b = 0.35 + 0.65 * abs(math.sin(t * 5 + k * 0.7))
                setc(ctx, '#8E8E93', b); circle(ctx, px + 100 + k * 50, y + 55, 13); ctx.fill()
            break
        if t < ap:
            break
        a = ease_out(prog(t, ap, ap + 0.2))
        ctx.set_font_size(48)
        max_tw = pw - 220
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
        bw, bh = tw + 76, 46 + 60 * len(lines)
        bx = px + pw - 50 - bw if mine else px + 50
        setc(ctx, '#0A84FF' if mine else '#2C2C2E', a); rrect(ctx, bx, y, bw, bh, 50); ctx.fill()
        setc(ctx, '#FFFFFF', a)
        for li, ln in enumerate(lines):
            ctx.move_to(bx + 38, y + 72 + li * 60); ctx.show_text(ln)
        if idx in highlight:
            hl = 0.7 + 0.3 * math.sin(t * 8)
            setc(ctx, '#FF3B30', hl); ctx.set_line_width(7); rrect(ctx, bx - 14, y - 14, bw + 28, bh + 28, 60); ctx.stroke()
        y += bh + 30
    ctx.restore()
    # header (drawn over the scrolled thread)
    setc(ctx, '#121214'); ctx.rectangle(px + 20, py + 60, pw - 40, 210); ctx.fill()
    text_c(ctx, clock, px + 110, py + 70, 30, '#FFFFFF', True, 0.9)
    setc(ctx, '#6E6E73'); circle(ctx, px + pw / 2, py + 150, 46); ctx.fill()
    if contact[0].isalpha():
        text_c(ctx, contact[0].upper(), px + pw / 2, py + 165, 40, '#FFFFFF', True)
    else:                                                    # unknown number: generic person glyph
        setc(ctx, '#FFFFFF', 0.9); circle(ctx, px + pw / 2, py + 140, 13); ctx.fill()
        ctx.save(); ctx.translate(px + pw / 2, py + 176); ctx.scale(1.0, 0.6); circle(ctx, 0, 0, 24); ctx.restore(); ctx.fill()
    text_c(ctx, contact, px + pw / 2, py + 240, 30, '#FFFFFF', False)
    setc(ctx, '#0A84FF'); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(px + 75, py + 130); ctx.line_to(px + 52, py + 153); ctx.line_to(px + 75, py + 176); ctx.stroke()
    # keyboard
    if kb_h > 0:
        ky = py + ph - kb_h
        ctx.save(); rrect(ctx, px, py, pw, ph, 78); ctx.clip()
        setc(ctx, '#1C1C1E'); ctx.rectangle(px, ky, pw, 700); ctx.fill()
        ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        kw, kh, gap = (pw - 40) / 10, 96, 12
        for r, row in enumerate(('qwertyuiop', 'asdfghjkl', 'zxcvbnm')):
            x0 = px + 20 + (10 - len(row)) * kw / 2
            for k, ch in enumerate(row):
                kx, ky_ = x0 + k * kw + gap / 2, ky + 30 + r * (kh + 22)
                setc(ctx, '#4A4A4D'); rrect(ctx, kx, ky_, kw - gap, kh, 12); ctx.fill()
                text_c(ctx, ch, kx + (kw - gap) / 2, ky_ + 64, 40, '#FFFFFF', False)
        sy = ky + 30 + 3 * (kh + 22)
        setc(ctx, '#2E2E30'); rrect(ctx, px + 26, sy, 150, kh, 12); ctx.fill()
        setc(ctx, '#4A4A4D'); rrect(ctx, px + 190, sy, pw - 400, kh, 12); ctx.fill()
        text_c(ctx, 'space', px + 190 + (pw - 400) / 2, sy + 62, 34, '#FFFFFF', False)
        setc(ctx, '#2E2E30'); rrect(ctx, px + pw - 196, sy, 170, kh, 12); ctx.fill()
        text_c(ctx, 'return', px + pw - 111, sy + 62, 34, '#FFFFFF', False)
        ctx.restore()
    # input bar
    iy = py + ph - 140 - kb_h
    setc(ctx, '#121214'); ctx.rectangle(px + 20, iy - 10, pw - 40, 130); ctx.fill()
    setc(ctx, '#3A3A3C'); ctx.set_line_width(3); rrect(ctx, px + 50, iy + 10, pw - 100, 80, 40); ctx.stroke()
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(36)
    shown = typing_text[:int(len(typing_text) * clamp(typed))]
    if shown:
        while ctx.text_extents(shown).x_advance > pw - 220:
            shown = shown[1:]
        setc(ctx, '#FFFFFF'); ctx.move_to(px + 85, iy + 63); ctx.show_text(shown)
        cx_ = px + 88 + ctx.text_extents(shown).x_advance
    else:
        setc(ctx, '#6E6E73'); ctx.move_to(px + 85, iy + 63); ctx.show_text('iMessage'); cx_ = px + 85
    if typing_text and (t * 2) % 1 < 0.55:
        setc(ctx, '#0A84FF'); ctx.rectangle(cx_, iy + 30, 4, 44); ctx.fill()
    hands(ctx, px, py, pw, ph)

def phone_outgoing(ctx, t, name='Mom', status='calling...', shake=0.0):
    """iOS-style outgoing call screen: name, 'calling...', round buttons, red end button."""
    px, py, pw, ph = phone_frame(ctx, t, shake)
    g = cairo.LinearGradient(0, py, 0, py + ph)
    g.add_color_stop_rgb(0, 0.20, 0.22, 0.28); g.add_color_stop_rgb(1, 0.05, 0.06, 0.09)
    rrect(ctx, px, py, pw, ph, 78); ctx.set_source(g); ctx.fill()
    text_c(ctx, '10:35', px + 110, py + 70, 30, '#FFFFFF', True, 0.9)
    text_c(ctx, name, px + pw / 2, py + 330, 96, '#FFFFFF', False)
    dots = int(t * 2) % 4
    text_c(ctx, status.rstrip('.') + '.' * dots, px + pw / 2, py + 400, 40, '#C7C7CC', False, 0.85)
    for row in range(2):
        for col in range(3):
            bx, by = px + 170 + col * 220, py + 720 + row * 240
            setc(ctx, '#FFFFFF', 0.14); circle(ctx, bx, by, 82); ctx.fill()
            setc(ctx, '#FFFFFF', 0.55); circle(ctx, bx, by, 14); ctx.fill()
    ex, ey = px + pw / 2, py + ph - 260
    setc(ctx, '#FF3B30'); circle(ctx, ex, ey, 95); ctx.fill()
    _handset(ctx, ex, ey, 1.15, math.pi * 0.75)
    hands(ctx, px, py, pw, ph)


# ---------------------------------------------------------------- Part 10 additions
def _heart(ctx, x, y, s, col, a=1.0):
    """a small drawn heart (no emoji glyphs)."""
    setc(ctx, col, a)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(0, 6); ctx.curve_to(-14, -4, -10, -16, 0, -8); ctx.curve_to(10, -16, 14, -4, 0, 6)
    ctx.close_path(); ctx.fill(); ctx.restore()

def _missed_screen(ctx, x, y, w, h, s=1.0, hl=0.0, time_str='10:35'):
    """a phone's lock screen (drawn in a w x h box at x,y): clock + 'Missed Call / Sweetie' banner.
    hl 0..1 = red highlight box around 'Sweetie'."""
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgb(0, 0.30, 0.22, 0.32); g.add_color_stop_rgb(1, 0.08, 0.07, 0.12)
    rrect(ctx, x, y, w, h, 36 * s); ctx.set_source(g); ctx.fill()
    text_c(ctx, time_str, x + w / 2, y + h * 0.22, 92 * s, '#FFFFFF', True, 0.95)
    bx, by, bw, bh = x + 18 * s, y + h * 0.33, w - 36 * s, 120 * s
    setc(ctx, '#3A3F4C', 0.95); rrect(ctx, bx, by, bw, bh, 26 * s); ctx.fill()
    setc(ctx, '#34C759'); rrect(ctx, bx + 16 * s, by + 18 * s, 34 * s, 34 * s, 9 * s); ctx.fill()
    _handset(ctx, bx + 33 * s, by + 37 * s, 0.32 * s, 0.0)
    ctx.save(); ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(24 * s); setc(ctx, '#FFFFFF'); ctx.move_to(bx + 62 * s, by + 44 * s); ctx.show_text('Missed Call')
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(18 * s); setc(ctx, '#C7C7CC'); ext = ctx.text_extents('now')
    ctx.move_to(bx + bw - 16 * s - ext.x_advance, by + 42 * s); ctx.show_text('now')
    ctx.set_font_size(30 * s); ext = ctx.text_extents('Sweetie')
    tx, ty = bx + 18 * s, by + 92 * s
    if hl > 0:
        setc(ctx, '#FF3B30', 0.35 * hl); rrect(ctx, tx - 8 * s, ty - 30 * s, ext.x_advance + 54 * s, 42 * s, 10 * s); ctx.fill()
        setc(ctx, '#FF3B30', hl); ctx.set_line_width(4 * s); rrect(ctx, tx - 8 * s, ty - 30 * s, ext.x_advance + 54 * s, 42 * s, 10 * s); ctx.stroke()
    setc(ctx, '#FFFFFF'); ctx.move_to(tx, ty); ctx.show_text('Sweetie')
    ctx.restore()
    _heart(ctx, tx + ext.x_advance + 22 * s, ty - 10 * s, 1.0 * s, '#FF375F')

def glass_phone(ctx, t, press=1.0, hl=0.0, eyes=0.6, fog=0.0):
    """close on the library door's narrow window: a grey hand presses a lit phone flat against the wired glass.
    The screen shows 'Missed Call — Sweetie'. Behind it, out of focus, her shape and two white eyes.
    press 0..1 = the phone comes up to the glass; hl = red box around 'Sweetie'; fog = breath fog on the glass."""
    vgrad(ctx, 0, 0, W, H, '#5E7B88', '#22323B')                               # hallway light behind
    glow(ctx, W / 2, 200, 700, '#CFE6F0', 0.25)
    setc(ctx, '#0B1014', 0.92)                                                  # her shape, very close behind
    ellipse(ctx, 560, 640, 330, 400); ctx.fill()
    rrect(ctx, 120, 900, 880, 1300, 260); ctx.fill()
    if eyes > 0:
        for ex in (470, 650):
            glow(ctx, ex, 560, 120, '#FFFFFF', 0.35 * eyes)
            setc(ctx, '#F4F7FA', 0.85 * eyes); ellipse(ctx, ex, 560, 30, 18); ctx.fill()
    pz = ease(press)
    ctx.save()
    ctx.translate(540, lerp(1500, 1040, pz)); ctx.rotate(lerp(0.25, -0.04, pz)); s = lerp(0.85, 1.0, pz)
    ctx.scale(s, s)
    setc(ctx, '#7E7D79'); rrect(ctx, 60, 60, 260, 520, 110); ctx.fill()                  # her hand, behind the phone
    setc(ctx, '#6E6D69'); rrect(ctx, 150, 420, 200, 300, 90); ctx.fill()                  # wrist
    setc(ctx, '#000000', 0.35 * pz); rrect(ctx, -205, -390, 430, 800, 56); ctx.fill()    # contact shadow on the glass
    setc(ctx, '#0D0F14'); rrect(ctx, -200, -400, 400, 800, 54); ctx.fill()
    ring = 0.9 + 0.1 * math.sin(t * 7)
    glow(ctx, 0, 0, 520, '#BFD6FF', 0.25 * ring)
    _missed_screen(ctx, -184, -384, 368, 768, 1.0, hl)
    # fingertips curling over the right edge, thumb over the left edge; pale where they press the glass
    for k in range(4):
        fy = 20 + k * 92
        setc(ctx, '#8C8B87'); rrect(ctx, 168, fy, 90, 70, 32); ctx.fill()
        setc(ctx, '#5E5D5A'); rrect(ctx, 176, fy + 8, 14, 54, 6); ctx.fill()             # nail, dirty
        setc(ctx, '#B8B6B0', 0.55 * pz); ellipse(ctx, 214, fy + 35, 26, 22); ctx.fill()
    setc(ctx, '#8C8B87'); rrect(ctx, -262, 150, 96, 150, 44); ctx.fill()                # thumb
    setc(ctx, '#5E5D5A'); rrect(ctx, -186, 166, 14, 60, 6); ctx.fill()
    setc(ctx, '#B8B6B0', 0.55 * pz); ellipse(ctx, -212, 210, 26, 34); ctx.fill()
    ctx.restore()
    if fog > 0:
        g = cairo.RadialGradient(560, 520, 20, 560, 520, 300)
        g.add_color_stop_rgba(0, 0.9, 0.95, 1, 0.22 * fog); g.add_color_stop_rgba(1, 0.9, 0.95, 1, 0)
        ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    setc(ctx, '#FFFFFF', 0.07); ctx.set_line_width(4)                           # wire mesh in the glass
    for k in range(-2, 16):
        ctx.move_to(0, k * 150); ctx.line_to(W, k * 150); ctx.stroke()
    for k in range(1, 4):
        ctx.move_to(k * 270, 0); ctx.line_to(k * 270, H); ctx.stroke()
    g = cairo.LinearGradient(0, 0, W, H)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.10); g.add_color_stop_rgba(0.45, 1, 1, 1, 0.0); g.add_color_stop_rgba(0.55, 1, 1, 1, 0.07); g.add_color_stop_rgba(0.7, 1, 1, 1, 0)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    setc(ctx, '#140E09'); ctx.rectangle(0, 0, 60, H); ctx.fill(); ctx.rectangle(W - 60, 0, 60, H); ctx.fill()   # window frame

def _flat_phone(ctx, x, y, rot, s, squash=0.4, lit=1.0):
    """a phone lying face-up on the floor, seen from low down (squash) or above (squash=1)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(1, squash); ctx.rotate(rot); ctx.scale(s, s)
    setc(ctx, '#000000', 0.45); rrect(ctx, -112, -222, 240, 470, 40); ctx.fill()
    setc(ctx, '#0D0F14'); rrect(ctx, -120, -235, 240, 470, 40); ctx.fill()
    if lit > 0:
        glow(ctx, 0, 0, 300, '#BFD6FF', 0.3 * lit)
        _missed_screen(ctx, -110, -225, 220, 450, 0.6)
    ctx.restore()

def door_gap_phone(ctx, t, slide=0.0, fingers=1.0):
    """floor-level, inside the library: the bottom of the doors and the bright gap under them. Grey fingertips push a
    lit phone through; slide 0..1 = it skids across the carpet toward camera, spinning."""
    vgrad(ctx, 0, 0, W, 1150, '#2E2218', '#1E160F')                            # door faces
    setc(ctx, '#140E09'); ctx.rectangle(535, 0, 12, 1150); ctx.fill()
    setc(ctx, '#3A2C1F'); ctx.set_line_width(10)
    ctx.rectangle(60, 200, 420, 820); ctx.stroke(); ctx.rectangle(600, 200, 420, 820); ctx.stroke()
    setc(ctx, '#2A2F36'); ctx.rectangle(0, 1110, W, 40); ctx.fill()           # kick plates
    gy = 1150
    vgrad(ctx, 0, gy, W, 46, '#E2EEF4', '#9FB4C0')
    glow(ctx, W / 2, gy + 20, 650, '#CFE6F0', 0.2)
    vgrad(ctx, 0, gy + 46, W, H - gy - 46, '#2A2420', '#0D0B0A')               # carpet
    g = cairo.LinearGradient(0, gy + 46, 0, gy + 600)
    g.add_color_stop_rgba(0, 0.72, 0.82, 0.9, 0.3); g.add_color_stop_rgba(1, 0.72, 0.82, 0.9, 0)
    ctx.rectangle(0, gy + 46, W, 560); ctx.set_source(g); ctx.fill()
    setc(ctx, '#000000', 0.25)
    for i in range(1, 8):
        yy = gy + 46 + (i / 8) ** 1.7 * (H - gy - 46); ctx.rectangle(0, yy, W, 3); ctx.fill()
    if fingers > 0:                                                            # fingertips in the gap
        setc(ctx, '#8C8B87', fingers)
        for i, fx in enumerate((440, 490, 540, 588)):
            rrect(ctx, fx - 20, gy + 6, 40, 34 + (i % 2) * 6, 16); ctx.fill()
        setc(ctx, '#B8B6B0', 0.7 * fingers)
        for fx in (440, 490, 540, 588):
            ellipse(ctx, fx, gy + 32, 11, 6); ctx.fill()
    e = ease_out(slide)
    y = lerp(gy + 30, 1720, e); sc = lerp(0.28, 1.25, e); rot = lerp(0.0, 4.6, e)
    ctx.save(); ctx.rectangle(0, gy + 4, W, H); ctx.clip()
    glow(ctx, 540, y, 260 * sc + 80, '#BFD6FF', 0.35)
    _flat_phone(ctx, 540 + 60 * math.sin(e * 3), y, rot, sc, squash=0.38)
    ctx.restore()
    if 0.05 < slide < 0.85:                                                    # motion streaks
        setc(ctx, '#FFFFFF', 0.1)
        for k in range(5):
            ctx.rectangle(400 + k * 70, y - 260 * sc, 5, 180 * sc); ctx.fill()

def _carpet(ctx, seed=4):
    vgrad(ctx, 0, 0, W, H, '#262A33', '#14161B')
    import random
    r = random.Random(seed)
    for _ in range(700):
        setc(ctx, r.choice(('#2F3440', '#1C1F26', '#353A47')), 0.6)
        ctx.rectangle(r.uniform(0, W), r.uniform(0, H), r.uniform(4, 10), r.uniform(2, 5)); ctx.fill()

def floor_phone(ctx, t, spin=1.0, sleeve=0.0, lift=0.0):
    """top-down on the library carpet: the phone spins in from the doors and stops between your sneakers.
    sleeve 0..1 = Maya's yellow cardigan sleeve (pulled over her hand) reaches in from the left; lift 0..1 = picks it up."""
    _carpet(ctx)
    g = cairo.LinearGradient(0, 0, 0, 900)                                     # door light from the top
    g.add_color_stop_rgba(0, 0.72, 0.82, 0.9, 0.22); g.add_color_stop_rgba(1, 0.72, 0.82, 0.9, 0)
    ctx.rectangle(0, 0, W, 900); ctx.set_source(g); ctx.fill()
    # your legs + sneakers at the bottom of frame
    for sx, tilt in ((330, 0.12), (750, -0.12)):
        ctx.save(); ctx.translate(sx, 1600); ctx.rotate(tilt)
        setc(ctx, '#000000', 0.35); ellipse(ctx, 14, 30, 125, 215); ctx.fill()
        setc(ctx, '#9A9A9A'); ellipse(ctx, 0, 0, 108, 205); ctx.fill()                    # sole edge
        setc(ctx, '#E4E4E4'); ellipse(ctx, 0, 6, 94, 190); ctx.fill()                     # upper
        setc(ctx, '#F4F4F4'); ellipse(ctx, 0, -120, 70, 62); ctx.fill()                   # toe cap
        setc(ctx, '#B03030'); ctx.set_line_width(10); ctx.arc(0, -120, 70, math.pi * 0.15, math.pi * 0.85); ctx.stroke(); ctx.new_path()
        setc(ctx, '#CFCFCF'); rrect(ctx, -40, -70, 80, 150, 24); ctx.fill()               # tongue
        setc(ctx, '#3A3A3A'); ctx.set_line_width(7)
        for k in range(4):                                                                 # criss-cross laces
            yy = -55 + k * 34
            ctx.move_to(-42, yy); ctx.line_to(42, yy + 26); ctx.stroke()
            ctx.move_to(42, yy); ctx.line_to(-42, yy + 26); ctx.stroke()
        ctx.restore()
        setc(ctx, '#2C3345'); rrect(ctx, sx - 100, 1720, 200, 400, 70); ctx.fill()        # jeans over the heel
        setc(ctx, '#232937'); ctx.rectangle(sx - 100, 1720, 200, 18); ctx.fill()          # hem
    e = ease_out(spin)
    x = lerp(560, 540, e); y = lerp(-300, 1060, e); rot = lerp(9.0, 0.12, e)
    lz = ease(lift); s = 1.0 + 0.3 * lz
    ox, oy = -40 * lz, -60 * lz
    setc(ctx, '#000000', 0.4); ctx.save(); ctx.translate(x + 20 + 40 * lz, y + 30 + 60 * lz); ctx.rotate(rot)
    rrect(ctx, -125, -240, 250, 480, 40); ctx.fill(); ctx.restore()
    glow(ctx, x, y, 420, '#BFD6FF', 0.3)
    _flat_phone(ctx, x + ox, y + oy, rot, s, squash=1.0)
    if 0.0 < spin < 0.9:
        for k in range(1, 4):
            ctx.save(); ctx.translate(x, y - k * 60); ctx.rotate(rot + k * 0.4)
            setc(ctx, '#BFD6FF', 0.08); rrect(ctx, -120, -235, 240, 470, 40); ctx.fill(); ctx.restore()
    if sleeve > 0:
        sz = ease(sleeve)
        hx, hy = lerp(-260, x - 70 + ox, sz), lerp(820, y + 60 + oy, sz)
        ctx.save(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        setc(ctx, '#C2952E'); ctx.set_line_width(170); ctx.move_to(-300, 700); ctx.line_to(hx, hy); ctx.stroke()
        setc(ctx, '#E3B23C'); ctx.set_line_width(150); ctx.move_to(-300, 690); ctx.line_to(hx, hy - 8); ctx.stroke()
        ctx.restore()
        setc(ctx, '#D7A834'); circle(ctx, hx + 10, hy, 92); ctx.fill()                   # bunched cuff over the hand
        setc(ctx, '#B5892A'); ctx.set_line_width(6)
        for k in range(4):
            ctx.arc(hx + 10, hy, 40 + k * 14, -0.9, 0.9); ctx.stroke(); ctx.new_path()

def gym_entrance(ctx, t, walk=0.0, officer_eyes=0.0, people=True, mom_walk=None, mom_up=0.0, mom_dx=0.0,
                 officer_up=0.0, dark_phone=0.0, officer_arm=1.5):
    """outside the gym side doors, grey daylight: a police officer holds one door open onto pitch black; a line of
    parents walks toward it. The last one (shoulder-length hair, tan coat) is Mom. walk = seconds of walking.
    Part 11: mom_walk = Mom's own (frozen) walk value; mom_up 0..1 = she stops and tilts her head up to the windows;
    mom_dx = px she steps out of the line (negative = away from the door); officer_up 0..1 = the officer's head turns
    up toward the windows; dark_phone 0..1 = a phone screen glows deep in the black doorway, lighting grey fingers
    and a pair of white eyes above it. officer_arm = his front arm's angle (1.5 = reaching out, 0.3 = at his side)."""
    vgrad(ctx, 0, 0, W, 420, '#7F8B96', '#AEB7BE')
    vgrad(ctx, 0, 380, W, 1180, '#7A4A3A', '#5E3A2E')                          # brick wall
    setc(ctx, '#4A2E24', 0.6)
    for k in range(40):
        yy = 400 + k * 30; ctx.rectangle(0, yy, W, 3); ctx.fill()
        off = 0 if k % 2 else 45
        for j in range(13):
            ctx.rectangle(off + j * 90, yy, 3, 30); ctx.fill()
    setc(ctx, '#2C2F35'); ctx.rectangle(0, 470, W, 120); ctx.fill()
    text_c(ctx, 'GYMNASIUM', 540, 560, 84, '#E8E4D8', True, 0.9)
    # doors: left one closed, right one held open onto black
    setc(ctx, '#3A3F46'); ctx.rectangle(560, 860, 440, 700); ctx.fill()
    vgrad(ctx, 580, 880, 200, 680, '#8A929B', '#646C75')
    setc(ctx, '#2A2F36'); ctx.rectangle(620, 960, 120, 160); ctx.fill()
    setc(ctx, '#010203'); ctx.rectangle(785, 880, 200, 680); ctx.fill()
    glow(ctx, 880, 1300, 200, '#5A0000', 0.18)
    poly(ctx, [(985, 880), (1060, 850), (1060, 1600), (985, 1560)]); vgrad(ctx, 985, 850, 75, 750, '#8A929B', '#5A6169')
    poly(ctx, [(985, 880), (1060, 850), (1060, 1600), (985, 1560)]); ctx.fill()
    vgrad(ctx, 0, 1560, W, H - 1560, '#6E7276', '#4A4D51')                     # concrete walk
    setc(ctx, '#3E4144', 0.6)
    for k in range(5):
        ctx.rectangle(0, 1620 + k * 70, W, 3); ctx.fill()
    # police lights from off-frame left
    on = (t * 3) % 1 < 0.5
    glow(ctx, -60, 1100, 700, '#FF2A2A' if on else '#2A6BFF', 0.28)
    if not people:
        return
    parents = [
        dict(skin='#E2B48E', hair='#5A3A22', hairstyle='short', jacket='#3E5C76', jacket_dark='#324B60', pants='#2A2F3D', shoes='#222', pack=None, hood=False),
        dict(skin='#8D5A3B', hair='#151010', hairstyle='short', jacket='#6B6F78', jacket_dark='#555963', pants='#22252C', shoes='#222', pack=None, hood=False),
        dict(skin='#F1C9A5', hair='#C79A4B', hairstyle='long', jacket='#7A4B8C', jacket_dark='#5F3A6E', pants='#30303A', shoes='#333', pack=None, hood=False),
        dict(skin='#C9946C', hair='#9A9A9A', hairstyle='short', jacket='#4B5D3A', jacket_dark='#3C4B2E', pants='#2B2B33', shoes='#222', pack=None, hood=False, beard=True),
        LOOKS['mom'],
    ]
    if dark_phone > 0:
        a = dark_phone * (0.85 + 0.15 * math.sin(t * 7))
        glow(ctx, 835, 1250, 150, '#9FC4FF', 0.45 * a)
        setc(ctx, '#CFE2FF', a); rrect(ctx, 815, 1215, 36, 64, 6); ctx.fill()
        setc(ctx, '#7E7C78', 0.8 * a)
        for k in range(3):
            rrect(ctx, 806 + k * 16, 1268, 13, 34, 6); ctx.fill()
        glow(ctx, 832, 1050, 70, '#FFFFFF', 0.35 * a)
        setc(ctx, '#F4F6F2', a); ellipse(ctx, 818, 1052, 8, 9); ctx.fill(); ellipse(ctx, 848, 1052, 8, 9); ctx.fill()
    for i, lk in enumerate(parents):
        is_mom = i == len(parents) - 1
        wk = mom_walk if (is_mom and mom_walk is not None) else walk
        x = 760 - i * 210 + 60 * wk + (mom_dx if is_mom else 0.0)
        a = 1 - prog(x, 790, 900)                                              # swallowed by the dark doorway
        if a <= 0:
            continue
        p = walk_pose(wk * 6 + i * 1.3); p.update(look=(1, 0.0))
        if is_mom and mom_up > 0:
            u = ease(clamp(mom_up))
            p = default_pose(); p.update(look=(lerp(1, 0.5, u), lerp(0.0, -1.0, u)), tilt=-0.32 * u, brow=0.8 * u,
                                         arm_f=0.12, arm_b=0.08, blink=blink_at(t, 4))
        ctx.push_group()
        draw_character(ctx, x, 1660 + (i % 2) * 20, 0.95, lk, p, facing=1)
        if a < 1:
            setc(ctx, '#010203', 1 - a); ctx.set_operator(cairo.OPERATOR_ATOP); ctx.paint(); ctx.set_operator(cairo.OPERATOR_OVER)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(min(1.0, a * 1.6))
    off_look = dict(skin='#B9835C' if officer_eyes < 0.5 else '#A9A7A2', hair='#1E1A16', hairstyle='cap', jacket='#1F2A3D',
                    jacket_dark='#18212F', pants='#1A2030', shoes='#111111', pack=None, hood=False, knocker=officer_eyes >= 0.5)
    q = default_pose(); q.update(arm_f=officer_arm, elbow_f=0.3 if officer_arm > 1 else 0.12, look=(-1, 0.1),
             tilt=(0.12 if officer_eyes >= 0.5 else 0.0) + 0.55 * ease(clamp(officer_up)))
    draw_character(ctx, 930, 1600, 1.05, off_look, q, facing=-1)

LOOKS['mom'] = dict(skin='#C68A5E', hair='#3A271C', hairstyle='long', jacket='#B08A62', jacket_dark='#94724F',
                    pants='#2E3440', shoes='#3A2E26', pack=None, hood=False)


# ---------------------------------------------------------------- Part 11 additions
def gym_from_above(ctx, t, mom=(560, 1180), mom_up=0.0, officer_up=0.0, flash=0.0, people=1.0, dark_phone=0.0,
                   officer_walk=0.0, horde=0.0, horde_up=0.0, doors_open=0.0, fallen=0.0, mom_stand=0.0):
    """high angle from a second-floor library window: the gym's side doors (one held open onto black), the officer
    beside them, a police cruiser, and Mom (tan coat, dark shoulder-length hair) on the concrete below.
    mom = her (x, y); mom_up 0..1 = she tips her face up to the window; officer_up 0..1 = his face turns up (grey, white
    eyes); flash 0..1 = your flashlight's spot on the concrete around her; people 0..1 = the other parents near the door;
    dark_phone 0..1 = a phone screen glowing in the black doorway.
    Part 12: officer_walk 0..1 = the officer walks from the door straight toward you (down the frame, toward the
    library); doors_open 0..1 = the left door swings open onto black too; horde 0..1 = the infected pour out of the
    doors and spread across the concrete (staggered); horde_up 0..1 = every one of them tips its face up (grey, white
    eyes) at the same instant.
    Part 13: fallen 0..1 = they collapse where they stand (staggered over a short moment) and lie still;
    mom_stand 0..1 = Mom steps out from behind the cruiser toward the doors."""
    vgrad(ctx, 0, 0, W, H, '#6A6E72', '#45484C')                                  # concrete
    setc(ctx, '#3A3D40', 0.5)
    y = 640
    for k in range(14):                                                           # slab joints, wider apart near you
        ctx.rectangle(0, y, W, 3); ctx.fill(); y += 70 + k * 14
    for k in range(9):
        x0 = -200 + k * 180
        ctx.set_line_width(3); ctx.move_to(x0 + 260, 640); ctx.line_to(x0 - 120, H); ctx.stroke()
    # the gym: roof edge + a strip of brick wall seen steeply from above
    vgrad(ctx, 0, 0, W, 300, '#2B2E33', '#3A3E44')
    vgrad(ctx, 0, 300, W, 340, '#6E4234', '#4E3026')
    setc(ctx, '#3E261E', 0.6)
    for k in range(11):
        ctx.rectangle(0, 300 + k * 31, W, 3); ctx.fill()
    setc(ctx, '#2C2F35'); ctx.rectangle(0, 300, W, 50); ctx.fill()
    text_c(ctx, 'GYMNASIUM', 300, 340, 40, '#E8E4D8', True, 0.85)
    setc(ctx, '#3A3F46'); ctx.rectangle(560, 420, 300, 225); ctx.fill()
    vgrad(ctx, 572, 432, 136, 213, '#8A929B', '#646C75')
    setc(ctx, '#010203'); ctx.rectangle(712, 432, 136, 213); ctx.fill()
    if doors_open > 0:                                                            # the left door swings out too
        u = ease(clamp(doors_open))
        setc(ctx, '#010203'); ctx.rectangle(572, 432, 140, 213); ctx.fill()
        poly(ctx, [(572, 432), (572 - 70 * u, 442), (572 - 74 * u, 690), (572, 645)])
        vgrad(ctx, 490, 432, 90, 260, '#8A929B', '#5A6169')
        poly(ctx, [(572, 432), (572 - 70 * u, 442), (572 - 74 * u, 690), (572, 645)]); ctx.fill()
    poly(ctx, [(848, 432), (900, 440), (905, 690), (848, 645)]); vgrad(ctx, 848, 432, 60, 260, '#8A929B', '#5A6169')
    poly(ctx, [(848, 432), (900, 440), (905, 690), (848, 645)]); ctx.fill()
    if dark_phone > 0:
        a = dark_phone * (0.85 + 0.15 * math.sin(t * 7))
        glow(ctx, 760, 560, 70, '#9FC4FF', 0.5 * a)
        setc(ctx, '#CFE2FF', a); rrect(ctx, 752, 545, 14, 24, 3); ctx.fill()
        setc(ctx, '#F4F6F2', a); circle(ctx, 754, 488, 3.5); ctx.fill(); circle(ctx, 766, 488, 3.5); ctx.fill()
    # police cruiser (from above), lights washing the concrete
    on = (t * 3) % 1 < 0.5
    glow(ctx, 170, 980, 520, '#FF2A2A' if on else '#2A6BFF', 0.3)
    ctx.save(); ctx.translate(170, 1000); ctx.rotate(-0.25)
    setc(ctx, '#000000', 0.35); rrect(ctx, -120, -250, 250, 520, 60); ctx.fill()
    setc(ctx, '#15181F'); rrect(ctx, -125, -260, 250, 520, 60); ctx.fill()
    setc(ctx, '#E9ECEF'); rrect(ctx, -100, -110, 200, 230, 30); ctx.fill()                # white roof
    setc(ctx, '#0E1520'); rrect(ctx, -100, -200, 200, 80, 20); ctx.fill(); rrect(ctx, -100, 130, 200, 70, 20); ctx.fill()
    setc(ctx, '#FF3B30' if on else '#5A1210'); rrect(ctx, -95, -40, 92, 32, 10); ctx.fill()
    setc(ctx, '#2A6BFF' if not on else '#10204A'); rrect(ctx, 3, -40, 92, 32, 10); ctx.fill()
    ctx.restore()

    def lying(x, y, coat, hair, s, ang, cap=False):
        ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
        setc(ctx, '#000000', 0.3); ellipse(ctx, 10 * s, 12 * s, 100 * s, 40 * s); ctx.fill()
        setc(ctx, '#2A2D33'); rrect(ctx, 20 * s, -24 * s, 80 * s, 20 * s, 9 * s); ctx.fill(); rrect(ctx, 20 * s, 4 * s, 76 * s, 20 * s, 9 * s); ctx.fill()
        setc(ctx, coat); rrect(ctx, -50 * s, -34 * s, 90 * s, 68 * s, 26 * s); ctx.fill()                  # torso
        rrect(ctx, -30 * s, 30 * s, 70 * s, 18 * s, 9 * s); ctx.fill()                                    # flung arm
        setc(ctx, '#A9A7A2'); circle(ctx, 44 * s, 40 * s, 9 * s); ctx.fill()
        setc(ctx, hair if not cap else '#11151E'); circle(ctx, -70 * s, 0, 27 * s); ctx.fill()             # head
        ctx.restore()

    def person(x, y, coat, hair, s=1.0, cap=False, face=0.0, skin='#C68A5E', white=False, long_hair=False):
        setc(ctx, '#000000', 0.3); ellipse(ctx, x + 14 * s, y + 30 * s, 62 * s, 40 * s); ctx.fill()     # shadow
        setc(ctx, coat); ellipse(ctx, x, y + 22 * s, 58 * s, 36 * s); ctx.fill()                       # shoulders
        setc(ctx, _mix(coat, '#000000', 0.25)); ellipse(ctx, x, y + 34 * s, 50 * s, 22 * s); ctx.fill()
        if long_hair:
            setc(ctx, hair); ellipse(ctx, x, y + 6 * s, 34 * s, 40 * s); ctx.fill()
        if face > 0:                                                                                 # face tipped up
            setc(ctx, hair); circle(ctx, x, y - 4 * s, 31 * s); ctx.fill()
            setc(ctx, skin); ellipse(ctx, x, y + 2 * s - 6 * s * face, 22 * s, 26 * s * (0.6 + 0.4 * face)); ctx.fill()
            ey = y - 4 * s - 6 * s * face
            if white:
                glow(ctx, x, ey, 40 * s, '#FFFFFF', 0.6 * face)
                setc(ctx, '#FFFFFF', face); circle(ctx, x - 9 * s, ey, 6.5 * s); ctx.fill(); circle(ctx, x + 9 * s, ey, 6.5 * s); ctx.fill()
                setc(ctx, '#3A3836', 0.8 * face); ctx.set_line_width(2.5 * s)
                ctx.move_to(x - 7 * s, y + 13 * s - 6 * s * face); ctx.line_to(x + 7 * s, y + 11 * s - 6 * s * face); ctx.stroke()
            else:
                setc(ctx, '#F7F3EC', face); circle(ctx, x - 8 * s, ey, 4.2 * s); ctx.fill(); circle(ctx, x + 8 * s, ey, 4.2 * s); ctx.fill()
                setc(ctx, '#1A1410', face); circle(ctx, x - 8 * s, ey - 1.2 * s, 2.4 * s); ctx.fill(); circle(ctx, x + 8 * s, ey - 1.2 * s, 2.4 * s); ctx.fill()
                setc(ctx, '#6B3A2E', 0.8 * face); ellipse(ctx, x, y + 14 * s - 6 * s * face, 5 * s, 3 * s); ctx.fill()
            if cap:
                setc(ctx, '#11151E'); ellipse(ctx, x, y - 22 * s, 30 * s, 14 * s); ctx.fill()
        else:
            setc(ctx, hair); circle(ctx, x, y, 27 * s); ctx.fill()
            if cap:
                setc(ctx, '#11151E'); circle(ctx, x, y, 29 * s); ctx.fill()
                setc(ctx, '#0A0D13'); ellipse(ctx, x - 14 * s, y + 4 * s, 22 * s, 16 * s); ctx.fill()
    if people > 0:
        for k, (px_, py_, coat, hair) in enumerate(((700, 700, '#3E5C76', '#5A3A22'), (640, 760, '#6B6F78', '#151010'))):
            person(px_, py_, coat, hair, 0.8)
    crowd = []
    if horde > 0:                                                                 # the infected spilling out
        import random as _r
        rng = _r.Random(12)
        coats = ['#3E5C76', '#6B6F78', '#7A4B8C', '#4B5D3A', '#B04A3A', '#D9772B', '#1F5E3A', '#E3B23C', '#5C626B',
                 '#2F4F7A', '#8C6A2E']
        hairs = ['#151010', '#2B1D16', '#5A2E1A', '#C79A4B', '#3A2E25', '#8E8E8E']
        n = 46
        for i in range(n):
            tx, ty = rng.uniform(430, 1060), rng.uniform(700, 1560)
            sx = rng.uniform(600, 840)
            t0 = (i / n) * 0.75
            u = ease(clamp((horde - t0) / 0.25))
            if u <= 0:
                continue
            x = lerp(sx, tx, u) + 3 * math.sin(t * 1.4 + i); y = lerp(600, ty, u)
            crowd.append((y, x, rng.choice(coats), rng.choice(hairs), rng.uniform(0.75, 0.95), rng.random() < 0.3, i))
    ow = ease(clamp(officer_walk))
    ox, oy = lerp(900, 820, ow), lerp(715, 1750, ow)
    crowd.append((oy, ox, '#1F2A3D', '#1E1A16', 0.85 + 0.25 * ow, 'officer', 47))
    crowd.sort(key=lambda c_: c_[0])
    for (y_, x_, coat, hair, s_, kind, i_) in crowd:
        if fallen > 0:
            fu = clamp((fallen - (i_ * 0.6180339) % 1 * 0.35) / 0.2)
            if fu >= 0.5:
                lying(x_, y_ + 10 * s_, coat, hair, s_, (i_ * 2.399) % (2 * math.pi), cap=kind == 'officer')
                continue
        if kind == 'officer':
            person(x_ + 4 * math.sin(t * 8) * ow, y_, coat, hair, s_, cap=True,
                   face=max(ease(clamp(officer_up)), ease(clamp(horde_up))), skin='#A9A7A2', white=True if officer_up > 0.3 or horde_up > 0.3 else False)
        else:
            person(x_, y_, coat, hair, s_, face=ease(clamp(horde_up)), skin='#A9A7A2', white=True, long_hair=kind)
    # your flashlight's spot around Mom
    if flash > 0:
        g = cairo.RadialGradient(mom[0] - 30, mom[1] + 20, 10, mom[0] - 30, mom[1] + 20, 230)
        g.add_color_stop_rgba(0, 1, 0.98, 0.9, 0.55 * flash); g.add_color_stop_rgba(1, 1, 0.98, 0.9, 0)
        circle(ctx, mom[0] - 30, mom[1] + 20, 230); ctx.set_source(g); ctx.fill()
    if mom_stand > 0:
        u = ease(clamp(mom_stand)); mom = (lerp(mom[0], 560, u), lerp(mom[1], 1080, u))
    person(mom[0], mom[1], LOOKS['mom']['jacket'], LOOKS['mom']['hair'], 1.15, face=ease(clamp(mom_up)),
           skin=LOOKS['mom']['skin'], long_hair=True)

def library_window(ctx, t, inner, phone=0.0, flash=0.0, flash_on=True):
    """inside the dark library at a tall window, blinds pulled up; `inner(ctx)` draws the view outside (full frame,
    clipped to the glass). phone 0..1 = your hand (red sleeve) presses your phone's back to the glass, lower right;
    flash 0..1 with flash_on = its flashlight LED blazes (bloom on the glass)."""
    wx, wy, ww, wh = 90, 250, 900, 1250
    ctx.save(); ctx.rectangle(wx, wy, ww, wh); ctx.clip()
    inner(ctx)
    setc(ctx, '#0A1020', 0.22); ctx.rectangle(wx, wy, ww, wh); ctx.fill()                       # tinted glass
    g = cairo.LinearGradient(wx, wy, wx + ww, wy + wh)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.07); g.add_color_stop_rgba(0.45, 1, 1, 1, 0.0); g.add_color_stop_rgba(0.55, 1, 1, 1, 0.05)
    g.add_color_stop_rgba(1, 1, 1, 1, 0.0)
    ctx.rectangle(wx, wy, ww, wh); ctx.set_source(g); ctx.fill()
    ctx.restore()
    # wall around the window
    setc(ctx, '#10141C')
    ctx.rectangle(0, 0, W, wy); ctx.fill(); ctx.rectangle(0, wy + wh, W, H); ctx.fill()
    ctx.rectangle(0, wy, wx, wh); ctx.fill(); ctx.rectangle(wx + ww, wy, W, wh); ctx.fill()
    # blinds bunched at the top, cords
    for k in range(9):
        setc(ctx, _mix('#B9BEC3', '#10141C', 0.35 + 0.05 * k)); ctx.rectangle(wx - 10, wy - 10 + k * 13, ww + 20, 11); ctx.fill()
    setc(ctx, '#9AA1A8', 0.6); ctx.set_line_width(3); ctx.move_to(wx + ww - 60, wy + 110); ctx.line_to(wx + ww - 60, wy + 520); ctx.stroke()
    # frame + mullions
    setc(ctx, '#2A2F36'); ctx.set_line_width(28); ctx.rectangle(wx, wy, ww, wh); ctx.stroke()
    ctx.set_line_width(18); ctx.move_to(wx + ww / 2, wy); ctx.line_to(wx + ww / 2, wy + wh); ctx.stroke()
    ctx.move_to(wx, wy + wh * 0.62); ctx.line_to(wx + ww, wy + wh * 0.62); ctx.stroke()
    setc(ctx, '#3A3F46'); ctx.rectangle(wx - 40, wy + wh + 10, ww + 80, 40); ctx.fill()                # sill
    if phone > 0:
        u = ease(clamp(phone))
        ctx.save(); ctx.translate(0, (1 - u) * 700)
        cx, cy, rot = 760, 1330, -0.12
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot)
        setc(ctx, '#9B2F2F'); rrect(ctx, 40, 150, 300, 600, 90); ctx.fill()                       # red sleeve
        setc(ctx, '#7A2424'); rrect(ctx, 40, 150, 300, 70, 30); ctx.fill()
        skin = LOOKS['you']['skin']
        setc(ctx, skin); ellipse(ctx, 120, 150, 120, 110); ctx.fill()                               # palm (behind)
        setc(ctx, _mix(skin, '#000000', 0.15)); rrect(ctx, 95, -40, 62, 170, 30); ctx.fill()         # thumb along the edge
        setc(ctx, '#0E1014'); rrect(ctx, -120, -260, 250, 480, 40); ctx.fill()                     # phone back
        setc(ctx, '#1C1F26'); rrect(ctx, -100, -240, 110, 120, 30); ctx.fill()                     # camera bump
        setc(ctx, '#05060A'); circle(ctx, -68, -208, 22); ctx.fill(); circle(ctx, -68, -152, 22); ctx.fill()
        lit = flash if flash_on else 0.0
        setc(ctx, '#FFF6D8' if lit > 0.5 else '#5C5A50'); circle(ctx, -20, -180, 12); ctx.fill()
        for k in range(3):                                                                          # fingers over the edge
            setc(ctx, skin); rrect(ctx, -150, -60 + k * 70, 90, 58, 28); ctx.fill()
            setc(ctx, '#8E5E3E', 0.6); rrect(ctx, -150, -60 + k * 70, 26, 58, 12); ctx.fill()
        ctx.restore()
        if lit > 0:
            lx, ly = cx + (-20) * math.cos(rot) - (-180) * math.sin(rot), cy + (-20) * math.sin(rot) + (-180) * math.cos(rot)
            glow(ctx, lx, ly, 520, '#FFF4D6', 0.75 * lit)
            glow(ctx, lx, ly, 160, '#FFFFFF', 0.95 * lit)
            setc(ctx, '#FFFFFF', 0.25 * lit); ctx.set_line_width(5)
            for k in range(6):
                a = k * math.pi / 3 + 0.2
                ctx.move_to(lx, ly); ctx.line_to(lx + math.cos(a) * 380, ly + math.sin(a) * 380); ctx.stroke()
        ctx.restore()
        if flash > 0 and flash_on:
            setc(ctx, '#FFF4D6', 0.08 * flash); ctx.rectangle(0, 0, W, H); ctx.fill()


# ---------------------------------------------------------------- Part 13 (final) additions
def handset_out(ctx, t, reach=1.0, glow_led=1.0):
    """overlay: Reyes's arm (rolled blue sleeve) from the lower right, holding the desk phone's handset out toward
    the dark, its coiled cord trailing off-frame. reach 0..1 slides the arm in; glow_led = the handset's red LED."""
    u = ease(clamp(reach))
    ctx.save(); ctx.translate(320 * (1 - u), 260 * (1 - u))
    # coiled cord down to the corner
    setc(ctx, '#0C0D10'); ctx.set_line_width(9)
    for k in range(14):
        f = k / 14
        x = lerp(740, 1120, f); y = lerp(1560, 1900, f)
        ctx.arc(x, y, 18, 0, 2 * math.pi); ctx.stroke(); ctx.new_path()
    # forearm + sleeve
    setc(ctx, '#8FB3D9'); poly(ctx, [(1180, 1500), (1180, 1900), (900, 1900), (760, 1560)]); ctx.fill()
    setc(ctx, '#7397BD'); poly(ctx, [(1180, 1500), (1180, 1580), (790, 1640), (760, 1560)]); ctx.fill()
    setc(ctx, '#B9835C'); poly(ctx, [(780, 1540), (900, 1650), (720, 1580), (650, 1480)]); ctx.fill()
    # hand + handset, held up and out, earpiece toward the aisle (drawn in the handset's own frame)
    ctx.save(); ctx.translate(640, 1440); ctx.rotate(0.62)
    setc(ctx, '#B9835C'); rrect(ctx, -10, 10, 170, 110, 50); ctx.fill()                     # back of the hand
    setc(ctx, '#000000', 0.45); rrect(ctx, -330, -46, 460, 100, 44); ctx.fill()
    g = cairo.LinearGradient(0, -60, 0, 60); g.add_color_stop_rgb(0, 0.36, 0.38, 0.42); g.add_color_stop_rgb(1, 0.12, 0.13, 0.15)
    rrect(ctx, -340, -56, 460, 100, 44); ctx.set_source(g); ctx.fill()
    rrect(ctx, -360, -80, 130, 150, 46); ctx.set_source(g); ctx.fill()                      # earpiece end
    rrect(ctx, 30, -80, 130, 150, 46); ctx.set_source(g); ctx.fill()                        # mouthpiece end
    setc(ctx, '#CFE6F0', 0.35); ctx.set_line_width(4); rrect(ctx, -358, -78, 516, 146, 46); ctx.stroke()   # rim light
    setc(ctx, '#050608')
    for k in range(7):
        circle(ctx, -318 + (k % 4) * 22, -28 + (k // 4) * 34, 7); ctx.fill()
    glow(ctx, -60, -32, 40, '#FF3B30', 0.7 * glow_led)
    setc(ctx, '#FF3B30' if glow_led > 0.3 else '#3A0E0C'); circle(ctx, -60, -32, 7); ctx.fill()
    for k in range(4):                                                                       # fingers curled over the top
        setc(ctx, '#B9835C'); rrect(ctx, -150 + k * 46, -74, 42, 70, 20); ctx.fill()
        setc(ctx, '#8E5E3E', 0.6); rrect(ctx, -150 + k * 46, -74, 42, 16, 8); ctx.fill()
    setc(ctx, '#A0704E'); rrect(ctx, -170, 20, 120, 42, 20); ctx.fill()                     # thumb underneath
    ctx.restore()
    ctx.restore()

def school_sunset(ctx, t, lights=1.0):
    """outside the school at sunset: orange-violet sky, the school dark against it, cruisers and an ambulance with
    lights washing the lot, a long sidewalk in the foreground (characters are drawn on top by the episode)."""
    vgrad(ctx, 0, 0, W, 900, '#3B2A55', '#E0814A')
    glow(ctx, 760, 900, 520, '#FFC27A', 0.55)
    setc(ctx, '#FFD9A0'); circle(ctx, 760, 905, 70); ctx.fill()
    # school silhouette
    setc(ctx, '#1C1824'); ctx.rectangle(0, 700, W, 300); ctx.fill(); ctx.rectangle(120, 600, 360, 110); ctx.fill()
    setc(ctx, '#2A2433'); ctx.rectangle(560, 640, 300, 70); ctx.fill()
    text_c(ctx, 'RIDGEVIEW HIGH SCHOOL', 300, 680, 30, '#E8D9C8', True, 0.6)
    for k in range(9):
        setc(ctx, '#0F0D14'); ctx.rectangle(40 + k * 118, 760, 70, 80); ctx.fill()
    vgrad(ctx, 0, 1000, W, H - 1000, '#4A3A3E', '#1E1A1E')                    # lot
    vgrad(ctx, 0, 1560, W, H - 1560, '#7A6A66', '#3E3634')                    # sidewalk
    setc(ctx, '#2E2628', 0.6)
    for k in range(7):
        ctx.rectangle(k * 180 - 20, 1560, 4, H - 1560); ctx.fill()
    on = (t * 3) % 1 < 0.5
    for (cx, flip) in ((180, False), (820, True)):                            # cruisers
        setc(ctx, '#15181F'); rrect(ctx, cx - 170, 1140, 340, 120, 26); ctx.fill()
        setc(ctx, '#D9DCE0'); rrect(ctx, cx - 110, 1090, 220, 70, 22); ctx.fill()
        setc(ctx, '#0E1014'); circle(ctx, cx - 100, 1262, 34); ctx.fill(); circle(ctx, cx + 100, 1262, 34); ctx.fill()
        a = on != flip
        setc(ctx, '#FF2A2A' if a else '#5A1010'); rrect(ctx, cx - 60, 1072, 56, 20, 6); ctx.fill()
        setc(ctx, '#2A6BFF' if not a else '#0F2A66'); rrect(ctx, cx + 4, 1072, 56, 20, 6); ctx.fill()
        glow(ctx, cx - 30 if a else cx + 30, 1082, 300, '#FF2A2A' if a else '#2A6BFF', 0.45 * lights)
    # ambulance in the middle distance
    setc(ctx, '#ECEAE4'); rrect(ctx, 400, 1050, 260, 170, 14); ctx.fill()
    setc(ctx, '#C62828'); ctx.rectangle(400, 1140, 260, 22); ctx.fill()
    setc(ctx, '#C62828'); ctx.rectangle(515, 1075, 30, 70); ctx.fill(); ctx.rectangle(495, 1095, 70, 30); ctx.fill()
    setc(ctx, '#0E1014'); circle(ctx, 450, 1225, 28); ctx.fill(); circle(ctx, 610, 1225, 28); ctx.fill()
    glow(ctx, 530, 1048, 200, '#FF2A2A' if on else '#FFFFFF', 0.35 * lights)

def car_mirror(ctx, t, smile=0.0, white=0.0, look=1.0, speed=1.0):
    """inside Mom's car at dusk: windshield onto a dark road with passing streetlights, dashboard glow, and the
    rearview mirror (centre, y≈470) showing Mom's eyes. smile 0..1 = her eyes crease into a smile; white 0..1 = her
    irises fade to glowing white; look 0..1 = her eyes turn from the road to you (the camera)."""
    # windshield view
    vgrad(ctx, 0, 0, W, 980, '#1B1F3A', '#7A4A5C')
    glow(ctx, 540, 980, 520, '#E0814A', 0.35)
    vgrad(ctx, 0, 980, W, 500, '#232026', '#0E0D10')                           # road
    setc(ctx, '#E8E2C8', 0.8)
    for k in range(6):                                                        # centre dashes rushing toward you
        f = ((k / 6) + t * 0.8 * speed) % 1
        y = lerp(990, 1500, f ** 2); w_ = lerp(6, 60, f ** 2); h_ = lerp(6, 90, f ** 2)
        ctx.rectangle(540 - w_ / 2, y, w_, h_); ctx.fill()
    for side in (-1, 1):                                                      # streetlights sliding past
        for k in range(3):
            f = ((k / 3) + t * 0.45 * speed + (0.15 if side > 0 else 0)) % 1
            x = 540 + side * lerp(40, 760, f ** 2); y = lerp(960, 300, f ** 2)
            setc(ctx, '#2A2A30'); ctx.set_line_width(lerp(2, 16, f ** 2)); ctx.move_to(x, y); ctx.line_to(x, lerp(990, 1500, f ** 2)); ctx.stroke()
            glow(ctx, x, y, lerp(20, 180, f ** 2), '#FFC27A', 0.6)
    # car interior frame: roof, A-pillars, dash
    setc(ctx, '#0B0B0E'); ctx.rectangle(0, 0, W, 230); ctx.fill()
    poly(ctx, [(0, 230), (170, 230), (0, 1200)]); ctx.fill(); poly(ctx, [(W, 230), (W - 170, 230), (W, 1200)]); ctx.fill()
    vgrad(ctx, 0, 1360, W, H - 1360, '#17161A', '#070608')
    setc(ctx, '#0B0B0E'); poly(ctx, [(0, 1420), (W, 1420), (W, 1300), (0, 1380)]); ctx.fill()
    glow(ctx, 300, 1500, 160, '#7FD3FF', 0.25)                                # dash lights
    setc(ctx, '#7FD3FF', 0.7); rrect(ctx, 250, 1490, 100, 14, 6); ctx.fill()
    # rearview mirror
    mx, my, mw, mh = 540, 470, 600, 210
    setc(ctx, '#0E0E10'); ctx.set_line_width(26); ctx.move_to(540, 230); ctx.line_to(540, 370); ctx.stroke()
    setc(ctx, '#000000', 0.5); rrect(ctx, mx - mw / 2 + 10, my - mh / 2 + 14, mw, mh, 50); ctx.fill()
    setc(ctx, '#121214'); rrect(ctx, mx - mw / 2 - 18, my - mh / 2 - 18, mw + 36, mh + 36, 60); ctx.fill()
    ctx.save(); rrect(ctx, mx - mw / 2, my - mh / 2, mw, mh, 46); ctx.clip()
    vgrad(ctx, mx - mw / 2, my - mh / 2, mw, mh, '#3A2A2E', '#1E1618')
    sk = LOOKS['mom']['skin']
    setc(ctx, sk); ctx.rectangle(mx - mw / 2, my - 70, mw, 200); ctx.fill()          # her face fills the band
    setc(ctx, _mix(sk, '#E0814A', 0.25), 0.5); ctx.rectangle(mx - mw / 2, my - 70, mw, 200); ctx.fill()
    setc(ctx, LOOKS['mom']['hair']); poly(ctx, [(mx - mw / 2, my - mh / 2), (mx + mw / 2, my - mh / 2), (mx + mw / 2, my - 75), (mx + 120, my - 62), (mx - 140, my - 58), (mx - mw / 2, my - 40)]); ctx.fill()
    sm = ease(clamp(smile)); wh = ease(clamp(white)); lk = ease(clamp(look))
    bl = blink_at(t, 3, 4.3) if wh < 0.1 else 0.0
    for ex in (-130, 130):
        ex_ = mx + ex; ey = my + 10
        setc(ctx, _mix(sk, '#000000', 0.25)); ctx.set_line_width(14)                  # brow
        ctx.move_to(ex_ - 70, ey - 52 + 6 * sm); ctx.curve_to(ex_ - 30, ey - 74 + 6 * sm, ex_ + 30, ey - 74 + 6 * sm, ex_ + 72, ey - 56 + 6 * sm); ctx.stroke()
        oh = 30 * (1 - 0.45 * sm) * (1 - bl)
        if wh > 0:
            glow(ctx, ex_, ey, 110, '#FFFFFF', 0.55 * wh)
        setc(ctx, '#F4EFE8'); ellipse(ctx, ex_, ey, 62, max(1, oh)); ctx.fill()
        if oh > 2:
            ctx.save(); ellipse(ctx, ex_, ey, 62, oh); ctx.clip()
            ix = ex_ + lerp(0, -18 if ex > 0 else 18, 0) + lerp(10, 0, lk) * (1 if ex > 0 else 1)
            setc(ctx, '#4A2E1E', 1 - wh); circle(ctx, ix, ey + 2, 26); ctx.fill()
            setc(ctx, '#0E0806', 1 - wh); circle(ctx, ix, ey + 2, 12); ctx.fill()
            setc(ctx, '#FFFFFF', 0.8 * (1 - wh)); circle(ctx, ix + 8, ey - 6, 5); ctx.fill()
            if wh > 0:
                setc(ctx, '#FFFFFF', wh); ellipse(ctx, ex_, ey, 62, oh); ctx.fill()
            ctx.restore()
        setc(ctx, '#2A1A14'); ctx.set_line_width(5)                                    # lash line + smile crease
        ctx.save(); ctx.translate(ex_, ey); ctx.scale(1, max(0.03, oh / 30)); ctx.arc(0, 0, 62, math.pi * 1.05, math.pi * 1.95); ctx.restore(); ctx.stroke()
        if sm > 0:
            setc(ctx, _mix(sk, '#000000', 0.3), 0.8 * sm); ctx.set_line_width(5)
            ctx.arc(ex_, ey + 26, 58, 0.35 * math.pi, 0.65 * math.pi); ctx.stroke(); ctx.new_path()
            for k in (-1, 0, 1):
                ctx.move_to(ex_ + (78 if ex > 0 else -78), ey + k * 12); ctx.line_to(ex_ + (100 if ex > 0 else -100), ey + k * 18); ctx.stroke()
    g = cairo.LinearGradient(mx - mw / 2, my - mh / 2, mx + mw / 2, my + mh / 2)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.10); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.0); g.add_color_stop_rgba(0.6, 1, 1, 1, 0.06); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.rectangle(mx - mw / 2, my - mh / 2, mw, mh); ctx.set_source(g); ctx.fill()
    ctx.restore()
