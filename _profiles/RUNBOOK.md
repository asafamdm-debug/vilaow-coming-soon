# Vilaow profiles – run book (one run, twice a day)

Questionnaire → `pro_profiles` (Supabase project `wcxexiydkxjmwedhvakb`, "vilaow-crm") →
draft page `vilaow.com/p/draft-<token>/` → owner marks **Approved** in the questionnaire sheet →
live page `vilaow.com/p/<slug>/`.

The questionnaire's Apps Script fills `pro_profiles` and keeps the sheet in sync (status, draft
link, live link, review notes, "Published on site"). This run does the writing, building and publishing.

## 0. Setup

- Attach and clone `asafamdm-debug/vilaow-coming-soon` with push access (GitHub Pages, domain www.vilaow.com).
- Read `_profiles/RULES.md` before writing any profile.
- `git config user.name "Vilaow profiles"`, `git config user.email "hello@vilaow.com"`.

## 1. What needs doing

```sql
select id, status, profession, lang, name, slug, draft_token, answers, photos, docs, profile, professional_id
from public.pro_profiles
where status in ('new', 'approved') or (status = 'rejected' and draft_url is not null)
order by created_at;
```
Nothing returned → stop, send nothing.

## 2. New submissions → draft

For each `new` row:
1. Apply the gate in RULES.md §1. If it fails:
   `update pro_profiles set status='needs_info', review_notes=<why, short> where id=…;` – no page.
2. Write the profile JSON by RULES.md (fields as in the `build.py` docstring). Slug by RULES §5
   (check `select slug from pro_profiles where slug is not null`).
3. Build the draft: copy the JSON, set `"slug": "draft-<token>"` (token = 10 random lowercase letters/digits) and `"draft": true`, then
   `python3 _profiles/build.py /tmp/<id>.json --out p --assets /p/assets`
4. Open `p/draft-<token>/index.html` with headless Chrome (desktop 1280 and phone 390 wide) to check the layout: no overflow, nothing cut, long words wrap. (Photos are on Supabase storage, which this sandbox cannot reach, so they show empty here – that is expected.) Fix the JSON if needed and rebuild.
5. Save:
   `update pro_profiles set status='drafted', slug=<slug>, draft_token=<token>, draft_url='https://www.vilaow.com/p/draft-<token>/', profile=<json without draft fields>, review_notes=<notes> where id=…;`

## 3. Approved → live

For each `approved` row:
1. Build from the stored `profile` JSON (no `draft` field): `python3 _profiles/build.py /tmp/<id>.json --out p --assets /p/assets` → `p/<slug>/`.
2. Delete the draft folder `p/draft-<draft_token>/`.
3. Save: `update pro_profiles set status='published', live_url='https://www.vilaow.com/p/<slug>/', draft_url=null, published_at=now() where id=…;`
4. CRM, when `professional_id` is set (the 45-day free trial counts from today):
   ```sql
   insert into activities (professional_id, kind, from_status, outcome, note)
   select id, 'status', status, 'joined', 'Profile live: <live_url>' from professionals where id=<pid>;
   update professionals set status='joined',
     next_call_at = now() + interval '38 days',
     next_call_reason = '45-day free trial ends ' || to_char(now() + interval '45 days', 'DD Mon YYYY') || ' – call before it ends'
   where id=<pid>;
   ```

## 4. Rejected

Delete `p/draft-<draft_token>/` and `update pro_profiles set draft_url=null where id=…;` (a live page is never removed here).

## 5. Publish and check

- `git add -A p && git commit -m "Profiles: <n> drafts, <m> live"` and push to `main`.
- Wait for GitHub Pages (about 1–2 minutes), then fetch every new URL with WebFetch and confirm it loads (name, sections).
  If a page fails, put the row back to its previous status and say so in the report.
- Never publish anything that is not an approved row, and never delete a live page in this run.

## 6. Report

If anything changed, send the owner one short push notification in Hebrew: how many drafts are ready
to check in the sheet, how many profiles went live (names), and anything that needs his attention.

## Questionnaire page
- The questionnaire professionals fill in is `questionnaire/index.html` on vilaow.com (since 4 Dec 2026). Edit it there.
- It sends answers straight to the questionnaire Apps Script (`doPost` → `saveSubmission_`), so the sheet, the CRM and the profile builder work as before. `?pid=<CRM id>` links the answers to the CRM card.
- Old `script.google.com/.../exec` links show a page with an "Open the questionnaire" button to this page. The Drive copy of the page is no longer served.

## Questionnaire progress tracking
- The questionnaire page (questionnaire/index.html) reports, for personal links only (`?pid=<CRM id>`), that the link was opened and how many required questions are answered (plus the chosen profession). The answers are never sent by this; they still travel only when the professional presses Send.
- It calls the Supabase function `public.questionnaire_ping` with the publishable key. Data lands in `professionals.q_opens / q_opened_at / q_started_at / q_last_seen_at / q_profession / q_answered / q_total`, plus one-time history lines "Opened the questionnaire link" and "Started the questionnaire (…)".
- Opens within 10 minutes count once. Progress is sent at most every 15 seconds and when the page is closed.
- The footer of the questionnaire tells the professional this is tracked (English and Greek).
- In the CRM: sidebar list "Questionnaire not finished", a purple tag on the row, and a progress box on the card.
