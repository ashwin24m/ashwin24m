#!/usr/bin/env python3
"""Compose the profile banner with live contribution metrics around the 3D graph."""
from pathlib import Path
import datetime as dt
import json
import os
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "profile-3d-contrib" / "profile-green-animate.svg"
OUTPUT = ROOT / "assets" / "header.svg"
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)

def contribution_stats():
    token = os.environ.get("GITHUB_TOKEN", "")
    login = os.environ.get("USERNAME", "")
    if not token or not login:
        return None
    query = """query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks { contributionDays { contributionCount date } }
          }
        }
      }
    }"""
    payload = json.dumps({"query": query, "variables": {"login": login}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql", data=payload,
        headers={"Authorization": "bearer " + token,
                 "Content-Type": "application/json",
                 "User-Agent": "profile-readme-generator"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            result = json.loads(response.read())
        weeks = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        days = [day for week in weeks for day in week["contributionDays"]]
        if not days:
            return None
        active = [dt.date.fromisoformat(d["date"]) for d in days if d["contributionCount"] > 0]
        busiest = max(days, key=lambda d: d["contributionCount"])
        longest = current = run = 0
        previous = None
        for day in days:
            date = dt.date.fromisoformat(day["date"])
            if day["contributionCount"] > 0:
                run = run + 1 if previous == date - dt.timedelta(days=1) else 1
                longest = max(longest, run)
            else:
                run = 0
            previous = date
        today = dt.date.today()
        by_date = {dt.date.fromisoformat(d["date"]): d["contributionCount"] for d in days}
        cursor = today if by_date.get(today, 0) else today - dt.timedelta(days=1)
        while by_date.get(cursor, 0) > 0:
            current += 1
            cursor -= dt.timedelta(days=1)
        return {
            "total": f'{sum(d["contributionCount"] for d in days):,}',
            "busiest": f'{busiest["contributionCount"]:,}',
            "busiest_date": dt.date.fromisoformat(busiest["date"]).strftime("%b %-d"),
            "longest": str(longest),
            "current": str(current)
        }
    except Exception as error:
        print(f"Could not retrieve contribution metrics: {error}")
        return None

root = ET.parse(SOURCE).getroot()
style = root.find(f"{{{NS}}}style")
graph = next((child for child in root if child.tag == f"{{{NS}}}g"), None)
if style is None or graph is None:
    raise RuntimeError("Contribution SVG structure not recognized")
style_xml = ET.tostring(style, encoding="unicode")
# Recolour the generated graph for GitHub's dark UI without changing its geometry or animation.
for old_color, new_color in {
    "fill: #00000f": "fill: #f0f6fc",
    "stroke: #00000f": "stroke: #f0f6fc",
    "fill: #ffffff": "fill: #0d1117",
    "stroke: #ffffff": "stroke: #30363d",
    "fill: #111133": "fill: #f0f6fc",
    "fill: gray": "fill: #8b949e",
    "stroke: gray": "stroke: #8b949e",
    "rgb(239, 239, 239)": "#21262d",
    "rgb(200, 200, 200)": "#1b2027",
    "rgb(167, 167, 167)": "#161b22",
    "rgb(216, 232, 135)": "#0e4429",
    "rgb(181, 194, 113)": "#0b3521",
    "rgb(151, 162, 95)": "#092b1b",
    "rgb(140, 197, 105)": "#006d32",
    "rgb(117, 165, 88)": "#005a29",
    "rgb(98, 138, 74)": "#00451f",
    "rgb(71, 160, 66)": "#26a641",
    "rgb(59, 134, 55)": "#1f8736",
    "rgb(50, 112, 46)": "#196c2e",
    "rgb(29, 106, 35)": "#39d353",
    "rgb(24, 89, 29)": "#2ea043",
    "rgb(20, 74, 25)": "#238636",
}.items():
    style_xml = style_xml.replace(old_color, new_color)
graph_xml = ET.tostring(graph, encoding="unicode")
stats = contribution_stats() or {
    "total": "—", "busiest": "—", "busiest_date": "—",
    "longest": "—", "current": "—"
}

def metric(x, y, label, value, note):
    return f'''<g transform="translate({x} {y})">
      <rect width="112" height="76" rx="8" fill="#161b22" stroke="#30363d"/>
      <text x="13" y="19" fill="#8b949e" font-family="monospace" font-size="8" letter-spacing=".7">{label}</text>
      <text x="13" y="49" fill="#f0f6fc" font-family="Arial,sans-serif" font-size="25" font-weight="700">{value}</text>
      <text x="13" y="65" fill="#8b949e" font-family="Arial,sans-serif" font-size="8">{note}</text>
    </g>'''

header = f'''<svg xmlns="{NS}" width="1200" height="420" viewBox="0 0 1200 420" role="img" aria-labelledby="title desc">
<title id="title">Ashwin</title>
<desc id="desc">Ashwin's personal developer banner with an animated 3D GitHub contribution graph and live contribution statistics.</desc>
<defs>
 <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0d1117"/><stop offset="1" stop-color="#0d1117"/></linearGradient>
 
 
</defs>
{style_xml}
<rect width="1200" height="420" fill="#0d1117"/>


<g font-family="Arial,Helvetica,sans-serif">

 <text x="52" y="174" fill="#f0f6fc" font-family="Georgia,serif" font-size="104" font-weight="700" letter-spacing="-5">Ashwin.</text>
 <rect x="60" y="202" width="54" height="4" rx="2" fill="#ff795b"/>

 <text x="60" y="278" fill="#c9d1d9" font-size="14" letter-spacing="1.1">C# / .NET  ·  SQL SERVER  ·  WEB &amp; AI</text>
 <g transform="translate(60 350)" font-size="10" font-family="monospace" letter-spacing="1.4">
  <rect width="102" height="25" rx="12" fill="#238636"/><text x="51" y="17" text-anchor="middle" fill="#ffffff">BACKEND</text>
  <rect x="112" width="94" height="25" rx="12" fill="#21262d"/><text x="159" y="17" text-anchor="middle" fill="#f0f6fc">WEB APPS</text>
  <rect x="216" width="112" height="25" rx="12" fill="#343D54"/><text x="272" y="17" text-anchor="middle" fill="#f0f6fc">AUTOMATION</text>
 </g>
</g>

<text x="616" y="51" fill="#8b949e" font-family="monospace" font-size="10" letter-spacing="2">GITHUB CONTRIBUTIONS / LAST 12 MONTHS</text>
<!-- The graph and metrics sit directly on the page-matching background. -->
<svg x="612" y="76" width="530" height="286" viewBox="0 120 1280 730" preserveAspectRatio="xMidYMid meet">{graph_xml}</svg>
{metric(900, 78, "YEAR TOTAL", stats["total"], "contributions")}
{metric(1028, 78, "BUSIEST DAY", stats["busiest"], stats["busiest_date"])}
{metric(614, 296, "LONGEST STREAK", stats["longest"], "days")}
{metric(742, 296, "CURRENT STREAK", stats["current"], "days")}
</svg>'''
OUTPUT.write_text(header, encoding="utf-8")
print(f"Updated {OUTPUT}")
