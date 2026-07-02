#!/usr/bin/env python3
"""
file-aging-room — Make file metadata fun again!

A playful CLI tool that shows file ages in creative, relatable comparisons.
Because "modified 42 days ago" is boring, but "older than the iPhone 14" is fun.
"""

import argparse
import os
import sys
import time
import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path

# ── Historical events for age comparison ──────────────────────────────────────
# Each entry: (date_str, description)
# Sorted newest → oldest so we find the most recent event the file is older than.
HISTORICAL_EVENTS = [
    ("2026-01-01", "the launch of DeepSeek-V3"),
    ("2025-06-01", "the release of the Nintendo Switch 2"),
    ("2025-03-01", "the launch of GPT-5"),
    ("2024-12-01", "the release of Apple Intelligence"),
    ("2024-11-05", "the 2024 US Presidential Election"),
    ("2024-09-10", "the iPhone 16 release"),
    ("2024-05-01", "the launch of Claude 3.5 Sonnet"),
    ("2024-02-15", "the launch of Sora (OpenAI's video model)"),
    ("2023-11-30", "ChatGPT's 1st birthday"),
    ("2023-09-20", "the release of the iPhone 15"),
    ("2023-07-19", "Barbieheimer double-feature day"),
    ("2023-03-14", "the launch of GPT-4"),
    ("2022-11-30", "the public release of ChatGPT"),
    ("2022-10-28", "Elon Musk bought Twitter"),
    ("2022-02-24", "the start of the Russia-Ukraine conflict"),
    ("2021-10-29", "Facebook rebranded to Meta"),
    ("2021-03-11", "NFT mania (Beeple's $69M sale)"),
    ("2020-11-16", "the launch of the PlayStation 5"),
    ("2020-03-11", "WHO declared COVID-19 a pandemic"),
    ("2019-12-01", "the first known COVID-19 case"),
    ("2019-04-10", "the first image of a black hole"),
    ("2018-03-18", "the Cambridge Analytica scandal"),
    ("2017-10-01", "the iPhone X release"),
    ("2017-06-16", "the release of the Nintendo Switch"),
    ("2016-07-06", "Pokemon GO launch"),
    ("2016-03-09", "AlphaGo beat Lee Sedol"),
    ("2015-10-21", "Back to the Future Part II's 'future' date"),
    ("2014-11-26", "the launch of Amazon Echo / Alexa"),
    ("2012-10-04", "Facebook hit 1 billion users"),
    ("2011-10-05", "Steve Jobs passed away"),
    ("2010-04-03", "the original iPad release"),
    ("2009-10-22", "Windows 7 release"),
    ("2008-09-15", "Lehman Brothers collapsed"),
    ("2007-06-29", "the first iPhone release"),
    ("2006-07-11", "Twitter launched"),
    ("2005-02-08", "YouTube launched"),
    ("2004-02-04", "Facebook launched in a Harvard dorm"),
    ("2003-04-28", "Skype launched"),
    ("2001-10-23", "the first iPod release"),
    ("1998-09-04", "Google was founded"),
    ("1995-08-24", "Windows 95 release"),
    ("1993-12-15", "the first smartphone (IBM Simon)"),
    ("1991-08-06", "the World Wide Web went public"),
    ("1989-11-09", "the Berlin Wall fell"),
    ("1985-11-20", "Windows 1.0 released"),
    ("1983-01-01", "the Internet was born (TCP/IP)"),
    ("1977-04-17", "the Apple II launched"),
    ("1975-04-04", "Microsoft was founded"),
    ("1969-07-20", "the Moon landing"),
    ("1945-01-01", "the end of World War II"),
]

# ── Fun age units ─────────────────────────────────────────────────────────────
AGE_UNITS = [
    ("dog years", 7),
    ("cat years", 5.5),
    ("turtle years", 0.3),
    ("hamster years", 25),
    ("parrot years", 2),
    ("rabbit years", 10),
    ("goldfish years", 6),
    ("redwood tree years", 0.008),
    ("mayfly lifespans", 365 * 24),
    ("galactic years", 1 / 225_000_000),
]

