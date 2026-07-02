# File Aging Room

&gt; *Make file metadata fun again!*

Ever wondered how old your files really are? Not just "42 days ago" — but in **dog years**, **hamster years**, or compared to the launch of the iPhone? File Aging Room is a playful CLI tool that turns boring file metadata into delightful, relatable comparisons.

## Features

- **Age in fun units** — See your file's age in dog years, cat years, hamster years, mayfly lifespans, and more
- **Historical comparisons** — "This file is older than ChatGPT" hits different
- **Full metadata** — Size, permissions, inode, timestamps
- **File content analysis** — Line count, word count, character count for text files
- **File comparison** — Compare the ages of two files with --compare
- **Optional hashing** — MD5, SHA-1, SHA-256, SHA-512
- **Batch mode** — Analyze multiple files at once
- **JSON output** — Machine-readable when you need it

## Installation

### Quick run (no install)
```bash
curl -fsSL https://raw.githubusercontent.com/IndraTensei/file-aging-room/main/file_aging_room.py | python3 - myfile.txt
```

### Clone and use
```bash
git clone https://github.com/IndraTensei/file-aging-room.git
cd file-aging-room
python3 file_aging_room.py myfile.txt
```

### Install globally
```bash
chmod +x file_aging_room.py
sudo cp file_aging_room.py /usr/local/bin/file-aging-room
file-aging-room myfile.txt
```

**Requirements:** Python 3.6+ (no external dependencies!)

## Usage

### Basic usage
```bash
file-aging-room myfile.txt
```

Output:
```
  File Aging Room Report
  --------------------------------------------------
  /home/user/myfile.txt

  Basic Info:
  - Size: 2.3 KB
  - Permissions: 644
  - Inode: 1234567
  - Lines: 150
  - Words: 1,245
  - Characters: 7,893

  Age Report:
  - Created:  2024-03-15 14:22:01  (118.3 days ago)
  - Modified: 2024-07-01 09:15:33  (10.5 days ago)
  - Accessed: 2024-07-08 18:45:12  (2.8 days ago)

  Historical Comparison:
  - This file was created older than the iPhone 16 release (2024-09-10)

  Fun Age Units (since creation):
  - 828.1 dog years
  - 647.5 cat years
  - 1,064.7 hamster years
  - 0.946 redwood tree years

  Mood: Growing up nicely. A young, vibrant file.
```

### Compare two files
```bash
file-aging-room --compare file1.py file2.py
```

Output:
```
  File Age Comparison
  --------------------------------------------------

  File 1: file1.py
    Created: 2024-01-15 10:30:00
    Age: 168.5 days

  File 2: file2.py
    Created: 2024-03-20 14:45:00
    Age: 102.3 days

  Result: File 1 is OLDER by 66.2 days
```

### Include file hash
```bash
file-aging-room --hash sha256 app.py
```

### JSON output
```bash
file-aging-room --json config.yaml
```

### Batch mode (multiple files)
```bash
file-aging-room --batch *.py *.md *.json
```

### Skip fun comparisons
```bash
file-aging-room --no-fun important.docx
```

## Examples

**Check your SSH key's age:**
```bash
file-aging-room ~/.ssh/id_rsa
```

**See how old your git repo really is:**
```bash
file-aging-room .git/HEAD
```

**Compare multiple config files:**
```bash
file-aging-room --batch .bashrc .vimrc .gitconfig
```

**Compare two files' ages:**
```bash
file-aging-room --compare old_version.py new_version.py
```

**Pipe JSON to jq:**
```bash
file-aging-room --json --hash sha256 backup.tar.gz | jq '."backup.tar.gz".hash'
```

## Command Reference

| Flag | Description |
|------|-------------|
| `files` | One or more files to analyze |
| `--compare FILE1 FILE2` | Compare ages of two files |
| `--hash ALGO` | Include file hash (md5, sha1, sha256, sha512) |
| `--no-fun` | Skip fun age comparisons |
| `--json` | Output as JSON |
| `--batch` | Summary mode for multiple files |

## Contributing

Contributions are welcome! Here are some ideas:

- Add more historical events
- Add more fun age units
- Add color themes
- Add file type-specific analysis

1. Fork the repo
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT License — use it, modify it, share it. Have fun!

---

*Because every file has a story to tell.*
