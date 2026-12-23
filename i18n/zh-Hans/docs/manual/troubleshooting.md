<!-- i18n: lang=zh-Hans source=docs/manual/troubleshooting.md reviewed=no srcsha=321e9070612e -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md)
<!-- /langs -->

<p><em>机器翻译：欢迎指正。英文原文（源版本 1.124.135）：<a href="../../../../docs/manual/troubleshooting.md">docs/manual/troubleshooting.md</a>。</em></p>

# 故障排除

更新、医生工具，以及人们最常遇到的问题。

## 保持套件为最新

每次您在某个项目中启动 `claude` 时，套件都会将该项目的文件与 `~/.claude/kit-template/` 中的副本进行比较，并更新过时或缺失的内容。被替换文件的旧版本会保存在 `Claude/logs/kit-backup/` 中。您自己的数据从不会被触及：`Claude/docs/`、`Claude/logs/`，以及套件代码块之外的您的 `CLAUDE.md`。

> **注意** v1.108.3 之前的套件不会自行更新：请运行一次 `/kit-update --fetch`（参见[安装](ch:install)）。

`~/.claude/` 中的副本也会自行更新：会话开始时，最多每 6 小时一次，它会在后台检查 GitHub，如果存在更新的版本，就会下载它，而不会拖慢会话。之后，项目会在其下一次会话开始时更新。更新会下载发布文件 `kit.zip`；GitHub 会统计这些下载次数，作者借此大致了解有多少台机器在使用每个版本（您的电脑不会发送任何内容）。该检查会在 `~/.claude/kit-auto-update.log` 中写入一行日志。要关闭它，请创建一个空文件 `~/.claude/kit-auto-update.off`。项目钩子和全局钩子都会启动该检查。第一次时，请运行一次 `/kit-update --fetch`（或 `update-my-profile.cmd`），以确保新文件到位。

- `/kit-update` 立即更新当前项目。
- `/kit-update --fetch` 先从 GitHub 将最新发布版本下载到 `~/.claude/kit-template/`，然后更新项目。
- 更新之后，**打开一个新会话**（规则、代理和钩子是在会话开始时读取的），并重新加载控制台页面。
- 更新之后的第一次启动时，套件会用数字告诉您发生了什么变化，例如“Updated to v1.119.0. Got 8 features, 4 fixes and 1 other change”，统计范围是从您之前版本到现在的每个发布，并列出最多三项重点。这些数字来自发布说明（`CHANGELOG.md`）；以 `[feature]`、`[fix]` 或 `[other]` 开头的说明会被计入相应类别，其他的则根据其措辞进行归类。

## 医生工具

`/kit-doctor` 检查项目的健康状况：版本、钩子、备份，以及项目的**五项需求**，每一项都标记为关键或建议，并用平实的语言说明补救方法：指令（项目规则已就位）、状态（任务列表和状态页面不超过 14 天）、验证（某项任务完成后，有试玩或审计清单）、范围（每项任务都说明我们如何知道它有效）以及交接（没有半途而废的命令，有交接说明）。它会用几行告诉您哪些正常、哪些有问题以及应该怎么做。`/kit-doctor --fix` 会修复常见问题。

## 检查套件本身

官方检查是 `python tests/run_all.py`，从套件仓库根目录运行。它会在各自的进程中运行每个测试文件，然后运行隐私、技能和令牌检查，并以类似 `247/247 steps passed` 的一行结束。用这个数字来判断某项更改是否安全。通过的步骤不会留下临时文件，全绿的运行只保留其摘要；失败之后，`_private/test-runs/` 中的日志会说明保留了哪个临时文件夹。

不要把普通的 `pytest tests` 当作整个套件的检查。有几个较旧的独立测试文件在导入时会调用 `sys.exit()`，因此 pytest 会在收集阶段以 `INTERNALERROR` 停止。在您处理某个测试文件时，用 pytest 只运行该文件仍然没有问题；发布检查始终是 `python tests/run_all.py`。

## 控制台不移动

