# AIDE+ 第三方插件

首页“插件”页可导入 `.aplug` 插件包。插件的代码默认在 AIDE+ 的插件进程里运行（见“在哪个进程运行”）、拥有 AIDE+ 的全部权限，导入时会显示 SHA-256、代码里用到的接口（联网、运行程序、写文件等，扫描包里的 dex、class 与 Lua 脚本得出）并要求确认。

本文档也内置在应用里：首页“插件”页 → 右上角菜单 →“插件开发文档”。

## 在 AIDE+ 里开发插件

不用电脑就能写 **Lua 插件**：

1. 首页“插件”页 → 菜单 →“新建插件项目”，填写名称与插件 id（包名格式，如 `com.example.hello`）。
   AIDE+ 在 `/sdcard/AppProjects/<名称>/` 下生成 `aide-plugin.json`、`main.lua`、示例文件 `sample.hello` 与 `README.md`。
2. 在编辑器里修改 `main.lua`，可用的 `aide.*` 接口见下文“Lua 插件”。
   装了 Lua 插件时，编辑器里有 `aide.*` 的补全、参数提示与诊断（新建或打开的 Lua 插件项目都有，不用往项目里加文件）。
3. 点编辑器的运行按钮：AIDE+ 把文件夹打成 `.aplug`（放在该文件夹的 `build/` 下）并直接进入导入确认。
   首页“插件”页的菜单 →“打包并导入插件”也可以，选择插件所在的文件夹。在文件管理器、聊天软件里对 `.aplug` 选“打开方式”或“分享”到“导入 AIDE+ 插件”，也会进入同一个确认框。同一个 id 再次导入就是升级，旧版本先停用再替换。
4. 打开 `sample.hello` 看预览效果；`aide.log` 的输出与加载错误在插件详情页里。

打包时跳过 `build/`、`.git/` 等以点开头的文件与目录，其余文件原样放进包的根目录。
**Java 插件**同样可以在 AIDE+ 里编写和构建：首页“新建项目”→“插件”分类 →“Java 插件”，填写名称与包名（即插件 id）。
生成的是 Gradle Java 模块 `plugin`：`plugin/aide-plugin.json` 是清单（`entry` 指向入口类 `HelloPlugin`，示例为 `.hello` 文件提供预览）；
`plugin/provider/aide-plugin-api.jar` 是当前 AIDE+ 的插件 API，只参与编译、运行时由宿主提供，以后的 AIDE+ 带来更高的宿主 API 时构建前自动换成新的；
`plugin/libs/` 里的 jar 会一起编进插件。在编辑器里点“运行”：AIDE+ 编译出 `classes.dex`，与清单一起打成
`plugin/build/outputs/plugin/plugin.aplug` 并进入导入确认。模块根目录有 `aide-plugin.json` 的 Java 模块都这样运行，不再寻找 `main` 方法。
在电脑上构建见文末“示例”：编译期依赖从 Release 下载的 `aide-plugin-api-<版本>.jar`，不需要 AIDE+ 的源码。

## 插件包格式

`.aplug` 是 zip，根目录包含：

| 文件 | 说明 |
|---|---|
| `aide-plugin.json` | 元数据（见下），≤ 64 KB |
| `classes.dex` | 插件代码（d8 编译，`--min-api 26`）；不要把 AIDE+ 或 commonmark 的类打进来。Lua 插件与纯声明插件不需要 |
| `classes.jar` | 可以代替 `classes.dex`（宿主 API 30）：普通的 class，AIDE+ 在导入时编译，见下文“只带 class” |
| `*.lua` | Lua 插件的脚本（入口由清单的 `lua` 指定，其余可用 `require` 加载，见下文“Lua 插件”） |
| 图标 | 清单 `icon` 指向的图片：svg / png / webp / jpg，正方形，≤ 128 KB。显示在插件页、插件详情、仓库、首页的项目列表与新建项目里；想在仓库列表里也看得到就不要超过 16 KB |

```json
{
  "id": "com.example.hello",                 // 必填，包名格式，唯一
  "name": "Hello", "version": "1.0", "versionCode": 1,
  "author": "you", "homepage": "https://example.com",   // 主页必须是 https
  "description": "Default (English) description",
  "descriptions": { "zh-CN": "中文说明", "de": "…", "pt": "…" },  // 可选；缺少界面语言时插件页提供“翻译成界面语言”
  "names": { "zh-CN": "中文名称" },              // 可选（宿主 API 10）：各语言的名称，缺少界面语言时用 name
  "icon": "icon.svg",                        // 可选（宿主 API 16）：包里的图标，旧宿主忽略它，不用为它提高 minHostApi
  "entry": "com.example.hello.HelloPlugin",  // 实现 io.github.greglee.aide.plugin.AidePlugin，有无参构造
  "lua": "main.lua",                         // 可选：Lua 插件的入口脚本（有它时不需要 entry 与 classes.dex）
  "languages": [ /* 见“语言” */ ],           // 可选：声明式语言（只有它时也不需要 entry 与 classes.dex）
  "templates": [ /* 见“新建项目模板” */ ],    // 可选：新建项目模板（宿主 API 8；只有它时也不需要 entry 与 classes.dex）
  "projectTypes": [ /* 见“工程类型” */ ],     // 可选（宿主 API 16）：有某些文件的文件夹能当项目打开、点运行（只有它时也不需要 entry 与 classes.dex）
  "editing": [ /* 见“输入、缩进与格式化” */ ],  // 可选（宿主 API 17）：回车缩进、自动配对、外部格式化工具（只有它时也不需要 entry 与 classes.dex）
  "fileIcons": [ /* 见“文件图标” */ ],         // 可选（宿主 API 18）：文件与文件夹图标，全局或只在某类工程里（只有它时也不需要 entry 与 classes.dex）
  "openFiles": ["db", "sqlite"],             // 可选（宿主 API 31）：能打开的外部文件的扩展名，见“打开其他应用的文件”
  "languageServers": [ /* 见“清单声明的语言服务器” */ ], // 可选：装在终端环境里的语言服务器（只有它时也不需要 entry 与 classes.dex）
  "coursePacks": ["courses"],                // 可选（宿主 API 11）：课程包所在的目录，见“课程包”（只有它时也不需要 entry 与 classes.dex）
  "markdownAssets": "markdown",              // 可选（宿主 API 11）：给 Markdown 页面提供的文件所在的目录，见“Markdown 页面文件”（只有它时也不需要 entry 与 classes.dex）
  "settings": [ /* 见“插件设置” */ ],         // 可选（宿主 API 12）：用户在插件详情页改的设置，可带给插件的语言服务器
  "settingsPage": { /* 见“插件设置页” */ },    // 可选（宿主 API 15）：应用设置首页里这个插件的设置页
  "toolchains": ["ndk>=26", "build-tools"],  // 可选（宿主 API 28）：插件的工程动作要的工具链，运行前检查，见“工程类型”下的“运行前检查”
  "minHostApi": 16                           // 需要的宿主 API 版本（PluginManager.HOST_API，当前为 36）；有 entry 的 Java 插件至少写 16，见下；Shell 后端写 21
}
```

**宿主 API 16 换了包名**：插件接口的类从 `io.github.zeroaicy.aide.*` 搬到 `io.github.greglee.aide.*`，类名、方法与行为不变。

- 为 2.3.5.7-alpha11 及以前写的 **Java 插件**要把 import 换成新包名，用新的 `aide-plugin-api-<版本>.jar` 重新编译，`minHostApi` 写成 16。
  没有重新编译的插件不会加载，插件详情页提示需要更新；反过来，新编译的插件装不到旧版 AIDE+ 上（`minHostApi` 会拦住）。
- **Lua 插件**与只写清单的插件不受影响；Lua 里用 luajava 直接写了宿主类名的，把名字换成新的。
- 下文各接口说的“`minHostApi` 写成 N”对 Java 插件都以 16 为下限。

### 只带 class（宿主 API 30）

Java 插件可以不带 `classes.dex`，只把编译好的 class 打成 `classes.jar` 放在包的根目录，不需要 d8：

- `minHostApi` 至少写 30，写小了导入时报错。更早的 AIDE+ 不会编译，装不了这样的包；仓库里会显示需要更新 AIDE+
- 导入时 AIDE+ 用内置的 D8 编译（`--min-api 26`），结果和插件一起保存。升级插件时重新编译，升级 AIDE+ 后不用；没有编译成功时说明原因，不会装上，原来的版本照常可用
- `classes.jar` 里只放 class（用到的第三方库的也放进来），图片、许可证等照旧放在包的根目录。最大 16 MB
- 类很多的插件在手机上要编译很久，请同时带上 `classes.dex`：有它时手机直接用，不编译。官方插件的界线是 300 个类或 512 KB（未压缩）

## AI 助手与 MCP 工具（宿主 API 27；登记入口自 API 25 起可用）

在 `onLoad` 里登记一次，内置 AI 助手和本机 MCP 服务共用同一项工具。声明性质的插件把 `minHostApi` 写成 27；只使用旧执行类默认值的插件仍可按 API 25 构建，但建议升级后重新编译。
外部客户端能否看到工具取决于本机 MCP 服务和工具开放设置。客户端缓存了工具列表时，重新获取 `tools/list`。

```java
context.registerMcpTool(new io.github.greglee.aide.plugin.McpTool() {
    @Override public String id() { return "echo"; }
    @Override public String description() { return "原样返回传入的 JSON 对象"; }
    @Override public io.github.greglee.aide.plugin.McpTool.Kind kind() {
        return io.github.greglee.aide.plugin.McpTool.Kind.READ_ONLY;
    }
    @Override public String call(String argumentsJson, java.io.File projectRoot) {
        return argumentsJson;
    }
});
```

Lua 插件可按能力选用同一接口：

```lua
if aide.hasFeature and aide.hasFeature("mcpTool") then
  aide.mcpTool {
    id = "echo",
    kind = "read_only", -- read_only、write 或 execution
    description = "原样返回传入的 JSON 对象",
    inputSchema = [[{"type":"object"}]],
    call = function(json, root) return json end,
  }
end
```

- `id` 匹配 `[a-z][a-z0-9_]*`。宿主把插件 id 的点换成短横线，拼成 `plugin_<插件id>--<工具id>`，总长最多 64 个字符。例如 `com.example.demo` 的 `echo` 对外名为 `plugin_com-example-demo--echo`。
- 登记时读取描述和参数定义。`description` 非空，最多 2000 个字符。`inputSchema()`（Lua 的 `inputSchema`）是 JSON Schema 字符串，最多 32768 个字符，默认 `{"type":"object"}`。顶层 `type` 必须为 `object`，`properties` 为对象，`required` 为数组，后两项可省略。插件仍须自行校验实参。
- `kind()`（Lua 的 `kind`）只能是 `READ_ONLY` / `read_only`、`WRITE` / `write` 或 `EXECUTION` / `execution`。只读工具不改文件、不执行外部程序，按内置只读工具自动放行；写工具沿用“允许修改 / 本次对话允许 / 总是允许”的文件修改规则；执行工具沿用执行类规则（默认询问，只有执行自动设置与工具授权同时打开才免询问）。本机 MCP 还受 MCP 工具页的开放/静默偏好限制。
- 这是插件的自报性质，宿主不能验证；声明只读却写文件或启动外部程序仍可能造成损失。所有性质都受 `PluginGuard`、30 秒后台超时和最多 64 Ki 个 Java 字符的输出上限保护，超时后请先核实操作结果。宿主不会向回调传入对话历史。
- `call` 在后台收到 JSON 对象字符串和工程根目录（Java 的 `File` 或 Lua 的路径字符串，未打开工程时为 `null` 或 `nil`）。返回文本，失败时抛出异常或调用 Lua 的 `error`。
- 同名重复登记保留首项。停用或卸载时撤销登记，重新加载后使用新登记的工具，旧引用失效。

## 编辑器注册项与 AI（宿主 API 27）

编辑器 API 26 的补全提供器与静态片段会被内置只读工具 `editor_completion_candidates` 汇总查询；它只接受工程内路径、有限的光标上下文，不替代 AIDE 引擎或语言服务器，也不提供诊断注册接口。语法高亮和编辑事件是界面/缓存回调，没有稳定的 AI 请求语义，因此不单独暴露工具；诊断继续使用 `get_diagnostics`。

## Shell 后端（宿主 API 21）

Java 插件可用 `context.registerShellBackend(backend)` 登记 `plugin.shell.ShellBackend`，清单的 `minHostApi` 写 21。
登记的环境可在终端环境列表中选择，交互终端、构建命令、项目运行、AI/MCP 的 `run_shell`（`backend=container`）与声明式 LSP 共用该选择键。
枚举只读插件元数据；插件环境不参与宿主文件探测，也不开放本地容器的改名、备份、软件源、重置或自动安装 Shell 操作。

- `id()` 返回稳定后端 id；多个插件可各提供多个 `ShellEnvironment`。环境选择键为 `plugin-shell:<后端id>/<环境id>`，同名后端冲突时跳过，卸载不会移除别人的登记。
- `environments()` 只读取本地元数据，不连接或认证；`family` 仅作分类，不能据此推断 Bash、zsh 等可执行文件是否存在。路径映射只转换目录前缀，不同步文件，也不证明宿主可访问远端路径。
- `start(ShellRequest)` 在调用线程执行一次，连接、认证由插件实现并提供超时与取消；接口不限定 SSH、IP 或其他服务方式。命令结果未知时不重放，不退回本地执行。已准备的请求绑定原登记实例，卸载后重装同名后端不会接收旧请求。
- 请求必须明确 `command`（普通 Shell 可传 `"sh"`，指定 Bash 可传 `"/bin/bash"`）；不接受 null 或空命令。宿主的插件环境默认交互命令为 `sh`；用户明确选择 bash/zsh 等时照用，不按 family 或宿主安装状态替换。脚本明确使用 `sh -c`。`arguments` 保持字面参数；`directory` 与变量属于目标环境，宿主不注入本机 HOME、PATH、PRoot 或启动文件。`loadUserEnvironment` 指示后端是否加载用户启动环境。
- Shell 安装状态仅在用户打开 Shell 选择器时后台执行一次 `sh -c` 探测，短期缓存随登记失效；枚举与标签读取不执行命令。探测失败表示未知，用户仍可明确选择 Shell，实际启动失败由后端报告。
- `ShellProcess` 按 `Process` 返回字节流和退出状态；非 PTY 的 stdout/stderr 必须分离，LSP 数据不能按文本行转发。PTY 的 stdout 是合并终端输出，stderr 必须为空流，不可保留无人消费的错误管道。PTY 使用 `pty/rows/columns`，后续可调用 `resize`（单元格宽高为像素）与 `signal`（POSIX 编号）。状态查询失败不会虚构退出码；`isAlive` 查询失败保守视作仍存活，供卸载继续清理。
- 本地工作目录先规范化，再按 `localRoot` → `remoteRoot` 映射；未映射目录拒绝启动。构建菜单在目标 Shell 中以实际 cwd 设置 `AIDE_PROJECT_DIR`，不会再 cd 到宿主路径；项目单独选择的插件环境不可用时保留该选择并报错，不改用全局本地环境。
- OSC 7 与文件链接使用会话启动时保存的映射及登记身份，相对链接基于远端当前目录解析；登记撤销后，即使同名后端已重装，也拒绝旧会话的路径映射。恢复的历史标签需重新启动后才可使用插件路径映射。未映射或失联的路径不能作为宿主同名文件打开，`~/` 不猜测远端家目录。
- LSP 目前仍要求项目绝对路径在两端相同；映射到不同路径会在启动前拒绝，因为尚无协议文件 URI 转换。路径映射不提供文件上传或同步。
- 停用或卸载时宿主关闭所登记后端及已跟踪进程；启动与卸载并发时，迟到返回的进程也会清理。流关闭、状态查询、destroy 与后端 close 必须及时返回；宿主不能强杀应用进程中的任意插件线程。

当前复用既有的“需要宿主对象时改在应用进程重新加载”路径，字节流不经 Binder 代理。该登记表只在本进程有效，不提供 `:EngineService` 跨进程访问，也不是通用跨 App AIDL API。
普通命令复用现有执行入口，保持同步启动；执行等待超时从进程返回后开始，连接阶段的超时与取消仍由插件负责。宿主内部的 `CommandRequest`、`CommandProcesses` 与登记表不属于插件 API。
真实网络后端、PTY 和设备生命周期需由插件与宿主联合验收；源码编译与 JVM 回归不代表实连已经验证。

### NDK / CMake 资源自动发现

宿主通过现有 API 21 在已登记环境执行 `sh -c`，读取该环境的 `ANDROID_HOME`，检查 `ndk/<版本>` 与 `cmake/<版本>`；插件无需新增接口。NDK 需要适配环境架构的 clang、clang++、ld.lld 和 Android CMake 工具链文件，CMake 需要 cmake 与 ninja。探测只在管理页后台刷新或构建选择时进行，有执行时间及输出限制；枚举元数据不会执行探测命令。

工具链管理可调整完整构建环境的优先级。本地主包与本包属于一组，可交叉组合；每个提供者环境各为一组，不能从其他环境补齐工具。环境优先级高于版本匹配度：在第一个工具齐全的环境内分别选择 NDK 与 CMake，优先项目指定版本，缺版或未指定时使用该环境可用的最新默认版本；本地同版本优先主包。缺少必需工具时才检查下一组，均缺项则报告错误；“默认版本与用途”里的 NDK、CMake 也可以选某个提供者环境里探测到的版本，项目没写版本时先试那个环境（工具不齐时仍按优先级往下），并在其中用选的版本（只选了 CMake 时 NDK 用该环境最新的）；选定环境的兼容检查失败直接报错，不因低优先级环境版本更匹配而切换。管理页以“Shell 提供者 · 插件名”展示来源，环境及其工具列表可折叠；主包共享开关位于本地环境组。构建开始后失败或失联不换环境重跑。

提供者负责命令、变量、工具和子进程的执行环境，宿主不会注入本机 HOME、PATH 或 PRoot。源码与产物须共享可见，宿主会校验共享标记及构建回执；路径映射只转换前缀，不上传源码、不下载产物，独立远端文件系统暂不支持。缓存按环境登记、工具路径与配置隔离，卸载重装或映射变化使旧绑定失效。管理页中的提供者资源仅可查看，不执行本地激活或卸载；下载逻辑、旧 ndk-build 与本地编译器消费者保持原流程。

clangd 跟着这里的选择走：“默认版本与用途”里的 NDK 选在某个提供者环境时，C/C++ 文件的 clangd 也在那个环境里运行（用该 NDK 的 `toolchains/llvm/prebuilt/<host>/bin/clangd`）；没选时按环境优先级，轮到本地且本地装着带 clangd 的 NDK 就照旧在本机。clangd 由分析进程经主进程的 Shell 后端启动，插件无需改动；编译数据库写在模块的 `build/.aide-clangd/`，项目路径两端不同时宿主给 clangd 加 `--path-mappings`。环境里没有 clangd 时回退到内置的 C/C++ 补全；clice 仍只在本机运行。

## Java API（宿主 API 1 起）

```java
public final class HelloPlugin implements AidePlugin {
    @Override public void onLoad(PluginContext context) {
        context.registerMarkdownExtension(new MyMarkdownExtension());   // io.github.greglee.aide.markdown.MarkdownExtension
        context.registerMarkdownAsset("myext/chart.js", file);         // 宿主 API 11：给 Markdown 页面提供文件，见“Markdown 页面文件”
        context.registerEditorPreview(new MyEditorPreviewProvider());    // editorpreview.EditorPreviewProvider
        context.registerFilePreview(new MyPreviewProvider());            // viewer.PreviewProvider
        context.registerDecompiler(new MyDecompiler());                  // decompiler.Decompiler
        context.registerFileAction(new MyFileAction());                  // 宿主 API 14：文件菜单项，见“文件菜单项”
        context.registerGotoProvider(new MyGotoProvider());              // 宿主 API 16：“跳转”里的条目，见“跳转”
        context.registerSettingsAction(new MySettingsAction());          // 宿主 API 15：插件设置页里的操作行，见“插件设置页”
        boolean strict = context.getSettings().getBoolean("strict", false);   // 宿主 API 12：清单 settings 的值，见“插件设置”
        context.log("loaded");
    }
    @Override public void onUnload() { /* 停止线程、关闭文件 */ }
}
```

- `onLoad` 在主线程调用（首页或编辑器启动时，或导入/启用后立即调用）；耗时工作放到自己的线程。
- 注册的 id 不能与已有项（含内置项与别的插件的项）相同：冲突的那一项被跳过并记录，插件其余功能照常加载（见“冲突与文件类型的处理者”）。
  停用或卸载时宿主按记录逐一移除注册，插件页详情中的“提供的功能”列出这些注册。
- `context.getDataDir()` 是插件自己的数据目录，卸载时删除；`getContext()` 是应用 Context。
- 各扩展接口的写法见 [editor-preview-api.md](editor-preview-api.md)（编辑器预览、Markdown 扩展）、[file-preview-api.md](file-preview-api.md)（文件预览、反编译引擎）。
- 回调里抛出的任何错误（包括 `NoSuchMethodError` 这类链接错误）都由宿主接住：不影响应用，记在插件详情页的“错误详情”里，可以在那里停用插件。
  插件自己开的线程、自己 `post` 到主线程的代码不经过宿主，没接住的异常会让所在的进程崩溃；宿主按堆栈找出是哪个插件，短时间里反复崩溃的自动停用。

### 在哪个进程运行

第三方插件（Java 与 Lua）默认在单独的插件进程（`<包名>:plugin`）里加载，崩溃、卡死不影响 AIDE+ 的界面与构建；
进程停止后自动重启并重新加载插件，正在显示的预览换成出错面板。用户可以在“插件”页关掉“在单独进程运行插件”，
或在插件详情页打开“在应用进程运行”，所以插件在两种情况下都要能工作。接口没有变化，注意几点：

- `onLoad`、预览的创建与回调在插件进程的主线程上执行，构建步骤、工程动作、反编译、Lua 的 `render` 在后台线程上执行。进程可能被系统结束后重启，
  `onLoad` 会再来一次：要留下的状态写到 `getDataDir()`。
- 在主线程上问插件的方法（`priority`、`previewsText`、`appliesTo`、`handles`、`languageId`）要很快返回：超过 0.4 秒按“不适用”处理，
  结果会按文件记住一段时间。
- Java 预览的界面画在插件进程里再显示到 AIDE+ 的页面上：触摸、按键、滚动照常，但里面的输入框不能唤起输入法，
  也不能把 AIDE+ 页面里的视图、`Activity` 拿来用；需要 `Activity` 的操作用 `getContext().startActivity`（带 `FLAG_ACTIVITY_NEW_TASK`）。
- 不要借静态字段与宿主交换数据：两个进程各有一份。
- 用了 Java 的 `MarkdownExtension`、`LearningProvider`、`GuidedSessionProvider` 或自定义 `CourseSource` 的插件要直接操作宿主里的对象，
  整个插件自动改在应用进程运行（首次加载时会先在插件进程里 `onLoad` 一次再卸下）。

### 能用哪些宿主的类

release 版经过 R8 混淆与裁剪，插件只能依赖下面这些：

| 类 | 保证 |
|---|---|
| `aide-plugin-api-<版本>.jar` 里的类 | 名字、公开与受保护的成员（连同签名）原样保留；以后的版本只增不减 |
| `com.google.gson.**`、`org.commonmark.**`（含 gfm 表格、删除线、任务列表、自动链接、脚注、标题锚点、YAML 扩展） | API 签名里用到，与宿主共用一份：一律用宿主的，不要打进插件 |
| Android 与 Java 平台类 | 按设备的系统版本（minSdk 26） |
| 其余（AIDE+ 内部的类，以及宿主打包的 androidx、Material、OkHttp、Kotlin 标准库等） | **不保证**：release 里会改名、裁掉没用到的成员，随版本变化 |

- 要用别的库就把它打进插件自己的 `classes.dex`。找类的先后是：API 与共用库 → 系统类 → **插件自己的 dex** → 宿主里其余的类，
  所以插件自带的 OkHttp、androidx、Kotlin 标准库用的是自带的那份，不会撞上宿主裁剪过的同名类。没有自带、直接用宿主库的老插件仍然找得到，但成员可能已被裁掉。