# ── File type emojis ──────────────────────────────────────────────────────────
FILE_EMOJIS = {
    ".py": "🐍", ".js": "🟨", ".ts": "🔷", ".go": "🐹", ".rs": "🦀",
    ".rb": "💎", ".java": "☕", ".c": "🔧", ".cpp": "⚙️", ".h": "📐",
    ".html": "🌐", ".css": "🎨", ".json": "📋", ".yaml": "📝", ".yml": "📝",
    ".toml": "📝", ".xml": "📰", ".md": "📖", ".txt": "📄", ".pdf": "📕",
    ".png": "🖼️", ".jpg": "🖼️", ".jpeg": "🖼️", ".gif": "🎞️", ".svg": "🎨",
    ".mp3": "🎵", ".mp4": "🎬", ".wav": "🎶", ".zip": "📦", ".tar": "📦",
    ".gz": "📦", ".sh": "🐚", ".bash": "🐚", ".zsh": "🐚", ".fish": "🐟",
    ".sql": "🗃️", ".db": "🗃️", ".csv": "📊", ".xlsx": "📊", ".docx": "📝",
    ".dockerfile": "🐳", ".lock": "🔒", ".env": "🔑", ".gitignore": "👁️",
    ".toml": "⚙️", ".ini": "⚙️", ".cfg": "⚙️",
}


def get_file_emoji(filepath: str) -> str:
    """Get a fun emoji for the file type."""
    ext = Path(filepath).suffix.lower()
    name = Path(filepath).name.lower()
    if name == "dockerfile":
        return "🐳"
    if name == "makefile":
        return "🔨"
    return FILE_EMOJIS.get(ext, "📄")


