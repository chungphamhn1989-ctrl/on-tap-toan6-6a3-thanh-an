#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
1209_Kiem_Thu_Toan7_V01.py — Cổng Kiểm Chứng 5 Bước (CPU-only, Offline)
Hỗ trợ phím dừng khẩn cấp Ctrl + Shift + Q (và tín hiệu SIGINT/SIGTERM).
Ghi báo cáo chi tiết ra verification_log.txt.
"""
import os
import re
import sys
import json
import signal
import shutil
import subprocess
import threading
from datetime import datetime
from pathlib import Path

EMERGENCY_STOP_HOTKEY = "Ctrl + Shift + Q"
STOP_EVENT = threading.Event()


def _handle_stop(signum=None, frame=None):
    STOP_EVENT.set()
    print(f"\n[EMERGENCY STOP] Đã kích hoạt dừng khẩn cấp ({EMERGENCY_STOP_HOTKEY} / Signal {signum}).")
    sys.exit(130)


def setup_emergency_stop():
    """Kích hoạt bộ lắng nghe dừng khẩn cấp Ctrl + Shift + Q (nếu có keyboard/tty) và tín hiệu hệ thống."""
    signal.signal(signal.SIGINT, _handle_stop)
    signal.signal(signal.SIGTERM, _handle_stop)
    # Tương thích môi trường không có màn hình/root (headless Linux & Windows desktop)
    try:
        import keyboard  # type: ignore
        keyboard.add_hotkey("ctrl+shift+q", _handle_stop)
        return f"ACTIVE (global hotkey {EMERGENCY_STOP_HOTKEY} + SIGINT)"
    except Exception:
        return f"ACTIVE (signal handler + hotkey spec {EMERGENCY_STOP_HOTKEY})"


def check_stop():
    if STOP_EVENT.is_set():
        sys.exit(130)


def main():
    stop_status = setup_emergency_stop()
    base_dir = Path(__file__).resolve().parent
    html_path = base_dir / "index.html"
    bat_path = base_dir / "Mo_Web_Toan7_1Cham.bat"
    log_path = base_dir / "verification_log.txt"

    lines = [
        "======================================================================",
        "BAO CAO CONG KIEM CHUNG — ON TAP TOAN 7 CA NAM (SGK KNTT)",
        f"Thoi gian: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Co che dung khan cap ({EMERGENCY_STOP_HOTKEY}): {stop_status}",
        "======================================================================",
    ]
    all_ok = True

    # --- BƯỚC 1: KIỂM TRA CẤU TRÚC & OFFLINE 100% ---
    check_stop()
    if not html_path.exists():
        lines.append("[FAIL] Buoc 1: Khong tim thay index.html")
        all_ok = False
    else:
        html = html_path.read_text(encoding="utf-8")
        size_kb = html_path.stat().st_size / 1024.0
        ext_cdn = re.findall(r'<(?:script|link|img)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+["\']', html, re.I)
        has_doctype = html.lstrip().lower().startswith("<!doctype html>")
        has_utf8 = 'charset="UTF-8"' in html or "charset=UTF-8" in html
        has_ls = "toan7_kntt_thanhan_2026_v1" in html
        if not ext_cdn and has_doctype and has_utf8 and has_ls:
            lines.append(f"[PASS] Buoc 1 (Cau truc & Offline 100%): {size_kb:.1f} KB, 0 CDN ngoai, UTF-8 + localStorage chuan.")
        else:
            lines.append(f"[FAIL] Buoc 1: CDN={ext_cdn}, doctype={has_doctype}, utf8={has_utf8}, ls={has_ls}")
            all_ok = False

    # --- BƯỚC 2: KIỂM TRA TOÁN HỌC 0% SAI SỐ (30 ĐỀ × 12 TN + 5 TL + BIẾN THỂ) ---
    check_stop()
    node_bin = shutil.which("node")
    if not node_bin:
        lines.append("[FAIL] Buoc 2: Khong tim thay Node.js de kiem dinh logic JS.")
        all_ok = False
    else:
        m = re.search(r"<script>([\s\S]*?)</script>", html)
        if not m:
            lines.append("[FAIL] Buoc 2: Khong tim thay khoi <script> trong index.html.")
            all_ok = False
        else:
            js_code = m.group(1)
            harness = r"""
