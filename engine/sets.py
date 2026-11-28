"""Reusable backgrounds / sets for EveryStory (flat 2D, dark night palette)."""
import math, cairo
from engine import *

FLOOR_Y = 1240   # default floor line for interior medium shots

def wall_floor(ctx, wall_top='#2A2F3A', wall_bot='#1E222B', floor1='#1A1612', floor2='#100D0A', floor_y=FLOOR_Y):
    vgrad(ctx, 0, 0, W, floor_y, wall_top, wall_bot)
    vgrad(ctx, 0, floor_y, W, H - floor_y, floor1, floor2)
    setc(ctx, '#000000', 0.35)
    ctx.rectangle(0, floor_y - 18, W, 18); ctx.fill()   # baseboard

def bedroom(ctx, t, lamp_on=1.0):
    wall_floor(ctx, '#2B3142', '#1F2431', '#2A2119', '#15110D')
    # window with moonlight
    setc(ctx, '#0E1424'); rrect(ctx, 620, 300, 330, 420, 10); ctx.fill()
    vgrad(ctx, 635, 315, 300, 390, '#22335C', '#121B33')
    setc(ctx, '#DDE6FF', 0.9); circle(ctx, 860, 400, 38); ctx.fill()
    glow(ctx, 860, 400, 140, '#BFD0FF', 0.25)
    setc(ctx, '#0E1424'); ctx.rectangle(780, 315, 12, 390); ctx.fill(); ctx.rectangle(635, 505, 300, 12); ctx.fill()
    # moonlight patch on floor
    setc(ctx, '#9FB4FF', 0.06)
    poly(ctx, [(635, 720), (935, 720), (1000, 1500), (560, 1500)]); ctx.fill()
    # poster
    setc(ctx, '#3B4258'); ctx.rectangle(150, 360, 200, 260); ctx.fill()
    setc(ctx, '#58607A'); ctx.rectangle(170, 380, 160, 120); ctx.fill()
    # bed
    setc(ctx, '#3A2C22'); rrect(ctx, 40, 930, 700, 330, 18); ctx.fill()
    setc(ctx, '#5C6F8F'); rrect(ctx, 60, 900, 660, 170, 30); ctx.fill()        # blanket
    setc(ctx, '#D8D4CA'); rrect(ctx, 70, 860, 200, 90, 35); ctx.fill()        # pillow
    setc(ctx, '#2C2119'); ctx.rectangle(40, 820, 40, 440); ctx.fill()          # headboard
    # nightstand + lamp
    setc(ctx, '#3A2C22'); rrect(ctx, 780, 1000, 200, 250, 10); ctx.fill()
    setc(ctx, '#2A1F18'); ctx.rectangle(800, 1080, 160, 8); ctx.fill()
    setc(ctx, '#C9B79A'); poly(ctx, [(830, 880), (930, 880), (950, 960), (810, 960)]); ctx.fill()
    setc(ctx, '#8A7A60'); ctx.rectangle(874, 960, 12, 40); ctx.fill()
    if lamp_on > 0:
        glow(ctx, 880, 930, 520, '#FFC879', 0.33 * lamp_on)
    # darkness when power dies
    setc(ctx, '#020410', 0.55 * (1 - lamp_on))
    ctx.rectangle(0, 0, W, H); ctx.fill()

def hallway(ctx, t, dark=0.0):
    wall_floor(ctx, '#262B36', '#1B1F28', '#241C15', '#120E0B')
    # doors
    for x0, col in ((90, '#3A2E25'), (720, '#3A2E25')):
        setc(ctx, '#1A1511'); ctx.rectangle(x0 - 14, 560, 288, 694); ctx.fill()
        setc(ctx, col); ctx.rectangle(x0, 574, 260, 680); ctx.fill()
        setc(ctx, '#C8A85A'); circle(ctx, x0 + 225, 930, 12); ctx.fill()
    # picture frames
    setc(ctx, '#151820'); ctx.rectangle(450, 520, 180, 140); ctx.fill()
    setc(ctx, '#3D465C'); ctx.rectangle(462, 532, 156, 116); ctx.fill()
    # runner rug
    setc(ctx, '#4A2626', 0.8); poly(ctx, [(380, 1250), (700, 1250), (820, 1920), (260, 1920)]); ctx.fill()
    setc(ctx, '#000000', dark); ctx.rectangle(0, 0, W, H); ctx.fill()

