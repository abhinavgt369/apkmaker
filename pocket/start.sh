#!/data/data/com.termux/files/usr/bin/bash
cd "$(dirname "$0")"
[ -f ~/.pocket_token ] || (umask 077; python -c 'import secrets;print(secrets.token_hex(16))' > ~/.pocket_token)
T=$(cat ~/.pocket_token)
termux-wake-lock
tmux has-session -t hermes 2>/dev/null || tmux new -d -s hermes -c ~/workspace 'hermes; exec bash'
pgrep -x ttyd >/dev/null || nohup ttyd -W -O -i 127.0.0.1 -p 7681 -b "/$T" tmux attach -t hermes >/dev/null 2>&1 &
pgrep -f "pocket-app" >/dev/null || nohup python app.py pocket-app >/dev/null 2>&1 &
sleep 1
[ "$1" = open ] && { echo "http://127.0.0.1:8765/?t=$T"; termux-open-url "http://127.0.0.1:8765/?t=$T"; }
true