- 交给宿主的视图可以是自带的 androidx / Material 控件，但它们的资源（布局、主题属性）不在宿主里；界面优先用平台控件或 HTML 预览。
- 打包前可以检查：`gradlew :build-logic:checkPluginLinks -Papk=<AIDE+ 的 release 包> -Pplugins=<插件.aplug>`（需要 AIDE+ 源码）列出在那个包里链接不上的引用。

### 插件自己开混淆

API jar 只作为编译期依赖（R8 的 library）：实现 API 接口的方法自动保名，不要写 `-keep` 去保留 API 的类，也不要把它打进包。需要的规则：

```
-keep class com.example.hello.HelloPlugin { public <init>(); }   # 清单 entry 指向的类
-repackageclasses 'com.example.hello'                             # 改名后的类留在自己的包里，不与宿主、别的插件重名
-keepattributes SourceFile,LineNumberTable                        # 插件详情页的堆栈看得出位置
```

按名字查找的类（`Class.forName`、没写 `@SerializedName` 的 Gson 模型、原生代码回调）另外保留。AIDE+ 里的 Java 插件项目在
`plugin/build.gradle` 写 `buildTypes { release { minifyEnabled true; proguardFiles 'proguard-rules.pro' } }` 后用 release 构建即可，
入口类的规则由 AIDE+ 自动加上。用 Gradle 在电脑上构建时 API jar 写成 `compileOnly`，用 r8 命令行时写成 `--lib`。

## 构建步骤（宿主 API 3）

插件可以往构建流程里插自己的步骤 —— 例如为 Lua / Dart 工程做打包、代码生成、产物校验。

```java
context.registerBuildTask(new BuildTaskProvider() {       // io.github.greglee.aide.build.plugin.BuildTaskProvider
    @Override public String id() { return "com.example.lua.package"; }
    @Override public BuildPhase phase() { return BuildPhase.AFTER_COMPILE; }
    @Override public String title() { return "打包 Lua 脚本"; }
    @Override public int order() { return 0; }
    @Override public boolean appliesTo(BuildTaskRequest request) {
        return new java.io.File(request.projectRoot(), "src/main/lua").isDirectory();
    }
    @Override public String run(BuildTaskRequest request, BuildTaskContext task) throws Throwable {
        task.output("模块 " + request.modules().size() + " 个，变体 " + request.variant());
        for (java.io.File module : request.modules()) {
            task.checkCancelled();          // 不调它，"停止构建"要等你跑完
            // ... 自己的活
        }
        if (nothingToDo) { task.skip("没有 Lua 脚本"); return null; }
        return null;                        // 返回非 null 的错误说明会中断整个构建
    }
});
```

### 调用 AI、预览并应用文件改动（宿主 API 34）

Android 插件在应用进程和插件进程中均可用。Java 插件设 `minHostApi: 34`。电脑版的 `ai()` 返回未配置接口，打开设置无操作，调用模型或预览抛出 IOException。
在文件、工程或编辑器动作的后台 `run` 中调用，或使用自己的后台线程。`ask` 和 `reviewChanges` 阻塞到完成，不能在界面线程、加载、限时查询、依赖解析或构建回调里等待用户。不要在等待时持有宿主需要的锁。

`io.github.greglee.aide.plugin.ai` 提供 PluginAi、AiRequest、AiProgress，`io.github.greglee.aide.plugin.edit` 提供 FileChanges、ChangeResult。例如在动作中：

```java
// Java 后台动作，取消或返回时为 false，不代替模型授权、预览与应用。
if (!context.confirm(title, message)) return null; // 标题最多 200 字符，正文最多 16384 字符
PluginAi ai = context.ai(); // 始终非 null；model() 仅供显示，未配置时为 null
if (!ai.configured()) { ai.openSettings(); return; }
AiRequest request = new AiRequest("Only return plain text.", "Write a short greeting.").withMaxTokens(256);
String text = ai.ask(request, null); // 或传 AiProgress：received(int) 是累计字符数，cancelled() 返回 true 可取消
File file = new File(projectRoot, "greeting.txt");
FileChanges changes = new FileChanges("Greeting").write(file, text).note(file, "Check the greeting", 1);
// 长耗时转换建议用 changes.rename(from, to, kotlin, expectedSha256) 替代三参数改名。
// expectedSha256 为发送前原文件字节的 SHA-256（小写十六进制）；预览快照不匹配则整批报 STALE，不写入。
ChangeResult result = context.reviewChanges(projectRoot, changes);
```

首次调用按插件 ID 和模型服务域名询问。用户可拒绝、仅允许这次或一直允许；换域名重新问，可在插件详情页收回。会消耗用户额度。只发送本次 system 和 user，不带工具或会话历史，不暴露地址、请求头、密钥或服务端错误。轮询配置只用第一个有效成员，不跨域重试。输入合计及回复各最多 300000 个 UTF-16 单元；maxTokens 为 0 用配置值，上限 32768。最多同时 2 个请求（含正在询问的），取消、未配置、拒绝、超限、断开、输出截断等抛出 IOException。进度回调在调用线程上，可能合并。

第一次调用 `ask` 时宿主会问用户是否允许把内容发给这个服务域名。选“仅这次”只管这一轮连续请求：超过 1 分钟没有请求，或换了域名，会再问。

文件可用根目录内的绝对路径或相对路径。write 新建或替换 UTF-8 文本，rename(from, to, text) 改名并写入新内容，delete(file) 删除，note(file, message, line) 添加提醒（0 表示整个文件，其他从 1 开始）。不允许 .git、符号链接、路径重叠或覆盖改名目标。一次最多 1000 个文件操作，含提醒最多 5000 项，前后内容合计最多 8 MiB（提醒另按字符计入）。点应用前不写项目文件。保存编辑器后重新核对，跳过已变文件；取消或没有实际应用时 applied 为 false。files 只列应用成功的路径（改名为新路径，删除为原路径）。应用失败会尝试恢复。

keepHistory(commitMessage) 建议勾选独立的 Git 改名提交；不调用则默认不勾。用户可更改并查看将提交的改名。需要同仓库、已跟踪且内容和索引干净的源文件；只用原始内容创建本地改名提交，新的文本留作未提交修改，保留其他暂存项，从不推送。

Lua 用 pcall 处理错误。示例放在后台动作里，root 是项目目录：

```lua
if aide.hasFeature("ai") and aide.hasFeature("reviewChanges") then
  if not aide.ai.configured() then aide.ai.openSettings(); return end
  local model = aide.ai.model()
  local text = aide.ai.ask{system="Plain text", user="Write a greeting", maxTokens=256,
      received=function(n) print(n) end, cancelled=function() return false end}
  local result = aide.reviewChanges(root, {title="Greeting",
      {op="write", file="hello.txt", text=text},
      {op="note", file="hello.txt", message="Check greeting", line=1}})
  if result.applied then print(result.files[1]) end
end
```

其他操作是 `{op="rename", file="old.txt", to="new.txt", text=text}` 和 `{op="delete", file="obsolete.txt"}`。与 title 并列的 `keepHistory="Rename files"` 为可选建议。

### 可组合构建方式（宿主 API 33）

新接口位于 `io.github.greglee.aide.build.plugin`。使用新接口的插件将 `minHostApi` 设为 33。旧版 `BuildTaskProvider`、`ProjectActionProvider` 和脚本执行器仍按原约定注册。旧任务默认每次执行，不能根据标题或任务 id 推断等价。

1. 用 `PluginContext.registerBuildProvider` 登记 `BuildProvider`。`descriptor()` 返回稳定 id、标题、实现版本、工程和目标类型、参数、范围和策略，宿主从插件清单确定所有者。保留 `aide.*` 给宿主。适用性检查不写文件，`describe(request)` 在后台声明本次输入输出，`execute(request, task)` 在后台同步返回 `BuildResult`。
2. 需要自动触发时，用 `registerBuildBinding` 关联本插件已注册的方式。绑定沿用独立的构建任务开关和排序。迁移现有任务时沿用原任务 id，同一 id 只注册一次。选择 `MODULE` 时宿主逐模块执行。关闭自动绑定不会禁用显式步骤。
3. 可用 `registerBuildConfigurationProvider` 提供只读 `ConfigurationPreset` 列表。步骤引用带所有者的操作，`dependsOn` 仅引用预设中先前声明的步骤，`runTarget` 指定由哪一步交付运行产物。注册本身不会切换工程默认配置。长按运行按钮可打开构建面板中的“构建配置”。点预设可单次运行。需要设为默认时先用行尾菜单复制到当前工程。原生入口仍可单独使用，已有单测、重建和自动化构建保持原目标。

构建面板和配置列表的首行标出本工程的默认项。自定义配置为默认时，原生构建保留单独入口。工程配置的“添加步骤”支持自定义构建命令和 Gradle 构建命令，可直接输入或从已存命令和常用任务复制。保存的是命令副本。执行时使用构建面板选择的环境、额外变量和工程工作目录。Gradle 步骤填写任务与参数，工程带有完整 Wrapper 时优先使用它。命令以非交互方式执行，每次都等待退出，非零退出码会中断后续步骤。命令本身不触发安装。

插件预设对 host 只能引用 aide.native。工程私有命令和本地配置引用仅在用户编辑器内可用，插件不能以预设注入宿主命令或间接调用含命令的本地配置。

例如，生成器插件 org.example.generator 声明方式 sample.generate。预设先生成，再执行 owner 为 host、operation 为 aide.native 的原生步骤，并将 runTarget 指向该步骤的 id。原生方式使用 SELECTED 和空参数。runTarget 为空表示只构建。当前自动启动目标仅支持配置直接声明的原生步骤。子配置引用按工程中的稳定 ID 展开，启动由最外层配置统一决定。配置的存储版本、工程目录和提供者版本由宿主校验。已保存的步骤在插件卸载时保留，版本变动后需检查并重新保存。

阶段挂点与显式步骤共用本轮执行标识。后续导出在最后一个原生目标的产物通过校验且 after_package 收尾后执行。导出失败、停止、项目切换、调用方卸载或运行文件发生变化都不会自动启动。BuildResult.artifacts 只能列出已声明输出或写入范围中的可读文件，按普通文件登记。自动调用与显式调用仍使用各自的步骤记录。

`BuildRequest` 冻结根执行和本次调用的标识、来源、位置、模块、目标、变体、参数与强制重建代次。显式调用没有阶段。生成器使用 `IF_INPUTS_CHANGED`，只有同一根执行内、明确可追踪的成功结果可以复用。跨阶段等价要显式设置 `equivalent`。需要列出工具、标准库、依赖、源码、选项、必须输出和写入范围，目录按包含与排除规则检查内容。共用目录只声明本插件的文件。使用绝对规范路径。输出只允许位于当前工程、已选择的模块和插件自己的数据目录内。解析到的 Maven 仓库仅允许读取。

外部状态不可追踪时将 `complete` 设为 false。带外部副作用的操作使用 `ALWAYS`，`ONCE` 只适合没有可变输入或文件的初始化。收到停止时检查 `task.checkCancelled()` 并回收子进程。写入结束、必需产物可读后才允许返回成功。失败原因优先于普通跳过，复用由宿主决定。禁止从执行函数重新触发运行按钮。

Lua 用 `aide.hasFeature` 分别探测 `buildProvider`、`buildBinding`、`buildPreset`。下面的示例仅在实际构建前输出当前模块，保留开关控制。

```lua
if aide.hasFeature("buildProvider") and aide.hasFeature("buildBinding") then
  aide.buildProvider {
    id = "demo.module", title = "Module", version = "1",
    scope = "module", policy = "always",
    describe = function(r) return { complete = false } end,
    run = function(r, task)
      task:checkCancelled()
      task:output(r.modules[1])
      return { status = "succeeded", changed = false }
    end
  }
  aide.buildBinding { id = "demo.before", operation = "demo.module", phase = "before_build" }
end
```

### 可用阶段

| `BuildPhase` | id | 位置 | 适合做什么 |
|---|---|---|---|
| `BEFORE_BUILD` | `before_build` | 构建刚开始，任何源码生成之前 | 清理产物、生成配置、校验工程 |
| `BEFORE_AAPT` | `before_aapt` | Android 资源处理前 | 生成本轮资源 |
| `AFTER_AAPT` | `after_aapt` | Android 资源处理成功后 | 检查资源产物 |
| `BEFORE_AIDL` | `before_aidl` | Android AIDL 开始前 | 生成接口输入 |
| `AFTER_AIDL` | `after_aidl` | Android AIDL 成功后 | 检查生成的接口 |
| `AFTER_SOURCE_GENERATION` | `after_source_generation` | 核心库脱糖 / KSP / APT 都结束，引擎编译之前 | 再生成一批会被编译进去的源码 |
| `AFTER_COMPILE` | `after_compile` | 编译通过诊断检查，NDK 与打包之前 | 校验 class 产物、生成附加文件 |
| `BEFORE_PACKAGE` | `before_package` | Android NDK 结束后或 Java 打包前 | 调整打包输入 |
| `AFTER_PACKAGE` | `after_package` | 最终打包产物可读后 | 在已有产物之上再生成别的产物（AAB / APKS / 按模板组装的包） |

### 约定与限制

- 每个步骤在构建任务列表里占一条：有状态、耗时、输出，长按可复制；"停止构建"会中断它。
- `run` 在构建的后台线程上执行：**不要碰界面**，不要长期持有 Activity，耗时循环里要调
  `task.checkCancelled()`。
- 返回非 null 的错误串或抛异常都会**中断整个构建**；"这次没事可做"请调 `task.skip(原因)`
  再返回 null，任务列表显示"已跳过"而不是"成功"。
- `appliesTo` 返回 false 时这一步连任务条目都不出现；`appliesTo` 自己抛异常只会跳过这一步，
  不会中断构建。
- `id()` 必须稳定且全局唯一（建议 `<插件id>.<任务名>`），它同时是插件详情页里那个开关的键
  （`FeatureToggles.BUILD_TASK`），用户关掉后这一步就不再执行。
- 只允许读写工程目录与 `context.getDataDir()`。
- **打包的中途（dex / zipalign / 签名 之间）不开放**：那一段跑在独立的 `:PackagingService`
  进程里，那边不加载插件 dex。现有的 DEX 加固是靠 `build.gradle` 的 DSL 开关驱动的，不是直接
  调插件对象。详见 `docs/design/pluggable-language-support.md`。
  打包**之后**可以插，见下面的 `AFTER_PACKAGE`。
- 启动、空闲重连和纯资源刷新不会执行构建步骤。多目标构建仅在首个目标之前执行一次 `before_build`，在最终产物就绪后执行一次 `after_package`。新增的五个挂点需要支持这些阶段的宿主，旧版可用 `BuildPhase.of(id)` 判断。

### 打包之后：产物与工具信息（宿主 API 5）

`AFTER_PACKAGE` 和前面各阶段有两点不同：

- **只有构建成功才会走到这里**，失败的构建不跑这一阶段；
- 这一阶段的失败**不会**把构建结论改成失败，也不回滚已产出的 APK —— APK 已经是用户的成果，
  失败只体现在你这一条步骤上。

只有这个阶段的 `BuildTaskRequest` 带产物与工具信息，前面各阶段这些字段一律是 `null` / `-1`
（那时候还没有产物），所以**必须判空**：

| 方法 | 内容 |
|---|---|
| `apk()` | 本次产出的 APK |
| `resourcesAp()` | aapt2 产出的 `resources.ap_`（在构建缓存目录里，不在 APK 旁边） |
| `outputDir()` | 产物目录 |
| `applicationId()` | 实际打进包的 applicationId |
| `minSdk()` / `targetSdk()` / `compileSdk()` | API 级别，取不到是 `-1` |
| `isLibrary()` | 库模块（没有可安装的 APK，AAB/APKS 这类产物也不适用） |
| `aapt2()` | aapt2 可执行文件 |
| `androidJar()` | 编译用的 Android boot jar |

产出的附加产物用 `BuildArtifacts.register` 登记，宿主会在任务列表里给它一条，显示完整路径，
可安装的还带安装动作：

```java
// io.github.greglee.aide.build.plugin.BuildArtifact / BuildArtifacts
BuildArtifacts.register(BuildArtifacts.session(),
        new BuildArtifact("com.example.bundle.aab",      // 稳定 id，建议 <插件id>.<产物名>
                BuildArtifact.KIND_AAB,                  // KIND_APK / KIND_AAB / KIND_APKS / KIND_OTHER
                aabFile, "App Bundle", false));          // 标题、是否提供安装动作
```

- 登记按构建会话隔离：新构建开始时上一次的登记自动失效，任务列表不会显示旧文件。
- 文件必须真实存在，否则忽略；一次构建最多登记 `BuildArtifacts.MAX_PER_SESSION` 个。
- `KIND_AAB` 与 `KIND_OTHER` **一律不给安装动作**，你写 `true` 也不给 —— AAB 装不到设备上。
- `KIND_APKS` 目前登记为可安装，但宿主走的还是单包安装路径；多 split 的
  `install-multiple` 通道还没接，接上之前不要指望那个按钮能装 `.apks`。

### Maven 库与生成资源（宿主 API 22）

各阶段的 `BuildTaskRequest` 都带上工程解析好的 Maven 依赖，插件也可以往模块里加资源（例如官方插件 AboutLibraries
代替同名 Gradle 插件生成 `raw/aboutlibraries.json`）。用到它们的插件 `minHostApi` 写 22。

| 方法 | 内容 |
|---|---|
| `mavenLibraries()` | 依赖图里选中的库（`build.plugin.MavenLibrary`）：`group()`、`name()`、`version()`（解析后的版本）、`classifier()`、`file()`（jar 或解压后的 aar 目录）、`pom()`；没有的为 `null`。不含测试依赖、平台（BOM）与 libs、flatDir 下的本地 jar；所有模块合在一起，不按变体分。还没解析过依赖时为空表 |
| `mavenRepositories()` | 本地 Maven 仓库，按查找顺序；父 POM 按 `<仓库>/<group 路径>/<name>/<version>/<name>-<version>.pom` 在这里找 |
| `generatedResDir(module)` | 模块的插件生成资源目录 `<模块>/build/generated/aide-plugins/res`（`BuildTaskRequest.GENERATED_RES`） |

- 在 `BEFORE_BUILD`、`BEFORE_AAPT` 写进 `generatedResDir` 的资源参与这次的资源编译（排在模块自己的 main 资源后面）；
  目录由插件自己建，不再需要时自己删。不要与模块自己的资源同类型、同名、同限定符，重名会报资源重复。
- 内容没变时不要重写文件，否则资源每次都重新编译。
- 宿主不执行构建脚本：要按脚本里的设置做事（如 `aboutLibraries { … }`）时自己读 `<模块>/build.gradle`；宿主读不出的值可以由插件回填，
  见下面的“构建脚本的插件扩展（宿主 API 24）”。
- Lua 插件的 `request` 有同名字段：`mavenLibraries`（数组，每项 `group`、`name`、`version`、`classifier`、`file`、`pom`）、
  `mavenRepositories`（路径数组）、`generatedResDirs`（模块路径 → 生成资源目录）。

## APK 保护插件（宿主 API 24）

官方保护插件各用一个 `.aplug`，清单的 `minHostApi` 为 `24`，入口实现
`io.github.greglee.aide.plugin.protection.ApkProtectionProvider`。**安装并启用后，还要在模块里选择该功能**；安装不会更改已有项目配置。
StringFog 和 BlackObfuscator 可以一起使用，DexVMP、DPT Shell、Arkjiagu 三者只选一个；冲突时保留原先启用的插件并提示名称。

打包进程只加载模块选中的官方插件 ID 的已启用版本，不调用其 `onLoad`。没有启用所需插件、模块同时选了两个互斥项，或保护步骤失败时，构建会停止。

| 方法 | 执行时机与输入 |
|---|---|
| `prepareProgram(request, classes, libraries)` | StringFog 在 D8/R8 前处理 class/JAR，只读原文件，返回 `request.workRoot` 中的全部新输入 |
| `protect(request, apk)` | 其它保护插件在 D8/R8 和资源打包之后、对齐签名之前依次执行，只处理传入的 APK 副本，返回工作目录内的 APK |

`ApkProtectionRequest` 带模块路径、minSdk、ABI、映射文件与只读选项。通过 `request.tools` 调用宿主 D8、NDK 工具和任务日志；
签名校验只读取公开的证书 SHA-256，不把密钥或密码传给插件。`ApkTools` 是 APK/二进制清单操作的公共门面。
插件各自打包实现依赖，不把 API JAR 打进包；打包临时目录由宿主清理，最终对齐和签名仍由宿主完成。

## build.gradle 里的自定义任务（宿主 API 19）

模块的 `build.gradle`（或 `.kts`）可以像 Gradle 一样声明任务，任务的**类型**由插件提供，相当于 Gradle 里自定义的 Task 类：

```groovy
tasks.register('genProto', Protoc) {          // Kotlin DSL：tasks.register<Protoc>("genProto") { … }
    source = file('src/main/proto')
    outputs 'java', 'kotlin'
    dependsOn 'prepareProto'
}
task prepareProto(type: Exec) {               // AIDE+ 自带的 Exec / Copy / Delete，与 Gradle 同名
    commandLine 'sh', '-c', 'mkdir -p build/generated/proto'
}
preBuild.dependsOn 'genProto'                 // 接进构建；也可以写 tasks.named('preBuild') { dependsOn 'genProto' }
```

```java
context.registerTaskType(new TaskTypeProvider() {      // io.github.greglee.aide.build.plugin.TaskTypeProvider
    @Override public String id() { return "com.example.protoc.Protoc"; }
    @Override public String type() { return "com.example.Protoc"; }   // 脚本里写 Protoc 或 com.example.Protoc 都认
    @Override public String run(DeclaredTask task, BuildTaskRequest request, BuildTaskContext ctx) throws Throwable {
        File source = task.file("source");             // 相对路径按模块目录；读不出值时为 null
        List<String> outputs = task.strings("outputs");
        ctx.output("protoc " + source + " → " + outputs);
        return null;                                    // 非 null 为失败原因
    }
});
```

**什么时候跑**（与 Gradle 相同，只有接进构建的才在构建时跑；其余只能从“构建”菜单的“build.gradle 里的任务…”单独运行）：

| 脚本里的写法 | 在 AIDE+ 构建的哪个阶段跑 |
|---|---|
| `preBuild` / `pre<变体>Build` / `generate<变体>Sources` / `process<变体>Resources` `.dependsOn 'x'` | `before_build` |
| `compile<变体>JavaWithJavac` / `compile<变体>Kotlin` / `javaPreCompile<变体>` `.dependsOn 'x'` | 不晚于 `after_source_generation` |
| `x.dependsOn 'compile<变体>JavaWithJavac'`，或 `compile….finalizedBy 'x'` | `after_compile` |
| `assemble` / `assemble<变体>` / `package<变体>` / `build` `.dependsOn 'x'` | 不晚于 `after_compile` |
| `assemble<变体>.finalizedBy 'x'`、`x.dependsOn 'assemble<变体>'` 且被接进构建 | `after_package` |

在允许的范围里取最早的阶段；声明的任务之间按 `dependsOn` / `finalizedBy` 排先后（被依赖的一并接进构建）。带变体名的只对那个变体算，
`enabled = false` 的不跑；要求矛盾（既要在 preBuild 之前、又要在编译之后）的记为“已跳过”并说明。写在 `if` / `for` / `try` 里的不算；
`afterEvaluate { }`、`tasks.named('x').configure { }` 里的照常算。