Windows 有一个设置：动画效果（设置、辅助功能、视觉效果）。当它关闭时，您的浏览器会告诉页面减少动效，控制台就会停止那些移动的内容：顶部的光线、面板的上浮、条形上的光泽。面板的呼吸、跳动的圆点和像素波会保留。按下页眉中的 **Motion** 即可无论如何都看到全部动效。要单独关闭方块波，请在该页面的浏览器控制台中运行 `localStorage.setItem("kit-pixel-wave","off")`。

## 还原点

`/restore-point` 会为您的 Verse 代码和文档制作快照，显示自那以后发生了什么变化，或撤销某项更改。不带参数运行它即可查看发生了什么变化。还原在做任何事之前总会先显示将会发生什么变化，并且从不删除文件。

## 代理在编辑器中做了什么更改

`/editor-changes` 按会话列出代理写入已打开编辑器的内容（创建、设置、移动、删除；读取调用不列出）。`/editor-changes undo-plan` 会打印撤销最新会话所需的步骤。它从不触碰编辑器：创建的内容可以通过删除它所创建的东西来撤销，但被更改的值、移动或重命名则无法撤销，因为旧值未被记录。对于这些，它会说“manual”：请使用编辑器自己的撤销功能，或为 Verse 代码使用还原点。在真实项目中删除内容，总是需要您的同意。

同一时间只有一个会话可以写入编辑器。如果第二个 Claude 会话尝试写入，其写入会被拒绝，并附带一条消息，说明是哪个第一会话；读取从不会被阻止。如果超过十分钟没有写入，该锁就会过期。`python Claude/hooks/editor_lock.py status` 显示谁持有它，`release` 会移除它，而 `UEFN_KIT_LOCK=0` 会为某个会话关闭它。

## 读取被拒绝

如果代理试图完整读取超过 40 KB 的文档（一份很长的更新日志、一页很大的手册、一个大型 json），套件会拒绝，并以标题或键以及行号作答。代理随后只读取其中的一部分。这是为了节省令牌，并不是错误。如果您有意要完整读取某个文件，请将 `UEFN_KIT_READ_KB` 设置为一个更大的数字，或设置 `UEFN_KIT_READ_GUARD=0` 来关闭该防护。

## 写入被路径防护拒绝

Windows 上的 Claude Code 没有沙箱，因此一个钩子（`Claude/hooks/path_guard.py`）会让代理待在套件和项目之内。对于目标位于允许文件夹之外的 Write、Edit 或 MultiEdit，它会以退出码 2 拒绝，并附带一条写明路径的消息：允许的文件夹包括本项目、`Content` 周围的 UEFN 项目文件夹、套件仓库、第二大脑库，以及 `~/.claude` 中由套件管理的文件。它还会拒绝在 UEFN 项目文件夹内新建文件夹或复制项目，以及任何位于 Temp 或 Downloads 中的文件。允许的文件夹保存在一个文件中，`Claude/config/path-roots.json`（使用令牌，不含机器路径）；要允许再增加一个文件夹，请将其添加到 `.claude/settings.json` 的 `permissions.additionalDirectories` 中。若要在某个会话中关闭它，请使用 `UEFN_KIT_PATH_GUARD=0`。

**对 Bash 而言这只是尽力而为。** Bash 规则只能看到命令的文本。该钩子会检查重定向（`>`、`>>`、`2>`）、`cp`、`mv`、`copy`、`xcopy`、`robocopy`、`tee`、`touch`、`mkdir`、`sed -i`、`curl -o`、`wget -O`、`unzip -d`、`tar -C`、`git clone`，以及 PowerShell 命令 `Copy-Item`、`Move-Item`、`Out-File`、`Set-Content`。它无法看到由变量构造的路径、由脚本写入的文件（`python -c`、一个 `.py` 文件），或程序自行决定写入的任何内容；而对于无法从文本中确定目标的情况，它会放行。它是防范无心之失的强大防线，而不是防范蓄意行为的壁垒。如果钩子出错，该调用会被放行（它从不会因为自身失败而阻止工作）。套件医生工具会显示一行“Path guard is on”。这项检查本身耗时不到 1 毫秒；每次调用在钩子中耗费的约 60 毫秒，大部分是 Python 启动所花的时间。

