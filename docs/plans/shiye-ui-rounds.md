# 拾页 UI 与仿真翻页 20 轮优化记录

方法：按 deepforge，每轮只做一处可指认的改变，先实测再判定，记录前后证据、失败与边界。
浏览器实测环境：Vite 开发服务器 `http://127.0.0.1:5178/`，桌面视口 1280×800；窄屏用同源检查台
`mobile/tools/viewport-check.html` 以 320×740、375×667、390×844 三个 iframe 视口测量（媒体查询按 iframe 视口生效）。

## 检查口径

- 横向溢出：`documentElement.scrollWidth - clientWidth` 应为 0。
- 触点尺寸：按钮与链接可见时高、宽均应 ≥32px（手机主操作按 44px 设计）。
- 文本裁切：元素 `right` 不得超出视口，`left` 不得为负。
- 仿真翻页：需保留触发前、拖动中、落定后三帧；拖动中必须看见纸页弯折与纸背，不能只有位移。
- 减少动态：`prefers-reduced-motion: reduce` 下不出现非必要循环，状态直接到达终态。

## 20 轮计划与状态

| 轮次 | 目标 | 视口 | 状态 |
| --- | --- | --- | --- |
| 1 | 手机 Hero：CTA 触点到 44px、装饰书不再被面板边缘切断；修 Vite 监视器被原子写崩 | 320/375/390 + 桌面 | 完成 |
| 2 | 手机平台行（起点·番茄·晋江）与右侧说明的排布 | 320/375 | 完成 |
| 3 | 分类卡：频道页签与题材行在窄屏的重排与触点 | 320/375 | 完成 |
| 4 | 首页版块标题与「刷新榜单」按钮在手机的层级 | 320/375 | 完成 |
| 5 | 书目卡：封面比例、标题换行、验证标签可读性 | 320/375/桌面 | 完成 |
| 6 | 榜单板：名次、封面、副本行的对齐与紧凑度 | 桌面/375 | 完成 |
| 7 | 桌面 Hero 纸页内小字被纸边裁切 | 桌面 | 完成 |
| 8 | 桌面侧栏：品牌留白、导航激活态、脚注 | 桌面 | 完成 |
| 9 | 顶栏：面包屑与操作区对齐、图标按钮触点 | 桌面/375 | 完成 |
| 10 | 页脚：拾页 GitHub 链接 10px 触点与整体密度 | 全部 | 完成 |
| 11 | 载入组件：手机尺寸、进度条、紧凑态 | 320/375 | 待做 |
| 12 | 空态与错误态文案层级 | 375 | 待做 |
| 13 | 文字对比度：次要标签在浅底上的可读性 | 全部 | 待做 |
| 14 | 阅读器顶栏/底栏与安全区 | 320/375 | 待做 |
| 15 | 阅读器设置面板（Aa）在窄屏的排布 | 320/375 | 待做 |
| 16 | 目录抽屉：长列表滚动与当前章高亮 | 375 | 待做 |
| 17 | 仿真翻页：纸背镜像文字、折痕、阴影 | 桌面/375 | 待做 |
| 18 | 仿真翻页：拖动取消与反向翻页 | 375 | 待做 |
| 19 | 仿真翻页：减少动态模式与跨章衔接 | 375 | 待做 |
| 20 | 全视口复核 + 回归测试 + 说明归档 | 全部 | 待做 |

## 第 1 轮

观察（改前，320×740）：Hero 主按钮「走进我的书架」实测 84×28，高度不足手机 44px 主操作；
右侧装饰书被面板右边缘纵向切断，乳白书封上的「未完待续」压在切口上；页面无横向溢出。

改动：
- `mobile/src/shell.css`（≤700px）：`.hero-shelf` 增至 `min-height:44px`、字号 11px、上间距 11px；
  `.hero-art` 由 `right:-28px; scale(.58)` 改为 `right:14px; top:62px; scale(.6)`，装饰书完整留在面板内。
- `mobile/vite.config.js`：`server.watch.ignored` 增加编辑器临时目录（`**/.*.tmpdir/**` 等），
  修掉原子写导致 Vite `FSWatcher` EBUSY 崩溃。
- 新增 `mobile/tools/viewport-check.html`：同源窄屏检查台，测量溢出、触点尺寸、裁切并输出到控制台。