**`DeclaredTask` 里有什么**：`name()`、`type()`、`module()`、`projectRoot()`、`phase()`、`dependsOn()`、`line()`、`settings()`（配置块里每一句：
`name = value`、`name value`、`name(a, b)` 都算，`dependsOn` / `finalizedBy` / `doFirst` / `doLast` 除外），以及取值的
`string(名)`、`strings(名)`（列表展开，`args 'a'` 与 `args = ['b']` 都算）、`file(名)` / `files(名)`、`bool(名, 默认)`、`map(名)`
（`environment 'A', 'b'`、`environment A: 'b'` 都算）。AIDE+ **不执行脚本**：能直接读出的才有值——字面量、列表、映射、字符串模板里的
`$buildDir` / `$projectDir` / `$rootDir`、`file('x')`、`rootProject.file('x')`、`layout.buildDirectory.dir('x')`、`+` 拼接（路径都换成绝对路径）；
**变量**在用到的地方求值回填（宿主更新后即有，插件不用改）：按 Gradle 的查找顺序找到定义——脚本里的局部变量（`def x = …`、`val x = …`，写在任务配置块里的也算）、`ext.x` / `ext { }` / `extra["x"]` / `val x by extra(…)`、模块与根目录的 `gradle.properties`、根脚本的 `ext`、`apply from` 引入的脚本、版本目录，以及 `findProperty('x')`、`rootProject.ext.x` 等写法；变量引用变量也行。定义写在 `if` / 循环 / `try` 里等不一定执行的地方、方法调用的结果、环境变量、嵌套的配置块读不出，`Setting.isResolved()` 为 false，`unresolved()` 给出原文（宿主会在任务列表里提示）。任务配置块里单写的 `name`、`description`、`group` 等是任务自己的属性，不按工程的同名值回填。
`doFirst` / `doLast` 里的代码不执行。

**自带的类型**（脚本在 Android Studio 里照样能用）：

| 类型 | 认的设置 |
|---|---|
| `Exec` | `commandLine` 或 `executable` + `args`、`workingDir`（默认模块目录）、`environment`、`ignoreExitValue`；在设置里“构建命令的终端环境”中运行，输出进任务列表 |
| `Copy` | `from`（可多个）、`into`、`include` / `exclude`（Ant 风格，`**` 跨目录） |
| `Delete` | `delete`（可多个） |

`Copy` / `Delete` 只碰工程目录以内的路径。没写类型（`task x { doLast { … } }`）或没有插件提供这个类型的任务，构建时记为“已跳过”并说明，不让构建失败；
从菜单单独运行时算失败。约束与构建步骤相同：`run` 在后台线程，耗时循环里调 `ctx.checkCancelled()`，只读写工程目录与插件数据目录。
与已有类型同名（按简单名比较，含自带的三种）时这一个被跳过，记为冲突。进程隔离的插件同样可用。

Lua：

```lua
if aide.hasFeature("taskType") then
  aide.taskType {
    id = "com.example.lua.Banner",
    type = "Banner",                         -- build.gradle：tasks.register('banner', Banner) { text = 'hi' }
    run = function(task, request, ctx)       -- task.settings.text[1]、task.maps.environment、task.module、task.unresolved
      ctx:output("banner: " .. tostring(task.settings.text and task.settings.text[1]))
    end,
  }
end
```

## 构建脚本的插件扩展（宿主 API 24）

AIDE+ 不执行构建脚本，读不出、做不了的部分可以由插件补上，三样都不改 build.gradle（同一份工程在 Android Studio 里不受影响），
都支持进程隔离的插件与 Lua 插件。用到它们的插件 `minHostApi` 写 24。

### 追加源码目录

```java
context.registerSourceDirectories(new SourceDirectoryProvider() {   // io.github.greglee.aide.build.plugin.SourceDirectoryProvider
    @Override public String id() { return "com.example.proto.sources"; }
    @Override public List<SourceDirectory> directories(SourceDirectoryRequest request) {
        if (!new File(request.module(), "src/main/proto").isDirectory()) return Collections.emptyList();
        return Arrays.asList(
                SourceDirectory.main(SourceDirectory.Kind.JAVA, new File("build/generated/proto/java")),   // 相对模块目录
                new SourceDirectory(SourceDirectory.Kind.RES, "debug", new File("/sdcard/shared/res")));
    }
});
```

- 效果与 `sourceSets.<源码集>.<类型>.srcDir '<目录>'` 相同：追加在脚本配置的（或默认的）目录后面。`Kind` 有 `JAVA`、`KOTLIN`、`AIDL`、
  `RES`、`ASSETS`、`JNI_LIBS`、`RESOURCES`；源码集是 `main`、产品风味名或构建类型名。
- java / kotlin / aidl 参与编译、代码分析、补全与跳转；res / assets / jniLibs / resources 参与资源编译与打包（库模块的 AAR、JAR 也算）。
- 工程里还不存在的目录宿主先建好（引擎只收录存在的目录），之后在构建步骤里（`BEFORE_BUILD`、`AFTER_SOURCE_GENERATION`）写进去的
  源码参与这次编译；工程以外的目录必须已经存在，否则忽略。
- `directories` 可能在界面线程上调，只算路径、不生成文件。宿主按模块记住结果，打开 / 重新加载工程与调 `refreshBuildModel()` 时重新问；
  登记与停用插件后工程自动刷新一次。

### 查询项目、订阅变化和调整依赖（API 33 可选扩展）

Java 从 `PluginContext.project()` 进入，返回 `io.github.greglee.aide.plugin.project.ProjectAccess`。Lua 使用 `aide.project`。宿主和插件最低版本都可保持 33。早期 33 和部分同级宿主没有这些能力，请用本次 SDK 编译并逐项探测。

| 能力名 | Java | Lua |
|---|---|---|
| `project.snapshot` | `snapshot()` | `aide.project.snapshot()` |
| `project.repositories` | `repositories()` | `aide.project.repositories()` |
| `project.dependencies` | `registerDependencies(provider)` | `aide.project.registerDependencies{...}` |
| `project.modules` | `registerModules(provider)` | `aide.project.registerModules{...}` |
| `project.observe` | `observe(listener)` | `aide.project.observe(callback)` |
| `project.reload` | `requestReload(scope)` | `aide.project.requestReload(scope)` |
| `project.build` | `BuildRequest.projectView`、`BuildTaskRequest.projectView()` | `request.projectView` |

#### 模块和仓库

查询只读取宿主已发布的数据。`ProjectView` 的项目编号、修订号、工程根、选中模块目录和变体分别在 `projectId()`、`revision()`、`root()`、`selectedModule()` 和 `variant()`。按 `modules()` 遍历，用 `module(":app")` 或模块绝对目录查询。目录映射不唯一时按目录查找返回 `null`。查询不会触发脚本解析、下载、打开或保存工程。

- `Module` 包含路径、目录、类型、变体、源码根、命名空间、应用 ID 和 SDK 信息。Android 库的 `APPLICATION_ID` 为 `NOT_APPLICABLE`。不要用应用 ID 代替命名空间。
- `directModules()` 列出宿主记录的直接模块依赖。`view.dependencyPaths(":app")` 给每个可达模块返回一条最短路径，遇环停止。`compileModules()` 按编译输入给出可见模块。
- `declared()` 是模块脚本声明，`effective()` 是已应用插件规则的声明，`resolved()` 是可从该模块类路径确认的依赖。检查各项的 `kind()`、`configuration()`、`notation()`、`exclusions()`、`transitive()`、`selectedVersion()` 和 `file()`。未能唯一对应声明时，配置可为空，行号为 0。全工程 Maven 选择见 `selectedLibraries()` 和 `selectedLibrariesStatus()`，不能据此断定某个模块使用了该库。
- 先看 `view.status()`，再看 `module.status(ProjectView.Field.RESOLVED)` 等字段状态。只有 `AVAILABLE` 的空列表表示已确认没有条目。`PARTIAL` 只包含能确认的部分。`UNRESOLVED` 表示尚未确定，`FAILED` 表示采集失败，`UNAVAILABLE` 表示能力或连接不可用，`NO_PROJECT` 表示当前无工程。
- 无工程时也可单独查询 `repositories()`。`roots()` 按搜索顺序保留已发布的本地目录，包括不存在的目录和重复项。`downloadDirectory()` 单独给出下载目录，未知时为空。若要和某次工程查询对应，使用 `view.repositories()`。仓库设置变化后，下一次发布使用新值。

#### 仅调整内存中的依赖

把引用可选类型的代码放在单独的适配类中。入口只引用原有类型。以下示例只调整工程根目录下 `app` 模块的 `implementation` 直接依赖。给同一条声明改版本并排除子项时，两项编辑都引用回调开始时的声明。

```java
import io.github.greglee.aide.build.plugin.DependencyProvider;
import io.github.greglee.aide.plugin.PluginContext;
import io.github.greglee.aide.plugin.project.ProjectAccess;
import java.io.File;
import java.util.ArrayList;
import java.util.List;

final class ModuleRules {
    static boolean install(PluginContext context) {
        ProjectAccess project = context.project();
        if (!project.supports(ProjectAccess.DEPENDENCIES)) return false;
        project.registerDependencies(new DependencyProvider() {
            public String id() { return "com.example.compat"; }
            public List<Edit> dependencies(Request r) {
                List<Edit> edits = new ArrayList<>();
                if (!r.module.equals(new File(r.projectRoot, "app"))) return edits;
                for (Declaration d : r.effective) {
                    if ("implementation".equals(d.configuration) && "demo:widget:1".equals(d.gav)) {
                        edits.add(Edit.version(d, "2"));
                        edits.add(Edit.exclude(d, "demo", "legacy"));
                    }
                }
                return edits;
            }
        });
        return true;
    }
}
```

在插件加载时调用适配类。旧接口的类型引用也应按所支持的最早宿主隔离。

```java
boolean available;
try {
    available = ModuleRules.install(context);
} catch (NoClassDefFoundError | NoSuchMethodError missing) {
    available = false;
}
if (!available) {
    // 只在缺少能力时启用旧路径。注册冲突由 context.conflicts() 报告。
}
```

新旧 Maven 提供者共用注册顺序和 ID。新请求的 `declared` 是支持调整的原始直接声明，`effective` 包含前序提供者的结果。`variant` 未知时为 `null`，按变体生效的规则此时应返回空列表。声明 ID 只用于当前请求，跨项目、模块、变体和修订不可复用。只处理普通 `dependencies` 块中的 `implementation`、`api`、`compileOnly` 和 `runtimeOnly` 直接 Maven 坐标。项目、文件、平台和其他配置保持原状。

| 操作 | 效果 |
|---|---|
| `Edit.add(scope, gav)` | 增加直接依赖。同一配置已有同组同构件的不同版本或不同属性时拒绝本批操作。 |
| `Edit.remove(d)`、`Edit.replace(d, gav)` | 移除或替换选中的声明。其他声明保持原状。 |
| `Edit.version(d, version)` | 只改版本，保留配置、分类器、`@aar` 或 `@jar`、传递开关和排除项。 |
| `Edit.exclude(d, group, module)`、`Edit.include(d, group, module)` | 增加或撤回所选依赖上的一条排除规则。至少给出一项，另一项可用 `null` 表示任意值。 |
| `Edit.transitive(d, value)` | `false` 保留直接构件并停止从这一条边引入子依赖。`true` 开启传递，`null` 恢复本批开始时的值。 |

其他路径仍可引入同一构件。回调只计算规则，不要反查工程、请求刷新、联网或写文件。无修改返回空列表。新提供者无答复、抛出异常或任一编辑无效时，整批放弃，保留前面成功的提供者。停用时宿主按剩余提供者重算。宿主不会改写工程脚本，独立运行外部 Gradle 也不会自动获得这些改动。

#### 动态模块依赖与虚拟 Java 库

插件加载时探测 `project.modules` 并登记提供者。AIDE+ 内置构建在工程初始化时查询，其结果不会写进用户的构建脚本。独立运行外部 Gradle 时需另行配置。插件只提供模块信息，虚拟库无需自己的构建脚本、清单或固定源码布局。

以下代码放在单独的适配类中，入口按上面的示例处理旧版 API 33。工程里的 `:app` 可直接依赖两个任意目录下的 Java 源码组成的共享库。

```java
import io.github.greglee.aide.build.plugin.ModuleProvider;
import io.github.greglee.aide.plugin.project.ProjectAccess;
import java.io.File;
import java.util.Arrays;
import java.util.Collections;

final class SharedSources {
    static boolean install(ProjectAccess access) {
        if (!access.supports(ProjectAccess.MODULES)) return false;
        access.registerModules(new ModuleProvider() {
            public String id() { return "com.example.shared"; }
            public Result modules(Request r) {
                if (!r.modules.containsKey(":app"))
                    return new Result(Collections.emptyList(), Collections.emptyList());
                Library library = new Library(":virtual:com.example.shared",
                        Arrays.asList(new File("shared/code"), new File("generated/common")),
                        Collections.emptyList(), Collections.emptyList(), "11");
                return new Result(Collections.singletonList(library),
                        Collections.singletonList(new Edge(":app", library.id)));
            }
        });
        return true;
    }
}
```

Lua 的等价写法如下。

```lua
if aide.hasFeature and aide.hasFeature("project.modules") then
  aide.project.registerModules{
    id = "com.example.shared",
    modules = function(r)
      if not r.modules[":app"] then return {} end
      local id = ":virtual:com.example.shared"
      return {
        libraries = {{id=id, sources={"shared/code", "generated/common"}, javaLevel="11"}},
        edges = {{from=":app", to=id}}
      }
    end
  }
end
```

- 请求含 `projectRoot`、可空的 `variant`、`revision` 和 `modules`。后者将真实模块的逻辑路径映射到目录。Java 使用 `File`，Lua 使用字符串。
- `Library(id, sources, jars, maven, javaLevel)` 的 ID 在工程内唯一，格式为 `:virtual:[a-zA-Z0-9_][a-zA-Z0-9_.-]*`。建议带插件名前缀。源码根和本地 JAR 使用绝对路径或工程根相对路径。Maven 只填 `group:artifact:version`，选择提供 Java JAR 的库。Java 级别可省略（Java 传 `null`）或使用宿主支持的十进制字符串。
- `Edge(from, to)` 表示使用方依赖库，填写逻辑模块路径。可只返回边，例如 `:app` 依赖现有 `:lib`。多个使用方引用同一 ID 即可共享一个库。请勿重复把共享源码登记到使用方的源码根。提供者按注册顺序执行，跨插件引用的库须由先注册的提供者声明。若注入依赖与脚本共同形成环，本次加载回退到原工程图。
- 回调应只计算声明，禁止反查工程、重载、联网或写文件。需要生成源码时在构建任务中写入已声明的目录。Lua 列表使用从 1 开始的连续数组。ID 冲突、未知端点或非法声明会导致这批结果被忽略。只有从当前应用可达的虚拟库会进入工程快照，动态依赖显示在有效依赖中，来源行号为 0。虚拟库只参与 Java 编译和类、JAR 打包，不从源码目录收集资源。拓扑更改后在回调外请求 `requestReload("structure")`。

#### 通知、重载与构建

用 `observe(listener)` 异步接收变化，结束时调用订阅的 `close()`。事件含 `projectId`、`revision`、`scope`、`requestId`、`state`。工程打开、关闭、切换、变体、模型或仓库改变后，重新读取最新快照。隔离进程查询时若连接中断或分页期间修订变化，请在下一次通知后重读。

`requestReload("sources")` 更新源码根，`"dependencies"` 重算依赖，`"structure"` 重新检查工程结构。同一工程、变体和范围的待处理请求会合并，返回同一个 ID。请求未接受时返回 `null`。回执为 `queued`、`deferred`、`success`、`cancelled`、`failed`。存在未保存文档、构建、调试或依赖下载时会推迟。切换项目或变体会取消过期请求。插件重载不会主动保存文档或结束调试。原来的 `refreshBuildModel()` 仍可使用。

构建中优先使用请求携带的 `projectView`，自动步骤与显式步骤共享会话数据。已知为空或不完整的结果仍按本次请求处理，不追加后来改变的仓库。旧构造或旧协议可能没有该值。`generation` 仍表示构建代次，和工程快照修订号分别判断。

#### Lua 示例

```lua
if aide.hasFeature and aide.hasFeature("project.snapshot") then
  local view = aide.project.snapshot()
  local app = view.module(":app")
  if app and app.status.DIRECT_MODULES == "AVAILABLE" then
    for _, name in ipairs(app.directModules) do print(name) end
  end
end
if aide.hasFeature and aide.hasFeature("project.repositories") then
  local repos = aide.project.repositories()
  if repos.downloadDirectory then print(repos.downloadDirectory) end
end
```

Lua 用字段名读取对应值。`view.dependencyPaths(":app")` 返回模块路径到路径数组的映射。`aide.project.observe(callback)` 返回带 `close()` 的句柄。`aide.project.registerDependencies{ id = "com.example.rules", dependencies = function(r) ... end }` 的回调返回连续数组。修改版本的一项可写为 `{action="version", id=d.id, configuration=d.configuration, expected=d.gav, value="2"}`，其中 `d` 取自 `r.effective`。传递开关可填布尔值或 `"inherit"`，无修改返回 `{}`。

### 调整模块 Maven 依赖（宿主 API 33 扩展）

宿主读取 Gradle 模块时按注册顺序查询提供者，将结果用于依赖解析和编译。构建脚本与模块属性编辑器保留原声明。Java 插件使用 `io.github.greglee.aide.build.plugin.MavenDependencyProvider`，清单可维持 `minHostApi` 33。早期 API 33 宿主没有这个接口。兼容这些宿主时，把下方的注册逻辑放入单独的类，入口调用该类的静态方法时捕获 `NoClassDefFoundError` 或 `NoSuchMethodError`，保留原有依赖处理方式。编译时使用包含新接口的 API 33 jar。宿主只会在同级内置 jar 的顶层类完整覆盖并多于旧版时更新旧桩。

```java
context.registerMavenDependencies(new MavenDependencyProvider() {
    @Override public String id() { return "com.example.extra.libs"; }
    @Override public List<Edit> dependencies(Request request) {
        if (!new File(request.module, "src/main/example").isDirectory()) return Collections.emptyList();
        return Collections.singletonList(Edit.add("implementation", "com.example:helpers:1.2.0"));
    }
});
```

- `request.module` 和 `projectRoot` 为目录。`declared` 是当前模块可编辑的直接声明快照，含前面提供者的改动，每项有 `configuration` 和 `gav`。仅处理 `implementation`、`api`、`compileOnly`、`runtimeOnly`。平台依赖、其他配置、本地文件和项目依赖保持原样。
- `Edit.add(scope, gav)` 在同一配置已有相同组和构件时保留先前声明。`Edit.replace(scope, from, to)` 和 `Edit.remove(scope, from)` 只处理第一条精确匹配的坐标。替换保留传递依赖开关和排除项。坐标格式为 `group:artifact:version`，可带 `@aar` 或 `@jar`。
- `new Edit(scope, from, to, fallbackAar)` 可为确定的 AAR 坐标附带插件数据目录内的相对文件路径。仅在选定相同版本且本地仓库缺包时使用该文件。
- Lua 先用 `aide.hasFeature("mavenDependencies")` 检查功能，再登记 `aide.mavenDependencies{ id = "com.example.extra.libs", dependencies = function(r) return {{ to = "com.example:helpers:1.2.0" }} end }`。回调的目录是路径字符串，返回数组每项的 `configuration` 默认取 `implementation`，可填 `from`、`to` 和 `fallbackAar`。
- 查询应快速、可重复，不联网、不写磁盘。宿主构建前会重新检查已保存的模块输入。插件设置等其他输入变化后调用 `refreshBuildModel()`。卸载会移除该插件提供的改动。

### 模块属性的构建插件快速配置页（宿主 API 35）

模块属性底部有单独的“构建插件”分组。没有适用页面时不显示，普通 Gradle 插件声明仍在“插件”页编辑。构建插件用 `registerBuildConfigPage` 注册自己的快速配置页，不用修改宿主页面。页面只在模块确实应用了匹配的 Gradle 插件时显示，未识别模块不会默认当作 Android 应用。

```java
// 在 Java 插件 onLoad 中调用。导入 io.github.greglee.aide.build.plugin.*、java.util.*、
// java.io.*、java.nio.file.Files 及 java.nio.charset.StandardCharsets。
context.registerBuildConfigPage(new BuildConfigPage() {
    @Override public String id() { return "com.example.build.settings"; }
    @Override public String title() { return "Example build plugin"; }
    @Override public Set<BuildConfigProjectType> projectTypes() {
        return EnumSet.of(BuildConfigProjectType.ANDROID_APPLICATION,
                BuildConfigProjectType.ANDROID_LIBRARY);
    }

    @Override public List<BuildConfigField> fields(BuildConfigContext context) {
        return Arrays.asList(
                BuildConfigField.builder("enabled", "Enable", BuildConfigFieldType.BOOLEAN)
                        .defaultValue(true).build(),
                BuildConfigField.builder("mode", "Mode", BuildConfigFieldType.CHOICE)
                        .defaultValue("fast").option("Fast", "fast").option("Safe", "safe").build());
    }

    @Override public Map<String, String> load(BuildConfigContext context) throws Exception {
        // 只读当前配置；没有配置时返回空 Map，字段使用默认值
        File file = new File(context.moduleDirectory(), BuildConfigFileChange.fileName(id()));
        if (!file.exists()) return Collections.emptyMap();
        Properties settings = new Properties();
        try (Reader input = Files.newBufferedReader(file.toPath(), StandardCharsets.UTF_8)) {
            settings.load(input);
        }
        Map<String, String> result = new HashMap<>();
        for (String key : settings.stringPropertyNames()) result.put(key, settings.getProperty(key));
        return result;
    }

    @Override public String validate(BuildConfigContext context, Map<String, String> values) {
        return !"fast".equals(values.get("mode")) || "true".equals(values.get("enabled"))
                ? null : "Fast mode requires the plugin to be enabled";
    }

    @Override public List<BuildConfigFileChange> changes(BuildConfigContext context, Map<String, String> values) {
        return Collections.singletonList(BuildConfigFileChange.write(
                BuildConfigFileChange.fileName(id()),
                "enabled=" + values.get("enabled") + "\nmode=" + values.get("mode") + "\n"));
    }
});
```

- `BuildConfigProjectType` 只列实际应用的模块类型：`ANDROID_APPLICATION`、`ANDROID_LIBRARY`、`ANDROID_DYNAMIC_FEATURE`、`ANDROID_TEST`、`KOTLIN_JVM`、`JAVA_LIBRARY`、`JAVA_APPLICATION`。宿主按 `plugins {}` / 旧式 `apply plugin` 的生效插件和版本目录解析；`apply false`、注释、字符串与未知插件都不算。`projectTypes()` 必须返回非空集合，没有通配符；与当前模块类型没有交集时不显示。页面不会添加 Gradle 插件。页面的 projectTypes() 声明支持范围，BuildConfigContext.projectTypes() 返回当前模块实际类型。Android 类型优先且互斥，冲突或无法解析的别名不作推断。单独使用 java 归入 JAVA_LIBRARY，Kotlin JVM 可与 application 或 java-library 同时匹配。内置混淆与加固仅向 ANDROID_APPLICATION 提供新配置，其它模块已有的配置仍保留入口。
- `fields` 支持 `BOOLEAN`、`TEXT`、`INTEGER` 与 `CHOICE`，值的 key 由插件填写，界面传入的全部是字符串。字段可用 `summary`、`hint`、`required`、`multiline` 和选项说明。`load`、`summary`、`validate` 都是只读回调；不要联网，也不要在这里写文件。
- 修改先留在模块草稿。保存时宿主检查类型、登记实例和字段，再调用 `validate` 和 `changes`。必须返回一项写入或删除，文件名为 `BuildConfigFileChange.fileName(id())`，即当前模块下的 aide-plugin-<页面 id>.properties，UTF-8 编码。无需根据模块名拼路径；根模块、嵌套模块和自定义 projectDir 都用 moduleDirectory()。示例值仅为布尔和固定选项，自由文本需按文件格式转义。
- 快捷页打开时记录文件基线；文件冲突、停用、重载、适用类型改变均阻止旧草稿写入。模块保存失败时恢复本次已写的插件文件，不覆盖期间的外部编辑。回调应快速返回，隔离进程超时视为失败。
- 页面随插件加载登记，id 与内置项或别的插件冲突时只跳过这一页，记入插件冲突；停用或卸载插件会撤销登记。隔离进程运行的 Java 插件同样可用，字段、值、校验和文件改动经现有插件通道传输。请在插件清单中声明 `"minHostApi": 35`。
- 不用 `registerBuildConfigPage` 时，现有 `registerBuildConfigurationProvider` 仍只提供构建配置预设，二者不是同一类入口。

### 变量求解器

