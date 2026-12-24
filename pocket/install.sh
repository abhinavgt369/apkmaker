#!/data/data/com.termux/files/usr/bin/bash
set -e
cd "$(dirname "$0")"; D="$PWD"
[ "$(uname -m)" = aarch64 ] || { echo "Hermes package needs a 64-bit ARM phone. Yours: $(uname -m)"; exit 1; }
pkg update -y
pkg upgrade -y -o Dpkg::Options::=--force-confold
pkg install -y python nodejs clang ttyd tmux termux-api curl
# Hermes package for Termux (repository run by a contributor, not Google Play)
command -v hermes >/dev/null || { curl -fsSL https://raw.githubusercontent.com/adybag14-cyber/termux-hermes/main/install.sh | bash; }
mkdir -p ~/workspace ~/.hermes/plugins/ask-every ~/.hermes/skills/android-phone ~/.termux/boot
cp plugin/* ~/.hermes/plugins/ask-every/
cp skill/SKILL.md ~/.hermes/skills/android-phone/
hermes plugins enable ask-every
hermes config set approvals.mode manual
hermes config set model.provider gemini
hermes config set model.default gemini-3.8-flash
{
  echo "# This phone"
  echo "Model: $(getprop ro.product.manufacturer) $(getprop ro.product.model)"
  echo "Android: $(getprop ro.build.version.release)  CPU: $(uname -m)"
  free -h; df -h "$HOME"
  echo "## Sensors"; timeout 8 termux-sensor -l || echo "Termux:API app not responding"
  echo "## Cameras"; timeout 8 termux-camera-info || true
} > ~/workspace/DEVICE.md
printf '#!/data/data/com.termux/files/usr/bin/bash\nbash "%s/start.sh"\n' "$D" > ~/.termux/boot/pocket
chmod +x ~/.termux/boot/pocket

bash start.sh
