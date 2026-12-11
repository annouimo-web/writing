#!/usr/bin/env python3
"""只读检查 Git 暂存区，不修改文件。"""
import json
import subprocess
import sys
from pathlib import PurePosixPath

try:
    from metadata import validate_articles, visible_markdown
except ModuleNotFoundError as exc:
    if exc.name != "yaml":
        raise
    print("[publish-check] 缺少 PyYAML，请按 .publishing/README.md 安装依赖。", file=sys.stderr)
    sys.exit(1)


def git(*args):
    return subprocess.check_output(["git", *args])


def main():
    entries, read_errors = [], []
    for item in git("ls-files", "--stage", "-z").split(b"\0"):
        if not item:
            continue
        info, raw_path = item.split(b"\t", 1)
        mode, sha, stage = info.decode("ascii").split()
        path = raw_path.decode("utf-8")
        if not visible_markdown(path):
            continue
        if stage != "0" or mode == "120000":
            read_errors.append(f"{path}: 不支持未解决冲突或符号链接")
            continue
        try:
            entries.append((path, git("cat-file", "blob", sha).decode("utf-8-sig")))
        except (subprocess.CalledProcessError, UnicodeError) as exc:
            read_errors.append(f"{path}: 无法读取暂存区 ({exc})")
    published, errors = validate_articles(entries)
    errors = read_errors + errors
    if not errors:
        print(f"[publish-check] 检查通过（{len(published)} 篇已发表文章）")
        return 0
    print(f"[publish-check] 提交已阻止，共 {len(errors)} 个问题：", file=sys.stderr)
    for error in errors:
        print("  " + error, file=sys.stderr)
    missing = [e.rsplit(":1: 缺少 slug", 1)[0] for e in errors if e.endswith(":1: 缺少 slug")]
    if missing:
        print("\n请为以下文章生成简短英文 slug：小写英文、数字和连字符，最多六段。", file=sys.stderr)
        print(json.dumps({str(i): PurePosixPath(path).stem for i, path in enumerate(missing, 1)}, ensure_ascii=False, indent=2), file=sys.stderr)
    print("\n修正后重新暂存并提交。", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
