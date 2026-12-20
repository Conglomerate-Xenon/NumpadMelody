#!/bin/sh
set -eu
cd "$(dirname "$(readlink -f "$0")")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
base=$tmp/usr/share/numpad-melody-en
mkdir -p "$tmp/DEBIAN" "$tmp/usr/bin" "$base"
cat > "$tmp/DEBIAN/control" <<'CONTROL'
Package: numpad-melody-en
Version: 1.6.1-4.2
Architecture: all
Section: games
Priority: optional
Maintainer: Numpad Melody <Conglomerate-Xenon@users.noreply.github.com>
Depends: python3 (>= 3.9), python3-tk, libx11-6, libsdl2-2.0-0, ca-certificates, fonts-dejavu-core
Recommends: xdg-utils
Homepage: https://github.com/Conglomerate-Xenon/NumpadMelody
Description: Numpad Melody (English)
 Practice sequences and compete on shared leaderboards.
CONTROL
cp -r game.py linux_io.py scores.py codes.txt online.json flags NumpadMelody.png FLAGS-LICENSE.txt "$base/"
install -Dm644 README.md "$tmp/usr/share/doc/numpad-melody-en/README.md"
install -Dm644 numpad-melody.desktop "$tmp/usr/share/applications/numpad-melody-en.desktop"
install -Dm644 NumpadMelody.png "$tmp/usr/share/icons/hicolor/256x256/apps/numpad-melody-en.png"
printf '%s\n' '#!/bin/sh' 'exec /usr/bin/python3 -B /usr/share/numpad-melody-en/game.py' > "$tmp/usr/bin/numpad-melody-en"
find "$tmp/usr" -type f -exec chmod 644 {} +
find "$tmp/usr" -type d -exec chmod 755 {} +
chmod 755 "$tmp" "$tmp/usr/bin/numpad-melody-en"
dpkg-deb --root-owner-group -Zxz --build "$tmp" ../numpad-melody-en_1.6.1-4.2_all.deb
