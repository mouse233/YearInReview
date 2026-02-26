import os
from pathlib import Path

ROOT = Path(__file__).parent

def find_md_dirs(root: Path):
    dirs = []
    for p in sorted(root.iterdir()):
        if p.is_dir():
            has_md = any(f.suffix.lower() == ".md" for f in p.iterdir() if f.is_file())
            if has_md:
                dirs.append(p)
    return dirs

def gather_files(dirpath: Path):
    files = [f for f in dirpath.iterdir() if f.is_file() and f.suffix.lower() == ".md"]
    try:
        files.sort(key=lambda p: p.name)
    except Exception:
        files.sort(key=lambda p: p.stat().st_mtime)
    return files

def merge_dir(dirpath: Path, outpath: Path):
    with outpath.open("w", encoding="utf-8") as out:
        out.write(f"# 合并：{dirpath.name}\n\n")
        files = gather_files(dirpath)
        for f in files:
            try:
                text = f.read_text(encoding="utf-8")
            except Exception:
                text = f.read_text(encoding="utf-8", errors="ignore")
            out.write(text.rstrip() + "\n\n---\n\n")

def main():
    dirs = find_md_dirs(ROOT)
    if not dirs:
        print("未找到包含 .md 的子文件夹。")
        return

    generated = []
    for d in dirs:
        safe_name = d.name
        outfile = ROOT / f"{safe_name}_merged.md"
        merge_dir(d, outfile)
        generated.append(outfile)

    print("已生成以下合并文件：")
    for p in generated:
        print(p)

if __name__ == '__main__':
    main()
