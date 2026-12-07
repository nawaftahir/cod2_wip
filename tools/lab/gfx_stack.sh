#!/bin/bash
# gfx_stack.sh <name> <branch>...: worktree gfx-<name> on gfx/<name> = gfx/main + branches merged, then build+measure
# docs/*.md conflicts are resolved by keeping both sides; any other conflict stops.
set -e
n=$1; shift
cd ~/cod2/test/dev/cod2_wip/gfx
w=../.worktrees/gfx-$n
[ -d $w ] || git worktree add -q $w -b gfx/$n gfx/main
cd $w
union() {
  for f in $(git diff --name-only --diff-filter=U); do
    case $f in docs/*.md) ;; *) echo "CONFLICT in $f"; exit 1;; esac
    git show :2:$f >/tmp/gfx_u_a; git show :1:$f >/tmp/gfx_u_o; git show :3:$f >/tmp/gfx_u_b
    git merge-file --union /tmp/gfx_u_a /tmp/gfx_u_o /tmp/gfx_u_b || true
    cp /tmp/gfx_u_a $f; git add $f
  done
  git commit -q --no-edit
}
[ -f "$(git rev-parse --git-dir)/MERGE_HEAD" ] && union
for b in "$@"; do
  git merge-base --is-ancestor "$b" HEAD && continue
  git merge -q --no-edit "$b" || union
done
git log --oneline -1
bash /tmp/gfx_build.sh "$(pwd)"
git checkout -q -- . 2>/dev/null; git status --short | head -5
