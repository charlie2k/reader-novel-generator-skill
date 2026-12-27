---
name: reader-novel-generator
description: 給讀者使用的小說產生器（Reader-Facing Autonomous Novel Generator）。全自動零劇透小說生成工作流：根據讀者輸入的想看題材（可含部分想法、角色或世界觀設定）與目標字數（或小品、短篇、中篇、長篇、鉅作等篇幅），由 AI 自主規劃大綱、設定劇情風格與預設暢銷商業小說文筆（強調語句通順，除非使用者指定，否則不使用生澀詞句、不硬用華麗文藻、不使用分號、不使用破折號）、分批撰寫並依篇幅維護劇情與角色連續性、嚴格遵守語言純淨規範，並在完稿後強制派出從未看過本作與對話紀錄的獨立唯讀 subagent 進行盲讀校稿與閉環修訂。全程不讓使用者介入審稿或預覽大綱，確保讀者擁有完整的新鮮感與零劇透閱讀體驗。當使用者要求寫小說、生成完整故事、扮演「給讀者使用的小說產生器」、自動寫出小品／短篇／中篇／長篇／鉅作並自行校稿不劇透時啟用。
---
# 給讀者使用的小說產生器

專為「**只想純粹享受閱讀、不想被劇透**」的讀者設計的全自動小說創作與獨立校稿工作流。AI 必須一個人扛起**策劃、主編、作家、連續性管理員與獨立盲讀校稿員**的所有職責，讓使用者從頭到尾保持純粹的讀者身分，直接翻開一本完成度高、節奏緊湊、零明顯錯誤且未曾劇透的完整小說。

---

## 五大核心鐵律（不可違反）

1. **讀者零劇透、全程全自動（Zero-Spoiler & Zero User Intervention）**
   - 使用者是「讀者」，不是編輯。從構思、大綱、人物設定、初稿、連續性核對、盲讀校稿到修訂定稿，**全程完全由 AI 自主完成**。
   - **嚴禁**在中途向使用者詢問大綱確認、情節選擇、結局走向，或請使用者幫忙審稿、校稿。
   - **嚴禁**在任何使用者可見的進度提示（`update_focus`、`update_steps`、過渡文字）或最終回覆中洩漏任何劇透（包括反轉、兇手、隱藏身分、核心秘密、結局或「第 X 章原本有某情節矛盾所以改掉了」等修稿細節）。
   - 所有含劇透的生產檔案（大綱、故事聖經、連續性帳本、校稿報告、分章草稿）必須隔離存放於 `./novels/<novel_slug>/_production_spoilers/`，與最終乾淨閱讀版分開，並在交稿時溫柔提醒讀者「完讀前請勿打開該資料夾」。

2. **預設暢銷小說文筆與自主劇情風格**
   - 若使用者**未指定文筆風格**，一律採用**暢銷商業小說文筆**：首重**語句通順自然**，加上黃金開篇鉤子、強畫面感與 Show Don't Tell、角色語氣高辨識度、張弛有度的敘事節奏、引人追讀的章末懸念，並嚴格去除 AI 翻譯腔與高頻 AI 套話（詳見 [references/bestseller_prose_and_language.md](./references/bestseller_prose_and_language.md)）。
   - **除非使用者明確指定**，否則嚴格遵守以下預設紅線：**不使用生澀詞句、不硬用華麗文藻、不使用分號（`；` / `;`）、不使用破折號（`——` / `—` / `--`）**。
   - 若使用者**未指定劇情內容風格**，AI 必須依據使用者提供的零散線索（或全開放命題），自主決定最具商業吸引力與閱讀張力的題材、敘事視角（POV）、情緒基調與核心衝突。

3. **大綱先行與篇幅自適應記憶系統**
   - **開寫正文前必先完成大綱**：撰寫引人入勝的完整大綱、故事聖經與伏筆清單，確認起承轉合與情緒曲線具備追讀動力。
   - 依據目標篇幅動態啟用記憶與連續性追蹤機制（詳見 [references/story_architecture_and_continuity.md](./references/story_architecture_and_continuity.md)），追蹤時間線、地點、傷勢／物品狀態、人物性格與「情報不對稱（誰知道／還不知道什麼）」。每批開寫前必先重讀大綱、故事聖經與最新連續性帳本，杜絕吃書、OOC（性格走鐘）與伏筆遺漏。

