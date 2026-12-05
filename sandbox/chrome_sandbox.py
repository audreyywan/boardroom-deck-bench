"""Lightweight 16:9 Headless-Chromium Slide Sandbox using Chrome DevTools Protocol (CDP)."""

from __future__ import annotations

import asyncio
import base64
import io
import json
import os
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import websockets
from PIL import Image, ImageDraw

SLIDE_WIDTH = 1280
SLIDE_HEIGHT = 720

AUDIT_JS = r"""
(() => {
  const SLIDE_W = 1280;
  const SLIDE_H = 720;

  function rgbToHex(rgb) {
    if (!rgb || rgb === 'transparent' || rgb === 'rgba(0, 0, 0, 0)') return null;
    const m = rgb.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([0-9.]+))?\)/);
    if (!m) return null;
    if (m[4] !== undefined && parseFloat(m[4]) === 0) return null;
    const hex = [m[1], m[2], m[3]]
      .map(x => parseInt(x, 10).toString(16).padStart(2, '0'))
      .join('');
    return '#' + hex.toUpperCase();
  }

  function intersectArea(a, b) {
    const x1 = Math.max(a.left, b.left);
    const y1 = Math.max(a.top, b.top);
    const x2 = Math.min(a.right, b.right);
    const y2 = Math.min(a.bottom, b.bottom);
    if (x2 <= x1 || y2 <= y1) return 0;
    return (x2 - x1) * (y2 - y1);
  }

  const slides = Array.from(document.querySelectorAll('.slide'));
  const results = [];

  for (let idx = 0; idx < slides.length; idx++) {
    const slide = slides[idx];
    // Show only current slide for exact 1280x720 geometry
    slides.forEach((s, j) => {
      s.style.display = (j === idx) ? 'block' : 'none';
    });

    const sRect = slide.getBoundingClientRect();
    const textContent = (slide.innerText || '').trim();
    const words = textContent ? textContent.split(/\s+/).filter(Boolean) : [];
    const emojiMatches = textContent.match(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/gu) || [];

    const allEls = Array.from(slide.querySelectorAll('*'));
    const colorsUsed = new Set();
    const fontsUsed = new Set();
    const overflowBoxes = [];
    const clippedBoxes = [];
    const tinyTextBoxes = [];
    const leafBoxes = [];
    const bars = [];
    const cardTops = [];
    let titleTop = null;

    // Include slide background color
    const slideCs = getComputedStyle(slide);
    const slideBg = rgbToHex(slideCs.backgroundColor);
    if (slideBg) colorsUsed.add(slideBg);
    if (slideCs.backgroundImage && slideCs.backgroundImage.includes('gradient')) {
      colorsUsed.add('GRADIENT:' + slideCs.backgroundImage.slice(0, 60));
    }

    for (const el of allEls) {
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) continue;

      const r = el.getBoundingClientRect();
      if (r.width < 1 || r.height < 1) continue;

      const relBox = {
        tag: el.tagName.toLowerCase(),
        cls: (el.className && typeof el.className === 'string') ? el.className : '',
        left: r.left - sRect.left,
        top: r.top - sRect.top,
        right: r.right - sRect.left,
        bottom: r.bottom - sRect.top,
        width: r.width,
        height: r.height,
        text: (el.innerText || '').trim().slice(0, 40)
      };

      // Colors & fonts
      const fg = rgbToHex(cs.color);
      const bg = rgbToHex(cs.backgroundColor);
      if (fg) colorsUsed.add(fg);
      if (bg) colorsUsed.add(bg);
      if (cs.backgroundImage && cs.backgroundImage.includes('gradient')) {
        colorsUsed.add('GRADIENT:' + cs.backgroundImage.slice(0, 60));
      }
      const primaryFont = (cs.fontFamily || '').split(',')[0].replace(/['"]/g, '').trim();
      if (primaryFont) fontsUsed.add(primaryFont);

      // Title Y alignment
      if ((el.tagName === 'H1' || el.classList.contains('slide-title')) && titleTop === null) {
        titleTop = relBox.top;
      }

      // Card alignment
      if (el.classList.contains('card')) {
        cardTops.push(relBox.top);
      }

      // Bar chart elements
      if (el.hasAttribute('data-bar-value')) {
        bars.push({
          label: el.getAttribute('data-bar-label') || '',
          value: parseFloat(el.getAttribute('data-bar-value')),
          height_px: r.height,
          width_px: r.width
        });
      }

      // Viewport boundary clipping
      if (relBox.right > SLIDE_W + 2 || relBox.bottom > SLIDE_H + 2 || relBox.left < -2 || relBox.top < -2) {
        clippedBoxes.push(relBox);
      }

      // Internal text overflow (scrollHeight > clientHeight)
      if (el.scrollHeight > el.clientHeight + 3 || el.scrollWidth > el.clientWidth + 3) {
        if (['div', 'p', 'td', 'th', 'li', 'section', 'article', 'table'].includes(relBox.tag)) {
          overflowBoxes.push({
            ...relBox,
            scrollHeight: el.scrollHeight,
            clientHeight: el.clientHeight,
            scrollWidth: el.scrollWidth,
            clientWidth: el.clientWidth
          });
        }
      }

      // Tiny text check
      const hasDirectText = Array.from(el.childNodes).some(
        n => n.nodeType === Node.TEXT_NODE && n.textContent.trim().length > 0
      );
      if (hasDirectText) {
        const fontSize = parseFloat(cs.fontSize);
        if (fontSize < 11) {
          tinyTextBoxes.push({ ...relBox, fontSize });
        }
        leafBoxes.push(relBox);
      }
    }

    // Detect pairwise overlaps among text-bearing leaf boxes (ignoring ancestor/descendant)
    const overlaps = [];
    for (let i = 0; i < leafBoxes.length; i++) {
      for (let j = i + 1; j < leafBoxes.length; j++) {
        const a = leafBoxes[i];
        const b = leafBoxes[j];
        const area = intersectArea(a, b);
        if (area > 4) {
          const minArea = Math.min(a.width * a.height, b.width * b.height);
          const ratio = minArea > 0 ? area / minArea : 0;
          if (ratio > 0.05) {
            overlaps.push({ a, b, area, ratio });
          }
        }
      }
    }

    // Approximate ink area fraction for whitespace ratio
    let coveredArea = 0;
    for (const b of leafBoxes) {
      coveredArea += Math.min(b.width * b.height, SLIDE_W * SLIDE_H);
    }
    const whitespaceRatio = Math.max(0, 1 - Math.min(1, coveredArea / (SLIDE_W * SLIDE_H)));

    results.push({
      slide_index: idx,
      text: textContent,
      word_count: words.length,
      emoji_count: emojiMatches.length,
      title_top: titleTop,
      card_tops: cardTops,
      colors_used: Array.from(colorsUsed),
      fonts_used: Array.from(fontsUsed),
      bars,
      clipped_boxes: clippedBoxes,
      overflow_boxes: overflowBoxes,
      tiny_text_boxes: tinyTextBoxes,
      overlaps,
      whitespace_ratio: Math.round(whitespaceRatio * 1000) / 1000
    });
  }
  return results;
})()
"""