def street_exterior(ctx, t, fog=0.5):
    vgrad(ctx, 0, 0, W, 1100, '#141A2B', '#2A2F45')
    # moon + clouds
    setc(ctx, '#E6ECFF', 0.85); circle(ctx, 820, 260, 60); ctx.fill()
    glow(ctx, 820, 260, 260, '#B9C7FF', 0.22)
    # far houses
    for i, x0 in enumerate(range(-40, W + 100, 230)):
        hh = 210 + (i * 37) % 70
        setc(ctx, '#1D2132'); ctx.rectangle(x0, 900 - hh, 200, hh + 30); ctx.fill()
        setc(ctx, '#1D2132'); poly(ctx, [(x0 - 15, 900 - hh), (x0 + 100, 900 - hh - 90), (x0 + 215, 900 - hh)]); ctx.fill()
        setc(ctx, '#0E1018'); ctx.rectangle(x0 + 40, 900 - hh + 50, 40, 46); ctx.fill(); ctx.rectangle(x0 + 120, 900 - hh + 50, 40, 46); ctx.fill()
    # trees
    for x0 in (60, 400, 980):
        setc(ctx, '#121826'); poly(ctx, [(x0, 950), (x0 + 70, 700), (x0 + 140, 950)]); ctx.fill()
    # street + sidewalk
    vgrad(ctx, 0, 930, W, 120, '#2B2E38', '#24262E')
    vgrad(ctx, 0, 1050, W, H - 1050, '#1C1D22', '#0E0E11')
    setc(ctx, '#C9C38F', 0.35)
    for x0 in range(-40, W, 200):
        ctx.rectangle(x0 + (t * 0) % 200, 1290, 110, 12); ctx.fill()
    # street lamp (dead)
    setc(ctx, '#0D0F14'); ctx.rectangle(150, 560, 16, 520); ctx.fill(); ctx.rectangle(150, 560, 90, 12); ctx.fill()
    # fog
    for i in range(4):
        y = 860 + i * 70
        xo = math.sin(t * 0.25 + i) * 80
        g = cairo.LinearGradient(0, y - 60, 0, y + 60)
        g.add_color_stop_rgba(0, 0.6, 0.65, 0.8, 0)
        g.add_color_stop_rgba(0.5, 0.6, 0.65, 0.8, 0.10 * fog)
        g.add_color_stop_rgba(1, 0.6, 0.65, 0.8, 0)
        ctx.rectangle(-100 + xo, y - 60, W + 200, 120); ctx.set_source(g); ctx.fill()

def window_frame(ctx):
    """interior window frame over an exterior view"""
    setc(ctx, '#151821')
    ctx.rectangle(0, 0, W, 170); ctx.fill()
    ctx.rectangle(0, 1560, W, H - 1560); ctx.fill()
    ctx.rectangle(0, 0, 70, H); ctx.fill()
    ctx.rectangle(W - 70, 0, 70, H); ctx.fill()
    ctx.rectangle(W / 2 - 14, 170, 28, 1390); ctx.fill()
    setc(ctx, '#2A2F3D'); ctx.rectangle(0, 1540, W, 40); ctx.fill()   # sill
    setc(ctx, '#1F2430', 0.9)
    # curtains
    poly(ctx, [(70, 170), (230, 170), (170, 1560), (70, 1560)]); ctx.fill()
    poly(ctx, [(W - 70, 170), (W - 230, 170), (W - 170, 1560), (W - 70, 1560)]); ctx.fill()

def front_door(ctx, t, knock=0.0, under_light=0.0, zoom_door=False):
    wall_floor(ctx, '#252A35', '#1A1E27', '#221A14', '#110D0A')
    dx = math.sin(t * 60) * knock * 7
    # frame
    setc(ctx, '#15110E'); ctx.rectangle(290, 420, 500, 840); ctx.fill()
    # door
    setc(ctx, '#4A3526'); ctx.rectangle(312 + dx, 440, 456, 810); ctx.fill()
    setc(ctx, '#3B2A1E')
    for (x0, y0, w0, h0) in ((350, 490, 175, 300), (555, 490, 175, 300), (350, 840, 175, 360), (555, 840, 175, 360)):
        rrect(ctx, x0 + dx, y0, w0, h0, 8); ctx.fill()
    # peephole
    setc(ctx, '#C8A85A'); circle(ctx, 540 + dx, 640, 13); ctx.fill()
    setc(ctx, '#111111'); circle(ctx, 540 + dx, 640, 6); ctx.fill()
    # knob + deadbolt
    setc(ctx, '#C8A85A'); circle(ctx, 720 + dx, 860, 22); ctx.fill()
    setc(ctx, '#C8A85A'); rrect(ctx, 706 + dx, 760, 28, 44, 8); ctx.fill()
    # light under door
    if under_light > 0:
        setc(ctx, '#CFE0FF', 0.55 * under_light); ctx.rectangle(312, 1244, 456, 8); ctx.fill()
        glow(ctx, 540, 1252, 300, '#9FB8FF', 0.18 * under_light)
        # feet shadows moving
        for i in range(2):
            x = 470 + i * 120 + math.sin(t * 1.3 + i) * 12
            setc(ctx, '#000000', 0.85 * under_light); ctx.rectangle(x, 1244, 50, 8); ctx.fill()
    # side table + bowl
    setc(ctx, '#2E241C'); rrect(ctx, 830, 1000, 200, 250, 6); ctx.fill()
    setc(ctx, '#56606F'); ellipse(ctx, 930, 990, 60, 18); ctx.fill()

