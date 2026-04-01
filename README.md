# Resume Extractor (Python + NLP/Regex)
No AI API needed. No credit card. 100% free.
Uses Python regex + NLP patterns to extract resume data.

---

## What It Extracts
File Name | Full Name | Email | Phone | Location | Current Title |
Current Company | Skills | Education | Certifications | Languages | Summary

Shows "Not Found" for any field not detected.

---

## Step 1: Run Locally (Test First)

### Install Python (if not installed)
- Download from: https://python.org/downloads
- Install version 3.9 or higher
- Check: open terminal → type `python --version`

### Set up and run
```bash
# 1. Unzip the downloaded file
cd resume-extractor-python

# 2. Create a virtual environment (optional but recommended)
python -m venv venv

# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Open browser: http://localhost:5000
Upload a resume — test it works!

---

## Step 2: Create GitHub Account & Push Code

### Create GitHub account (free)
1. Go to https://github.com → Sign Up
2. Choose free plan

### Install Git (if not installed)
- Download: https://git-scm.com/downloads
- Install with default settings
- Verify: open terminal → `git --version`

### Create new repo on GitHub
1. Go to https://github.com/new
2. Name: `resume-extractor`
3. Set to **Private**
4. Do NOT check "Add README" (we already have files)
5. Click **Create repository**

### Push your code
Open terminal in your project folder:
```bash
git init
git add .
git commit -m "Resume extractor - Python version"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/resume-extractor.git
git push -u origin main
```
Enter your GitHub username and password when asked.

---

## Step 3: Deploy on Vercel (Free)

### Create Vercel account
1. Go to https://vercel.com
2. Click **Sign Up**
3. Choose **Continue with GitHub** (easiest option)
4. Allow access

### Deploy the project
1. On Vercel dashboard → click **"Add New Project"**
2. Find your `resume-extractor` repo → click **"Import"**
3. **IMPORTANT**: Under "Framework Preset" select **"Other"**
4. Leave all other settings as default
5. Click **"Deploy"**
6. Wait 2-3 minutes

### Your app is live!
You'll get a URL like: https://resume-extractor-abc.vercel.app

---

## How to Use the App

1. Open the Vercel URL
2. Click the upload area to select resume files (PDF or DOCX)
3. You can select MULTIPLE files at once
4. Click **"Extract Resumes"** button
5. Wait for the progress bar to complete
6. See all extracted data in the table below
7. Click **"Download Excel"** to save

### Adding more resumes
- Upload more files → click Extract → they get ADDED to existing results
- Click "Download Excel" again to get all records

---

## Troubleshooting

**"Module not found" error when running locally**
→ Run `pip install -r requirements.txt` again

**PDF shows all "Not Found"**
→ Your PDF may be scanned/image-based. Use text-based PDFs.

**Vercel deployment fails**
→ Make sure `vercel.json` and `requirements.txt` are in the root folder
→ Double-check Python version is 3.9+

**App works locally but fails on Vercel**
→ Check Vercel deployment logs: click your project → "Deployments" → click the deployment → "Functions" tab

---

## Project Structure
```
resume-extractor-python/
├── app.py           ← Main Flask app (all extraction logic here)
├── requirements.txt ← Python packages needed
├── vercel.json      ← Vercel deployment config
├── .gitignore       ← Files Git should ignore
└── README.md        ← This file
```

## Extraction Methods Used
- **Name**: Line analysis (first short line with 2-4 words, title case, no numbers)
- **Email**: Regex pattern matching standard email format
- **Phone**: Regex for Indian (+91) and international phone formats
- **Location**: Keyword matching against 50+ Indian cities and states
- **Title**: Keyword matching against 60+ job title patterns
- **Skills**: Keyword matching against 100+ technical skills list
- **Education**: Degree keyword detection + institution matching
- **Certifications**: Known certification keyword list
- **Languages**: Language name detection (with section-priority)
- **Summary**: Section header detection + paragraph extraction
