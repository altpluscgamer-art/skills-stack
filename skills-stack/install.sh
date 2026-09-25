#!/usr/bin/env bash
# skills-stack installer for Linux/macOS
# Run: bash install.sh
set -euo pipefail

echo ""
echo "=== Skills Stack Installer for $(uname -s) ==="
echo ""

# Check prerequisites
echo "[1/6] Checking prerequisites..."
for cmd in node npm npx git; do
    if command -v "$cmd" &>/dev/null; then
        echo "  ✓ $cmd"
    else
        echo "  ✗ $cmd not found"
        exit 1
    fi
done

# Install CLI tools
echo ""
echo "[2/6] Installing CLI tools..."

npm install -g @alibaba-group/open-code-review 2>/dev/null || true
if command -v ocr &>/dev/null; then
    echo "  ✓ ocr $(ocr --version 2>/dev/null || echo 'installed')"
else
    echo "  ✗ ocr install failed"
fi

# BrowserSkill (Linux/macOS only)
if [[ "$(uname)" == "Linux" || "$(uname)" == "Darwin" ]]; then
    if ! command -v bsk &>/dev/null; then
        echo "  Installing bsk (BrowserSkill)..."
        curl -fsSL https://raw.githubusercontent.com/Tencent/BrowserSkill/main/install.sh | bash
    fi
    echo "  ✓ bsk $(bsk --version 2>/dev/null || echo 'installed')"
fi

# Install skills
echo ""
echo "[3/6] Installing skills..."

install_skill() {
    local pkg="$1"
    echo -n "  $pkg..."
    npx skills add "$pkg" -g --agent '*' -y 2>&1 | tail -1
    echo " ✓"
}

install_skill "affaan-m/ECC"
install_skill "cloudflare/security-audit-skill"
install_skill "addyosmani/agent-skills"
install_skill "tt-a1i/archify"
install_skill "Tencent/BrowserSkill"
install_skill "alibaba/open-code-review"
install_skill "vectorize-io/hindsight"

# Tech Leads Club (may time out, try with delay)
echo -n "  tech-leads-club/agent-skills..."
npx skills add tech-leads-club/agent-skills -g --agent '*' -y 2>&1 | tail -1 || {
    sleep 3
    npx skills add tech-leads-club/agent-skills -g --agent '*' -y 2>&1 | tail -1
}
echo " ✓"

# Deploy custom config
echo ""
echo "[4/6] Deploying custom configuration..."

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAINCODE_AGENTS="$HOME/.raincode/agents"
SKILLS_DIR="$HOME/.agents/skills"

# Agents
if [[ -d "$SCRIPT_DIR/agents" ]]; then
    for f in "$SCRIPT_DIR/agents"/*.md; do
        [[ -f "$f" ]] || continue
        cp "$f" "$RAINCODE_AGENTS/$(basename "$f")"
        echo "  ✓ $(basename "$f")"
    done
fi

# Config
if [[ -f "$SCRIPT_DIR/config/raincode-agents.md" ]]; then
    cp "$SCRIPT_DIR/config/raincode-agents.md" "$HOME/.raincode/AGENTS.md"
    echo "  ✓ AGENTS.md (raincode)"
fi
if [[ -f "$SCRIPT_DIR/config/project-agents.md" ]]; then
    cp "$SCRIPT_DIR/config/project-agents.md" "./AGENTS.md"
    echo "  ✓ AGENTS.md (project)"
fi

# Custom skills
if [[ -d "$SCRIPT_DIR/skills" ]]; then
    for skill_dir in "$SCRIPT_DIR/skills"/*/; do
        [[ -d "$skill_dir" ]] || continue
        name=$(basename "$skill_dir")
        dest="$SKILLS_DIR/$name"
        mkdir -p "$dest"
        if [[ -f "$skill_dir/SKILL.md" ]]; then
            cp "$skill_dir/SKILL.md" "$dest/SKILL.md"
            echo "  ✓ $name/SKILL.md"
        fi
    done
fi

# Verify
echo ""
echo "[5/6] Verification..."
total=$(find "$SKILLS_DIR" -maxdepth 2 -name "SKILL.md" | wc -l)
echo "  Skills installed: $total"
[[ "$total" -ge 400 ]] && color="✓" || color="!"
echo "  $color"

# Next steps
echo ""
echo "[6/6] Next steps:"
echo ""
echo "  1. Install BrowserSkill extension:"
echo "     Chrome: https://chromewebstore.google.com/detail/hhcmgoofomhgciiibhipgmgkgnoenaoi"
echo "     Edge:   https://microsoftedge.microsoft.com/addons/detail/browserskill/emacgiaaaiojkkpkddmmdfhmokgmnikg"
echo ""
echo "  2. Verify connection:"
echo "     bsk doctor"
echo ""
echo "  3. Optional — Hindsight memory:"
echo "     uvx hindsight-embed configure"
echo "     uvx hindsight-embed daemon start"
echo ""
echo "  4. Optional — ECC hooks:"
echo "     npx ecc-universal setup"
echo ""
echo "  5. Restart pi for skills to be discovered"
echo ""
echo "=== Installation complete! ==="
