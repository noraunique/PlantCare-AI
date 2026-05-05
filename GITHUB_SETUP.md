# 🚀 GitHub Setup Guide for PlantCare AI

## 📋 Prerequisites
- Git installed on your system
- GitHub account
- Command line / terminal access

## 🔧 Step 1: Install Git (if not installed)

### Windows:
```bash
# Download Git from: https://git-scm.com/download/win
# OR use winget (Windows 10+)
winget install --id Git.Git -e --source winget

# Verify installation
git --version
```

### macOS:
```bash
# Install with Homebrew
brew install git

# Verify installation
git --version
```

### Linux:
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install git

# Verify installation
git --version
```

## 🚀 Step 2: Configure Git
```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

## 📦 Step 3: Initialize Repository
```bash
cd "c:\Users\- AI Computers -\Desktop\PlantCare AI"
git init
```

## 📁 Step 4: Add Files to Git
```bash
git add .
git status  # Verify files are staged
```

## 📝 Step 5: Create Initial Commit
```bash
git commit -m "Initial commit: PlantCare AI chatbot with voice recognition and NLP"
```

## 🌐 Step 6: Create GitHub Repository

1. Go to https://github.com
2. Click "New repository"
3. Repository name: `PlantCare-AI`
4. Description: `Advanced PlantCare AI chatbot with voice recognition, NLP, and SQLite database`
5. Set to Public or Private
6. Click "Create repository"

## 🔗 Step 7: Connect Local to GitHub

### Option A: HTTPS (Recommended)
```bash
git remote add origin https://github.com/YOUR_USERNAME/PlantCare-AI.git
git branch -M main
git push -u origin main
```

### Option B: SSH (Setup Required)
```bash
# Generate SSH key (if you don't have one)
ssh-keygen -t ed25519 -C "your.email@example.com"

# Add SSH key to GitHub account
# Copy: cat ~/.ssh/id_ed25519.pub
# Paste in GitHub > Settings > SSH and GPG keys

# Use SSH URL
git remote add origin git@github.com:YOUR_USERNAME/PlantCare-AI.git
git branch -M main
git push -u origin main
```

## 📊 Step 8: Verify Upload
- Visit your GitHub repository
- Verify all files are present
- Check that README.md, app.py, database.py, etc. are uploaded

## 🔄 Step 9: Future Updates
```bash
# Make changes to files
git add .
git commit -m "Your commit message"
git push
```

## 📁 Project Structure
```
PlantCare-AI/
├── app.py              # Flask main application
├── database.py          # Database operations
├── nlp_engine.py       # NLP processing
├── requirements.txt     # Python dependencies
├── README.md           # Project documentation
├── .gitignore         # Git ignore rules
├── static/            # Static files
│   ├── script.js       # Frontend JavaScript
│   └── style.css       # CSS styling
└── templates/         # HTML templates
    └── index.html      # Chat interface
```

## 🌟 Features to Highlight in GitHub README
- ✅ Voice recognition with press-and-hold functionality
- ✅ Advanced NLP with intent detection
- ✅ 100+ pre-loaded Q&A pairs
- ✅ SQLite database with plants, diseases, FAQs
- ✅ Self-learning capabilities
- ✅ Mobile-responsive design
- ✅ Emoji support and suggestions

## 🚨 Common Issues & Solutions

### Issue: "git: command not found"
**Solution**: Install Git first (Step 1)

### Issue: "Permission denied (publickey)"
**Solution**: Use HTTPS instead of SSH, or set up SSH keys properly

### Issue: "remote origin already exists"
**Solution**: `git remote remove origin` then add again

### Issue: "Push rejected"
**Solution**: `git pull origin main` first, then push

## 📞 Support
- GitHub Documentation: https://docs.github.com
- Git Documentation: https://git-scm.com/doc