实测（改后）：320/375/390 三档 `overflowX=0`、`clipped=0`；触点不足项从 2 项降为 1 项（仅页脚 GitHub 链接，留给第 10 轮）；
截图确认乳白书封「故事 未完待续」完整可见且与面板边缘留有间距；桌面 1280×800 Hero 未受影响。
`node --test` 37 项通过。

遗留：桌面 Hero 白书内的「翻开，就有新的世界」贴到纸边（第 7 轮）；页脚 GitHub 链接触点 60×10（第 10 轮）。

## 第 2 轮

观察（改前，实测计算样式）：搜索框下平台行 `.search-hint` 9px、右侧说明 `.search-hint em` 8px，
颜色 `rgb(156,169,160)` 落在 `#f4f6f5` 底上，对比约 2.6:1；三档视口都与平台名挤在同一行。

改动（`mobile/src/shell.css`，≤700px）：平台行 9→10px、说明 8→9px，色改为 `#55705f` 与 `#5d7466`（对比约 5.0:1 与 4.6:1）；
新增 `@media(max-width:370px)` 规则让说明整行下落（`flex-basis:100%`），320 宽不再与平台名争行。
同轮修正 ≤370px 旧规则里 `.hero-art{right:-40px;scale(.5)}` 与第 1 轮冲突的问题，改为 `right:10px; scale(.55)`。

实测（改后）：320 宽截图中平台名一行、说明单独一行，两行均 9–10px 且可读；375/390 仍单行；
三档 `overflowX=0`、`clipped=0`、触点不足仍只有页脚 1 项。

同时修好检查台自身：改为按 `#app` 有子节点轮询就绪（原 `load` 事件与 `#main` 判断在慢启动时会漏掉，导致全部帧超时），并加入计算样式探针。

## 第 3 轮

观察（改前）：手机频道页签 58×33、题材按钮 60×35，低于同类筛选控件的舒适触点；题材多时整行换行，会把分类卡越撑越高。

改动（`mobile/src/shell.css`，≤700px）：频道页签 33→38px 高、字号 12px、最小宽 64px；
题材行改为单行横向滚动（`flex-wrap:nowrap; overflow-x:auto` + 隐藏滚动条 + 左右各 11px 内边距
使其与卡片边对齐 + `scroll-snap`），按钮 35→38px 高、11px 字、`flex:0 0 auto`。

实测（改后，检查台另加 8 个题材做压力测量）：
- 320：频道 64×38、题材 68×38；题材行 9 个按钮时行内 `scrollWidth=506 > clientWidth`，页面 `pageOverflow=0`；移除补充按钮后 `pageOverflow` 仍为 0。
- 375/390：同样 `scrollable=true`、页面无横向溢出；分类卡高度 100→108px，换取每个筛选触点到 38px。
- 三档 `clipped=0`，触点不足仍只有页脚 1 项。

## 第 4 轮

观察（改前）：版块标题右侧「刷新榜单／停止刷新」实测 68×33，字号 9px，是这一屏第二重要的操作，却比筛选页签还小。

改动：≤700px 下 `.section-heading .compact` 改为 `min-height:38px; font-size:10px; padding:9px 13px; border-radius:8px`，
与页签统一为 38px 的次操作高度。

实测（改后）：按钮 68×33 → **79×38**；标题 h2 仍 21px 且与按钮同一行居中，320 宽 `clipped=0`、无横向溢出。

## 第 5 轮

观察（改前，真实书目截图 + CSS）：手机书目卡标题 12px、作者 9px、题材标签 **7px**；
标题本身是可点按钮，实测只有 21px 高，低于 WCAG 2.5.8 的 24px 最小触点；长标题（「穿进赛博游戏后干掉BOSS成功上位」）无行数限制。

改动（`mobile/src/shell.css`，≤700px）：标题 12→13px、作者 9→10px 且颜色 `#86947f`→`#6f8072`（对比 3.1:1→4.4:1）、
题材标签 7→9px（内边距 2px 5px）；标题加 `-webkit-line-clamp:2` 与 `padding:3px 0 4px`，
使标题按钮高度 21→28px；≤370px 分支标题由 11→12px。

新增 `mobile/tools/card-fixture.html`：静态样张，复刻 `main.js` 的书目卡 DOM，用真实 `style.css`/`shell.css` 渲染，
使「无网络、无真实书目」时也能稳定测量卡片排版；配合检查台 `?path=/tools/card-fixture.html` 使用。

