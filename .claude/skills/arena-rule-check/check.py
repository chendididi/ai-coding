#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""编码规范机检 —— 从企业级编码军规提炼的确定性检查器。

设计参考：reportagent 的 RegulationRegistry 三种检查类型
  - forbid       : 命中 pattern 即违规
  - require_when : 命中 when 但未命中 pattern 即违规（整篇级）
  - require_each : 逐语句级 —— 每条命中 when 的语句都必须满足 pattern

零依赖，只用标准库。用法：
    python check.py <项目根目录> [--strict]

退出码：0 通过，1 触发失败条件，2 无有效扫描范围
"""
import argparse
import json
import os
import re
import sys

# ── 规则定义（对应 skills/regulations/*.json 的 schema）──────────────
RULES = [
    {
        "rule_id": "RULE_NO_HARDCODE",
        "category": "安全",
        "severity": "ERROR",
        "title": "禁止硬编码密码/IP/密钥",
        "type": "forbid",
        "pattern": r"(?i)(['\"]\d{1,3}(\.\d{1,3}){3}['\"]"
                   r"|\b(password|passwd|pwd|secret|secret_key|access_key|api_key)\b\s*[=:]\s*"
                   r"['\"](?!\$|\{)[^'\"]{3,}['\"])",
        "message": "疑似硬编码敏感信息，请改用配置注入",
    },
    {
        "rule_id": "RULE_SQL_INJECTION",
        "category": "安全",
        "severity": "ERROR",
        "title": "SQL 禁止字符串拼接",
        "type": "forbid",
        "pattern": r"(?i)(execute\s*\(\s*f['\"]|execute\s*\(\s*['\"][^'\"]*['\"]\s*%\s*"
                   r"|execute\s*\(\s*['\"][^'\"]*['\"]\s*\+)",
        "message": "SQL 使用字符串拼接，请改用参数化查询",
    },
    {
        "rule_id": "RULE_BARE_EXCEPT",
        "category": "健壮",
        "severity": "ERROR",
        "title": "禁止裸 except",
        "type": "forbid",
        "pattern": r"except\s*:",
        "message": "裸 except 会吞掉所有异常（含 KeyboardInterrupt），请指定异常类型",
    },
    {
        "rule_id": "RULE_UPDATE_WHERE",
        "category": "安全",
        "severity": "ERROR",
        "title": "UPDATE/DELETE 必须有 WHERE",
        "type": "forbid",
        "pattern": r"(?is)\b(UPDATE\s+\w+\s+SET\b(?:(?!\bWHERE\b).)*$|DELETE\s+FROM\s+\w+\s*(?![^;]*\bWHERE\b)[^;]*)",
        "message": "UPDATE/DELETE 缺少 WHERE 条件，会全表影响",
        "extensions": [".py", ".sql"],
    },
    {
        "rule_id": "RULE_DROP_IF_EXISTS",
        "category": "健壮",
        "severity": "ERROR",
        "title": "DROP 必须带 IF EXISTS",
        "type": "forbid",
        "pattern": r"(?is)\bDROP\s+(?:TABLE|VIEW|SEQUENCE|INDEX|FUNCTION)\s+(?!IF\s+EXISTS\b)",
        "message": "DROP 未带 IF EXISTS，脚本不可重复执行",
        "extensions": [".py", ".sql"],
    },
    {
        "rule_id": "RULE_NO_SELECT_STAR",
        "category": "规范",
        "severity": "WARN",
        "title": "禁止 SELECT *",
        "type": "forbid",
        "pattern": r"(?i)SELECT\s+\*\s+FROM",
        "message": "SELECT * 会带来无用列传输，建议显式列出字段",
        "extensions": [".py", ".sql"],
    },
    {
        "rule_id": "RULE_TODO_LEFT",
        "category": "交付",
        "severity": "WARN",
        "title": "提交前清理 TODO/FIXME",
        "type": "forbid",
        "pattern": r"(?i)\b(TODO|FIXME|XXX)\b",
        "message": "遗留 TODO/FIXME，提交前应清理或转为正式说明",
    },
    {
        "rule_id": "RULE_PRINT_DEBUG",
        "category": "规范",
        "severity": "WARN",
        "title": "使用 logging 而非 print",
        "type": "forbid",
        "pattern": r"^\s*print\s*\(",
        "message": "调试用 print，生产代码建议改用 logging",
        "extensions": [".py"],
    },
    {
        "rule_id": "RULE_NAMING_FILE",
        "category": "命名",
        "severity": "WARN",
        "title": "文件名小写+下划线",
        "type": "filename",
        "pattern": r"^[a-z0-9_]+\.py$",
        "message": "Python 文件名应为小写+下划线（如 user_service.py）",
        "extensions": [".py"],
    },
    {
        "rule_id": "RULE_DOCSTRING",
        "category": "可维护",
        "severity": "WARN",
        "title": "公开函数需 docstring",
        "type": "function_docstring",
        "pattern": r"^\s*def\s+([a-z][a-z0-9_]*)\s*\(",
        "message": "公开函数缺少 docstring",
        "extensions": [".py"],
    },
    {
        "rule_id": "RULE_VERSION_HEADER",
        "category": "版本",
        "severity": "INFO",
        "title": "脚本头部维护版本记录",
        "type": "header",
        "pattern": r"(?i)(版本|version|@version|变更记录)",
        "message": "建议在文件头部维护版本变更记录",
        "extensions": [".py", ".sql", ".sh"],
    },
]

SKIP_DIRS = {
    ".git", ".venv", "venv", "__pycache__", "node_modules", ".idea",
    ".vscode", "dist", "build", ".mypy_cache", ".pytest_cache", ".gitnexus",
    "site-packages", ".claude",
}

MAX_FILE_BYTES = 2 * 1024 * 1024   # 大小防线：超过 2MB 跳读


def iter_files(root):
    """遍历源码文件，跳过依赖/缓存目录。"""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            ext = os.path.splitext(fn)[1].lower()
            if ext not in (".py", ".sql", ".sh", ".js", ".ts", ".html"):
                continue
            path = os.path.join(dirpath, fn)
            try:
                if os.path.getsize(path) > MAX_FILE_BYTES:
                    continue
            except OSError:
                continue
            yield path, ext


def read_text(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def strip_comments(text, ext):
    """剥掉注释再检查，避免把注释里的示例误判为违规。"""
    if ext in (".py",):
        text = re.sub(r'(?m)^\s*#.*$', '', text)
        text = re.sub(r'"""[\s\S]*?"""', '""', text)
        text = re.sub(r"'''[\s\S]*?'''", "''", text)
    elif ext in (".sql",):
        text = re.sub(r'(?m)--.*$', '', text)
        text = re.sub(r'/\*[\s\S]*?\*/', '', text)
    elif ext in (".js", ".ts"):
        text = re.sub(r'(?m)//.*$', '', text)
        text = re.sub(r'/\*[\s\S]*?\*/', '', text)
    return text


def strip_only_comments(text, ext):
    """只剥注释、保留字符串字面量。

    硬编码检查必须看到字面量内容（那正是要判的对象），所以不能用
    strip_comments（它会连字符串一起抹掉）。
    """
    if ext == ".py":
        text = re.sub(r'(?m)^\s*#.*$', '', text)
        text = re.sub(r'[^"\'\n]#.*$', '', text, flags=re.M)
    elif ext == ".sql":
        text = re.sub(r'(?m)--.*$', '', text)
        text = re.sub(r'/\*[\s\S]*?\*/', '', text)
    elif ext in (".js", ".ts"):
        text = re.sub(r'(?m)^\s*//.*$', '', text)
        text = re.sub(r'/\*[\s\S]*?\*/', '', text)
    return text


def check_file(path, ext, root):
    """对单个文件跑全部适用规则，返回 finding 列表。"""
    raw = read_text(path)
    if not raw:
        return []
    findings = []
    rel = os.path.relpath(path, root)
    cleaned = strip_comments(raw, ext)
    fname = os.path.basename(path)

    for rule in RULES:
        exts = rule.get("extensions")
        if exts and ext not in exts:
            continue

        # 文件名规则：只判名字
        if rule["type"] == "filename":
            if not re.match(rule["pattern"], fname):
                findings.append((rel, 1, rule))
            continue

        # 头部规则：只看前 15 行
        if rule["type"] == "header":
            if not re.search(rule["pattern"], "\n".join(raw.splitlines()[:15])):
                findings.append((rel, 1, rule))
            continue

        # forbid：命中即违规
        # RULE_NO_HARDCODE / RULE_SQL_INJECTION 必须看原始文本 —— 它们要判的就是
        # 字符串字面量本身，而 strip_comments 会把字面量内容一并抹掉。
        # 改用「只剥注释、保留字符串」的视图。
        if rule["type"] == "forbid":
            view = strip_only_comments(raw, ext) if rule["rule_id"] in (
                "RULE_NO_HARDCODE", "RULE_SQL_INJECTION") else cleaned
            for m in re.finditer(rule["pattern"], view, re.M):
                findings.append((rel, line_of(view, m.start()), rule))
            continue

        # function_docstring：def 下一行必须紧跟 docstring
        # 必须用 raw 而非 cleaned —— strip_comments 会把 """docstring""" 抹成 ""，
        # 导致有 docstring 的函数被误判为缺失。
        if rule["type"] == "function_docstring":
            lines = raw.splitlines()
            for i, ln in enumerate(lines):
                m = re.match(rule["pattern"], ln)
                if not m:
                    continue
                if m.group(1).startswith("_"):
                    continue
                nxt = ""
                for j in range(i + 1, min(i + 4, len(lines))):
                    if lines[j].strip():
                        nxt = lines[j].strip()
                        break
                if not (nxt.startswith('"""') or nxt.startswith("'''")):
                    findings.append((rel, i + 1, rule))
    return findings


