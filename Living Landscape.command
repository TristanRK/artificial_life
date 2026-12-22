#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="$PWD/lab/.venv/bin:$HOME/.pyenv/versions/3.12.5/bin:/opt/homebrew/bin:$PATH"
url=http://127.0.0.1:8740
if curl -fs "$url/" | grep -q 'Living Landscape'; then
    open "$url"
    exit 0
fi
make -C landscape
if [[ lab/ecosystem.tsx -nt lab/biology/index.html || lab/ecosystem.css -nt lab/biology/index.html || ! -f lab/biology/index.html || lab/valley.tsx -nt lab/biology/index.html || lab/main.tsx -nt lab/biology/index.html || lab/valley.css -nt lab/biology/index.html ]]; then
    (cd lab && npm ci && npm run build)
fi
(
    for attempt in {1..50}; do
        if curl -fs "$url/" | grep -q 'Living Landscape'; then
            open "$url"
            exit 0
        fi
        sleep .2
    done
) &
exec python3 -m uvicorn lab.server:app --host 127.0.0.1 --port 8740
