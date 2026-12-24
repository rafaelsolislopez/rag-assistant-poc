#!/usr/bin/env bash
#
# release.sh — Helper de Release para rag-assistant-poc.
#
# Uso:
#   ./scripts/release.sh [patch|minor|major]
#
# Qué hace:
#   1. Lee la versión actual desde app/core/constants.py (APP_VERSION).
#   2. Incrementa según el bump (patch por defecto).
#   3. Actualiza APP_VERSION en constants.py.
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
IFS='.' read -r MAJOR MINOR PATCH <<<"$CUR"

# 2. Cálculo de la nueva versión
case "$BUMP" in
  major)
    MAJOR=$((MAJOR + 1)); MINOR=0; PATCH=0 ;;
  minor)
    MINOR=$((MINOR + 1)); PATCH=0 ;;
  patch)
    PATCH=$((PATCH + 1)) ;;
  *)
    echo "Uso: ./scripts/release.sh [patch|minor|major]" >&2
    exit 1 ;;
esac

NEW="$MAJOR.$MINOR.$PATCH"
echo "Release: $CUR -> $NEW ($BUMP)"

# 3. Actualizar constants.py
sed -i "s/APP_VERSION = \"$CUR\"/APP_VERSION = \"$NEW\"/" app/core/constants.py
echo "APP_VERSION actualizado a $NEW"

# 4. Registrar en CHANGELOGS.md
python -c "from app.core.changelog import ChangelogManager; ChangelogManager().record('$NEW', 'Release $NEW', ['Version $NEW release']); print('Changelog actualizado')"

# 5. Commit + tag
git add -A
git commit -m "chore: release $NEW" >/dev/null
git tag "v$NEW"
echo "Tag creado: v$NEW"
echo "Listo. Ejecuta: git push origin main --tags"