#!/usr/bin/env python3
"""
Downloads フォルダを拡張子ごとに自動仕分けするツール
"""

import shutil
from pathlib import Path
from collections import defaultdict

# 仕分けルール: 拡張子(小文字) → サブフォルダ名
RULES = {
    # 画像
    ".jpg":  "images",
    ".jpeg": "images",
    ".png":  "images",
    ".gif":  "images",
    # 動画
    ".mp4":  "videos",
    ".mov":  "videos",
    # ドキュメント
    ".pdf":  "docs",
    ".doc":  "docs",
    ".docx": "docs",
    ".xls":  "docs",
    ".xlsx": "docs",
    ".ppt":  "docs",
    ".pptx": "docs",
}

DOWNLOADS_DIR = Path("/mnt/c/Users/chiko/Downloads")


def collect_targets(base_dir: Path) -> dict[str, list[Path]]:
    """移動対象ファイルを収集し、{送り先フォルダ名: [Pathリスト]} を返す"""
    plan: dict[str, list[Path]] = defaultdict(list)

    for item in base_dir.iterdir():
        # ファイルのみ対象（サブフォルダはスキップ）
        if not item.is_file():
            continue
        ext = item.suffix.lower()
        dest_name = RULES.get(ext, "others")
        plan[dest_name].append(item)

    return dict(plan)


def print_preview(plan: dict[str, list[Path]]) -> int:
    """移動内訳を表示し、合計件数を返す"""
    total = sum(len(files) for files in plan.values())

    print("=" * 50)
    print(f"  移動対象: 合計 {total} 件")
    print("=" * 50)
    for dest in sorted(plan):
        files = plan[dest]
        print(f"\n  [{dest}]  {len(files)} 件")
        for f in sorted(files, key=lambda p: p.name.lower()):
            print(f"    {f.name}")
    print()
    return total


def move_files(base_dir: Path, plan: dict[str, list[Path]]) -> None:
    """ファイルを実際に移動する"""
    moved = 0
    skipped = 0

    for dest_name, files in plan.items():
        dest_dir = base_dir / dest_name
        dest_dir.mkdir(exist_ok=True)

        for src in files:
            dst = dest_dir / src.name

            # 同名ファイルが既にある場合は連番を付与
            if dst.exists():
                stem = src.stem
                suffix = src.suffix
                counter = 1
                while dst.exists():
                    dst = dest_dir / f"{stem}_{counter}{suffix}"
                    counter += 1
                print(f"  ⚠ 重複 → {src.name} を {dst.name} として保存")

            shutil.move(str(src), str(dst))
            moved += 1

    print(f"\n完了: {moved} 件移動しました。")
    if skipped:
        print(f"スキップ: {skipped} 件")


def main() -> None:
    if not DOWNLOADS_DIR.exists():
        print(f"エラー: フォルダが見つかりません → {DOWNLOADS_DIR}")
        return

    print(f"\n対象フォルダ: {DOWNLOADS_DIR}\n")

    plan = collect_targets(DOWNLOADS_DIR)

    if not plan:
        print("移動対象のファイルはありません。")
        return

    total = print_preview(plan)

    # 確認プロンプト
    try:
        answer = input(f"上記 {total} 件を移動しますか？ [y/N]: ").strip().lower()
    except (KeyboardInterrupt, EOFError):
        print("\nキャンセルしました。")
        return

    if answer in ("y", "yes"):
        move_files(DOWNLOADS_DIR, plan)
    else:
        print("キャンセルしました。ファイルは移動されていません。")


if __name__ == "__main__":
    main()
