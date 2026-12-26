"""各職位的服裝：從 kit.py（衣服、盔甲）與 arms.py（武器、帽子）挑零件，給顏色和尺寸。VRoid 身體當底。"""
import numpy as np
import head
from kit import *
from arms import *
from assemble import build as assemble

IVORY = 0xe9e4d8


def MT(L, bones):
    """騎士：銀甲、藍披風與戰裙、長劍與鳶盾。"""
    s = Suit('MT', 'HairSample_Male', bones, {1: 0.9, -1: 1.0}, L, dark=0x2c3448, lea=0x4a3226); blue = s.cloth
    s.gloves(0x3a3230); s.sleeves(0x34406a, (0.37, 1.3)); s.pants(0x2c3040); s.shoes(0x5a6070); s.quilt(0x34406a)
    s.cuirass(); s.plackart(); s.collar(1.592, 1.492, 0.071, 0.104, s.lame(0.008), rim=(0.008, 0.002), peak=0.012, tilt=0.012, name='gorget')
    s.belt(1.075, 0.023, 0.026); s.buckle(1.075, 0.028, 0.025, 0.036); hem = s.hem(blue, 0x1a2a5a); s.coat(hem, ln=0.6, open_=0.62, flare=0.15, folds=7)
    s.panel(s.hem(blue, 0x1a2a5a, figure=s.crest()), -0.42, 0.42, 1.06, 0.6, 0.03, 0.1, taper=0.15, point=0.05); s.tassets(((0.985, 0.865, 0.03), (1.055, 0.945, 0.042)), 1.2, 0.72)
    s.cuisse(0.88, 0.68); s.knee(); s.greave(); s.boot(0.225, 0x3a3c46); s.sabaton(); s.vambrace(); s.handplate(); s.elbow(); s.pauldron(((0.105, 0.18, 0.069, 0.075, 1.3), (0.068, 0.142, 0.077, 0.084, 1.4), (0.03, 0.103, 0.084, 0.093, 1.55), (-0.056, 0.06, 0.02, 0.104, 1.75)), 1.1, W=((1, 0), (0.92, 0.08), (0.8, 0.2), (0.6, 0.4)))
    s.cape(s.hem(blue, 0x1a2a5a, 0.03, figure=s.crest(0.085, 0.3), crease=0.7), 0.3, 0.165, 0.36, folds=5); s.roll(1.512, 0.108, 0.024, s.plain(blue, 0.8), tl=0.022, lump=0.7, back=1.35, name='hood'); s.cape_clasps()
    sword(s, 'L', 0.78, 0.036, 0x24386a, 0.105, 0.62, big=False, handle=0.075, curl=0.03); kite(s, s.wr * 0.45 + s.el * 0.55 + V3(0.085, 0.03, 0.01), {'armL.R': 1}); return s


def OT(L, bones):
    """戰士：深色重甲、毛領、裸上臂、雙刃巨斧。"""
    s = Suit('OT', 'HairSample_Male', bones, {1: 0.55, -1: 1.0}, L, dark=0x2e2a2e, lea=0x5a3826); blue = s.cloth
    s.gloves(0x33261f); s.sleeves(0, (0.37, 1.3), bare=True); s.pants(0x322c30); s.shoes(0x3a2c26); s.quilt(0x352c2c, 1.535); s.cuirass(sun=False, figure=s.claws); s.plackart()
    s.tape([(-0.95, 1.475), (-0.45, 1.39), (0.0, 1.3), (0.5, 1.21), (1.0, 1.15)], 0.021, 0.049, s.strap(), dict(chest=1)); s.brooch(s.spot(-0.16, 1.333, 0.058), (-0.1, 0.1, 1), 0.026)
    s.sash(0x2c2430, 1.15, 1.085, 0.02, 3); s.belt(1.07, 0.031, 0.03, col=0x4a2c1e); s.buckle(1.07, 0.04, 0.034, 0.042, 0.0072); s.brooch(s.spot(0, 1.07, 0.046, s.pelvis), (0, 0, 1), 0.02, dict(hips=1)); s.belt(1.035, 0.013, 0.036, 0.022, studs=False)
    s.coat(s.hem(blue, 0x181f3a), ln=0.52, open_=0.85, flare=0.15, folds=6, amp=0.06); s.panel(s.hem(0x33262a, 0x181f3a, figure=s.crest(0.034, 0.14)), -0.36, 0.36, 1.05, 0.56, 0.03, 0.1, point=0.07)
    s.tassets(((0.97, 0.85, 0.032), (1.045, 0.935, 0.046)), 1.25, 0.75); s.cuisse(0.86, 0.68, 0.018); s.knee(); s.greave(); s.boot(0.225, 0x33261f); s.sabaton(); s.vambrace(bulge=0.022); s.handplate(); s.elbow()
    s.pauldron(((0.09, 0.17, 0.076, 0.082, 1.35), (0.045, 0.122, 0.085, 0.096, 1.5), (-0.06, 0.07, 0.022, 0.108, 1.75)), 1.12); s.horns(); s.fur(1.55, 0.105, 0.085, (0x33241a, 0xb8946a), 26, 4); axe(s, 'L'); return s


