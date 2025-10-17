#!/bin/bash
# GitHub Setup Script for Persona Analysis System

set -e

echo "=========================================="
echo "GitHub Repository Setup"
echo "=========================================="
echo

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: Check if Git is installed
echo "Step 1: Checking Git installation..."
if ! command -v git &> /dev/null; then
    echo -e "${RED}✗ Git is not installed${NC}"
    echo "Please install Git first: https://git-scm.com/downloads"
    exit 1
fi
echo -e "${GREEN}✓ Git is installed: $(git --version)${NC}"
echo

# Step 2: Configure Git user (if not already configured)
echo "Step 2: Configuring Git user..."

# Check global config
GLOBAL_NAME=$(git config --global user.name || echo "")
GLOBAL_EMAIL=$(git config --global user.email || echo "")

if [ -z "$GLOBAL_NAME" ] || [ -z "$GLOBAL_EMAIL" ]; then
    echo -e "${YELLOW}Git user not configured globally${NC}"
    echo
    echo "Please enter your information:"
    read -p "Your name: " USER_NAME
    read -p "Your email: " USER_EMAIL

    git config --global user.name "$USER_NAME"
    git config --global user.email "$USER_EMAIL"
    echo -e "${GREEN}✓ Git user configured${NC}"
else
    echo -e "${GREEN}✓ Git user already configured${NC}"
    echo "  Name: $GLOBAL_NAME"
    echo "  Email: $GLOBAL_EMAIL"
fi
echo

# Step 3: Check if already initialized
echo "Step 3: Checking Git repository status..."
if [ ! -d ".git" ]; then
    echo -e "${RED}✗ Not a Git repository${NC}"
    echo "This script should be run from a Git-initialized directory"
    echo "Run: git init"
    exit 1
fi
echo -e "${GREEN}✓ Git repository exists${NC}"
echo

# Step 4: Check for uncommitted changes
echo "Step 4: Checking for initial commit..."
if git rev-parse HEAD >/dev/null 2>&1; then
    echo -e "${GREEN}✓ Repository has commits${NC}"
    NEEDS_COMMIT=false
else
    echo -e "${YELLOW}⚠ No commits yet${NC}"
    NEEDS_COMMIT=true
fi

# Make initial commit if needed
if [ "$NEEDS_COMMIT" = true ]; then
    echo
    echo "Creating initial commit..."

    # Stage all files
    git add .

    # Create initial commit
    git commit -m "Initial commit: Persona Analysis System v1.0.0

Complete AI-powered persona generation, analysis, and clustering system.

Features:
- Profile generation with Latin Hypercube Sampling
- LLM analysis (OpenAI GPT & Google Gemini)
- K-means clustering with auto-k selection
- CLI interface with multiple commands
- REST API server for web integration
- WordPress plugin with shortcodes
- Comprehensive documentation

Modules:
- src/profile_generator.py - Profile generation
- src/llm_analyzer.py - LLM analysis
- src/persona_clusterer.py - Clustering
- src/utils/ - Configuration, logging, validation

Integration:
- api_server.py - Flask REST API
- wordpress-plugin/ - WordPress plugin
- cli.py - Command-line interface

Documentation:
- README.md - Main documentation
- WORDPRESS_INTEGRATION.md - WordPress setup
- MIGRATION.md - Migration guide
- REFACTORING_SUMMARY.md - Refactoring details

Co-Authored-By: Claude <noreply@anthropic.com>"

    echo -e "${GREEN}✓ Initial commit created${NC}"
fi
echo

# Step 5: Check current branch
echo "Step 5: Checking branch..."
CURRENT_BRANCH=$(git branch --show-current)
echo "Current branch: $CURRENT_BRANCH"

if [ "$CURRENT_BRANCH" != "main" ]; then
    read -p "Rename branch to 'main'? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git branch -m main
        echo -e "${GREEN}✓ Branch renamed to 'main'${NC}"
    fi
fi
echo

# Step 6: Check for remote
echo "Step 6: Checking for remote repository..."
if git remote get-url origin >/dev/null 2>&1; then
    REMOTE_URL=$(git remote get-url origin)
    echo -e "${GREEN}✓ Remote 'origin' exists${NC}"
    echo "  URL: $REMOTE_URL"

    read -p "Push to remote? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Pushing to remote..."
        git push -u origin main
        echo -e "${GREEN}✓ Pushed to remote${NC}"
    fi
else
    echo -e "${YELLOW}⚠ No remote repository configured${NC}"
    echo
    echo "To connect to GitHub:"
    echo "  1. Create a new repository on GitHub (https://github.com/new)"
    echo "     - Repository name: persona-analysis"
    echo "     - Description: AI-powered persona generation and analysis"
    echo "     - Keep it Public or Private"
    echo "     - DO NOT initialize with README (we already have one)"
    echo
    echo "  2. Then run these commands:"
    echo
    echo "     git remote add origin https://github.com/YOUR_USERNAME/persona-analysis.git"
    echo "     git push -u origin main"
    echo
    echo "  Or if you prefer SSH:"
    echo
    echo "     git remote add origin git@github.com:YOUR_USERNAME/persona-analysis.git"
    echo "     git push -u origin main"
    echo
fi

# Step 7: Summary
echo
echo "=========================================="
echo "Setup Summary"
echo "=========================================="
echo
echo "Git Status:"
git log --oneline -1 2>/dev/null || echo "No commits yet"
echo
echo "Files tracked: $(git ls-files | wc -l)"
echo "Branch: $(git branch --show-current)"
echo
if git remote get-url origin >/dev/null 2>&1; then
    echo "Remote: $(git remote get-url origin)"
else
    echo "Remote: Not configured"
fi
echo

echo "=========================================="
echo "Next Steps"
echo "=========================================="
echo
echo "1. Create GitHub repository:"
echo "   → Go to: https://github.com/new"
echo "   → Name: persona-analysis"
echo "   → Public/Private: Your choice"
echo "   → DO NOT initialize with README"
echo
echo "2. Add remote and push:"
echo "   → git remote add origin https://github.com/YOUR_USERNAME/persona-analysis.git"
echo "   → git push -u origin main"
echo
echo "3. Common Git commands:"
echo "   → git status              # Check status"
echo "   → git add .               # Stage changes"
echo "   → git commit -m \"msg\"    # Commit changes"
echo "   → git push                # Push to GitHub"
echo "   → git pull                # Pull from GitHub"
echo
echo "4. Collaboration:"
echo "   → Share GitHub URL with team"
echo "   → They can clone with: git clone <URL>"
echo
echo "See GIT_WORKFLOW.md for detailed guide"
echo

# Step 8: Create helpful Git aliases
echo "=========================================="
echo "Bonus: Helpful Git Aliases"
echo "=========================================="
echo
read -p "Install helpful Git aliases? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    git config --global alias.st status
    git config --global alias.co checkout
    git config --global alias.br branch
    git config --global alias.ci commit
    git config --global alias.unstage 'reset HEAD --'
    git config --global alias.last 'log -1 HEAD'
    git config --global alias.lg "log --graph --oneline --decorate --all"

    echo -e "${GREEN}✓ Git aliases installed${NC}"
    echo
    echo "Available aliases:"
    echo "  git st          → git status"
    echo "  git co          → git checkout"
    echo "  git br          → git branch"
    echo "  git ci          → git commit"
    echo "  git unstage     → git reset HEAD --"
    echo "  git last        → git log -1 HEAD"
    echo "  git lg          → pretty log graph"
fi

echo
echo "=========================================="
echo "Setup Complete! 🎉"
echo "=========================================="
