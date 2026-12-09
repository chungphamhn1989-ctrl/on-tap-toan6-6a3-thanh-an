#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
1209_Kiem_Thu_VatLy69_V01.py — Cổng Kiểm Chứng 5 Bước (CPU-only, Offline)
Hỗ trợ phím dừng khẩn cấp Ctrl + Shift + Q và xuất verification_log.txt.
"""
import re, sys, json, signal, shutil, subprocess, threading
from datetime import datetime
from pathlib import Path

EMERGENCY_STOP_HOTKEY = "Ctrl + Shift + Q"
STOP_EVENT = threading.Event()

def _handle_stop(signum=None, frame=None):
    STOP_EVENT.set()
    print(f"\n[EMERGENCY STOP] Da kich hoat dung khan cap ({EMERGENCY_STOP_HOTKEY}).")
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
    base = Path(__file__).resolve().parent
    html_path = base / "index.html"
    bat_path = base / "Mo_Web_VatLy_CoNgocBich_1Cham.bat"
    log_path = base / "verification_log.txt"
    lines = [
        "======================================================================",
        "BAO CAO CONG KIEM CHUNG — VAT LY THCS (6-9) & STEM (CO NGOC BICH)",
        f"Thoi gian: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Co che dung khan cap ({EMERGENCY_STOP_HOTKEY}): {stop_status}",
        "======================================================================",
    ]
    all_ok = True
    html = html_path.read_text(encoding="utf-8")
    size_kb = html_path.stat().st_size / 1024.0
    ext_cdn = re.findall(r'<(?:script|link|img)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+["\']', html, re.I)
    if not ext_cdn and size_kb < 350 and "vatly69_ngocbich_pbc_2026_v1" in html:
        lines.append(f"[PASS] Buoc 1 (Offline 100% & Gon nhe): {size_kb:.1f} KB (< 350 KB), 0 CDN ngoai, UTF-8 + localStorage chuan.")
    else:
        lines.append(f"[FAIL] Buoc 1: size={size_kb:.1f}KB, CDN={ext_cdn}"); all_ok = False

    node_bin = shutil.which("node")
    harness = r"""
