cd ~/cod2/test/dev/cod2_wip/gfx
for b in $(git for-each-ref --format='%(refname:short)' refs/heads/gfx/); do
  git rev-parse -q --verify "origin/$b" >/dev/null && [ "$(git rev-parse $b)" = "$(git rev-parse origin/$b)" ] && continue
  git push -q origin "$b" 2>&1 | grep -v '^remote:' | head -2 && echo "pushed $b"
done
