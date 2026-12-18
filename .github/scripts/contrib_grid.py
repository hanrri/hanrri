#!/usr/bin/env python3
"""Gera a grade de contribuições (quadradinhos) em SVG, versões clara e escura.

Uso: GITHUB_TOKEN=... contrib_grid.py <usuario> <pasta-de-saida>
"""
import json
import os
import sys
import urllib.request
from datetime import date

QUERY = """query($login: String!) { user(login: $login) { contributionsCollection {
  contributionCalendar { totalContributions weeks { contributionDays {
    date contributionCount contributionLevel weekday } } } } } }"""

LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
THEMES = {
    "dark": {"cells": ["#1a1428", "#4c1d95", "#7c3aed", "#c084fc", "#f97316"],
             "text": "#94a3b8", "accent": "#c084fc"},
    "light": {"cells": ["#ede9fe", "#c4b5fd", "#a78bfa", "#7c3aed", "#f97316"],
              "text": "#4b5563", "accent": "#7c3aed"},
}
CELL, GAP, LEFT, TOP = 11, 3, 30, 22
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def fetch(login):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}",
                 "Content-Type": "application/json"})
    data = json.load(urllib.request.urlopen(req))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def svg(cal, theme):
    t = THEMES[theme]
    weeks = cal["weeks"]
    width = LEFT + len(weeks) * (CELL + GAP) + 4
    height = TOP + 7 * (CELL + GAP) + 26
    font = "font-family=\"-apple-system,'Segoe UI',Helvetica,Arial,sans-serif\""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" role="img" aria-label="Contribution grid">']
    last_month = None
    for i, week in enumerate(weeks):
        x = LEFT + i * (CELL + GAP)
        first = date.fromisoformat(week["contributionDays"][0]["date"])
        if first.month != last_month and first.day <= 7 and i < len(weeks) - 1:
            out.append(f'<text x="{x}" y="{TOP - 8}" fill="{t["text"]}" font-size="10" {font}>'
                       f'{MONTHS[first.month - 1]}</text>')
            last_month = first.month
        for day in week["contributionDays"]:
            y = TOP + day["weekday"] * (CELL + GAP)
            color = t["cells"][LEVELS.index(day["contributionLevel"])]
            out.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" fill="{color}">'
                       f'<title>{day["date"]}: {day["contributionCount"]}</title></rect>')
    for wd, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        y = TOP + wd * (CELL + GAP) + CELL - 2
        out.append(f'<text x="0" y="{y}" fill="{t["text"]}" font-size="9" {font}>{name}</text>')
    base = TOP + 7 * (CELL + GAP) + 16
    out.append(f'<text x="{LEFT}" y="{base}" fill="{t["text"]}" font-size="11" {font}>'
               f'<tspan fill="{t["accent"]}" font-weight="600">{cal["totalContributions"]}</tspan>'
               f' contributions in the last year</text>')
    lx = width - 4 - 5 * (CELL + GAP) - 34
    out.append(f'<text x="{lx - 30}" y="{base}" fill="{t["text"]}" font-size="10" {font}>Less</text>')
    for k, c in enumerate(t["cells"]):
        out.append(f'<rect x="{lx + k * (CELL + GAP)}" y="{base - 9}" width="{CELL}" height="{CELL}" rx="2.5" fill="{c}"/>')
    out.append(f'<text x="{lx + 5 * (CELL + GAP) + 2}" y="{base}" fill="{t["text"]}" font-size="10" {font}>More</text>')
    out.append("</svg>")
    return "\n".join(out)


def main():
    login, dest = sys.argv[1], sys.argv[2]
    os.makedirs(dest, exist_ok=True)
    cal = fetch(login)
    for theme in THEMES:
        with open(os.path.join(dest, f"contribution-grid-{theme}.svg"), "w", encoding="utf-8") as f:
            f.write(svg(cal, theme))


if __name__ == "__main__":
    main()
