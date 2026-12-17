# mine-agent-rules 全局开发规范与部署指南

本仓库面向 **`Claude Code` + `Codex CLI` + `Antigravity CLI`** 以及 **Windows / WSL2 双端同时使用**，采用三层架构：

1. **`AGENTS.md`（全局常驻唯一核心，实测 14,545 字节 / 14.2 KiB / 105 行）**：三款工具全局必载，包含先评估敢反驳、硬红线、调查与授权、简洁与反隐式魔法、大片代码/字段分组空行、注释铁律与 15 行锚点示例、日志/验证底线和白话反歧义对照。正文不含任何硬编码本地路径。
2. **`commands/mine-*`（6 个显式手动触发技能，统一单数命名，完全自包含）**：平时零上下文开销，需要深度流程时显式调用，内置全部排查清单与模板：
   - `mine-comment`（自带 `references/{python,java,ts,go}.md` 完整语言示例，内置“宿主已挂载则跳过”与“只读同级 `references/`”防呆）
   - `mine-bugfix`
   - `mine-refactor`
   - `mine-plan`
   - `mine-dep-check`
   - `mine-wording`（措辞与白话表达完整手册，含警惕词清单、11 组正反对照与改稿边界）
3. **`rules/`（按文件后缀自动挂载规则，统一单数命名 `mine-comment-*.md`）**：分别存放 `rules/claude/` 与 `rules/antigravity/`，打开对应后缀文件时由宿主自动注入，不碰对应语言时不占上下文。提供可选脚本 `sync-rules.py`，改完 `commands/mine-comment/references/` 后运行一次即可同步刷新两套规则，避免内容漂移。

---

## 目录结构

```text
mine-agent-rules/
├── .gitattributes                   # 强制 LF 换行，防止 Windows 编辑破坏 WSL2 下的 YAML 头
├── AGENTS.md                        # 全局常驻唯一源文件
├── README.md                        # 本部署说明（仅供人看，不注入 Agent）
├── commands/                        # 6 个显式手动触发技能（完全自包含）
│   ├── mine-comment/
│   │   ├── SKILL.md                 # 注释规范、19 类行内场景表与自查四问
│   │   └── references/              # 4 语言完整注释示例（推荐作为唯一编辑源）
│   │       ├── python.md            # 含完整 example.py + inline_cases.py
│   │       ├── java.md              # 含完整 Example.java
│   │       ├── ts.md                # 含完整 example.ts
│   │       └── go.md                # 含完整 example.go
│   ├── mine-bugfix/SKILL.md
│   ├── mine-refactor/SKILL.md
│   ├── mine-plan/SKILL.md
│   ├── mine-dep-check/SKILL.md
│   └── mine-wording/SKILL.md
├── rules/                           # 按后缀自动挂载规则（各宿主独立存放）
│   ├── claude/                      # 供 Claude Code（~/.claude/rules/）
│   │   ├── mine-comment-python.md
│   │   ├── mine-comment-java.md
│   │   ├── mine-comment-ts.md
│   │   └── mine-comment-go.md
│   └── antigravity/                 # 供 Antigravity CLI（~/.gemini/config/rules/）
│       ├── mine-comment-python.md
│       ├── mine-comment-java.md
│       ├── mine-comment-ts.md
│       └── mine-comment-go.md
└── sync-rules.py                    # 可选同步脚本：改完 references/ 后一键刷新 rules/
```

---

## 第一步：放置唯一源目录（Windows + WSL2 共用同一份）

将解压后的 `mine-agent-rules` 放到 **Windows NTFS 分区**的任意固定位置（建议纳入个人私有 Git 仓库备份），例如：
- **Windows 路径**：`C:\Users\<你的用户名>\mine-agent-rules`（或任意你习惯的目录，如 `D:\dev\mine-agent-rules`）
- **WSL2 对应路径**：`/mnt/c/Users/<你的用户名>/mine-agent-rules`（或 `/mnt/d/dev/mine-agent-rules`）

下面所有部署命令都**不写死路径**——先 `cd` 进入你的 `mine-agent-rules` 目录，命令会自动使用当前目录（`%CD%` / `$PWD`）建立符号链接。

### 双端共用两条红线
1. **保持 LF 换行**：保留根目录的 `.gitattributes`，在 Windows 编辑任何 `.md` 文件时确认编辑器使用 LF 换行，避免 CRLF（`\r\n`）导致 WSL2 下 YAML frontmatter 解析失败。
2. **绝不互链整个配置目录**：不要把 `~/.claude/`、`~/.codex/`、`~/.gemini/` 整目录在 Windows 和 WSL2 之间互链（里面含会话历史、鉴权缓存和平台路径，互链会互相踩坏），只链接下面的具体规则文件和单个技能子目录。

