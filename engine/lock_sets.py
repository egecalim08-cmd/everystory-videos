"""Sets and UI for the Lockdown series (cinematic 2.5D)."""
import math, cairo
from engine import *

LOOKS['maya'] = dict(skin='#E0B08A', hair='#3B2416', hairstyle='short', ponytail=True, glasses=True, jacket='#E3B23C',
                     jacket_dark='#C2952E', pants='#3A3F55', shoes='#EDEDED', pack='#B5485D', hood=False)
LOOKS['reyes'] = dict(skin='#B9835C', hair='#3A2E26', hairstyle='short', beard=True, jacket='#8FB3D9', jacket_dark='#7397BD',
                      pants='#3A3A40', shoes='#2A2A2A', pack=None, hood=False)
LOOKS['ty'] = dict(skin='#A7A6A2', hair='#2B2018', hairstyle='short', jacket='#1F5E3A', jacket_dark='#184B2E', sleeve='#E8E4D8',
                   pants='#2E3440', shoes='#DDDDDD', pack=None, hood=False, knocker=True)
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

def phone_chat(ctx, t, contact, msgs, shake=0.0):
    """msgs: list of (appear_time, text, mine, typing_before)"""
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
    for (ap, text, mine, typing) in msgs:
        if typing and ap - 0.9 <= t < ap:
            setc(ctx, '#2C2C2E'); rrect(ctx, px + 50, y, 200, 120, 60); ctx.fill()
            for k in range(3):
                b = 0.4 + 0.6 * abs(math.sin(t * 6 + k))
                setc(ctx, '#8E8E93', b); circle(ctx, px + 100 + k * 50, y + 60, 14); ctx.fill()
            break
        if t < ap:
            break
        a = ease_out(prog(t, ap, ap + 0.2))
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
