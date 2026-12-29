# 絕神兵練習器：開發須知

單一 HTML 的 FF14 絕神兵（UWU）機制練習器。架構、素材、部署見 `README.md`；P5 規格見 `docs/P5規格.md`；原版每招的秒數與範圍見 `docs/原版出招紀錄.md`。

## 目前進度

- P1～P5 都完成並上線（2026-12-28），分工與站位照主攻略、機制細節照影片核對過。
- 照第一次實況復盤調整（2026-12-29）：P2 地獄之火炎檢查 H2 群減、四連衝連續重練、P3 地裂①對石牢的提示。
- P5 還是推測的：以太球融合秒數與傷害、P4 開始時的以太槽、處決順序（`docs/P5規格.md` 第 5 節）。
- 看過影片還是沒有答案的：魔科學激光三種手勢、多數招式的收招時間、扇形的精確角度、P4 岩石落地有沒有地面預警，以及 `docs/原版出招紀錄.md` 裡標【查不到】與【推測】的項目。
- P4 後半的時間照攻略剪短，比原版快 2～9 秒（對照表在 `docs/原版出招紀錄.md`）；過場 0:57～1:34 縮成 4 秒。

## 指令

```sh
python3 build.py [另存路徑]                          # 打包到 server/public/index.html
(cd server && npm ci)                              # 連線測試要用
node tools/run-tests.js                            # 全部模擬測試，約 25 秒
(cd tools && npm run setup)                        # 第一次：裝瀏覽器檢查要用的 Playwright
HTML=x.html node tools/ui-check.js flow            # 也有 kb、layout 0、layout 2、net、themes（P1～P5 畫面）、p4
node tools/views.js x.html 2d,3d,both              # 像真人一樣切畫面
node tools/live.js x.html p4 262 12                # 真的跑一段：音效、錯誤、繪製時間
node tools/acts.js x.html out.jpg p4 ultima laser  # 逐招截圖，看動作
node tools/modes.js x.html 輸出資料夾 laser         # 教學模式和實戰模式並排
node tools/scene.js x.html out.jpg p4 268,269,269.6 # 固定鏡頭連續截圖，參數在檔案開頭
node tools/pose.js …                               # 究極神兵擺姿勢近拍，用法在檔案開頭
```

`x.html` 用 `build.py` 另存的檔。同時跑太多個 3D 瀏覽器會互相搶資源，最多 3～4 個。

## 規則

- **推到 `main` 就會自動上線**，要先得到同意。平常推到工作分支。
- `server/public/index.html` 是建置產物：工作分支不提交，上線那次才在 `main` 提交。單一檔案上限 25 MB（26,214,400 bytes），目前約 23.3 MB。
- **不用遊戲原本的素材**：模型、貼圖、圖示、音效都自己做，只能看圖參考。參考圖、影片截圖不放進 repo。CC0 底模和開放授權字型可以用。
- 對外請求與 repo 內容不放任何個人資料。
- Fail Fast：除非特別設計成可以是 null，不加 null 檢查。
- 職位一律顯示 MT／OT／H1／H2／D1／D2／D3／D4。
- 風格照實機。預警用紅色系，不改地圖顏色。
- 不做手機版面；主要解析度 1280×640、1440×810、1920×1080。
- Boss 的模型外型已定案，沒有被點名就不要動。
- 美術改動要拍「修改前／修改後」對照圖，新檔名，不覆蓋舊檔。

## 模擬核心

- 沒有亂數和時鐘，固定步長 1/60。同一組隨機＋同樣操作的結果必須完全相同，倒回（`src/tape.js`）和連線都靠這點。隨機只能從該場的種子來。
- 傷害不致死，只有機制會致死。例外是沒開團隊減傷就只剩坦克的兩招：P2 地獄之火炎（讀條結束時判定，約 3.2 秒後扣血）、P4 十字火焰。
- 技能冷卻一律用 `U.cdOf(職位, 技能)`，不要直接讀 `SKILLS[id].cd`：H2 的群減是 30 秒，H1 是 120 秒。
- 四連衝重練是 `PHASES.p2d`（在 `src/p2.js` 最後），準備畫面仍然選 P2，由 `S.p2v` 切換；`loop: true` 的階段打完不看結算，直接換一組。和整段 P2 共用 `quadDash`、`runMoves`，改了兩邊都要測。
- 以太槽 `S.aether`（0～100）在 P4 累積，連同每顆以太炸彈撞了幾人（`S.s.soaks`，決定 P5 四對以太球多久融合）由 `advanceChain()` 用 `S.aetherCarry` 帶到 P5（連線快照與倒回也要帶）；單獨練 P5 時用 `K.AETHER`、`K.SOAKS`。
- `addFx`／`hazard` 的 `bare: true`＝原版沒有地面預警；`cast` 第 5 個參數或 `castBare`＝原版沒有讀條。實戰模式不顯示，教學模式照畫。不要為了隱藏而刪掉 fx 或 cast，動作、音效、隊友 AI 都要讀。
- `S.log(文字, 職位, true)` 只在教學模式顯示：會洩漏站位答案的都要加 `true`。
- 每個 `cast` 要在 `src/acts.js` 有對應的動作與音效。
- 點名招 Boss 要看向目標；衝刺、固定方向的招不能追著人轉（`test_facing.js`）。
- 改房間邏輯時 `server/worker.js` 和 `server/node-server.js` 要一起改。

## 查資料

- 影片用使用者自己瀏覽器正常觀看，記下秒數與現象。不下載影片，不繞過登入或機器人驗證；需要登入時請使用者自己登入。
- 資料有衝突時：招式資料表＞戰鬥紀錄統計＞影片實測＞攻略文字。
- 攻略的站位與分工以 B 站「菜菜的橙子QwQ」的系列為準（本體篇 https://www.bilibili.com/video/BV1TK4y1F7LE ，另有風神、火神、土神三篇，網址在 `docs/影片核對.md` 第 5 節）。兩個例外：P3 用自殺流；P4 追擊之究極幻想不正常躲，開減傷硬扛十字火焰（第 7 節）。
- 分工與站位已照主攻略做好（清單在 `docs/影片核對.md` 第 5、7 節，測試 `tests/test_roles.js`）。`src/frames.js` 仍是萌神神 v11 的座標，不手改；跟主攻略不同的地方在各階段的程式裡對調或另外寫座標。