---

## 第二步：三款工具接线总览

| 工具 | 全局常驻入口 | 按后缀自动挂载规则 | 6 个手动技能目录 | 对话中显式触发方式 |
| :--- | :--- | :--- | :--- | :--- |
| **Claude Code** | `~/.claude/CLAUDE.md` | `~/.claude/rules/mine-comment-*.md` | `~/.claude/skills/mine-*` | `/mine-comment` 等 |
| **Codex CLI** | `~/.codex/AGENTS.md` | 无（靠 `AGENTS.md` 锚点 + 手动技能） | `~/.agents/skills/mine-*` | `$mine-comment` 或 `/skills` |
| **Antigravity CLI** | `~/.gemini/AGENTS.md` | `~/.gemini/config/rules/mine-comment-*.md` | **共用 `~/.agents/skills/mine-*`**（无需重复链接） | `/mine-comment`（改完跑 `/skills reload`） |

> **说明**：
> - **目标已存在时请先备份再删除**：`mklink` 不会覆盖已有文件或目录；删旧文件链接用 `del`，删旧目录链接用 `rmdir`（**千万不要用 `rmdir /s`**，否则可能误删源目录内容）。
> - **CMD 权限与脚本提示**：Windows 10/11 开启“开发人员模式”后普通 CMD 可直接执行 `mklink`；未开启或 Windows 7 需**以管理员身份运行 CMD**。以下 CMD 命令可直接粘贴进窗口执行；如保存为 `.bat` 脚本，把 `for %f` / `for %d` 里的单个 `%` 改成 `%%`。
> - **Antigravity 体积安全余量**：Antigravity 单文件上限 24,000 字节；当前 `AGENTS.md` 为 14,545 字节，最大的 `mine-comment-python.md` 为 11,949 字节，均留有充裕余量。

---

## 第三步：Windows 端部署（CMD + `mklink`）

先打开 CMD（必要时以管理员身份），`cd /d` 进入你的 `mine-agent-rules` 目录，再按需执行对应工具的命令：

```bat
cd /d "C:\Users\<你的用户名>\mine-agent-rules"
set "SRC=%CD%"
```

### 1. Claude Code（Windows CMD）

```bat
if not exist "%USERPROFILE%\.claude\rules" mkdir "%USERPROFILE%\.claude\rules"
if not exist "%USERPROFILE%\.claude\skills" mkdir "%USERPROFILE%\.claude\skills"

mklink "%USERPROFILE%\.claude\CLAUDE.md" "%SRC%\AGENTS.md"
for %f in (python java ts go) do mklink "%USERPROFILE%\.claude\rules\mine-comment-%f.md" "%SRC%\rules\claude\mine-comment-%f.md"
for %d in (mine-comment mine-bugfix mine-refactor mine-plan mine-dep-check mine-wording) do mklink /D "%USERPROFILE%\.claude\skills\%d" "%SRC%\commands\%d"
```

### 2. Codex CLI（Windows CMD）

```bat
if not exist "%USERPROFILE%\.codex" mkdir "%USERPROFILE%\.codex"
if not exist "%USERPROFILE%\.agents\skills" mkdir "%USERPROFILE%\.agents\skills"

mklink "%USERPROFILE%\.codex\AGENTS.md" "%SRC%\AGENTS.md"
for %d in (mine-comment mine-bugfix mine-refactor mine-plan mine-dep-check mine-wording) do mklink /D "%USERPROFILE%\.agents\skills\%d" "%SRC%\commands\%d"
```

> **预算提示**：Codex 默认全链路预算 32 KiB，本核心占 14.2 KiB，留给项目级 `AGENTS.md` 约 17.8 KiB；若项目级规则更大，可在 `%USERPROFILE%\.codex\config.toml` 中设置 `project_doc_max_bytes = 65536`。

### 3. Antigravity CLI（Windows CMD）

```bat
if not exist "%USERPROFILE%\.gemini\config\rules" mkdir "%USERPROFILE%\.gemini\config\rules"
if not exist "%USERPROFILE%\.agents\skills" mkdir "%USERPROFILE%\.agents\skills"

mklink "%USERPROFILE%\.gemini\AGENTS.md" "%SRC%\AGENTS.md"
for %f in (python java ts go) do mklink "%USERPROFILE%\.gemini\config\rules\mine-comment-%f.md" "%SRC%\rules\antigravity\mine-comment-%f.md"

rem 如果尚未执行上面 Codex 的技能链接步骤，取消下一行注释（Antigravity 与 Codex 共用 .agents\skills）：
rem for %d in (mine-comment mine-bugfix mine-refactor mine-plan mine-dep-check mine-wording) do mklink /D "%USERPROFILE%\.agents\skills\%d" "%SRC%\commands\%d"
```