def H1(L, bones):
    """白魔：白色長袍、綠色罩裙與領巾、金色環杖。"""
    s = Suit('H1', 'HairSample_Female', bones, {1: 0.25, -1: 1.0}, L, dark=0x3a3530, lea=0x7a5638); g = s.cloth; w = IVORY
    s.gloves(skin=True); s.sleeves(w, (0.04, 1.3), tight=0.96, lo=0.5, hi=1.25); s.pants(0xcfc8ba, 0.12, top=0.6); s.shoes(0x7a5638); s.boot(0.42, 0x7a5638, paint=s.boot_paint(0x7a5638, laces=True), cover=False)
    s.vest(1.525, 1.08, 0, 0.012, s.plain(w, 0.7, lo=0.55), soft=1.8); s.robe(s.hem(w, 0x1f6a3e, 0.034, sides=False, lo=0.52, crease=0.8), 1.115, 0.075, 0.02, 0.25, 0.04, 9); s.robe(s.hem(g, 0x174a2c, 0.026, crease=0.9), 1.105, 0.5, 0.036, 0.175, 0.034, 8, open_=0.62, seed=1.3, name='overskirt', hips=0.05)
    s.panel(s.hem(w, 0x1f6a3e, 0.022, figure=s.crest(0.036, 0.15), lo=0.55), -0.3, 0.3, 1.09, 0.42, 0.056, 0.185, taper=0.35, point=0.07, curl=0.004); s.sash(g, 1.165, 1.085, 0.02, 3); s.belt(1.088, 0.017, 0.043, col=0x8a6a2a, studs=False); s.brooch(s.spot(0, 1.088, 0.056, s.pelvis), (0, 0, 1), 0.021, dict(hips=1))
    s.mantle(s.hem(w, 0x1f6a3e, 0.024, sides=False, lo=0.55, crease=0.6), points=6); s.roll(1.532, 0.094, 0.036, s.plain(g, 0.8), tl=0.024, back=1.35, lump=0.8, name='hood'); s.panel(s.hem(g, 0x174a2c, 0.013, pattern=False), -0.2, 0.2, 1.5, 1.27, 0.035, 0.015, taper=0.35, point=0.05, bvh=s.torso, W=dict(chest=1), curl=0.004, name='stole'); s.brooch(s.spot(0, 1.485, 0.052), (0, 0.25, 1), 0.021)
    s.bell(s.hem(w, 0x1f6a3e, 0.024, sides=False, lo=0.55, crease=0.8), -0.02, 0.99, 0.082, 0.085, off=0.0145); s.cuff(s.gild, 0.0, 0.05, 0.0185); s.cuff(s.hem(g, 0x174a2c, 0.01, sides=False, pattern=False), 0.7, 0.94, 0.006); ring_staff(s); return s