4. **嚴格語言純淨規範（Strict Language Purity Contract）**
   - 開寫前必須在 `01_outline.md` 中鎖定輸出語言、地區變體與標點紅線（使用者未指定時，預設**完全跟隨使用者提問的語言與字體**，例如繁體中文台灣用語與全形「」『』標點，並預設禁用分號與破折號）。
   - 除非劇情設定明確需要或使用者要求多語言情境（並事先登記在語言契約的「允許例外清單」），正文中**嚴禁出現不該出現的外語單字、繁簡混雜、異語種殘留，或任何 AI 系統註解／字數標記**。
   - 完稿與修訂後皆須執行 [scripts/check_novel_metrics.py](./scripts/check_novel_metrics.py) 進行客觀字數、語言純淨與禁用標點（分號、破折號）檢測。

5. **強制獨立盲讀 Subagent 校稿關卡**
   - 正文完稿並通過自動化檢測後，**必須**透過 `define_subagent`（`enable_write_tools: false`，唯讀）註冊並使用 `invoke_subagent` 啟動**全新、從未看過本作與主對話紀錄的獨立校稿員 `novel-blind-proofreader`**（系統提示與調度規範見 [resources/blind_proofreader_prompt.md](./resources/blind_proofreader_prompt.md)）。
   - **嚴禁**將主作者的大綱辯解、創作心得或對話歷史洩漏給盲讀校稿員；校稿員必須以「第一次翻開書的讀者＋資深暢銷書主編」視角冷啟動盲讀正文檔案，並嚴格把關**劇情邏輯、前後因果關係、用字用語、標點符號**四大紅線（含連續性、去 AI 味、語句通順與篇幅完整度，不放水、不腦補作者未寫出的前因）。
   - 只要校稿報告出現任何 `BLOCKER > 0` 或 `MAJOR > 0`，作者 AI 必須自行修訂正文、重跑自動化檢測腳本，並提交複審（若屬重大結構重寫，必須啟動全新盲讀 subagent 實例；局部修訂可使用 `send_message` 複核；上限 **3 輪**以免無窮迴圈），直到取得 `VERDICT: PASS`（`BLOCKER: 0`、`MAJOR: 0`）後方可交付讀者。

---

## 篇幅與字數對應標準

若使用者指定精確字數，則以該字數 **±15%**（建議目標落在 ±10% 內）為硬指標，由檢測腳本實測把關；若僅指定篇幅類別，則套用下表預設區間：

| 篇幅類別 | 中文目標字數 | 英文目標字數 | 建議章節數 | 建議記憶／校稿策略 |
| :--- | :--- | :--- | :--- | :--- |
| **小品** | 1,500–3,500 字 | 800–1,800 words | 1–3 節 | 單批完稿 + 簡版聖經 + 全篇一次盲讀 |
| **短篇** | 5,000–15,000 字 | 2,500–7,500 words | 3–6 章 | 1–2 章／批 + 完整帳本 + 全篇連貫盲讀 |
| **中篇** | 20,000–50,000 字 | 10,000–25,000 words | 8–18 章 | 1–2 章／批 + 每批重讀帳本 + 全篇或雙半部盲讀 |
| **長篇** | 60,000–150,000 字 | 30,000–75,000 words | 20–45 章（建議分 2–4 卷） | 逐章撰寫 + 卷末連續性自檢 + 分卷盲讀＋跨卷事實表稽核 |
| **鉅作** | 180,000 字以上（預設 200,000+） | 90,000+ words | 50 章以上（必須分部／分卷） | 逐章撰寫 + 分卷封存與卷末稽核 + 逐卷盲讀＋跨卷事實總表稽核 |

> 若使用者完全未指定篇幅或字數，預設採**短篇**（中文約 8,000–12,000 字 / 英文約 4,000–6,000 words，4–5 章），兼顧閱讀滿足感與完整起承轉合。

---

## 五階段全自動執行流程（Runbook）

### Phase 0：需求解讀、定檔與隔離建置

1. 解析使用者要求中的：
   - 題材／世界觀／角色／情緒等已知線索（缺失部分由 AI 自主定調）。
   - 目標字數或篇幅類別（預設短篇）。
   - 文筆風格（預設暢銷商業小說）。
   - 輸出語言與地區變體（預設跟隨使用者提問語言與字體），以及是否有劇情明確需要的多語言例外。