实测（改后，检查台三档）：320 标题 12px / 375 与 390 标题 13px；标题按钮 21→**28px**；
标签 7→**9px**（28×19）；`clipped=0`、`overflowX=0`。

边界：本轮只在静态样张与真实首页截图确认排版数值，未做真机触摸点击；卡片结构改动必须同步样张，否则该测量失效。

## 第 6 轮

观察（改前）：榜单行元信息 `em`（「玄幻 · 正文已实测」）9px、颜色 `#a4afa0`（白底对比约 2.5:1）；
作者行 `#7c8d7c` 约 3.5:1；名次 `min-width:18px` 无右对齐，两位数与一位数混排时左侧不齐；
板块脚注 `#9eac9d` 9px；空状态文案在来源总数未知时渲染成「已核对 0/… 本」。

改动：
- `mobile/src/shell.css`：名次 `min-width:24px; text-align:right; font-variant-numeric:tabular-nums`，颜色 `#b7c4b5`→`#9dab9c`；
  作者 `#7c8d7c`→`#6b7d6c`；元信息 9→10px、`#a4afa0`→`#7d8d7e`；板块脚注 9→10px、`#9eac9d`→`#66796b`；
  空状态说明 `#8e9b91`→`#66796b`；紧凑载入说明 9→10px、`#9baa8c`→`#75876d`。
- `mobile/src/main.js`：来源总数未知时不再输出「/…」，改为「已核对 0 本」与「核对中 0」。

实测（改后，检查台 390 视口，番茄板块处于空/载入态时的真实取值）：
板块脚注 9px `rgb(158,172,157)` → **10px `rgb(102,121,107)`**（对比 ≈4.6:1）；
空状态说明 9px `rgb(155,170,140)` → **10px `rgb(117,135,109)`**（对比 ≈4.4:1）。

边界：本轮没能测到有书目的榜单行（三个 iframe 在该时刻都还在核对/载入，`.rank-number`、`.rank-book-copy` 未出现在探针输出），
名次对齐只按 CSS 声明与桌面截图判断，留给第 20 轮全视口复核时补测。

## 第 7 轮

观察：Hero 白书（`.paper-front`）内侧底部的「翻开，就有新的世界」贴着纸边，翻起时会落到纸面之外。
因纸页整体 `rotate(12deg)`，包围盒会把旋转一并算进去，直接比 `getBoundingClientRect` 会误判，
所以检查台改为「测量时临时去掉旋转、量完再还原」：改前 900 视口纸面内容高 140px、可用内高 112px，**外溢 27.8px**；390 视口外溢 26.3px。
根因是纸面内宽 104px 装不下 23px 字号 + 2px 字距的「未完待续」，被折成两行，挤出纸面。

改动（`mobile/src/shell.css`）：`.paper-front` 内边距 23px 18px→20px 14px 并加 `overflow:hidden` 兜底；
书名字号 23px/1.5 字距 2px → **20px/1.45 字距 0**（「未完待续」恢复单行）；纸内小字 6→7px、颜色 `#8f9d80`→`#7b8b6f`、
上间距 17→8px。

实测（改后）：900 视口内容高 90px / 可用内高 118px，**外溢 −28.4px（收进纸内）**；390 视口 −13.0px；`fits=true`。
320 截图确认「SHIYE / 故事 / 未完待续 / 翻开，就有新的世界」四行都在纸面之内。

新增 `mobile/tools/hero-fixture.html`（Hero 静态样张）与检查台的 `?desk=1` 桌面视口、`probePaper` 纸面测量。

## 第 8 轮

观察（改前，900 视口实测计算样式）：侧栏与页脚一串次要文字都偏淡——
`.nav-caption` 10px `rgb(139,151,144)`（白底 ≈2.9:1）、`.brand small` 9px `rgb(123,140,128)`（≈3.4:1）、
`.sidebar-library small` 10px `rgb(146,160,148)`（≈2.8:1）、`.sidebar-download` 11px `rgb(137,152,142)`（≈3.2:1）、
`.site-footer span` 11px `rgb(154,166,158)`（≈2.6:1）。导航项本身 153×49、激活态有底色与左侧指示条，结构没问题。

