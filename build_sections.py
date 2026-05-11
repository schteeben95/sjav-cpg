#!/usr/bin/env python3
"""
Parse pdftotext -bbox HTML and build a per-page section→bbox map.

For each PDF page, identify section headings (Brand names, Indications,
Contraindications, Precautions, Action, Side effects, Presentation,
Medication route, Administration, Note, Notes, Use in sport, Discharge advice,
Position, Prepare to administer, Cautions, When to use, References, Reference,
Indications for use, Brand name) and record their starting y-coordinate.

Section height = (y of next heading on same page OR page bottom) - y of this heading.

Output: sections.json — { pdf_page_number: [ {name, y_pct, h_pct}, ... ] }
Where y_pct and h_pct are percentages of page height.
"""

import re
import json
import sys

PDF = "Event Health Services Clinical Protocols Sept 2022 (WIN-EHS-001).pdf"
BBOX_HTML = "bbox.html"

# Headings we care about, in canonical form. Sequence within a page does NOT
# matter — we sort by y after collection.
HEADINGS_MULTI = [
    # multi-word heading: tuple of words (case-insensitive, contiguous)
    ("Brand", "names"),
    ("Brand", "name"),
    ("Indications", "for", "use"),
    ("Indications",),
    ("Contraindications",),
    ("Precautions",),
    ("Action",),
    ("Side", "effects"),
    ("Presentation",),
    ("Medication", "route"),
    ("Administration",),
    ("Use", "in", "sport"),
    ("Use", "in"),                # mid-line break case
    ("Discharge", "advice"),
    ("Position",),
    ("Prepare", "to", "administer", "adrenaline,", "IM"),
    ("Prepare", "to", "administer"),
    ("Cautions",),
    ("Caution",),
    ("Indications", "for", "use"),
    ("When", "to", "use", "an", "arterial", "tourniquet"),
    ("When", "to", "use"),
    ("References",),
    ("Reference",),
    ("Notes",),
    ("Note",),
    ("Equipment",),
    ("Insertion",),
    ("Management",),
    ("Clinical", "significance"),
    ("Governance",),
    ("Healthcare", "professionals"),
    ("Additional", "resources"),
    ("Member", "education"),
    ("Disclaimer",),
    ("Authority", "and", "availability"),
    ("The", "5", "Rights"),
    ("Schedules",),
    ("Accessing", "and", "using", "the", "Guidelines"),
    ("Post-administration", "actions"),
    ("Dose",),
    ("Insertion",),
]

# Canonical names — lower of priority used for output
CANON = {
    ("Brand", "names"): "Brand names",
    ("Brand", "name"): "Brand name",
    ("Indications", "for", "use"): "Indications for use",
    ("Indications",): "Indications",
    ("Contraindications",): "Contraindications",
    ("Precautions",): "Precautions",
    ("Action",): "Action",
    ("Side", "effects"): "Side effects",
    ("Presentation",): "Presentation",
    ("Medication", "route"): "Medication route",
    ("Administration",): "Administration",
    ("Use", "in", "sport"): "Use in sport",
    ("Use", "in"): "Use in sport",
    ("Discharge", "advice"): "Discharge advice",
    ("Position",): "Position",
    ("Prepare", "to", "administer", "adrenaline,", "IM"): "Prepare to administer adrenaline, IM",
    ("Prepare", "to", "administer"): "Prepare to administer",
    ("Cautions",): "Cautions",
    ("Caution",): "Caution",
    ("When", "to", "use", "an", "arterial", "tourniquet"): "When to use an arterial tourniquet",
    ("When", "to", "use"): "When to use",
    ("References",): "References",
    ("Reference",): "Reference",
    ("Notes",): "Notes",
    ("Note",): "Note",
    ("Equipment",): "Equipment",
    ("Insertion",): "Insertion",
    ("Management",): "Management",
    ("Clinical", "significance"): "Clinical significance",
    ("Governance",): "Governance",
    ("Healthcare", "professionals"): "Healthcare professionals",
    ("Additional", "resources"): "Additional resources",
    ("Member", "education"): "Member education",
    ("Disclaimer",): "Disclaimer",
    ("Authority", "and", "availability"): "Authority and availability",
    ("The", "5", "Rights"): "The 5 Rights",
    ("Schedules",): "Schedules",
    ("Accessing", "and", "using", "the", "Guidelines"): "Accessing and using the Guidelines",
    ("Post-administration", "actions"): "Post-administration actions",
    ("Dose",): "Dose",
    ("Assess:",): "Assess",
    ("Equipment", "required"): "Equipment required",
}

# Title-like words at top of medication monographs that we want to record as the page title
# These are typically the medication name set in big black bold (e.g. "Adrenaline (Epinephrine) –")
# We pick them up as "Title" via a rule: the first non-header line larger than X font, or the
# words preceding the first matched heading.

word_re = re.compile(
    r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]+)</word>',
    re.IGNORECASE
)
page_re = re.compile(r'<page width="([\d.]+)" height="([\d.]+)">')

