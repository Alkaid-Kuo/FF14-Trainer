"""介面素材：標題與數字字型的子集、準備畫面的 Boss 卡片圖。輸出到 ui/，打包時內嵌（見 build.py）。

  python art/ui.py fonts                    # 下載字型（開放授權 SIL OFL 1.1）並只保留會用到的字
  python art/ui.py cards <拍照資料夾>        # 把 g1／i1／t1／u1.png（遊戲裡拍的 640×520 照片）與 s1.png（準備畫面的三神，1240×800）裁成卡片

標題字（TITLE）加了新字時要重跑 fonts，否則那個字會退回系統字型。"""
import os, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'ui')
CACHE = os.path.join(HERE, '.cache')
BASE = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
ASCII = ''.join(chr(c) for c in range(32, 127))
TITLE = ('絕神兵練習器迦樓羅伊弗利特泰坦究極完整體驗職位畫面方式隊友起始點準備開始戰鬥暫停選單繼續成功失敗通過倒回重來'
         '設定操作說明與規則連線資料來源限制階段我的和朋友一起練有人地時已速度音效質鏡頭提示結算時間從頭換組隨機放棄看場景標點場地檢查三秀四衝')
FONTS = {   # 檔名：（下載路徑, 字重, 保留的字）
    'title': ('notoseriftc/NotoSerifTC%5Bwght%5D.ttf', 700, TITLE),
    'latin': ('cinzel/Cinzel%5Bwght%5D.ttf', 600, 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .-&+'),
    'num': ('barlowcondensed/BarlowCondensed-SemiBold.ttf', None, ASCII + '×−–'),
}


def fonts():
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    os.makedirs(CACHE, exist_ok=True)
    for name, (path, weight, text) in FONTS.items():
        src = os.path.join(CACHE, path.split('/')[1].replace('%5B', '_').replace('%5D', ''))
        if not os.path.exists(src): urllib.request.urlretrieve(BASE + path, src)
        font = TTFont(src)
        if weight: font = instancer.instantiateVariableFont(font, {'wght': weight})
        opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['kern', 'tnum', 'lnum']; opt.hinting = False; opt.name_IDs = [0, 1, 2, 13, 14]
        s = subset.Subsetter(opt); s.populate(text=text); s.subset(font)
        out = os.path.join(OUT, name + '.woff2'); font.flavor = 'woff2'; font.save(out)
        print(out, os.path.getsize(out))


def cards(folder):
    from PIL import Image, ImageDraw, ImageFilter
    crop = {'p1': ('g1', (10, 130, 630, 520)), 'p2': ('i1', (0, 0, 600, 390)), 'p3': ('t1', (0, 90, 640, 490)), 'p4': ('u1', (20, 110, 640, 510)), 'p5': ('s1', (110, 130, 1130, 788))}
    img = {k: Image.open(os.path.join(folder, f + '.png')).convert('RGB').crop(box) for k, (f, box) in crop.items()}
    for k, im in img.items():
        im.resize((560, round(560 * im.height / im.width)), Image.LANCZOS).save(os.path.join(OUT, k + '.webp'), quality=82, method=6)
    # 完整體驗：P1～P4 四張斜切拼在一起，中間留一條暗金色的縫
    W, H, S = 400, 440, 4; full = Image.new('RGB', (W * S, H * S)); lean = 60 * S; n = 4; w = (W * S + lean) / n
    head = {'p1': (.47, .52), 'p2': (.24, .32), 'p3': (.52, .56), 'p4': (.56, .4)}
    for i, k in enumerate(head):
        im = img[k]; z = H * S / im.height * 1.3; im = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS); cx, cy = head[k]
        x0, x1 = i * w - lean, (i + 1) * w; m = Image.new('L', full.size); ImageDraw.Draw(m).polygon([(x0 + lean, 0), (x1, 0), (x1 - lean, H * S), (x0, H * S)], fill=255)
        at = (round((x0 + x1) / 2 - im.width * cx), max(H * S - im.height, min(0, round(H * S * .42 - im.height * cy))))
        full.paste(im, at, m.crop((at[0], at[1], at[0] + im.width, at[1] + im.height)))
    d = ImageDraw.Draw(full)
    for i in range(1, n): d.line([(i * w, 0), (i * w - lean, H * S)], fill=(188, 154, 94), width=3 * S)
    full.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, 'full.webp'), quality=82, method=6)
    for f in sorted(os.listdir(OUT)): print(f, os.path.getsize(os.path.join(OUT, f)))


if __name__ == '__main__':
    {'fonts': fonts, 'cards': lambda: cards(sys.argv[2])}[sys.argv[1]]()
