<!-- i18n: lang=zh-Hans source=docs/manual/troubleshooting.md reviewed=no srcsha=2885dc8f5f41 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译，欢迎修正。英文原文（源版本 1.124.139）。</em></p>

# 故障排除

更新、诊断工具，以及大家最常遇到的问题。

## 保持工具包最新

每次在项目中启动 `claude` 时，工具包都会将该项目的文件与 `~/.claude/kit-template/` 中的副本进行比较，并更新过期或缺失的内容。被替换文件的旧版本会保存在 `Claude/logs/kit-backup/` 中。你的自己数据不会受到触及：`Claude/docs/`、`Claude/logs/` `CLAUDE.md` 中工具包区块以外的内容，都绝不会被改动。

> **注意** 早于 v1.108.3 的工具包不会自行更新：运行 `/kit-update --fetch` 一次（参见[安装](ch:install)）。

`~/.claude/` 中的副本也会自行更新：每 6 小时最多一次，会话启动时会在后台检查 GitHub，如果存在更新版本，会下载它而不会让会话变慢。项目则会在下一次会话启动时更新。更新会下载发布文件 `kit.zip`；GitHub 会统计这些下载次数，作者因此大致了解有多少机器使用每个版本（不会从你的计算机发送任何信息）。该检查会在 `~/.claude/kit-auto-update.log` 中记录一行。要将其关闭，请创建一个空文件 `~/.claude/kit-auto-update.off`。项目钩子和全局钩子都会启动该检查。第一次，请运行 `/kit-update --fetch`（或 `update-my-profile.cmd`）一次，确保新文件就位。

- `/kit-update` 会立即更新当前项目。
- `/kit-update --fetch` 会先从 GitHub 下载最新发布到 `~/.claude/kit-template/`，然后更新项目。
- 更新后，**打开一个新会话**（规则、代理和钩子在启动时读取）并重新加载控制台页面。
- 更新后的首次启动时，工具包会以数字形式告诉你哪些变化：例如“已更新到 v1.119.0。获得 8 项功能、4 项修复和 1 项其他变更”，统计范围是自你之前使用的版本以来的所有发布，最多突出显示三项。数字来自发布说明（`CHANGELOG.md`）；以 `[feature]`、`[fix]` 或 `[other]` 开头的说明分别计为该类型，其他内容按其措辞排序。

## 诊断工具

`/kit-doctor` 会检查项目的健康状况：版本、钩子、备份，以及项目的**五项需求**，每项都标为关键或推荐，并用通俗语言给出修复方法：说明（项目规则已就位）、状态（任务列表和状态页年龄不超过 14 天）、验证（有事情完成时，进行一次玩测或审计列表）、范围（每个任务都说明我们如何确认其有效）和交接（没有命令留到一半，有交接说明）。它会用几行文字告诉你什么没问题、什么有问题以及该怎么做。`/kit-doctor --fix` 会修复常见问题。

## 检查工具包本身

官方检查是 `python tests/run_all.py`，在工具包仓库根目录运行。它会在各自独立的进程中运行每个测试文件，然后进行隐私、技能和 token 检查，最后以类似 `247/247 steps passed` 的行结束。用这个数字来判断一项更改是否安全。通过的步骤不会留下临时文件，运行正常只保留其摘要；失败后，`_private/test-runs/` 中的日志会说明保留了哪个临时文件夹。

不要用普通的 `pytest tests` 作为整个工具包的检查。几个旧的独立测试文件在导入时会调用 `sys.exit()`，因此 pytest 在收集阶段会停止并出现 `INTERNALERROR`。用 pytest 指定单个测试文件在你处理那个文件时仍然没问题；发布检查始终是 `python tests/run_all.py`。

## 控制台不动了

Windows 有一个设置：动画效果（设置、辅助功能、视觉效果）。当它关闭时，浏览器会告诉页面减少动画，控制台就会停止那些会移动的东西：顶部的光、面板的提升、条状上的光泽。面板的呼吸效果、脉冲点和像素波会保持不变。按标题中的 **Motion** 无论如何都能看到一切。要单独关闭立方体波，请在页面浏览器控制台中运行 `localStorage.setItem("kit-pixel-wave","off")`。

## 恢复点

