#!/usr/bin/env python3
"""Compose the dark profile banner with the complete animated contribution graph, fitted without cropping."""
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"profile-3d-contrib"/"profile-green-animate.svg"
OUTPUT=ROOT/"assets"/"header.svg"
NS="http://www.w3.org/2000/svg"
ET.register_namespace("",NS)
root=ET.parse(SOURCE).getroot()
style=root.find(f"{{{NS}}}style")
graph=next((c for c in root if c.tag==f"{{{NS}}}g"),None)
if style is None or graph is None: raise RuntimeError("Contribution SVG structure not recognized")
style_xml=ET.tostring(style,encoding="unicode")
graph_xml=ET.tostring(graph,encoding="unicode")
header=f"""<svg xmlns="{NS}" width="1200" height="420" viewBox="0 0 1200 420" role="img" aria-labelledby="title desc">
<title id="title">Ashwin — software engineer</title><desc id="desc">A bold dark personal banner with Ashwin's engineering focus and a green isometric GitHub contribution landscape.</desc>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#111522"/><stop offset="1" stop-color="#20283A"/></linearGradient><linearGradient id="panel" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#F3F6E8"/><stop offset="1" stop-color="#DCE9C9"/></linearGradient><pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="#FFFFFF" stroke-opacity=".055"/></pattern></defs>
{style_xml}<rect width="1200" height="420" rx="12" fill="url(#bg)"/><rect width="1200" height="360" rx="12" fill="url(#grid)"/><path d="M0 0H1200V8H0Z" fill="#C6F36B"/><path d="M0 8H12V420H0Z" fill="#C6F36B"/>
<g font-family="Arial,Helvetica,sans-serif"><text x="58" y="74" fill="#C6F36B" font-size="13" font-weight="700" letter-spacing="4">SOFTWARE ENGINEER / INDIA</text><text x="52" y="174" fill="#F7F7F2" font-family="Georgia,serif" font-size="104" font-weight="700" letter-spacing="-5">Ashwin.</text><rect x="60" y="202" width="54" height="4" rx="2" fill="#FF795B"/><text x="60" y="242" fill="#F7F7F2" font-size="19" font-weight="700" letter-spacing="1.7">BUILDING PRACTICAL SOFTWARE</text><text x="60" y="278" fill="#B8C0D0" font-size="14" letter-spacing="1.1">C# / .NET  ·  SQL SERVER  ·  WEB &amp; AI</text><g transform="translate(60 350)" font-size="10" font-family="monospace" letter-spacing="1.4"><rect width="102" height="25" rx="12" fill="#C6F36B"/><text x="51" y="17" text-anchor="middle" fill="#18211B">BACKEND</text><rect x="112" width="94" height="25" rx="12" fill="#343D54"/><text x="159" y="17" text-anchor="middle" fill="#F7F7F2">WEB APPS</text><rect x="216" width="112" height="25" rx="12" fill="#343D54"/><text x="272" y="17" text-anchor="middle" fill="#F7F7F2">AUTOMATION</text></g></g>
<rect x="590" y="20" width="582" height="380" rx="10" fill="url(#panel)" stroke="#FFFFFF" stroke-opacity=".3"/><text x="616" y="51" fill="#3E5B35" font-family="monospace" font-size="10" letter-spacing="2">GITHUB CONTRIBUTIONS</text><svg x="605" y="58" width="552" height="320" viewBox="0 120 1280 730" preserveAspectRatio="xMidYMid meet">{graph_xml}</svg><text x="1144" y="389" text-anchor="end" fill="#62765B" font-family="monospace" font-size="9" letter-spacing="1">ACTIVITY / 12 MONTHS</text></svg>"""
OUTPUT.write_text(header,encoding="utf-8")
print(f"Updated {OUTPUT}")
