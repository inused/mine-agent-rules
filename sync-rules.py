"""把 commands/mine-comment/references/ 下的纯内容语言注释示例，同步生成到 rules/ 各宿主目录

本脚本为可选工具：平时你也可以分别手工维护 rules/ 和 commands/mine-comment/references/；
如果希望单源维护、避免三份示例内容漂移，修改 commands/mine-comment/references/*.md 后
运行本脚本，即可自动刷新 rules/claude/ 与 rules/antigravity/（统一使用 LF 换行）。
"""

from pathlib import Path

BASE_DIR: Path = Path(__file__).resolve().parent
"""规则仓库根目录"""

SOURCE_DIR: Path = BASE_DIR / "commands" / "mine-comment" / "references"
"""纯内容语言注释示例源目录（由 mine-comment 技能直接携带，不带宿主专属 frontmatter）"""

LANG_CONFIGS: dict[str, dict] = {
    "python.md": {
        "target_name": "mine-comment-python.md",
        "claude_paths": ["**/*.py", "**/*.pyi"],
        "antigravity_glob": "**/*.py, **/*.pyi",
        "description": "Python 文档注释与全量行内注释示例规范",
    },
    "java.md": {
        "target_name": "mine-comment-java.md",
        "claude_paths": ["**/*.java"],
        "antigravity_glob": "**/*.java",
        "description": "Java JavaDoc 注释规范与完整示例",
    },
    "ts.md": {
        "target_name": "mine-comment-ts.md",
        "claude_paths": ["**/*.ts", "**/*.tsx", "**/*.js", "**/*.jsx", "**/*.mjs", "**/*.cjs"],
        "antigravity_glob": "**/*.ts, **/*.tsx, **/*.js, **/*.jsx, **/*.mjs, **/*.cjs",
        "description": "TypeScript 与 JavaScript JSDoc 注释规范与完整示例",
    },
    "go.md": {
        "target_name": "mine-comment-go.md",
        "claude_paths": ["**/*.go"],
        "antigravity_glob": "**/*.go",
        "description": "Go Doc 注释与团队标签规范完整示例",
    },
}
"""各语言源文件到宿主按后缀规则文件的映射配置，key 为 references/ 下的文件名，value 含以下键：
- target_name (str): 生成到 rules/ 下的文件名，统一采用单数 mine-comment- 前缀
- claude_paths (list[str]): Claude Code rules 的 paths glob 列表
- antigravity_glob (str): Antigravity rules 的逗号分隔 globs 字符串（不用大括号展开语法）
- description (str): 写入 Antigravity frontmatter 的简短说明
"""


def build_claude_rule(body: str, paths: list[str]) -> str:
    """为规则正文拼接 Claude Code 按路径自动挂载的 YAML frontmatter

    Args:
        body (str): 纯内容 Markdown 规则正文
        paths (list[str]): 触发自动注入的文件路径 glob 列表

    Returns:
        str: 含 Claude Code frontmatter 的完整 Markdown 文本
    """
    paths_yaml = "\n".join(f'  - "{p}"' for p in paths)
    return f"---\npaths:\n{paths_yaml}\n---\n\n{body.lstrip()}"


def build_antigravity_rule(body: str, glob_pattern: str, description: str) -> str:
    """为规则正文拼接 Antigravity 按 glob 自动挂载的 YAML frontmatter

    Args:
        body (str): 纯内容 Markdown 规则正文
        glob_pattern (str): Antigravity 逗号分隔的 globs 匹配字符串
        description (str): 规则用途说明

    Returns:
        str: 含 Antigravity frontmatter 的完整 Markdown 文本
    """
    return (
        f"---\n"
        f"trigger: glob\n"
        f'globs: "{glob_pattern}"\n'
        f"description: {description}\n"
        f"---\n\n"
        f"{body.lstrip()}"
    )


def write_lf_text(path: Path, text: str) -> None:
    """以 UTF-8 和 LF 换行符写入文本文件，避免在 Windows 运行时产出 CRLF 破坏 WSL2 解析

    Args:
        path (Path): 目标文件路径
        text (str): 要写入的文本内容
    """
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if not normalized.endswith("\n"):
        normalized += "\n"
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(normalized)


def sync_all() -> None:
    """读取 commands/mine-comment/references/ 全部源文件，重新生成 rules/claude 与 rules/antigravity"""
    claude_dir = BASE_DIR / "rules" / "claude"
    ag_dir = BASE_DIR / "rules" / "antigravity"
    claude_dir.mkdir(parents=True, exist_ok=True)
    ag_dir.mkdir(parents=True, exist_ok=True)

    for src_name, cfg in LANG_CONFIGS.items():
        src_path = SOURCE_DIR / src_name
        body = src_path.read_text(encoding="utf-8")
        target = cfg["target_name"]

        write_lf_text(claude_dir / target, build_claude_rule(body, cfg["claude_paths"]))
        write_lf_text(
            ag_dir / target,
            build_antigravity_rule(body, cfg["antigravity_glob"], cfg["description"]),
        )
        print(f"已同步: references/{src_name} -> {target}")


if __name__ == "__main__":
    sync_all()