`/restore-point` 会创建你 Verse 代码和文档的快照，显示自上次以来的变化，或者撤销一项更改。不带参数运行它即可查看改了什么。恢复操作总是会在执行任何操作之前显示将要发生的变化，并且不会删除文件。

## 代理在编辑器中所做的更改

`/editor-changes` 按会话列出代理写入打开编辑器的内容（创建、设置、移动、删除；读取调用会被省略）。`/editor-changes undo-plan` 会打印会撤销最近一次会话的步骤。它永远不会触碰编辑器：创建可以通过删除其创建的内容来撤销，但已更改的值、移动或重命名则不能，因为没有记录旧值。对于这些情况，它会显示“manual”：使用编辑器自己的 Undo，或用于 Verse 代码的恢复点。在真实项目中删除总是等待你的确认。

同时只能有一个会话写入编辑器。如果第二个 Claude 会话尝试写入，其写入会被拒绝，并显示一条命名了第一个会话的消息；读取永远不会被阻塞。锁在 10 分钟无写入后会失效。`python Claude/hooks/editor_lock.py status` 会显示谁持有该锁，`release` 会移除它，而 `UEFN_KIT_LOCK=0` 会为一个会话关闭它。

## 读取被拒绝

如果代理试图读取超过 40 KB 的整个文档（一条长更新日志、一个大手册页面、一个大的 json），工具包会拒绝，并返回标题或键和行号。然后代理会读取其中一部分。这样可以节省 token，且不是错误。要有意读取整个文件，请将 `UEFN_KIT_READ_KB` 设为更大的数字，或将 `UEFN_KIT_READ_GUARD=0` 设为关闭保护。

## 路径保护拒绝了写入

Windows 没有 Claude Code 的沙箱，因此一个钩子（`Claude/hooks/path_guard.py`）会让代理停留在工具包和项目内部。它会拒绝，并以退出码 2 以及一条命名了该路径的消息来拒绝目标不在允许文件夹中的 Write、Edit 或 MultiEdit：本项目以及 `Content` 周围的 UEFN 项目文件夹、工具包仓库、第二个大脑知识库，以及 `~/.claude` 中由工具包管理的文件。它也拒绝 UEFN 项目文件夹内的新文件夹或项目副本，以及 Temp 或 Downloads 中的任何文件。允许的文件夹都存在于一个文件中，`Claude/config/path-roots.json`（只包含 token，没有机器路径）；要再允许一个文件夹，请将它添加到 `.claude/settings.json` 的 `permissions.additionalDirectories` 中。用 `UEFN_KIT_PATH_GUARD=0` 为一个会话关闭它。

**这是 Bash 的最佳努力。** Bash 规则只能看到命令的文本。钩子会检查重定向（`>`、`>>`、`2>`）、`cp`、`mv`、`copy`、`xcopy`、`robocopy`、`tee`、`touch`、`mkdir`、`sed -i`、`curl -o`、`wget -O`、`unzip -d`、`tar -C`、`git clone` 以及 PowerShell 命令 `Copy-Item`、`Move-Item`、`Out-File`、`Set-Content`。它看不到由变量构建的路径、由脚本（`python -c`、`.py` 文件）写入的文件，也看不到程序决定要写入的任何内容；从文本无法推断出目标时会放行。对诚实的错误来说这是可靠的防网，但挡不住刻意绕过。如果钩子出问题，调用照样通过（它不会因失败而阻止工作）。工具包诊断工具会显示一行“Path guard is on”。检查本身所需时间不到 1 ms；调用在钩子中花费的大约 60 ms 大多是 Python 启动时间。

## 门控显示“not assessed”

`Claude/hooks/release_gate.py` 以一行 `NOT ASSESSED` 以及代码 2 结束，原因是它无法检查项目的一部分：包的扫描从未运行、没有审计，或一条玩测行尚未被观察。这既不是失败也不是通过：运行 `/audit`，通过玩游戏填写 `PLAYTEST.md`，然后再次检查。对于没有任何任务衡量的标准，Score 页面也会出现同一词语，`/kit-doctor` 中也一样：对无法运行的检查显示同一词语。

## 构建前检查 Verse