def parse_pages():
    """Yield (page_num, page_width, page_height, [(xMin, yMin, xMax, yMax, text), ...])."""
    with open(BBOX_HTML, "r", encoding="utf-8") as f:
        raw = f.read()
    # Split by <page ...> sections
    parts = raw.split("<page")
    page_num = 0
    for chunk in parts[1:]:
        page_num += 1
        m = page_re.search("<page" + chunk[: chunk.find(">") + 1])
        if not m:
            continue
        pw = float(m.group(1))
        ph = float(m.group(2))
        words = []
        for wm in word_re.finditer(chunk):
            xmin, ymin, xmax, ymax = (float(wm.group(i)) for i in range(1, 5))
            text = wm.group(5)
            words.append((xmin, ymin, xmax, ymax, text))
        yield page_num, pw, ph, words

def group_lines(words, line_tol=4.0):
    """Group words into lines by yMin proximity, sorted left-to-right within a line."""
    if not words:
        return []
    # sort by yMin
    sw = sorted(words, key=lambda w: (w[1], w[0]))
    lines = []
    current = [sw[0]]
    for w in sw[1:]:
        if abs(w[1] - current[-1][1]) <= line_tol:
            current.append(w)
        else:
            current.sort(key=lambda x: x[0])
            lines.append(current)
            current = [w]
    current.sort(key=lambda x: x[0])
    lines.append(current)
    return lines

def find_headings(lines):
    """Return list of (canonical_name, yMin, yMax) for headings found across lines."""
    found = []
    # Build a flat sequence of (lineIdx, wordIdx, text) and try multi-word matches across consecutive lines
    # But for simplicity, only allow within-line matches first, then a few cross-line cases.
    for li, line in enumerate(lines):
        texts = [w[4] for w in line]
        n = len(texts)
        for hkey in HEADINGS_MULTI:
            hlen = len(hkey)
            for i in range(n - hlen + 1):
                # exact, case-sensitive match (PDF headings are styled, but text is case-preserving)
                if tuple(texts[i:i + hlen]) == hkey:
                    yMin = min(w[1] for w in line[i:i + hlen])
                    yMax = max(w[3] for w in line[i:i + hlen])
                    found.append((CANON[hkey], yMin, yMax, li))
                    break  # one heading per line is enough
    # Also try cross-line: "Use in" on one line, "sport" on next
    # (Found in Naloxone, Aspirin — affects "Use in sport" detection)
    for li in range(len(lines) - 1):
        a = " ".join(w[4] for w in lines[li])
        b = " ".join(w[4] for w in lines[li + 1])
        combined_pairs = [
            (("Use", "in"), ("sport",), "Use in sport"),
            (("Medication",), ("route",), "Medication route"),
            (("Side",), ("effects",), "Side effects"),
            (("Indications",), ("for", "use"), "Indications for use"),
            (("Brand",), ("name",), "Brand name"),
            (("Brand",), ("names",), "Brand names"),
        ]
        for first, second, canon in combined_pairs:
            ta = tuple(w[4] for w in lines[li] if not w[4].startswith("•"))
            tb = tuple(w[4] for w in lines[li + 1] if not w[4].startswith("•"))
            if ta == first and tb == second:
                yMin = min(w[1] for w in lines[li])
                yMax = max(w[3] for w in lines[li + 1])
                # only add if not already present at this position
                if not any(abs(yMin - f[1]) < 5 for f in found):
                    found.append((canon, yMin, yMax, li))
    # Deduplicate (keep first occurrence by y)
    found.sort(key=lambda f: f[1])
    dedup = []
    seen_names_y = set()
    for f in found:
        key = (f[0], round(f[1], 1))
        if key in seen_names_y:
            continue
        seen_names_y.add(key)
        dedup.append(f)
    return dedup

def main():
    out = {}
    for page_num, pw, ph, words in parse_pages():
        lines = group_lines(words)
        headings = find_headings(lines)
        if not headings:
            continue
        # Build section boundaries
        sections = []
        for i, (name, yMin, yMax, li) in enumerate(headings):
            # Next section start
            next_y = ph - 30  # leave a small bottom margin
            for j in range(i + 1, len(headings)):
                if headings[j][1] > yMax + 1:
                    next_y = headings[j][1]
                    break
            h = max(0, next_y - yMin)
            y_pct = (yMin / ph) * 100
            h_pct = (h / ph) * 100
            sections.append({
                "name": name,
                "y_pct": round(y_pct, 2),
                "h_pct": round(h_pct, 2),
            })
        out[str(page_num)] = sections

    # Save
    with open("sections.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    # Print a summary for key pages
    for pn in ["23", "25", "28", "29", "43", "45", "49", "51", "62", "65", "77", "80"]:
        if pn in out:
            print(f"--- PDF p-{pn} ---")
            for s in out[pn]:
                print(f"  {s['name']:<35}  y={s['y_pct']:>5.1f}%  h={s['h_pct']:>5.1f}%")

if __name__ == "__main__":
    main()