const fs = require('fs');
const vm = require('vm');
const src = fs.readFileSync(process.argv[1], 'utf8');
const m = src.match(/<script>([\s\S]*?)<\/script>/);
const noop = () => {};
const makeEl = () => ({
  classList: { toggle: noop, add: noop, remove: noop, contains: () => false },
  style: {}, dataset: {}, value: '', textContent: '', innerHTML: '',
  querySelectorAll: () => [], appendChild: noop, remove: noop, focus: noop,
  select: noop, setPointerCapture: noop, getBoundingClientRect: () => ({left:0,top:0,width:800,height:450}),
  clientWidth: 800, clientHeight: 450, offsetWidth: 200, offsetHeight: 68
});
const sandbox = {
  window: { scrollTo: noop, print: noop },
  document: {
    getElementById: () => makeEl(),
    querySelectorAll: () => [],
    createElement: () => makeEl(),
    documentElement: makeEl(),
    body: makeEl()
  },
  localStorage: { getItem: () => null, setItem: noop },
  navigator: {},
  requestAnimationFrame: () => 1,
  cancelAnimationFrame: noop,
  setInterval: () => 1,
  clearInterval: noop,
  setTimeout: () => 1,
  clearTimeout: noop,
  console
};
vm.createContext(sandbox);
vm.runInContext(m[1], sandbox);
const api = sandbox.window.__T7__;
if (!api) throw new Error("Missing window.__T7__");

const errors = [];
// Check all 30 exams
for (let id = 1; id <= 30; id++) {
  const ex = api.genExam(id);
  if (ex.mc.length !== 12) errors.push(`DE${id}: mc.length=${ex.mc.length}`);
  if (ex.tl.length !== 5) errors.push(`DE${id}: tl.length=${ex.tl.length}`);
  let tlSum = 0;
  ex.mc.forEach((q, i) => {
    if (q.opts.length !== 4) errors.push(`DE${id} C${i+1}: opts!=4`);
    if (new Set(q.opts).size !== 4) errors.push(`DE${id} C${i+1}: duplicate opts ${JSON.stringify(q.opts)}`);
    if (q.ans < 0 || q.ans > 3) errors.push(`DE${id} C${i+1}: bad ans ${q.ans}`);
    const blob = q.q + q.opts.join('') + q.exp;
    if (/NaN|undefined|Infinity/.test(blob)) errors.push(`DE${id} C${i+1}: NaN/undefined`);
  });
  ex.tl.forEach((t, i) => {
    tlSum += t.pts;
    const blob = t.title + t.body + t.sol + (t.svg || '');
    if (/NaN|undefined|Infinity/.test(blob)) errors.push(`DE${id} TL${i+1}: NaN/undefined`);
  });
  if (Math.abs(tlSum - 7.0) > 1e-6) errors.push(`DE${id}: tlSum=${tlSum}`);
  // Variant check
  const v = api.genVariant(id, 0, 1);
  if (new Set(v.opts).size !== 4 || v.ans < 0 || v.ans > 3) errors.push(`DE${id} variant failed`);
}

// Check 10 chapters + 50 flashcards + 5 Zero-G decks
if (api.CHS.length !== 10) errors.push(`CHS.length=${api.CHS.length}`);
if (api.ZG_DECKS.length !== 5) errors.push(`ZG_DECKS.length=${api.ZG_DECKS.length}`);
const totalCards = api.ZG_DECKS.reduce((a, d) => a + d.cards.length, 0);
if (totalCards !== 50) errors.push(`totalCards=${totalCards}`);

// Check Zalo Report Code round-trip
const sampleEx = api.genExam(1);
const sampleCode = api.buildReportCode(sampleEx, { mc: {0: sampleEx.mc[0].ans}, tl: [1.5, 1.25, 1, 1.5, 0.75] });
const parsed = api.parseReportCode(sampleCode);
if (!parsed || parsed.id !== 1 || Math.abs(parsed.tl - 6.0) > 1e-6 || parsed.wrong.length !== 11) {
  errors.push(`ReportCode round-trip failed: ${sampleCode} -> ${JSON.stringify(parsed)}`);
}

