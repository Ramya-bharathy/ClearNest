# GitHub Setup and Submission

## 1. One-time Git setup (PowerShell)

```powershell
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

## 2. Create the repository

1. On github.com click **New repository**, name it `clearnest`, keep it empty (no README/.gitignore), choose Public (or Private and invite the reviewer).
2. In the project root:

```powershell
git init
git add .
git status        # CHECK: .env, venv, node_modules and uploads images must NOT be listed
git commit -m "ClearNest: initial full-stack AI complaint tracker"
git branch -M main
git remote add origin https://github.com/<your-username>/clearnest.git
git push -u origin main
```

## 3. Pre-submission checklist

- [ ] `backend\.env` is NOT in the repo (only `.env.example`). Run `git ls-files | Select-String "\.env"`.
- [ ] No real passwords or secret keys anywhere (search the code for your password).
- [ ] App runs against **MySQL** on your machine: register, login, submit complaint with photo, update status, analytics.
- [ ] `python -m pytest tests -v` passes.
- [ ] `ml\model\classifier.joblib` is committed (or the README tells reviewers to run `python train.py`).
- [ ] Look at every page in the browser, including a narrow window for mobile layout.
- [ ] README opened on GitHub renders properly.
- [ ] Demo video recorded (use `docs\DEMO_VIDEO_SCRIPT.md`), uploaded (YouTube unlisted / Drive) and linked.
- [ ] Reflection note filled in, including an honest AI-assistance disclosure.

## 4. What to submit

Repository link · demo video link · reflection note (PDF or doc) · optionally the ZIP.

## 5. If something goes wrong

- `git push` rejected → `git pull origin main --rebase` then push again.
- Accidentally committed `.env` → rotate every password in it, then remove it with `git rm --cached backend/.env`, commit and push. Deleting it in a later commit does not erase history, so change the secrets.
