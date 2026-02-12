# PII cleanup

this is already done, but the steps for future reference:


for admin:

1. close all PRs and plan a window.
2. clone to a bare repo: `git clone --mirror`
3. install `git-filter-repo`, and copy the python files and the rules file to the bare repo
4. run `scan_history_with_files.py`
5. add the file or globs to `cleanup.rules`
6. run `clean_repo.py`
7. rerun the scan, then if any files found add to rules then clean, repeat until all is clean

## after steps

for admin:

run:
1. add back the remote:

git remote add origin https://github.com/your-org/your-repo.git

1. do a force push:

git push origin --force --all
git push origin --force --tags


for others:

1. all co-workers involved in this repo should re-clone (before that they can backup the old repo by rename it). the work can be resumed by copying modified files from the backup to the new clone.