宿主读构建脚本时求不出的值（方法调用的结果、脚本里没定义的变量、Gradle 属性、环境里才有的值）交给插件回填。插件可以自己找脚本里的变量，
把求值“翻译”成等效的 Java / Lua 逻辑：

```java
context.registerBuildVariables(new BuildVariableResolver() {        // io.github.greglee.aide.build.plugin.BuildVariableResolver
    @Override public String id() { return "com.example.git.version"; }
    @Override public Object resolve(BuildVariableRequest r) {
        // build.gradle：versionCode getGitCommitCount()   versionName gitDescribe   applicationId findProperty('appId')
        if (r.kind() == BuildVariableRequest.Kind.CALL && r.name().equals("getGitCommitCount")) return commitCount;  // 后台算好的
        if (r.kind() == BuildVariableRequest.Kind.VARIABLE && r.name().equals("gitDescribe")) return describe;
        return null;                                                // 不管的返回 null
    }
});
// 固定的值：BuildVariableResolver.of("com.example.vars", Map.of("gitDescribe", "1.2.0", "getGitCommitCount()", 42))
```

| `kind()` | 写法 | `name()` |
|---|---|---|
| `VARIABLE` | `gitCode`、`ext.x`、`project.x`、`rootProject.ext.x`、字符串里的 `$x` | 去掉 `project.`、`ext.`、`rootProject.ext.` 等前缀的名字 |
| `PROPERTY` | `findProperty('x')`、`property('x')`、`providers.gradleProperty('x')` | 属性名 |
| `CALL` | `getGitCommitCount()`、`versionOf('lib')` | 方法名（不含接收者）；`arguments()` 是宿主求得出的参数值 |
| `EXPRESSION` | 其他，如 `"git rev-list --count HEAD".execute().text` | null；看 `text()` |

- 只在宿主**自己求不出**时问：脚本、`ext`、`gradle.properties`、版本目录里写明的值照旧，插件改不了；`def x = getCode()` 这种定义了但值是方法调用的，
  问的是 `getCode()`。
- 返回 String、Integer / Long、Double、Boolean、List、Map（键为 String）；不管时返回 null。多个求解器按登记的先后，第一个不返回 null 的为准。
- 用到的地方：构建读的模块设置（versionCode、versionName、applicationId、依赖、sourceSets 等，旧的文本读法与 Groovy 读法都接了）、build.gradle
  自定义任务的设置（`Setting.isResolved()` 为 true）、新的构建脚本模型（模块属性页）。打包进程里读的打包设置（混淆规则、ABI 过滤、DEX 保护）不经过插件。
- 内置 Gradle 工程构建时，主进程按回填后的依赖声明分类。分好的组（普通依赖、`compileOnly`、`runtimeOnly`、`libgdxNatives`，含运行时文件顺序）随打包任务一起交给独立打包进程，打包进程不再自己解析构建脚本来分组，也不加载插件。只使用变量求解器的插件仍可声明 API 24。
- `resolve` 可能在界面线程上调，要快：宿主记住每一处的结果（含 null）。没来得及回答的（界面线程上超过 0.4 秒、后台超过 5 秒、插件进程还没起来）不记住，
  宿主稍后在后台再问几次，问到了就重新读构建脚本并刷新工程；较早的宿主会当作 null 记住，所以慢的值不要在 `resolve` 里算。要跑命令、联网才知道的值放到后台算，算好后调
  `context.refreshBuildModel()`：宿主丢掉记住的结果、重新读构建脚本，并在稍后刷新工程（连续调用只刷新一次，构建中时等构建结束），再问时返回新值。

### 任务执行器

`TaskTypeProvider`（宿主 API 19）按脚本里写的类型名匹配；任务执行器自己判断认不认，没写类型的任务与 Gradle 自带、AIDE+ 不认识的类型
（`Zip`、`JavaExec`……）都能认领，用插件写的等效逻辑执行。`DeclaredTask.actions()` 给出 `doFirst` / `doLast` 的原文（`kind()`、
`text()`、花括号里的 `body()`、`line()`）：

```java
context.registerTaskExecutor(new TaskExecutor() {                   // io.github.greglee.aide.build.plugin.TaskExecutor
    @Override public String id() { return "com.example.stamp"; }
    @Override public boolean accepts(DeclaredTask task) {             // build.gradle：task writeStamp { doLast { file('stamp.txt').text = new Date() } }
        return task.name().equals("writeStamp");
    }
    @Override public String run(DeclaredTask task, BuildTaskRequest request, BuildTaskContext ctx) throws Exception {
        Files.write(new File(task.module(), "stamp.txt").toPath(), new Date().toString().getBytes());
        return null;                                                  // 非 null 为失败原因
    }
});
```

- 认领的执行器优先于任务类型；多个执行器按登记的先后，第一个认领的为准。`accepts` 要快（菜单与构建前都会调），出错当作不认领。
- 什么时候跑与任务类型相同：接进构建的（`preBuild.dependsOn 'writeStamp'` 等）在对应阶段跑，其余从“构建”菜单单独运行。认领后不再提示
  “doFirst / doLast 里的代码不执行”。
- 不依赖 build.gradle 的独立任务用构建步骤（`registerBuildTask`，插在构建的某个阶段）或工程动作（`registerProjectAction`，从构建面板单独运行）。

Lua：

```lua
if aide.hasFeature("taskExecutor") then
  aide.sourceDirectories { id = "lua.proto.sources",
    directories = function(r) return { { kind = "java", dir = "build/generated/proto/java" } } end }   -- sourceSet 省略为 main
  aide.buildVariables { id = "lua.git",
    values = { gitDescribe = "1.2.0", ["getGitCommitCount()"] = 42 },   -- 按名字绑定；方法调用写“名字()”
    resolve = function(r)                    -- r.kind（"variable"、"property"、"call"、"expression"）、r.name、r.arguments、r.text、r.module
      if r.kind == "property" and r.name == "appId" then return "com.example.app" end
    end }
  aide.taskExecutor { id = "lua.stamp",
    accepts = function(task) return task.name == "writeStamp" end,    -- task.actions[1].kind / text / body / line
    run = function(task, request, ctx) ctx:output("stamp") end }
  -- 后台算出新值以后：aide.refreshBuildModel()
end
```

## 工程动作（宿主 API 6）

构建步骤的各个阶段都长在 `BuildService` 的构建流程上，而构建流程**只对已注册的工程类型启动**
（Gradle / Android / Java / Web / JS / 原生可执行）。这组有构建流程的工程类型是固定的，插件声明的工程类型（见“工程类型”）
是在终端里跑命令，不经过它，所以"不是 Android 工程"的活——比如 Lua 的打包与运行——走不到 `BEFORE_BUILD`。

这类"对着一个目录做一件事"用工程动作：与构建无关，用户从**构建面板**点一次跑一次（快捷工具栏的“构建”或长按运行按钮打开；2026-12-15 前在运行按钮弹出的菜单里）。面板里插件的动作按插件分组，同一插件有多项时折叠成一行，用户可以长按把某项从面板隐藏。

```java
context.registerProjectAction(new ProjectActionProvider() {   // io.github.greglee.aide.build.plugin
    @Override public String id() { return "com.example.lua.run"; }
    @Override public String title() { return "Run Lua"; }      // 菜单与任务列表里显示它
    @Override public int order() { return 0; }
    @Override public boolean appliesTo(java.io.File projectRoot) {
        return new java.io.File(projectRoot, "main.lua").isFile();
    }
    @Override public String run(java.io.File projectRoot, BuildTaskContext task) throws Throwable {
        task.checkCancelled();
        task.output("...");
        return null;                    // 非 null 的错误说明会显示在任务列表里（不影响构建）
    }
});
```

与构建步骤的区别：

- 没有阶段，不参与构建，**失败不影响任何构建结论**；
- 由用户主动触发，不会在构建时被动执行；
- 同样包进 `BuildTaskManager.run`，所以在任务列表里占一条，有状态、耗时、输出，"停止"能中断它；
- `appliesTo` 返回 false（或自己抛异常）时菜单里不出现这一项；
- `id()` 同时是插件详情页里那个开关的键（`FeatureToggles.PROJECT_ACTION`）。
- 只要装了提供工程动作的插件，运行按钮就会先弹菜单（第一项仍是"默认构建"，执行原来的运行项），
  所以旧行为只多一次点按。

### 接管运行按钮（宿主 API 16）

Node.js、Python、Lua 这类脚本工程没有构建，运行按钮在终端里执行内置的命令（如 `lua main.lua`）。动作覆盖 `runsProject()` 返回 true 时，
它适用的脚本工程改由它运行，例如插件自带解释器：

```java
@Override public boolean runsProject() { return true; }
```

有几个这样的动作时用 `order()` 最小的；停用了就回到内置命令。插件声明的工程类型同样适用（类型没写 `run` 时就靠它运行）；
Gradle / Java 工程的运行按钮仍是构建，要跳过构建见下一节。
这个方法有默认实现，旧宿主不调用它，所以不用为它提高 `minHostApi`。Lua 插件写 `aide.projectAction{ runs = true, … }`。

### 让运行按钮跳过构建（宿主 API 32）

Android 工程只改了脚本这类内容、装着的应用不重新构建也能看到时，动作可以代替构建：

```java
@Override public boolean skipsBuild() { return true; }         // 登记时取一次值
@Override public boolean canSkipBuild(BuildTaskRequest built, long started) {
    return installedIs(built.apk()) && onlyScriptsChangedSince(built, started);
}
```

- 点运行按钮时，这个工程、当前变体有过成功的构建才会问；返回 true 就执行 `run`，返回 false、出错或 5 秒内没有回答都照常构建。**拿不准就返回 false。**
- `built` 是上一次成功的构建：`projectRoot`、`modules`、`variant`、`apk` 有值，其余为空。用户可能取消了安装，要自己核对装着的是不是这个 APK。
- `started` 是那次构建开始的时间（毫秒），这之后改过的文件可能没编进去。
- 调用前编辑器里的内容已经存盘；构建脚本改过、设了断点或用系统调试器时宿主直接构建，不会问。
- 有这样的动作时，构建面板的第一项变成“重新构建并运行”，一定会构建。用户关掉这个动作也就恢复成每次构建。
- 两个方法都有默认实现，旧宿主不调用，不用为它们提高 `minHostApi`。Lua 插件写 `aide.projectAction{ skipsBuild = function(built, started) … end, … }`。

### 在终端容器里跑脚本

```java
context.runInTerminal(projectRoot.getAbsolutePath(), "lua 'main.lua'");
```

用的是设置里"构建命令的终端环境"（系统 Shell / Termux / Linux 容器），新开一个会话，
输出在终端里看。适合解释型语言的"运行"——那种场景需要一个真的 shell 与交互输出，
塞进构建任务列表并不合适。

**这个调用是异步的**：终端是界面组件，调用会被转到主线程，方法立刻返回，
**不代表脚本已经跑完或跑成功**，失败只写进插件日志。插件不要根据它判断运行结果。

## 交互控制台（宿主 API 20）

插件可以登记一个交互控制台：宿主给一个和运行 Java / JavaScript 程序同样的输出页（终端颜色、长按复制、点按弹出键盘），
用户在最后一行输入，每输入一行调用一次插件。适合解释器的交互模式（Lua、SQL……）、调试器的命令行等。

```java
context.registerConsole(new ConsoleProvider() {        // io.github.greglee.aide.plugin.console.ConsoleProvider
    public String id() { return "com.example.calc.repl"; }
    public String title() { return "计算器"; }
    public void start(ConsoleSession session) {
        session.write("\u001b[1m计算器\u001b[0m 输入表达式，回车求值\n> ");
    }
    public void input(ConsoleSession session, String line) throws Exception {
        session.write("\u001b[32m" + eval(line) + "\u001b[0m\n> ");   // 抛出的异常显示成红色，会话继续
    }
    public void close(ConsoleSession session) { states.remove(session.id()); }
});
// 在工程操作、文件菜单项里打开：
context.openConsole("com.example.calc.repl");
```

- **会话**：每个打开的页面是一个会话，“再次运行”开始新的会话。`session.id()` 在同一个页面里不变，插件按它保存自己的状态
  （解释器的全局变量等），在 `close` 里释放。插件在单独进程里运行时每次调用拿到的 `ConsoleSession` 对象不是同一个，按 id 认。
- **线程**：`start` / `input` / `close` 都在后台线程上按顺序调用（一个会话里不会同时跑两个，用户先输入的几行排队）。
  用户按“停止”时这次调用的线程被中断，`session.isCancelled()` 变成 true，长时间运行的代码应当检查它。
- **输出**：`session.write(text)` 马上显示，不自动换行。可以带终端颜色与字形：`ESC[31m` 等 16 色、`ESC[38;5;n` 256 色、
  `ESC[38;2;r;g;b` 真彩色、`ESC[1m` 粗体、`ESC[2m` 淡色、`ESC[3m` 斜体、`ESC[7m` 反色、`ESC[0m` 复位；`\r` 回到行首覆盖本行，
  `ESC[K` 清到行尾，`ESC[2J` 清屏。光标移动等全屏终端的序列不支持（读掉不显示）。用户输入的文字宿主已经显示，不用再输出。
- 抛出的异常显示在控制台里，不算插件故障；`id` 与别的插件重复时跳过并记为冲突。

Lua 插件：

```lua
local envs = {}
aide.console{
  id = "lua.repl", title = "Lua",
  start = function(session) envs[session.id] = setmetatable({}, { __index = _G }); session:write("Lua\n> ") end,
  input = function(session, line)
    local chunk, err = load("return " .. line, "=input", "t", envs[session.id])
    if not chunk then chunk, err = load(line, "=input", "t", envs[session.id]) end
    if not chunk then error(err, 0) end
    session:write(tostring(chunk()) .. "\n> ")
  end,
  close = function(session) envs[session.id] = nil end,
}
aide.projectAction{ id = "lua.repl.open", title = "Lua 交互", run = function() aide.openConsole("lua.repl") end }
```

## 文件菜单项（宿主 API 14）

工程动作对着整个工程，在构建面板里；**文件菜单项**对着一个文件或文件夹，出现在文件列表、项目文件树长按的菜单里，
以及编辑器菜单的“代码”里（对象是当前打开的文件）。“转换为…”“用某工具格式化”“从 .proto 生成代码”这类用它。

```java
context.registerFileAction(new FileActionProvider() {         // io.github.greglee.aide.build.plugin
    @Override public String id() { return "com.example.proto.generate"; }
    @Override public String title() { return "Generate from .proto"; }
    @Override public int places() { return FILE_BROWSER | EDITOR; }   // 默认就是两处都有
    @Override public boolean appliesTo(java.io.File file, java.io.File projectRoot) {
        return file.isFile() && file.getName().endsWith(".proto");
    }
    @Override public String run(java.io.File file, java.io.File projectRoot, BuildTaskContext task) throws Throwable {
        task.output(file.getName());
        return null;                    // 非 null 的错误说明会显示在任务列表里
    }
});
```

- **`appliesTo` 决定出不出现**：按文件类型、所在工程判断，不适用的文件返回 false，不要让菜单项常驻。它在主线程、每次弹出菜单时调用，
  只看名字、扩展名和少数几个文件在不在，不遍历目录、不读大文件、不联网；抛异常当作不适用，只跳过这一项。
- `file` 可能是文件夹（只在 `FILE_BROWSER`）；`projectRoot` 是当前工程目录，没有打开工程时为 null。
- 执行方式与工程动作相同：`run` 在后台线程，任务列表里占一条（状态、耗时、输出），“停止”能中断它。
- 执行前宿主先保存编辑器里没保存的内容，结束后重新读入被改过的文件并刷新文件列表，插件不用自己通知。
- `id()` 同时是插件详情页里那个开关的键（`FeatureToggles.FILE_ACTION`）；关掉后菜单里不再出现。
- 用了它的插件把清单的 `minHostApi` 写成 14。

## 编辑器预览

`context.registerEditorPreview(provider)`（`editorpreview.EditorPreviewProvider`，宿主 API 1 起；Lua 为 `aide.editorPreview`）给某类文件登记一种预览面板。
编辑器右上角是“代码 | 预览”切换（与 Android Studio 的 Code / Design 一样），预览时它停在预览栏右端。

- `priority(file)` 返回 `NONE` 表示不处理这个文件，否则数字大的优先；内置的 Markdown、布局（`res/layout*/*.xml`，宿主 API 23 起内嵌只读画布）、
  HTML、SVG、表格等都是这样登记的，插件可以用同样的文件类型。
- 几种预览都能处理同一个文件、用户又没选过时，第一次点“预览”会问用哪个：勾选“以后 *.xx 文件都用这个”就记下来（设置 › 文件类型与处理者 里能改），
  不勾只在这次运行里记住。之后点“预览”旁的 ▾ 可以换。
- **只在某些工程里用**（宿主 API 23）：`file.projectTypes()` 是当前工程的种类（内置的 `android`、`java`、`python`、`flutter`、`lua` 等，
  以及插件声明的工程类型 id），`file.projectRoot()` 是工程目录，`file.inProject(types, markers)` 按与文件图标相同的规则判断
  （两项都空时总是 true；写了任一项时工程是其中一种类型，或根目录下有其中一个文件 / 文件夹）。在 `priority` 里用它返回 `NONE`。
  隔离运行的插件也拿得到（宿主把工程信息一起传过去）。Lua 写 `projectTypes = {"android"}`、`markers = {"pubspec.yaml"}`。
- 预览读取编辑器当前内容（含未保存的修改）；`textChanged` 在编辑后调用，自己决定多久刷新一次。

## 编辑扩展（宿主 API 26）

使用这些接口的插件写 `"minHostApi": 26`。Java 类型在 `io.github.greglee.aide.plugin.editor`。四种注册都返回 `void`，都能单独开关，卸载时自动撤销。Java 实现 `EditorProvider` 的 `String id()` 和 `List<String> filePatterns()`；注册时宿主复制元数据，这两个方法及 `priority()` 必须直接返回常量，不得做 I/O。id 用插件 id 加后缀（ASCII 字母或数字开头，可含 `._-`，最长 128）。文件名模式最多 64 条，不分大小写，如 `*.demo`、`Makefile`、`*`；空列表表示全部。Lua 用 `extensions = {'demo'}`，省略表示全部。按需限定文件，避免处理无关内容。

| PluginContext 注册方法 | Java 回调或数据 | 行为 |
|---|---|---|
| `registerEditorHighlighter(EditorSyntaxHighlighter provider)` | `List<EditorHighlight> highlight(EditorHighlighterContext ctx)`，可选 `int priority()`（默认 0） | 既有或新后缀都适用。最多尝试 4 个，优先级从高到低，同优先级按 id；首份有效非空结果仅覆盖指定范围，其余沿用引擎、LSP、TextMate 或声明式着色。 |
| `registerEditorCompletionProvider(EditorCompletionProvider provider)` | `List<EditorCompletionItem> complete(EditorCompletionContext ctx)` | 在原补全请求返回后追加，按名称前缀忽略大小写匹配，同名保留原候选，最多 100 项。不新建语言服务器。 |
| `registerEditorSnippet(EditorSnippet snippet)` | `new EditorSnippet(id, trigger, title, body, filePatterns)` | 静态片段无需回调。触发词为字母或下划线开头的 ASCII 标识符，最多 128 字符，正文最多 32768。用户片段同名优先，成员访问后不展示；沿用缩进、`${1:name}`、`$0` 和 Tab 跳转。 |
| `registerEditorEventListener(EditorEventListener listener)` | `void onEvent(EditorEvent event)` | 只读事件 `OPENED`、`CONTENT_CHANGED`、`SAVED`、`CLOSED`（Lua 小写）。`path`、`version`，变化附零基 `startLine/startColumn/endLine/endColumn`，末端不含。250 ms 内仅发最后一处变化，保存和关闭前冲刷待发变化；不含全文，不可阻止保存。 |

高亮上下文 `path`、`text` 为编辑器快照（换行 `\n`，最多 262144 个 UTF-16 单元）。`new EditorHighlight(start, end, EditorHighlight.Kind.KEYWORD)` 按全文零基 UTF-16 `[start,end)`，最多 10000 段，按起点递增、非空、不重叠、不可越界；无效结果整份忽略。主题样式：`KEYWORD IDENTIFIER NAMESPACE TYPE FUNCTION OPERATOR SEPARATOR LITERAL PREPROCESSOR COMMENT DOCUMENTATION STRING NUMBER`。Lua 表用 `['end']`；Lua 字节下标不能直接作为 UTF-16 偏移。

**语言插件的语义着色**　声明语言并注册匹配文件的高亮器和语言服务器。高亮器直接按快照提供基础色，无需连接宿主的客户端。主服务器的 languageId 要与语言声明匹配，初始化返回 semanticTokensProvider.legend 和 full 支持。宿主在文档同步后后台请求 textDocument/semanticTokens/full，按服务端的 legend 解读相对位置和 UTF-16 长度。变量、参数、类型、方法、属性、事件和 decorator 会使用主题中的相应样式。范围由服务端决定，前缀需要着色时一并计入。服务端做源码转换后，返回坐标须还原到编辑器原文。

只对当前工程中已同步的同版本文档生效。没有全文能力、返回未知类别、超时或文档已变化时保留原来的着色。停用高亮器、选用内置着色或停用服务器后不再请求此层。插件进程彼此隔离，不能依赖在高亮回调中读取宿主进程的 LSP 会话。早期 API 33 宿主可能只显示基础色。

补全上下文为 `path`、`version`、从 1 起的 `line` 和替换起点 `column`、`prefix`（最多 512 字符）、`linePrefix`（光标前本行最后 4096 字符）。`new EditorCompletionItem(name, insertText, detail, kind)` 依次为匹配名（≤256）、插入文字（≤8192，null 用名称）、说明（≤512）、`EditorCompletionItem.Kind`（`METHOD FIELD PROPERTY VARIABLE CLASS KEYWORD PACKAGE UNKNOWN`）。Lua 使用同名字段，枚举不区分大小写。

回调在后台执行，宿主每次最多等 100 ms，单轮补全预算 300 ms。超时会请求中断，不保证强制停止；队列满可丢弃，不能用事件做持久化日志。不要阻塞、联网或持有快照。`registerLanguage` 仍负责语言识别、词法与工具，`editing` 负责配对、注释、缩进及格式化；已有 LSP 的补全、诊断、悬停与代码操作仍走原协议。只需补色或片段时不要抢占文件关联。

```java
context.registerEditorHighlighter(new EditorSyntaxHighlighter() {
    public String id() { return "com.example.demo.task"; }
    public java.util.List<String> filePatterns() { return java.util.Collections.singletonList("*.demo"); }
    public java.util.List<EditorHighlight> highlight(EditorHighlighterContext ctx) {
        return ctx.text.startsWith("task")
                ? java.util.Collections.singletonList(EditorHighlight.of(0, 4, EditorHighlight.Kind.KEYWORD))
                : java.util.Collections.emptyList();
    }
});
```

完整 Lua 示例见源码仓库 `tools/plugin/examples/editor-api/main.lua`。兼容旧宿主的可选功能先用 `aide.hasFeature('editorHighlighter')` 等逐项检测。

## 编辑器动作（宿主 API 23）

`context.registerEditorAction(provider)`（`plugin.editor.EditorActionProvider`；Lua 为 `aide.editorAction`）对当前打开的文件与选中的文字做点事，
可以返回一处修改。出现在哪由 `places()` 决定：

| 常量 | 位置 |
|---|---|
| `SELECTION` | 选中文字时的菜单（上下文操作栏与选区弹出菜单），只在有选区时出现 |
| `MENU` | 主菜单“更多 › 插件” |
| `QUICK_BAR` | 快捷工具栏的可选动作（用户在“自定义工具栏”里加上后显示），键为 `plugin:<id>` |

```java
context.registerEditorAction(new EditorActionProvider() {
    @Override public String id() { return "com.example.upper"; }
    @Override public String title() { return "转成大写"; }
    @Override public int places() { return SELECTION | QUICK_BAR; }
    @Override public boolean appliesTo(EditorActionContext c) { return c.hasSelection(); }
    @Override public EditorEdit run(EditorActionContext c) {
        return EditorEdit.replaceSelection(c.selectedText().toUpperCase(java.util.Locale.ROOT));
    }
});
```