def H2(L, bones):
    """學者：青綠長外套、白襯衫、學士方帽、魔導書。"""
    s = Suit('H2', 'HairSample_Male', bones, {1: 0.25, -1: 0.3}, L, dark=0x2c3326, lea=0x5a3a26); g, dk = 0x4f7f45, 0x1c2a20; hem = s.hem(g, dk, 0.02, crease=0.8)
    s.gloves(0xd8d2c4); s.sleeves(g, (0.86, 1.3), tight=0.75, lo=0.42, hi=1.35); s.pants(0x2f2c30); s.shoes(0x33241c); s.boot(0.5, 0x4a2f22, paint=s.boot_paint(0x4a2f22), cover=False)
    s.vest(1.47, 1.07, 0, 0.008, s.plain(IVORY, 0.8, lo=0.6), soft=1.8); s.vest(1.33, 1.07, 0, 0.0145, s.waistcoat(0x3a4a2a), dip=0.05); s.buttons(0, (1.3, 1.255, 1.21, 1.165), 0.02)
    s.vest(1.485, 1.075, 0.42, 0.023, hem, soft=2.0, name='coat'); s.robe(hem, 1.085, 0.36, 0.028, 0.2, 0.036, 8, open_=0.5, seed=0.8, gain=0.75, name='skirt'); s.lapels(0.42, hem=s.hem(dk, 0x2c4a26, 0.011, pattern=False))
    s.cravat(IVORY, 1.525, ring=0.064); s.belt(1.075, 0.018, 0.037, 0.012); s.buckle(1.07, 0.024, 0.02, 0.045); s.pouch(-1.9, 1.0); s.pouch(1.9, 1.0, 0.3, 0.042, 0.036); s.collar(1.58, 1.52, 0.096, 0.1, s.hem(g, dk, 0.012, top=True, bottom=False, pattern=False), 0.6, tilt=0.012, peak=0.006); s.mantle(hem, e0=70, e1=6, open_=0.5, off=0.03)
    s.cuff(s.hem(dk, 0x2c4a26, 0.012, sides=False, top=True, pattern=False), 0.72, 1.0, 0.014, t_out=0.01); mortarboard(s); glasses(s); tome(s, 'R', 0x3c4a22); return s


def D1(L, bones):
    """近戰：深鋼輕甲、紅戰裙與圍巾、巨劍。"""
    s = Suit('D1', 'HairSample_Male', bones, {1: 0.3, -1: 1.0}, L); red = s.cloth
    s.gloves(); s.sleeves(s.dark); s.pants(0x34303a); s.shoes(); s.quilt(); s.sash(); s.cuirass(); s.plackart()
    s.tape([(-1.15, 1.49), (-0.6, 1.41), (0.0, 1.31), (0.55, 1.215), (1.15, 1.15)], 0.0165, 0.042, s.strap(), dict(chest=1), name='strap'); s.brooch(s.spot(0, 1.315, 0.052), (0.05, 0.1, 1), 0.021)
    s.belt(1.073, 0.021, 0.026); s.belt(1.03, 0.014, 0.034, 0.028, studs=False); s.buckle(1.073, 0.026, 0.023, 0.036); s.pouch(); s.coat(s.hem(red)); s.tassets()
    s.garter(); s.greave(); s.knee(); s.boot(); s.sabaton(); s.vambrace(); s.handplate(); s.elbow(); s.pauldron()
    s.roll(1.545, 0.093, 0.036, s.plain(red, 0.85), 0.4, 0.018); s.roll(1.508, 0.112, 0.04, s.plain(red, 0.85), 2.2, 0.03); s.tails(s.fringe(red)); sword(s, 'L', 1.34, 0.085); return s


