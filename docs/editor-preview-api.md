# 编辑器预览扩展接口

打开某些文件时，编辑区右上角出现圆形预览按钮，点按切到预览；预览上方是统一的预览栏：

```
[</>]  标题                      [操作][操作][操作][⋮]
       一行状态（点按看全文）
```

- `</>` 返回源码（编辑状态不变）；标题来自提供者；状态由预览设置，过长时省略，点按标题区域弹出全文。
- 操作图标最多直接显示三个（恰好四个时全显示），其余进“更多”菜单，菜单文字是图标的说明。
- 切换文件时自动回到源码；预览读取编辑器当前文本（含未保存修改）。

内置的几种都通过同一接口接入（包 `io.github.greglee.aide.editorpreview`）：

| id | 文件 | 预览 |
|---|---|---|
| `builtin.markdown` | `.md` 等 | `MarkdownEditorPreview`：WebView 渲染，本地链接在编辑器打开 |
| `builtin.html` | `.html`、`.htm` | `HtmlFileEditorPreview`：页面从虚拟地址 `https://preview.aideplus.invalid/` 载入，路径对应网站根目录（当前工程里最高的含 index.html 的目录或工程目录，否则文件所在目录）下的文件；相对地址、“/”开头的地址、ES 模块与 fetch 本地文件可用，根目录以外与隐藏文件不可读；保存同目录的样式 / 脚本后自动刷新；“更多”里可打开 Eruda 控制台（v3.4.3，MIT） |
| `builtin.xml-graphic` | res 下的 drawable/vector/shape 等 XML | `XmlGraphicEditorPreview`：缩放、背景、自适应图标遮罩在预览栏 |
| `builtin.table`（`editorpreview/table`） | `.csv`、`.tsv` | 表格：编辑单元格、增删行列、查找，按原分隔符与引号写回 |
| `builtin.data-tree`（`editorpreview/data`） | `.json`、`.jsonc`、`.yaml`/`.yml`、`.toml`、`.properties` | 结构树：就地改值、改键、增删条目，只替换被改片段 |
| `builtin.proguard`（`editorpreview/proguard`） | `.pro`，名字含 proguard 的 `.txt`、`.cfg` | 混淆规则按用途分组列出，可新增（带常用写法）、修改、删除，只替换那一条规则 |
| `config.svg` / `config.plist` / `config.proto`（`editorpreview/config`） | `.svg`、XML `.plist`、`.proto` | SVG 渲染（无脚本、无网络）、属性列表树、proto 大纲，只读 |
| `builtin.gradle-visual` | 当前项目的 `build.gradle(.kts)`、`settings.gradle(.kts)`、`gradle/libs.versions.toml` | `GradleVisualEditor`：点“预览”打开单独的可视化编辑页，编辑器留在代码 |
| `builtin.compose` | 含 `@Preview` 的 `.kt` | `ComposeEditorPreview`：渲染 `@Preview` 函数，刷新在预览栏，编译错误为可折叠分组 |

## 接入一种新预览

```java
EditorPreviews.register(new EditorPreviewProvider() {
    @Override public String id() { return "my.svg"; }   // 宿主内部相同 id 再注册会替换；插件经 PluginContext 注册时同 id 被跳过

    // 主线程、每次编辑后会再调：只做轻量判断（扩展名、file.head(n)）。NONE 表示不处理；数值大者优先，相同时后注册者优先；
    // 多个预览都能处理时用户可在“更多 › 预览方式…”另选，按后缀记住并优先于优先级（见 plugin-api.md“冲突与文件类型的处理者”）
    @Override public int priority(EditorPreviewFile file) {
        return "svg".equals(file.extension) ? 0 : NONE;
    }

    @Override public CharSequence title(Context context, EditorPreviewFile file) {
        return context.getString(R.string.my_svg_preview);   // 预览栏标题，也是预览按钮的说明
    }

    @Override public EditorPreview create(EditorPreviewHost host) {
        return new SvgPreview(host);                          // 每个编辑器一个实例，跨文件复用
    }
});
```

```java
final class SvgPreview implements EditorPreview {
    private final EditorPreviewHost host;
    private final SvgView view;

    SvgPreview(EditorPreviewHost host) { this.host = host; view = new SvgView(host.context()); }

    @Override public View view() { return view; }                  // 预览栏下方的内容

    @Override public void show(EditorPreviewFile file) {           // 打开预览（或重新打开）
        host.setStatus(null);
        view.render(file.text());                                  // 当前全文（含未保存修改）；也可用 file.reader()
    }

    @Override public void textChanged(EditorPreviewFile file) {    // 可选：预览期间文本变化
        view.render(file.text());
    }

    @Override public void actions(Actions actions) {               // 可选：预览栏图标
        actions.add(R.drawable.ic_ms_refresh, R.string.my_reload, () -> view.render(null));
    }                                                              // 图标集合变化后调 host.invalidateActions()

    @Override public void hide() { view.clear(); }                 // 回到源码：停止工作、释放重内容
    @Override public void destroy() { view.release(); }            // 编辑器销毁
}
```

