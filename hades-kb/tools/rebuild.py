#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
一键重建：源码 → 知识库 → 索引 → 检索库 → 术语表

用法（在任意目录）：
    python hades-kb/tools/rebuild.py            # 增量（跳过已存在的 raw）
    python hades-kb/tools/rebuild.py --full     # 清空重建

各步骤职责：
  1. build_kb.py      从 Steam 安装目录按白名单复制"逻辑层"文件到 raw/
  2. build_index.py   把 SJSON 拆成条目表 entries.jsonl，抽出 Lua 符号 symbols.jsonl
  3. build_sqlite.py  建 FTS5 检索库（拉丁词元 + 中文 2-gram 预分词）
  4. build_terms.py   中英双语文本自动对齐 → term_map.auto.json
  5. merge_terms.py   合并核心词表 → term_map.json
"""
import subprocess, sys, shutil, argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
KB = HERE.parent
IDX = KB / "index"


def run(name, script):
    print(f"\n=== {name} ===")
    r = subprocess.run([sys.executable, str(HERE / script)], cwd=str(KB))
    if r.returncode != 0:
        print(f"[FAIL] {script} 返回 {r.returncode}")
        sys.exit(r.returncode)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true", help="清空 raw/ 与 index/ 后重建")
    a = ap.parse_args()

    if a.full:
        for d in (KB / "raw" / "hades1", KB / "raw" / "hades2"):
            if d.exists():
                shutil.rmtree(d)
                print(f"[clean] {d}")
        for f in IDX.glob("*"):
            if f.is_file():
                f.unlink()
                print(f"[clean] {f}")

    run("1/5 采集源码", "build_kb.py")
    run("2/5 结构化索引", "build_index.py")
    run("3/5 全文检索库", "build_sqlite.py")
    run("4/5 术语自动对齐", "build_terms.py")
    run("5/5 合并术语表", "merge_terms.py")
    print("\n[OK] 重建完成。试试：python hades-kb/kb.py stats")


if __name__ == "__main__":
    main()
