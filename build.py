"""把 src/、assets/ 與 vendor/three.min.js 打包成單一 HTML（server/public/index.html）：python3 build.py [另存路徑]"""
import base64, os, re, sys, zlib
root = os.path.dirname(os.path.abspath(__file__))
rd = lambda *p: open(os.path.join(root, *p), encoding='utf-8').read()
html = rd('src', 'index.template.html')
MIME = {'woff2': 'font/woff2', 'webp': 'image/webp'}
# 樣式裡的 url(ui/檔名) 直接換成內嵌的字型與圖片
css = re.sub(r'url\((ui/[\w.]+)\)', lambda m: 'url(data:%s;base64,%s)' % (MIME[m[1].rsplit('.', 1)[1]], base64.b64encode(open(os.path.join(root, m[1]), 'rb').read()).decode()), rd('src', 'style.css'))
parts = [('/*__CSS__*/', css), ('/*__THREE__*/', rd('vendor', 'three.min.js'))]
scripts = ''.join('<script>\n%s\n</script>\n' % rd('src', f) for f in ['core.js', 'skills.js', 'ai.js', 'frames.js', 'p1.js', 'p2.js', 'p3.js', 'p4.js', 'p5.js', 'audio.js', 'icons.js', 'uiart.js', 'assets.js', 'models.js', 'acts.js', 'rigs.js', 'post.js', 'stage.js', 'vfx.js', 'render2d.js', 'render3d.js', 'net.js', 'tape.js', 'ui.js'])
for key, val in parts:
    assert html.count(key) == 1, key
    html = html.replace(key, val)
# 以 <!--__SCRIPTS__--> 取代原本的 script 區塊
start = html.index('<script>\n/*__SIM__*/')
end = html.index('</body>')
html = html[:start] + '<!--__SCRIPTS__-->\n' + html[end:]
# assets/ 裡的模型與貼圖直接內嵌（單一檔案、可離線）：先壓縮，再把每 7 個位元寫成一個字元，比 base64 小一成多。
# 會被 HTML 或換行轉換弄壞的四個字元（空字元、換行、歸位、<）改用 ¡¢£¤ 代替；解碼在 src/assets.js 的 bytes()、inflate()
SAFE = {0: 0xA1, 10: 0xA2, 13: 0xA3, 60: 0xA4}


def pack(data):
    z = zlib.compressobj(9, zlib.DEFLATED, -15); data = len(data).to_bytes(4, 'little') + z.compress(data) + z.flush(); n = len(data); out = bytearray()
    for i in range(0, n, 7 * 4096):   # 分塊算，一次處理 7 的倍數個位元組
        c = data[i:i + 7 * 4096]; v = int.from_bytes(c, 'big'); m = -(-len(c) * 8 // 7); v <<= m * 7 - len(c) * 8; h = bin(v)[2:].zfill(m * 7); out += bytes(int(h[j:j + 7], 2) for j in range(0, m * 7, 7))
    assert len(out) == -(-n * 8 // 7); return out.decode('latin-1').translate(SAFE)


adir = os.path.join(root, 'assets')
embed = ''.join('<script type="text/plain" id="asset-%s">%s</script>\n' % (os.path.splitext(f)[0], pack(open(os.path.join(adir, f), 'rb').read())) for f in sorted(os.listdir(adir)))
html = html.replace('<!--__SCRIPTS__-->\n', embed + scripts, 1)
# 網頁放在伺服器的 public/（部署到 Cloudflare 後用網址開）；另外指定路徑時再多存一份
os.makedirs(os.path.join(root, 'server', 'public'), exist_ok=True)
open(os.path.join(root, 'server', 'public', 'index.html'), 'w', encoding='utf-8', newline='').write(html)
if len(sys.argv) > 1: open(sys.argv[1], 'w', encoding='utf-8', newline='').write(html)
print('built server/public/index.html', len(html.encode()) // 1024, 'KB' + ('（另存 %s）' % sys.argv[1] if len(sys.argv) > 1 else ''))
