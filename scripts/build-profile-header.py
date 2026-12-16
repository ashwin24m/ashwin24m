#!/usr/bin/env python3
"""Build a unified profile header using the generated 3D contribution graph."""
from copy import deepcopy
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "profile-3d-contrib" / "profile-green-animate.svg"
OUTPUT = ROOT / "assets" / "header.svg"
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)

tree = ET.parse(SOURCE)
source_root = tree.getroot()
style = source_root.find(f"{{{NS}}}style")
graph_group = next(
    (child for child in source_root if child.tag == f"{{{NS}}}g"),
    None,
)
if style is None or graph_group is None:
    raise RuntimeError("Could not find SVG styles or contribution graph group")

style_xml = ET.tostring(style, encoding="unicode")
graph_xml = ET.tostring(graph_group, encoding="unicode")
header = f"""<svg xmlns="{NS}" width="1200" height="340" viewBox="0 0 1200 340" role="img" aria-labelledby="title desc">
<title id="title">Ashwin — software engineer and GitHub contributions</title>
<desc id="desc">Personal profile header with engineering focus on the left and an animated isometric GitHub contribution landscape on the right.</desc>
{style_xml}
<rect width="1200" height="340" rx="8" fill="#F7F4EA"/>
<rect width="16" height="340" fill="#284BFF"/>
<rect x="16" width="1184" height="10" fill="#FF5630"/>
<g font-family="Arial,sans-serif">
<text x="62" y="82" fill="#284BFF" font-size="14" font-weight="700" letter-spacing="3">HELLO, I'M</text>
<text x="56" y="184" fill="#171923" font-family="Georgia,serif" font-size="96" font-weight="700" letter-spacing="-4">Ashwin.</text>
<text x="62" y="230" fill="#FF5630" font-size="20" font-weight="700" letter-spacing="2">SOFTWARE ENGINEER</text>
<text x="62" y="268" fill="#55596A" font-size="13" letter-spacing="1">C# / .NET  ·  SQL SERVER  ·  WEB DEVELOPMENT</text>
<path d="M62 294H505" stroke="#D8D4C9"/>
<text x="505" y="316" text-anchor="end" fill="#6C7080" font-family="monospace" font-size="9" letter-spacing="1">PERSONAL PROFILE / INDIA</text>
</g>
<svg x="535" y="12" width="650" height="316" viewBox="0 95 1280 700" preserveAspectRatio="xMidYMid meet">
{graph_xml}
</svg>
</svg>
"""
OUTPUT.write_text(header, encoding="utf-8")
print(f"Updated {OUTPUT}")