- `EditorActionContext`：`file()`、`extension()`、`projectRoot()`、`text()`（全文，含未保存的修改）、`selectionStart()` / `selectionEnd()`
  （全文里的下标，结束不含；没有选区时两者都是光标位置）、`hasSelection()`、`selectedText()`、`place()`。
- `appliesTo` 在主线程、每次弹出菜单时调：这时 `text()` 为 null，`selectedText()` 最多 4096 个字符。只看扩展名与选区，不要读文件、联网；抛异常当作不适用。
- `run` 在后台线程，跑得久时宿主显示可取消的进度（取消会中断线程）。返回 `EditorEdit.replaceSelection(text)`、`replace(start, end, text)`、
  `replaceAll(text)` 或 null（不改文字）；抛出的异常显示给用户。修改在主线程按一次撤销写回并选中新文字；运行期间用户又改了文字时不写回，并说明一句。
- `id()` 同时是插件详情页里那个开关的键（`FeatureToggles.EDITOR_ACTION`）。用了它的插件把清单的 `minHostApi` 写成 23。

```lua
aide.editorAction {
  id = "com.example.upper", title = "转成大写", places = { "selection", "quickbar" },
  extensions = { "txt", "md" },                -- 可选：只对这些扩展名出现
  appliesTo = function(ctx) return ctx.selectionEnd > ctx.selectionStart end,
  run = function(ctx) return { text = string.upper(ctx.selectedText) } end,  -- 换掉选区；{ text, start, ["end"] } 换一段；{ replaceAll = "…" } 换全文；nil 不改
}
```

## 跳转（宿主 API 16）

编辑器的“跳转”弹窗按名字找类、符号与文件。Java / Kotlin 的声明来自代码分析，别的语言来自语言服务器与对工程文件的扫描；
插件可以**加自己的条目**（框架的路由、数据库表、配置项、文档标题……），也可以**改写或藏掉别处给出的条目**：

```java
context.registerGotoProvider(new GotoProvider() {             // io.github.greglee.aide.plugin.navigation
    @Override public String id() { return "com.example.routes"; }
    @Override public String title() { return "Routes"; }       // 显示在插件详情里
    @Override public List<GotoItem> search(String query, File projectRoot, int limit) throws Exception {
        List<GotoItem> out = new ArrayList<>();
        for (Route r : routes(projectRoot))                    // 自己的数据，慢的要自己缓存
            out.add(new GotoItem(GotoItem.Kind.FUNCTION, r.path, r.handler, r.file, r.line, 1));
        return out;
    }
    @Override public boolean adjusts() { return true; }        // 默认 false；只加条目时不用写这两个方法
    @Override public GotoItem adjust(GotoItem item, File projectRoot) {
        if (item.name.startsWith("Dagger")) return null;       // 不显示
        return item.detail.startsWith("com.example.generated") ? item.withPriority(-1) : item;   // 往后排；原样返回表示不改
    }
});
```

- `GotoItem` 不可变：`kind`（决定出现在“类”“符号”还是“文件”，以及标记）、`name`（显示并参与匹配，不含括号）、`detail`（第二行）、
  `path`、`line`、`column`（从 1 起，`line` 为 0 只打开文件）、`length`（选中几个字符）、`library`（在工程之外，排在后面）、`priority`（大的在前，默认 0）。
- 自己加的条目要有存在的文件，相对路径按工程根目录算；没有名称或文件不存在的会被丢掉。
- 宿主用同一套规则（驼峰首字母、跳着匹配）匹配、高亮并和其余结果一起排序；匹配不上的也会列出，排在最后，所以 `search` 可以多给一些，最多 `limit` 条。
- 两个方法都在后台线程调，用户每停下来一次就搜一次；超过 5 秒的结果不再等。改写按条记住，弹窗打开期间同一条只问一次。
- 代码分析给出的 Java / Kotlin 声明 `path` 为 null（选中时才查位置），可以改名称、说明与顺序，也可以用 `withLocation` 指到别处。
- `id()` 同时是插件详情页里那个开关的键（`FeatureToggles.GOTO_PROVIDER`）；出错只影响这个来源，记在插件详情里。
- **自己的分类**（宿主 API 17）：`category()` 返回一个名字（如“路由”“数据表”，不超过 30 个字符）时，弹窗为它多一页，这个来源的结果只出现在那一页与“全部”里它自己的一段；默认 `null`，结果按 `kind` 归到类、符号、文件。几个来源写同一个名字时共用一页。Lua 写 `category = "路由"`。旧宿主不调它，不用为它提高 `minHostApi`。
- 分类按工程显示：Python、Go、Node.js 这类脚本工程与插件的工程类型里没有“类”（只对代码分析的工程有意义），类型出现在“符号”里。
- 用了它的 Java 插件把清单的 `minHostApi` 写成 16。Lua 插件写 `aide.gotoProvider{ … }`，先用 `hasFeature("gotoProvider")` 判断就不用提高。

## 注解处理编译器（宿主 API 13）

构建的“注解处理”一步（模块声明了 `annotationProcessor`）默认用内置的 ECJ 以 `-proc:only` 运行处理器。
插件可以换上另一个编译器——例如 javac 插件（`tools/plugin/javac`）用 OpenJDK javac，Dagger、Hilt、Room
等按 javac 设计的处理器与桌面构建的行为一致：

```java
context.registerAnnotationProcessorBackend(new AnnotationProcessorBackend() {  // io.github.greglee.aide.build.plugin
    @Override public String id() { return "javac"; }
    @Override public String title() { return "javac 26.0.1"; }                // 构建输出里显示
    @Override public ClassLoader processorParent() { return javacLoader; }    // 处理器类加载器的父加载器
    @Override public Result process(Request r) throws Exception {
        // 像 javac -proc:only -s r.generatedDir -d r.generatedDir 那样跑一次：
        // r.sourceRoots、r.classpath、r.androidJar、r.options（-A）、r.processors（实例）、r.sourceLevel
        return new Result(true, "", null);   // compiled、输出文字、处理器抛出的异常（没有为 null）
    }
});
```

约定与限制：

- 同时只用一个（先注册的）；插件停用或卸载时自动注销，回到 ECJ。
- 宿主负责：解析与下载处理器依赖、转 dex，在父加载器为 `processorParent()` 的类加载器里按
  `META-INF/services/javax.annotation.processing.Processor` 创建实例；调用前清空生成目录，调用后统计生成的文件、
  把处理器写出的资源（如 `META-INF/services`）随 APK 打包。处理器看到的 `javax.annotation.processing` /
  `javax.lang.model` 必须是这个编译器自己的那一份，所以 `processorParent()` 要返回加载编译器的类加载器。
- `Result.crash` 非 null 时构建失败；`compiled` 为 false 只作警告（注解处理阶段的错误常因生成的类尚未出现，正式编译会再检查）。
- 在 UI 进程的构建线程上调用，可以耗时；`BuildTaskContext` 的“停止构建”在两个模块之间生效。

## 语言服务器（宿主 API 7）

声明式的语言（下一节）只管着色。要补全、跳转、诊断就要一个**语言服务器**：插件说清"认哪些文件、
命令是什么"，其余由宿主的 LSP 客户端负责（握手、能力协商、请求/响应配对、按方法自动取消、
回应服务端请求）。

编辑器里已经接上的：打开 / 编辑 / 存盘 / 关闭时同步文件（didOpen、didChange、didSave、didClose），
诊断进问题列表（服务器推送的；声明了 `diagnosticProvider` 的由宿主在打开、修改、存盘后用 `textDocument/diagnostic` 去取，宿主 API 29），**补全**（片段展开为纯文本、光标停在第一个占位符，`additionalTextEdits` 的自动导入照常应用，列表里没带时选中后用 `completionItem/resolve` 再要）、
**转到声明**（`textDocument/definition`，取第一个结果）、**查找用法**（`textDocument/references`，含声明本身，
结果在搜索结果面板）、**文件结构**（`textDocument/documentSymbol`，树形 `DocumentSymbol` 与平表 `SymbolInformation` 都认）
与 **格式化**（`textDocument/formatting`；多行选区且服务器支持时改用 `rangeFormatting` 只排选中的行；整串编辑是一步撤销）。
格式化选项：`tabSize` 取“代码风格”里该语言的缩进宽度（Java、JavaScript/TypeScript、XML、HTML、CSS、C/C++，其它语言用编辑器的制表符宽度），
`insertSpaces` 取“用空格代替制表符”；设置“遵循 .editorconfig”打开（默认）时由文件所在目录往上的 `.editorconfig` 覆盖
（`indent_style`、`indent_size`、`tab_width`），它写了 `trim_trailing_whitespace`、`insert_final_newline` 或 `trim_final_newlines` 时
（宿主 API 12）一并发给服务器，没写的不发。这几项对 .lua 等内置引擎不认的后缀同样能从菜单与快捷栏用。
语言服务器起不来（命令为空、重试到上限）或不支持某一项时退回内置的做法（内置引擎、内置解析、内置格式化），
内置也不认的文件给出“没有结果”或“无法格式化”；命令为空时宿主每 10 秒最多再问一次，用户装好服务器后不用重启应用。
**悬停说明**（`textDocument/hover`）显示在编辑器的符号条：光标停在标识符上时，第一个代码块当声明、第一段文档的第一句当说明；
服务器没声明 `hoverProvider` 或起不来时退回内置引擎，没有说明时符号条不显示。
**签名提示**（`textDocument/signatureHelp`）是符号条的参数信息：光标在调用的实参表里时显示各重载的参数（至多 4 个），
当前参数加粗（用服务器给的 `activeParameter`），下面一行是当前参数或签名文档的第一句；参数的 label 可以是字符串，也可以是
签名文字里的区间。请求带 `context`（光标前是声明的触发字符时按触发字符，正显示着时按再触发）；服务器没声明
`signatureHelpProvider`、起不来或没有签名时不显示参数信息，退回悬停说明。

```java
context.registerLanguageServer(new LspServerDefinition() {   // io.github.greglee.aide.lsp
    @Override public String id() { return "lua"; }           // 同时是插件详情页那个开关的键
    @Override public String languageId() { return "lua"; }   // 写进 didOpen，要用规范里的标准值
    @Override public boolean handles(String path) {
        return LspServerDefinition.hasExtension(path, ".lua");
    }
    @Override public java.util.List<String> command(java.io.File projectRoot) {
        String server = resolveServerExecutable();           // 自己决定去哪找
        return server == null ? java.util.Collections.emptyList()
                              : LspServerDefinition.commandOf(server);
    }
    // 可选：root(projectRoot)、root(projectRoot, path)、languageId(path)、initializationOptions(projectRoot)、
    //       displayName()、handshakeTimeoutMs()、environment()、
    //       configuration(projectRoot)、environmentVariables()（宿主 API 12，见下）
});
```

#### 服务器配置（`workspace/configuration`，宿主 API 12）

- 覆盖 `configuration(projectRoot)` 返回一个 JSON 对象（`com.google.gson.JsonObject`），宿主声明客户端能力
  `workspace.configuration` 与 `workspace.didChangeConfiguration`，服务器发 `workspace/configuration` 时逐项回答：
  `section` 为空时给整个对象，否则按点分路径取（`python.analysis` 取 `{"python": {"analysis": {…}}}` 里的那一层；
  对象里正好有一个叫 `python.analysis` 的键时先取它），找不到的给 `{}`。返回 null（默认）时每项都回答 `{}`，与以前相同。
- 配置变了（例如插件设置改了）时调 `LspClient.configurationChanged()`：宿主重新取 `configuration(projectRoot)`，
  发 `workspace/didChangeConfiguration`（`settings` 是整个对象）。清单声明的服务器与插件设置由宿主自动处理，见“插件设置”。
- `environmentVariables()` 返回启动服务器时额外设置的环境变量（`Map<String, String>`），宿主进程与终端环境里都生效；默认 null。
- 旧宿主不调用这两个默认方法，服务器照常起。

### 约定与限制

- **`command` 返回空表示"现在起不来"**（没装、路径没配）。宿主据此跳过，不报错：
  **语言服务器缺席只该让补全没有，不该让编辑器出问题**。所以不要在这里抛异常。
- **平台适配不用插件管。** Android 10+ 不能 exec 应用私有目录里的文件（`error=13`），
  而插件自带的服务器正好就在那里。宿主启动时装了一个会处理这件事的启动器
  （`AndroidLspLauncher`：PRoot → `/system/bin/linker64` → 直接执行），插件只给一条普通的命令。
  可执行文件的**执行位要插件自己补**（从 zip 解压出来的文件没有执行位，这时候无论怎么启动都是
  `error=13`）。
- **一个服务器一个定义**，`id()` 唯一；一个工程里可以同时跑多个服务器，各自独立。
- **一个文件可以挂好几个服务器**（例如 TypeScript 服务器之外再挂一个 lint 服务器）：按注册顺序，第一个负责补全与转到声明，
  每个都收到文件的打开 / 修改 / 存盘 / 关闭，诊断按服务器分开存、在问题列表里合并，互不覆盖。
- **按文件给 `languageId(path)`**：一个服务器管几种文件时覆盖它（TypeScript 的 .ts / .tsx / .js / .jsx 分别是
  `typescript`、`typescriptreact`、`javascript`、`javascriptreact`），默认用 `languageId()`。
- **子工程各起一个服务器**：工程里有好几个包（monorepo，每个包一个 `package.json`）时覆盖 `root(projectRoot, path)`，
  例如 `return LspServerDefinition.rootByMarkers(projectRoot, path, "package.json");`——从文件所在目录往上找最近的标记文件，
  不会越过工程根。宿主为每个根各起一个服务器，关工程时一起关；返回工程外的目录时按工程根算。
- **要加一项新能力（inlay hint 之类）是改宿主**，不是改插件：在 `LspFeature` 里加一条
  （方法名 + 服务端声明它的 capability 键），再在 `LspSession` 里加一个类型化方法。
  宿主会自己检查能力——服务端没声明就**不发请求**，发了也只是白等一次超时。
- **服务器的原生二进制不要塞进 `.aplug`**：每个 ABI 一份、好几兆。让用户解压到
  `getDataDir()` 下，或者允许他指一个容器里的命令名。

### 在终端环境里运行（`environment()`）

Node.js、PHP、Dart 这类服务器通常装在终端环境里（Termux 的 `pkg install`、Linux 环境的 `apt`、`npm i -g`），
插件不用自带二进制，覆盖 `environment()` 就行：

```java
@Override public String environment() { return ""; }   // "" = 构建用的终端环境（构建面板“容器”里选的）
@Override public java.util.List<String> command(java.io.File projectRoot) {
    return LspServerDefinition.commandOf("typescript-language-server", "--stdio");   // 按环境里的 PATH 找
}
```

- 返回 `null`（默认）：宿主上直接起，同上一节；`""`：构建用的终端环境，没选时是终端的默认环境；
  其他值是环境 id（`termux`、`linux:debian` 等，见终端设置页）。
- 宿主用与“Gradle 命令构建”相同的容器与环境变量，以 `sh -c` 先检查程序在不在，在就 `exec` 成服务器本身。
  **程序不在时算“没装”**：补全没有、不会进入“放弃”，宿主每 10 秒最多再问一次，用户在环境里装上之后不用重启应用。
- **工程要放在环境里路径不变的位置**（`/storage`、`/sdcard` 下的共享存储）。Linux 环境看不到应用私有目录，
  路径对不上时服务器不起（日志里有原因）——不然服务器回来的文件 URI 对不上宿主文件。
- 进程活着时占着那个环境，环境不会在用着的时候被替换或重置。
- 这是宿主 API 9 之后（未发版）新加的默认方法：旧宿主不会调用它，服务器会按宿主进程去起（多半找不到程序、
  算作起不来），不会出错。

### 清单声明的语言服务器（`languageServers`）

服务器装在终端环境里时，连代码都不用写：在 `aide-plugin.json` 里声明即可（纯声明插件、Lua 插件、Java 插件都能用）。

```json
"languageServers": [{
  "id": "typescript", "name": "TypeScript",
  "extensions": ["ts", "tsx", "js", "jsx"],
  "languageId": "typescript",
  "languageIds": {"tsx": "typescriptreact", "js": "javascript", "jsx": "javascriptreact"},
  "command": ["typescript-language-server", "--stdio"],
  "environment": "",
  "rootMarkers": ["package.json", "tsconfig.json"],
  "initializationOptions": {"preferences": {"quotePreference": "single"}},
  "handshakeTimeoutMs": 20000,
  "install": {
    "termux": ["apt-get update", "apt-get install -y nodejs-lts", "npm i -g typescript@6 typescript-language-server",
      "f=\"$(readlink -f \"$PREFIX/bin/typescript-language-server\")\" && sed -i \"1s|^#!/usr/bin/env |#!$PREFIX/bin/env |\" \"$f\""],
    "apt": ["apt-get update", "apt-get install -y nodejs npm", "npm i -g typescript@6 typescript-language-server"],
    "pacman": ["pacman -Sy --noconfirm --needed nodejs npm", "npm i -g typescript@6 typescript-language-server"]
  }
}]
```

| 键 | 说明 |
|---|---|
| `id` | 必填，小写字母开头，`[a-z0-9_.-]`，最长 40；同时是插件详情页开关的键，不能与别的服务器重复（重复时这个服务器被跳过并记为冲突） |
| `name` | 显示名，默认同 `id` |
| `extensions` / `fileNames` | 至少给一项；后缀不带点、不分大小写 |
| `languageId` | 必填，写进 `didOpen` 的标准值；`languageIds` 按后缀覆盖（键必须是 `extensions` 里的） |
| `command` | 必填，字符串数组（可执行文件 + 参数），按环境里的 PATH 找 |
| `environment` | 可选，`""`（默认）= 构建用的终端环境，或环境 id（`termux`、`linux:debian`）；声明式的服务器总在终端环境里起 |
| `rootMarkers` | 可选，按标记文件找子工程的根，每个根各起一个服务器（见上）；`node_modules` 与 `vendor`（Composer）里的文件按包外的目录找（2.3.5.7-alpha11 之后），跳进库文件不会另起服务器 |
| `initializationOptions` | 可选，传给服务器；插件设置里带 `lsp` 的项会合并进来（宿主 API 12，见“插件设置”） |
| `configuration` | 可选（宿主 API 12），JSON 对象，最大 64 KB：回答服务器的 `workspace/configuration`（见上），插件设置里带 `lsp` 的项合并进来；没写时用 `initializationOptions` |
| `handshakeTimeoutMs` | 可选，限制在 1000～120000，默认 10000 |
| `install` | 可选（宿主 API 11），一键安装的命令，见下 |
| `uninstall` | 可选（宿主 API 11），移除 `install` 装上的工具，格式同 `install`，见下 |
| `watchFiles` | 可选（宿主 API 29），默认 false。服务器自己不盯磁盘时写 true：宿主在打开、修改（最多每 5 秒一次）、存盘时扫一遍根目录，把它管的文件与 `.json` 的增删改发 `workspace/didChangeWatchedFiles`；`node_modules` 里只看包管理器的记录文件。Java 注册的服务器覆盖 `watchesFiles()` |
| `variants` | 可选（宿主 API 29），按插件设置换一套命令，见下 |

每个插件最多 16 个；清单不合法时整个插件装不上（错误显示在插件页）。服务器没装时不报错，装上之后不用重启应用。

清单声明的服务器在插件详情页的“设置”里各有一行**语言服务器高级设置**（宿主 API 12）：用户可以换掉可执行文件
（替换 `command` 的第一项）、调整启动参数、加环境变量（每行一个 `NAME=value`）、换终端环境。
默认在清单参数后追加。打开“完全自定义参数”后，只按填写顺序传入参数，留空则不传参数。
例如清单自带 `--stdio` 时，若需要在它前面传入 `--lsp`，打开开关并在“全部启动参数”中填写 `--lsp --stdio` 即可。
两种模式都按空白分隔参数，含空格的参数用引号括起来。保存更改或恢复默认值后宿主重启这个服务器。
这些值存在插件自己的设置文件里，卸载插件时一起删掉。
只声明 `languageServers`（没有 `languages`、`templates`）的插件也是纯声明插件；2.3.5.7-alpha11 及以前的宿主导入这种插件会报 “Missing entry”。

#### 按设置换一套（`variants`，宿主 API 29）

同一门语言有几种服务器可选时，不用声明成几个服务器（那样会同时跑）：声明一个，在 `variants` 里写其他几种。

```json
"command": ["typescript-language-server", "--stdio"],
"variants": {
  "setting": "engine",
  "values": {
    "typescript7": {"command": ["tsc7", "--lsp", "--stdio"], "watchFiles": true, "install": {"termux": ["…"]}}
  }
}
```

`setting` 是清单 `settings` 里的一项（多半是 `enum`，写上 `"restart": true`，改了以后宿主重启服务器）。它的值在 `values` 里时用那一套，
否则用外面直接写的。每一套认 `command`（必填）、`initializationOptions`、`configuration`、`install`、`uninstall`、`watchFiles`，
**没写的不沿用外面的**；其余键（`extensions`、`rootMarkers`、`environment` 等）几套共用。最多 8 套。
旧宿主忽略 `variants`，设置改了也没有用，所以用它的插件把 `minHostApi` 写成 29。

#### 一键安装（`install`，宿主 API 11）

写了 `install` 的服务器在插件详情页那一行多一个“安装”按钮：宿主把命令原样给用户看，确认后在服务器所在的终端环境
（`environment`；为空时是构建容器，没选构建容器时是终端的默认环境）里开一个新会话运行。按包管理器各写一组命令行：

| 键 | 用在 |
|---|---|
| `termux` | Termux 环境（`$PREFIX` 可用；`pkg` 会交互确认，写 `apt-get install -y`） |
| `apt` | Linux 环境里有 `apt-get` 时（Debian、Ubuntu）；以 root 运行，已设 `DEBIAN_FRONTEND=noninteractive` |
| `pacman` | Linux 环境里有 `pacman` 时（Arch）；PRoot 里宿主自动给 pacman 加 `--disable-sandbox`（版本支持时） |

- 每组最多 32 行、每行最长 1000 字符；一项就是一行，不能含换行（确认框里看到的要与运行的一致）。空行忽略，不认识的键忽略。
- 宿主在前面加 `set -e`（任何一步失败即停止），最后检查 `command` 的第一项能不能在 PATH 里找到；不要在命令里再起交互程序。
- **失败时重来一次**（2.3.5.8 起）：输出表明是网络、软件包列表过期、dpkg 中断、包管理器被占用或 pacman 密钥的问题时，宿主修好后把整组命令
  从头再运行一次，所以**每行都要能重复运行**（`ln -sf`、`mkdir -p`、`rm -rf` 后再解压，追加文件前先看有没有）。网络问题时 apt / pacman 临时换另一个镜像；
  用户的软件源是国内镜像时，npm、pip、gem、Go、rustup 也临时用国内源（环境变量，用户自己设过的不动），不改用户的配置。
  别的失败（不支持的架构、版本太旧、空间不足）不重来：需要停下时写 `echo 原因 >&2; exit 1`。
- 系统 Shell 环境不能一键安装；Linux 环境里缺 `apt` / `pacman` 中对应的那组时，会提示看插件的 README。
- **Termux 组里 npm（或 pip）装的脚本命令要改第一行**：AIDE+ 的 Termux 环境没有 `/usr/bin/env`（没有 termux-exec），
  第一行是 `#!/usr/bin/env node` 的命令装上了也执行不了。像上面例子的最后一行那样，把链接指向的脚本第一行改成 `$PREFIX/bin/env`
  （官方的 TypeScript、Python 插件都这样写）。原生程序（gopls、rust-analyzer、clangd）没有这个问题。
- 装好后不用重启应用：服务器“没装”时宿主每隔约 10 秒再试；点“安装”时还会清掉之前的启动失败次数。
- 旧宿主忽略这个键，插件照常导入；命令由插件作者负责，宿主不判断它们是否安全，第三方插件的确认框会写明命令来自哪个插件。

#### 移除（`uninstall`，宿主 API 11）

宿主记下每次一键安装（哪个服务器、装进了哪个终端环境、当时运行的命令与时间），插件详情页多一组“已安装的工具”。
写了 `uninstall` 的服务器可以从那里移除，卸载插件时确认框里也可勾选“同时移除通过它安装的工具”：

