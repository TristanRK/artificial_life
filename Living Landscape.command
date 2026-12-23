#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="$PWD/lab/.venv/bin:$HOME/.pyenv/versions/3.12.5/bin:/opt/homebrew/bin:$PATH"
port=8740
url=http://127.0.0.1:$port

compatible_server() {
    [[ "$(curl -fs --max-time 1 "$url/lab-version")" == '{"ecosystem_protocol":5}' ]]
}

while ! compatible_server && curl -s --max-time 1 -o /dev/null "$url/"; do
    if (( port >= 8745 )); then
        print -u2 "Ports 8740–8745 are in use. Stop an older Living Landscape server and try again."
        exit 1
    fi
    port=$((port + 1))
    url=http://127.0.0.1:$port
done
if (( port != 8740 )); then
    print "An older or unrelated server is on port 8740. Using $url."
fi
make -C landscape
if [[ lab/ecosystem.tsx -nt lab/biology/index.html || lab/ecosystem.css -nt lab/biology/index.html || ! -f lab/biology/index.html || lab/valley.tsx -nt lab/biology/index.html || lab/main.tsx -nt lab/biology/index.html || lab/valley.css -nt lab/biology/index.html ]]; then
    (cd lab && { [[ -x node_modules/.bin/vite ]] || npm ci; } && npm run build)
fi
if compatible_server; then
    open "$url/#ecosystem"
    exit 0
fi
if curl -s --max-time 1 -o /dev/null "$url/"; then
    print -u2 "An incompatible server is also using port $port. Stop an older Living Landscape server and try again."
    exit 1
fi

(
    for attempt in {1..50}; do
        if compatible_server; then
            open "$url/#ecosystem"
            exit 0
        fi
        sleep .2
    done
) &
exec python3 -m uvicorn lab.server:app --host 127.0.0.1 --port "$port"
