# AIDE-Plus-Plugins

[English](README.md)

AIDE+ 插件的发布仓库。应用里“插件”页 →“仓库”列的就是这里的插件。

| | |
|---|---|
| [`plugins/`](plugins) | 社区插件，用 Pull Request 提交 |
| [`examples/`](examples) | 带源码的小插件，可以照着改 |
| [`docs/`](docs) | 插件接口文档，从 AIDE+ 同步 |
| [Releases](https://github.com/AndroidIDE-CN/AIDE-Plus-Plugins/releases) | AIDE+ 下载的插件包：官方的（`io.github.aideplus.*`）与社区的 |

**提交的插件只收打包好的 `.aplug`，不放源代码。** 源码放在你自己的仓库，可以在 `info.json` 里填它的地址。

> 这里只核对包的格式，**不审查代码**。插件在 AIDE+ 里拥有应用的全部权限，安装前请确认信得过作者。

## 提交插件

1. 在 AIDE+ 里把插件打包（“插件”页 → 菜单 →“打包并导入插件”，或 Java 插件项目点“运行”），并确认**能正常导入和使用**。
2. Fork 这个仓库，加一个以插件 id 命名的目录，里面正好两个文件：

   ```text
   plugins/
     com.example.hello/
       hello.aplug      打包好的插件，文件名随意
       info.json        登记信息
   ```

   ```json
   {
     "submitter": "你的 GitHub 账号",
     "license": "MIT",
     "author": "作者（可不填，默认用插件清单里的）",
     "homepage": "https://github.com/you/hello（可不填，必须是 https）",
     "notes": "这个版本更新了什么（可不填，最多 4000 字）"
   }
   ```

3. 发 Pull Request，简单写写插件做什么。自动检查会核对格式并在不合格时说明原因。
4. 维护者合并后，自动发布到 Release 并更新 `index.json`，几分钟后就能在应用里看到。

`.aplug` 最大 64 MB。GitHub 网页上传单个文件最大 25 MB，更大的要用 git 推送。

### 更新与下架

- 更新：替换 `.aplug`，并**加大清单里的 `versionCode`**。已发布的版本不会被覆盖，装过的人才能核对校验值。
- 只改 `info.json` 不用加版本号。
- 下架：发一个删掉整个目录的 Pull Request。应用里不再列出，旧的 Release 由维护者删除。
- 更新和下架只能由 `submitter` 本人提交。换人要先联系维护者。

### 会检查什么

- 一次只改一个插件，不改别的文件；目录里只有一个 `.aplug` 与 `info.json`。
- 包是完好的 zip，没有不安全的路径；`aide-plugin.json` 有 `id`、`name`、`version`，`id` 是包名格式且与目录名相同。
- 清单写的东西都在包里：`classes.dex`、Lua 脚本、模板、课程包、Markdown 文件、图标。
- `io.github.aideplus.`、`io.github.greglee.` 与 `io.github.zeroaicy.` 开头的 id 留给官方插件。

本地检查（Python 3.10 以上，不用装别的）：

```sh
python3 scripts/plugins.py check
```

## 写插件

可以直接在应用里开始：Lua 插件用“插件”页 → 菜单 →“新建插件项目”，Java 插件用“新建项目”→“插件”。也可以照着[示例](examples)改：

| 示例 | 写法 | 演示 |
|---|---|---|
| [`ini-viewer`](examples/ini-viewer) | Lua | 文件预览、编辑器预览、“跳转”里的条目、运行菜单的动作、Markdown 样式、课程 |
| [`markdown-mark`](examples/markdown-mark) | Java | Markdown 语法扩展、课程 |
| [`hugo-site`](examples/hugo-site) | 只写清单 | 项目类型（运行命令、一键安装要用的程序）、新建项目模板 |

```sh
python3 examples/build.py               # 输出 examples/out/*.aplug；Java 示例还要别的参数，见 --help
```

接口见 [docs/plugin-api.md](docs/plugin-api.md)、[docs/file-preview-api.md](docs/file-preview-api.md) 与
[docs/editor-preview-api.md](docs/editor-preview-api.md)，应用里有同样的内容（“插件”页 → 菜单 →“插件开发文档”）。
从示例改出来的插件，发布前要换掉 id。

清单里的 `icon`（svg、png、webp、jpg，正方形）会显示在列表里。最好不超过 16 KB，更大的要装上以后才显示。

## index.json 与 official.json

`https://raw.githubusercontent.com/AndroidIDE-CN/AIDE-Plus-Plugins/main/index.json`
`https://raw.githubusercontent.com/AndroidIDE-CN/AIDE-Plus-Plugins/main/official.json`

`index.json` 是社区插件，由发布流程生成；`official.json` 是官方插件，由 AIDE+ 项目连同 `docs/` 一起写入。都不要手改。
每项是一个插件的最新版本：附件名、下载地址、大小、SHA-256、图标、登记信息与包里的 `aide-plugin.json`。
AIDE+ 只从本仓库的 Release 下载，大小与 SHA-256 对得上才会交给安装确认。

## 举报

发现恶意或侵权的插件，请[提一个 issue](https://github.com/AndroidIDE-CN/AIDE-Plus-Plugins/issues/new/choose)。

## 许可证

脚本、示例与文档用 [MIT](LICENSE)。每个插件用它自己的许可证，见它的 `info.json` 或 Release；官方插件里有 copyleft 代码的，
Release 附有源码。示例图标来自 Simple Icons（CC0-1.0）与 Material Symbols（Apache-2.0）。
