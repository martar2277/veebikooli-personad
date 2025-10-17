# Push to GitHub - Step-by-Step Commands

Follow these exact steps to get your codebase on GitHub.

## Prerequisites Check

Before starting, verify:

```bash
# Check you're in the right directory
pwd
# Should show: /mnt/c/Users/marti/Documents/projects/personas

# Check Git is initialized
git status
# Should show: "On branch main" (not "fatal: not a git repository")
```

✅ If both work, you're ready!

---

## Step 1: Configure Git User (One-Time Setup)

**Check if already configured:**
```bash
git config --global user.name
git config --global user.email
```

**If empty, configure now:**
```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

Replace with your actual name and email (the email should match your GitHub account).

---

## Step 2: Make Initial Commit

```bash
# Check what will be committed
git status

# Add all files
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
- Comprehensive documentation"
```

**Expected output:**
```
[main (root-commit) abc1234] Initial commit: Persona Analysis System v1.0.0
 27 files changed, 3500 insertions(+)
 create mode 100644 .gitignore
 create mode 100644 README.md
 ...
```

---

## Step 3: Create GitHub Repository

### Option A: Using Web Browser (Easier)

1. **Go to GitHub:**
   - Open browser: https://github.com/new
   - (Log in if needed)

2. **Fill in the form:**
   ```
   Repository name: persona-analysis
   Description: AI-powered persona generation, analysis, and clustering
   Public or Private: [Your choice]

   ☐ DO NOT check "Add a README file"
   ☐ DO NOT check "Add .gitignore"
   ☐ DO NOT check "Choose a license"
   ```

3. **Click "Create repository"**

4. **GitHub will show you commands - IGNORE THEM**
   (We'll use our own commands below)

### Option B: Using GitHub CLI (Advanced)

If you have `gh` CLI installed:
```bash
gh repo create persona-analysis --public --source=. --remote=origin --push
```

---

## Step 4: Connect to GitHub

**Copy this command and replace YOUR_USERNAME:**

### Using HTTPS (Easier - Recommended):
```bash
git remote add origin https://github.com/YOUR_USERNAME/persona-analysis.git
```

**Example:**
```bash
# If your GitHub username is "john-doe"
git remote add origin https://github.com/john-doe/persona-analysis.git
```

### Or Using SSH (No password needed after setup):
```bash
git remote add origin git@github.com:YOUR_USERNAME/persona-analysis.git
```

**Verify it worked:**
```bash
git remote -v
```

**Expected output:**
```
origin  https://github.com/YOUR_USERNAME/persona-analysis.git (fetch)
origin  https://github.com/YOUR_USERNAME/persona-analysis.git (push)
```

---

## Step 5: Push to GitHub

```bash
git push -u origin main
```

**What this does:**
- `git push` = Upload your code
- `-u origin main` = Set upstream tracking (only needed first time)
- Future pushes will just be: `git push`

**Expected output:**
```
Enumerating objects: 45, done.
Counting objects: 100% (45/45), done.
Delta compression using up to 8 threads
Compressing objects: 100% (38/38), done.
Writing objects: 100% (45/45), 85.23 KiB | 4.26 MiB/s, done.
Total 45 (delta 5), reused 0 (delta 0), pack-reused 0
remote: Resolving deltas: 100% (5/5), done.
To https://github.com/YOUR_USERNAME/persona-analysis.git
 * [new branch]      main -> main
Branch 'main' set up to track remote branch 'main' from 'origin'.
```

✅ **Success!** Your code is now on GitHub!

---

## Step 6: Verify on GitHub

1. **Open your browser:**
   ```
   https://github.com/YOUR_USERNAME/persona-analysis
   ```

2. **You should see:**
   - ✅ Your README.md displayed
   - ✅ All your files listed
   - ✅ "27 commits" or similar
   - ✅ Green "Code" button

---

## Troubleshooting

### Error: "Author identity unknown"

```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
# Then try commit again
```

### Error: "remote origin already exists"

```bash
# Remove old remote
git remote remove origin

# Add new one
git remote add origin https://github.com/YOUR_USERNAME/persona-analysis.git
```

### Error: "failed to push some refs"

This means the remote has commits you don't have locally.

```bash
# Pull first (if someone else pushed)
git pull origin main --rebase

# Then push
git push -u origin main
```

### Error: "Permission denied (publickey)"

You're using SSH but don't have keys set up.

**Solution 1: Use HTTPS instead**
```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/persona-analysis.git
git push -u origin main
```

**Solution 2: Set up SSH keys**
See: https://docs.github.com/en/authentication/connecting-to-github-with-ssh

### Error: "Support for password authentication was removed"

GitHub no longer accepts passwords. You need a Personal Access Token.

**Get a token:**
1. Go to: https://github.com/settings/tokens
2. Click "Generate new token" → "Classic"
3. Select scopes: `repo` (all checkboxes)
4. Click "Generate token"
5. **Copy the token** (you won't see it again!)

**Use it as password:**
```bash
git push -u origin main
# Username: YOUR_USERNAME
# Password: paste_your_token_here
```

---

## Quick Reference - All Commands in Order

```bash
# 1. Configure Git (once)
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# 2. Make initial commit
git add .
git commit -m "Initial commit: Persona Analysis System v1.0.0"

# 3. Create repo on GitHub (via web browser)
# https://github.com/new

# 4. Connect to GitHub
git remote add origin https://github.com/YOUR_USERNAME/persona-analysis.git

# 5. Push
git push -u origin main

# 6. Verify
# https://github.com/YOUR_USERNAME/persona-analysis
```

---

## After First Push - Daily Workflow

Once set up, future changes are simple:

```bash
# Make changes to files...

# Check what changed
git status

# Stage changes
git add .

# Commit
git commit -m "Add new feature"

# Push to GitHub
git push
```

---

## Share Your Repository

Once on GitHub, share the URL with your team:
```
https://github.com/YOUR_USERNAME/persona-analysis
```

They can clone it with:
```bash
git clone https://github.com/YOUR_USERNAME/persona-analysis.git
```

---

## Next Steps After Pushing

1. ✅ **Add description** - On GitHub repo page, click "⚙️ Settings" → add description
2. ✅ **Add topics** - Click "⚙️" next to About → add tags like `ai`, `python`, `clustering`
3. ✅ **Enable GitHub Pages** - Settings → Pages → Source: main → /docs (optional)
4. ✅ **Invite collaborators** - Settings → Collaborators → Add people
5. ✅ **Set up branch protection** - Settings → Branches → Add rule for `main`

---

**Questions?** See GIT_WORKFLOW.md for detailed Git guide!