`EditorPreviewHost` 还提供 `showSource()`、`openFile(path, line)`（跳到源码某行，如点编译错误）与 `isLightTheme()`。
可编辑的预览（如表格、结构树）用 `isEditable()` 判断能否写回（库源码与反编译文件为否，此时只读展示），编辑后以
`replaceText(全文)` 写回编辑器：经编辑器模型替换，标记为已修改、可在编辑器中撤销，不直接写磁盘；随后预览会收到 `textChanged`。
写回应只改动用户编辑的片段，其余文本（注释、空白、换行风格）保持不变。
预览有自己的临时界面（查找栏、搜索框）时实现 `back()`：预览期间按返回键先调用它，关掉该界面并返回 true；
返回 false（默认）时宿主回到源码。
开关类操作用 `actions.addCheckable(说明, 是否选中, 动作)`：总在“更多”菜单里、带勾选标记，动作里切换后调 `host.invalidateActions()`。

主界面重建（切换主题、语言）时宿主会保留正在显示的预览：重建前对它调 `saveState()`，返回一个小的 `Bundle`
（滚动位置、展开的节点、开关等，随界面状态保存）；重建后对同一文件、同一提供者重新 `show`，紧接着调
`restoreState(bundle)`。内容可能还在载入，先记下、载入后再应用。两者默认什么都不做（重建后预览从头开始），
文件或提供者变了时不调用 `restoreState`。

```java
@Override public Bundle saveState() {                       // 可选：重建前
    Bundle state = new Bundle();
    state.putInt("scrollY", view.getScrollY());
    return state;                                           // 没有要保存的返回 null
}

@Override public void restoreState(Bundle state) {          // 可选：重建后紧跟在 show 之后
    pendingScrollY = state.getInt("scrollY");              // 内容渲染完成后再滚动
}
```

所有回调都在主线程；耗时工作放到后台，回到主线程后再更新视图和状态。状态、操作只在该预览是当前预览时生效。

## Markdown 扩展（`io.github.greglee.aide.markdown`）

Markdown 预览由 `MarkdownRenderer` 按 `MarkdownExtensions` 注册表构建，内置扩展依次为：GFM（表格、删除线、任务列表、自动链接）、
脚注、标题锚点与 `[TOC]` 目录、GitHub 提示块（`> [!NOTE]` 等）、表情短代码、YAML 前置信息表、数学公式（`$…$`、`$$` 块、```` ```math ````，KaTeX）、
Mermaid 图表（```` ```mermaid ````；应用自带 tiny 版，思维导图与架构图要装“Mermaid 完整版”插件，没装时显示安装提示与原文）、代码高亮（标了语言的代码块，highlight.js，常用语言之外的约 190 种语言包按需加载）、
表情短代码为 GitHub 全部短代码（`src/main/resources/.../markdown/ext/emoji.tsv`，gemoji 数据，MIT）。

- 新扩展实现 `MarkdownExtension`：`syntax()` 返回 commonmark 扩展（`Parser.ParserExtension` / `HtmlRenderer.HtmlRendererExtension`，
  可加块/行内解析器、PostProcessor、节点渲染器），`contribute(MarkdownPage, document)` 按文档加入样式、`assets/markdown/` 下的样式表与脚本、
  页面就绪代码（宿主 API 11 起插件也能提供样式表与脚本：清单 `markdownAssets` 或 `PluginContext.registerMarkdownAsset`，
  引用方式相同，见 plugin-api.md“Markdown 页面文件”）；调用 `MarkdownExtensions.register(...)` 注册，相同 id 替换，下一次渲染生效。
- 脚本只在文档用到时加载（`MarkdownPage.contains(document, 节点类)`）。页面 CSP 只放行带本页 nonce 的脚本，文档内的 `<script>`、`on*` 事件与 iframe 不会运行。
- `MarkdownRenderer.safePage`（更新说明等外来内容）转义 HTML、不加载任何脚本；扩展输出的内容在无脚本时也应可读（公式、图表显示原文）。
- 第三方脚本的许可证放在 `assets/licenses/`（mermaid、katex、highlightjs）；插件提供的脚本由插件自带许可证（如 `tools/plugin/mermaid/LICENSE`）。

## 约定

- 文案用字符串资源并补齐 `values`、`values-zh-rCN`、`values-de`、`values-pt`（见 AGENTS.md 第 9 节）。
- 图标用项目 `ic_ms_*` 资源；预览栏负责着色（`color_browser_label`）与 48dp 触控区。
- 预览内容不要再自建标题栏或返回按钮；只放内容本身。
