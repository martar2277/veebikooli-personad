# Getting Started with Persona Analysis System

Quick start guide for setting up the complete system with Git, GitHub, and WordPress.

## 🎯 Choose Your Path

### Path A: Local Development Only
Just want to run it locally? → [Quick Start](#local-quick-start)

### Path B: Git Version Control
Want to track changes? → [Git Setup](#git-setup)

### Path C: GitHub Collaboration
Want to share with team? → [GitHub Setup](#github-setup)

### Path D: WordPress Integration
Want it on your website? → [WordPress Setup](#wordpress-setup)

---

## Local Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure API keys
cp config/.env.example config/.env
# Edit config/.env with your keys

# 3. Run
python cli.py pipeline --limit 10
```

✅ **Done!** Results in `output/` directory.

---

## Git Setup

Track your changes with Git:

```bash
# Automated setup (recommended)
./github-setup.sh

# Or manual setup
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
git add .
git commit -m "Initial commit"
```

✅ **Done!** Your changes are now tracked.

📖 **Learn more:** [GIT_WORKFLOW.md](GIT_WORKFLOW.md)

---

## GitHub Setup

Share your code and collaborate:

### Step 1: Create GitHub Account
→ https://github.com/signup (if you don't have one)

### Step 2: Create Repository
→ https://github.com/new

Settings:
- **Name:** `persona-analysis`
- **Description:** AI-powered persona generation and analysis  
- **Public** or **Private:** Your choice
- ☐ **DO NOT** initialize with README

### Step 3: Push Your Code

```bash
# Connect to GitHub
git remote add origin https://github.com/YOUR_USERNAME/persona-analysis.git

# Push code
git push -u origin main
```

### Step 4: Share with Team

Send them your repository URL:
```
https://github.com/YOUR_USERNAME/persona-analysis
```

They can clone with:
```bash
git clone https://github.com/YOUR_USERNAME/persona-analysis.git
```

✅ **Done!** Your code is on GitHub.

📖 **Learn more:** [GIT_WORKFLOW.md](GIT_WORKFLOW.md)

---

## WordPress Setup

Run on your WordPress homepage:

### Step 1: Start API Server

```bash
python api_server.py
```

Server runs on: http://localhost:5000

### Step 2: Install WordPress Plugin

```bash
cp -r wordpress-plugin/persona-analysis/ \
  /path/to/wordpress/wp-content/plugins/
```

### Step 3: Activate in WordPress

1. Login to WordPress admin
2. Go to **Plugins** → **Installed Plugins**
3. Find **Persona Analysis System**
4. Click **Activate**

### Step 4: Configure

1. Go to **Persona Analysis** → **Settings**
2. Set **API Server URL:** `http://localhost:5000/api`
3. Click **Test Connection**
4. Click **Save**

### Step 5: Add to Page

Edit any page and add:
```
[persona_generator]
```

✅ **Done!** Users can generate personas on your site.

📖 **Learn more:** [WORDPRESS_INTEGRATION.md](WORDPRESS_INTEGRATION.md)

---

## Complete Setup (All Features)

Want everything? Follow all steps:

1. ✅ Local development → [Local Quick Start](#local-quick-start)
2. ✅ Git tracking → [Git Setup](#git-setup)  
3. ✅ GitHub sharing → [GitHub Setup](#github-setup)
4. ✅ WordPress integration → [WordPress Setup](#wordpress-setup)

---

## Architecture Overview

```
┌─────────────────────────────────────────────┐
│          Your Local Machine                 │
│                                             │
│  ┌─────────────┐      ┌──────────────┐     │
│  │ Git Repo    │      │ Python App   │     │
│  │ (tracked)   │      │ (running)    │     │
│  └──────┬──────┘      └──────┬───────┘     │
│         │                    │             │
└─────────┼────────────────────┼─────────────┘
          │                    │
          ↓                    ↓
    ┌──────────┐        ┌──────────┐
    │  GitHub  │        │ WordPress│
    │ (cloud)  │        │  (web)   │
    └──────────┘        └──────────┘
```

---

## Project Structure

```
personas/
├── src/                    # Python modules
├── config/                 # Configuration
├── wordpress-plugin/       # WordPress plugin
├── cli.py                  # Command-line interface
├── api_server.py          # REST API server
│
├── README.md              # Main documentation
├── GIT_WORKFLOW.md        # Git guide
├── WORDPRESS_INTEGRATION.md # WordPress guide
├── GETTING_STARTED.md     # This file
│
├── github-setup.sh        # Git setup script
├── wordpress-setup.sh     # WordPress setup script
└── quickstart.sh          # Quick test script
```

---

## Common Tasks

### Daily Development

```bash
# Make changes to code
# ...

# Save snapshot
git add .
git commit -m "Add new feature"
git push
```

### Test Changes

```bash
# Quick test (10 profiles)
python cli.py pipeline --limit 10

# Full test
python cli.py pipeline
```

### Update from Team

```bash
# Get latest changes
git pull

# Resolve conflicts if any
# (see GIT_WORKFLOW.md)
```

### Deploy Updates

```bash
# Push to GitHub
git push

# Restart API server
# Reload WordPress plugin
```

---

## Documentation Index

| Document | Purpose |
|----------|---------|
| **README.md** | Main project documentation |
| **GETTING_STARTED.md** | This file - quick start |
| **GIT_WORKFLOW.md** | Complete Git guide |
| **WORDPRESS_INTEGRATION.md** | WordPress setup guide |
| **MIGRATION.md** | Migration from old script |
| **REFACTORING_SUMMARY.md** | Technical refactoring details |

---

## Support

### Automated Scripts

- **./github-setup.sh** - Set up Git & GitHub
- **./wordpress-setup.sh** - Set up WordPress integration  
- **./quickstart.sh** - Quick functionality test

### Getting Help

1. **Check documentation** - See files above
2. **Run setup scripts** - They guide you through
3. **Check troubleshooting** - In each guide
4. **Open GitHub issue** - Ask for help

---

## Next Steps

1. ✅ **Start local:** Run `./quickstart.sh`
2. ✅ **Add Git:** Run `./github-setup.sh`
3. ✅ **Push to GitHub:** Follow script prompts
4. ✅ **Add WordPress:** Run `./wordpress-setup.sh`
5. ✅ **Read docs:** Browse the .md files
6. ✅ **Customize:** Edit `config/config.yaml`

---

**Ready?** Pick your path above and get started! 🚀
