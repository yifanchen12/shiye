# 拾页阅读界面移植夸克式体验

目标（用户 2026-12-19 指定）：阅读界面学习/移植夸克（Quark）阅读模式，明确要六项：
沉浸式自动隐藏工具条、底部快捷工具条、进度条与百分比、夜间/护眼一键切换、自动滚动翻页、边缘手势调亮度与字号。
用户选择「不用截图、按描述的夸克结构做」，因此**参考物是结构约定，不是某张截图**——每轮以可测行为为准。

保留：同时保留拾页既有的仿真翻页（curl）、三种翻页方式、主题与字号设置、阅读位置记忆。

## 轮次计划

| 轮 | 主题 | 状态 |
| --- | --- | --- |
| 1 | 沉浸式：工具条浮层 + 自动隐藏 + 点中间切换 | 完成 |
| 2 | 底部快捷工具条：目录/背景/字号/行距/翻页/亮度 | 完成（亮度并入第 4 轮） |
| 3 | 进度条与百分比（底部细线 + 可拖跳章） | 完成 |
| 4 | 夜间/护眼一键切换 + 亮度调光层 | 完成 |
| 5 | 自动滚动/自动翻页 | 待做 |
| 6 | 边缘手势调亮度/字号 + 终审归档 | 待做 |

## 第 1 轮：沉浸式工具条

改前（`style.css`/`reader.js`）：`.reader-header`/`.reader-footer` 是 `#reader` 纵向 flex 的**文档流子元素**（54px / 49px 高），
正文区只能吃剩下的高度；工具条常驻不隐藏；点屏幕中间是「打开设置面板」。

改动：
- `mobile/src/shell.css`：两条工具条改 `position:absolute` 浮层（各自带 `env(safe-area-inset-*)` 与纸色渐变 + `blur(10px)`），
  正文区因此吃满整屏（stage 高度 = 视口高度）；`.chrome-hidden` 状态下 header `translateY(-106%)`、footer `translateY(106%)`、
  `opacity:0`、`pointer-events:none`，过渡 260ms，`prefers-reduced-motion` 下取消过渡。
- `mobile/src/reader.js`：新增 `toggleChrome(force)`——切换 `.chrome-hidden`、同时把两条工具条设为 `inert`（隐藏时不可聚焦）、
  显示后 3.2s 无操作自动隐藏（面板打开时不隐藏）；点屏幕中间改为**切换工具条**（原先是直接开设置）；
  `panel(which)` 打开时强制显示工具条；打开书时先显示、2.6s 后淡出；关闭阅读时清掉定时器。
- `mobile/tools/reader-probe.html`：新增 `chrome-immersive` 相位（初始 / 空闲 3.2s / 点中间 / 再点一次，各记录一次）；
  修掉探针自身一个坑——`clearLibrary()` 手写建表只有 `books`/`texts`，导致 `getSetting('reader')` 报
  「One of the specified object stores was not found」，阅读器根本打不开；改为删库让 `storage.js` 自己建全四个 store。

实测（探针，390×780）：
- 初始：`chromeHidden=false`、header `transform=none opacity=1`、`stageH=780 = viewportH`（改前正文区只有 780-54-49=677）；
- 空闲 3.2s：`chromeHidden=true`、`headerInert=true`、`transform=matrix(1,0,0,1,0,-57.24)`、`opacity=0`；
- 点屏幕中间：工具条回来（`hidden=false`、`inert=false`、`transform=none`）；
- 再点一次：又隐藏。
- 分页随之从 14 页变为 12 页（正文区变高、每页容纳更多字），属预期。

截图（隐藏态）：满屏正文、无上下栏、无遮挡。

边界：工具条隐藏时正文最上/最下几行会被浮起的栏短暂覆盖（夸克同款取舍），未做「为工具条预留内边距」；
`inert` 依赖 Chromium 102+，未在旧内核上验证。

## 第 2 轮：底部快捷工具条

改前：底栏只有 `← 目录 [百分比] →` 四项，改字号/行距/背景都要先进 `Aa 设置` 面板再翻找。

改动：
- `mobile/src/reader.js`：底栏重构为「百分比一行 + 快捷工具一行」——两端保留翻页箭头，中间五个直达入口：
  目录、字号、行距、翻页、背景（字形 ☰ / A / ≡ / ⇄ / ◐，不用图标库以免多一份维护）。
  点击行为：目录直接开目录抽屉；其余四个打开设置面板并**滚到对应区块**、加 1.2s 的 `.panel-focus` 描边提示；
  新增 `focusSetting(kind)` 做区块映射（`#font-size` / `#line-height` / `.reading-modes` / `.theme-options`）。
- `mobile/src/shell.css`：`.reader-footer` 改纵向两行（`height:auto;min-height:52px`），
  `.quick-tools` 两端对齐；工具钮 44×46、图标 15px、文字 9px，箭头 38×46（都 ≥44 高）；
  悬浮/按下用 `color-mix` 的墨色叠加，不改背景色相。