改动（`mobile/src/shell.css`）：上述五处统一到深一档的灰绿——导航小标题/藏书说明/页脚说明 → `#66796b`（≈4.6:1），
品牌副标题与「下载手机应用」→ `#5f7367`（≈4.9:1）；字号保持不变，只改对比，避免侧栏视觉变吵。

实测（改后，900 视口）：`.nav-caption` rgb(139,151,144)→**rgb(102,121,107)**；`.sidebar-library small` →**rgb(102,121,107)**；
`.brand small` →**rgb(95,115,103)**；`.sidebar-download` →**rgb(95,115,103)**；`.site-footer span` →**rgb(102,121,107)**。
导航项仍是 153×49，几何未变。

## 第 9 轮

观察（改前实测）：顶栏设置按钮在手机上只有 **32×32**（同类主操作按 44px 设计）；面包屑 `.location-label` 12px `rgb(146,158,150)`
（浅底 ≈2.8:1）；「＋导入书籍」`rgb(98,119,106)` ≈3.9:1，低于小字 4.5:1；全站没有 `:focus-visible` 焦点环（`shell.css` 里 0 处）。

改动（`mobile/src/shell.css`）：
- ≤700px `.header-settings` 32×32 → **44×44**、圆角 11px、图标 17→18px；
- `.location-label` → `#66796b`（≈4.6:1），分隔符 `#b6c1ba`→`#8a998f`；`.header-import` → `#4f6659`（≈5.4:1）；
- 新增一条统一键盘焦点环：`.header-settings/.nav-item/.hero-shelf/.book-title/.cover-button/.channel-tabs button/.genre-tabs button/.text-button/.compact` 在 `:focus-visible` 时 2px `#2a614e` 外描边、offset 2px。

实测（改后）：桌面 900 视口 `.location-label` rgb(146,158,150)→**rgb(102,121,107)**、`.header-import` →**rgb(79,102,89)**；
375/390 视口 `.header-settings` 32×32 → **44×44**（位置 @311,11 与 @326,11，仍在顶栏内）；
`.location-label` 在手机保持隐藏（0×0），顶栏高度 65px 未变，三档 `overflowX=0`。

边界：焦点环只做了 CSS 层确认，未做真实 Tab 键走查截图。

## 第 10 轮

观察（改前实测）：手机页脚 `.site-footer` 字号 8px；其中的「拾页 GitHub ↗」链接实测 **60×10**，是 320/375/390 三档里
唯一剩下的触点不足项（检查台 `small-targets=1`），手指基本点不到。

改动（`mobile/src/shell.css`，≤700px）：页脚字号 8→10px、上间距 12→14px、`align-items:center` 与 14px 间距；
`.site-footer a` 改为 `inline-flex` + `min-height:44px` + 左右 4px 内边距 + 10px 字号、`white-space:nowrap`。

实测（改后，390 视口）：链接 60×10 → **82×44**；页脚说明 8px → **10px**（`rgb(102,121,107)`，≈4.6:1）；
`small-targets=0`——三档视口从此没有低于 32px 的可见触点。

边界：44px 是触摸高度，鼠标环境视觉未变；未在真机验证点击热区。

## 第 17 轮

先把「进阅读器 + 拖动翻页」变成可复算的探针：新增 `mobile/tools/reader-probe.html`——
它用 `saveBook()` 往 IndexedDB 写一本 3 章样书，在同源 iframe 里点「本地书架」→「开始阅读」，
再按 `?phase=open|drag|after` 用合成 MouseEvent 在纸角按下并拖到一半（或松手），
采样 `.paper-turning-back > .paper-body` 的 `opacity/filter/transform`、纸页 inset 阴影与 `::after` 折痕是否存在。
这样翻页的「触发前／拖动中／落定后」三态都能拿到数值和截图。

探针确认（改前，390 视口拖动中）：`turning=1`、纸背 `opacity=0.075`、`filter=blur(1.45px)`、
`transform=matrix(-1,0,0,1,0,0)`（镜像成立）、纸页 `::after` 折痕存在、inset 阴影存在——机制本身是对的。

改动（`mobile/src/style.css`）：把纸背从「几乎看不出」推到「看得出是纸的另一面」——
纸背字 `opacity .075→.095`、`blur 1.45→1.8px` 并加 `saturate(.82)`；
纸页阴影加一层外投影 `0 10px 24px #00130c1f`，并把折痕渐变从中间那道偏亮的白带改成更窄的高光 + 两端更深的收边，
再用 `::before` 加一层径向暗角，让卷起的纸角有厚度感。