`python Claude/hooks/verse_static.py` 会在没有编辑器的情况下读取 Verse 文件，并报告从文本中可以确定的错误：括号不平衡、制表符和空格混用、`var` 上的 `@editable`、缺少 `<override>` 的 `OnBegin`、同一个类在两个文件中定义，以及缺失的导入（警告）。结果干净并不意味着代码可以编译：只有 `/verse-check`（它需要打开的编辑器）能说明这一点。

## 控制台显示红色状态

页面无法访问其本地服务器。依次是：

1. 通过 `http://127.0.0.1:8765/` 打开控制台，而不是从磁盘作为文件打开。
2. 在已打开项目的终端中手动启动服务器：

```
powershell -ExecutionPolicy Bypass -File Claude\hooks\agent-console-server.ps1
```

或在任何有 Python 3 的系统上：

```
python3 Claude/hooks/agent-console-server.py
```

3. 重新加载页面。如果你更新工具包时服务器正在运行，请重启它：它不会自己察觉文件变化。打开新会话会为你完成这项操作。
## 代理工作时控制台是安静的

在代理实际运行之前，什么都不会显示。如果代理运行了但页面仍然为空，请检查项目的 `.claude/settings.json` 是否仍包含该工具包的钩子，`/kit-doctor` 会为你完成这项检查。在 Claude Code 更新重命名其内部分发工具后，控制台也会以同样的方式变得安静，直到工具包更新更新了这些钩子。

## 我修改引用后，轮次从 0 个参与者开始

通过 MCP 设置了引用（设备与设备、小部件、资源）或引用列表之后，游戏管理器丢失了链接：其设置看起来正常，但没有任何参与者。编辑器不会报告错误。打开该设备并查看引用字段；通过恢复点（`/restore-point`）或手动恢复它们。从现在起，代理在更改之前和之后读取引用，如果不同则停止（技能 `mcp-tool-contracts`）。如果你没有要求进行该更改，请要求代理列出它编写的每一个引用（`/editor-changes`）。

## Claude 丢失 UEFN

UEFN 服务器默认监听 `http://127.0.0.1:8000/mcp`。

**工具包会自行恢复（v1.124.54）。** 当 MCP 调用因服务器不存在而失败时，会话最多等待 8 分钟等待 UEFN 再次响应，然后继续；如果 Claude Code 自己的连接保持关闭，它会通过 `python Claude/hooks/uefn_mcp.py call` 调用工具，每次都建立新连接。由于 MCP 而试图在等待你响应时结束其回合的会话会被重新发送回去工作（`uefn_mcp.py wait`，然后是不需要编辑器的任务）。发生了什么情况记录在 `Claude/logs/mcp-reconnect.log` 中。`python Claude/hooks/uefn_mcp.py status` 会立即告知服务器是否响应。

如果它仍然关闭，请按以下顺序操作：

1. **端口 8000 上是否有任何内容正在监听？** 在 PowerShell 中：`Get-NetTCPConnection -LocalPort 8000 -State Listen`。没有结果表示服务器已关闭。
2. **读取编辑器 Output Log** 中的服务器启动行。端口冲突会在那里显示。
3. **它监听但没有响应？** 运行 `npx @modelcontextprotocol/inspector`，并使用 Streamable HTTP 传输连接到 `http://127.0.0.1:8000/mcp`。如果工具已列出，服务器正常，问题出在 Claude 侧：重新启动会话。
4. **从编辑器控制台手动重新启动服务器**：`ModelContextProtocol.StartServer`，可选带端口，例如 `ModelContextProtocol.StartServer 8000`。

## 有两个名为 settings.json 的文件