- `mobile/tools/reader-probe.html`：新增 `quick-tools` 相位（数量/尺寸、点「字号」「背景」后的面板与焦点）与 `bar` 相位
  （每 900ms 检查一次，工具条自动隐藏就点一下中间，把栏保持在屏上以便截图）。

实测（探针，390×700）：7 个按钮——`←` 38×46、`☰目录` 44×46、`A字号` 44×46、`≡行距` 44×46、`⇄翻页` 44×46、`◐背景` 44×46、`→` 38×46；
点「字号」→ 设置面板 `open=true`、工具条保持可见（`chromeHidden=false`）、焦点区块 `setting-line panel-focus`、字号滑块 242×32；
点「背景」→ 焦点区块切到 `theme-options panel-focus`、色块仍是 44×44。
截图确认底栏为「百分比 + ← 目录 字号 行距 翻页 背景 →」，浮在正文之上，纸色渐变过渡自然。

边界：亮度按钮本轮**没有加入**——亮度需要真正的调光层，放到第 4 轮和夜间一起做，避免出现点了没反应的按钮。

## 第 3 轮：贴底进度线与跳章

新增 `mobile/src/reader.js`：
- 阅读器末尾加一条 `.reader-progress`（`role="slider"`、可聚焦、18px 触区、贴底、避开安全区）；
- `bindProgress()`：`pointerdown/move/up` 拖动时实时画填充与百分比气泡，松手后把 `offset` 换算成全书比例并 `layout()` 跳转；
  `ArrowLeft/ArrowRight` 每次 ±1%（键盘可达）；`updatePosition()` 每次更新都会同步线条与 `aria-valuenow`。
- `mobile/src/shell.css`：3px 细线 + 墨色 40% 填充、拖动时显示深色百分比气泡（默认透明）、
  拖动期间关掉宽度过渡避免拖影；焦点环只画在已读段（否则会给 18px 的整条触区加一个空框，实测截图里很怪）。

实测（探针 `progress` 相位，390×700）：
- 初始 `pos=0% · 1/53章`、`aria-valuenow=0`、`fill=0.0%`；
- 按下并拖到 70%：`aria=70`、`fill=70.0%`、气泡 `70%`；
- 松手：跳到 **`70% · 17/53章`**（章节号与百分比同时前进）；
- 键盘 `ArrowRight`：`72% · 19/53章`（1% 跨度在这本 53 章的样书里跨了 2 章，属比例换算正常）。

截图确认：进度线贴在正文底部，已读段深、未读段浅；焦点环只包住已读段。

边界：拖动跳转是"松手才重排"，拖动中不会预渲染目标页（大字体重排较慢时会有一次停顿）；
跨章粒度取决于全书字符比例，长书里 1% 可能跨多章（本轮实测即如此），未做按章吸附。

## 第 4 轮：夜间一键 + 真实亮度

改动：
- `reader.js` 顶栏加「☾ 夜间」钮（`aria-pressed` 跟随当前主题）：当前不是夜间就切到 `night` 主题，
  是夜间就回到**上一个浅色主题**（新增 `lastLightTheme` 记住它），不再是"点两次才回来"的死胡同。
- 底栏第 6 个快捷入口「◑ 亮度」：点开一条**胶囊形滑杆弹层**（☀ + range 15–100 + 数值），
  拖动实时改 `.reader-dim` 遮罩不透明度 `--dim = (100-亮度)/100 × 0.62`，`change` 时写入设置持久化；
  关闭工具条时弹层自动收起。
- `.reader-dim` 是 `pointer-events:none` 的调光层（z-index 4，压在正文上、工具条下），不是给背景换色——
  所以夜间与亮度可以叠加。
- 320px 收窄适配：快捷栏 8 个按钮（← 目录 字号 行距 翻页 背景 亮度 →）常规 44px 会溢出，新增
  `@media(max-width:370px)` 把按钮压到 36px、箭头 30px、字号 8px。

实测（探针 `night-bright`，320×640 与 390×700 两份）：
- 初始 `themeNight=false paper=#f5f1e8 dimOpacity=0`；点夜间 → `themeNight=true paper=#191919`；再点 → 回到 `#f5f1e8`；
- 亮度弹层 `popHidden=false`，滑杆拉到 45 → **`dimOpacity=0.341`**（=55/100×0.62，公式吻合）；
- 320px：顶栏 `overflow=0`（按钮 60/54/63 ×44）；快捷栏 8 钮宽 `30,36×6,30`、**`rowOverflow=0 rowWidth=304`**（收窄前溢出）。
- 截图（亮度 45、浅色主题）：整屏被压暗到灰调，正文与纸色仍然同色相。

边界：调光层只是视觉压暗，不控制真实屏幕背光（Web 容器做不到）；亮度与主题分开存，
夜间模式默认沿用整套 night 主题的配色而非"压暗纸色"。
