# SJAV-CPG — St John Ambulance Volunteer · Clinical Practice Guidelines

A field-reference companion app for the St John Ambulance Australia *Event Health Services Clinical Protocols* (WIN-EHS-001, September 2022).

Designed as an **on-the-job tool**, not a reference guide:

- Home screen is a triage grid — pick the symptom, get the protocol in one tap.
- Every protocol leads with the answer (drug, dose, route) before any prose.
- Persistent **Call 000** button and bottom action bar, glove-friendly touch targets.
- Every claim is sourced — tap **Source p.XX** to open the original PDF page with the relevant region highlighted.
- Filtered by accreditation level (First Aider · First Responder · Advanced Responder).

## Files

| Path | Purpose |
|------|---------|
| `app.html` | The single-file working prototype. Open in any browser. |
| `pages/p-*.png` | The 84 source PDF pages, rendered at 150 DPI for the in-app source viewer. |
| `Event Health Services Clinical Protocols Sept 2022 (WIN-EHS-001).pdf` | The source document. |

## Running locally

```bash
open app.html        # macOS
xdg-open app.html    # linux
```

Or serve over HTTP if your browser blocks `file://` image loading:

```bash
python3 -m http.server 8000
# then visit http://localhost:8000/app.html
```

## Productionisation path

The single-file HTML is a clickable design prototype. Recommended path to a shipped product:

1. Convert each medication monograph and procedure into MDX / JSON content files (`content/*.mdx`) so clinical reviewers can diff content in PRs.
2. Build with [Astro](https://astro.build/) or [SvelteKit](https://kit.svelte.dev/) — static-first, small bundles.
3. Wrap with [Capacitor](https://capacitorjs.com/) for iOS / Android store distribution.
4. Service worker for offline support — event tents have no signal.
5. Annual content revision pipeline triggered on each SJAA edition.

## Source

Document remains the intellectual property of St John Ambulance Australia. This repository is a tooling layer over the published protocols — not a substitute for clinical accreditation, the *Australian First Aid* (5th edition) reference, or local State / Territory regulation.

> "Always operate within your scope of practice."