它们不同，绝不得手动合并。`~/.claude/settings.json` 是你的：Claude Code 自己的偏好。`<project>/.claude/settings.json` 属于该项目：工具包的钩子和权限。Claude Code 读取两者并将它们合并。完整表格请参阅 [Full installation](ch:install#two-files-called-settings-json)。

## 自动模式仍阻挡工具包自身的脚本
自动模式有一个可选块。它不会被自动添加：如果需要，请运行 `python tools\auto_mode_block.py apply`。它告诉 Claude Code 的安全检查哪些文件夹和脚本属于你的，以及推送和发布在那里保持阻断。它会先显示差异，只有在你输入 GO 时才写入；你的条目不会更改。为了也信任一个测试项目，在运行前将 `DREAM_KIT_LAB` 设置为其 `Content` 目录。随时可以用 `python tools\auto_mode_block.py show` 查看差异，并用 `python tools\auto_mode_block.py remove` 移除该块。该块信任代理助手可以编辑的脚本，因此在输入 GO 之前请先阅读它。`/kit-doctor` 也会指出过于宽泛、过期或允许推送通过的允许规则。

## Fab 产品的知识页面看起来过旧，或者没有 Checklist 标签
你看到的控制台是在最后一次更新之前启动的。运行 `update-my-profile.cmd`，然后再次以 `fab_lab.py console <project> --foreground` 启动控制台：它现在会自行替换同一产品的较旧控制台。在浏览器中按 Ctrl+F5。

## 控制台会自行停止
SessionEnd 钩子（`Claude/hooks/agent-console-shutdown.ps1`）仅当正在结束的会话是最后一个交互式会话时，才会停止控制台服务器和流水线守护程序。无头工作进程（`claude -p`，或由软件包启动的会话）不会停止任何内容；而另一个会话仍打开时，交互式会话也不会停止。要查看它做出了什么决定，请创建一个空文件 `Claude/logs/shutdown-debug.on`，关闭一个会话，然后阅读 `Claude/logs/shutdown.log`：这些行会写出 `worker session: nothing stopped`、`left running: N other sessions`，或说明停止了哪个进程。如果重新启动后流水线处于关闭状态，`Claude/plan/NIGHT-LOG-<date>.md` 里有一行说明没有守护程序存活，并且写入了 `Claude/STOP`：请在 Roadmap 页面上打开流水线开关。

## 控制台页面无法加载，或以错误页面结束
自 v1.124.122 起，控制台会以小块发送每个页面，因为在某些 Windows PC 上，发送到 `127.0.0.1` 的一大块数据被截断，浏览器约等待 20 秒后放弃。它还拒绝在已有服务器的端口上启动第二个服务器，并且页面始终显示 `Claude/KIT-VERSION` 中的版本。更新前启动的服务器仍运行旧代码：请用 `python Claude/hooks/console_restart.py` 重新启动它，然后按 Ctrl+F5。

## “What's new”页面是空的

它显示随工具包发布的最后一次发布的摘要。发布后，运行 `/kit-update --fetch` 并打开一个新会话。只有当其他创作者的教程到达时，关于贡献者的章节才会填充。

## 我的地图显示为“未发布”

页面会说明原因。常见原因包括：项目没有保存岛代码，Epic 还没有其公开数据，或者 Epic 无法访问。请参阅 [Community](ch:community)。

## 社区教程有问题

使用 **What's new 页面上的 Submit an issue**。请参阅 [Community](ch:community)。

## 自动流水线在编辑器工具处停住

无人值守的会话（流水线启动的是 `claude -p`）会停在第一个需要你授权的编辑器调用上，因为没有人能回答。在编辑器只提供一个网关工具的版本中，所有编辑器调用（包括读取）都经过 `mcp__unreal-mcp__call_tool`。

要放行，请在设置文件的 `permissions` 中加入以下内容（把这一行加进已有列表，不要替换整个文件）：

```json
{ "permissions": { "allow": ["mcp__unreal-mcp__call_tool"] } }
```

- 仅一个项目：`<project>/Content/.claude/settings.local.json`
- 你的所有项目：`~/.claude/settings.json`

如果你的 UEFN 为每个工具单独命名（43.00），整个服务器的规则是 `mcp__unreal-mcp`。

也可以不编辑文件，在 Claude Code 中输入 `/permissions`，选择 Allow，添加同样的规则，并选择项目或用户设置。

**风险：**有了这条规则，在关卡中修改或删除内容的调用会不经询问直接执行。套件中会拒绝调用的防护在装有套件的项目中仍然有效。请在可恢复的地图上工作。

**撤销：**删除该行（或在 `/permissions` 中移除该规则），然后开始新会话。

> **Note** 使用交互式 Claude Code 时没有这种阻塞：你在场并回答授权请求。如果不想添加这一行，请以交互方式完成使用编辑器的工作。

## 仍然卡住？

在 [GitHub repo](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose) 上提交问题，或在创作者的 [Discord](https://discord.gg/WXF9UgzvRX) 上提问。告知你的工具包版本（显示在每个控制台页面顶部）以及 `/kit-doctor` 说了什么。
