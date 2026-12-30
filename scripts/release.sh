#!/usr/bin/env bash
#
# release.sh — Helper de Release para rag-assistant-poc.
#
# Uso:
#   ./scripts/release.sh [patch|minor|major]   # bump SemVer desde APP_VERSION
#   ./scripts/release.sh v1.0.0                # versión explícita (o 1.0.0)
#
# Qué hace:
#   1. Lee la versión actual desde app/core/constants.py (APP_VERSION).
#   2. Calcula la nueva (bump) o acepta una versión explícita.
#   3. Actualiza APP_VERSION en constants.py, .env.example y STATUS_APP.md.
#   4. Registra la entrada en CHANGELOGS.md usando el ChangelogManager.
#   5. Commitea y crea el tag git vX.Y.Z.
#
set -euo pipefail

BUMP="${1:-patch}"

# 1. Versión actual desde constants.py
CUR="$(grep -oP 'APP_VERSION = "\K[0-9]+\.[0-9]+\.[0-9]+' app/core/constants.py)"
if [ -z "$CUR" ]; then
  echo "ERROR: no se pudo leer APP_VERSION desde app/core/constants.py" >&2
  exit 1
fi

# 2. Cálculo de la nueva versión: bump SemVer o versión explícita (v1.0.0 / 1.0.0).
if [[ "$BUMP" =~ ^v?[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  NEW="${BUMP#v}"
  echo "Release directo: $NEW"
else
  IFS='.' read -r MAJOR MINOR PATCH <<<"$CUR"
  case "$BUMP" in
    major)
      MAJOR=$((MAJOR + 1)); MINOR=0; PATCH=0 ;;
    minor)
      MINOR=$((MINOR + 1)); PATCH=0 ;;
    patch)
      PATCH=$((PATCH + 1)) ;;
    *)
      echo "Uso: ./scripts/release.sh [patch|minor|major|vX.Y.Z]" >&2
      exit 1 ;;
  esac
  NEW="$MAJOR.$MINOR.$PATCH"
fi

echo "Release: $CUR -> $NEW"

# 3a. Actualizar constants.py
sed -i "s/APP_VERSION = \"$CUR\"/APP_VERSION = \"$NEW\"/" app/core/constants.py
echo "APP_VERSION actualizado a $NEW en app/core/constants.py"

# 3b. Actualizar .env.example
if [ -f .env.example ]; then
  sed -i "s/^APP_VERSION=.*/APP_VERSION=$NEW/" .env.example
  echo "APP_VERSION=$NEW actualizado en .env.example"
fi

# 3c. Actualizar STATUS_APP.md (marcador de versión)
if [ -f STATUS_APP.md ]; then
  sed -i "s|\*\*Versión:\*\* \`.*\`|\*\*Versión:\*\* \`$NEW\`|" STATUS_APP.md
  echo "Versión actualizada a $NEW en STATUS_APP.md"
fi

# 4. Registrar en CHANGELOGS.md
python -c "from app.core.changelog import ChangelogManager; ChangelogManager().record('$NEW', 'Release $NEW', ['Version $NEW release']); print('Changelog actualizado')"

# 5. Commit + tag
git add -A
git commit -m "chore: release $NEW" >/dev/null
git tag "v$NEW"
echo "Tag creado: v$NEW"
echo "Listo. Ejecuta: git push origin main --tags"