def missing_poster(ctx, t):
    vgrad(ctx, 0, 0, W, H, '#2D2A26', '#1A1815')   # fridge / wall
    ctx.save()
    ctx.translate(W / 2, 880)
    ctx.rotate(-0.03)
    setc(ctx, '#000000', 0.4); ctx.rectangle(-345, -545, 700, 1000); ctx.fill()
    setc(ctx, '#EDE6D6'); ctx.rectangle(-360, -560, 700, 1000); ctx.fill()
    ctx.select_font_face('Anton', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(150); setc(ctx, '#B3261E')
    ext = ctx.text_extents('MISSING'); ctx.move_to(-10 - ext.width / 2, -400); ctx.show_text('MISSING')
    # photo
    setc(ctx, '#3C4558'); ctx.rectangle(-220, -350, 420, 430); ctx.fill()
    ctx.restore()
    # Mia portrait (alive, normal eyes) inside photo
    ctx.save()
    ctx.translate(W / 2, 880); ctx.rotate(-0.03)
    look = dict(LOOKS['mia']); look = dict(look, knocker=False, skin='#C9936B')
    p = default_pose(); p['look'] = (0, 0); p['blink'] = 0
    ctx.rectangle(-220, -350, 420, 430); ctx.clip()
    draw_character(ctx, -10, 600, 1.55, look, p, facing=0)
    ctx.reset_clip()
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    setc(ctx, '#1A1A1A'); ctx.set_font_size(52)
    ext = ctx.text_extents('MIA CARTER, 16'); ctx.move_to(-10 - ext.width / 2, 170); ctx.show_text('MIA CARTER, 16')
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(32); setc(ctx, '#333333')
    for i, ln in enumerate(['Last seen: October 13, 3:17 AM', 'Wearing a yellow raincoat', 'Call 555-0137']):
        ext = ctx.text_extents(ln); ctx.move_to(-10 - ext.width / 2, 240 + i * 50); ctx.show_text(ln)
    ctx.restore()
    # magnet
    setc(ctx, '#C0392B'); circle(ctx, W / 2 - 300, 345, 24); ctx.fill()

def peephole_view(ctx, t, draw_subject):
    """fisheye peephole: draw subject inside a circle, black outside"""
    setc(ctx, '#000000'); ctx.rectangle(0, 0, W, H); ctx.fill()
    cx, cy, r = W / 2, 820, 470
    ctx.save()
    circle(ctx, cx, cy, r); ctx.clip()
    vgrad(ctx, 0, cy - r, W, 2 * r, '#2A3350', '#141826')
    # porch light cone
    glow(ctx, cx, cy - r + 40, 520, '#CFD8FF', 0.25)
    # porch posts
    setc(ctx, '#0E111A'); ctx.rectangle(cx - r, cy - r, 90, 2 * r); ctx.fill(); ctx.rectangle(cx + r - 90, cy - r, 90, 2 * r); ctx.fill()
    draw_subject(ctx, cx, cy, r)
    # lens distortion shading
    g = cairo.RadialGradient(cx, cy, r * 0.55, cx, cy, r)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.85)
    ctx.set_source(g); circle(ctx, cx, cy, r); ctx.fill()
    ctx.restore()
    setc(ctx, '#C8A85A', 0.25); ctx.set_line_width(10); circle(ctx, cx, cy, r + 4); ctx.stroke()

def kitchen_basement(ctx, t, knock=0.0):
    wall_floor(ctx, '#2A2F35', '#1C2025', '#1F1F21', '#101012')
    # counter + cabinets (right)
    setc(ctx, '#2A2622'); ctx.rectangle(700, 820, 380, 430); ctx.fill()
    setc(ctx, '#3A3530'); ctx.rectangle(690, 800, 400, 30); ctx.fill()
    setc(ctx, '#23201C'); ctx.rectangle(740, 380, 320, 260); ctx.fill()
    # basement door (center-left)
    dx = math.sin(t * 60) * knock * 8
    setc(ctx, '#121010'); ctx.rectangle(230, 440, 380, 815); ctx.fill()
    setc(ctx, '#3E3127'); ctx.rectangle(248 + dx, 458, 344, 795); ctx.fill()
    setc(ctx, '#33281F')
    for y0 in (500, 760, 1010):
        rrect(ctx, 285 + dx, y0, 270, 200, 6); ctx.fill()
    setc(ctx, '#B89A55'); circle(ctx, 555 + dx, 860, 18); ctx.fill()
    # sign
    setc(ctx, '#D8D2C2'); ctx.rectangle(330 + dx, 400 - 0, 180, 42); ctx.fill()
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(26); setc(ctx, '#2A2A2A'); ctx.move_to(352 + dx, 430); ctx.show_text('BASEMENT')
    # chair against door? no. dark gap at bottom
    setc(ctx, '#000000'); ctx.rectangle(248, 1246, 344, 8); ctx.fill()

def end_card(ctx, t, title, part, a=1.0):
    setc(ctx, '#000000'); ctx.rectangle(0, 0, W, H); ctx.fill()
    ctx.select_font_face('Anton', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(120)
    setc(ctx, '#FFFFFF', a)
    ext = ctx.text_extents(part)
    ctx.move_to(W / 2 - ext.width / 2, 900); ctx.show_text(part)
    ctx.set_font_size(58)
    setc(ctx, '#B3261E', a)
    ext = ctx.text_extents(title)
    ctx.move_to(W / 2 - ext.width / 2, 1010); ctx.show_text(title)