def D2(L, bones):
    """忍者：橘黑裝束、面罩、額帶、雙彎刀、長圍巾。"""
    s = Suit('D2', 'HairSample_Female', bones, {1: 1.0, -1: 1.0}, L, dark=0x24262e, lea=0x3a2a22); o_, sc = s.cloth, L['scarf']; dk = 0x2a2c36
    s.gloves(0x26262c); s.sleeves(dk, bare='suit'); s.pants(0x2c2e38, 0.1); s.shoes(0x26222a); s.quilt(dk, 1.53, 1.0); hem = s.hem(o_, 0x3a2016, 0.018, crease=0.8)
    s.vest(1.5, 1.09, 0.0, 0.017, s.kimono(o_, 0x2a2028), soft=1.3); s.robe(hem, 1.095, 0.8, 0.022, 0.1, 0.02, 7, open_=0.35, seed=0.5, gain=0.85, name='skirt', waist=0.5); s.panel(s.hem(dk, 0x3a2016, 0.012, pattern=False), -0.33, 0.33, 1.08, 0.72, 0.03, 0.07, point=0.06)
    s.sash(0x2c2430, 1.18, 1.085, 0.027, 4); s.belt(1.083, 0.014, 0.037, 0.0, studs=False); s.pouch(-2.2, 1.02, 0.3, 0.04, 0.034, 0x4a3426); s.pouch(1.9, 1.02, 0.26, 0.036, 0.03, 0x4a3426)
    for a in (1, -1): s.tape([(a * -1.25, 1.5), (a * -0.6, 1.42), (a * 0.05, 1.325), (a * 0.6, 1.24), (a * 1.3, 1.17)], 0.0115, 0.026, s.strap(0x4a3426, 0.003), name='strap')
    s.brooch(s.spot(0, 1.33, 0.036), (0, 0.1, 1), 0.02); s.greave(0.54, 0.17); s.knee(); s.boot(0.225, 0x26222a); s.garter(0.8, 0.012, col=0x4a3426); s.vambrace(); s.handplate(); s.pauldron(((0.05, 0.12, 0.062, 0.068, 1.3), (-0.045, 0.076, 0.02, 0.078, 1.55)), 1.0, W=((0.95, 0.05), (0.66, 0.34)))
    s.roll(1.558, 0.082, 0.034, s.plain(sc, 0.85), 0.4, 0.014, name='scarf'); s.roll(1.522, 0.098, 0.036, s.plain(sc, 0.85), 2.2, 0.026, name='scarf'); s.tails(s.fringe(sc), ((-0.035, -0.15, 0.98, 0.0), (0.04, 0.14, 1.12, 0.02)), 1.535, (0.028, 0.034), 0.24); facemask(s, 0x2a2c36); headband(s)
    for q in 'LR': sword(s, q, 0.46, 0.024, 0x7a3416, 0.045, 0.6, big=False, handle=0.07, curl=-0.012, au=0xb8bcc6, curved=0.06, gem=False, fuller=0.75)
    return s


def D3(L, bones):
    """詩人：桃紅外套、白領巾、寬簷羽毛帽、長弓與箭筒。"""
    s = Suit('D3', 'HairSample_Female', bones, {1: 1.0, -1: 0.35}, L, dark=0x38283a, lea=0x6a4028); pk, dk = s.cloth, 0x4a1a34; hem = s.hem(pk, dk, 0.019, crease=0.8)
    s.gloves(0x5a3a2a); s.sleeves(IVORY, (0.42, 1.3), tight=0.96, lo=0.55, hi=1.2); s.pants(0x3a3040, 0.5); s.shoes(0x5a3a28); s.boot(0.7, 0x6a4028, paint=s.boot_paint(0x6a4028, 0.045), cover=True)
    s.vest(1.52, 1.07, 0, 0.009, s.plain(IVORY, 0.8, lo=0.6), soft=1.8); s.vest(1.34, 1.035, 0, 0.0165, s.waistcoat(0x4a3040), dip=0.045); s.buttons(0, (1.3, 1.255, 1.21, 1.165), 0.021)
    s.vest(1.53, 1.075, 0.5, 0.028, hem, soft=2.0, name='coat'); s.robe(hem, 1.085, 0.5, 0.026, 0.17, 0.036, 8, open_=0.5, seed=2.1, gain=0.8, name='skirt'); s.lapels(0.5, hem=s.hem(dk, 0x7a2a52, 0.011, pattern=False), off=0.035); s.cravat(0xf4efe4, 1.53, 1.35)
    s.belt(1.078, 0.017, 0.042, 0.018); s.buckle(1.07, 0.023, 0.02, 0.05); s.pouch(-1.9, 1.0, 0.32, 0.042, 0.036); s.puff(s.plain(pk, 0.9), 0.44, 0.078); s.bracer(0x6a4028); s.garter(0.82, 0.012, col=0x6a4028)
    s.cape(s.hem(pk, dk, 0.019, crease=0.7), 0.86, 0.15, 0.25, z0=-0.125, z1=-0.25, folds=4); s.roll(1.535, 0.09, 0.027, s.plain(pk, 0.8), tl=0.018, lump=0.6, name='collar'); s.tape([(-1.0, 1.455), (-0.55, 1.4), (0.0, 1.3), (0.6, 1.2), (1.1, 1.14)], 0.012, 0.046, s.strap(0x6a4028, 0.003), dict(chest=1), name='strap'); quiver(s); cavalier(s, pk, dk); bow(s, 'R'); return s


