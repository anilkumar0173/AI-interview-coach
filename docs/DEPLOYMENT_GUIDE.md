# AI Interview Coach - Deployment and GitHub Guide

## 1. Overview

This guide explains how to publish the AI Interview Coach source code to GitHub and deploy it with Streamlit Community Cloud.

- GitHub repository: https://github.com/anilkumar0173/AI-interview-coach
- Application entry point: `app.py`
- Main interview logic: `coach_engine.py`
- Dependencies: `requirements.txt`
- Required secret: `GEMINI_API_KEY`

Do not commit `.env`, virtual environments, API keys, or Python cache files.

## 2. Prepare the GitHub Repository

The repository should contain at least:

```text
app.py
coach_engine.py
requirements.txt
README.md
.gitignore
docs/
.agents/skills/ai-interview-coach/SKILL.md
```

Recommended repository settings:

1. Set the default branch to `main`.
2. Keep the repository public if Streamlit Community Cloud uses the free public-app plan.
3. Enable branch protection for `main` if desired.
4. Never enable the API-key value in repository variables or committed files.

## 3. Configure Git

Run these commands from the project directory:

```powershell
cd D:\Bosscoder\ai-interview-coach\ai-interview-coach
git remote set-url origin https://github.com/anilkumar0173/AI-interview-coach.git
git remote -v
```

Configure the GitHub identity if Git reports missing author details:

```powershell
git config user.name "Anil Kumar"
git config user.email "your-github-email@example.com"
```

## 4. Verify Secret and Cache Exclusions

The `.gitignore` must contain:

```gitignore
.env
.venv/
venv/
__pycache__/
*.py[cod]
```

Before committing, check for secrets:

```powershell
git grep -n "GEMINI_API_KEY=" -- ':!docs/*' ':!README.md'
```

Only a placeholder or `.env` loading code should appear. Never place a real key in source, documentation, or Git history.

## 5. Commit and Push

Review the files to be committed:

```powershell
git status
git diff --stat
```

Stage the project files:

```powershell
git add app.py coach_engine.py requirements.txt README.md .gitignore docs .agents
git add -u
```

Create the commit:

```powershell
git diff --cached --stat
git commit -m "Add AI Interview Coach documentation and deployment support"
```

Push to GitHub:

```powershell
git push -u origin main
```

If GitHub prompts for credentials, use GitHub authentication through your browser or a Git credential manager. A GitHub account password is not accepted for HTTPS Git pushes; use a signed-in credential or fine-grained personal access token.

## 6. Deploy on Streamlit Community Cloud

1. Sign in at https://share.streamlit.io/.
2. Select **Create app**.
3. Choose repository `anilkumar0173/AI-interview-coach`.
4. Select branch `main`.
5. Set main file path to `app.py`.
6. Open **Advanced settings** and confirm the Python version is compatible with the application dependencies.
7. Add the app secret:

   ```toml
   GEMINI_API_KEY = "your_gemini_api_key"
   ```

8. Deploy the app.

The sidebar also accepts an API key, but server-side deployment is safer when the key is stored as a Streamlit secret.

## 7. Alternative: Read the Key from Environment Variables

For a local deployment, create `.env`:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
```

Do not add `.env` to Git. The application loads it using `python-dotenv`.

For Streamlit Cloud, use the Streamlit secret named `GEMINI_API_KEY`. The current code also supports reading the key from `GEMINI_API_KEY` in the process environment.

## 8. Pre-Deployment Validation

Run locally from the project directory:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m compileall app.py coach_engine.py
python -c "import app, coach_engine; print('Imports OK')"
streamlit run app.py
```

Before deployment, verify:

- the app starts without an API key input check hiding import errors
- `GEMINI_API_KEY` is available
- Question 1 appears
- candidate answers pass safety or show a refusal
- the score card updates after a valid answer
- Question 3 closes the interview
- the overall summary calculates `PASS` or `FAIL`

## 9. Streamlit Cloud Deployment Troubleshooting

### Module not found

Confirm the missing package is in `requirements.txt`, then push the manifest update and reboot the app.

### API key missing

Confirm the Streamlit secret name is exactly `GEMINI_API_KEY`. Also confirm the app has rebooted after adding or changing secrets.

### Gemini server unavailable

The application retries temporary Gemini server errors. Check Gemini API status and API quota. Wait briefly and restart or resubmit the answer.

### Invalid or unavailable model

Confirm `MODEL_NAME` in `coach_engine.py` is a model available to the API key and Gemini SDK configuration.

### Wrong repository

Use:

```powershell
git remote -v
```

The `origin` fetch and push URLs should point to:

```text
https://github.com/anilkumar0173/AI-interview-coach.git
```

## 10. Post-Deployment Checks

Open the deployed URL and test the full three-question flow:

1. Select a role.
2. Enter or configure the Gemini key.
3. Start the interview.
4. Submit three genuine answers.
5. Confirm scorecards appear.
6. Confirm no fourth question appears.
7. Confirm the final pass/fail summary appears.

Record the deployed URL in `README.md` after the first successful deployment.
