#!/usr/bin/env bash
# install.sh — AI Marketing Suite para Claude Code
# Repo: https://github.com/TU_USUARIO/ai-marketing-claude
# IMPORTANTE: Siempre instala desde tu propio fork. No dependas de repos externos.

set -euo pipefail

REPO_URL="https://github.com/dicofi/ai-marketing-claude-katto"
CLAUDE_DIR="$HOME/.claude"
SKILLS_DIR="$CLAUDE_DIR/skills"
AGENTS_DIR="$CLAUDE_DIR/agents"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║     AI Marketing Suite — Instalador      ║"
echo "╚══════════════════════════════════════════╝"
echo ""

# Detectar si se ejecuta remoto (curl | bash) o local
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ "$SCRIPT_DIR" == /tmp/* ]] || [[ "$SCRIPT_DIR" == /var/folders/* ]]; then
  echo -e "${YELLOW}Modo remoto detectado. Clonando desde tu fork...${NC}"
  TMP_DIR=$(mktemp -d)
  git clone --depth 1 "$REPO_URL" "$TMP_DIR"
  SCRIPT_DIR="$TMP_DIR"
fi

# Verificar Python 3
if ! command -v python3 &>/dev/null; then
  echo -e "${RED}Error: Python 3 requerido. Instálalo primero.${NC}"
  exit 1
fi

# Crear directorios destino
mkdir -p "$SKILLS_DIR" "$AGENTS_DIR"

SKILLS=(
  market
  market-audit market-copy market-emails market-social market-ads
  market-funnel market-competitors market-landing market-launch
  market-proposal market-report market-report-pdf market-seo market-brand
)

AGENTS=(
  market-content market-conversion market-competitive
  market-technical market-strategy
)

echo "Instalando skills..."
for skill in "${SKILLS[@]}"; do
  if [[ "$skill" == "market" ]]; then
    src="$SCRIPT_DIR/market/SKILL.md"
  else
    src="$SCRIPT_DIR/skills/$skill/SKILL.md"
  fi

  if [[ -f "$src" ]]; then
    mkdir -p "$SKILLS_DIR/$skill"
    cp "$src" "$SKILLS_DIR/$skill/SKILL.md"
    echo -e "  ${GREEN}✓${NC} $skill"
  else
    echo -e "  ${YELLOW}⚠${NC} $skill — archivo no encontrado: $src"
  fi
done

echo ""
echo "Instalando agentes..."
for agent in "${AGENTS[@]}"; do
  src="$SCRIPT_DIR/agents/$agent.md"
  if [[ -f "$src" ]]; then
    cp "$src" "$AGENTS_DIR/$agent.md"
    echo -e "  ${GREEN}✓${NC} $agent"
  else
    echo -e "  ${YELLOW}⚠${NC} $agent — archivo no encontrado: $src"
  fi
done

echo ""
echo "Instalando scripts Python..."
SCRIPTS_DEST="$SKILLS_DIR/market/scripts"
mkdir -p "$SCRIPTS_DEST"

SCRIPTS=(analyze_page.py competitor_scanner.py social_calendar.py generate_pdf_report.py)
for script in "${SCRIPTS[@]}"; do
  src="$SCRIPT_DIR/scripts/$script"
  if [[ -f "$src" ]]; then
    cp "$src" "$SCRIPTS_DEST/$script"
    chmod +x "$SCRIPTS_DEST/$script"
    echo -e "  ${GREEN}✓${NC} $script"
  else
    echo -e "  ${YELLOW}⚠${NC} $script — archivo no encontrado"
  fi
done

echo ""
echo "Verificando dependencias Python..."
if python3 -c "import reportlab" 2>/dev/null; then
  echo -e "  ${GREEN}✓${NC} reportlab ya instalado"
else
  echo -e "  ${YELLOW}⚠${NC} reportlab no encontrado."
  echo "     Instálalo con: pip install 'reportlab==4.2.5'"
fi

echo ""
echo -e "${GREEN}╔══════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║    Instalación completada exitosamente   ║${NC}"
echo -e "${GREEN}╚══════════════════════════════════════════╝${NC}"
echo ""
echo "Componentes instalados:"
echo "  • 15 skills  → $SKILLS_DIR/market*"
echo "  •  5 agentes → $AGENTS_DIR/market-*.md"
echo "  •  4 scripts → $SCRIPTS_DEST/"
echo ""
echo "Próximo paso: inicia una nueva sesión de Claude Code y prueba:"
echo "  /market audit https://tusitio.com"
echo ""