def D4(L, bones):
    """黑魔：紫色長袍、黑披肩、尖帽、水晶杖。"""
    s = Suit('D4', 'HairSample_Female', bones, {1: 0.25, -1: 1.0}, L, dark=0x221d30, lea=0x3a2a34); pu, dk = s.cloth, 0x2a2238; hem = s.hem(pu, 0x231648, 0.026, crease=0.8)
    s.gloves(0x2e2632); s.sleeves(pu, (0.04, 1.3), tight=0.96, lo=0.42, hi=1.35); s.pants(0x2e2838, 0.12, top=0.6); s.shoes(0x2e2230); s.boot(0.46, 0x3a2a3a, paint=s.boot_paint(0x3a2a3a, laces=True), cover=False)
    s.vest(1.525, 1.08, 0, 0.012, s.laced(pu, dk), soft=1.8); s.robe(s.hem(dk, 0x3a2470, 0.024, sides=False, crease=1.0), 1.11, 0.16, 0.02, 0.2, 0.034, 9); s.robe(s.hem(pu, 0x231648, 0.034, crease=1.0), 1.105, 0.095, 0.034, 0.275, 0.042, 9, open_=0.42, seed=0.9, name='overskirt', hips=0.045)
    s.sash(dk, 1.17, 1.085, 0.021, 4); s.belt(1.087, 0.019, 0.043, 0.0, col=0x4a3020); s.buckle(1.087, 0.024, 0.021, 0.053); s.pouch(1.75, 1.0, 0.28, 0.04, 0.034, 0x4a3038); s.panel(s.hem(pu, 0x231648, 0.017, figure=s.crest(0.034, 0.14)), -0.2, 0.2, 1.07, 0.46, 0.058, 0.17, taper=0.3, point=0.08, curl=0.004)
    s.cape(s.hem(dk, 0x3a2470, 0.028, crease=0.7), 0.42, 0.16, 0.33, folds=5); s.mantle(s.hem(dk, 0x3a2470, 0.022, sides=False, crease=0.7), e1=-14, points=7, off=0.026); s.collar(1.588, 1.52, 0.108, 0.09, s.hem(dk, 0x3a2470, 0.009, top=True, bottom=False, pattern=False), 0.6, peak=0.012); s.brooch(s.spot(0, 1.5, 0.05), (0, 0.25, 1), 0.024)
    s.bell(s.hem(pu, 0x231648, 0.026, sides=False, crease=0.8), -0.02, 1.0, 0.088, 0.1, off=0.0145); s.cuff(s.gild, 0.0, 0.05, 0.0185); s.cuff(s.hem(dk, 0x3a2470, 0.01, sides=False, pattern=False), 0.7, 0.94, 0.006); witch(s, pu, dk); crystal_staff(s); return s


