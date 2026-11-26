#!/usr/bin/env bash
# Builds "SawGod: Easy on the Eyes" as a Linux AppImage on this PC:
#
#   bash tools/release/make_appimage.sh
#
# Writes SawGod-EasyOnTheEyes-x86_64.AppImage in the repository folder (ignored by git).
# 1. SawGod's own release script (tools/package.sh linux sawgod) builds the release program and FluidSynth and
#    stages dist/sawgod-linux-x86_64/ (program, lib/, soundfonts/, text/, licences, source notes).
# 2. That folder + AppRun + desktop entry + icon become the AppImage (appimagetool, downloaded once).
# Needs: what docs/BUILDING.md lists, curl, and the GeneralUser GS soundfont in ref/soundfonts/ (copied from
# the official SawGod download in ~/Projects/sawgod-linux-x86_64 if it is there, else downloaded).
# Nothing from the game goes in: checked below (ROM, .sgz archives, saves, logs).
set -euo pipefail
R=$(cd "$(dirname "$0")/../.." && pwd)
cd "$R"
out="$R/SawGod-EasyOnTheEyes-x86_64.AppImage"
app="$R/build/AppDir"

sf="$R/ref/soundfonts/GeneralUser-GS.sf2"
if [[ ! -f "$sf" ]]; then
  mkdir -p "$R/ref/soundfonts"
  official="$HOME/Projects/sawgod-linux-x86_64/soundfonts/GeneralUser-GS.sf2"
  if [[ -f "$official" ]]; then cp "$official" "$sf"
  else python3 tools/release/fetch_soundfont.py; fi
fi

SAWGOD_RELEASE_VERSION=${SAWGOD_RELEASE_VERSION:-1.1.1-eyes.1} SAWGOD_PACKAGE_JOBS=${SAWGOD_PACKAGE_JOBS:-4} \
  bash tools/package.sh linux sawgod
dist="$R/dist/sawgod-linux-x86_64"
[[ -x "$dist/sawgod" ]] || { echo "No release program in $dist; stopping." >&2; exit 1; }

rm -rf "$app"
mkdir -p "$app"
cp -a "$dist/." "$app/"
cp packaging/linux/AppRun "$app/AppRun"
cp packaging/linux/sawgod-easyontheeyes.desktop "$app/"
cp assets/ui/app_icon_256.png "$app/sawgod-easyontheeyes.png"
ln -sf sawgod-easyontheeyes.png "$app/.DirIcon"
cp README.md "$app/README-EasyOnTheEyes.md"

# Nothing from the game, no saves, no logs.
bad=$(find "$app" -type f \( -iname '*.wsc' -o -iname '*.ws' -o -iname '*.gb' -o -iname '*.gbc' -o -iname '*.sgz' \
      -o -iname '*.sav' -o -iname '*.srm' -o -iname '*.log' -o -iname 'sawgod.toml' \) -print)
if [[ -n "$bad" ]]; then echo "Refusing: these must not be in the package:" >&2; echo "$bad" >&2; exit 1; fi
for rom in "$R"/*.wsc "$R"/ref/rom/*.wsc; do
  [[ -f "$rom" ]] || continue
  size=$(stat -c %s "$rom")
  copy=$(find "$app" -type f -size "${size}c" -exec cmp -s {} "$rom" \; -print)
  if [[ -n "$copy" ]]; then echo "The ROM is in the package ($copy); stopping." >&2; exit 1; fi
done

chmod -R u+rwX,go+rX,go-w "$app"
chmod 755 "$app/AppRun" "$app/sawgod"

tool="$R/build/appimagetool"
if [[ ! -x "$tool" ]]; then
  curl -fsSL -o "$tool" https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage
  chmod +x "$tool"
fi
rm -f "$out"
ARCH=x86_64 "$tool" --appimage-extract-and-run "$app" "$out"
(cd "$R" && sha256sum "$(basename "$out")" > "$(basename "$out").sha256")
echo
echo "Built $out"
echo "Contents:"; (cd "$app" && find . -maxdepth 2 | sort | sed 's/^/  /')
