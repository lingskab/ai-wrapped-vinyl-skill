#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将 report_data.json 与可选封面原画一键打包为单文件自包含《年度 AI 使用报告》HTML。
支持自定义 6:4 野兽派水粉剪纸插画，未提供图片时自动内置高质量矢量剪纸 SVG 兜底。
"""
import argparse
import base64
import json
import mimetypes
from pathlib import Path

# 无外图时使用的内置 6:4 暖底几何水粉剪纸黑胶 SVG 兜底（可直接被 Canvas 零跨域导出）
DEFAULT_VINYL_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 600">
  <rect width="960" height="600" fill="#F3EFE6"/>
  <rect x="78" y="96" width="168" height="106" rx="4" fill="#F25F4C" transform="rotate(-38 162 149)"/>
  <rect x="262" y="42" width="184" height="96" rx="4" fill="#ECC94B" transform="rotate(-7 354 90)"/>
  <rect x="468" y="72" width="152" height="96" rx="4" fill="#6E9F4A" transform="rotate(30 544 120)"/>
  <rect x="78" y="256" width="130" height="136" rx="4" fill="#F6E9B8" transform="rotate(-7 143 324)"/>
  <rect x="130" y="388" width="136" height="118" rx="4" fill="#6E9F4A" transform="rotate(38 198 447)"/>
  <rect x="278" y="444" width="154" height="100" rx="4" fill="#DCEAD0" transform="rotate(6 355 494)"/>
  <rect x="424" y="410" width="160" height="102" rx="4" fill="#F25F4C" transform="rotate(-32 504 461)"/>
  <rect x="738" y="66" width="110" height="156" rx="4" fill="#6E9F4A" transform="rotate(-28 793 144)"/>
  <rect x="774" y="236" width="112" height="148" rx="4" fill="#ECC94B" transform="rotate(-3 830 310)"/>
  <rect x="736" y="396" width="104" height="148" rx="4" fill="#AE382A" transform="rotate(28 788 470)"/>
  <circle cx="352" cy="300" r="124" fill="#111111"/>
  <circle cx="352" cy="300" r="44" fill="#F25F4C"/>
  <circle cx="352" cy="300" r="9" fill="#F3EFE6"/>
  <path d="M518 148 L472 296 L396 364" fill="none" stroke="#CFA724" stroke-width="24" stroke-linecap="square" stroke-linejoin="miter"/>
  <rect x="526" y="156" width="38" height="270" rx="2" fill="#7F52BD" transform="rotate(14 545 291)"/>
  <rect x="582" y="218" width="34" height="196" rx="2" fill="#7F52BD" transform="rotate(14 599 316)"/>
  <rect x="632" y="264" width="28" height="134" rx="2" fill="#E7DCF5" transform="rotate(14 646 331)"/>
  <path d="M624 58 A250 250 0 0 1 604 512" fill="none" stroke="#FBF9F4" stroke-width="30"/>
  <path d="M604 134 A185 185 0 0 1 590 452" fill="none" stroke="#FBF9F4" stroke-width="24"/>
</svg>"""

DEFAULT_BSIDE_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540">
  <rect width="960" height="540" fill="#F3EFE6"/>
  <rect x="782" y="54" width="110" height="118" rx="4" fill="#7F52BD" transform="rotate(-26 837 113)"/>
  <rect x="676" y="34" width="112" height="136" rx="4" fill="#DCEAD0" transform="rotate(14 732 102)"/>
  <rect x="596" y="84" width="66" height="156" rx="4" fill="#CFA724" transform="rotate(-28 629 162)"/>
  <rect x="486" y="148" width="128" height="116" rx="4" fill="#E7DCF5" transform="rotate(20 550 206)"/>
  <rect x="768" y="178" width="118" height="128" rx="4" fill="#F6E9B8" transform="rotate(-14 827 242)"/>
  <rect x="646" y="264" width="116" height="106" rx="4" fill="#F25F4C" transform="rotate(20 704 317)"/>
  <rect x="462" y="284" width="144" height="124" rx="4" fill="#DCEAD0" transform="rotate(-18 534 346)"/>
  <path d="M168 486 C96 446 66 374 78 308 C110 310 128 334 134 358 C108 310 112 272 138 258 C164 278 168 312 168 340 C176 286 202 272 224 286 C230 320 212 356 196 382 C226 364 246 376 244 404 C228 446 196 474 168 486 Z" fill="#6E9F4A"/>
  <circle cx="236" cy="272" r="56" fill="#7F52BD"/>
  <circle cx="236" cy="272" r="16" fill="#F3EFE6"/>
  <circle cx="322" cy="322" r="34" fill="#CFA724"/>
  <circle cx="322" cy="322" r="11" fill="#F3EFE6"/>
  <path d="M366 232 H456 L444 328 H378 Z" fill="#F25F4C"/>
  <path d="M454 252 H480 V296 H450" fill="none" stroke="#F25F4C" stroke-width="14"/>
  <path d="M412 222 C398 188 432 166 416 124" fill="none" stroke="#FBF9F4" stroke-width="14" stroke-linecap="round"/>
  <polygon points="258,392 344,370 364,474 280,498" fill="#FBF9F4"/>
  <polygon points="344,370 426,348 450,452 364,474" fill="#FBF9F4" stroke="#E0DCD3" stroke-width="2"/>
  <rect x="468" y="408" width="76" height="24" rx="2" fill="#111111" transform="rotate(14 506 420)"/>
</svg>"""


def to_data_uri(img_path: str | None, fallback_svg: str) -> str:
    if img_path:
        p = Path(img_path)
        if p.exists():
            mime, _ = mimetypes.guess_type(str(p))
            mime = mime or "image/jpeg"
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
            return f"data:{mime};base64,{b64}"
    b64 = base64.b64encode(fallback_svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def main():
    skill_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="构建单文件《年度 AI 使用报告》HTML")
    parser.add_argument("--data", required=True, help="report_data.json 路径")
    parser.add_argument("--out", default="ai-annual-report.html", help="输出 HTML 路径")
    parser.add_argument("--vinyl-img", default=None, help="可选：封面与票根的 16:9 剪纸插画路径")
    parser.add_argument("--bside-img", default=None, help="可选：第04幕 A/B 面项目的 16:9 剪纸插画路径")
    args = parser.parse_args()

    data_obj = json.loads(Path(args.data).read_text(encoding="utf-8"))
    template = (skill_root / "assets" / "template.html").read_text(encoding="utf-8")

    vinyl_uri = to_data_uri(args.vinyl_img, DEFAULT_VINYL_SVG)
    bside_uri = to_data_uri(args.bside_img, DEFAULT_BSIDE_SVG)

    title = data_obj.get("title", "2026年度AI使用报告")
    safe_json = json.dumps(data_obj, ensure_ascii=False).replace("</", "<\\/")

    out_html = (
        template.replace("__PAGE_TITLE__", title)
        .replace("__VINYL_DATA_URI__", vinyl_uri)
        .replace("__BSIDE_DATA_URI__", bside_uri)
        .replace("__REPORT_DATA_JSON__", safe_json)
    )

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(out_html, encoding="utf-8")
    print(f"构建成功：{out_path} ({len(out_html):,} bytes)")


if __name__ == "__main__":
    main()