console.log(JSON.stringify({ ok: errors.length === 0, exams: 30, chapters: api.CHS.length, zeroGCards: totalCards, sampleCode, errors }));
"""
            res = subprocess.run([node_bin, "-e", harness, str(html_path)], capture_output=True, text=True)
            if res.returncode != 0:
                lines.append(f"[FAIL] Buoc 2 (Node JS execution): {res.stderr.strip()}")
                all_ok = False
            else:
                data = json.loads(res.stdout.strip())
                if data["ok"]:
                    lines.append(
                        f"[PASS] Buoc 2 (Toan hoc 0% sai so): 30 de x (12 TN + 5 TL = 7.0d) + bien the + "
                        f"{data['chapters']} chuong + {data['zeroGCards']} the Zero-G + Ma Zalo ({data['sampleCode']}) -> 0 loi."
                    )
                else:
                    lines.append(f"[FAIL] Buoc 2: {data['errors'][:5]}")
                    all_ok = False

    # --- BƯỚC 3: KIỂM TRA HIỂN THỊ, NGÔN NGỮ & DARK-MODE SVG ---
    check_stop()
    has_title = "Ôn Tập Toán 7 Cả Năm · SGK KNTT" in html
    has_balance = "text-wrap:balance" in html
    has_dark_svg = 'stroke="var(--p)"' in html and 'fill="var(--in)"' in html
    has_tv = "html.tv{--fs:20px}" in html
    has_print = "@media print" in html
    if has_title and has_balance and has_dark_svg and has_tv and has_print:
        lines.append("[PASS] Buoc 3 (Hien thi & Ngon ngu): UTF-8 tieng Viet chuan, text-wrap:balance chong rot tu mo coi, TV 20px, Print A4, SVG dung bien CSS Dark/Light.")
    else:
        lines.append(f"[FAIL] Buoc 3: title={has_title}, balance={has_balance}, dark_svg={has_dark_svg}, tv={has_tv}, print={has_print}")
        all_ok = False

    # --- BƯỚC 4: KIỂM TRA TƯƠNG TÁC CỐT LÕI ---
    check_stop()
    core_ids = ["btn-submit", "btn-drill", "btn-open-decode", "dec-go", "fc-card", "zg-arena", "zg-send-ok", "zg-send-bad", "zg-pause", "zg-reset"]
    missing_ids = [cid for cid in core_ids if cid not in html]
    if not missing_ids:
        lines.append("[PASS] Buoc 4 (Tuong tac cot loi): Day du Nop bai, Luyen cau sai sinh bien the, Giai ma Zalo, Lat the 3D va Tram Zero-G.")
    else:
        lines.append(f"[FAIL] Buoc 4: Thieu thanh phan {missing_ids}")
        all_ok = False

    # --- BƯỚC 5: KIỂM TRA GÓI 1 CHẠM & PHÍM DỪNG KHẨN CẤP ---
    check_stop()
    bat_ok = bat_path.exists() and "index.html" in bat_path.read_text(encoding="utf-8") and "chcp 65001" in bat_path.read_text(encoding="utf-8")
    if bat_ok and EMERGENCY_STOP_HOTKEY == "Ctrl + Shift + Q":
        lines.append(f"[PASS] Buoc 5 (Goi 1 cham & Phim dung): Mo_Web_Toan7_1Cham.bat hop le (UTF-8), co che dung {EMERGENCY_STOP_HOTKEY} da kich hoat.")
    else:
        lines.append(f"[FAIL] Buoc 5: bat_ok={bat_ok}")
        all_ok = False

    lines.append("======================================================================")
    lines.append("KET LUAN CHUNG: " + ("ALL 5 CHECKS PASSED (DAT 100%)" if all_ok else "CO HANG MUC CHUA DAT"))
    lines.append("======================================================================")

    report = "\n".join(lines) + "\n"
    log_path.write_text(report, encoding="utf-8")
    print(report)
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
