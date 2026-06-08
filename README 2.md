# AI Marketing Suite — Fork Katto

Fork propio del suite de marketing para Claude Code.
**Fuente original:** `zubair-trabzada/ai-marketing-claude` (vía fork `dicofi/ai-marketing-claude`)
**Cambios aplicados:** SSL habilitado, validación de URLs, install.sh apunta a este repo, pin de versión reportlab.

---

## Instalación

```bash
git clone https://github.com/dicofi/ai-marketing-claude-katto.git
cd ai-marketing-claude
# Revisar install.sh antes de ejecutar
bash install.sh
```

Instala dependencia opcional para PDF:
```bash
pip install reportlab==4.2.5
```

Abre una nueva sesión de Claude Code.

---

## Comandos disponibles

| Comando | Descripción | Output |
|---------|-------------|--------|
| `/market audit <url>` | Auditoría completa (5 subagentes paralelos) | MARKETING-AUDIT.md |
| `/market quick <url>` | Snapshot rápido | Terminal |
| `/market copy <url>` | Copy optimizado | COPY-SUGGESTIONS.md |
| `/market emails <topic>` | Secuencias de email | EMAIL-SEQUENCES.md |
| `/market social <topic>` | Calendario social 30 días | SOCIAL-CALENDAR.md |
| `/market ads <url>` | Creativos publicitarios | AD-CAMPAIGNS.md |
| `/market funnel <url>` | Análisis de funnel | FUNNEL-ANALYSIS.md |
| `/market competitors <url>` | Inteligencia competitiva | COMPETITOR-REPORT.md |
| `/market landing <url>` | CRO landing page | LANDING-CRO.md |
| `/market launch <producto>` | Playbook de lanzamiento | LAUNCH-PLAYBOOK.md |
| `/market proposal <cliente>` | Propuesta comercial | CLIENT-PROPOSAL.md |
| `/market report <url>` | Reporte Markdown | MARKETING-REPORT.md |
| `/market report-pdf <url>` | Reporte PDF | MARKETING-REPORT.pdf |
| `/market seo <url>` | Auditoría SEO | SEO-AUDIT.md |
| `/market brand <url>` | Brand voice | BRAND-VOICE.md |

---

## Estructura

```
ai-marketing-claude/
├── market/SKILL.md          # Orquestador principal
├── skills/                  # 14 sub-skills
├── agents/                  # 5 subagentes especializados
├── scripts/                 # 4 scripts Python (auditados y corregidos)
├── templates/               # 6 plantillas reutilizables
├── install.sh
├── uninstall.sh
└── requirements.txt
```

---

## Cambios de seguridad vs repo original

| Archivo | Cambio |
|---------|--------|
| `scripts/analyze_page.py` | SSL `CERT_NONE` → verificación habilitada; validación de URL (bloquea localhost/IPs privadas) |
| `scripts/competitor_scanner.py` | Ídem |
| `install.sh` | Clona desde **este repo** (no desde repo de tercero) |
| `requirements.txt` | `reportlab>=4.0` → `reportlab==4.2.5` (versión pineada) |

---

## Actualización

**No actualizar automáticamente.** Si quieres incorporar cambios del repo original:

```bash
git remote add upstream https://github.com/dicofi/ai-marketing-claude.git
git fetch upstream
git diff main upstream/main   # revisar cambios antes de mergear
```

Revisar siempre el diff antes de aplicar.
