# ClearNest – Demo Video Script (target 4 minutes)

Before recording: backend and frontend running, database seeded, two browser windows (or one normal + one private) so you can show resident and admin side by side. Clear old complaints or use a fresh database. Have a small photo ready.

| Time | Screen | Say / do |
|---|---|---|
| 0:00–0:20 | Login page | "This is ClearNest, a smart complaint tracker for apartments. Residents report problems; admins manage them; AI categorises and flags urgent issues." |
| 0:20–0:40 | Register | Show registration form validation (short password error), then sign in as the demo resident. |
| 0:40–1:30 | New complaint | Submit **"Lift not working"** with a photo. Show the result card: category **Lift**, confidence %, status **Open**. Mention that confidence is not a guarantee. |
| 1:30–2:00 | New complaint | Submit **"Water is leaking into the electrical panel and there are sparks"**. Show the **Urgent** flag and explain it comes from a separate Python rule engine, independent of the ML category. |
| 2:00–2:20 | Resident dashboard | Show counts, complaint list, open a complaint to show the progress bar and timeline. |
| 2:20–3:10 | Admin window | Sign in as admin. Show the list sorted by priority (urgent first), search, category and status filters. Open the urgent complaint → **Mark as In Progress** → later **Mark as Resolved** (fill resolution description and actions taken). |
| 3:10–3:30 | Resident window | Refresh: status Resolved, resolution record visible. Give a rating, then show **Request reopen**. Switch to admin and approve it; show the timeline entries. |
| 3:30–4:00 | Analytics | Show complaints by category, average resolution time, pending > 3 days, building-wise chart. Say these are calculated live from MySQL. |
| 4:00–4:20 | Terminal | Run `python -m pytest tests -v` (40 passed) and show classifier metrics from `ml\train.py`. |
| 4:20–4:30 | Close | "Limitations and future work are in the README. Thank you." |

Tips: keep your voice steady, do not read code, and mention honestly that the classifier was trained on a small dataset.
