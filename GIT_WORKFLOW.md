# Git & GitHub Workflow Guide

Complete guide for version control and collaboration on the Persona Analysis System.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Initial Setup](#initial-setup)
3. [Daily Workflow](#daily-workflow)
4. [Collaboration](#collaboration)
5. [Branch Strategy](#branch-strategy)
6. [Common Tasks](#common-tasks)
7. [Troubleshooting](#troubleshooting)

---

## Quick Start

### For Project Owner (First Time Setup)

```bash
# 1. Run the setup script
./github-setup.sh

# 2. Create GitHub repository at https://github.com/new
#    Name: persona-analysis
#    Description: AI-powered persona generation and analysis
#    Public or Private: Your choice
#    DO NOT initialize with README

# 3. Add remote and push
git remote add origin https://github.com/YOUR_USERNAME/persona-analysis.git
git push -u origin main
```

### For Collaborators

```bash
# Clone the repository
git clone https://github.com/USERNAME/persona-analysis.git
cd persona-analysis

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp config/.env.example config/.env
# Edit config/.env with your API keys

# Start working!
```

---

## Initial Setup

### 1. Install Git

**Windows:**
- Download from https://git-scm.com/downloads
- Or use: `winget install Git.Git`

**macOS:**
```bash
brew install git
```

**Linux:**
```bash
sudo apt install git  # Debian/Ubuntu
sudo yum install git  # CentOS/RHEL
```

### 2. Configure Git

```bash
# Set your identity (required)
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Optional: Set default branch name
git config --global init.defaultBranch main

# Optional: Set default editor
git config --global core.editor "code --wait"  # VS Code
```

### 3. Set Up SSH Keys (Recommended)

**Why?** Avoids entering password on every push.

```bash
# Generate SSH key
ssh-keygen -t ed25519 -C "your.email@example.com"

# Start SSH agent
eval "$(ssh-agent -s)"

# Add key to agent
ssh-add ~/.ssh/id_ed25519

# Copy public key
cat ~/.ssh/id_ed25519.pub
```

Then:
1. Go to GitHub Settings → SSH and GPG keys
2. Click "New SSH key"
3. Paste the public key
4. Save

Now use SSH URLs: `git@github.com:username/repo.git`

---

## Daily Workflow

### Basic Cycle: Edit → Stage → Commit → Push

```bash
# 1. Check status
git status

# 2. See what changed
git diff

# 3. Stage changes
git add file1.py file2.py     # Specific files
git add src/                   # Entire directory
git add .                      # Everything

# 4. Commit with message
git commit -m "Add profile generation feature"

# 5. Push to GitHub
git push
```

### Commit Message Best Practices

**Good:**
```
Add parallel processing for LLM analysis

- Implement ThreadPoolExecutor for concurrent calls
- Add max_workers configuration parameter
- Update documentation with performance metrics

Improves analysis speed by 5x for large datasets.
```

**Bad:**
```
fixed stuff
```

**Format:**
```
<type>: <short summary>

<detailed description>

<optional footer>
```

**Types:**
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation
- `refactor:` Code refactoring
- `test:` Adding tests
- `chore:` Maintenance

---

## Collaboration

### Adding Collaborators

**Owner:**
1. Go to GitHub repo → Settings → Collaborators
2. Click "Add people"
3. Enter GitHub username
4. Choose access level (Write/Admin)

**Collaborator:**
1. Accept invitation email
2. Clone repository
3. Start contributing

### Pull Requests (Recommended for Teams)

**1. Create Feature Branch**
```bash
git checkout -b feature/new-clustering-algorithm
```

**2. Make Changes and Commit**
```bash
# Make your changes
git add .
git commit -m "feat: implement DBSCAN clustering algorithm"
```

**3. Push Branch**
```bash
git push -u origin feature/new-clustering-algorithm
```

**4. Create Pull Request on GitHub**
1. Go to repository on GitHub
2. Click "Pull requests" → "New pull request"
3. Select your branch
4. Add description
5. Request reviewers
6. Create pull request

**5. Review and Merge**
- Team reviews code
- Discuss changes
- Merge when approved

**6. Clean Up**
```bash
git checkout main
git pull
git branch -d feature/new-clustering-algorithm
```

---

## Branch Strategy

### Simple Strategy (Small Teams)

```
main
  ↓
  Always production-ready
  Direct commits for small changes
```

### Feature Branch Strategy (Recommended)

```
main
  ├── feature/llm-improvements
  ├── feature/wordpress-widget
  └── bugfix/cluster-calculation
```

**Workflow:**
```bash
# Create feature branch
git checkout -b feature/my-feature

# Work on feature
git add .
git commit -m "feat: add my feature"

# Keep updated with main
git checkout main
git pull
git checkout feature/my-feature
git merge main

# Push and create PR
git push -u origin feature/my-feature
```

### Gitflow (Large Teams)

```
main          → Production releases
  ↓
develop       → Integration branch
  ├── feature/x
  ├── feature/y
  └── hotfix/z
```

---

## Common Tasks

### Viewing History

```bash
# View commit log
git log

# Pretty log with graph
git log --graph --oneline --decorate --all

# Search commits
git log --grep="clustering"

# View file history
git log --follow src/llm_analyzer.py
```

### Undoing Changes

**Discard uncommitted changes:**
```bash
git restore file.py              # Discard changes in file
git restore .                    # Discard all changes
```

**Unstage files:**
```bash
git restore --staged file.py     # Unstage file
git reset HEAD                   # Unstage all
```

**Undo last commit (keep changes):**
```bash
git reset --soft HEAD~1
```

**Undo last commit (discard changes):**
```bash
git reset --hard HEAD~1
```

**Revert a commit (safe for shared branches):**
```bash
git revert abc123def
```

### Working with Branches

```bash
# List branches
git branch                    # Local branches
git branch -a                 # All branches

# Create branch
git branch feature/new-thing

# Switch branch
git checkout feature/new-thing
# Or in one command:
git checkout -b feature/new-thing

# Delete branch
git branch -d feature/old-thing     # Safe delete
git branch -D feature/old-thing     # Force delete

# Rename branch
git branch -m old-name new-name
```

### Syncing with Remote

```bash
# Fetch changes (don't apply)
git fetch origin

# Pull changes (fetch + merge)
git pull

# Pull with rebase (cleaner history)
git pull --rebase

# Push changes
git push

# Push new branch
git push -u origin feature/new-branch

# Delete remote branch
git push origin --delete feature/old-branch
```

### Stashing Changes

```bash
# Save work in progress
git stash

# List stashes
git stash list

# Apply stash
git stash pop                # Apply and remove
git stash apply              # Apply and keep

# Stash with message
git stash save "WIP: refactoring clustering"
```

### Tagging Releases

```bash
# Create tag
git tag v1.0.0

# Create annotated tag (recommended)
git tag -a v1.0.0 -m "Release version 1.0.0"

# Push tag
git push origin v1.0.0

# Push all tags
git push --tags

# List tags
git tag
```

---

## Troubleshooting

### Merge Conflicts

**Scenario:** Git can't automatically merge changes.

```bash
# During merge/pull
Auto-merging src/llm_analyzer.py
CONFLICT (content): Merge conflict in src/llm_analyzer.py
Automatic merge failed; fix conflicts and then commit the result.
```

**Solution:**
1. Open conflicted file
2. Look for conflict markers:
```python
<<<<<<< HEAD
# Your changes
def analyze(data):
    return process_v2(data)
=======
# Their changes
def analyze(data):
    return process_v1(data)
>>>>>>> feature/improvements
```

3. Choose which version to keep or combine
4. Remove conflict markers
5. Stage and commit:
```bash
git add src/llm_analyzer.py
git commit -m "Merge: resolve conflict in analyze function"
```

### Accidentally Committed Secrets

**⚠️ DANGER:** Secrets (API keys) in Git history

**Solution:**
```bash
# 1. Remove from current commit
git reset HEAD~1
# Edit file, remove secret
git add .
git commit -m "Fix: remove API key"

# 2. If already pushed (requires force push)
git push --force origin main

# 3. For old commits, use BFG or filter-branch
# See: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
```

**Prevention:** Always use `.env` files (gitignored)

### Detached HEAD State

```bash
# You see: HEAD detached at abc123

# To fix, create a branch
git checkout -b temp-branch
git checkout main
git merge temp-branch
```

### Can't Pull Due to Local Changes

```bash
# Option 1: Stash changes
git stash
git pull
git stash pop

# Option 2: Commit changes first
git add .
git commit -m "WIP"
git pull

# Option 3: Discard local changes
git reset --hard origin/main
```

### Wrong Branch

```bash
# Made commits on main instead of feature branch

# 1. Create feature branch (keeps commits)
git branch feature/my-work

# 2. Reset main to match remote
git reset --hard origin/main

# 3. Switch to feature branch
git checkout feature/my-work
```

---

## GitHub-Specific Features

### GitHub Issues

Track bugs and features:

```bash
# Reference in commit
git commit -m "fix: resolve memory leak

Closes #42"
```

### GitHub Actions

Automate testing (create `.github/workflows/test.yml`):

```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
      - run: pip install -r requirements.txt
      - run: pytest
```

### GitHub Pages

Host documentation:
1. Create `docs/` directory
2. Settings → Pages → Source: main → /docs
3. Access at: https://username.github.io/persona-analysis

---

## Best Practices

### Do's ✅

- **Commit often** - Small, focused commits
- **Write good messages** - Explain why, not just what
- **Pull before push** - Stay synchronized
- **Use branches** - Keep main stable
- **Review code** - Use pull requests
- **Test before commit** - Don't break main
- **Use .gitignore** - Don't commit secrets/outputs

### Don'ts ❌

- **Don't commit secrets** - Use .env files
- **Don't force push** to shared branches
- **Don't commit large files** - Use Git LFS if needed
- **Don't commit outputs** - data/, logs/, output/
- **Don't rewrite public history** - Others may depend on it

---

## Useful Git Aliases

Add to `~/.gitconfig`:

```ini
[alias]
    st = status
    co = checkout
    br = branch
    ci = commit
    unstage = reset HEAD --
    last = log -1 HEAD
    lg = log --graph --oneline --decorate --all
    undo = reset --soft HEAD~1
```

Usage: `git st` instead of `git status`

---

## Quick Reference Card

```bash
# Setup
git init                      # Initialize repository
git clone <url>               # Clone repository

# Status
git status                    # Check status
git diff                      # View changes
git log                       # View history

# Basic workflow
git add <file>                # Stage changes
git commit -m "message"       # Commit
git push                      # Push to remote
git pull                      # Pull from remote

# Branches
git branch                    # List branches
git checkout -b <branch>      # Create and switch
git merge <branch>            # Merge branch
git branch -d <branch>        # Delete branch

# Undo
git restore <file>            # Discard changes
git reset HEAD~1              # Undo last commit
git revert <commit>           # Revert commit

# Remote
git remote -v                 # List remotes
git remote add origin <url>   # Add remote
git fetch                     # Fetch changes
git pull                      # Pull changes
```

---

## Additional Resources

- **Git Documentation:** https://git-scm.com/doc
- **GitHub Guides:** https://guides.github.com
- **Git Cheat Sheet:** https://education.github.com/git-cheat-sheet-education.pdf
- **Interactive Tutorial:** https://learngitbranching.js.org
- **Pro Git Book (Free):** https://git-scm.com/book

---

## Getting Help

```bash
# Get help for any command
git help <command>
git <command> --help

# Examples
git help commit
git push --help
```

---

## Project-Specific Workflow

### Making Changes to Persona Analysis

1. **Pull latest changes:**
   ```bash
   git pull
   ```

2. **Create feature branch:**
   ```bash
   git checkout -b feature/improve-clustering
   ```

3. **Make changes and test:**
   ```bash
   # Edit files
   python cli.py pipeline --limit 10  # Test
   ```

4. **Commit changes:**
   ```bash
   git add .
   git commit -m "feat: improve clustering algorithm

   - Add silhouette score optimization
   - Update cluster visualization
   - Add performance benchmarks

   Improves cluster quality by 15%"
   ```

5. **Push and create PR:**
   ```bash
   git push -u origin feature/improve-clustering
   ```

6. **On GitHub:** Create Pull Request

7. **After merge:**
   ```bash
   git checkout main
   git pull
   git branch -d feature/improve-clustering
   ```

---

**Need Help?** Open an issue on GitHub or check the resources above!