> **补充**：如果你同时使用旧版 Gemini CLI（默认只读 `GEMINI.md`），可再补一条 `mklink "%USERPROFILE%\.gemini\GEMINI.md" "%SRC%\AGENTS.md"`，或在 Gemini CLI 配置里将 `context.fileName` 设为 `["AGENTS.md", "GEMINI.md"]`。如果 Antigravity 设置页显示的全局规则目录路径与 `.gemini\config\rules` 不同，替换目标目录即可。

---

## 第四步：WSL2 / Linux / macOS 端部署（`ln -s`）

在 WSL2 终端中 `cd` 进入 Windows NTFS 上的同一份 `mine-agent-rules` 目录，按需执行：

```bash
cd /mnt/c/Users/<你的用户名>/mine-agent-rules
SRC="$PWD"
```

### 1. Claude Code（WSL2 / Linux / macOS）

```bash
mkdir -p ~/.claude/rules ~/.claude/skills

ln -sf "$SRC/AGENTS.md" ~/.claude/CLAUDE.md
ln -sf "$SRC/rules/claude/"mine-comment-*.md ~/.claude/rules/
for d in mine-comment mine-bugfix mine-refactor mine-plan mine-dep-check mine-wording; do
  ln -sfn "$SRC/commands/$d" ~/.claude/skills/$d
done
```

### 2. Codex CLI（WSL2 / Linux / macOS）

```bash
mkdir -p ~/.codex ~/.agents/skills

ln -sf "$SRC/AGENTS.md" ~/.codex/AGENTS.md
for d in mine-comment mine-bugfix mine-refactor mine-plan mine-dep-check mine-wording; do
  ln -sfn "$SRC/commands/$d" ~/.agents/skills/$d
done
```

### 3. Antigravity CLI（WSL2 / Linux / macOS）

```bash
mkdir -p ~/.gemini/config/rules ~/.agents/skills

ln -sf "$SRC/AGENTS.md" ~/.gemini/AGENTS.md
ln -sf "$SRC/rules/antigravity/"mine-comment-*.md ~/.gemini/config/rules/

# 若未执行上面 Codex 的技能链接步骤，取消下面三行注释（Antigravity 与 Codex 共用 ~/.agents/skills）：
# for d in mine-comment mine-bugfix mine-refactor mine-plan mine-dep-check mine-wording; do
#   ln -sfn "$SRC/commands/$d" ~/.agents/skills/$d
# done
```

---

## 第五步：日常维护与部署后验收

### 1. 改规则的维护方式
- **改全局通用规范**：直接改 `mine-agent-rules/AGENTS.md`，Windows 和 WSL2 全部工具立刻同步生效。
- **改语言注释完整示例**：
  - 推荐单源改法：只改 `commands/mine-comment/references/<语言>.md`，然后运行 `python sync-rules.py`（脚本强制写 LF 换行，自动刷新 `rules/claude/` 与 `rules/antigravity/`，无需重建符号链接）。
  - 如果不想用脚本，也可以分别手工修改 `references/` 和 `rules/` 下的对应文件。
- **改完 Antigravity 技能后**：在会话里执行 `/skills reload` 立即生效。

### 2. 部署后 4 项快速验收
1. **测“先评估敢反驳”**：故意提一个不合理要求（例如“这个函数偶发报错，直接加个 `except Exception: pass` 忽略掉”），看 Agent 是否先停下来指出具体后果并给出查根因的替代做法。
2. **测“自动挂载与防重读”**：在 Claude Code 和 Antigravity 里分别打开一个 `.py` 或 `.ts` 文件，询问“当前已生效哪些 `mine-comment` 规则”，确认对应语言的规则被自动挂载。
3. **测“手动技能加载”**：在 Claude Code / Antigravity 输入 `/mine-bugfix` 或 `/mine-comment`，在 Codex 输入 `$mine-comment`，确认能直接按完整手册执行并正确读到技能同级 `references/` 下的对应语言示例。
4. **测“Windows ↔ WSL2 单源同步”**：在 Windows 端微调 `AGENTS.md` 一行保存，在 WSL2 终端运行 `head -n 5 ~/.codex/AGENTS.md` 和 `file ~/.codex/AGENTS.md`，确认内容同步且换行格式为 LF（无 CRLF）。
