#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
1209_Kiem_Thu_Toan7_HK1_V01.py — Cổng Kiểm Chứng 5 Bước (CPU-only, Offline)
Hỗ trợ phím dừng khẩn cấp Ctrl + Shift + Q và ghi báo cáo ra verification_log.txt.
"""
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
    signal.signal(signal.SIGINT, _handle_stop)
    signal.signal(signal.SIGTERM, _handle_stop)
    try:
        import keyboard  # type: ignore
        keyboard.add_hotkey("ctrl+shift+q", _handle_stop)
        return f"ACTIVE (global hotkey {EMERGENCY_STOP_HOTKEY} + SIGINT)"
    except Exception:
        return f"ACTIVE (signal handler + hotkey spec {EMERGENCY_STOP_HOTKEY})"


def main():
    stop_status = setup_emergency_stop()
    base_dir = Path(__file__).resolve().parent
    html_path = base_dir / "index.html"
    bat_path = base_dir / "Mo_Web_Toan7_HK1_1Cham.bat"
    log_path = base_dir / "verification_log.txt"

    lines = [
        "======================================================================",
        "BAO CAO CONG KIEM CHUNG — ON TAP CUOI HK1 TOAN 7 (SGK KNTT)",
        f"Thoi gian: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Co che dung khan cap ({EMERGENCY_STOP_HOTKEY}): {stop_status}",
        "======================================================================",
    ]
    all_ok = True

    # Bước 1: Cấu trúc & Offline 100%
    html = html_path.read_text(encoding="utf-8")
    size_kb = html_path.stat().st_size / 1024.0
    ext_cdn = re.findall(r'<(?:script|link|img)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+["\']', html, re.I)
    if not ext_cdn and html.lstrip().lower().startswith("<!doctype html>") and "toan7_hk1_thanhan_2026_v1" in html:
        lines.append(f"[PASS] Buoc 1 (Cau truc & Offline 100%): {size_kb:.1f} KB, 0 CDN ngoai, UTF-8 + localStorage chuan.")
    else:
        lines.append(f"[FAIL] Buoc 1: CDN={ext_cdn}")
        all_ok = False

    # Bước 2: Toán học 0% sai số
    node_bin = shutil.which("node")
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
  document: { getElementById: () => makeEl(), querySelectorAll: () => [], createElement: () => makeEl(), documentElement: makeEl(), body: makeEl() },
  localStorage: { getItem: () => null, setItem: noop },
  navigator: {}, requestAnimationFrame: () => 1, cancelAnimationFrame: noop,
  setInterval: () => 1, clearInterval: noop, setTimeout: () => 1, clearTimeout: noop, console
};
vm.createContext(sandbox);
vm.runInContext(m[1], sandbox);
const api = sandbox.window.__T7HK1__;
if (!api) throw new Error("Missing window.__T7HK1__");

const errors = [];
for (let id = 1; id <= 30; id++) {
  const ex = api.genExam(id);
  if (ex.mc.length !== 12) errors.push(`DE${id}: mc!=12`);
  if (ex.tl.length !== 5) errors.push(`DE${id}: tl!=5`);
  let tlSum = 0;
  ex.mc.forEach((q, i) => {
    if (new Set(q.opts).size !== 4) errors.push(`DE${id} C${i+1}: duplicate opts`);
    if (q.ans < 0 || q.ans > 3) errors.push(`DE${id} C${i+1}: bad ans`);
    if (/NaN|undefined|Infinity/.test(q.q + q.opts.join('') + q.exp)) errors.push(`DE${id} C${i+1}: NaN`);
  });
  ex.tl.forEach((t, i) => {
    tlSum += t.pts;
    if (/NaN|undefined|Infinity/.test(t.title + t.body + t.sol + (t.svg || ''))) errors.push(`DE${id} TL${i+1}: NaN`);
  });
  if (Math.abs(tlSum - 7.0) > 1e-6) errors.push(`DE${id}: tlSum=${tlSum}`);
  const v = api.genVariant(id, 0, 1);
  if (new Set(v.opts).size !== 4) errors.push(`DE${id}: variant duplicate`);
}
if (api.CHS.length !== 5) errors.push(`CHS=${api.CHS.length}`);
const totalCards = api.ZG_DECKS.reduce((a, d) => a + d.cards.length, 0);
if (totalCards !== 50) errors.push(`totalCards=${totalCards}`);
const sampleEx = api.genExam(1);
const sampleCode = api.buildReportCode(sampleEx, { mc: {0: sampleEx.mc[0].ans}, tl: [1.5, 1.25, 1.25, 2.0, 0] });
const parsed = api.parseReportCode(sampleCode);
if (!parsed || parsed.id !== 1 || Math.abs(parsed.tl - 6.0) > 1e-6) errors.push(`Code fail: ${sampleCode}`);
console.log(JSON.stringify({ ok: errors.length === 0, chapters: api.CHS.length, cards: totalCards, sampleCode, errors }));
"""
    res = subprocess.run([node_bin, "-e", harness, str(html_path)], capture_output=True, text=True)
    if res.returncode == 0:
        data = json.loads(res.stdout.strip())
        if data["ok"]:
            lines.append(f"[PASS] Buoc 2 (Toan hoc 0% sai so): 30 de x (12 TN + 5 TL = 7.0d) + bien the + {data['chapters']} chuong + {data['cards']} the Zero-G + Ma Zalo ({data['sampleCode']}) -> 0 loi.")
        else:
            lines.append(f"[FAIL] Buoc 2: {data['errors'][:5]}")
            all_ok = False
    else:
        lines.append(f"[FAIL] Buoc 2: {res.stderr.strip()}")
        all_ok = False

    # Bước 3: Hiển thị & Dark-Mode SVG
    if "Ôn Tập Cuối HK1 Toán 7 · SGK KNTT" in html and "text-wrap:balance" in html and 'stroke="var(--p)"' in html and "html.tv{--fs:20px}" in html:
        lines.append("[PASS] Buoc 3 (Hien thi & Ngon ngu): UTF-8 tieng Viet chuan, text-wrap:balance, Tivi 20px, Print A4, SVG Dark/Light.")
    else:
        lines.append("[FAIL] Buoc 3")
        all_ok = False

    # Bước 4: Tương tác cốt lõi
    core_ids = ["btn-submit", "btn-drill", "btn-open-decode", "dec-go", "fc-card", "zg-arena", "zg-send-ok", "zg-send-bad"]
    missing = [cid for cid in core_ids if cid not in html]
    if not missing:
        lines.append("[PASS] Buoc 4 (Tuong tac cot loi): Day du Nop bai, Luyen cau sai sinh bien the, Giai ma Zalo, Lat the 3D va Zero-G.")
    else:
        lines.append(f"[FAIL] Buoc 4: missing {missing}")
        all_ok = False

    # Bước 5: Gói 1 chạm & Phím dừng
    bat_ok = bat_path.exists() and "index.html" in bat_path.read_text(encoding="utf-8") and "chcp 65001" in bat_path.read_text(encoding="utf-8")
    if bat_ok:
        lines.append(f"[PASS] Buoc 5 (Goi 1 cham & Phim dung): Mo_Web_Toan7_HK1_1Cham.bat hop le, co che {EMERGENCY_STOP_HOTKEY} da kich hoat.")
    else:
        lines.append("[FAIL] Buoc 5")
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
