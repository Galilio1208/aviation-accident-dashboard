"""Generate an accessible, GitHub-readable comparison from the event aggregates."""

from html import escape


def render(table, path):
    rows = table.drop(index="Unassigned")
    unknown = table.loc["Unassigned"]
    ink, gray, green, rust = "#132e42", "#42576a", "#0b706c", "#aa4721"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="684" '
        'viewBox="0 0 1040 684" role="img" aria-labelledby="title desc">',
        '<title id="title">Accident volume and severity by flight phase</title>',
        '<desc id="desc">The widest bar on the left shows the most reported accidents. '
        'On the right, bars show the share with at least one recorded serious or fatal '
        'injury. Values are available in phase_review.csv.</desc>',
        '<rect width="1040" height="684" rx="14" fill="#f7faf9"/>',
        '<g font-family="Arial, sans-serif">',
    ]

    def label(x, y, text, size=16, color=ink, weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(text))}</text>')

    def line(x1, x2, y):
        svg.append(f'<path d="M{x1} {y} H{x2}" stroke="#cfdbdf"/>')

    def bar(x, y, length, color):
        svg.append(f'<rect x="{x}" y="{y-14}" width="{length:.2f}" height="16" '
                   f'rx="3" fill="{color}"/>')

    label(36, 40, "U.S. PERSONAL FLIGHTS     /     1982–2000", 15, green, 700)
    label(36, 86, "Where do severe outcomes concentrate?", 35, ink, 700)
    label(36, 119, f"{table.accidents.sum():,} reported accident IDs   ·   "
          "Severe means at least one recorded fatal or serious injury.", 18, gray)
    line(36, 1004, 143)
    label(36, 177, "Phase", 17, ink, 700)
    label(211, 177, "Reported accidents", 17, green, 700)
    label(630, 177, "Severe share", 17, rust, 700)
    label(1004, 177, "Severe IDs", 17, ink, 700, "end")
    for i, (name, row) in enumerate(rows.iterrows()):
        y = 218 + i * 40
        line(36, 1004, y + 13)
        label(36, y, name, 17, ink, 600)
        size = row.accidents / rows.accidents.max() * 300
        bar(211, y, size, green)
        label(221 + size, y, f"{row.accidents:,}", 17, green, 700)
        width = row.lower_pct * 2.7
        bar(630, y, width, rust)
        label(640 + width, y, f"{row.lower_pct:.1f}%", 17, rust, 700)
        label(1004, y, f"{row.severe:,}", 17, ink, 600, "end")
    label(36, 627, f"Excluded from phase bars     /     {unknown.accidents:,} unassigned IDs, "
          f"including {unknown.severe:,} with severe outcomes.", 16, gray)
    label(36, 657, "Shares include unresolved outcomes in each denominator. "
          "The workbook has no exposure data to estimate risk per flight.", 16, gray)
    path.write_text("\n".join(svg + ["</g></svg>"]) + "\n", encoding="utf-8")