```json
"install":   { "termux": ["apt-get install -y rust-analyzer"], "apt": ["apt-get install -y rust-analyzer"] },
"uninstall": { "termux": ["apt-get remove -y rust-analyzer"],  "apt": ["apt-get remove -y rust-analyzer"] }
```

- 键与限制同 `install`（`termux` / `apt` / `pacman`，每组最多 32 行、每行最长 1000 字符，不能含换行）；不是对象时整个插件装不上。
- 宿主不加 `set -e`：有的包可能已经被用户删掉了，其余的照样移除；也不检查 `command` 是否还在。运行前停掉正在运行的这个服务器。
- 运行前同样把命令原样给用户看；只移除装进同一环境、插件写了这类环境命令的那些。
- 没写 `uninstall`（或没有这类环境的命令）时，宿主把当时运行的安装命令列给用户，由用户自己在终端里处理；记录可以单独删除。
- 卸载插件时记录随插件一起删除。只移除工具不会停用服务器，下次打开对应文件时服务器照常尝试启动（没装时按“没装”处理）。
- 旧宿主忽略这个键。

## 语言（宿主 API 4）

在清单里声明一门语言就能让它有语法着色，**不需要写任何代码**——只有 `languages` 的插件包里连 `classes.dex` 都不用放：

```json
{
  "id": "com.example.swift", "name": "Swift 高亮", "version": "1.0", "minHostApi": 4,
  "languages": [{
    "id": "swift",                        // 必填，注册表里的去重键（小写字母/数字/_/-）
    "name": "Swift",
    "extensions": ["swift"],              // 不带点；与 fileNames 至少要有一个
    "fileNames": ["Package.swift"],       // 按整个文件名匹配
    "lineComments": ["//"],
    "blockComment": ["/*", "*/"],         // 成对出现，缺一不可
    "nestedBlockComments": false,         // 块注释是否可嵌套（Rust、Dart 这类）
    "strings": ["\"", "'"],                // 字符串定界符，1–3 个字符；匹配时长的优先（三引号赢过单引号）
    "multilineStrings": false,            // 单行字符串遇到换行就结束，不会把后面整篇吞掉
    "escape": "\\",                       // 空串表示没有转义字符
    "keywords": "func let var if else",   // 空白分隔
    "types": "Int String Bool",           // 可选，着类型色
    "numbers": true,                      // 识别 0xFF、3.14、1e-10、1_000
    "caseSensitive": true,

    "grammar": "libtree-sitter-swift.so", // 可选：包内的 tree-sitter 语法库
    "grammarLanguage": "swift",           // tree_sitter_<这个名字>，缺省用上面的 id
    "highlights": "highlights.scm"        // 包内的高亮查询，有 grammar 时必填
  }]
}
```

### 带 tree-sitter 语法库（可选，更准）

上面那套按注释/字符串/关键字扫描的着色对多数语言够用，但它不懂语法。插件可以再带一个
tree-sitter 语法库，着色就改为按语法树来——函数名、类型、成员、预处理指令都能分开着色。

把两个文件放在 `.aplug` 的**根目录**（不能放子目录）：

| 文件 | 说明 |
|---|---|
| `lib*.so` | 语法库，arm64-v8a，只需导出 `tree_sitter_<语言名>`。用 NDK 编 tree-sitter 仓库里的 `src/parser.c`（有 `src/scanner.c` 就一起编）即可，**不要**链接 tree-sitter 运行时——应用自带 |
| `*.scm` | 高亮查询，就是 tree-sitter 各语言仓库里的 `queries/highlights.scm` |

捕获名用 tree-sitter 生态的约定名，按**最长前缀**退回：`keyword.function` 没有专门规则时按
`keyword` 着色。已识别的有 `comment`（`comment.documentation` 另算文档注释色）、`string`、
`character`、`number`、`float`、`boolean`、`constant`、`keyword`、`conditional`、`repeat`、
`include`、`type`、`class`、`constructor`、`function`、`method`、`namespace`、`property`、
`field`、`parameter`、`attribute`、`operator`、`punctuation`、`preproc`、`define`、
`annotation`、`decorator`。不认识的捕获名只是没有颜色，不会报错；`variable` 刻意不着色
（整篇都涂反而看不出结构），以 `_` 开头的捕获按约定跳过。

几点要知道：

* **语法库装不上就退回词法着色**，所以 `keywords` 等项仍然值得写；失败原因在插件详情与 AIDE+ 日志里。
* ABI 必须落在 `[13, 15]`（应用自带的运行时是 tree-sitter 0.25）。语法库与运行时互不依赖符号，
  所以同一个 `.so` 可以跨运行时小版本复用。
* 语法库**装上就不卸载**：卸载后残留指针会直接杀掉进程。停用插件只是不再用它着色，
  内存里那一份留到进程结束。
* 单个文件超过约 200 万字符不走语法层；单次解析超过 1.5 秒按超时退回。
* 语法库与查询各自不超过 32 MB，安装时解到插件数据目录（`dlopen` 不认 zip 里的条目）。

用 Java 写的插件也可以在 `onLoad` 里注册：

```java
context.registerLanguage(new LanguageSupport.Builder("swift").name("Swift")
        .extension("swift").lineComment("//").blockComment("/*", "*/")
        .stringDelimiter("\"").escape('\\')
        .words("func let var if else", "Int String").build());
```

### 约定与限制

* **内置语言优先。** `.py`、`.lua`、`.go`、`.rs`、`.sh`、Makefile 等已由内置语言认领；`.java`、`.kt`、`.xml`、`.js`、`.css`、`.html`、
  `.gradle`、`.json`、`.yaml`、`.toml`、`.smali`、C/C++ 等由内置代码模型着色与分析，同样算内置认领。
  声明的这些后缀会被跳过并记为冲突（插件页与详情页显示），其余后缀照常生效；全部被占时这门语言不注册。
  `.ts`、`.tsx`、`.dart` 例外：内置的只是关键字级别的兜底，插件声明它们（通常带 tree-sitter 语法库与语言服务器）时由插件接管。
* **两个插件不能抢同一个后缀。** 先注册的赢，后来的那几个后缀被跳过并记为冲突。
* **已打开的项目要刷新一次**才会为这些文件选中模型：文件模式是项目打开时读的，与 TextMate 语法映射同理。
* 一个插件最多声明 16 门语言，每门最多 40 个后缀 / 40 个文件名 / 2000 个关键字。
* 只有词法着色：没有补全、错误检查与跳转。需要那些能力得走语言服务，不在本接口内。
* 着色按注释 → 块注释 → 字符串 → 数字 → 关键字/类型 → 分隔符/运算符的顺序判断，产出的颜色与应用主题一致。

## 输入、缩进与格式化（宿主 API 17）

清单的 `editing` 告诉编辑器一门语言怎么输入：回车后缩进多少、输入哪些词时退回一级、哪些块要补上结尾（Lua 的 `end`）、
自动配对哪些括号、默认缩进几格、补全函数时要不要补括号，以及可以用哪些外部格式化工具。**不需要任何代码**，只有 `editing`
的插件也不用 `entry` 与 `classes.dex`。

```json
{
  "id": "com.example.nim", "name": "Nim", "version": "1.0", "minHostApi": 17,
  "languages": [{ "id": "nim", "name": "Nim", "extensions": ["nim"], "lineComments": ["#"] }],
  "editing": [{
    "id": "nim", "name": "Nim",
    "extensions": ["nim", "nims"],                   // 与 fileNames 至少要有一个
    "indent": 2, "tabs": false,                      // 默认缩进：2 个空格
    "pairs": ["()", "[]", "{}", "\"\""],           // 自动配对，每项两个字符；写空数组表示不配对
    "increaseIndent": "(?:[:=]|\\b(?:object|tuple|enum))\\s*$",  // 这样的行之后多缩进一级
    "dedentAfter": "^\\s*(?:return|break|continue|raise)\\b", // 这样的行之后少缩进一级
    "decreaseIndent": [                             // 输入到吻合时把这一行退回去，对齐到 partner 吻合的那一行
      { "typed": "^\\s*(?:else|elif\\b.*|except\\b.*|finally)\\s*:$", "partner": "^\\s*(?:if|elif|when|try|except)\\b" }
    ],
    "blockEnds": [],                                // 要补结尾的块：{"open": "\\bthen\\s*$", "close": "end"}
    "docComments": ["##"],                          // 回车时续写的文档注释
    "callParentheses": true,                        // 语言服务器只给函数名时补上 ()（默认按后缀判断，Shell 一类不补）
    "formatters": [{                                // 工具名与参数只是写法示意
      "id": "nimfmt", "name": "nimfmt",
      "command": ["nimfmt", "--stdin-filepath", "${file}", "${indent}"],
      "spaces": ["--indent", "${tabSize}"], "tabs": ["--use-tabs"],
      "install": { "termux": ["apt-get install -y nimfmt"], "apt": ["apt-get install -y nimfmt"] }
    }]
  }]
}
```

* **规则叠在宿主自带的规则上面。** 宿主已经带了 Python、JavaScript / TypeScript、Lua、Go、Rust、PHP、Dart、Swift、C#、Ruby、shell、
  CMake、Makefile、JSON、YAML、TOML、SCSS、SQL、Protocol Buffers、Markdown、smali 的规则；插件按后缀叠上去，**写了的项以插件为准，
  没写的沿用宿主的**——只想给 `.py` 加一个格式化工具时只写 `extensions` 与 `formatters` 就够了。几个插件都写了同一后缀时按加载顺序叠。
* 正则用 Java 语法，在**去掉注释、挖空字符串内容之后**的那一行上比对；每条不超过 400 个字符，每类最多 16 条。写错的条目跳过、
  写进日志，插件其余功能照常。
* Java、Kotlin、C/C++、Gradle、XML、HTML、CSS 有宿主自己的输入辅助，这几种只用到插件写的 `formatters`。
* 用户可以在 设置 › 编辑器 › 智能缩进 关掉这些规则（回到照抄上一行的缩进），在 设置 › 格式化与代码风格 › 各语言的缩进 改缩进；
  文件里已有的缩进与 `.editorconfig` 仍然优先。

### 外部格式化工具（`formatters`）

格式化工具在终端环境里运行：整份文件从**标准输入**进去，格式化好的全文从**标准输出**出来，**退出码 0** 才算成功；
其余退出码把标准错误显示给用户（通常是源码有语法错误），127 表示终端环境里找不到这个程序，编辑器会提示用 `install` 的命令一键安装
（写法与“清单声明的语言服务器”的 `install` 相同）。命令不经 shell，没有通配与重定向，最多 30 秒。

| 写法 | 换成 |
|---|---|
| `${file}` | 文件的路径（工具据此找项目里的配置文件） |
| `${fileName}` | 文件名 |
| `${tabSize}` | 编辑器现在的缩进宽度 |
| 单独一项 `${indent}` | 编辑器用空格缩进时换成 `spaces` 那几项，用制表符时换成 `tabs` 那几项 |

用哪个：没选过时，语言服务器能格式化就用它，其次是宿主内置的格式化，都没有时才用这门语言的第一个工具；
用户可以在 设置 › 文件类型与处理者 › 格式化 里为某种文件选定一个工具。

## 文件图标（宿主 API 18）

插件可以给文件与文件夹换图标：文件浏览器、项目树、编辑器标题栏、跳转弹窗、错误面板与搜索结果里都用它。只在清单里声明（与 `editing` 一样，主进程直接读，
不加载插件代码；只有它时也不需要 entry 与 classes.dex）。

```json
"fileIcons": [
  {"extensions": ["dart"], "label": "DART", "color": "#0175C2"},
  {"names": ["pubspec.yaml"], "icon": "icons/pubspec.png", "projectTypes": ["flutter"]},
  {"folders": [".dart_tool", "build"], "icon": "icons/gen.png", "markers": ["pubspec.yaml"]}
]
```

- **匹配什么**：`extensions`（不带点、不分大小写，`test.ts` 这样的长扩展名比 `ts` 优先）、`names`（完整文件名）、`folders`（文件夹名），至少写一种，每种最多 32 个。
- **长什么样**：`icon` 是插件包里的 PNG 或 WebP（最大 256 KB，建议 96×96），或者只写 `color`（`#RRGGBB`）——文件画成与内置图标同样式、
  底部写 `.标签` 的纸张（`label` 最多 5 个字符，不写时用第一个扩展名），文件夹画成这个颜色的文件夹。图片读不出来时也按颜色画。
- **全局还是项目级**：写了 `projectTypes`（内置的 `android`、`java`、`node`、`python`、`go`、`rust`、`lua`、`dart`、`flutter`、`php`、`web` 等，
  或插件声明的工程类型 id，见“工程类型”）或 `markers`（工程根目录下的文件或文件夹）的是项目级，只在符合的工程里用；都不写是全局。
- **谁优先**：项目级先于全局；同一级里完整文件名先于扩展名；还一样时先装的插件优先。都没有时用内置图标。
- **开关**：插件详情页的“组件”里，每个插件的整套图标一个开关；设置 › 界面与手势 › 文件浏览器 里有“插件提供的文件图标”总开关。
- 最多 64 条；写错的条目跳过（插件照样能装），原因写进日志。
- 用了它的插件把清单的 `minHostApi` 写成 18（旧宿主不认得 `fileIcons`，只是不显示图标）。

## 打开其他应用的文件（宿主 API 31）

插件能打开的扩展名写进清单，用户就能在文件管理器、聊天软件里用 AIDE+ 打开它们：

```json
"openFiles": ["db", "sqlite", "sqlite3"]
```

- 这里只声明；怎么显示仍由插件登记的文件预览或编辑器预览决定（见“编辑器预览”与 file-preview-api.md），没有登记时按普通文件打开。
- **能不能出现在“打开方式”里**：安卓只认安装包里写好的类型，插件加不了新的。AIDE+ 预先写好了 SQLite（`db`、`db3`、`sqlite`、`sqlite3`）、
  `plist`、Java（`jar`、`class`）、`ipynb`、证书（`pem`、`crt`、`cer`、`der`、`p7b`）、`pdf` 与常见音视频，声明了其中的扩展名、插件启用时出现，停用或卸载后消失；
  证书、PDF、音视频还要用户在设置里打开。其他扩展名走“任意文件”入口（默认关闭），都在 设置 › 界面与手势 › 从其他应用打开文件。
- 用户打开了一个只有你的插件能显示的文件、但没装或停用了插件时，AIDE+ 按插件目录里的声明提示安装或启用。
- 文件来自别的应用，内容不可信：不要执行其中的代码。不能直接读写的文件，插件拿到的是副本，改动不会写回原文件。
- 写扩展名，不带点、不分大小写，最多 32 个；写错的跳过（插件照样能装），原因写进日志。
- 旧宿主忽略这一项，不用为它提高 `minHostApi`。只有它不算声明插件，仍要有 entry、Lua 脚本或别的声明。

## 新建项目模板（宿主 API 8）

插件可以往“新建项目”页加模板，和内置模板一起按分类列出，卡片副标题标明来自哪个插件；插件停用或卸载后模板随之消失。
插件模板不会覆盖内置模板或用户在 `template.json` 里配置的模板，同名时各自保留、插件的排在后面，也不能在新建项目页编辑。

**清单声明**（Lua 插件、纯声明插件、Java 插件都能用，不写代码）：

```json
"minHostApi": 8,
"templates": [
  {
    "name": "Hello Compose",                 // 必填，显示名，≤ 80 字
    "zip": "templates/hello-compose.zip",    // 必填，插件包内的模板 zip（相对路径，不能含 ..、\、: 或以 / 开头）
    "description": "Compose + Material 3 起步工程",   // 可选
    "category": "android",                   // 可选：android、console、library、native、web、game、samples、other
    "technology": "Kotlin/Compose",          // 可选（2.3.5.7-alpha11 之后）：新建项目卡片上的技术标签，/ 显示为 ·，≤ 60 字；
                                             //   不写时按 id 推断，web 分类显示 HTML / CSS / JavaScript，看不出来时不显示
    "package": true,                         // 可选：是否要求填写包名；默认 console / web 以外都要
    "module": "app",                         // 可选：默认模块名（多模块工程的主模块）
    "open": ["app/src/main/java/MainActivity.kt"]     // 可选：创建后打开的文件（相对工程根目录），≤ 20 个
  }
]
```

每个插件最多 32 个模板；导入时检查 `zip` 指向的条目确实在包里。只有 `templates` 的插件也是纯声明插件，不需要 `entry` 与 `classes.dex`。

**Java 插件**也可以在 `onLoad` 里注册（例如模板 zip 在运行时生成）：

```java
context.registerProjectTemplate(ProjectTemplate.builder("com.example.hello:demo", "Demo")
        .description("示例工程").category("android").needsPackage(true).defaultModule("app")
        .source(() -> context.getContext().getAssets().open("demo.zip"))   // 每次创建都会重新打开
        .build());
```

模板 id 要全局唯一，建议用 `<插件 id>:<名称>`；清单声明的模板 id 由宿主生成为 `<插件 id>:<name>`。

**zip 内容**与内置模板相同：工程根目录的文件直接放在 zip 根下；包名与工程名的替换规则同内置模板
（`template.json` 里可配置的选项也同样适用，见内置模板）。

## 工程类型（宿主 API 16）

让某种文件夹能在首页列出、打开成项目、点运行，与内置的 Node.js、Python、Go 等脚本工程一样。只写清单，不用代码：

```json
"minHostApi": 16,
"projectTypes": [
  {
    "id": "zig",                              // 必填，小写字母、数字、. _ -，≤ 40 字，插件内唯一
    "name": "Zig",                            // 必填，显示名，≤ 60 字
    "names": {"zh-CN": "Zig 项目"},            // 可选：各语言的名称
    "files": ["build.zig", "*.nimble",        // 必填，1～16 条，满足一条就算这种工程；* 只能用在文件名里
              {"file": "package.json", "contains": "\"electron\""}],   // 文件开头 64 KB 里要有这段文字
    "steps": false,                           // 可选（宿主 API 36）：run 会自己结束（打包、编译）时写 true，见下文“分步显示”
    "run": "zig build run",                   // 运行按钮在终端环境里执行的命令（一行）；不写时要靠“接管运行按钮”的工程动作
    "install": {"run": "zig build --fetch", "when": ".zig-cache"},   // 可选：装依赖；when 这个路径不在时运行前先装，不写 when 就只在菜单里
    "commands": [                             // 可选，≤ 16 条：构建面板里的其他命令
      {"id": "test", "title": "Run tests", "titles": {"zh-CN": "运行测试"}, "run": "zig build test", "steps": true}
    ],
    "preview": "http://localhost:8080/",      // 可选：构建面板里的“在浏览器中打开”，http(s)
    "runtimes": [                             // 可选，≤ 8 个：要用的程序
      {
        "command": "zig",                     // 必填，程序名
        "name": "Zig",                        // 可选，显示名
        "version": "zig version",             // 可选，输出版本号的命令；默认 <command> --version
        "requireVersionSuccess": false,       // 可选，true 时 version 非零退出视为未安装（如检测 Python 模块）；旧宿主只查 PATH
        "min": "0.13",                        // 可选，最低版本
        "optional": false,                    // 可选：true 时没装也不拦着运行
        "install": {                          // 可选：各种终端环境里的安装命令，写法同“清单声明的语言服务器”的 install
          "termux": ["apt-get update", "apt-get install -y zig"],
          "pacman": ["pacman -Sy --noconfirm --needed zig"]
        }
      }
    ],
    "toolchains": ["ndk 27.1.12297006", "cmake>=3.22"],   // 可选（宿主 API 28），≤ 8 个：要的工具链，见下文“运行前检查”
    "ignore": [".zig-cache", "zig-out"]       // 可选，≤ 32 个：文件搜索与分析跳过的顶层目录
  }
]
```

- 一个插件最多 8 种。Gradle、Android 与 NDK 工程总按内置的打开；其余的插件类型排在内置的脚本工程前面，所以可以把自己的框架从普通的
  Node.js、Python 工程里分出来（像上面的 `contains`）。几个插件都认得时用先加载的。
- 认工程只看标记文件，不运行插件代码，所以在首页、最近项目与插件进程没起来时都认得；停用或卸载插件后不再认得。
- 工程的图标用插件的 `icon`。`runtimes` 显示在项目详情、插件详情的“运行环境”里：装没装、什么版本、够不够最低版本，能一键安装；
  运行前缺少必需的程序会提示安装。
- **运行前检查（宿主 API 28）。** 点运行、执行类型的 `commands`、执行插件的工程动作（构建面板里的、接管运行按钮的）之前，AIDE+ 先看要的东西齐不齐：
  - `toolchains`：工具链管理提供的 NDK、CMake、Build-Tools、LLVM、platform-tools（种类写 `ndk`、`cmake`、`build-tools`、`llvm`、`platform-tools`）。
    `"ndk"` 是任意版本，`"ndk 27.1.12297006"` 或 `"ndk 27"` 是这个版本（或以它开头的版本），`"cmake>=3.22"` 是不低于；也可以写成
    `{"kind": "ndk", "version": ">=26"}`。缺了列出缺哪些，可直接打开工具链管理安装；写错的项让清单不合格。
  - `runtimes`：终端环境里的程序，缺了按上面的 `install` 在终端 Linux 环境里装。
  - 两处都可以选“仍然运行”。清单顶层的 `toolchains` 用于这个插件登记的所有工程动作；动作属于当前工程的类型时，类型的 `toolchains`
    与 `runtimes` 一起检查。旧宿主忽略这两个字段，不用为它们提高 `minHostApi`。
- **分步显示（宿主 API 36）。** `run` 或某条 `commands` 写了 `"steps": true` 时，命令不进终端，在构建面板里一步一行显示：状态、耗时、
  这一步的输出，能停止；用户可以在设置里关掉（关掉后照旧进终端）。只给会自己结束、不需要输入的命令写，开发服务器、交互程序不要写。
  步骤从输出里认：Gradle 的 `> Task`、Maven、npm、python-for-android，以及脚本自己打印的 `==> 标题`；认不出时整条命令是一步。
  旧宿主忽略这个字段，不用为它提高 `minHostApi`。
- 安装命令（`install`）本来就在进度框里分步显示：每条命令是一步，不用另外打印标题。从 GitHub 等下载文件时，可以在一条命令里依次试
  几个镜像，但必须自己核对 sha256：`for M in '' https://镜像/; do curl -fLo f "${M}https://github.com/…" && break; done`。
- **要自己的运行方式**（插件自带解释器、打包后再运行）时，登记 `runsProject()` 返回 true 的工程动作（见“接管运行按钮”）：它适用的工程由它运行，`run` 命令不再执行。
- 类型的全局标识是 `<插件 id>/<类型 id>`。
- **工程记得要用什么插件。** 从插件的模板新建工程时，会在工程里写 `.aide/plugins.json`（只提供模板的插件不算）：

  ```json
  {"format": 1, "plugins": [{"id": "com.example.zig", "name": "Zig"}], "projectType": {"key": "com.example.zig/zig", "name": "Zig"}}
  ```

  用插件的工程类型打开过的文件夹，AIDE+ 只在自己的设置里记一份，不往里面写文件，你可以自己加上这个文件。
  换了设备或卸载了插件，再打开这个工程时会说明缺哪个插件，可以去仓库安装、启用停用了的插件，或者继续当普通文件夹打开；不会自动安装。
  这个文件适合提交到 Git。

## 学习入口与引导模式（宿主 API 10）

课程、教程、练习集这类插件需要两样东西：一个让用户找到它的入口，以及在编辑器里“带着学员一步一步做”的模式。
宿主提供的都是通用接口，内置的“交互式课程”插件（AIDE 原有的 Java / JavaScript / 网页 / Android 课程，见下文“内置插件”）就是用它们写的。

### 学习入口

```java
context.registerLearningProvider(new LearningProvider() {        // io.github.greglee.aide.plugin.learn
    @Override public String id() { return "com.example.kata.learn"; }
    @Override public CharSequence title(Context c) { return "Kata"; }
    @Override public List<LearningTopic> topics(Context c) {     // 可以直接开始的主题；lessonCount 为 0 表示只有资料
        return Collections.singletonList(new LearningTopic("kata_java", "Java Kata", R.drawable.icon, 12));
    }
    @Override public void open(Activity a, String topicId) { /* 打开自己的页面；topicId 为 null 时打开总览 */ }
    @Override public void start(Activity a, String topicId) { /* 直接开始：通常调 GuidedSessions.enter */ }
});
```