## 发布关卡显示“not assessed”

`Claude/hooks/release_gate.py` 在它无法查看项目的某一部分时，会以一行 `NOT ASSESSED` 结束，并返回代码 2：例如项目包的扫描从未运行，没有审计，或者某个试玩行尚未被观察。这既不是失败，也不是通过：请运行 `/audit`，通过实际游玩填写 `PLAYTEST.md`，然后再次检查。同一个词也会出现在“评分”页面上，用于没有任何任务对其进行衡量的标准；也会出现在 `/kit-doctor` 中，用于无法运行的检查。

## 在构建前检查 Verse

`python Claude/hooks/verse_static.py` 会在不使用编辑器的情况下读取 Verse 文件，并报告那些从文本中即可确定的错误：不平衡的括号、混用的制表符和空格、用在 `var` 上的 `@editable`、没有 `<override>` 的 `OnBegin`、在两个文件中定义的同一个类，以及缺失的导入（仅为警告）。检查结果干净并不意味着代码可以编译：只有 `/verse-check`（需要已打开的编辑器）才能说明这一点。

## 控制台显示红色状态

该页面无法连接到其本地服务器。依次尝试：

1. 通过 `http://127.0.0.1:8765/` 打开控制台，而不是作为磁盘上的文件打开。
2. 在项目中打开的终端里手动启动服务器：

```
powershell -ExecutionPolicy Bypass -File Claude\hooks\agent-console-server.ps1
```

或者，在任何安装了 Python 3 的系统上：

```
python3 Claude/hooks/agent-console-server.py
```

3. 重新加载页面。如果您在服务器运行时刚刚更新了套件，请重启它：它不会自行注意到文件变化。打开新会话会替您完成这一步。

## 代理工作时控制台很安静

在代理真正运行之前，什么都不会显示。如果代理在运行而页面仍是空的，请检查项目的 `.claude/settings.json` 是否仍包含套件的钩子，`/kit-doctor` 会替您完成这项检查。在 Claude Code 更新重命名了其内部分发工具之后，控制台也会以同样的方式安静下来，直到套件更新更新了这些钩子。

## 更改引用之后，回合以 0 名参与者开始

某个引用（设备到设备、控件、资产）或一组引用是通过 MCP 设置的，而游戏管理器丢失了这个连接：它的设置看起来正常，但没有人参与。编辑器不会报告任何错误。请打开该设备并查看其引用字段；手动或从还原点（`/restore`）恢复它们。从现在起，代理在更改引用之前和之后都会读取它，如果有差异就停止（技能 `mcp-tool-contracts`）。如果您没有要求进行这项更改，请让代理列出它写入的每一个引用（`/editor-changes`）。

## Claude 失去与 UEFN 的连接

UEFN 服务器默认监听 `http://127.0.0.1:8000/mcp`。

**套件会自行恢复连接（v1.124.54）。** 当某个 MCP 调用因服务器不见而失败时，会话最多等待 8 分钟，等待 UEFN 再次响应，然后继续；如果 Claude Code 自身的连接保持关闭，它会通过 `python Claude/hooks/uefn_mcp.py call` 调用工具，每次都建立新的连接。如果某个会话因 MCP 而试图结束其回合并等待您，它会被送回继续工作（`uefn_mcp.py wait`，然后处理那些不需要编辑器的任务）。发生的情况记录在 `Claude/logs/mcp-reconnect.log` 中。`python Claude/hooks/uefn_mcp.py status` 会立即告诉您服务器是否在响应。

如果它持续无法连接，请按以下顺序检查：

1. **8000 端口上是否有程序在监听？** 在 PowerShell 中运行：`Get-NetTCPConnection -LocalPort 8000 -State Listen`。没有结果表示服务器已关闭。
2. **阅读编辑器的 Output Log**，查看服务器启动时的日志行。端口冲突会在那里显示。
3. **它在监听，但不响应？** 运行 `npx @modelcontextprotocol/inspector`，并使用 Streamable HTTP 传输连接到 `http://127.0.0.1:8000/mcp`。如果能列出工具，说明服务器正常，问题出在 Claude 一侧：重启会话。
4. **从编辑器控制台手动重启服务器**：`ModelContextProtocol.StartServer`，可选择指定端口，例如 `ModelContextProtocol.StartServer 8000`。

