#!/usr/bin/env bash
# release.sh [ADDRESS]: builds the site, sends it to Vercel, waits until it is live and checks it. Commit first: it refuses files that are not in git. Run `npm test` before.
set -euo pipefail; cd "$(dirname "$0")/../.."; A=${1:-https://charmaines-cakes.vercel.app}
export NODE_USE_ENV_PROXY=${NODE_USE_ENV_PROXY:-1}
[ -z "$(git status --porcelain -- web)" ] || { echo "web/ has changes that are not committed"; exit 1; }
node web/tools/build.mjs dist "$A"; node web/tools/deploy.mjs "$A" | tail -1
R=$(grep -o 'data-release="[^"]*"' dist/index.html); live=
for _ in $(seq 40); do page=$(curl -fsS "$A/" || true); [[ $page == *"$R"* ]] && { live=1; break; }; sleep 3; done
[ -n "$live" ] || { echo "$A does not show $R"; exit 1; }
echo "live: $R"; PART=a LIVE=$A node web/test/live.mjs