def _find_chrome() -> str:
    for candidate in (
        os.environ.get("CHROME_BIN"),
        "/home/ubuntu/.local/bin/google-chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ):
        if candidate and Path(candidate).exists():
            return candidate
    raise RuntimeError("No Chrome/Chromium binary found. Set CHROME_BIN.")


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


async def _cdp_call(ws, msg_id: int, method: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    await ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
    while True:
        raw = await ws.recv()
        data = json.loads(raw)
        if data.get("id") == msg_id:
            if "error" in data:
                raise RuntimeError(f"CDP error in {method}: {data['error']}")
            return data.get("result", {})


async def _audit_html_async(
    html_content: str,
    ws_url: str,
    capture_overlays_dir: Optional[Path] = None,
    overlay_prefix: str = "slide",
) -> Tuple[List[Dict[str, Any]], List[str]]:
    overlay_paths: List[str] = []
    async with websockets.connect(ws_url, max_size=32 * 1024 * 1024) as ws:
        mid = 1
        await _cdp_call(ws, mid, "Page.enable"); mid += 1
        await _cdp_call(
            ws,
            mid,
            "Emulation.setDeviceMetricsOverride",
            {
                "width": SLIDE_WIDTH,
                "height": SLIDE_HEIGHT,
                "deviceScaleFactor": 1,
                "mobile": False,
            },
        ); mid += 1

        # Load HTML via data URL or temporary file URL
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tf:
            tf.write(html_content)
            html_path = Path(tf.name)

        try:
            await _cdp_call(ws, mid, "Page.navigate", {"url": html_path.as_uri()}); mid += 1
            await asyncio.sleep(0.25)

            eval_res = await _cdp_call(
                ws,
                mid,
                "Runtime.evaluate",
                {"expression": AUDIT_JS, "returnByValue": True},
            ); mid += 1
            slide_audits: List[Dict[str, Any]] = eval_res["result"]["value"]

            if capture_overlays_dir is not None:
                capture_overlays_dir.mkdir(parents=True, exist_ok=True)
                for idx, audit in enumerate(slide_audits):
                    # Activate slide idx and capture screenshot
                    show_js = (
                        f"Array.from(document.querySelectorAll('.slide')).forEach("
                        f"(s, j) => s.style.display = (j === {idx}) ? 'block' : 'none');"
                    )
                    await _cdp_call(ws, mid, "Runtime.evaluate", {"expression": show_js}); mid += 1
                    shot = await _cdp_call(ws, mid, "Page.captureScreenshot", {"format": "png"}); mid += 1
                    png_bytes = base64.b64decode(shot["data"])
                    out_path = capture_overlays_dir / f"{overlay_prefix}_slide{idx+1}.png"
                    _draw_overlay(png_bytes, audit, out_path)
                    overlay_paths.append(str(out_path))
        finally:
            html_path.unlink(missing_ok=True)

    return slide_audits, overlay_paths


def _draw_overlay(png_bytes: bytes, audit: Dict[str, Any], out_path: Path) -> None:
    """Draw red/orange diagnostic bounding boxes onto the rendered slide screenshot."""
    img = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    draw = ImageDraw.Draw(img)

    # Red boxes for overlaps
    for ov in audit.get("overlaps", []):
        for box in (ov["a"], ov["b"]):
            draw.rectangle(
                [box["left"], box["top"], box["right"], box["bottom"]],
                outline=(220, 38, 38, 255),
                width=3,
            )
        draw.text((ov["a"]["left"] + 4, max(2, ov["a"]["top"] - 14)), "OVERLAP", fill=(220, 38, 38, 255))

    # Orange boxes for overflow/clipping
    for box in audit.get("clipped_boxes", []) + audit.get("overflow_boxes", []):
        draw.rectangle(
            [
                max(0, box["left"]),
                max(0, box["top"]),
                min(SLIDE_WIDTH - 1, box["right"]),
                min(SLIDE_HEIGHT - 1, box["bottom"]),
            ],
            outline=(234, 88, 12, 255),
            width=3,
        )
        draw.text(
            (max(4, box["left"] + 4), max(2, box["top"] + 4)),
            "OVERFLOW/CLIP",
            fill=(234, 88, 12, 255),
        )

    img.save(out_path)


class ChromeSlideSandbox:
    """Manages a single headless Chrome instance for auditing multiple HTML decks quickly."""

    def __init__(self) -> None:
        self._proc: Optional[subprocess.Popen] = None
        self._port: int = _free_port()
        self._user_data_dir: Optional[str] = None
        self._ws_url: Optional[str] = None

    def __enter__(self) -> "ChromeSlideSandbox":
        chrome_bin = _find_chrome()
        self._user_data_dir = tempfile.mkdtemp(prefix="deckbench_chrome_")
        self._proc = subprocess.Popen(
            [
                chrome_bin,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--disable-dev-shm-usage",
                f"--remote-debugging-port={self._port}",
                f"--user-data-dir={self._user_data_dir}",
                f"--window-size={SLIDE_WIDTH},{SLIDE_HEIGHT}",
                "about:blank",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        # Wait for DevTools target
        deadline = time.time() + 10.0
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{self._port}/json/list", timeout=1) as r:
                    targets = json.loads(r.read().decode("utf-8"))
                page_targets = [t for t in targets if t.get("type") == "page" and t.get("webSocketDebuggerUrl")]
                if page_targets:
                    self._ws_url = page_targets[0]["webSocketDebuggerUrl"]
                    return self
            except Exception:
                time.sleep(0.15)
        raise RuntimeError("Headless Chrome failed to expose CDP target within 10s")

    def audit_deck(
        self,
        html_content: str,
        capture_overlays_dir: Optional[Path] = None,
        overlay_prefix: str = "slide",
    ) -> Tuple[List[Dict[str, Any]], List[str]]:
        if not self._ws_url:
            raise RuntimeError("Sandbox not started — use as context manager")
        return asyncio.run(
            _audit_html_async(
                html_content,
                self._ws_url,
                capture_overlays_dir=capture_overlays_dir,
                overlay_prefix=overlay_prefix,
            )
        )

    def __exit__(self, exc_type, exc, tb) -> None:
        if self._proc is not None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self._proc.kill()
        if self._user_data_dir:
            shutil.rmtree(self._user_data_dir, ignore_errors=True)
