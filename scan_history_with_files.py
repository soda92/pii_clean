import subprocess
import re

# ==========================================
# CONFIGURATION
# ==========================================
ID_PATTERN = re.compile(r"(?<!\d)(\d{17}[\dXx])(?!\d)")


def verify_checksum(id_str):
    """Verifies if the 18-digit string is a valid Chinese ID."""
    if len(id_str) != 18:
        return False

    factors = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    checksum_map = {
        0: "1",
        1: "0",
        2: "X",
        3: "9",
        4: "8",
        5: "7",
        6: "6",
        7: "5",
        8: "4",
        9: "3",
        10: "2",
    }

    total = 0
    try:
        for i in range(17):
            total += int(id_str[i]) * factors[i]
    except ValueError:
        return False

    mod = total % 11
    expected_char = checksum_map[mod]
    return expected_char.upper() == id_str[-1].upper()


def scan_git_history():
    print("⏳ Streaming entire git history with filenames...")

    # We use --unified=0 to minimize context, making parsing strictly added/removed lines easier
    process = subprocess.Popen(
        ["git", "log", "-p", "--all", "--unified=0"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        errors="ignore",
        text=True,
    )

    current_commit = "Unknown"
    current_file = "Unknown"
    found_count = 0

    while True:
        line = process.stdout.readline()
        if not line and process.poll() is not None:
            break

        line = line.strip()

        # 1. Capture Commit Hash
        if line.startswith("commit "):
            current_commit = line.split(" ")[1][:8]
            continue

        # 2. Capture Filename
        # Git diffs usually show "+++ b/folder/file.txt" for the new version of the file
        if line.startswith("+++ b/"):
            current_file = line[6:]  # Strip "+++ b/"
            continue
        # Fallback for some diff formats or deleted files (though we mostly care about additions)
        if line.startswith("diff --git a/"):
            # Format: diff --git a/old b/new
            # We try to grab the part after " b/"
            parts = line.split(" b/")
            if len(parts) > 1:
                current_file = parts[-1]
            continue

        # 3. Check Added Content
        if line.startswith("+") and not line.startswith("+++"):
            content = line[1:]

            # Optimization: Skip lines without numbers
            if not any(char.isdigit() for char in content):
                continue

            matches = ID_PATTERN.findall(content)
            for match in matches:
                if verify_checksum(match):
                    found_count += 1
                    masked_id = match[:6] + "********" + match[-4:]

                    print("[ALERT] Found PII in history!")
                    print(f"        Commit: {current_commit}")
                    print(f"        File:   {current_file}")
                    print(f"        Match:  {masked_id}")
                    print("-" * 40)

    if found_count == 0:
        print("\n✅ History Clean! No valid Chinese ID numbers found.")
    else:
        print(f"\n⚠️  Found {found_count} potential ID numbers.")


if __name__ == "__main__":
    try:
        scan_git_history()
    except KeyboardInterrupt:
        print("\nScan stopped by user.")