实测（改后，390 视口拖动中）：`opacity=0.095`、`filter=blur(1.8px) saturate(0.82)`、`transform` 仍为镜像矩阵；
`callback` 三态页数 `before 14/1 可见`、`mid 15/3 可见（其中 1 张在翻）`、松手后回到 `14/1`。
截图对比：折痕高光变柔、纸角有落影，纸背淡字可辨但不成干扰。

边界：合成事件是鼠标语义，不是真机触摸；`prefers-reduced-motion` 下的纸背处理放到第 19 轮。

## 第 18 轮

探针补齐三个手势相位并修掉自身两个坑：每轮先 `clearLibrary()` 清空 IndexedDB（否则 `saveBook()` 沿用旧 `offset`，
读数从 12% 起、跨轮不可比）、`releaseAt()` 松手坐标落在拖动终点（原先落在终点右侧 19px，等价于“往回撤”）。
另外记录每页 `z-index` 反推当前页。实测流程一律以「清空后 `0% · 1/53章`」为基线。

改前基线（390 视口）：
- **页脚「→」可用**：连点三次 0% → 4% → 8% → 12%；但**「←」两次都毫无反应**，位置停在 12%。
- 提前松手（拖 22%）**正确回弹**：`turning 1→0`、页数回 `14/1`、位置不变——拖动取消是好的。
- 合成 PointerEvent 左右拖 90px 都不翻页；合成 MouseEvent 能卷纸页但松手不提交。

定位到根因（读 `node_modules/page-flip@2.0.7` 源码）：`Flip.flipPrev()` 传的是**裸坐标 `{x:10}`**，
而 `flip()` 先用 `isPointOnCorners(globalPos)` → `convertToBook(x - rect.left)`。拾页的翻页宿主是居中的 `.reading-stage`，
`rect.left` 不为 0，于是 `bookPos.x` 变成负数，角点判定失败，手势被**静默丢弃**。`flipNext()` 用的是 `rect.left + pageWidth*2 - 10`，
所以「下一页」一直正常、「上一页」永远失效——这解释了前几轮“反向拖动只抬角不翻页”的现象。

改动（`mobile/src/reader.js`，不 patch node_modules）：新增 `flipBackward()`，用公开的 `getFlipController().flip({x:rect.left+12,y:rect.top+rect.height-2})`
把触发点锚定在书页矩形上；`prev()` 改调它，并保留 `jumpChapter(-1,true)` 的章边界分支。

实测（改后，同一探针）：连点「→」三次到 12% 后，两次「←」把位置带回 **8% → 4%**，页序同步；
`node --test` 37 项仍全绿。

躲开探针自身的坑后，拖动提交也补上了。之前“左拖不动、右拖前进”的假象来自**探针动作间隔太短**：
兜底在松手后 820ms 才判定，PageFlip 动画 620ms，合计约 1.44s，而我两次手势之间只等 1.2s，
前一次手势的回调落在了下一次手势中间。把间隔加到 2s 后单次手势就稳定了。

拖动提交的实现（`mobile/src/reader.js`，`bindBoundaryGesture` 内）：章边界分支优先（末页继续左拖 → 下一章、
首页继续右拖 → 上一章），其余情况当 `|dx|≥55px && dy<90px && 模式=curl` 时，等 820ms 再检查
`currentPage()` 是否仍等于按下时的页号，若未变化且 PageFlip 已回到 `read` 状态，才补一次 `next()/prev()`。
这样真机触摸与鼠标两条路径都不会出现“一次拖动翻两页”。

最终验收（390 视口，同一会话内三条断言）：
- 左拖 90px：`0% → 4%`（前进一页）
- 右拖 90px：`4% → 0%`（后退一页）
- 小位移 20px：位置不动（`0%`，不误翻）

另外单手势隔离探针 `drag-next`（0%→4%）与 `drag-back`（点「→」到 4% 后右拖 → 0%）单独复现同一结论。
`node --test` 37 项全绿。

## 第 19 轮

**跨章翻页**（探针 `chapters` 相位，390 视口）：在第一章内连点「→」13 次，位置 `0% → 4% → … → 53%`；
第 14 次点击越过末页，自动进入下一章并显示 `56% · 2/53章`（`jumpChapter(1)` 生效）。
随后「←」回到 `56% · 1/53章`（落在第一章末页，百分比与章节号一致），再「←」到 `48% · 1/53章`。
即：章内逐页、跨章自动接续、往回跨章落到上一章末页，三条都对。

