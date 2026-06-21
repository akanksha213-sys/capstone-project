# Deployment Guide

This manual provides instructions for deploying and running the **AI-Powered Marketing Campaign Analyzer** dashboard across local setups, Streamlit Cloud workspaces, and GitHub repositories.

---

## 💻 Local Development Setup

Follow these steps to configure and run the application on your local machine.

### Prerequisites
- Python 3.9, 3.10, or 3.11 installed.
- Git installed.

### Installation Steps

1. **Clone the Repository:**
   ```bash
   git clone https://github.com/yourusername/ai-marketing-campaign-analyzer.git
   cd ai-marketing-campaign-analyzer
   ```

2. **Configure Virtual Environment:**
   - **On Windows (PowerShell/CMD):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\activate
     ```
   - **On MacOS/Linux (Terminal):**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install Dependencies:**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Launch the Streamlit Server:**
   ```bash
   streamlit run app.py
   ```
   *The dashboard will automatically open in a new tab at `http://localhost:8501/`.*

---

## ☁️ Streamlit Cloud Deployment

Streamlit Cloud provides a free hosting environment to publish and share Streamlit dashboards directly from GitHub.

### Step-by-Step Publishing

1. **Push Code to GitHub:**
   - Ensure all changes are committed and pushed to a public or private GitHub repository.

2. **Sign In to Streamlit Community Cloud:**
   - Visit [share.streamlit.io](https://share.streamlit.io/) and click **Sign in with GitHub**.

3. **Deploy a New App:**
   - Click the **New app** button.
   - Select the repository containing this project.
   - Specify the branch name (e.g. `main` or `master`).
   - Enter `app.py` as the **Main file path**.
   - Click **Deploy!**

4. **Add Custom Configurations (Optional):**
   - If you want to use custom secrets, go to the application settings panel on Streamlit Cloud, choose the **Secrets** section, and add your parameters in TOML format.

*Your app will build dependencies listed in `requirements.txt` and launch in less than 2 minutes.*

---

## 🐙 GitHub Publishing Steps

Prepare your repository to maximize visibility and showcase software engineering quality to recruiters.

### Clean the Directory
Ensure no local cache folders, scratch scripts, or reports are tracked by checking status:
```bash
git status
```
*Verify that `.gitignore` successfully excludes `__pycache__/`, `venv/`, `scratch/`, and `reports/` output files.*

### Push to GitHub
Create the repository online and initialize it locally:
```bash
git init
git add .
git commit -m "feat: initial commit with modular multipage refactoring"
git branch -M main
git remote add origin https://github.com/yourusername/ai-marketing-campaign-analyzer.git
git push -u origin main
```

### Optimize Repository Presentation
- **Title**: `AI-Powered Marketing Campaign Analyzer`
- **Description**: Add a professional description (see the recruiter summary in the README).
- **Topics**: Add relevant tags (e.g., `streamlit`, `business-intelligence`, `data-analytics`, `marketing-analytics`, `python`, `data-science`).
- **README**: Ensure the `README.md` is featured on the repository landing page.
- **Link**: Place the active Streamlit Cloud app URL inside the repository's **Website** description box.