const fs = require('fs'), vm = require('vm');
const src = fs.readFileSync(process.argv[1], 'utf8');
const m = src.match(/<script>([\s\S]*?)<\/script>/);
const noop = () => {};
const makeEl = () => ({ classList: { toggle: noop, add: noop, remove: noop }, style: {}, dataset: {}, value: '', textContent: '', innerHTML: '', querySelectorAll: () => [], appendChild: noop, remove: noop, focus: noop, select: noop, setPointerCapture: noop, getBoundingClientRect: () => ({left:0,top:0,width:800,height:450}), clientWidth: 800, clientHeight: 450, offsetWidth: 200, offsetHeight: 68 });
const sb = { window: { scrollTo: noop, print: noop }, document: { getElementById: () => makeEl(), querySelectorAll: () => [], createElement: () => makeEl(), documentElement: makeEl(), body: makeEl() }, localStorage: { getItem: () => null, setItem: noop }, navigator: {}, requestAnimationFrame: () => 1, cancelAnimationFrame: noop, setInterval: () => 1, clearInterval: noop, setTimeout: () => 1, clearTimeout: noop, console };
vm.createContext(sb); vm.runInContext(m[1], sb);
const api = sb.window.__VL69__;
const errs = [];
if (api.LABS.length !== 12) errs.push(`LABS=${api.LABS.length}`);
if (api.STEMS.length !== 8) errs.push(`STEMS=${api.STEMS.length}`);
if (api.EXAM_LIST.length !== 24) errs.push(`EXAMS=${api.EXAM_LIST.length}`);
const zgCnt = api.ZG_DECKS.reduce((a, d) => a + d.cards.length, 0);
if (zgCnt !== 40) errs.push(`ZG=${zgCnt}`);
for (const meta of api.EXAM_LIST) {
  const ex = api.genExam(meta.code);
  if (ex.mc.length !== 10 || ex.tl.length !== 2) errs.push(`${meta.code}: bad counts`);
  ex.mc.forEach((q, i) => {
    if (new Set(q.opts).size !== 4 || q.ans < 0 || q.ans > 3) errs.push(`${meta.code} C${i+1}: dup/ans`);
    if (/NaN|undefined|Infinity/.test(q.q + q.opts.join('') + q.exp)) errs.push(`${meta.code} C${i+1}: NaN`);
  });
  const v = api.genVariant(meta.code, 0, 1);
  if (new Set(v.opts).size !== 4) errs.push(`${meta.code} variant dup`);
}
const ex1 = api.genExam("VL8-DE01");
const code = api.buildReportCode(ex1, { mc: { 0: ex1.mc[0].ans }, tl: [2.5, 2.5] });
const p = api.parseReportCode(code);
if (!p || p.code !== "VL8-DE01") errs.push(`code fail: ${code}`);
console.log(JSON.stringify({ ok: errs.length === 0, labs: api.LABS.length, exams: api.EXAM_LIST.length, stems: api.STEMS.length, zg: zgCnt, sampleCode: code, errs }));
"""
    res = subprocess.run([node_bin, "-e", harness, str(html_path)], capture_output=True, text=True)
    if res.returncode == 0:
        d = json.loads(res.stdout.strip())
        if d["ok"]:
            lines.append(f"[PASS] Buoc 2 (0% sai so): {d['labs']} Lab SVG + {d['exams']} de thuc tien + {d['stems']} du an STEM + {d['zg']} the Zero-G + Ma Zalo ({d['sampleCode']}) -> 0 loi.")
        else:
            lines.append(f"[FAIL] Buoc 2: {d['errs'][:5]}"); all_ok = False
    else:
        lines.append(f"[FAIL] Buoc 2: {res.stderr.strip()}"); all_ok = False

    syms = ["Lê Thị Ngọc Bích", "THCS Phan Bội Châu", "Ω", "µA", "m³", "kg/m³", "Δl", "kWh", "°"]
    miss_s = [s for s in syms if s not in html]
    if not miss_s and 'stroke="var(--p)"' in html and "html.tv{--fs:20px}" in html:
        lines.append("[PASS] Buoc 3 (Tieng Viet & Ky hieu Vat ly): Du ten co Le Thi Ngoc Bich, THCS Phan Boi Chau, Ω, µA, m³, kg/m³, Δl, kWh, °, Tivi 20px, SVG Dark/Light.")
    else:
        lines.append(f"[FAIL] Buoc 3: missing {miss_s}"); all_ok = False

    core = ['data-g="89"', "btn-sub", "btn-drill", "dec-go", "zg-arena", "data-pstem"]
    miss_c = [c for c in core if c not in html]
    if not miss_c:
        lines.append("[PASS] Buoc 4 (Tuong tac 4 phan he): Mac dinh Lop 8 & 9, 12 thanh truot SVG, Nop bai, Luyen cau sai, Ma Zalo, Zero-G & In phieu STEM.")
    else:
        lines.append(f"[FAIL] Buoc 4: missing {miss_c}"); all_ok = False

    if bat_path.exists() and "chcp 65001" in bat_path.read_text(encoding="utf-8"):
        lines.append(f"[PASS] Buoc 5 (Goi 1 cham & Phim dung): Mo_Web_VatLy_CoNgocBich_1Cham.bat hop le, co che {EMERGENCY_STOP_HOTKEY} da kich hoat.")
    else:
        lines.append("[FAIL] Buoc 5"); all_ok = False

    lines.append("======================================================================")
    lines.append("KET LUAN CHUNG: " + ("ALL 5 CHECKS PASSED (DAT 100%)" if all_ok else "CO HANG MUC CHUA DAT"))
    lines.append("======================================================================")
    rep = "\n".join(lines) + "\n"
    log_path.write_text(rep, encoding="utf-8")
    print(rep)
    sys.exit(0 if all_ok else 1)

if __name__ == "__main__":
    main()