## 有两个名为 settings.json 的文件

它们是不同的文件，绝不能手动合并。`~/.claude/settings.json` 是您自己的：Claude Code 自身的偏好设置。`<project>/.claude/settings.json` 属于该项目：套件的钩子和权限。Claude Code 会同时读取两者并将它们合并。完整的对照表见[完整安装](ch:install#two-files-called-settings-json)。

## 自动模式持续阻止套件自己的脚本

`update-my-profile.cmd` 提供了一个针对自动模式的可选屏蔽规则。它会告诉 Claude Code 的安全检查哪些文件夹和脚本属于您，并且推送与发布在那里仍被阻止。它会先显示差异，只有在您输入 GO 时才会写入；您自己的条目不会被更改。要同时信任一个测试项目，请在运行它之前把 `DREAM_KIT_LAB` 设置为该项目的 `Content` 文件夹。您可以随时用 `python tools\auto_mode_block.py show` 查看差异，并用 `python tools\auto_mode_block.py remove` 移除该屏蔽规则。该屏蔽规则信任的是辅助代理可以编辑的脚本，因此在输入 GO 之前请先阅读它。`/kit-doctor` 还会指出那些过于宽泛、已过时或允许推送通过的允许规则。

## Fab 产品的“知识”页面看起来很旧，或者没有 Checklist 标签

您看到的控制台是在上次更新之前启动的。请运行 `update-my-profile.cmd`，然后使用 `fab_lab.py console <project> --foreground` 重新启动控制台：它现在会自动替换同一产品的旧控制台。在浏览器中按 Ctrl+F5。

## 控制台自行停止

SessionEnd 钩子（`Claude/hooks/agent-console-shutdown.ps1`）只在结束的会话是最后一个交互式会话时，才会停止控制台服务器和流水线守护进程。无界面的工作者（`claude -p`，或由任务包启动的会话）不会停止任何东西，只要还有另一个交互式会话处于打开状态，交互式会话也不会停止任何东西。要查看它做出了什么决定，请创建一个空文件 `Claude/logs/shutdown-debug.on`，关闭一个会话，然后阅读 `Claude/logs/shutdown.log`：其中的行会显示 `worker session: nothing stopped`、`left running: N other sessions`，或者被停止的进程。如果重启后流水线处于关闭状态，`Claude/plan/NIGHT-LOG-<date>.md` 中会有一行说明没有守护进程在运行，并且写入了 `Claude/STOP`：请在控制台上按下 Start。

## 控制台页面无法加载，或以错误页面结束

自 v1.124.122 起，控制台会把每个页面分成小块发送，因为在某些 Windows 电脑上，发送到 `127.0.0.1` 的一个大块会被截断，浏览器会在约 20 秒后放弃。它还会拒绝在已有服务器占用的端口上启动第二个服务器，并且页面始终显示 `Claude/KIT-VERSION` 中的版本。在更新之前启动的服务器仍在运行旧代码：请用 `python Claude/hooks/console_restart.py` 重启它，然后按 Ctrl+F5。

## “最新动态”页面为空

它显示随套件附带的最近一次发布的摘要。发布之后，请运行 `/kit-update --fetch` 并打开新会话。有关贡献者的部分只有在收到其他创作者的经验时才会填充。

## 我的地图显示为“未发布”

页面会说明原因。常见原因包括：项目中没有保存岛屿代码，Epic 尚未为其提供公开数据，或无法联系到 Epic。参见[社区](ch:community)。

## 社区经验有问题

请使用“最新动态”页面上的 **Submit an issue**。参见[社区](ch:community)。

## 仍然卡住？

请在 [GitHub 仓库](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose)上提交 Issue，或在创作者的 [Discord](https://discord.gg/WXF9UgzvRX) 上提问。请告诉我们您的套件版本（显示在每个控制台页面的顶部）以及 `/kit-doctor` 的输出结果。