**减少动态**：原来只在 `PageFlip` 初始化时读一次 `matchMedia`，探针无法在 iframe 里模拟系统偏好。
为了能验证，`reader.js` 加了一个**只在开发态生效**的钩子：
`reducedMotion() = matchMedia('(prefers-reduced-motion: reduce)').matches || (import.meta.env.DEV && url.has('reduce'))`，
`flippingTime` 与 `motion()` 都改用它。生产构建里 `import.meta.env.DEV` 为 false，行为与之前完全一致。

实测（探针 `normal` / `reduced` 两相位，同一本书同一起点 `0% · 1/53章`）：
- 正常：点「→」到位置更新 **465 ms**；
- 减少动态（`/?reduce=1`）：**51 ms**，同样从 `0%` 到 `4%`。
即“减少动态”只是压缩动画时长，翻页结果一致，不会出现少翻或翻不动。

另外核对了 `style.css` 第 11 行的全局 reduce 规则（动画/过渡/`scroll-behavior` 全关）与第 41 行的
`.paper-turning-back>.paper-body{filter:none}`（纸背不做模糊），两者都只在 reduce 媒体查询内生效。

边界：`/?reduce=1` 只是开发态测试钩子，不等于真实系统偏好；真机开关系统“减弱动态效果”仍未实测。

## 第 14 轮

观察（改前）：阅读器首屏出现**章名重复**——页眉小字「第一章 翻页样章」与正文大标题各一次；
顶/底栏的安全区靠 `#reader` 容器的 `padding:env(safe-area-inset-*)` 统一处理（这点原本就做对了）。

改动：
- `mobile/src/reader.js`：渲染每页时写 `data-first-page`（`i===0`）。
- `mobile/src/style.css`：`.reader-page[data-first-page="true"] .paper-heading{visibility:hidden}`——
  只隐藏章首页的页眉小字，**保留它占位**，所以分页测量结果不变、不会挤压正文或截断文字。

实测（探针 `chrome` 相位，390×780 视口）：
- 顶栏 `390×49 @0,0`，正文区 `top=49`（与顶栏严丝合缝，无遮挡）；底栏 `390×47 @0,733`，`bottom=780`，紧贴视口底边、未被裁切；
- 顶栏「← 书库」按钮 **60×44**、底栏翻页按钮 **44×44**，均达到 44px 触摸高度；
- `.paper-heading` 第 1 页 `visibility=hidden`、第 2 页 `visibility=visible`——章首不再重复，后续页仍保留页眉。

截图确认首屏只剩大标题「第一章 翻页样章」，页眉小字已隐去。

边界：本轮的安全区数值是在浏览器里（`env()` 为 0）测的，真机刘海/圆角屏的 inset 仍未实测。

## 第 15 轮

观察（改前，探针 `panel` 相位实测，390×780）：面板本体 372×552 位置合理，但可点元素偏小——
主题色块 **42×42**、字号/行距滑块只有 **238×16**（16px 高的横向可拖区域，手指很难按准）、
字体下拉 **78×40**、「完成」按钮 **52×35**。

改动（`mobile/src/shell.css` 末尾新增 ≤700px 段，覆盖 style.css 的桌面值）：
色块 42→**44px**；滑块 `height:32px`（触区加倍，视觉轨道不变）；下拉 `min-height:44px`；
「完成」`min-height:44px` + `inline-flex` 居中；`.setting-line` 行高 55→56px 让加高后的控件不互相挤。

实测（改后，同一相位）：色块 **44×44**、滑块 **242×32**、下拉 **74×44**、完成 **42×44**；
面板 372×552 → 372×560，顶边 212、底边仍在视口内（780），没有溢出。
截图确认：三张翻页方式卡（仿真/左右滑动/上下滑动）、两条滑块、六个背景色块、字体下拉与完成按钮排布正常。

边界：滑块虽然触区加高，但真机拖动滑块的精确手感仍未在设备上验证。

## 第 16 轮

观察（探针 `toc` 相位，390×780）：目录面板 372×585、章节行 **330×56**（触点够用）、列表可滚动；
当前章已有 `.current` 高亮，但**打开目录永远停在第一章**——53 章的书里，读到第 31 章再开目录还要自己滑很久。

