# 文件预览扩展接口

非代码文件（以及 jar/zip/aar/apk 内的条目）在编辑区内嵌预览，也可在独立页面（`FilePreviewActivity`）打开。
两处共用 `io.github.greglee.aide.viewer.FilePreviewPane`，具体显示什么由**预览提供者**决定。

## 打开流程

1. `FileViewerRouter.open()`：文本类文件（`FileViewerSpec.knownKind` 为 `TEXT`，或无扩展名但内容是 UTF-8）进代码编辑器；
   其余进入预览。提供者可用 `previewsText(ext)` 把某些文本扩展名改为预览（内置：`.crt`、`.cer`）。
2. `FilePreviewPane.render()`：用 `PreviewRequest` 询问所有已注册的 `PreviewProvider`，选 `priority()` 最大者，
   调 `create()` 得到 `PreviewContent`。都不处理或创建失败时显示“文件信息”。
3. “文件信息”“十六进制”是压在任意内容之上的子页（“更多”菜单），不需要提供者实现。

## 内置提供者

| id | 优先级 | 处理 |
|---|---|---|
| `builtin.info` | 0 | 兜底：文件信息（格式、校验、十六进制入口） |
| `builtin.text-entry` | 40 | 归档内的文本条目与 .class 结构 |
| `builtin.image` | 50 | 图片（含 .9.png、GIF、ICO） |
| `builtin.archive` | 50 | jar/aar/zip/apk 条目列表 |
| `builtin.optional.media` | 10 | 缺音视频插件时的安装入口 |
| `builtin.optional.pdf` | 10 | 缺 PDF 插件时的安装入口 |
| `builtin.optional.sqlite` | 10 | 缺 SQLite 插件时的安装入口 |
| `builtin.optional.binary-plist` | 10 | 缺二进制 plist 插件时的安装入口 |
| `builtin.certificate` | 60 | X.509 证书 .cer/.crt/.der/.p7b |
| `builtin.font` | 60 | .ttf/.otf/.ttc |

同一优先级时**后注册者优先**；宿主内部用相同 id 调 `PreviewProviders.register` 会替换内置实现，插件经 `PluginContext.registerFilePreview`
注册时同 id 被跳过并记为冲突，要接管内置请返回更高的优先级。多个提供者都能处理时，“更多”菜单里有“预览方式…”，用户的选择按后缀记住、
优先于优先级（规则见 [plugin-api.md](plugin-api.md)“冲突与文件类型的处理者”）。

## 接入一个新类型

```java
context.registerFilePreview(new PreviewProvider() {
    @Override public String id() { return "my.plist"; }

    // 主线程调用，只做轻量判断；需要文件头时用 request.head() / request.startsWith(magic)（最多 64 字节）
    @Override public int priority(PreviewRequest request) {
        return "plist".equals(request.extension) ? 100 : NONE;
    }

    @Override public PreviewContent create(FilePreviewPane pane, PreviewRequest request) {
        return new PlistContent(pane);
    }

    // 可选：.plist 原本是文本会进编辑器，返回 true 改为预览
    @Override public boolean previewsText(String extension) { return "plist".equals(extension); }

    // 可选：不支持归档内的条目
    @Override public boolean supportsArchiveEntries() { return true; }
});
```

官方/外部插件在 `AidePlugin.onLoad(PluginContext context)` 中通过 `context.registerFilePreview(...)` 注册，由宿主管理保护、启用和卸载；不要绕过 PluginContext 直接改全局注册表。

## 写一个内容

```java
final class PlistContent implements PreviewContent {
    private final FilePreviewPane pane;
    private final PluginPreviewStage stage;              // 加载中 / 出错 / 内容 三种状态

    PlistContent(FilePreviewPane pane) {
        this.pane = pane;
        stage = new PluginPreviewStage(pane.getContext());
        pane.load(this,
                () -> parse(pane.readableFile()),  // 后台线程；readableFile() 对归档条目会复制到缓存
                result -> stage.show(render(result)),
                error -> stage.error(Messages.get(pane.getContext(), "cannot_preview"), error.getMessage()));
    }

    @Override public View view() { return stage; }
}
```

示例中的 `PluginPreviewStage` 是插件自带容器（可参考 `tools/plugin/common/src`），`Messages` 也是插件自己的本地化消息类；宿主私有 `PreviewStage` 和宿主 `R` 不属于公开 API，不可引用。

`PreviewContent` 可选的回调：

