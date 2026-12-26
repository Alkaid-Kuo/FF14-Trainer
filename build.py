"""把 src/、assets/ 與 vendor/three.min.js 打包成單一 HTML（server/public/index.html）：python3 build.py [另存路徑]"""
import base64, os, sys
root = os.path.dirname(os.path.abspath(__file__))
rd = lambda *p: open(os.path.join(root, *p), encoding='utf-8').read()
html = rd('src', 'index.template.html')
parts = [('/*__CSS__*/', rd('src', 'style.css')), ('/*__THREE__*/', rd('vendor', 'three.min.js'))]
scripts = ''.join('<script>\n%s\n</script>\n' % rd('src', f) for f in ['core.js', 'skills.js', 'ai.js', 'frames.js', 'p1.js', 'p2.js', 'p3.js', 'p4.js', 'audio.js', 'icons.js', 'assets.js', 'models.js', 'rigs.js', 'post.js', 'stage.js', 'vfx.js', 'render2d.js', 'render3d.js', 'net.js', 'ui.js'])
for key, val in parts:
    assert html.count(key) == 1, key
    html = html.replace(key, val)
# 以 <!--__SCRIPTS__--> 取代原本的 script 區塊
start = html.index('<script>\n/*__SIM__*/')
end = html.index('</body>')
html = html[:start] + '<!--__SCRIPTS__-->\n' + html[end:]
# assets/ 裡的模型與貼圖以 base64 內嵌（單一檔案、可離線）
adir = os.path.join(root, 'assets')
for f in os.listdir(adir): assert not f.endswith('.glb') or b'"extras":{"lod":[' in open(os.path.join(adir, f), 'rb').read(), f + '：沒有輕量版網格，先跑 python3 art/lod.py'
embed = ''.join('<script type="text/plain" id="asset-%s">%s</script>\n' % (os.path.splitext(f)[0], base64.b64encode(open(os.path.join(adir, f), 'rb').read()).decode()) for f in sorted(os.listdir(adir)))
html = html.replace('<!--__SCRIPTS__-->\n', embed + scripts, 1)
# 網頁放在伺服器的 public/（部署到 Cloudflare 後用網址開）；另外指定路徑時再多存一份
os.makedirs(os.path.join(root, 'server', 'public'), exist_ok=True)
open(os.path.join(root, 'server', 'public', 'index.html'), 'w', encoding='utf-8').write(html)
if len(sys.argv) > 1: open(sys.argv[1], 'w', encoding='utf-8').write(html)
print('built server/public/index.html', len(html) // 1024, 'KB' + ('（另存 %s）' % sys.argv[1] if len(sys.argv) > 1 else ''))
