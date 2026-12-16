# Basalt Deck

> 为本地大模型推理引擎 **Basalt 0.8** 打造的现代化启动器 / 管理器：原生桌面 exe + 网页控制台双形态，内置官方看板数据、显存预留防掉速、在线更新与多镜像下载。

![platform](https://img.shields.io/badge/platform-Windows%2010%2F11-0b0f14)
![python](https://img.shields.io/badge/python-3.11%2B-3776ab)
![license](https://img.shields.io/badge/license-MIT-38d39f)
![engine](https://img.shields.io/badge/Basalt-0.8.x-ff7a2f)

---

## 这是什么

**Basalt Deck** 是一个面向 [Basalt](https://github.com/jesdga95/basalt)（0.8.x）的图形化启动器与运行控制台。它把「配置模型 → 内存/显存预检 → 启动服务 → 实时监控 → 对话测试」串成一条顺滑的工作流，不需要记命令行参数，也不需要开发者背景。

提供三种使用方式，**数据完全互通**（共用 `127.0.0.1:8765` 本地后端）：

| 形态 | 启动方式 | 说明 |
| --- | --- | --- |
| **桌面版 exe** | 双击 `BasaltDeck.exe` | 单文件原生 Qt 6 窗口程序，无需安装 Python；进程内自带后端 |
| **桌面版（源码）** | `BasaltDeck-Desktop.cmd` | 用 `desktop/runtime` 里的 PySide6 运行时启动原生窗口 |
| **网页版** | `Start-BasaltDeck.cmd` → 浏览器打开 `http://127.0.0.1:8765/` | 纯标准库后端 + 原生 HTML/CSS/JS 前端，零依赖 |

> 后端只监听本机 `127.0.0.1`，所有配置、日志、密钥都保存在本机 `data/` 目录，不上传任何模型或对话数据。

---

## 核心特性

### 1. 官方看板数据，全部集成
- **实时监控页**：预填充速度（tok/s）、解码速度、实时排队（等待数 / 并发槽位 / 队列深度 / 抢占次数）、会话槽位表、专家分布（显存专家 vs 内存专家 + 576 格路由热力图）、请求详情记录。
- **请求详情**：每条请求的时间、接口、状态、输入/输出 tokens、缓存命中率、预填充速度、首字延迟 TTFT、解码速度、草稿接受数（MTP）、耗时，可点开查看官方 `/api/monitor` 与 `/metrics` 原始记录。
- **总览页**：预填充速度卡与实时排队卡直接放在显眼位置；解码速度在对话时实时刷新，暂停后保留「上次 / 平均」速度。
- **一键跳转官方看板**：总览、监控页、设置页均有「打开官方看板」按钮，直接打开 Basalt 自带的 stats 页面。

### 2. 显存预留 & 内存保底（防掉速）
Basalt 0.8 在部分机器上会出现解码掉速，多因**显存预留不足导致驱动换页**或**专家权重借内存时把系统内存挤爆**。Deck 把这两个参数做成显式设置并写入配置：

| 设置项 | 对应参数 | 默认 | 说明 |
| --- | --- | --- | --- |
| 预留显存 | `--vram-reserve-mib` | **1024 MiB**（下限 1024，不可低于 1 GiB） | 16G 卡建议 1024–2048；预留不足时驱动会把显存换页到内存，速度断崖下跌 |
| 内存保底 | `--ram-reserve-mib` | 2048 MiB（0 = 关闭） | 给系统留出的内存底线，RAM guard 会守住这条线 |

- 预检（`--gpu-plan`）与实际启动参数使用同一份配置，保证预检结果和运行时一致。
- 保存设置后重启服务生效；建议配合「内存预检」确认新的显存/内存方案。

### 3. 内存预检与模型管理
- 基于 Basalt 0.8 `--gpu-plan` 的真实规划：显存/内存每一 GB 的去向（权重、KV、专家、运行时、空闲）一目了然。
- **按模型真实能力生成配置**：直接读取 `.basalt` 文件头与 `meta` 段，自动识别架构、是否有视觉投影器（`vision/mmproj`）、是否有 n-gram 表（`--ple-io`）、支持的 `--kv` 与 drafter，只给模型传它支持的参数——例如纯文本的 Gemma-4-12B 不会传 `--vision`，Gemma 4 全系不会传 `--ple-io`，不会出现 `did not start: unknown argument` 或 `no vision projector`。
- 模型库扫描 `.basalt` 模型包，支持多模型配置、别名、KV 量化、上下文长度、视觉、MTP 草稿加速等。
- 单卡 / 多卡驻留策略、局域网监听 + API Key 保护。

### 4. 在线更新（启动器自身 + Basalt 引擎）
- **更新启动器**：从 [GitHub Releases](https://github.com/wxz52155/Basalt-Deck/releases) 下载最新 `BasaltDeck.exe`，自动替换旧版本，重启即生效。
- **更新 Basalt 引擎**：从 [jesdga95/basalt](https://github.com/jesdga95/basalt) Releases 检查并下载新版本到 `data/updates/`。
- **多 GitHub 镜像回退**：`自动` 模式优先直连，失败时按顺序回退 `gh-proxy.com`、`ghfast.top`、`moeyy.xyz`、`hub.gitmirror.com`，也可手动固定某个镜像。
- 设置页「在线更新与镜像」卡片可一键检查更新、切换镜像、打开 Releases 页面。

### 5. 对话测试与日志
- 内置对话页，流式输出、思考过程折叠、实时/上次/平均解码速度。
- 服务日志实时滚动，自动过滤 ANSI 颜色。

### 6. 打开就能选模型，点哪个就部署哪个
- **不再默认加载第一个模型**：Deck 会记住「要部署的模型」（`draft.start_model`），生成配置时把它排在 `models[0]`，Basalt 启动时直接加载它，不需要先加载别的模型再切换。
- **总览页**：未启动时 Hero 显示「将部署：<模型>」按钮，点开即可在弹窗里挑模型；「模型队列」里每个已配置模型都有「启动此模型」按钮，点哪个就直接部署哪个。服务运行中同一个入口变成「切换模型」，选一个即调用 `/v1/load` 热切换。
- **模型与预设页**：点某个模型上的「设为当前」，它就是下次启动时直接部署的模型；网页版对应卡片上有「默认部署」标记。
- **自动跳过失效条目**：启动时若草稿里有文件已不存在的模型，会自动跳过并在提示里列出，不会因为一个删掉的旧条目卡住整个启动（选中的模型文件不存在时仍会明确报错）。
- 网页版、桌面版、exe 同步支持；重启服务时默认仍部署刚才那个模型。
- **升级自动接管旧后端**：新版启动器检测到端口上还挂着旧版本后端时会先让它退出再接管（避免旧后端不认 `start_model`，出现「选了模型又切回第一个」）；桌面版托盘菜单与下拉菜单样式跟随暗色 / 亮色主题。

---

## 快速开始

### 方式 A：直接下载 exe（推荐）
1. 打开 [Releases](https://github.com/wxz52155/Basalt-Deck/releases) 下载最新的 `BasaltDeck.exe`；
2. 放到任意目录双击运行（例如 `D:\Basalt\Basalt-Deck\BasaltDeck.exe`）；
3. 首次启动会自动检测 `D:\Basalt` 等常见位置的 Basalt 安装与模型目录，也可以在「设置」里手动指定。

> 首次运行会在 exe 同目录创建 `data/` 存放配置、日志与缓存。

### 方式 B：源码运行（网页版 / 桌面版）
需要 Windows + Python 3.11+（推荐用 Basalt 自带的 `D:\Basalt\.venv`）。

```bat
:: 网页版（零第三方依赖，仅标准库）
Start-BasaltDeck.cmd
:: 浏览器打开 http://127.0.0.1:8765/

:: 桌面版（Qt 6 原生窗口）
Setup-Desktop-Runtime.cmd      :: 首次：创建 desktop\runtime 并安装 PySide6
BasaltDeck-Desktop.cmd         :: 之后直接启动
```

### 方式 C：自己打包 exe
```bat
build_exe.cmd
:: 或者： python build_exe.py
:: 输出： dist\BasaltDeck.exe
```

打包脚本会自动寻找装有 PySide6 + PyInstaller 的 Python（优先 `desktop/runtime`，其次当前解释器）。依赖安装：

```bat
pip install pyinstaller "pyside6-essentials==6.8.*"
:: 或本地运行时：
uv pip install --python desktop\runtime\Scripts\python.exe pyinstaller
```

---

## 自动构建与 Releases

仓库内置 GitHub Actions 工作流 [`.github/workflows/build.yml`](.github/workflows/build.yml)：

- **推送 `v*` 标签**（如 `git tag v2.1.0 && git push origin v2.1.0`）：自动在 `windows-latest` 上安装依赖 → 打包 `BasaltDeck.exe` → 生成 `BasaltDeck-<tag>-windows-x64.zip` → **自动创建 Release 并生成更新日志**，同时上传 exe 与 zip 资产。
- **手动触发（workflow_dispatch）**：在 Actions 页面点「Run workflow」，可选填版本号（如 `v2.1.1`）直接创建 Release；不填则只产出构建产物 Artifact。
- 启动器「检查更新」正是读取本仓库的 Releases，所以打一个 tag 就等于发布了一个可被在线更新的新版本。

---

## 目录结构

```
Basalt-Deck/
├─ BasaltDeck.exe            打包产物（Release 资产，不进仓库）
├─ launcher.py               exe 入口：进程内启动后端 + 打开 Qt 窗口
├─ server.py                 本地 HTTP 后端（标准库，127.0.0.1:8765）
├─ core.py                   核心逻辑：配置/预检/启动/监控/更新/镜像
├─ web/                      网页版前端（原生 HTML/CSS/JS）
├─ desktop/                  Qt 6 原生桌面版
│  ├─ deck_app.py            主窗口
│  ├─ page_*.py              各页面（总览/模型/预检/对话/监控/日志/设置）
│  ├─ ui_kit.py / theme.py / icons.py / api.py
│  └─ assets/
├─ build_exe.py / .cmd       一键 PyInstaller 打包脚本
├─ Start-BasaltDeck.cmd      网页版启动脚本
├─ BasaltDeck-Desktop.cmd    桌面版（源码）启动脚本
├─ Setup-Desktop-Runtime.cmd 创建桌面版运行时
└─ data/                     运行时数据（配置/日志/缓存，已 .gitignore）
```

---

## 在线更新与镜像说明

设置页「在线更新与镜像」：

| 镜像 | 地址前缀 | 说明 |
| --- | --- | --- |
| GitHub 直连 | （无） | 默认首选 |
| gh-proxy.com | `https://gh-proxy.com/` | 国内常用加速 |
| ghfast.top | `https://ghfast.top/` | 备用加速 |
| moeyy.xyz | `https://github.moeyy.xyz/` | 备用加速 |
| gitmirror | `https://hub.gitmirror.com/` | 备用加速 |

- 「自动」= 直连优先，失败自动依次尝试其余镜像；也可以手动固定某一个。
- 版本查询走 `https://api.github.com/repos/<owner>/<repo>/releases/latest`；下载资产按镜像前缀回退。
- 更新启动器时会自动替换 exe 同目录下的 `BasaltDeck.exe`（旧文件保留为 `BasaltDeck.exe.old`），重启即生效。

---

## 常见问题

**Q：提示「配置检查未通过」或启动失败？**
先确认「设置 → 引擎与版本」里检测到的 Basalt 安装目录正确（包含 `bin\basalt.exe`），并查看「服务日志」中的具体报错。

**Q：解码速度忽高忽低 / 掉速？**
到「设置」把预留显存调到 `1024`–`2048` MiB、内存保底保持 `2048` MiB，保存后重启服务；再用「内存预检」确认显存与内存余量。

**Q：GitHub 打不开，在线更新失败？**
在设置页把下载镜像切换为 `gh-proxy.com` 或其它镜像后重新检查更新。

**Q：桌面版和网页版能同时用吗？**
可以。它们共用同一个本地后端；后启动的实例会自动复用已运行的后端。

**Q：exe 报缺少 DLL / 无法启动？**
请使用 Windows 10/11 x64，并确保系统已安装 [Visual C++ 2015–2022 运行库](https://aka.ms/vs/17/release/vc_redist.x64.exe)。

---

## 致谢与许可

- 推理引擎：[Basalt](https://github.com/jesdga95/basalt)（本工具与 Basalt 官方无关，仅为第三方启动器）
- 桌面 UI：Qt 6 / PySide6（LGPL）
- 本项目基于 [MIT License](LICENSE) 开源，欢迎 Issue / PR。
