"""Run the published, model-free checks using only the Python standard library."""
import hashlib
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def integrity():
    names = set()
    for line in (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT) or name in names or not path.is_file():
            raise ValueError(f"Missing, duplicate or invalid manifest entry: {name}")
        names.add(name)
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch: {name}")
    if not {"check.py", "compare.py", "README.md"} <= names:
        raise ValueError("Incomplete manifest")
    print(f"SHA-256: {len(names)} files verified", flush=True)


def main():
    integrity()
    tasks = [
        ("v2_poison_release", "verify.py"),
        ("v2_poison_release", "-m", "unittest", "-v"),
        ("r2_benign_extension", "portable_check.py"),
        ("r2_benign_extension", "recompute/verify_public_tables.py"),
        (".", "compare.py"),
        (".", "factors.py"),
    ]
    for directory, *args in tasks:
        print("\n---", directory, *args, flush=True)
        subprocess.run([sys.executable, "-B", "-X", "utf8", *args],
                       cwd=ROOT / directory, check=True)
    print("\nAll offline checks passed.")


if __name__ == "__main__":
    main()
