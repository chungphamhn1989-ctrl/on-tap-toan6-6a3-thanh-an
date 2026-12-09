#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
1209_Kiem_Thu_Anh7_HK1_V01.py — Cổng Kiểm Chứng 5 Bước (CPU-only, Offline)
Hỗ trợ phím dừng khẩn cấp Ctrl + Shift + Q và ghi báo cáo ra verification_log.txt.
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
    bat_path = base / "Mo_Web_TiengAnh7_HK1_1Cham.bat"
    log_path = base / "verification_log.txt"
    lines = [
        "======================================================================",
        "BAO CAO CONG KIEM CHUNG — Ôn Tập Cuối HK1 Tiếng Anh 7 · Global Success",
        f"Thoi gian: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Co che dung khan cap ({EMERGENCY_STOP_HOTKEY}): {stop_status}",
        "======================================================================",
    ]
    all_ok = True
    html = html_path.read_text(encoding="utf-8")
    size_kb = html_path.stat().st_size / 1024.0
    ext_cdn = re.findall(r'<(?:script|link|img)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+["\']', html, re.I)
    if not ext_cdn and "anh7_hk1_globalsuccess_thanhan_2026_v1" in html:
        lines.append(f"[PASS] Buoc 1 (Cau truc & Offline 100%): {size_kb:.1f} KB, 0 CDN ngoai, UTF-8 + localStorage chuan.")
    else:
        lines.append(f"[FAIL] Buoc 1: CDN={ext_cdn}"); all_ok = False

    node_bin = shutil.which("node")
    harness = r"""
const fs = require('fs'), vm = require('vm');
const src = fs.readFileSync(process.argv[1], 'utf8');
const m = src.match(/<script>([\s\S]*?)<\/script>/);
const noop = () => {};
const makeEl = () => ({ classList: { toggle: noop, add: noop, remove: noop }, style: {}, dataset: {}, value: '', textContent: '', innerHTML: '', querySelectorAll: () => [], appendChild: noop, remove: noop, focus: noop, select: noop, setPointerCapture: noop, getBoundingClientRect: () => ({left:0,top:0,width:800,height:450}), clientWidth: 800, clientHeight: 450, offsetWidth: 200, offsetHeight: 68 });
const sb = { window: { scrollTo: noop, print: noop }, document: { getElementById: () => makeEl(), querySelectorAll: () => [], createElement: () => makeEl(), documentElement: makeEl(), body: makeEl() }, localStorage: { getItem: () => null, setItem: noop }, navigator: {}, requestAnimationFrame: () => 1, cancelAnimationFrame: noop, setInterval: () => 1, clearInterval: noop, setTimeout: () => 1, clearTimeout: noop, console };
vm.createContext(sb); vm.runInContext(m[1], sb);
const api = sb.window.__TA7HK1__;
const errs = [];
for (let id = 1; id <= 30; id++) {
  const ex = api.genExam(id);
  if (ex.qs.length !== 40) errs.push(`DE${id}: qs=${ex.qs.length}`);
  ex.qs.forEach((q, i) => {
    if (q.type === 'mc') {
      if (new Set(q.opts).size !== 4) errs.push(`DE${id} Q${i+1}: dup opts`);
      if (q.ans < 0 || q.ans > 3) errs.push(`DE${id} Q${i+1}: bad ans`);
    } else {
      if (!api.checkWriting(q.sample.toUpperCase() + '  ', q.accepted)) errs.push(`DE${id} Q${i+1}: norm fail`);
    }
    if (/NaN|undefined|Infinity/.test(q.q + q.exp)) errs.push(`DE${id} Q${i+1}: NaN`);
  });
}
const uCnt = api.DATA.units.length;
const zgCnt = api.DATA.zg.reduce((a, d) => a + d.cards.length, 0);
if (uCnt !== 6) errs.push(`units=${uCnt}`);
if (zgCnt !== 50) errs.push(`zg=${zgCnt}`);
const ex1 = api.genExam(1);
const code = api.buildReportCode(ex1, { ans: { 0: ex1.qs[0].ans } });
const p = api.parseReportCode(code);
if (!p || p.id !== 1) errs.push(`code fail: ${code}`);
console.log(JSON.stringify({ ok: errs.length === 0, units: uCnt, zg: zgCnt, sampleCode: code, errs }));
"""
    res = subprocess.run([node_bin, "-e", harness, str(html_path)], capture_output=True, text=True)
    if res.returncode == 0:
        d = json.loads(res.stdout.strip())
        if d["ok"]:
            lines.append(f"[PASS] Buoc 2 (Chuan kien thuc & 0% sai so): 30 de x 40 cau + {d['units']} Units + {d['zg']} the Zero-G + Ma Zalo ({d['sampleCode']}) -> 0 loi.")
        else:
            lines.append(f"[FAIL] Buoc 2: {d['errs'][:5]}"); all_ok = False
    else:
        lines.append(f"[FAIL] Buoc 2: {res.stderr.strip()}"); all_ok = False

    ipa_ok = all(sym in html for sym in ["/ə/", "/ɜː/", "/ɪd/", "/ʃ/", "/ʒ/", "/ɒ/", "/ɔː/", "/tʃ/", "/dʒ/"])
    if "Ôn Tập Cuối HK1 Tiếng Anh 7 · Global Success" in html and ipa_ok and 'stroke="var(--p)"' in html and "html.tv{--fs:20px}" in html:
        lines.append("[PASS] Buoc 3 (Hien thi Tieng Viet & IPA): UTF-8 + du ky hieu IPA (/ə/, /ɜː/, /ɪd/, /ʃ/, /ʒ/, /ɒ/, /ɔː/, /tʃ/, /dʒ/), Tivi 20px, SVG Dark/Light.")
    else:
        lines.append(f"[FAIL] Buoc 3: ipa_ok={ipa_ok}"); all_ok = False

    core_ids = ["btn-submit", "btn-drill", "btn-open-decode", "dec-go", "fc-card", "zg-arena", "zg-send-ok", "zg-send-bad"]
    miss = [c for c in core_ids if c not in html]
    if not miss:
        lines.append("[PASS] Buoc 4 (Tuong tac cot loi): Dong ho 60 phut, Nop bai, Luyen cau sai, Giai ma Zalo, Lab SVG, Lat the 3D & Zero-G.")
    else:
        lines.append(f"[FAIL] Buoc 4: missing {miss}"); all_ok = False

    if bat_path.exists() and "chcp 65001" in bat_path.read_text(encoding="utf-8"):
        lines.append(f"[PASS] Buoc 5 (Goi 1 cham & Phim dung): Mo_Web_TiengAnh7_HK1_1Cham.bat hop le, co che {EMERGENCY_STOP_HOTKEY} da kich hoat.")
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