改动（`mobile/src/reader.js` `panel()`）：打开目录时把 `.current` 行滚到列表可视区中部
（`scrollTop = offsetTop - clientHeight/2 + offsetHeight/2`，并夹在 `0…scrollHeight-clientHeight` 之间），
不再总是从第一章开始。

实测（探针 `toc-scroll` 相位）：
- 首次打开：`scrollTop=0`、当前章 0（此时确实在第一章，合理）；
- 点第 31 章：跳到 `84% · 31/53章`；
- 再开目录：`scrollTop=2235`、`currentIndex=30`、当前行距列表顶 `112px`（落在可视区中部，一眼可见）。

边界：目录没有搜索/筛选，几百章的书仍需滑动；这条留给后续版本，不在本轮范围。

## 第 11 轮

新增 `mobile/tools/loading-fixture.html`：用真实 `loading()` 渲染「带进度 / 无进度 / 紧凑」三种形态，
在检查台里测（之前只能在真实加载期间抓，不可复现）。探针新增 `.shiye-loading`、`progress`、`.loading-copy strong` 等。

观察（改前，390 视口）：进度条只有 **86×4px**（细、短，3/30 的进度看不出变化），
主标签 `.loading-copy strong` 只有 **11px** 且颜色 `rgb(101,130,84)`（对比约 3.9:1）。

改动：
- `mobile/src/loading.js`：容器加 `aria-busy="true"`，`<progress>` 加 `aria-valuetext="已进行 N / M"`
  （原来只有 `aria-label`，读屏器不知道进度到哪）；
- `mobile/src/shell.css`：进度条 4→**6px** 高、`flex:1 1 auto; min-width:96px` 让它填满文案列；
  主标签桌面 12px 保持、手机强制 12px（原先被 10/11px 覆盖），颜色 `#658254`→`#4d6b3c`（对比 ≈5.4:1）；
  提示小字 `#75876d` 在手机固定 10px。

实测（改后，390 视口）：进度条 **86×4 → 122×6**；主标签 **11px rgb(101,130,84) → 12px rgb(77,107,60)**；
整块 352×79 → 352×82；紧凑态 54→57（面板里仍不挤）。320 截图确认图标/标签/提示/进度条四行排布正常。

边界：动画与真实加载节奏未做逐帧截图对比，本轮只保证几何与可读性；进度条在“总数未知”时（`total=0`）仍不显示，符合设计。

## 第 12 轮

新增 `mobile/tools/empty-fixture.html`（复刻 `empty()`、`.filter-empty`、`.feed-more` 三种空态的标记），
让空态也能在没有网络、没有真实数据时稳定测量；探针补了对应选择器。

观察（改前）：空态里的说明文字普遍偏淡偏低——`.filter-empty p` 11px `#91a08b`（≈2.7:1）、
`.filter-empty h3` 15px `#6f8863`（≈3.5:1）、`.empty p` 12px `#95a785`（≈2.6:1）、
`.rank-empty p` 12px `#839181`（≈3.6:1）、`.feed-more` 整块 `#93a28d`（≈2.9:1，且继承了 11px）。

改动（`mobile/src/shell.css`）：说明文字统一到 `#66796b`（≈4.6:1），标题统一到 `#4f6b3d`（≈5.0:1）；
`.filter-empty` 标题 15→16px、说明 11→12px；`.feed-more` 颜色 `#93a28d`→`#66796b`。

实测（改后，390 视口）：`.empty h3` **18px rgb(79,107,61)**、`.empty p` **12px rgb(102,121,107)**；
`.filter-empty h3` **16px rgb(79,107,61)**、`.filter-empty p` **12px rgb(102,121,107)**；
`.feed-more span` **rgb(147,162,141) → rgb(102,121,107)**；三档 `clipped=0`、`small-targets=0`。

边界：本轮只改文字层级与对比度，空态里的行动按钮（如「去找好书」「继续加载」）沿用既有的 38px 次操作高度，未再改。

## 第 13 轮

给检查台加了**自动对比度审计**（`auditContrast`）：对每条探针选择器读 `color` 与“向上回溯到第一个不透明背景”的合成底色，
按 WCAG 公式算比值，小于 4.5（大字号 3.0）就记一条失败。这样不再靠我口算近似值。

