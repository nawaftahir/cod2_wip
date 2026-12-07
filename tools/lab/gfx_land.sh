#!/bin/bash
# usage: gfx_land.sh <branch> <sha>  -- waits for CI on sha, merges into gfx/main, pushes
set -e
br=$1; sha=$2
cd ~/cod2/test/dev/cod2_wip/gfx
for i in $(seq 30); do
  id=$(gh run list --branch "$br" --json databaseId,headSha -q ".[] | select(.headSha|startswith(\"$sha\")) | .databaseId" | head -1)
  [ -n "$id" ] && break; sleep 10
done
[ -n "$id" ] || { echo "no CI run for $sha"; exit 1; }
gh run watch "$id" --exit-status >/dev/null 2>&1 || true
c=$(gh run view "$id" --json conclusion -q .conclusion)
echo "CI $id: $c"
[ "$c" = success ] || { echo "refusing: CI not green"; exit 1; }
git fetch -q origin gfx/main
git checkout -q gfx/main
git merge --ff-only -q origin/gfx/main
git merge --no-edit "$sha" || { git checkout --ours docs/NEXT_SESSION.md && git add docs/NEXT_SESSION.md && git commit -q --no-edit; }
git push origin gfx/main
