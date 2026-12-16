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
graph_xml = ET.tostring(graph, encoding="unicode")
stats = contribution_stats() or {
    "total": "—", "busiest": "—", "busiest_date": "—",
    "longest": "—", "current": "—"
}

def metric(x, y, label, value, note, accent):
    return f'''<g transform="translate({x} {y})">
      <rect width="112" height="76" rx="8" fill="#FFFFFF" fill-opacity=".78" stroke="#C8D7B8"/>
      <rect width="4" height="76" rx="2" fill="{accent}"/>
      <text x="13" y="19" fill="#607451" font-family="monospace" font-size="8" letter-spacing=".7">{label}</text>
      <text x="13" y="49" fill="#203322" font-family="Arial,sans-serif" font-size="25" font-weight="700">{value}</text>
      <text x="13" y="65" fill="#71816A" font-family="Arial,sans-serif" font-size="8">{note}</text>
    </g>'''

header = f'''<svg xmlns="{NS}" width="1200" height="420" viewBox="0 0 1200 420" role="img" aria-labelledby="title desc">
<title id="title">Ashwin — software engineer</title>
<desc id="desc">Ashwin's personal developer banner with an animated 3D GitHub contribution graph and live contribution statistics.</desc>
<defs>
 <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#111522"/><stop offset="1" stop-color="#20283A"/></linearGradient>
 <linearGradient id="panel" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#F3F6E8"/><stop offset="1" stop-color="#DCE9C9"/></linearGradient>
 <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="#FFFFFF" stroke-opacity=".055"/></pattern>
</defs>
{style_xml}
<rect width="1200" height="420" rx="12" fill="url(#bg)"/>
<rect width="1200" height="420" rx="12" fill="url(#grid)"/>
<path d="M0 0H1200V8H0Z" fill="#C6F36B"/><path d="M0 8H12V420H0Z" fill="#C6F36B"/>
<g font-family="Arial,Helvetica,sans-serif">
 <text x="58" y="74" fill="#C6F36B" font-size="13" font-weight="700" letter-spacing="4">SOFTWARE ENGINEER / INDIA</text>
 <text x="52" y="174" fill="#F7F7F2" font-family="Georgia,serif" font-size="104" font-weight="700" letter-spacing="-5">Ashwin.</text>
 <rect x="60" y="202" width="54" height="4" rx="2" fill="#FF795B"/>
 <text x="60" y="242" fill="#F7F7F2" font-size="19" font-weight="700" letter-spacing="1.7">BUILDING PRACTICAL SOFTWARE</text>
 <text x="60" y="278" fill="#B8C0D0" font-size="14" letter-spacing="1.1">C# / .NET  ·  SQL SERVER  ·  WEB &amp; AI</text>
 <g transform="translate(60 350)" font-size="10" font-family="monospace" letter-spacing="1.4">
  <rect width="102" height="25" rx="12" fill="#C6F36B"/><text x="51" y="17" text-anchor="middle" fill="#18211B">BACKEND</text>
  <rect x="112" width="94" height="25" rx="12" fill="#343D54"/><text x="159" y="17" text-anchor="middle" fill="#F7F7F2">WEB APPS</text>
  <rect x="216" width="112" height="25" rx="12" fill="#343D54"/><text x="272" y="17" text-anchor="middle" fill="#F7F7F2">AUTOMATION</text>
 </g>
</g>
<rect x="590" y="20" width="582" height="380" rx="10" fill="url(#panel)" stroke="#FFFFFF" stroke-opacity=".3"/>
<text x="616" y="51" fill="#3E5B35" font-family="monospace" font-size="10" letter-spacing="2">GITHUB CONTRIBUTIONS / LAST 12 MONTHS</text>
<!-- The graph runs diagonally through the panel; metric tiles occupy its unused corners. -->
<svg x="612" y="76" width="530" height="286" viewBox="0 120 1280 730" preserveAspectRatio="xMidYMid meet">{graph_xml}</svg>
{metric(614, 78, "YEAR TOTAL", stats["total"], "contributions", "#77A84B")}
{metric(1028, 78, "BUSIEST DAY", stats["busiest"], stats["busiest_date"], "#2F8B45")}
{metric(614, 296, "LONGEST STREAK", stats["longest"], "days", "#8D7BFF")}
{metric(1028, 296, "CURRENT STREAK", stats["current"], "days", "#FF795B")}
</svg>'''
OUTPUT.write_text(header, encoding="utf-8")
print(f"Updated {OUTPUT}")
