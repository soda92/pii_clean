import git_filter_repo as fr
import fnmatch
import os
import sys

# Configuration File
RULES_FILE = "cleanup.rules"


def load_rules():
    """
    Parses the cleanup.rules file into a list of (is_exclusion, pattern) tuples.
    """
    rules = []
    if not os.path.exists(RULES_FILE):
        print(f"Error: {RULES_FILE} not found. Please create it first.")
        sys.exit(1)

    print(f"Loading rules from {RULES_FILE}...")
    with open(RULES_FILE, "r") as f:
        for line in f:
            line = line.strip()
            # Skip comments and empty lines
            if not line or line.startswith("#"):
                continue

            # Check for exclusion (Keep rule)
            is_exclusion = line.startswith("!")
            if is_exclusion:
                pattern = line[1:]
            else:
                pattern = line

            # Store pattern as bytes for git-filter-repo compatibility
            rules.append((is_exclusion, pattern.encode("utf-8")))

            prefix = "KEEP  (!)" if is_exclusion else "DELETE   "
            print(f"  {prefix} : {pattern}")
    return rules


# Load rules once globally
CLEANUP_RULES = load_rules()


def filename_callback(filename):
    """
    Decides the fate of a file based on cleanup.rules.
    Returns: None (Delete) or filename (Keep).
    """

    # Default: Keep the file
    should_delete = False

    # Iterate through rules in order (Top to Bottom)
    # Just like .gitignore, later rules override earlier ones.
    for is_exclusion, pattern in CLEANUP_RULES:
        match = False

        # Check 1: Match full path (e.g. "e2e_tests/*.toml")
        if fnmatch.fnmatch(filename, pattern):
            match = True

        # Check 2: If pattern has no slash, also match just the filename (e.g. "admin.txt")
        # This mimics gitignore behavior where "admin.txt" matches "src/admin.txt"
        elif b"/" not in pattern:
            basename = os.path.basename(filename)
            if fnmatch.fnmatch(basename, pattern):
                match = True

        # Apply logic if matched
        if match:
            if is_exclusion:
                should_delete = False  # Explicitly KEEP
            else:
                should_delete = True  # Mark for DELETION

    if should_delete:
        return None  # Delete the file

    return filename  # Keep the file


if __name__ == "__main__":
    print("\nStarting repository cleanup based on rules...")

    args = fr.FilteringOptions.parse_args(["--force"])
    fr.RepoFilter(args, filename_callback=filename_callback).run()

    print("\nCleanup complete.")