def _init_encoding():
    """Windows 控制台默认 GBK，强制 UTF-8 输出避免中文乱码。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main():
    _init_encoding()
    ap = argparse.ArgumentParser(description="编码规范机检")
    ap.add_argument("root", nargs="?", default=".", help="项目根目录")
    ap.add_argument("--strict", action="store_true", help="WARN 也视为失败")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        print(f"错误：目录不存在 {root}")
        return 2

    all_findings, nfiles = [], 0
    for path, ext in iter_files(root):
        nfiles += 1
        all_findings.extend(check_file(path, ext, root))

    if not nfiles:
        if args.json:
            print("[]")
        print("未覆盖：没有可扫描的源码文件，请检查目录、扩展名及排除项。", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps([{
            "file": f, "line": ln, "rule_id": r["rule_id"],
            "severity": r["severity"], "category": r["category"],
            "title": r["title"], "message": r["message"],
        } for f, ln, r in all_findings], ensure_ascii=False, indent=2))
    else:
        order = {"ERROR": 0, "WARN": 1, "INFO": 2}
        for f, ln, r in sorted(all_findings, key=lambda x: (order[x[2]["severity"]], x[0], x[1])):
            print(f"[{r['severity']:<5}] {f}:{ln}  {r['rule_id']:<22} {r['message']}")
        nerr = sum(1 for _, _, r in all_findings if r["severity"] == "ERROR")
        nwarn = sum(1 for _, _, r in all_findings if r["severity"] == "WARN")
        ninfo = sum(1 for _, _, r in all_findings if r["severity"] == "INFO")
        print(f"\n共检查 {nfiles} 个文件：{nerr} 个错误，{nwarn} 个警告，{ninfo} 个提示")

    nerr = sum(1 for _, _, r in all_findings if r["severity"] == "ERROR")
    nwarn = sum(1 for _, _, r in all_findings if r["severity"] == "WARN")
    if nerr:
        return 1
    if args.strict and nwarn:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())