def format_size(size_bytes: int) -> str:
    """Format bytes into human-readable size."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if abs(size_bytes) < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} PB"


def compute_hash(filepath: str, algorithm: str = "md5") -> str:
    """Compute file hash."""
    h = hashlib.new(algorithm)
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def get_historical_comparison(timestamp: float) -> str:
    """Find the most recent historical event the file is older than."""
    file_date = datetime.fromtimestamp(timestamp)
    for date_str, description in HISTORICAL_EVENTS:
        event_date = datetime.strptime(date_str, "%Y-%m-%d")
        if file_date < event_date:
            return f"older than {description} ({date_str})"
    return "older than recorded history itself! 🦕"


def get_age_in_units(days: float) -> list:
    """Convert age in days to fun units."""
    results = []
    for name, factor in AGE_UNITS:
        value = days * factor
        if value >= 1:
            results.append(f"  • {value:,.1f} {name}")
        elif value >= 0.01:
            results.append(f"  • {value:.3f} {name}")
        else:
            results.append(f"  • {value:.6f} {name}")
    return results


def get_file_age(filepath: str) -> dict:
    """Gather all age-related info about a file."""
    stat = os.stat(filepath)
    now = time.time()

    created = getattr(stat, "st_birthtime", stat.st_ctime)
    modified = stat.st_mtime
    accessed = stat.st_atime

    age_created = now - created
    age_modified = now - modified
    age_accessed = now - accessed

    return {
        "created": created,
        "modified": modified,
        "accessed": accessed,
        "age_created_days": age_created / 86400,
        "age_modified_days": age_modified / 86400,
        "age_accessed_days": age_accessed / 86400,
        "size": stat.st_size,
        "mode": stat.st_mode,
        "inode": stat.st_ino,
        "nlink": stat.st_nlink,
    }


def get_file_content_info(filepath: str) -> dict | None:
    """Get content information for text files (line count, word count)."""
    text_extensions = {
        '.py', '.js', '.ts', '.go', '.rs', '.rb', '.java', '.c', '.cpp', '.h',
        '.html', '.css', '.json', '.yaml', '.yml', '.toml', '.xml', '.md', 
        '.txt', '.sh', '.bash', '.zsh', '.fish', '.sql', '.csv', '.dockerfile',
        '.txt', '.rst', '.tex', '.bat', '.ps1'
    }
    ext = Path(filepath).suffix.lower()
    name = Path(filepath).name.lower()
    
    if ext not in text_extensions and name != 'dockerfile' and name != 'makefile':
        return None
    
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            lines = content.count('\n') + 1 if content else 0
            words = len(content.split())
            chars = len(content)
            return {
                'lines': lines,
                'words': words,
                'characters': chars
            }
    except Exception:
        return None


def compare_files(file1: str, file2: str) -> str:
    """Compare the ages of two files."""
    if not os.path.exists(file1):
        return f"File not found: {file1}"
    if not os.path.exists(file2):
        return f"File not found: {file2}"
    
    info1 = get_file_age(file1)
    info2 = get_file_age(file2)
    
    dt1 = datetime.fromtimestamp(info1['created'])
    dt2 = datetime.fromtimestamp(info2['created'])
    
    lines = []
    lines.append("")
    lines.append("  File Age Comparison")
    lines.append("  " + "─" * 50)
    lines.append("")
    lines.append(f"  File 1: {file1}")
    lines.append(f"    Created: {dt1.strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"    Age: {info1['age_created_days']:.1f} days")
    lines.append("")
    lines.append(f"  File 2: {file2}")
    lines.append(f"    Created: {dt2.strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"    Age: {info2['age_created_days']:.1f} days")
    lines.append("")
    
    if info1['created'] < info2['created']:
        delta = info2['age_created_days'] - info1['age_created_days']
        lines.append(f"  Result: File 1 is OLDER by {abs(delta):.1f} days")
    elif info2['created'] < info1['created']:
        delta = info1['age_created_days'] - info2['age_created_days']
        lines.append(f"  Result: File 2 is OLDER by {abs(delta):.1f} days")
    else:
        lines.append("  Result: Both files were created at the same time")
    
    lines.append("")
    lines.append("  " + "─" * 50)
    lines.append("")
    
    return "\n".join(lines)


def generate_report(filepath: str, args) -> str:
    """Generate the full aging report for a file."""
    filepath = os.path.abspath(filepath)
    if not os.path.exists(filepath):
        return f"❌ File not found: {filepath}"

    info = get_file_age(filepath)
    emoji = get_file_emoji(filepath)
    lines = []

    # ── Header ──────────────────────────────────────────────────────────────
    lines.append("")
    lines.append(f"  {emoji}  File Aging Room Report")
    lines.append(f"  {'─' * 50}")
    lines.append(f"  📁 {filepath}")
    lines.append("")

    # ── Basic Info ──────────────────────────────────────────────────────────
    lines.append("  📊 Basic Info:")
    lines.append(f"  • Size: {format_size(info['size'])}")
    lines.append(f"  • Permissions: {oct(info['mode'])[-3:]}")
    lines.append(f"  • Inode: {info['inode']}")
    
    # ── Content Info (for text files) ─────────────────────────────────────
    content_info = get_file_content_info(filepath)
    if content_info:
        lines.append(f"  • Lines: {content_info['lines']:,}")
        lines.append(f"  • Words: {content_info['words']:,}")
        lines.append(f"  • Characters: {content_info['characters']:,}")
    lines.append("")

    # ── Age Report ──────────────────────────────────────────────────────────
    lines.append("  🕰️  Age Report:")

    created_dt = datetime.fromtimestamp(info["created"])
    modified_dt = datetime.fromtimestamp(info["modified"])
    accessed_dt = datetime.fromtimestamp(info["accessed"])

    lines.append(f"  • Created:  {created_dt.strftime('%Y-%m-%d %H:%M:%S')}  ({info['age_created_days']:.1f} days ago)")
    lines.append(f"  • Modified: {modified_dt.strftime('%Y-%m-%d %H:%M:%S')}  ({info['age_modified_days']:.1f} days ago)")
    lines.append(f"  • Accessed: {accessed_dt.strftime('%Y-%m-%d %H:%M:%S')}  ({info['age_accessed_days']:.1f} days ago)")
    lines.append("")

    # ── Historical Comparison ───────────────────────────────────────────────
    lines.append("  🏛️  Historical Comparison:")
    lines.append(f"  • This file was created {get_historical_comparison(info['created'])}")
    lines.append("")

    # ── Fun Age Units ───────────────────────────────────────────────────────
    if not args.no_fun:
        lines.append("  🎪 Fun Age Units (since creation):")
        for line in get_age_in_units(info["age_created_days"]):
            lines.append(line)
        lines.append("")

    # ── File Hash ───────────────────────────────────────────────────────────
    if args.hash_algo:
        try:
            file_hash = compute_hash(filepath, args.hash_algo)
            lines.append(f"  🔐 {args.hash_algo.upper()} Hash: {file_hash}")
            lines.append("")
        except ValueError:
            lines.append(f"  ⚠️  Unknown hash algorithm: {args.hash_algo}")
            lines.append("")

    # ── Mood ────────────────────────────────────────────────────────────────
    age_days = info["age_created_days"]
    if age_days < 1:
        mood = "🌱 Freshly born! This file just came into existence."
    elif age_days < 7:
        mood = "🐣 Still a baby file. So much potential!"
    elif age_days < 30:
        mood = "🌿 Growing up nicely. A young, vibrant file."
    elif age_days < 365:
        mood = "🌳 A mature file with stories to tell."
    elif age_days < 365 * 5:
        mood = "🏛️  A venerable file. It has seen things."
    elif age_days < 365 * 10:
        mood = "🦕 An ancient file. A digital fossil."
    else:
        mood = "🌌 This file is from another era. Respect."

    lines.append(f"  💭 Mood: {mood}")
    lines.append("")
    lines.append(f"  {'─' * 50}")
    lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        prog="file-aging-room",
        description="Make file metadata fun again! 🎂",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  file-aging-room myfile.txt              # Full report for a file
  file-aging-room --hash sha256 app.py    # Include SHA-256 hash
  file-aging-room --no-fun config.yaml    # Skip fun comparisons
  file-aging-room --json report.pdf       # Output as JSON
  file-aging-room --batch *.py            # Report on multiple files
        """,
    )
    parser.add_argument("files", nargs="+", help="File(s) to analyze")
    parser.add_argument("--hash", dest="hash_algo", default=None,
                        help="Include file hash (md5, sha1, sha256, sha512)")
    parser.add_argument("--no-fun", action="store_true",
                        help="Skip fun age comparisons")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")
    parser.add_argument("--batch", action="store_true",
                        help="Process multiple files, summary mode")
    parser.add_argument("--compare", nargs=2, metavar=("FILE1", "FILE2"),
                        help="Compare ages of two files")

    args = parser.parse_args()

    # ── Compare mode ──────────────────────────────────────────────────────
    if args.compare:
        file1, file2 = args.compare
        print(compare_files(file1, file2))
        return

    if args.json:
        results = {}
        for f in args.files:
            if not os.path.exists(f):
                results[f] = {"error": "File not found"}
                continue
            info = get_file_age(f)
            info["emoji"] = get_file_emoji(f)
            info["size_human"] = format_size(info["size"])
            info["created_str"] = datetime.fromtimestamp(info["created"]).isoformat()
            info["modified_str"] = datetime.fromtimestamp(info["modified"]).isoformat()
            info["accessed_str"] = datetime.fromtimestamp(info["accessed"]).isoformat()
            info["historical_comparison"] = get_historical_comparison(info["created"])
            if args.hash_algo:
                try:
                    info["hash"] = compute_hash(f, args.hash_algo)
                except ValueError:
                    info["hash_error"] = f"Unknown algorithm: {args.hash_algo}"
            results[f] = info
        print(json.dumps(results, indent=2, default=str))
    elif args.batch:
        # Summary mode for multiple files
        print(f"\n  📦 Batch Report — {len(args.files)} files")
        print(f"  {'═' * 55}")
        for f in args.files:
            if not os.path.exists(f):
                print(f"  ❌ {f} — not found")
                continue
            info = get_file_age(f)
            emoji = get_file_emoji(f)
            created_dt = datetime.fromtimestamp(info["created"])
            print(f"  {emoji} {f}")
            print(f"     Size: {format_size(info['size'])} | "
                  f"Age: {info['age_created_days']:.0f} days | "
                  f"Created: {created_dt.strftime('%Y-%m-%d')}")
        print(f"  {'═' * 55}\n")
    else:
        for f in args.files:
            print(generate_report(f, args))


if __name__ == "__main__":
    main()