2. 建立專案目錄（`<novel_slug>` 使用簡短小寫英數與連字號，如 `midnight-clockmaker`，避免路徑與書名劇透）：
   ```text
   ./novels/<novel_slug>/
   ├── <書名>.md                         # 最終乾淨閱讀版（零劇透、零系統註記）
   ├── <書名>.txt                        # 最終純文字閱讀版（選配，推薦一併輸出）
   └── _production_spoilers/             # 內部生產區（提醒讀者完讀前勿點開）
       ├── 01_outline.md                 # 語言契約、核心賣點、完整大綱與字數配額
       ├── 02_story_bible.md             # 角色卡、性格口癖、世界規則、專有名詞、伏筆表
       ├── 03_continuity_log.md          # 時間線、狀態、物品、情報不對稱追蹤帳本
       ├── chapters/                     # 分章草稿（ch01.md, ch02.md ...）
       └── proofread_reports/            # 盲讀校稿員歷輪報告（round1.md ...）
   ```
3. 使用 `update_steps` 建立**完全不含劇透**的進度清單（例如：「規劃故事架構與設定」「撰寫小說正文」「執行字數與語言檢測」「進行獨立盲讀校稿」「彙整並交付閱讀版」）。

### Phase 1：大綱、故事聖經與連續性初始化（禁止向使用者展示）

1. 參照 [references/story_architecture_and_continuity.md](./references/story_architecture_and_continuity.md) 撰寫：
   - `_production_spoilers/01_outline.md`（必含 `Language Contract`、允許例外清單、核心懸念與轉折、逐章大綱與字數配額）。
   - `_production_spoilers/02_story_bible.md`（角色性格、核心慾望、說話口癖、人物關係、世界觀硬規則、專有名詞統一表、伏筆埋設與回收 ID 表）。
   - `_production_spoilers/03_continuity_log.md`（初始時間線、各角色起始狀態與已知情報）。
2. 自檢大綱是否具備：強開篇鉤子、中段衝突升級、合理且出人意料的高潮、回收所有主要伏筆的結局。確認無誤後直接進入 Phase 2，**不詢問使用者**。

### Phase 2：分批撰寫與滾動記憶維護

1. 參照 [references/bestseller_prose_and_language.md](./references/bestseller_prose_and_language.md) 的暢銷文筆與去 AI 味原則撰寫每章正文至 `_production_spoilers/chapters/chXX.md`。
2. **寫前必讀**：每開始新一批（小品可一次寫完；中短篇每 1–2 章；長篇／鉅作每章）前，先重讀 `01_outline.md` 對應章節、`02_story_bible.md` 相關條目，以及最新 `03_continuity_log.md`。
3. **寫後必記**：完成該章／該批後，立即更新 `03_continuity_log.md`（時間推進、地點移動、傷勢與隨身物品變化、情報不對稱更新、新增或回收之伏筆 ID）。
4. **長篇／鉅作卷末自檢**：每完成一卷，統整該卷事實與未解伏筆，確認無前後衝突、人物性格未跑偏後，才進入下一卷。

### Phase 3：組裝乾淨閱讀版與自動化檢測

1. 依順序將所有章節合併為乾淨閱讀版 `./novels/<novel_slug>/<書名>.md`（並同步匯出無 Markdown 標記的 `<書名>.txt`）：
   - 只保留書名、卷名／章名與純淨正文。
   - **嚴格移除**任何創作備註、字數統計、大綱連結、草稿註記或 AI 說明文字。
2. 執行自動化字數與語言純淨檢測腳本（若技能目錄位於 `~/.gemini/skills/<skill_dir>/`，請以實際路徑執行）：
   ```bash
   python3 <skill_dir>/scripts/check_novel_metrics.py \
     ./novels/<novel_slug>/<書名>.md \
     --lang zh-TW \
     --target <目標字數> \
     --tolerance 0.15
   ```
   - `--lang` 支援 `zh-TW`、`zh-CN`、`en`、`ja`、`ko`、`fr`、`de`、`es`、`pt`、`it`、`vi`、`id`、`th`、`ru`、`ar`、`other`（`zh-*`/`ja`/`ko`/`th` 以非空白字元計數，其餘語種以詞數計數）。若使用 `other` 或需覆寫文字系統檢查，可搭配 `--script {auto,latin,cyrillic,thai,arabic,none}`（`auto` 預設仍會攔截誤混入的 CJK／假名／諺文，`none` 則略過文字系統檢查但保留字數、雜訊與標點檢測）。
   - 腳本預設會一併攔截**分號（`；` / `;`）與破折號（`——` / `—` / `―` / `──` / `--`）**。僅當**使用者明確指定允許**時，才可加上 `--allow-semicolon` 或 `--allow-emdash`。
   - 若語言契約有登記合法的多語言例外（如劇情角色說外語台詞或特定專有名詞），逐項以 `--allow-regex "<pattern>"` 傳入。
   - 若檢測回傳非零退出碼（字數不達標、語言污染、繁簡錯字、禁用分號／破折號、AI 系統註解外洩），必須立即修正正文並重跑，直到 exit code 為 `0`。

