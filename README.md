# 絕神兵練習器（UWU Trainer）

FF14 絕神兵（P1 迦樓羅、P2 伊弗利特、P3 泰坦、P4 究極神兵、P5 三神過場秀）的機制練習器，打法以 B 站「菜菜的橙子QwQ」的[攻略系列](https://www.bilibili.com/video/BV1TK4y1F7LE)為準（差別與兩個例外見 `docs/影片核對.md` 第 5、7 節）。五個階段都做完了，可以從 P1 一路打到打倒究極神兵；P5 有幾個數值是估計的（見 `docs/P5規格.md`）。
單一 HTML 檔，可以離線單人練習，也可以連線多人一起練。

- 網址：部署好的 `https://ff14-trainer.<帳號>.workers.dev`，單人、多人都用這個。
- 離線：把網頁存成檔案（或下載 `server/public/index.html`）直接用瀏覽器開，單人可用；連線區填上面的網址也能連線。
- 多人：一人建房，其他人輸入房號加入。

## 檔案結構

| 路徑 | 內容 |
| --- | --- |
| `src/` | 原始碼：`core.js` 模擬核心、`skills.js` 技能（GCD、復活、極限技、AI 用技能）、`ai.js` 隊友閃避、`p1.js`～`p5.js` 各階段、`acts.js` 招式對應的 Boss 動作與音效、`audio.js` 音效（即時合成）、`render2d.js`／`render3d.js` 畫面（`assets.js` 讀取模型、`rigs.js` 模型動作、`stage.js` 場地與天空、`vfx.js` 判定特效、`post.js` 泛光與調色）、`net.js` 連線同步、`tape.js` 操作紀錄與倒回、`uiart.js` 介面圖示、`ui.js` 介面 |
| `art/` | 用 Blender（Python 套件 `bpy`）產生模型與地面貼圖的腳本，見下方「美術素材」 |
| `assets/` | `art/` 產生的成品：模型 `.glb`、地面貼圖 `.webp`，打包時內嵌進 HTML |
| `ui/` | 介面用的字型子集與階段卡片圖（`art/ui.py` 產生），樣式裡寫 `url(ui/檔名)`，打包時內嵌 |
| `vendor/three.min.js` | three.js r160 |
| `build.py` | 打包成單一 HTML，輸出到 `server/public/index.html` |
| `server/` | 連線伺服器：Cloudflare Worker＋Durable Object（`worker.js`）、自架用的 Node 版（`node-server.js`）；`public/` 是網頁本體 |
| `wrangler.jsonc` | Cloudflare 部署設定 |
| `Dockerfile`、`deploy/k8s/` | 自架 k8s 的 image 與部署設定 |
| `tests/` | 模擬回歸測試（`node tests/test_p3.js 300`、`test_p4.js`、`test_p5.js`；完整體驗 `test_chain.js`；繼續打模式的隨機擊殺壓力測試 `test_continue.js`；Boss 朝向 `test_facing.js`；P2 地獄之火炎的減傷與四連衝重練 `test_p2new.js`；招式動作與音效對照 `test_acts.js`；分工照主攻略 `test_roles.js`；實戰模式只顯示原版有的預警與讀條 `test_bare.js`；倒回後與原本那一局逐格比對 `test_rewind.js`；自架伺服器 `test_server.js`） |
| `docs/` | `原版出招紀錄.md`（每招秒數、範圍、來源）、`P5規格.md` |
| `tools/` | 瀏覽器檢查與截圖工具，用法見 `CLAUDE.md` |
| `gen/` | 從攻略擷取站位用的腳本（P1～P3 用 frames.json，P4／P5 用攻略的 Markdown：`extract_md.py`＋`merge_md.py`） |

## 建置

```sh
python3 build.py
```

`server/public/index.html` 是建置產物，但要一起提交，Cloudflare 部署時直接拿它當網頁。

## 美術素材

沒有使用遊戲原本的素材。Boss、物件、地面，以及角色的服裝與武器，都是自己用程式做的；角色的臉、頭髮和身體底子，以及迦樓羅的臉型底子，取自 VRoid Studio 官方樣本角色，是 CC0（可自由使用與修改），第一次烘焙時會自動下載到 `art/.cache/` 並核對雜湊。要改外型才需要重新產生：

```sh
pip install bpy numpy scipy scikit-image pillow   # 需要 bpy 支援的 Python 版本
cd art
python make.py preview ifrit /tmp/ifrit.png        # 快速預覽
python make.py bake ifrit                          # 寫出 assets/ifrit.glb（可一次給多個名稱）
python make.py bake char_mt char_h1 lahabrea       # 角色（char_ 加職位小寫），每個約 15 秒
python ground.py grass dirt amber hex              # 四種地面
cd .. && python3 build.py
```

| 檔案 | 內容 |
| --- | --- |
| `ifrit.py`、`titan.py`、`garuda.py`、`ultima.py` | 四隻 Boss，除了迦樓羅的臉都是從零雕刻：`surface()` 是身體，`look()` 逐像素算顏色與細紋，`extra()` 附加羽毛、髮絲 |
| `ultima_*.py`、`shell.py` | 究極神兵的分件：`ultima_rig` 是骨頭與上色，`head`／`chest`／`arms`／`hand`／`body`／`legs` 各一檔；硬甲用 `shell.sheet()` 以控制點拉曲面片，肌肉用 `sculpt` 雕。`MIRROR = True` 的模型只烘右半邊、左右共用貼圖 |
| `ifrit_*.py` | 伊弗利特的分件：`ifrit_rig` 是比例、骨頭與上色，`body`／`limbs`／`head` 各一檔。一手撐地、一手懸著的站姿在 `src/rigs.js` 用反向運動學擺出來 |
| `titan_*.py` | 泰坦的分件：`titan_body`、`titan_head`、`titan_gear`（紋章、腰飾、浮石）各一檔；`titan_skin` 是龜裂岩板，雕形狀和畫貼圖共用同一份圖樣，裂縫的顏色才會落在溝裡 |
| `clay.py` | 泥模快速對照：不烘焙，幾秒鐘就能看輪廓並跟參考圖並排 |
| `visage.py` | 迦樓羅的臉：以 VRoid 樣本角色的女性臉為底，照原圖比例拉長、放大眼睛，鼻子、嘴唇、眼球重新塑形 |
| `plume.py` | 羽毛與髮絲卡片（迦樓羅的翅膀、羽甲與頭羽，泰坦的馬尾） |
| `outfit.py` | 八個職位與拉哈布雷亞各穿什麼：一個職位一個函式，要改服裝從這裡改 |
| `kit.py`、`arms.py` | 服裝零件庫（盔甲、外套、長袍、披風、腰帶…）；武器、帽子、眼鏡等配件 |
| `head.py`、`vrm.py` | 臉與髮型：每個職位用哪個樣本、怎麼換色；讀取 VRM 檔 |
| `body.py`、`tailor.py`、`assemble.py` | 身體底子、布料與板甲的製作工具、合併成一個 GLB |
| `chara.py` | 角色共用的骨架與各職位顏色 |
| `ui.py` | 介面：`fonts` 下載開放授權字型（Noto Serif TC、Cinzel、Barlow Condensed，皆為 SIL OFL 1.1）並只留用到的字，`cards` 裁切階段卡片圖。標題要用新的字時，加進 `TITLE` 再重跑一次 `fonts` |
| `props.py` | 火楔、爆破岩石、石牢、羽毛、浮游炮、松樹、岩柱、塔柱 |
| `sculpt.py`、`bake.py` | 共用：雕刻、減面、展 UV、烘焙、寫 GLB |

Cloudflare 單一檔案上限 25 MB，`server/public/index.html` 目前約 23 MB（素材先壓縮再內嵌，見 `build.py` 的 `pack()`），再加新模型前要先注意大小。

## 部署到 Cloudflare（第一次設定）

1. 註冊 [Cloudflare](https://dash.cloudflare.com/sign-up) 免費帳號。
2. Dashboard → **Workers & Pages** → **Create** → **Import a repository**，連結 GitHub 並選這個 repo。
3. 設定：
   - Project name：`ff14-trainer`（要跟 `wrangler.jsonc` 的 `name` 一樣）
   - Root directory：留空（`/`）
   - Build command：留空
   - Deploy command：`npx wrangler deploy`（預設值）
4. 按 Deploy。完成後會拿到 `https://ff14-trainer.<帳號>.workers.dev`，把這個網址給隊友即可。

之後每次推到 main 分支，Cloudflare 會自動重新部署，網址不變，大家重新整理就是新版。

## 部署到自架 k8s

用 `server/node-server.js`（行為跟 `worker.js` 相同，改動房間邏輯時兩邊都要改），沒有 Cloudflare 的免費額度限制。房間只放在記憶體，所以固定一個 Pod；更新時房間會清空，所有人要重新進房。

第一次部署：把 `deploy/k8s/` 的兩個範例檔複製成 `app.yaml`、`ingress.yaml`，填入自己的 registry、網域和 ClusterIssuer。這兩個檔案已被 git 忽略，實際的位址不要提交。DNS 指好之後套用：

```sh
kubectl apply -f deploy/k8s/app.yaml -f deploy/k8s/ingress.yaml
```

更新版本（`<registry>` 換成自己的 registry，`<tag>` 換成新的標籤，例如日期加序號）：

```sh
python3 build.py
podman build -t <registry>/ff14-trainer:<tag> .
podman push <registry>/ff14-trainer:<tag>
kubectl -n ff14-trainer set image deploy/ff14-trainer ff14-trainer=<registry>/ff14-trainer:<tag>
```

伺服器的連線測試：先 `cd server && npm ci`，再在專案根目錄執行 `node tests/test_server.js`。改了房間邏輯時，也要確認 `worker.js` 符合同一套協定：先開 `npx wrangler dev`，再用 `TEST_TARGET=127.0.0.1:8787 node tests/test_server.js` 執行。

濫用上限：伺服器最多 100 條連線（環境變數 `MAX_CONNECTIONS` 可調），超過時回 503；對方收不完、送出緩衝積超過 512 KB 的連線會被斷線。調高連線數前，先確認 Pod 的記憶體上限夠用。

`app.yaml` 的 image 標籤不會跟著 `set image` 更新，重新套用前要先改成目前的版本，不然會退回舊版。

## 操作

- 準備畫面：選階段、職位、起始點與打法，按 `Space` 開始；也可以看 AI 示範。
- P2 可以選「四連衝連續重練」：只打火楔到四連衝，一輪約 25 秒，過了自動換一組接著練；約一半的回合看不到火楔 1，要自己找出起跑點。
- 戰鬥中按 `Esc` 開選單：遊戲會暫停，可以拖時間軸倒回到任意時間（場上會即時顯示那一刻）、換職位、改設定。按繼續後倒數 3 秒接著打。
- 倒回的是自己打的那一局：模擬沒有亂數與時鐘，同一組隨機加上同樣的操作重跑，結果完全相同，所以只要記錄操作（`src/tape.js`）。還沒打到的時間由 AI 代打。
- 失敗時主按鈕是「倒回 10 秒再試」。
- 其他按鍵：`R` 同一組重打、`N` 換一組隨機、`V` 切換視角、`P` AI 代打、`H` 隱藏介面。完整說明在「操作說明」。

## 連線玩法

- **房主**：建房的人。房主的瀏覽器負責跑模擬，控制開始／暫停／階段／起始點／打法。
  - 可以在成員名單把房主轉讓給別人。
  - 房主斷線時，自動交給最早進房的人，從最近的檢查點重新開始。
- **隊員**：自己的角色由自己操作（本機即時移動），其他人與機制跟著房主的畫面。
  - 進房時會帶著自己畫面上選的職位，有空就給你；有人用就先分到空位。
  - 在準備畫面點職位換職位：有人用就跟他互換（職位按鈕上會標出誰在用）。戰鬥中不能換，結束、放棄或重來後再換。
  - 也可以開 AI 代打。
- 2–8 人，沒人的職位由 AI 補。第 9、10 人進房會變成觀戰。
- 戰鬥選單（`Esc`）：房主開選單會全房暫停，只能倒回到固定的起始點；隊員開選單不會暫停，只能改自己的畫面。
- 有人倒地時（房主設定）：
  - 繼續打（連線預設）：倒地的人可以被補師／D4 復活，AI 補師也會救人；真人玩家全部倒地或房主按「放棄」才結束。沒覺醒也打到最後，結算標 ✗。
  - 立即重來（單人預設）：任何人死亡就失敗（自殺流的計畫倒地除外）。
- 連線時固定 1 倍速；標點全隊共用。五個階段共用同一組標點（A～D、1～4，位置在 `src/core.js` 的 `WAYMARKS`），換階段不變。
- 房主的分頁要保持在前景：瀏覽器會暫停背景分頁，房間也會跟著停住；房主切走時，隊員畫面上會出現提示（不是連線問題）。

## 技能

- 畫面下方的技能列，按 `1`～`7` 或用滑鼠點；按住 GCD 鍵會在冷卻快好時自動排隊。
- 每個職位的技能：
  - 坦克：攻擊（近戰）、減傷、無敵、雪仇、親疏自行（防擊退）、衝刺、極限技
  - 補師：詠唱攻擊、復活、即刻詠唱、群體減傷、沉穩詠唱（防擊退）、衝刺、極限技
  - 近戰 D1／D2：攻擊（近戰）、牽制、親疏自行、衝刺、極限技
  - 遠程 D3：攻擊、團隊減傷、親疏自行、衝刺、極限技
  - 法系 D4：詠唱攻擊、復活（10 秒）、即刻詠唱、昏亂、沉穩詠唱、衝刺、極限技
- 讀條中移動會中斷（最後 0.5 秒可以滑步）；近戰攻擊要站在 Boss 身邊。
- 目標：`Tab` 依距離輪流選 Boss（`Shift`+`Tab` 反向）或直接點 Boss，點空地取消；Boss 腳下的紅色目標圈有前方箭頭、兩側標記、背後缺口（對身位用），攻擊打選中的 Boss，沒選就打最近的。
- 原版沒有的提示：`addFx`／`hazard` 加 `bare: true`＝原版沒有地面預警，`cast` 第 5 個參數或 `castBare: true`＝原版沒有讀條列。實戰模式不顯示，教學模式照畫；動作、音效、隊友 AI 仍然讀得到，所以不要把 fx 或 cast 拿掉。
- 預警顏色：紅＝不能站、黃＝分攤、綠＝擋線、紫＝中高壓連線、藍＝羽毛雨；場地外圈的紫色電網碰到會死。
- 復活：點左邊隊伍列表或場上的角色選目標（綠框＋腳下綠圈；沒選就救最近的倒地者），技能列上方會顯示目標、誰在救、進度；先開即刻詠唱可以瞬發。被救的人按 `F` 起身，5 秒無敵。
- 衝刺會加速、防擊退會擋掉擊退；減傷／無敵／團隊減傷只檢查時機（傷害不致死；P2 地獄之火炎和 P4 十字火焰例外，沒有團隊減傷會倒地），結算會列出死刑與大範圍攻擊有沒有覆蓋、GCD 使用率、讀條被打斷次數。
- 極限技量表全隊共用，每 50 秒一格：坦克＝全隊減傷，補師 LB3＝全員復活，DPS＝大量傷害（演出）。
- 卡頓回報：「設定」的畫質下方有效能資訊（FPS、3D 繪圖呼叫、實際解析度、顯示卡），按「複製效能資訊」貼給開發者。

## 本機測試伺服器

```sh
npx wrangler dev   # 在 repo 最上層執行，http://127.0.0.1:8787
```

## 免費額度

Workers 免費方案的 Durable Objects 每天有 100,000 次請求，UTC 00:00 重置。

- 收到的 WebSocket 訊息每 20 則算 1 次請求。
- 房主每秒送 20 次畫面；隊員只在移動時送位置，每秒最多 15 次。
- 估算可玩時間：
  - 8 人：約每秒 4–6 次請求，每天約 4–7 小時連續練習。
  - 4 人：約每秒 2–3 次請求，每天約 9–14 小時。
- 超過額度當天會連不上（單人不受影響）。需要更多額度可以升級 Workers Paid（每月 5 美元）。