| 方法 | 用途 |
|---|---|
| `title()` | 标题栏标题，null 用文件名 |
| `actions(Bar bar)` | 标题栏右侧图标：`bar.icon(R.drawable.ic_ms_search, R.string.xxx, this::search)`；状态变化后调 `pane.bind()` 刷新 |
| `back()` | 内容内部的返回（关闭搜索栏、退出子目录），处理了返回 true |
| `pause()` | 预览被隐藏或被子页盖住（停止播放） |
| `save(Bundle)` | 保存少量状态；重建时从 `pane.savedState()` 读取 |
| `dispose()` | 释放资源（播放器、位图、文件句柄） |

`FilePreviewPane` 可用的辅助方法：`load(owner, work, done, failed)`（结果只在内容仍显示时回调）、`readableFile()`、
`target()`、`name()`、`displayPath()`、`fullPath()`、`subtitle(text)`（标题下的一行摘要）、`dialog(builder)`、`copy(text)`、
`showInfo()`、`showHex()`、`string(id, args)`、`size(bytes)`、`dp(value)`。

## 反编译 .class（`io.github.greglee.aide.decompiler`）

设置“显示反编译源码”（`Decompilers.KEY_SHOW_SOURCE`，默认开启）打开时，库跳转、jar/aar 内的 .class 条目、构建输出中的 .class
都先反编译为 Java 源码再在编辑器中只读打开；失败时提示并退回原来的类结构/二进制预览。归档预览页中的 .class 条目同样显示源码。

- 引擎实现 `Decompiler`（`id()`、`displayName(Context)`、`version()`、`decompile(DecompileRequest)`），在启动后调用
  `PluginContext.registerDecompiler(engine)` 注册；相同 id 会替换原实现，设置页“反编译引擎”按注册顺序列出全部引擎。内置 `CfrDecompiler`（CFR 0.152，MIT）。
- `DecompileRequest.internalName` 是顶层类内部名（`a/b/C`），`classes.read(name)` 按内部名提供本类、内部类等字节（找不到返回 null），
  引擎不应自行访问文件系统。
- `DecompiledSources` 负责缓存：`<cacheDir>/decompiled/<来源与引擎指纹>/<内部名>.java`，文件头记录来源
  （`// AIDE+ decompiled from: lib.jar!/a/b/C.class`），库源码导航据此识别反编译文件并支持在其中继续跳转。
- 新引擎需能在 ART 上运行（只用 Android 已有的 Java API）；依赖 Java 17+ 运行库 API 的引擎（如 Vineflower）需先确认兼容再接入。

## 约定

- 只读：不修改被预览的文件；数据库用只读方式打开。
- 界面沿用项目设置页风格（`AideUi.sectionHeader`、`AideUi.row`、48dp 图标、平台对话框按钮），文案放字符串资源，四种语言。
- 大文件按需读取（分页、虚拟化列表），不要一次读进内存。
- 已内置：密钥库（`viewer/config`，.jks/.keystore/.bks/.p12/.pfx，输入密码）；DEX 类列表与单类反编译、resources.arsc、二进制 XML、ELF（`viewer/binary`，按文件头魔数接管，含 APK 内条目；磁盘上的二进制 .xml 由 `FileViewerRouter` 转给预览）。文本类的 CSV/TSV、JSON/YAML/TOML/properties（可编辑）、SVG、XML plist、.proto 走编辑器预览，见 `tools/plugin/docs/editor-preview-api.md`。
- 可以接入但尚未内置的类型：Markdown 之外的富文本。

## 可选官方插件（宿主 API 27）

PDF (`io.github.aideplus.pdf`)、SQLite (`io.github.aideplus.sqlite`)、音视频 (`io.github.aideplus.media`)、Apple 二进制 plist (`io.github.aideplus.binaryplist`) 各一个官方插件。缺失时宿主显示安装入口，信息与十六进制仍可用。XML plist 继续内置。预览插件优先级 120 高于安装说明 10，安装/启用后当前预览即时切换，卸载后回到安装说明，不用重启。

Vineflower (`io.github.aideplus.vineflower`) 也是可选官方插件；CFR 为唯一内置。旧 Vineflower 偏好保留，缺插件时回退 CFR 并提供安装入口，安装后原选择立即恢复。插件通过 `PluginContext.registerDecompiler` 注册，GuardedServices 保护调用和卸载。不需要提高 HOST_API。
