#!/usr/bin/env bash
# uninstall.sh — AI Marketing Suite para Claude Code

set -e

CLAUDE_DIR="$HOME/.claude"
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo ""
echo "Desinstalando AI Marketing Suite..."
echo ""

SKILLS=(market market-audit market-copy market-emails market-social market-ads market-funnel market-competitors market-landing market-launch market-proposal market-report market-report-pdf market-seo market-brand)
AGENTS=(market-content market-conversion market-competitive market-technical market-strategy)

for skill in "${SKILLS[@]}"; do
  dir="$CLAUDE_DIR/skills/$skill"
  if [[ -d "$dir" ]]; then
    rm -rf "$dir"
    echo -e "  ${GREEN}✓${NC} skill $skill eliminado"
  fi
done

for agent in "${AGENTS[@]}"; do
  file="$CLAUDE_DIR/agents/$agent.md"
  if [[ -f "$file" ]]; then
    rm -f "$file"
    echo -e "  ${GREEN}✓${NC} agente $agent eliminado"
  fi
done

echo ""
echo -e "${GREEN}AI Marketing Suite desinstalado.${NC}"
echo ""
