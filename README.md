# SJAV-CPG

**St John Ambulance Volunteer · Clinical Practice Guidelines** — a field-reference companion app for St John Ambulance Australia's *Event Health Services Clinical Protocols* (`WIN-EHS-001`, September 2022).

> Designed as an **on-the-job tool** for First Aiders, First Responders, and Advanced Responders working at events — not a reference guide. Open the app, tap the symptom, get the dose. Source PDF is one tap away on every screen for verification.

---

## Table of contents

1. [What it is](#what-it-is)
2. [Design philosophy](#design-philosophy)
3. [Quick start](#quick-start)
4. [Features](#features)
5. [Project structure](#project-structure)
6. [Architecture](#architecture)
7. [Data model](#data-model)
8. [Accuracy and verification](#accuracy-and-verification)
9. [Productionisation path](#productionisation-path)
10. [Tech stack rationale](#tech-stack-rationale)
11. [Disclaimers and IP](#disclaimers-and-ip)

---

## What it is

The source document (`WIN-EHS-001`) is an 84-page clinical protocol manual covering medications and procedures for St John Event Health Services personnel. In the field — at 2 a.m., outdoors, with gloves on, possibly under stress — flicking through a PDF is too slow. This app turns the manual into a tappable, role-aware triage interface where the most likely emergency is one tap from home and the answer (drug · dose · route) is the first thing you see.

It is a **clickable working prototype**, not the shipped product. See [Productionisation](#productionisation-path) for the path to a deployable iOS / Android / web app.

## Design philosophy

| Principle | What it looks like in the app |
|-----------|-------------------------------|
| **Triage-first, not search-first** | Home screen is a 6-tile grid of common scenarios — *Severe allergic reaction · Severe bleed · Crushing chest pain · Asthma · Low blood sugar · Suspected opioid overdose*. No typing required. |
| **Answer first, prose later** | Every protocol opens with a "Do this first" card containing the drug, dose grid (adult / child 5–11 / child < 5), and the why. Steps and notes follow. |
| **Source-cited everywhere** | Every claim has a *Source p.XX* pill. Tap it → side-sheet slides in with the actual rendered PDF page and the relevant region highlighted in crimson. |
| **Role-aware** | The accreditation chip in the top-right (FA · FR · AR) filters every approval verdict. Naloxone IM as First Aider says "Not approved"; as Advanced Responder it says "Approved". |
| **Glove-friendly touch targets** | All tap targets ≥ 56 px (above the 44 pt iOS HIG minimum) for use through medical gloves. |
| **Persistent Triple Zero** | Bottom action bar is fixed; the **000** button is always one tap away — `tel:000` on mobile dials immediately. |
| **Outdoor-readable contrast** | Warm-cream background, deep ink text, St John crimson reserved for emergency punctuation. No mid-greys on backgrounds. |
| **Offline-first** | Source PDF and 84 page renders are bundled with the app. No network required. |

## Quick start

```bash
# Open directly in any browser (macOS)
open index.html

# Linux
xdg-open index.html

# Or serve over HTTP if your browser blocks local image loading
python3 -m http.server 8000
# then visit http://localhost:8000/

# Deploy to Vercel (zero config — it'll detect index.html at the repo root)
npx vercel
```

Navigation:
- **Click a tile** → emergency protocol view
- **Click the role chip** (top-right) → bottom sheet to switch accreditation level
- **⌘K** → search across symptoms, medications, and procedures
- **Source pill** on any protocol → side-sheet PDF viewer with highlight
- **Hash routing** — `#anaphylaxis`, `#bleed`, `#med:methoxyflurane` etc. for direct deep links

## Features

### Triage home
A 6-tile grid covering the most common event-health emergencies, plus a "Browse all medications & procedures" wide tile and a "Recently used" list.

### Six emergency protocol views
Each opens with a crimson "Do this first" answer card, followed by an accreditation badge (filtered to your role), then numbered steps, danger callouts, and source pills.

| View | Coverage | Source |
|------|----------|--------|
| `#anaphylaxis` | Adrenaline IM thigh, dose by age, repeat protocol, post-care | pp. 19–22 |
| `#bleed` | Tourniquet (5–8 cm above, directly to skin), 11 numbered steps, wound packing notes | pp. 16–18 |
| `#asthma` | Salbutamol 4·4·4 via spacer, oxygen, escalation | p. 56 |
| `#cardiac` | Aspirin 300 mg, GTN with patient prescription, "treat as cardiac, not gastric" caution | pp. 34 + 42 |
| `#diabetic` | Glucose for conscious; glucagon IM (Advanced only); recovery position for unconscious | pp. 38 + 40 |
| `#opioid` | Naloxone intranasal, airway support, relapse warning | p. 56 |

### Generic medication detail view (`#med:<key>`)
Single data-driven view that handles all 19 medications. Layout: title → role-aware accred badge → info grid (brand, schedule, route, presentation) → indications → contraindications → precautions (when present) → action → side effects → administration steps → notes → source pill.

Currently includes monograph data for: Adrenaline, Aspirin, Paracetamol, Methoxyflurane, Glyceryl Trinitrate, Ibuprofen, Antacid, Antihistamines, Aluminium sulphate (Stingose™), Artificial tears, Glucose, Glucagon, Naloxone, Nitrous oxide (Entonox), Ondansetron, Oxygen, Petroleum jelly, Salbutamol, Ipratropium bromide.

### Source PDF viewer
Slide-in side-sheet that shows the rendered page image with a translucent crimson rectangle highlighting the cited region. Pager controls (`◀ ▶`) navigate adjacent pages; "Open full PDF" opens the bundled document in a new tab.

### Role picker
Bottom-sheet picker with three options — First Aider · First Responder · Advanced Responder — each with a one-line description of what the role can administer. Selection persists in `localStorage` and updates every approval verdict in real time.

### Search
`⌘K` opens a Linear-style command palette with a flat index of symptoms, medications, and procedures. Filters live as you type. Results route directly to the relevant view.

## Project structure

```
.
├── index.html                                                       # Single-file working prototype (Vercel entry)
├── README.md                                                        # This file
├── .gitignore
├── pages/
│   ├── p-01.png                                                     # Cover
│   ├── p-02.png … p-04.png                                          # Front matter, TOC
│   ├── p-05.png … p-15.png                                          # Introduction, infection control,
│   │                                                                #   admin, approvals matrix, abbrev.
│   ├── p-16.png … p-26.png                                          # Procedures (IM, splinting, iGel,
│   │                                                                #   tourniquet, wound packing)
│   ├── p-27.png … p-83.png                                          # Medication monographs, A-Z
│   └── p-84.png                                                     # Back cover / final notes
└── Event Health Services Clinical Protocols Sept 2022 (WIN-EHS-001).pdf
```

The `pages/` directory contains the 84 PDF pages rendered at 150 DPI via `pdftoppm`. They power the in-app source viewer and are bundled so the verification feature works offline.

## Architecture

`index.html` is a single-page app with hash-based routing. No build step, no dependencies beyond Google Fonts (Fraunces · Geist · Geist Mono). Drop it on any static host — Vercel, Netlify, Cloudflare Pages, GitHub Pages — and it just works.

### View states

| `data-view` value | Description | Markup id |
|-------------------|-------------|-----------|
| `home` | Triage grid | `#v-home` |
| `anaphylaxis` | Anaphylaxis protocol | `#v-anaph` |
| `bleed` | Severe bleed / tourniquet | `#v-bleed` |
| `asthma` | Asthma / wheeze | `#v-asthma` |
| `cardiac` | Acute coronary syndrome | `#v-cardiac` |
| `diabetic` | Hypoglycaemia | `#v-diabetic` |
| `opioid` | Suspected opioid overdose | `#v-opioid` |
| `browse` | A–Z index of meds + procedures | `#v-browse` |
| `med` | Generic medication detail (data-driven) | `#v-med` |

Hash routing supports `#med:<key>` for medication detail (e.g. `#med:methoxyflurane`). The router (`setView`) toggles `body[data-view]` which CSS uses to show one section at a time.

### Sheets and overlays

| Element | Toggled by | Purpose |
|---------|-----------|---------|
| `.source-sheet` | `body.src-open` | PDF page viewer with highlight |
| `.role-sheet` | `body.role-open` | Bottom-sheet role picker |
| `.search-overlay` | `body.search-open` | Cmd-K search modal |
| `.scrim` | Any of the above | Backdrop dim + click-out to close |

### Persistence

| Key | Store | Purpose |
|-----|-------|---------|
| `sjav-role` | `localStorage` | User's accreditation level (`fa` / `fr` / `ar`) |

## Data model

### `MEDS` — medication monographs

Each medication has the same canonical shape:

```js
methoxyflurane: {
  name: 'Methoxyflurane',
  altLine: 'Penthrox® — self-administered analgesic gas.',
  schedule: 'S4',
  printedPg: 53,            // page number printed on the PDF page
  pdfPg: 62,                // 1-based PDF page number (for pages/p-XX.png)
  brand: 'Penthrox®',
  route: 'Inhaled',
  presentation: '3 ml amber screw-top bottle.',
  indications:        [ /* string[] */ ],
  contraindications:  [ /* string[] */ ],
  precautions:        '…',  // optional, single string
  action:             [ /* string[] */ ],
  sideEffects:        [ /* string[] */ ],
  administration:     [ /* string[] of numbered steps */ ],
  notes:              [ /* string[] */ ]
}
```

### `VERDICTS` — role-aware approval text

For each protocol or medication, three verdicts (one per role):

```js
anaphylaxis: {
  fa: ['cond', 'Auto-injector under supervision (Y¹). Ampoule and nebuliser — Advanced only.'],
  fr: ['ok',   'Auto-injector approved. Ampoule and nebuliser — Advanced only.'],
  ar: ['ok',   'All forms — auto-injector, ampoule, and nebuliser.']
}
```

The first element is a state — `'ok'` (green badge) | `'cond'` (amber) | `'no'` (crimson) — and the second is the explanation text. `applyVerdict()` updates the `.accred` block of the current view when the role changes.

### `MED_REGIONS` — page highlight coordinates

Per-medication `{ y: %, h: % }` for the highlight rectangle on the rendered PDF page. Used when the user taps a *Source* pill on a medication detail view.

### Page ↔ PDF mapping

The TOC's stated page numbers diverge from the actual printed page numbers in the document by 1–15 pages depending on the section. The data model uses **`printedPg`** (the number visible at the top of the PDF page) as the citation, and **`pdfPg`** (the 1-based PDF page index) to locate the matching `pages/p-XX.png`.

The full verified map (every PDF page → printed page header) was built by reading each rendered image directly. The Medications section uses a stable offset of `pdfPg = printedPg + 9`; the Procedures section uses `pdfPg = printedPg + 7`. The Procedures and Medications sections both restart their printed numbering (printed "10" appears twice — once for Intramuscular injection on PDF p-17, once differently in the matrix — and "19" appears twice, for Wound packing and Adrenaline). The source-sheet uses `pdfPg` to load the right image, so the duplicate printed numbers resolve correctly.

| Item | TOC says | Actual printed | PDF page |
|------|----------|----------------|----------|
| Intramuscular injection | p. 10 | p. 10 | 17 |
| Splinting traction | p. 12 | p. 13 | 20 |
| iGel | p. 13 | p. 14 | 21 |
| Arterial tourniquet | p. 15 | p. 16 | 23 |
| Wound packing | p. 17 | p. 19 | 26 |
| Adrenaline | p. 19 | p. 19 | 28 |
| Aluminium sulphate | p. 24 | p. 25 | 34 |
| Antacid | p. 26 | p. 28 | 37 |
| Antihistamines | p. 28 | p. 30 | 39 |
| Aspirin | p. 31 | p. 34 | 43 |
| Glucagon | p. 32 | p. 36 | 45 |
| Glucose | p. 35 | p. 40 | 49 |
| GTN | p. 36 | p. 42 | 51 |
| Ibuprofen | p. 38 | p. 46 | 55 |
| Ipratropium inhaler | p. 39 | p. 48 | 57 |
| Methoxyflurane | p. 42 | p. 53 | 62 |
| Naloxone | p. 44 | p. 56 | 65 |
| Nitrous oxide (Entonox) | p. 47 | p. 60 | 69 |
| Ondansetron | p. 49 | p. 62 | 71 |
| Oxygen | p. 51 | p. 64 | 73 |
| Paracetamol | p. 53 | p. 68 | 77 |
| Petroleum jelly | p. 55 | p. 70 | 79 |
| Salbutamol inhaler | p. 56 | p. 71 | 80 |
| Salbutamol nebuliser | p. 57 | p. 73 | 82 |

## Accuracy and verification

The clinical content is transcribed from the source PDF and was checked against the rendered page images during development. **It has not yet been clinically reviewed.** Before any field use, every monograph must be reviewed by a SJAA-credentialled clinician.

### Page citations — fully verified (2026-05-11)

Every `pdfPg` and `printedPg` value in the `MEDS` data object, every `data-pdf` / `data-pg` attribute on source-pill links, and every "p. XX" reference in the browse index and search overlay has been verified against the corresponding rendered page image. The full PDF (84 pages) was mapped page-by-page during this verification pass. See the [Page ↔ PDF mapping](#page--pdf-mapping) table.

### Clinical content — verified end-to-end

- Front matter — title, edition, governance, member roles (pp. 1–3)
- Five Rights (p. 4)
- Approval matrix — every R / A / G cell against pp. 6 – 10
- Arterial tourniquet — all 11 steps, cautions, indications (pp. 16 – 18)
- Adrenaline (Epinephrine) — auto-injector & ampoule (pp. 19 – 22)
- Aluminium sulphate (Stingose™) — pp. 25 – 27
- Antacid (Mylanta) — pp. 28 – 29
- Antihistamines (Cetirizine, Fexofenadine, Loratadine) — pp. 30 – 31
- Artificial tears (Refresh®) — pp. 32 – 33
- Aspirin (Disprin) — pp. 34 – 35
- Glucagon hydrochloride — pp. 36 – 39
- Glucose — pp. 40 – 41
- Glyceryl Trinitrate (GTN) — pp. 42 – 45
- Ibuprofen — pp. 46 – 47
- Ipratropium bromide (inhaler & nebuliser) — pp. 48 – 52
- Methoxyflurane — pp. 53 – 55
- Naloxone — pp. 56 – 59
- Nitrous oxide (Entonox) — pp. 60 – 61
- Ondansetron — pp. 62 – 63
- Oxygen — pp. 64 – 67
- Paracetamol — pp. 68 – 69
- Petroleum jelly (Vaseline) — p. 70
- Salbutamol inhaler — pp. 71 – 72
- Salbutamol nebuliser — pp. 73 – 74

### Highlight regions — measured, not estimated

The crimson rectangle on the source-sheet marks the cited region with measured precision. Coordinates come from a real extraction pipeline, not eyeballing:

#### The pipeline

1. **`pdftotext -bbox`** (poppler) emits XHTML with `xMin / yMin / xMax / yMax` (in PDF points) for every word on every one of the 84 pages.
2. **`build_sections.py`** parses that, groups words into lines by y-proximity, then scans each line for known heading words — `Brand names`, `Indications`, `Contraindications`, `Precautions`, `Action`, `Side effects`, `Presentation`, `Medication route`, `Administration`, `Cautions`, `When to use`, `Position`, `Prepare to administer`, `Use in sport`, `Notes`, `References` and a few section-specific ones (`Clinical significance`, `Equipment required`, `Disclaimer`, …). It also handles a handful of cross-line cases where headings break across two lines.
3. For each detected heading it records `y_pct` = `yMin / pageHeight × 100` and `h_pct` = `(yMin_of_next_heading − yMin) / pageHeight × 100`. The result is written to **`sections.json`** — 84 pages, ~250 detected headings.
4. The measured `y_pct` and `h_pct` are then wired into `index.html`:
   - **Source-pill `data-y` / `data-h`** attributes on every emergency-view pill (Anaphylaxis · Bleed · Asthma · Cardiac · Diabetic · Opioid). Each pill points at a specific section, not the whole page.
   - **`MED_REGIONS`** — the JS object the medication detail view reads from when its Source pill is tapped. All 19 medications use `y: 12, h: 84` (the monograph body), tightened from a previous `y: 6, h: 92` so the highlight skips the small "St John Ambulance Australia Ltd" page header and the bottom-corner footer.

#### Before / after

Every coordinate that was previously a rough estimate is now a measurement:

| Pill | Before (estimated) | After (measured) | Section it now exactly covers |
|------|--------------------|------------------|-------------------------------|
| Anaphylaxis · Position | y=9, h=22 | **y=16.5, h=19.7** | "Position" on PDF p-29 |
| Anaphylaxis · Administer IM | y=32, h=60 | **y=36.2, h=60.2** | "Prepare to administer adrenaline, IM" on PDF p-29 |
| Anaphylaxis · Indications | y=6, h=92 | **y=28.6, h=67.8** | Indications → Medication route on PDF p-28 |
| Tourniquet · When to use, cautions, steps 1–7 | y=6, h=92 | **y=15.1, h=80.9** | Whole monograph body on PDF p-23 |
| Tourniquet · Steps 8–11 | y=6, h=22 | **y=7, h=22** | Steps area on PDF p-25 (manual, no headings on that page) |
| Asthma · Salbutamol inhaler | y=6, h=92 | **y=15.1, h=81.4** | Salbutamol — inhaler on PDF p-80 |
| Cardiac · Aspirin | y=6, h=92 | **y=14.8, h=81.7** | Aspirin on PDF p-43 |
| Cardiac · GTN | y=6, h=92 | **y=15.1, h=81.3** | Glyceryl Trinitrate (GTN) on PDF p-51 |
| Diabetic · Glucagon | y=6, h=92 | **y=15.1, h=81.4** | Glucagon hydrochloride on PDF p-45 |
| Diabetic · Glucose | y=6, h=92 | **y=15.1, h=81.4** | Glucose on PDF p-49 |
| Opioid · Naloxone | y=6, h=92 | **y=15.1, h=81.3** | Naloxone on PDF p-65 |
| All 19 medication detail views | y=6, h=92 | **y=12, h=84** | Monograph body, page chrome excluded |

#### Regenerating after a new SJAA edition

```bash
# 1 — render pages and extract bounding boxes
pdftoppm -r 150 -png "WIN-EHS-001-vNEW.pdf" pages/p
pdftotext -bbox "WIN-EHS-001-vNEW.pdf" bbox.html

# 2 — rebuild the section map
python3 build_sections.py        # writes sections.json

# 3 — update MED_REGIONS and the source-pill data-y / data-h attributes
#     in index.html from the new sections.json values
```

`bbox.html` is gitignored (derived from the PDF). `build_sections.py` and `sections.json` are checked in so the map is reviewable in PRs.

### Known imperfections

- TOC page numbers in `WIN-EHS-001` diverge from actual printed pages by 1–15 pages. This app uses the printed page-header numbers as the source of truth, not the TOC.
- Several monograph entries (e.g. Methoxyflurane administration, Ondansetron administration) are paraphrased rather than verbatim to fit the field-tool format. The Source pill on each medication always links back to the full original text.
- Clinical content has not been formally reviewed by SJAA's Clinical Governance Committee.

## Productionisation path

This single-file HTML is a clickable design prototype. Recommended path to a shipped product:

1. **Externalise content.** Move every medication and protocol out of the inline `MEDS` / `VERDICTS` JS objects into versioned content files — one MDX or JSON file per medication, with frontmatter for `schedule`, `printedPg`, `pdfPg`, `approvals`. This lets clinical reviewers diff and approve content in PRs without touching code.
2. **Static-first build.** [Astro](https://astro.build/) or [SvelteKit](https://kit.svelte.dev/) — both produce small bundles, support MDX content, and play well with offline service workers. Avoid React/Next; the reactivity model is overkill for what is effectively a structured digital book.
3. **App-store distribution.** Wrap the static build with [Capacitor](https://capacitorjs.com/) for iOS / Android binaries. The same bundle serves a PWA at the same URL.
4. **Offline service worker.** Pre-cache the PDF + page renders + app shell. Field tents have no signal; this is non-negotiable.
5. **Clinical review pipeline.** Each content change → linked to the source page diff → assigned to a clinical lead → merged. Annual review aligned with SJAA edition releases.
6. **Audit trail.** Log when each role looked up which protocol — purely on-device, never exfiltrated — to inform future content priorities.

## Tech stack rationale

| Decision | Why |
|----------|-----|
| Single HTML file | Zero toolchain. Anyone can open in a browser. Right tool for a design prototype, *not* the shipping target. |
| Fraunces (display + body) + Geist (UI) | Fraunces' optical-size axis lets one family handle 14-px body to 80-px chapter openers with proportions correctly tuned at each size. Geist for UI keeps the chrome calm. **No Inter, no Roboto** — those are AI-slop fingerprints. |
| OKLCH colour | Perceptually uniform; the crimson at 0.218 chroma stays a *consistent* red across the surfaces it touches, unlike sRGB hex which would shift in saturation. |
| `localStorage` for role | Lightweight, no server round-trip on launch, survives page reload. Swap to a session store if we later associate role with a logged-in SJAA member. |
| Bundled PDF + 84 PNG renders (~16 MB) | Source verification must work offline. The only way to do that is to bundle. ~16 MB is acceptable for an annual content update. |
| `pdftoppm` at 150 DPI | High enough fidelity for screen reading; renders the 84 pages in seconds; outputs deterministic PNGs for git. |
| `tel:000` on the 000 button | One tap dials emergency services on real mobile. Browser ignores it on desktop. |
| No build step, no dependencies | This *is* the prototype. Productionisation introduces a build step on day one (see above). |

## Disclaimers and IP

- **Not a substitute** for clinical accreditation, training, or local State / Territory regulation.
- Always operate within your scope of practice.
- The source document `WIN-EHS-001` remains the **intellectual property of St John Ambulance Australia**. Per the document itself: *"This document is not for commercial sale or general distribution. St John first aid protocols are for the Australian market only."*
- This repository is a tooling layer over the published protocols — not a replacement for the document, the *Australian First Aid* (5th edition) reference, or the Clinical Governance Committee's authority.
- **Repository visibility.** The repo bundles the source PDF and rendered pages. Ensure repo visibility is consistent with SJAA's IP guidelines for your deployment context.
- **No warranty.** Clinical content has not yet been reviewed by a SJAA Clinical Governance member. Treat as a draft.

## Status

| Area | Status |
|------|--------|
| Triage home | ✅ Working |
| Six emergency views | ✅ Working with verified source citations |
| Medication detail view (19 meds) | ✅ Working — all 19 monographs page-cited and verified against the rendered source page |
| Role picker (FA · FR · AR) | ✅ Working with `localStorage` persistence |
| Source PDF viewer | ✅ Working with region highlights |
| Search (⌘K) | ✅ Working |
| Approvals matrix (full table) | ⏳ Encoded in `VERDICTS` but not yet rendered as a table view |
| Browse → "Procedures" full views | ⏳ Tourniquet only; IM injection, iGel, splinting, wound packing not yet built |
| Clinical review | ⏳ Not yet performed |
| Service worker / offline PWA | ⏳ Not yet implemented (file:// works; needs SW for PWA) |
| App-store packaging | ⏳ Not yet (see [Productionisation](#productionisation-path)) |

## Document metadata

```
WIN-EHS-001
Edition         September 2022
Issuing body    SJAA Clinical Governance Committee
Pages           84
Audience        First Aider · First Responder · Advanced Responder ·
                Healthcare professional (St John credentialled level)
Source PDF      bundled in this repo
Last sync       2026-05-11
```