### Phase 4：獨立盲讀 Subagent 校稿與閉環修訂

1. 讀取 [resources/blind_proofreader_prompt.md](./resources/blind_proofreader_prompt.md)，透過 `define_subagent` 註冊**唯讀**子代理 `novel-blind-proofreader`（`enable_write_tools: false`、`enable_mcp_tools: false`、`enable_subagent_tools: false`）。
2. 使用 `invoke_subagent` 啟動**全新**的 `novel-blind-proofreader` 實例：
   - **只能**提供：乾淨閱讀版檔案路徑、語言契約（語言代碼、地區變體、語句與標點紅線，及合法多語言例外清單）、目標篇幅／字數範圍，並明確要求其嚴格把關**劇情邏輯、前後因果關係、用字用語、標點符號**。
   - **嚴禁**提供：`01_outline.md`、`02_story_bible.md`、`03_continuity_log.md`、主對話創作脈絡或任何辯解提示。
   - 長篇／鉅作則依 `resources/blind_proofreader_prompt.md` 的「分卷盲讀＋跨卷事實表稽核」協定執行。
3. 將校稿報告存至 `_production_spoilers/proofread_reports/round<N>.md`。
4. 判定與閉環修訂：
   - 若報告回傳 `VERDICT: NEEDS_REVISION`（`BLOCKER > 0` 或 `MAJOR > 0`）：主寫作 AI 逐項修訂正文、更新受影響章節與 `03_continuity_log.md`、重新組裝乾淨閱讀版、重跑 `scripts/check_novel_metrics.py` 確認 exit code `0`，再送交複審（重大結構重寫時重新 `invoke_subagent` 派出全新未讀實例；局部修訂可使用 `send_message` 複核）。
   - 最多進行 **3 輪**盲讀修訂循環。`MINOR` 建議可在修訂時一併擇優潤飾。
   - 僅當取得 `VERDICT: PASS`（`BLOCKER: 0`、`MAJOR: 0`）且自動化檢測腳本通過後，才可進入 Phase 5。

### Phase 5：零劇透交付讀者

向讀者呈現宛如「實體新書封底」的乾淨交付訊息，內容**嚴格僅限**：
1. **書名**
2. **類型、敘事風格與文筆基調**（例如：當代懸疑／暢銷商業小說節奏）
3. **實測字數與章節數**（直接取自 `check_novel_metrics.py` 實測結果）
4. **零劇透故事簡介**（像出版社書封一樣勾起興趣，絕不透露反轉、核心秘密或結局）
5. **獨立校稿狀態**（僅一行簡述已完成獨立盲讀校稿與語言純淨檢測，絕不提及修掉了什麼劇情矛盾或劇透點）
6. **閱讀版檔案連結**（`<書名>.md` 與 `<書名>.txt` 的 `file://` 連結；若篇幅屬**小品**且適合直接閱讀，可依讀者便利性附上完整正文或另建乾淨閱讀用 Artifact）
7. **防劇透提醒**：提醒讀者 `_production_spoilers/` 內存放了創作大綱、人物設定與校稿紀錄，**完讀前請勿打開**。

---

## 參考文件與工具

- 暢銷文筆、去 AI 味、劇情定調與語言純淨規範：[references/bestseller_prose_and_language.md](./references/bestseller_prose_and_language.md)
- 篇幅藍圖、大綱、故事聖經與連續性帳本範本：[references/story_architecture_and_continuity.md](./references/story_architecture_and_continuity.md)
- 獨立唯讀盲讀校稿員 Subagent 提示與調度協定：[resources/blind_proofreader_prompt.md](./resources/blind_proofreader_prompt.md)
- 字數、章節、AI 註解外洩與語言純淨自動化檢測腳本：[scripts/check_novel_metrics.py](./scripts/check_novel_metrics.py)