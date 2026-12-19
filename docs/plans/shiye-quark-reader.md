# 拾页阅读界面移植夸克式体验

目标（用户 2026-12-19 指定）：阅读界面学习/移植夸克（Quark）阅读模式，明确要六项：
沉浸式自动隐藏工具条、底部快捷工具条、进度条与百分比、夜间/护眼一键切换、自动滚动翻页、边缘手势调亮度与字号。
用户选择「不用截图、按描述的夸克结构做」，因此**参考物是结构约定，不是某张截图**——每轮以可测行为为准。

保留：同时保留拾页既有的仿真翻页（curl）、三种翻页方式、主题与字号设置、阅读位置记忆。

## 轮次计划

| 轮 | 主题 | 状态 |
| --- | --- | --- |
| 1 | 沉浸式：工具条浮层 + 自动隐藏 + 点中间切换 | 完成 |
| 2 | 底部快捷工具条：目录/背景/字号/行距/翻页/亮度 | 待做 |
| 3 | 进度条与百分比（底部细线 + 可拖跳章） | 待做 |
| 4 | 夜间/护眼一键切换（含暖色遮罩与亮度层） | 待做 |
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
