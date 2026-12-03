# Vilaow profile converter – rules

How a questionnaire submission (a row in `pro_profiles`) becomes the profile JSON that
`build.py` turns into the page at `vilaow.com/p/<slug>/`.

The professional's own answers are the only source. **Never add a fact, number, place,
client, result, credential or claim that is not in the answers.** If something is missing,
leave the field out; the page hides empty parts. When unsure, leave it out and say so in
the review notes.

## 1. Gate: draft, or ask for more first

Set `status = 'needs_info'` (no page is built) and explain why in `review_notes` when any of these is true:

- consent (n26) is not "Signed" (or `[signed]`, or a clear yes);
- full name, specialty, or office location is missing;
- no portrait photo (`photos.portrait` is empty);
- the answers are clearly not serious (jokes, random letters, test text, insults);
- fewer than 2 of these are usable: who-I-serve paragraph, client types, first-call questions, recent work, fees.

Otherwise build a draft (`status = 'drafted'`).

## 2. Language and wording

- The page is in English. Translate Greek answers faithfully: same meaning, same facts, plain English.
- Tidy only: spelling, capital letters, punctuation, obvious typos, consistent units (€, m², %).
  Names of people and places in standard Latin spelling (e.g. Ηράκλειο → Heraklion, Χανιά → Chania, Άγιος Νικόλαος → Agios Nikolaos).
- Keep the professional's voice: the "who I'm best for" paragraph stays in the first person.
- Shorten only by removing repetition or filler, never by changing a fact.
- No marketing adjectives the professional did not use ("best", "leading", "trusted"…).

## 3. Every question and where it goes

Each answer has `n` (the questionnaire's internal number, the same for every profession) and `q` (the question text).
The questionnaire itself states where each answer belongs; this table follows it. **Every question is used.**

| n | Question (short) | Where on the profile | How |
|---|---|---|---|
| 1 | Full name | Header | As written, proper capitals. `first` = first given name. |
| 2 | Specialty in one line | Header, under the name | ≤ 70 characters. |
| 3 | Office location | Header: "<Title> · Office in <City, Region>" | e.g. "Heraklion, Crete". |
| 4 | Years of experience | Header figure "N years" | Whole number only. Not plausible (0–60)? Leave out, note it. |
| 5 | Languages, strongest first | Header figure "N languages" + the list | Same order, English names. |
| 6 | Areas served (multi-select) | At a glance › "Also covers" | Every selected area except the primary one, in the site's names (Athens & Riviera, Thessaloniki & Halkidiki, Chania, Heraklion, Agios Nikolaos, Rethymno, Corfu, Lefkada, Kefalonia, Zakynthos, Paros, Naxos, Milos) with any sub-areas as selected, comma separated. |
| 8 | Primary area | At a glance › "Main area" | |
| 9 | Areas by arrangement | At a glance › "By arrangement" | Skip "no / none / not have". |
| 29 | Education / courses | At a glance › "Education" | Short: degree, school, further qualifications. |
| 16 | Tax Advisor only: countries clients are taxed in | At a glance › "Clients taxed in" + badge "Global" | Country names, comma separated. |
| 10 | Who you serve best | "Who I'm best for" paragraph | 1–3 sentences, first person. |
| 11 | Client types | "Who I'm best for" chips | Split on commas / lines, max 6, sentence case. |
| 13 | First-call questions | "What I'll ask on our first call" | 4–6 items, one per line, drop duplicates. |
| 18 | Recent work / cases / projects / properties | `work_title` section, as cards | 1–3 cards. `title`: what and where (≤ 45 chars). `text`: what happened (≤ 25 words). `chips`: only facts stated (price agreed, time taken, outcome, "On budget", the year). Never invent a year or number. |
| 20 | References | Line under the cards | Yes → "Past clients available for a reference" (Lawyer, Tax Advisor: "Clients…"; Contractor, Property Manager: "Owners…"). |
| 21 | Fees | "What it costs, up front" | One row per fee line as written: label = service, value = price and basis. Keep every number exactly; add nothing (no VAT unless written). |
| 22 | What the fee covers / not | Same table | Rows "Covers" and, if stated, "Not included" (Lawyer: "Billed separately"). |
| 23 | Fee terms / when paid | Same table | Row "Terms" (Agent: "When it's paid"; Property Manager: "Contract terms"). |
| 30 | Best way to reach you (main first) | "How to reach me" | Channel names in their order, main first: WhatsApp, Phone call, Email (only those ticked). |
| 24 | Contact details for introductions | **Not shown** | Private: Vilaow uses them to pass on introductions. Fallback for 30 only (which channels exist). |
| 25 | Response commitment | Note under the button | Agreed → `replies_within: "one business day"`. |
| 26 | Consent (signature) | **Not shown** – the gate | "Signed" (or `[signed]` / yes) → may be published. Otherwise `needs_info`. |
| 14 | Licence / registration number | Badge (not the number) | See §4. |
| 15 | Liability insurance | Badge "Insured" (not the provider) | See §4. |
| 16 | Civil Engineer: anonymised report · Architect: built projects | Badge "Report reviewed" / "Portfolio reviewed" | See §4. |
| 27 | Portrait | Header photo | `photos.portrait`. |
| 28 | Work / office photos | Photo section (`photos_title`) | `photos.work`, max 4 (Lawyer, Tax Advisor: max 3). |

Per profession (`title`, `work_title`, `photos_title`):

| profession | title | work_title | photos_title |
|---|---|---|---|
| Real Estate Agent | Real estate agent | Recent purchases | Homes I've sold and areas I cover |
| Lawyer | Lawyer | Typical cases, anonymised | My office and team |
| Civil Engineer | Civil engineer | Recent inspections and what they found | From my inspections |
| Architect | Architect | Built projects | Photos of built work |
| Contractor | Contractor | Recent builds and renovations | My recent work |
| Property Manager | Property manager | Properties I manage | Homes I look after |
| Tax Advisor | Tax advisor | Typical cases, anonymised | My office and team |

## 4. Badges (shown only with evidence)

The questionnaire's "Evidence behind the badges" section:
- n14 answered **and** a document attached → "Licensed" (Lawyer: "Bar member"; Contractor, Property Manager: "Registered"). Also sets `verified: true` ("Verified by Vilaow").
- n15 answered **and** a document attached → "Insured".
- n16, Civil Engineer: a report attached → "Report reviewed". Architect: projects given with photos or links → "Portfolio reviewed". Tax Advisor: countries answered → "Global".
- No evidence → no badge, and say so in the review notes.
- In `review_notes`, list every badge and what it rests on, e.g.
  "Badges: Verified + Bar member (no. 12345, document attached) – approving confirms you checked it."

## 5. Slug

Lowercase Latin name with hyphens, e.g. `eleni-papadaki` (transliterate Greek). If that slug is
already used by another row, add the office city: `eleni-papadaki-heraklion`.

## 6. Review notes (what the owner reads before approving)

Short lines, most important first:
- anything translated from Greek ("Translated from Greek – check the wording");
- weak or missing parts (no work photos, only one case, fees vague, years missing…);
- badges and what they rest on;
- anything left out and why.
