#!/data/data/com.termux/files/usr/bin/bash
cd "$(dirname "$0")"
if [ ! -f ~/.pocket_done ]; then
  echo "First start: downloading Python, compilers and Hermes. Stay online."
  bash install.sh && touch ~/.pocket_done || { echo "Setup failed. Reopen the app to retry."; exit 1; }
fi
bash start.sh
tmux list-clients -t hermes 2>/dev/null | grep -q . && { echo "Plain shell. Type pocket for your files."; exit 0; }
tmux attach -t hermes
