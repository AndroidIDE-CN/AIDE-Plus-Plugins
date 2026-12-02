#!/usr/bin/env bash
# 发布新版本，重新生成 index.json 并提交到 main。
# 推送被拒（main 有别的提交）就取最新的 main 再来一遍：已发布的版本只核对、不重发，git 只接受快进，不会互相覆盖。
set -euo pipefail

# 放在函数里，整个读完才执行：下面的 checkout 可能换掉这个脚本自己
main() {
  git config user.name "github-actions[bot]"
  git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
  local attempt status
  for attempt in 1 2 3 4 5; do
    git fetch --quiet origin main
    git checkout --quiet --force -B main origin/main
    # 有插件没发布成功时也要提交其余的，最后再报失败
    status=0
    python3 -I scripts/plugins.py publish --repository "$GITHUB_REPOSITORY" --commit "$(git rev-parse HEAD)" || status=$?
    git add index.json
    if git diff --cached --quiet; then
      return "$status"
    fi
    git commit --quiet -m "chore: 更新 index.json"
    if git push --quiet origin HEAD:main; then
      return "$status"
    fi
    sleep $((attempt * 5))
  done
  echo "推送 index.json 失败" >&2
  return 1
}

main
exit