有提供者时：编辑器主菜单出现“学习”、首页插件页的工具宫格出现“学习”；进入编辑器且没有打开项目时的“学习 / 专家模式”选择里列出这些主题；
内置模板里带课程链接的（如“Java 应用”链到 `course_java`）会打开认领这个主题 id 的提供者。没有提供者时这些入口都不出现。
方法都在主线程调用，要很快返回。

### 引导模式

引导模式下主界面交给一个会话：只显示会话要的项目与文件、编辑区上方显示提示条（标题、进度、任务说明、一个按钮、出错说明、指向代码的提示箭头），
运行键与菜单（运行、重新开始）按会话的意思工作；“退出课程”由宿主提供，随时可用。

```java
context.registerGuidedSessionProvider(new GuidedSessionProvider() {   // io.github.greglee.aide.plugin.guided
    @Override public String id() { return "com.example.kata.session"; }
    @Override public GuidedSession resume(Context c) { return new KataSession(loadMyProgress()); }  // 返回 null 时宿主退出引导模式
});
// 用户点“开始”后：
GuidedSessions.enter(activity, "com.example.kata.session");   // 宿主记下提供者、切换并重建主界面，然后 resume → attach
```

- **生命周期**：`enter` → 主界面重建 → `resume(context)` 取回会话 → `attach(host)`（主界面每次重建都会再来一次）→ … → `detach()`。
  宿主只持久化“是哪个提供者”，会话自己的进度由插件保存；系统回收后恢复主界面时同样 `resume`。`GuidedSessions.exit(activity)` 回到普通模式；
  用户关闭应用后重新打开、或从首页打开别的项目时，宿主也回到普通模式，再次 `enter` 时接着上次的进度。
  接替旧功能的插件可以在 `onLoad` 里调 `GuidedSessions.claimPendingMode(context, id)`：主界面还开着引导模式、宿主却没有记下提供者时
  （升级前停在原学习模式的用户），由它接手；已经记下了别的提供者时不变。
  插件停用或卸载时若正在用它，宿主退出引导模式，已经打开的项目照常可用。
- **`GuidedHost`**（`attach` 到 `detach` 之间有效）：`openProject`、`openFile`、`setFileText(path, text, hintMarkers...)`
  （写入文件；`hintMarkers` 里的串从文字里删掉、原位置记成提示箭头，序号即下标）、`getFileLines`（含未保存的修改）、`reloadChangedFiles`、
  `filesChanged`、`saveAll`、`showPanel(GuidedPanel)`、`isHintVisible`（学员还没点过箭头）、`build()`（构建并运行当前项目）、`refresh()`、`exit()`；
  宿主 API 11 起还有 `preview(path)`（不经构建，在宿主的预览页里显示文件：布局 XML 在布局设计器的只读预览里，网页在网页预览里；
  页面上的通过卡片用 `step()` 的说明与按钮文字，“继续”回到 `onAdvance()`，自由练习里只预览）与 `openDesigner(path)`（布局 XML 在布局设计器里
  做这一步：上方任务条显示课时标题与 `step().designerTask`，按钮是 `runLabel()`；点按钮时保存布局并回到 `onPrimaryAction()`，
  自由练习里另有运行按钮回到 `onRun()`）。
- **`GuidedSession`**：`title()`（操作栏图标与两段标题）、`step()`（当前这一步给宿主运行页面的说明：期望输出、通过 / 未通过的说明、
  要直接预览的文件、按钮文字、朗读语言）、`actionLabel()` / `runLabel()`、`isEditable(path)`、`isFreePractice()`、`hasMultipleFiles()`；
  回调 `onPrimaryAction()`（提示条按钮）、`onRun()`、`onRestart()`、`onAdvance()`（这一步通过）、`onRetry()`、`onBuildFailed()`、
  `onEntryPointMissing()`、`onPassedInBackground()`、`onHintTapped()`、`onNavigateUp(activity)`。全部在主线程。
- **运行由宿主按项目类型完成**：会话调 `host.build()` 后，Java / C++ 控制台程序在输出页里运行，输出与 `step().expectedOutput` 比较；
  网页在网页预览里打开；Android 应用安装后等它启动（应用包名以 `com.aide.trainer.` 开头时，编译器在 `onCreate` 里插入启动回执）；
  `step().previewFile` 是布局 XML 时构建成功后不安装，直接在布局设计器的只读预览里显示它（宿主 API 11 起；之前是旧的布局预览页）。
  网站项目的“运行”在网页预览里打开首页、页面载入后通过（宿主 API 11 起不再用旧的网页设计页）。
  结果与学员点的按钮回到 `onAdvance()` / `onRetry()`，编译错误回到 `onBuildFailed()`。编辑器操作栏的“设计”在引导模式下打开 `openDesigner` 的任务模式。
  输出页的音效与朗读开关是默认偏好里的 `trainer_sound`（默认开）与 `trainer_voice`（默认关）。
- 引导模式的开关仍是原学习模式的偏好（`TrainerMode`），底包很多界面按它调整，第三方插件不要直接改它，用 `enter` / `exit`。

### 打开项目与新建项目

`context.openProject(activity, directory)` 在编辑器里（普通模式）打开一个项目目录，`context.openNewProject(activity)` 打开“新建项目”。
例如课程的示例项目解开后用前者打开。

### 内置插件

随应用发布的插件（`PluginManager.registerBuiltin`，宿主启动时登记）：代码在应用里，同样只经 `PluginContext` 接入宿主，
在插件页里和第三方插件一起列出（标“内置插件”），可以停用（停用后它的注册全部移除），不能卸载；第三方插件不能使用它们的 id。
清单可选的 `names`（与 `descriptions` 同样的语言键）给出各语言的名称。目前内置的是 `io.github.zeroaicy.aide.course`（交互式课程）。

## 课程包（宿主 API 11）

只想提供**课程内容**的插件不用自己写学习页、判题和进度：把课程定义、文字、课时模板、示例与图标放进插件包里注册成“课程包”，
内置的课程引擎（“交互式课程”插件）负责列出、上课（引导模式）、判题、记进度，课程和内置课程一起出现在“学习”的课程列表里
（按来源分组：“内置课程”与各插件名；课程页第一行写着来自哪个插件、哪个版本）。内置的 Java / JavaScript / 网页 / Android / 游戏 / NDK
课程本身就是引擎的“第一方课程包”（应用 assets 里的 `trainer/course-pack.json`），格式与下面相同，只是文字来自宿主的字符串资源。
“交互式课程”插件被停用时，所有课程（包括插件提供的）都不可用。

### 注册

- **清单声明**（Lua 插件、Java 插件、纯声明插件都能用，不写代码）：`"coursePacks": ["courses"]`，每项是插件包里的一个目录
  （空串或 `.` 是包的根目录），最多 8 个，目录里必须有 `course-pack.json`（导入时检查）。只有 `coursePacks` 的插件是纯声明插件。
- **Java**：`context.registerCoursePack("courses")`；内容不在插件包里（例如运行时下载到 `getDataDir()`）时实现
  `plugin.course.CourseSource`（按相对路径打开文件），用 `context.registerCoursePack(source, "course-pack.json")` 注册。
- **Lua**：`aide.coursePack("courses")`；注册前可用 `aide.hasFeature("coursePack")` 判断宿主是否支持。

插件停用或卸载时宿主自动注销课程包；`plugin.course.CoursePacks` 是已注册的课程包（宿主内部用，插件不需要直接调）。

### 目录结构

```
courses/
  course-pack.json        课程包清单（必需）
  strings.json            文字表（可选，课程文件里 @string/名字 从这里取）
  hello.xml               一门课程（格式同内置课程，见下）
  templates/console.zip   课时模板（Files 的 template="console"）
  samples.zip             示例项目（可选，每个示例是 zip 里的一级目录）
  icon.png                课程图标（可选）
```

包里的路径都相对于课程包根目录：不能含 `..`、`.`、空段、反斜杠、冒号或 NUL，不能以 `/` 开头或结尾，≤ 240 字。

### course-pack.json

```json
{
  "format": 1,                          // 可选，目前只有 1；更高的版本由以后的宿主读
  "defaultLanguage": "en",              // 可选：文字表 default 与课程文件里直接写的文字的语言（朗读用），缺省 en
  "strings": "strings.json",            // 可选：文字表的路径，缺省 strings.json（没有这个文件就没有文字表）
  "courses": [ {                        // 1～32 门
    "id": "hello",                      // 必填，[A-Za-z0-9_.-]，≤ 64 字，包内唯一；对外的课程 id 是 <插件 id>:hello
    "file": "hello.xml",                // 必填，课程文件
    "order": 100,                       // 可选，同一来源里的排序（小的在前），缺省 1000；插件课程排在内置课程后面
    "templates": "templates/",          // 可选，课时模板前缀：template="x" 对应 <前缀>x.zip，缺省 templates/<id>_
    "samples": "samples.zip",           // 可选，示例 zip；"a.zip!/dir/" 表示 zip 里 dir/ 下的一级目录才是示例
    "icon": "icon.png"                  // 可选，PNG / JPEG / WebP，≤ 512 KB（缩到 192 像素）；也可写在 <Course icon>
  } ]
}
```

### 课程文件

一门课程是一个 XML 文件（AIDE 原有的课程格式；根元素之前不能有 DOCTYPE / 实体声明）。元素按“直接子元素”读，`Files`、`Run`、
`ExpectedOutput`、`CodeHint*` 取第一个同名后代。标“文字”的属性按下一节解析与本地化，其余属性原样使用。

| 元素 | 属性 | 说明 |
|---|---|---|
| `<Course>` | `title`（文字）、`full_title`、`code_section`、`explore_section`、`code_template`（文字）、`icon`、`release_date`（`yyyy-MM-dd`） | 根元素。`title` 按最后一个空格分成两段作操作栏的两行（“Java 技能”）。子元素：课程级 `<Files>`、`<Sample>*`、`<Lesson>*` |
| `<Files>` | `template`、`template2`（模板名，`[A-Za-z0-9_.-]`）、`package_name`（包名后缀，学员应用包名是 `com.aide.trainer.<后缀>`）、`project_name`、`open_path`（打开的子目录） | 课时项目：开始一课时把模板解到课时目录。子元素 `<CodeFile name="Main.java"/>`：课时的代码文件（第一个是默认的练习文件）。课时里也可以有自己的 `<Files>` |
| `<Lesson>` | `id`（插件课程包**必填**，`[A-Za-z0-9_.-]`，课程内唯一，进度按它保存）、`title`、`description`、`section`（文字）、`example`（原样，加粗显示在说明后）、`release_date` | 一课。`section` 非空时课程页在这一课前显示分段说明；发布 60 天内且没学完的课标“新”。子元素 `<Exercise>*`（没有时补一个空练习） |
| `<Exercise>` | `task`（文字，提示条上的任务）、`designer_task`（文字，在布局设计器里显示的任务）、`code_file`（这一步编辑的文件，缺省第一个 CodeFile）、`level`（1～5，难度；不写表示最后的自由练习） | 一步。第一步的任务前自动加上课时说明；最后一个练习是自由练习（可以随便改、运行，进入下一课前提示） |
| `<SourceCode>` | `code_file`（写入哪个文件，缺省练习的文件） | 这一步开始时写入文件的代码（CDATA）。占位：`$code_hint$`、`$code_hint_1$`～`$code_hint_10$` 是提示箭头的位置，`$package_name$`、`$project_name$`，`$space$` 删掉（用于保留首行空白） |
| `<ExpectedCode>` | `fail`（文字，不满足时的说明）、`count`（-1 至少一次，缺省；0 不能出现；n 恰好 n 次）、`start_line` / `end_line`（只看这些行，从 1 起）、`match`（`text` 缺省 / `regex`） | 判题规则，见“判题”。可以有多条，按顺序检查，第一条不满足的给出说明 |
| `<ExpectedOutput>` | `fail`、`hint`（文字） | 运行输出应为元素里的文字（控制台程序，宿主输出页比较）；`hint` 在再试一次时追加到任务后 |
| `<Run>` | `success`（文字，通过时的说明）、`success_duration`（秒，1～600，缺省 10）、`file`（直接预览的文件，见下） | 这一步要运行：代码检查通过后由宿主构建并运行项目 |
| `<CodeHint/>`、`<CodeHint_N/>` | — | 提示箭头指向 `$code_hint$` / `$code_hint_N$` 的位置。难度 1 的练习要先点过箭头才算完成 |
| `<Sample>` | `id`（示例 zip 里的目录名，`[A-Za-z0-9 _.-]`）、`title`、`description`（文字）、`project_dir`（要打开的子目录）、`release_date` | 示例项目：解到应用私有目录后以普通模式打开；示例 zip 里没有的不列出。子元素 `<CodeFile>` |

### 文字与本地化

- 文字属性可以直接写文字，也可以写 `@string/名字 参数1 参数2 …`：按界面语言取一条文字，空格分开的参数代入 `%1$s`、`%2$s`。
  内置课程取宿主的字符串资源；**插件课程包取包里的文字表 `strings.json`**（写法相同，名字 `[A-Za-z0-9_.]`）：

  ```json
  { "default": { "hello_title": "Hello Skills", "hello_task": "Change the text to %1$s." },
    "zh-CN":   { "hello_title": "你好 技能",    "hello_task": "把文字改成 %1$s。" },
    "de":      { "hello_title": "Hallo Kurs" } }
  ```

  选表：界面语言的完整标签（`zh-CN`）→ 语言（`zh`）→ 同语言的其它地区 → `default`；选中的表里没有这一条时用 `default` 的。
  文字按 `String.format` 代入参数，**字面的百分号写 `%%`**。解析不了的引用原样显示。最多 20 种语言、2 万条、每条 16 K 字，文件 ≤ 1 MB。
- 之后统一做课程的轻量标记：`'_文字_'` 斜体、`!_文字_!` 粗体、单个下划线是空格、两个下划线是一个下划线、`\n` 换行，尖括号转义（按 HTML 显示）。
- 朗读语言：引用的文字在选中的表里有译文时是界面语言，否则是 `defaultLanguage`（内置课程是英语）。

### 判题

1. **代码检查**（提示条按钮“继续 / 运行”时）：
   - `<ExpectedCode>`（`match="text"`）：比较前去掉所有空格与 Tab，空行不参与；某行包含期望代码算一次，期望代码跨行时从某行开头、后面若干非空行连起来能拼出也算一次。
   - `<ExpectedCode match="regex">`：在第 `start_line`～`end_line` 行的原文（不去空白，用换行连起来）里数匹配次数（多行模式，`^ $` 按行），次数规则同上。
     正则要能在 Android 的 ICU 上编译：右花括号要写 `\}`，左花括号只能开始 `{2}`、`{1,3}` 这类数量词，不能用 `\p{java…}`、`i m s x` 以外的内嵌标志和嵌套字符类；
     ≤ 300 字，不能“数量词套不限上限的数量词”（如 `(a+)+`、`(.*)*`），不限上限的数量词最多 6 个。只看这几行的前 64 K 字、最多数到 1000 次，
     执行超过 300 毫秒算不通过。不合格的正则在读课程时就报错（课程包的这门课不列出，课程列表里显示原因）。
   - 难度 1 且有 `<CodeHint>` 的练习：学员还没点过提示箭头时不通过。
2. **运行**（`<Run>`）：代码检查通过后宿主按项目类型构建并运行——控制台程序在输出页里运行、输出与 `<ExpectedOutput>` 比较；网页在网页预览里打开；
   Android 应用安装后等它启动（包名以 `com.aide.trainer.` 开头时编译器插入启动回执）；`file` 是布局 XML 时在布局设计器的只读预览里显示
   （见“引导模式”的宿主预览）。**课程没有执行命令的能力**：只能触发宿主现有的这些运行方式。
3. 没通过时按难度记失败分（`6 - level`，难度不写的不计），一课累计超过 10 分时提议跳过这一课；学完一课时按平均每个练习的失败分记星级（每 1.5 分少一颗）。

### 课时项目与示例

- 开始一课时把模板（`<模板前缀><template>.zip`，再加 `template2`）解到课时目录：条目名与文本文件（`.java .xml .c .cpp .h .html .css .js` 等）里的
  `$project_name$`、`$package_name$`（路径里换成目录）、`$package_name_jni$` 换成课时的项目名与包名，`$flavor_name$` 去掉，文本统一为 LF；
  **已有的文件不覆盖**（学员改过的代码保留到“重新开始”）。条目不能解到课时目录以外（`..`、绝对路径、盘符、符号链接都拒绝），最多 4096 个条目、共 64 MB。
- 课时目录是应用私有目录下的 `Lessons/<插件 id>/<课程 id>/<课时 id>`，示例目录是 `Samples/<插件 id>/<课程 id>/<示例 id>`（内置课程沿用原来的 `Lessons/<课时 id>`、`Samples/<示例 id>`）。

### 进度、停用与升级

- 进度按（插件 id、课程 id、课时 id）保存：插件课时的进度键是 `<插件 id>/<课程 id>/<课时 id>`，不同插件、不同课程的同名课时互不影响。
- 插件停用或卸载：课程从列表里消失，**进度保留**；正在上它的课时宿主退出引导模式，课时项目作为普通项目留在编辑器里；
  以后插件回来，从课程页接着上。进程重启时当前课时所在的包不在了，同样回到普通模式。
- 插件升级：课时按 id 对应——id 不变的课时保留进度与成绩（练习变少时当前练习落到最后一个），删掉的课时进度留着但不显示，新课时从头开始；
  课时目录里已有的文件不被新模板覆盖。课时内容大改、旧进度不再适用时，给它换一个新的 id。

### 限制（课程包是不可信输入）

清单 ≤ 64 KB；课程文件 ≤ 2 MB；每门课 ≤ 200 课时，每课 ≤ 100 个练习，每个练习 ≤ 20 段代码、≤ 50 条判题规则，≤ 50 个示例，≤ 20 个代码文件；
文字属性 ≤ 16 K 字、代码 ≤ 256 K 字；包名、项目名、打开路径、文件名都要是安全的相对路径。不合格的课程包或课程不列出，
课程列表下方显示“来源：原因”，不影响其它课程，也不会让应用崩溃。

### 最小示例

插件包（Lua 插件或纯声明插件都行）：

```
aide-plugin.json      {"id": "com.example.kata", "name": "Kata", "coursePacks": ["courses"], "minHostApi": 11}
courses/course-pack.json
courses/strings.json
courses/hello.xml
courses/templates/console.zip      里面是 Main.java（一个空的 Java 控制台项目）
```

`courses/course-pack.json`：

```json
{ "courses": [ { "id": "hello", "file": "hello.xml", "templates": "templates/" } ] }
```

`courses/hello.xml`：

```xml
<Course title="@string/title" code_template="@string/template">
    <Files template="console" project_name="Kata">
        <CodeFile name="Main.java" />
    </Files>
    <Lesson id="first" title="@string/first" description="@string/first_description">
        <Exercise task="@string/first_run" level="1">
            <SourceCode><![CDATA[
public class Main {
    public static void main(String[] args) {
        System.out.println("Hello$code_hint$ World");
    }
}
            ]]></SourceCode>
            <Run success="@string/first_ran" />
        </Exercise>
        <Exercise task="@string/first_change '_Hi_World_'" level="4" code_file="Main.java">
            <CodeHint />
            <ExpectedCode match="regex" fail="@string/first_fail"><![CDATA[println\(\s*"Hi World"\s*\)]]></ExpectedCode>
            <ExpectedOutput fail="@string/first_output_fail">Hi World</ExpectedOutput>
            <Run success="@string/first_ran" />
        </Exercise>
        <Exercise task="@string/first_free" />
    </Lesson>
</Course>
```

`courses/strings.json` 给出 `title`、`template`、`first`、`first_description`、`first_run`、`first_ran`、`first_change`（含 `%1$s`）、`first_fail`、
`first_output_fail`、`first_free` 的 `default` 与各语言文字。完整的可运行示例见示例插件的 `courses/`（文末“示例”）：
`ini-viewer` 在 Lua 里注册，`markdown-mark` 只写清单的 `coursePacks`。

## Markdown 页面文件（宿主 API 11）

Markdown 扩展在 `contribute` 里用 `page.script(path)` / `page.stylesheet(path)` 加载的脚本与样式表，默认来自应用的 `assets/markdown/`。
宿主 API 11 起插件也能提供这些文件（`io.github.greglee.aide.markdown.MarkdownAssets`），扩展照样按相对路径引用：

- **清单声明**（Java 插件、Lua 插件、纯声明插件都能用，不写代码）：`"markdownAssets": "markdown"`，插件包里的一个目录（不能是包的根目录）。
  导入时检查：至少 1 个、最多 64 个文件，单个不超过 16 MB、合计不超过 32 MB，路径每段只用字母、数字与 `. _ -`。
  加载时宿主把它们解到插件数据目录（CRC 不变就不重解），按目录内的相对路径提供：包里的 `markdown/mermaid/mermaid.min.js`
  就是页面里的 `mermaid/mermaid.min.js`。只有 `markdownAssets` 的插件是纯声明插件。
- **代码注册**（Java 插件）：`context.registerMarkdownAsset("myext/chart.js", file)`，`file` 一般放在 `getDataDir()` 里（从包里解出或自己生成）。
- 只能新增文件：不能替换应用自带的 `assets/markdown/` 文件，也不能与别的插件提供的同名（同名的那个文件被跳过并记为冲突，
  其余文件照常提供）；停用或卸载时移除。
- 页面用 `file://` 地址加载这些文件，只有允许脚本的页面（编辑器预览、文件查看器）会用到；外来内容（`safePage`）不加载任何脚本。
- 内置的 Mermaid 扩展：有插件提供 `mermaid/mermaid.min.js`（完整版）时改用它，否则用应用自带的 `mermaid/mermaid.tiny.js`
  （不含思维导图与架构图，这两种图显示安装提示与原文）。`tools/plugin/mermaid/` 就是提供完整版的纯声明插件。

## 插件设置（宿主 API 12）

清单里的 `settings` 声明插件的设置项，宿主在插件详情页的“设置”分组里显示它们：开关就地切换，文字、数字、选项与路径点开对话框改，
改过的项行尾“更多”菜单里可以“恢复默认值”。值存在插件自己的设置文件（`plugin_settings_<id>`）里，卸载插件时删掉，
不写应用的设置。

```json
"settings": [
  {
    "key": "typeCheckingMode",
    "type": "enum",
    "default": "standard",
    "title": {"en": "Type checking", "zh-CN": "类型检查"},
    "summary": "How strictly Pyright checks types",
    "options": [
      {"value": "off", "title": {"en": "Off", "zh-CN": "关闭"}},
      "basic", "standard", "strict"
    ],
    "lsp": "python.analysis.typeCheckingMode",
    "lspTarget": "configuration"
  },
  {"key": "maxProblems", "type": "number", "default": 100, "min": 1, "max": 1000, "title": "Maximum problems"}
]
```

| 键 | 说明 |
|---|---|
| `key` | 必填，字母开头，字母、数字、`_ . -`，最长 64；同一插件里不能重复 |
| `type` | 必填：`boolean`、`string`、`number`、`enum`、`path`（文件或目录的路径，按文字存） |
| `default` | 可选，类型要对；没写时 boolean 为 false、number 为 0（有范围时取范围内最近的）、enum 为第一个选项、string 与 path 为空串 |
| `title`、`summary` | 字符串（各语言通用）或按语言的对象（`zh-CN` → `zh` → 同语言其它地区 → `en` → 第一个）；没有 title 时显示 key |
| `options` | enum 必填，1～64 项；字符串或 `{"value", "title"}` |
| `min`、`max` | 可选，number 的范围 |
| `lsp` | 可选，点分路径：把值带给插件的语言服务器（见下） |
| `lspTarget` | 可选：`all`（默认，initializationOptions 与 workspace/configuration 都带）、`configuration`、`initializationOptions` |
| `restart` | 可选，true 时改了以后重启插件的语言服务器，而不是发 didChangeConfiguration |

- 最多 64 项；文字最长 4000、标题最长 200。清单是不可信输入：不合格的项跳过并在日志里记一条，插件照常加载。
- 设置文件里存的值不合格（插件新版删了某个选项、改了范围）时按默认值算。