改前审计（900 视口）：**9 处不达标**——
`.search-hint` 3.00、`.search-hint em` 2.25、`footer a` 3.71、`.rank-empty small` 3.86、`.site-footer span` 4.29、
`.location-label` 4.29、`.filter-empty`（容器继承色）3.04、`.filter-empty p` 4.29、`.feed-more span` 4.29。
也证明我前几轮口算的“≈4.6:1”偏乐观：`#66796b` 实际只有 4.29。

改动：把这一组次要文字统一到一个更深的灰绿 `#5c7060`（实测 ≈5.1:1），页脚链接用 `#526b4f`（≈5.9:1），
搜索行说明 `#55705f`/`#4f6659`；并统一 `style.css` 与 `shell.css` 里 `.site-footer a` 的颜色（原来是 `#6d865e` 被后加载规则盖住）。

改后审计：**900 视口 0 处失败**、**390 视口 0 处失败**（320/375 与 390 用同一套颜色规则，比值相同）。
`clipped=0`、`small-targets=0` 保持。

边界：审计只看探针清单里的元素（约 30 个），不是全站每个文本节点；渐变/半透明背景只做了简单的 alpha 合成。

## 第 20 轮：终审与归档

**补上第 6 轮欠的榜单行数据**：新增 `mobile/tools/board-fixture.html`（复刻 `rankingBoard()` 标记），390 视口实测——
`.rank-number` **24×21**（`min-width:24px` 生效、右对齐）、`.rank-book-copy strong` 14px、
`.rank-book-copy small/em` 现在都是 `rgb(92,112,96)`。顺带发现 `.rank-book-copy em` 原为 `rgb(125,141,126)`
只有 **3.51:1**、`.small` 4.40:1，都压到 4.5 以下；本轮一并加深到 `#5c7060`。
同时把审计改成**跳过没有文字的元素**，避免封面块被当作文字算对比度（原先误报 1.42）。

**全视口终审结果**
| 视口 | 横向溢出 | 触点不足 | 文本裁切 | 对比度失败 |
| --- | --- | --- | --- | --- |
| 320×740 | 0 | 0 | 0 | 0 |
| 375×667 | 0 | 0 | 0 | 0 |
| 390×844 | 0 | 0 | 0 | 0 |
| 900×700（桌面） | 0 | 2（Hero 主按钮 98×28、页脚链接 81×15，桌面鼠标场景） | 0 | 0 |
| 榜单板样张 390 | 0 | 0 | 0 | 0 |

**翻页终审（阅读器探针）**：纸背镜像 `transform=matrix(-1,0,0,1,0,0)`、`opacity=.095`、`blur(1.8px) saturate(.82)`、折痕与落影齐全；
左拖 90px `0%→4%`、右拖 90px `4%→0%`、20px 小位移不动；页脚「→」「←」双向可用；跨章 `53% → 56% · 2/53章`；
减少动态下同一翻页 465ms → 51ms，结果一致。

**回归**：`node --test mobile/tests/*.test.js` 37 项通过；`npm run build` 成功（`dist/assets/index-*.js` 140 KB / gzip 45 KB）。

**如何复跑**
- 视口与对比度：`npm run dev` 后打开 `/tools/viewport-check.html`（加 `?desk=1` 出桌面视口，加 `?path=/tools/<样张>.html` 测样张）
- 阅读器与翻页：`/tools/reader-probe.html?phase=open|drag|after|cancel|pointer|drag-next|drag-back|keys|chapters|normal|reduced|chrome|panel|toc|toc-scroll`
- 样张：`card-fixture` / `hero-fixture` / `loading-fixture` / `empty-fixture` / `board-fixture`

**仍存的边界（未验证，不是已完成）**
1. 所有移动视口都是同源 iframe + 合成事件，不是真机触摸；拖动、滑块手感、`env(safe-area-inset-*)` 的真机刘海值都未在设备上验证。
2. `/?reduce=1` 是开发态钩子；真机系统“减弱动态效果”开关未实测。
3. 对比度审计覆盖探针清单（约 35 个元素），非全站每个文本节点；半透明/渐变背景只做简单 alpha 合成。
4. 目录没有搜索/筛选，几百章的书仍需滑动。
5. 桌面 Hero 主按钮与页脚链接在鼠标场景仍是 28px / 15px 高；44px 规则只作用于 ≤700px。