def LA(L, bones):
    """拉哈布雷亞：黑袍金邊、紅色高領與垂帶、尖肩飾、長披風。"""
    s = Suit('LA', 'HairSample_Male', bones, {1: 0.2, -1: 0.2}, L, dark=0x1c1824, lea=0x3a2a20); bk, rd = 0x2a2434, L['scarf']; hem = s.hem(bk, 0x4a1016, 0.03, crease=1.0)
    s.gloves(0x1e1a24); s.sleeves(bk, (0.04, 1.3), tight=0.96); s.pants(0x1e1a24, 0.12, top=0.6); s.shoes(0x1e1a20); s.boot(0.42, 0x241e26, cover=False)
    s.vest(1.525, 1.08, 0, 0.012, s.hem(bk, 0x4a1016, 0.01, sides=False, bottom=False), soft=1.8); s.robe(s.hem(bk, 0x4a1016, 0.03, sides=False, crease=1.0), 1.11, 0.06, 0.02, 0.26, 0.036, 11); s.robe(hem, 1.105, 0.03, 0.032, 0.33, 0.05, 9, open_=0.4, seed=0.4, name='overskirt')
    s.panel(s.hem(rd, 0x2a0a10, 0.022, figure=s.crest(0.04, 0.2)), -0.3, 0.3, 1.09, 0.3, 0.058, 0.23, taper=0.4, point=0.09, curl=0.004); s.belt(1.093, 0.022, 0.045, col=0x8a6a2a, studs=False); s.brooch(s.spot(0, 1.093, 0.058, s.pelvis), (0, 0, 1), 0.027, dict(hips=1)); s.panel(s.hem(rd, 0x2a0a10, 0.014, pattern=False), -0.24, 0.24, 1.425, 1.13, 0.04, 0.014, bvh=s.torso, W=dict(chest=0.8, spine=0.2), curl=0.003, name='stole')
    s.cape(s.hem(bk, 0x4a1016, 0.036, figure=s.crest(0.1, 0.42), crease=0.7), 0.06, 0.175, 0.44, z1=-0.46, folds=6); s.mantle(s.hem(bk, 0x4a1016, 0.024, sides=False, crease=0.7), e1=-10, points=6, off=0.026, flare=0.05); s.spikes(rd); s.collar(1.68, 1.52, 0.188, 0.092, s.hem(rd, 0x2a0a10, 0.014, top=True, bottom=False), 0.75, peak=0.035, squash=1.0, rows=14); s.brooch(s.spot(0, 1.5, 0.056), (0, 0.25, 1), 0.03)
    s.bell(s.hem(bk, 0x4a1016, 0.03, sides=False, crease=0.8), -0.02, 1.02, 0.1, 0.17, folds=6, off=0.0145); s.cuff(s.gild, 0.0, 0.05, 0.0185); s.cuff(s.hem(rd, 0x2a0a10, 0.012, sides=False, pattern=False), 0.68, 0.94, 0.007); return s


SUITS = {f.__name__: f for f in (MT, OT, H1, H2, D1, D2, D3, D4, LA)}


class Skin:
    """給 head.build 用：到衣服表面的距離（裡面是負的）。"""

    def __init__(self, meshes):
        V, Fc, n = [], [], 0
        for m in meshes: V.append(m[0]); Fc.append(m[3] + n); n += len(m[0])
        self.t = tree(np.vstack(V), np.vstack(Fc))

    def dist(self, P):
        from mathutils import Vector
        d = np.empty(len(P))
        for i, q in enumerate(P): c, n, _, r = self.t.find_nearest(Vector(q)); d[i] = r if (Vector(q) - c).dot(n) > 0 else -r
        return d


HELD = ('blade', 'guard', 'grip', 'pommel', 'tail', 'hat', 'book', 'shield', 'quiver', 'collar', 'spike')   # 不必讓頭髮避開的


def bake_job(name, job, L, bones, size):
    s = SUITS[job](L, bones); rig = s.b.bones((0, 1.72, -0.095)); near = [m for p in s.pieces if p.name not in HELD for m in p.meshes()[:2] if m[0][:, 1].max() > 1.2]
    hd = head.build(job, L, rig, Skin(near)); return assemble(name, rig, s.pieces, s.raws, size, [hd])