**带给语言服务器。** 写了 `lsp` 的项按点分路径组成一个对象，例如上面的项组成
`{"python": {"analysis": {"typeCheckingMode": "standard"}}}`，与清单声明的服务器的 `configuration`（没写时是 `initializationOptions`）
深合并后回答 `workspace/configuration`；`lspTarget` 为 all 或 initializationOptions 的项还合并进 `initializationOptions`。
用户改了一项：只进 configuration 的项给插件正在运行的服务器发 `workspace/didChangeConfiguration`；进 initializationOptions 的项与
`restart: true` 的项重启服务器（initializationOptions 只在握手时发）。服务器不认的 initializationOptions 键可能报错（gopls 就会），
这时把 `lspTarget` 写成 `configuration`。用 Java 注册的服务器自己覆盖 `configuration(projectRoot)`，在监听里调 `configurationChanged()`。

**Java**：`context.getSettings()` 返回只读的 `io.github.greglee.aide.plugin.settings.PluginSettings`：

```java
PluginSettings settings = context.getSettings();
String mode = settings.getString("typeCheckingMode", "standard");
double limit = settings.getNumber("maxProblems", 100);
settings.addListener((s, key) -> {            // 在改设置的线程（多半是主线程）调，不要在里面做耗时的事
    if ("maxProblems".equals(key)) reload(s.getNumber(key, 100));
});
```

`get(key)` 返回 `Boolean`、`Double` 或 `String`（清单里没有这一项时为 null），`all()` 是全部当前值，`isDefault(key)` 判断用户改过没有，
`declarations()` 是解析后的声明；`lspConfiguration()`、`lspInitializationOptions()` 是带 `lsp` 的项组成的对象。
插件停用或卸载时宿主去掉它加的监听。插件不能改设置的值，只有用户在详情页里改。

**Lua**：`aide.settings.get(key)`、`aide.settings.all()`（表）、`aide.settings.isDefault(key)`，
`aide.settings.onChange(function(key, value) … end)` 在后台线程排队调用（与插件的其它 Lua 调用串行）。

```lua
if aide.hasFeature and aide.hasFeature("settings") then
  local level = aide.settings.get("maxProblems")
  aide.settings.onChange(function(key, value) aide.log(key .. " = " .. tostring(value)) end)
end
```

旧宿主忽略 `settings`，插件照常导入（详情页没有“设置”）；想兼容旧宿主就把 `minHostApi` 留低，读设置前判断
`context.getSettings` 是否存在（Java 用反射或捕获 `NoSuchMethodError`），Lua 用 `hasFeature("settings")`。
官方的 Python、Go 插件都带了设置（类型检查、补全时自动导入；Staticcheck、gofumpt）。

## 插件设置页（宿主 API 15）

清单写了 `settingsPage`、插件又是启用的，应用“设置”首页就多一行这个插件，点开是它自己的设置页：上面是清单 `settings` 的各项
（与插件详情页“设置”一节同一套控件，值也存在同一个文件里），下面是插件登记的**操作行**，最后一行进插件详情。
没有插件声明时首页不显示“插件”分区；停用、卸载、重装插件后首页立刻跟着变。旧宿主忽略这个键，插件照常导入。

```json
"settingsPage": {
  "title": {"en": "Sync", "zh-CN": "同步"},     // 可选，写法同 settings 的 title；没写时用插件名称
  "summary": "Account and cache",              // 可选，首页那一行的第二行；没写时用插件说明
  "icon": "rocket",                            // 可选，见下表；默认 puzzle
  "group": "build"                             // 可选：放进首页的哪个分区；没写时放在“插件”分区
}
```

也可以只写 `"settingsPage": true`，全部用默认值。

| 键 | 取值 |
|---|---|
| `icon` | `puzzle`、`hammer`、`terminal`、`languages`、`bot`、`rocket`、`bug`、`lightbulb`、`flask-conical`、`git-branch`、`search`、`keyboard`、`paintbrush`、`code-xml`、`file-code`、`square-pen`、`info`（与设置首页同一套线条图标） |
| `group` | `ui`（界面）、`edit`（编辑）、`code`（代码）、`build`（构建）、`project`（项目）、`extension`（扩展）、`other`（其他） |

清单是不可信输入：不认识的图标或分区、不是字符串也不是对象的标题，只在日志里记一条并按默认值处理，不影响导入。

**操作行。** 插件可能在单独的进程里运行，所以不交 View，只交数据和回调，宿主照着画：

```java
context.registerSettingsAction(new SettingsActionProvider() {      // io.github.greglee.aide.plugin.settings
    @Override public String id() { return "com.example.sync.login"; }
    @Override public String title() { return "Sign in"; }
    @Override public String summary() { return "Needed for sync"; }    // 可选
    @Override public String icon() { return "person"; }                // 可选，见下
    @Override public int order() { return 0; }                         // 可选，小的在前，相同时按 id
    @Override public String status() {                                 // 可选，显示在说明后面
        return account == null ? null : "Signed in as " + account;
    }
    @Override public String run() throws Throwable {
        account = login();
        return "Welcome";                // 给用户看的结果，可以是 null；抛异常表示失败，异常的消息显示给用户
    }
});
```

- `run` 在后台线程调用，可以做耗时的事；执行期间这一行显示进度圈、不能再点，结束后用一条提示显示返回的话（或失败原因），
  再重新取各行的 `status()`。注意它和工程动作相反：**返回的字符串是结果，不是错误**。
- `status()` 在打开设置页时与每次执行之后在后台线程取，要快（可以读文件，不要联网）；返回 null 表示没有状态，出错当作没有。
- `icon` 是 Material 图标名：`play_arrow`（默认）、`refresh`、`update`、`download`、`upload`、`delete`、`delete_sweep`、`build`、`tune`、
  `folder_open`、`open_in_new`、`content_copy`、`terminal`、`settings_backup_restore`、`history`、`cloud`、`person`、`link`、`info`、`help`、
  `check_circle`、`science`、`security`、`translate`、`edit`、`search`、`share`、`storage`、`code`、`extension`、`lock`、`palette`、`schedule`；
  不认识的按 `play_arrow` 画。
- 操作行只显示在插件自己的设置页里，没声明 `settingsPage` 时登记不报错，但没有地方显示。`id` 在全部插件之间唯一，建议以插件 id 开头；
  重复时跳过并记为冲突（见“冲突与文件类型的处理者”）。停用或卸载插件时宿主撤销它登记的操作行。
- 插件跑在单独进程里时，`status()`、`run()` 都转到插件进程调用；插件进程不在时没有状态，`run` 提示失败。
- 用了它的插件把清单的 `minHostApi` 写成 15；想兼容旧宿主就把 `minHostApi` 留低，调用前捕获 `NoSuchMethodError` 与 `NoClassDefFoundError`。

**Lua**：`aide.settingsAction{ id, title, summary, icon, order, status, run }`，键的意思同上；`run` 返回字符串是给用户看的结果，
`error(...)` 表示失败；`status` 出错时写日志、当作没有状态。

```lua
if aide.hasFeature and aide.hasFeature("settingsAction") then
  local signedIn = false
  aide.settingsAction {
    id = "com.example.lua.login",
    title = "登录",
    summary = "同步需要账号",
    icon = "person",
    status = function() if signedIn then return "已登录" end end,
    run = function()
      signedIn = true
      return "登录成功"
    end,
  }
end
```

## Lua 插件（宿主 API 2）

不需要编译：把 `aide-plugin.json`（含 `"lua": "main.lua"`、`"minHostApi": 2`）与 `.lua` 文件打成 zip，改扩展名为 `.aplug` 即可导入。
解释器为 [LuaJ](https://github.com/luaj/luaj) 3.0.1（Lua 5.2），标准库与 `luajava` 均可用，`os.exit` 被禁用；`luajava.bindClass` / `newInstance` 只找得到 Android 与 Java 平台类
（`java.*`、`android.*` 等），找不到 AIDE+ 与第三方库的类；交给脚本的对象（`aide.context`、`task`）可以直接调用公开方法。
`require "lib.ini"` 在插件包内查找 `lib/ini.lua`。`print` 写入日志。同一插件的 Lua 代码串行执行（预览在后台线程调用）。

| `aide.` | 说明 |
|---|---|
| `id`、`version`、`hostApi`、`locale`、`dataDir` | 插件 id 与版本、宿主 API、界面语言标签（如 `zh-CN`）、插件自己的数据目录（卸载时删除） |
| `context` | 应用 Context（luajava 对象） |
| `log(...)`、`toast(text)` | 写日志（插件页详情与 AIDE+ 日志）；在主线程弹出短提示 |
| `markdown{ id, css, js }` | 给 Markdown 预览加样式与页面脚本（脚本只在允许脚本的页面运行） |
| `filePreview{ id, extensions, render, priority, previewText }` | 文件预览：扩展名命中时调用 `render(path, text, name, entry)`，返回 HTML（片段会套上与应用一致的样式；完整页面原样显示）。`entry` 为压缩包内条目名，磁盘文件为 nil；`priority` 默认 150（高于内置）；`previewText = true` 时文本文件直接进预览而非编辑器 |
| `editorPreview{ id, extensions, title, render, priority, projectTypes, markers }` | 编辑器预览：编辑器右上角“代码 \| 预览”切换里的一种预览（`projectTypes`、`markers` 宿主 API 23 起，可选，见“编辑器预览”），`render(path, text)` 返回 HTML，文本为编辑器当前内容（含未保存的修改），编辑后自动刷新 |
| `onUnload(function)` | 停用或卸载前调用 |
| `hasFeature(name)` | （宿主 API 9）宿主有没有这项能力：`markdown`、`filePreview`、`editorPreview`、`projectTemplate`、`projectAction`、`buildTask`、`terminal`，宿主 API 11 起还有 `coursePack`，12 起还有 `settings`，14 起还有 `fileAction`，15 起还有 `settingsAction`，16 起还有 `gotoProvider`，19 起还有 `taskType`，20 起还有 `console`，23 起还有 `editorAction`，25 起还有 `mcpTool`，26 起还有 `editorHighlighter`、`editorCompletion`、`editorSnippet`、`editorEvent`，27 起工具支持 `kind`。旧宿主没有这个函数，先判断 `aide.hasFeature` 不为 nil |
| `settings` | （宿主 API 12）清单 `settings` 的值：`get(key)`、`all()`、`isDefault(key)`、`onChange(function(key, value) … end)`，见“插件设置” |
| `coursePack(directory)` | （宿主 API 11）插件包里这个目录是一个课程包（目录里有 `course-pack.json`），课程由内置课程引擎上课与判题，见“课程包”；同清单的 `coursePacks` |
| `projectTemplate{ name, zip, description, category, technology, package, module, open }` | （宿主 API 9）新建项目模板，键与校验同清单的 `templates`，`zip` 是插件包里的条目 |
| `projectAction{ id, title, order, runs, appliesTo, run }` | （宿主 API 9）构建面板里的工程动作，见下；`runs = true`（宿主 API 16）时脚本工程的运行按钮执行它 |
| `fileAction{ id, title, order, places, appliesTo, run }` | （宿主 API 14）文件菜单项，见下与“文件菜单项” |
| `editorAction{ id, title, order, places, extensions, appliesTo, run }` | （宿主 API 23）编辑器动作：选中文字的菜单、“更多 › 插件”与快捷工具栏，见“编辑器动作” |
| `editorHighlighter{ id, extensions, priority, highlight }` | API 26，`highlight(ctx)` 返回 `{{start=0, ['end']=4, kind='keyword'}}` 或空表 |
| `editorCompletion{ id, extensions, complete }` | API 26，`complete(ctx)` 返回 `{{name='task', kind='keyword'}}` 等候选 |
| `editorSnippet{ id, extensions, trigger, title, body }` | API 26，静态片段，见“编辑扩展” |
| `editorEvent{ id, extensions, onEvent }` | API 26，`onEvent(event)` 收到 `opened/content_changed/saved/closed`，无返回值 |
| `gotoProvider{ id, title, search, adjust }` | （宿主 API 16）“跳转”里的条目，见下与“跳转” |
| `settingsAction{ id, title, summary, icon, order, status, run }` | （宿主 API 15）插件设置页里的操作行，见“插件设置页” |
| `buildTask{ id, phase, title, order, appliesTo, run }` | （宿主 API 9）构建步骤，见下 |
| `runInTerminal(directory, script)` | （宿主 API 9）在内置终端新开会话跑一段 sh 脚本（设置里“构建命令的终端环境”）；异步，立刻返回，失败只写日志 |
| `console{ id, title, start, input, close }` | （宿主 API 20）交互控制台：`input(session, line)` 每输入一行调用一次，`session.id`、`session:write(text)`（可带终端颜色）、`session:isCancelled()`；`error(...)` 显示在控制台里。见“交互控制台” |
| `mcpTool{ id, kind, description, inputSchema, call }` | （宿主 API 25；`kind` 性质声明为 API 27）登记内置 AI 与对外 MCP 共用的工具，见“AI 助手与 MCP 工具” |
| `openConsole(id)` | （宿主 API 20）打开登记过的交互控制台（新开一个页面），立刻返回 |

页面允许脚本、禁止联网，链接只在点按时交给系统打开 http(s)。`render` 抛出的错误显示在预览中。

### 工程动作与构建步骤（宿主 API 9）

与 Java 插件的 `ProjectActionProvider`、`BuildTaskProvider` 同一套：在任务列表里占一条（状态、耗时、输出），“停止”能中断，按 `id` 有开关。
`run` 在后台线程调用（与同一插件的其它 Lua 调用串行），返回 nil 表示成功，返回字符串表示失败原因；只读写工程目录与 `aide.dataDir`。

```lua
-- 构建面板里的一项；appliesTo 可省略（默认打开了工程就出现），root 是工程目录路径
aide.projectAction {
  id = "com.example.lua.count",          -- 稳定且唯一，建议用插件 id 做前缀
  title = "统计 .ini 文件",
  appliesTo = function(root) return root ~= nil end,
  run = function(root, task)
    local names = luajava.new(luajava.bindClass("java.io.File"), root):list()
    local n = 0
    for i = 1, names.length do             -- Java 数组：下标从 1 开始，长度用 .length
      task:checkCancelled()                -- 耗时循环里要检查“停止”
      if names[i]:match("%.ini$") then n = n + 1 end
    end
    if n == 0 then task:skip("没有 .ini 文件") end
    task:output("找到 " .. n .. " 个 .ini 文件")
  end,
}

-- 文件菜单项（宿主 API 14）：file 是长按的文件或文件夹（编辑器菜单里是当前文件），root 是工程目录或 nil；
-- places 不写时两处都有，appliesTo 不写时对所有文件都出现（不建议）
if aide.hasFeature("fileAction") then
  aide.fileAction {
    id = "com.example.lua.lines",
    title = "统计行数",
    places = { "file_browser", "editor" },
    appliesTo = function(file, root) return file:match("%.ini$") ~= nil end,
    run = function(file, root, task)
      local n = 0
      for _ in io.lines(file) do n = n + 1 end
      task:output(n .. " 行")
    end,
  }
end

-- “跳转”（宿主 API 16）：search 与 adjust 至少写一个。条目是表：name 必填，kind、detail、path、line、column、length、library、priority 可选；
-- adjust 返回改过的 item 表示换掉，返回 false 表示不显示，什么都不返回表示不改
if aide.hasFeature("gotoProvider") then
  aide.gotoProvider {
    id = "com.example.lua.todo",
    title = "TODO.md",
    search = function(query, root, limit)
      local out, line = {}, 0
      local file = io.open(root .. "/TODO.md")
      if not file then return out end
      for text in file:lines() do
        line = line + 1
        local title = text:match("^#+%s*(.+)$")
        if title then out[#out + 1] = { name = title, kind = "other", detail = "TODO.md", path = "TODO.md", line = line } end
      end
      file:close()
      return out
    end,
  }
end

-- 构建步骤：phase 使用上面“可用阶段”表中的稳定 id
aide.buildTask {
  id = "com.example.lua.check",
  phase = "after_compile",
  title = "检查最低 SDK",
  appliesTo = function(request) return not request.library end,
  run = function(request, task)
    if request.minSdk < 21 then return "minSdk 至少要 21（现在是 " .. request.minSdk .. "）" end
  end,
}
```

`task` 是宿主的任务上下文：`task:output(text)`、`task:warning(text)`、`task:skip(reason)`（显示“已跳过”）、`task:checkCancelled()`（停止后抛出，宿主按“已停止”处理）。
构建步骤的 `request` 是表：`phase`、`projectRoot`、`modules`（模块目录数组）、`variant`、`apk`、`resourcesAp`、`outputDir`、`applicationId`、`minSdk`、`targetSdk`、`compileSdk`、`library`、`aapt2`、`androidJar`，宿主 API 22 起还有 `mavenLibraries`、`mavenRepositories`、`generatedResDirs`（见“Maven 库与生成资源”）；
没有的为 nil（`apk`、`resourcesAp`、`aapt2`、`androidJar` 只在 `after_package` 有）。`appliesTo` 出错时当作不适用并写日志，菜单与构建不受影响；
参数写错（缺 id、未知阶段、`run` 不是函数、模板压缩包不在包里）在加载时报错，插件停在加载失败。

用了这些接口的插件把清单的 `minHostApi` 写成 9；想兼容旧宿主就把 `minHostApi` 留低，注册前用 `hasFeature` 判断。
aide-next 也支持 Lua 插件，`aide` 表相同，但目前只有 `projectTemplate` 生效：其余注册不报错，在插件详情里列为“未生效”，`hasFeature` 返回 false。

示例：`ini-viewer`（.ini/.cfg 文件预览与编辑器预览、“跳转”里的节与键、构建面板的动作、Markdown `<kbd>` 样式、课程），见文末“示例”。
Java 插件也可以直接使用同样的 HTML 预览：`viewer.HtmlPreviewContent`、`editorpreview.HtmlEditorPreview`。

## 冲突与文件类型的处理者

- **冲突的项跳过，其余照常加载。** 注册的 id 已被内置或别的插件占用（编辑器预览、文件预览、Markdown 扩展与页面文件、构建步骤、
  工程动作、文件菜单项、“跳转”的来源、设置页操作、语言、语言服务器、反编译引擎、项目模板、学习入口、引导模式），或语言声明的后缀已被内置语言 / 别的插件的语言认领时，
  宿主跳过这一项、写一条警告日志并记下冲突，`register*` 不抛异常，插件其余功能照常生效。插件页在这个插件下显示
  “部分功能与 X 冲突，已跳过：…”，插件详情的“冲突”一节逐项列出。插件代码自己抛出的异常（`onLoad` 失败、找不到入口类等）
  仍按“生命周期与安全”整体失败并撤销已注册的功能。
- **导入前提示。** 导入确认框按清单里的 `languages`、`languageServers` 与模板预先算出会跳过或与别人共用的项并列出；
  代码里注册的项要加载后才知道，显示在插件页与插件详情里。
- **用户决定谁来处理。** 设置与插件页菜单里的“文件类型与处理者”按后缀列出着色、语言服务、格式化、编辑器预览与文件预览各有哪些候选
  （默认只列有插件参与或有多个候选的，“显示全部”列出全部）。用户可以选：着色用内置还是插件的语言；语言服务的主服务器是哪个，
  或“不用插件语言服务（用内置）”；格式化用语言服务器还是内置；编辑器预览与文件预览用哪个。选择按后缀记在专用的偏好文件里；
  **没选过的文件类型完全照下面的默认规则**，与以前相同。着色与语言服务的更改对之后打开的文件生效。
- **语言服务器** 只有 id 相同算冲突；多个服务器认同一个后缀是允许的：默认先注册的是主服务器（补全、跳转问它），其余一起收到文件同步并各自报诊断。
  用户选了主服务器时它排第一，选“用内置”时这类文件不交给任何插件服务器。语言服务器与内置引擎在同一位置报出相同的问题时，错误列表只显示一次。
- **预览的选择规则。** 编辑器预览与文件预览相同：
  1. 用户为这类文件选过预览（“文件类型与处理者”，或预览“更多”菜单里的“预览方式…”），且它仍能处理这个文件（没被停用、卸载，
     `priority` 不是 `NONE`）时用它；
  2. 否则 `priority` 大者优先，相同时后注册者优先（与以前相同）。

  插件要接管内置预览，返回比内置更高的优先级；不能复用内置的 id（同 id 会被跳过）。有多个预览能处理当前文件时，“更多”菜单里出现
  “预览方式…”，用户随时可以换回内置；插件也不会因为加载先后悄悄推翻用户已选的预览。

## 生命周期与安全

- 安装位置：`files/plugins/<id>/plugin.aplug`（只读，Android 14 起动态加载的 dex 必须只读），dex 插件由自己的类加载器加载（找类的先后见“能用哪些宿主的类”）；
  Lua 插件由 `plugin.lua.LuaPlugin` 读出包内脚本运行，权限与 dex 插件相同（luajava 可调用平台的任意 Java API）。
- 在应用进程加载前写入“加载中”标记、加载后清除；若应用在加载插件时崩溃，下次启动该插件被自动停用、弹出提示并在插件详情页显示原因。
- 在应用进程运行的插件，代码让应用崩溃（没接住的异常、原生崩溃、主线程卡死被系统结束）也一样：下次启动自动停用这个插件并提示。重新启用会清掉记录。
- 在插件进程运行的插件，加载时让进程崩溃，或 2 分钟内让进程崩溃 3 次，会马上停用并提示；应用不受影响。
- 加载异常（找不到入口类、`onLoad` 抛出等）记录为错误并撤销已注册的功能，不影响应用其它部分。
- 同 id 再次导入即升级/降级（确认框显示版本变化），旧版本先停用再替换。

## 示例

示例在公开的插件仓库 [AIDE-Plus-Plugins](https://github.com/AndroidIDE-CN/AIDE-Plus-Plugins) 的 `examples/` 里：

| 示例 | 写法 | 演示 |
|---|---|---|
| `ini-viewer` | Lua | 文件预览、编辑器预览、“跳转”、工程动作、Markdown 样式、课程包 |
| `markdown-mark` | Java | Markdown 扩展（`==高亮==`）、课程包 |
| `hugo-site` | 只写清单 | 工程类型（运行命令、一键安装要用的程序）、新建项目模板 |

`python3 examples/build.py` 打包不含 Java 代码的示例，输出 `examples/out/*.aplug`，在首页“插件”页导入即可。

**Java 插件在电脑上构建**：

**不需要 AIDE+ 源码**：从 Release 下载与目标版本相同的 `aide-plugin-api-<版本>.jar`（只用于编译，不要打进插件包；
jar 的 MANIFEST 里 `Host-Api-Version` 是它对应的宿主 API 版本，清单的 `minHostApi` 不要超过它）。
它只包含本文列出的接口，与 release 版保留名称的类一一对应。用命令行构建：

```
javac --release 11 -cp android.jar;aide-plugin-api-<版本>.jar;commonmark-0.24.0.jar -d classes src/**/*.java
d8 --min-api 26 --lib android.jar --classpath aide-plugin-api-<版本>.jar --output out classes/**/*.class
# 把 aide-plugin.json 与 out/classes.dex 打进 zip，扩展名改为 .aplug
# 只带 class 时不用 d8：jar --create --file classes.jar -C classes . ，把 classes.jar 打进去
```

用 Gradle 时把它声明为 `compileOnly files("libs/aide-plugin-api-<版本>.jar")`。示例的构建脚本也用这个 jar：

```
python3 examples/build.py markdown-mark --sdk <Android SDK> --api aide-plugin-api-<版本>.jar
```

## 发布到插件仓库

把打包好的 `.aplug` 与一份 `info.json` 用 Pull Request 提交到 [AIDE-Plus-Plugins](https://github.com/AndroidIDE-CN/AIDE-Plus-Plugins)
的 `plugins/<插件 id>/`，合并后自动发布，应用的“插件”页 →“仓库”→“社区”里就能看到并安装。仓库只收打包好的插件，不收源代码；
步骤、`info.json` 的字段与检查项见那里的 README。`io.github.aideplus.`、`io.github.greglee.` 与 `io.github.zeroaicy.` 开头的 id 留给官方插件。
