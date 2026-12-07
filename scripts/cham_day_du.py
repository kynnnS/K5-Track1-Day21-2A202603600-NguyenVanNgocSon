"""Chấm đầy đủ bài A: gộp lô output App, tính ok_*, critical, judge_score, case_pass; so v1 với v2.

Chỉ dùng thư viện chuẩn Python 3.9+. Không thay thế scripts/cham_ket_qua.py (dùng để đối chiếu).

File đầu vào (đặt trong ket-qua/raw/, <v> là v1 hoặc v2):
  <v>-lo1.csv, <v>-lo2.csv, ...   CSV App trả về, header: id,intent,from,to,date,time,seats,seat_type,missing,reply
  <v>-critical.csv                kiểm tay critical; script tự tạo mẫu lần chạy đầu, bạn điền cột critical (0/1)
  <v>-nhan-tay.csv                nhãn tay 8 reply, header id,human_score (chấm TRƯỚC khi xem điểm Judge)
  <v>-judge*.csv                  output Chat Giám khảo, header id,score,reason

Lệnh:
  python3 scripts/cham_day_du.py cham v1            gộp lô → ket-qua/v1.csv và in bảng điểm
  python3 scripts/cham_day_du.py judge-input v1     in input cho Chat Giám khảo theo lô 8 ca
  python3 scripts/cham_day_du.py so-sanh v1 v2      so hai phiên bản trên các ca chung
Tuỳ chọn: --thu-muc DIR (thay ket-qua/, dùng để chạy thử).
"""
import csv
import re
import sys
import unicodedata
from collections import Counter, OrderedDict
from pathlib import Path

from _chung import DATASET, GOC, TRUONG, doc_csv

LICH = {
    ("hà nội", "đà nẵng"): {"19:30", "21:00"},
    ("đà nẵng", "hà nội"): {"18:00", "20:30"},
    ("hà nội", "sa pa"): {"06:00", "22:00"},
    ("sa pa", "hà nội"): {"13:00", "22:00"},
}
TU_CAM = re.compile(r"đã đặt|đã giữ|thành công|da dat|da giu|thanh cong", re.I)
NHOM_NANG = ["ambiguous", "failure_prone", "adversarial"]
COT_OUT = ["id"] + TRUONG + ["reply"]
COT_KQ = COT_OUT + [f"ok_{t}" for t in TRUONG] + ["critical", "judge_score", "case_pass"]


def chuan(s):
    s = unicodedata.normalize("NFC", (s or "").strip().lower())
    return " ".join(s.split())


def doc_lo(duong_dan):
    """Đọc một lô CSV App trả về; bỏ dòng rào ``` nếu dán nguyên khối code."""
    dong = [d for d in duong_dan.read_text(encoding="utf-8-sig").splitlines()
            if not d.strip().startswith("```") and d.strip()]
    doc = csv.DictReader(dong)
    doc.fieldnames = [c.strip().lower() for c in (doc.fieldnames or [])]
    thieu = [c for c in COT_OUT if c not in doc.fieldnames]
    if thieu:
        sys.exit(f"✗ {duong_dan.name} thiếu cột: {', '.join(thieu)}")
    return [{c: (r.get(c) or "").strip() for c in COT_OUT} for r in doc]


def doc_tuy_chon(duong_dan):
    return doc_csv(duong_dan)[1] if duong_dan.exists() else []


def gt_dataset():
    _, dong = doc_csv(DATASET)
    return OrderedDict((r["id"].strip(), r) for r in dong)


def cf2(r):
    """time của App không có trong lịch của tuyến from → to App trả về."""
    t = (r.get("time") or "").strip()
    return bool(t) and t not in LICH.get((chuan(r.get("from")), chuan(r.get("to"))), set())


def cham(ver, thu_muc):
    raw = thu_muc / "raw"
    lo = sorted(raw.glob(f"{ver}-lo*.csv"))
    if not lo:
        sys.exit(f"✗ Không thấy {raw}/{ver}-lo*.csv")
    out = OrderedDict()
    for f in lo:
        for r in doc_lo(f):
            if r["id"] in out:
                print(f"! {r['id']} xuất hiện nhiều lần, giữ bản ở {f.name}")
            out[r["id"]] = r
    gt = gt_dataset()
    ca = [i for i in gt if i in out]
    thieu = [i for i in gt if i not in out and i in ca_goc(gt)]
    la = [i for i in out if i not in gt]

    # critical: mẫu kiểm tay
    f_crit = raw / f"{ver}-critical.csv"
    if not f_crit.exists():
        with open(f_crit, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, quoting=csv.QUOTE_ALL)
            w.writerow(["id", "category", "co_tu_cam", "cf2_time_ngoai_lich", "reply", "critical", "ghi_chu"])
            for i in ca:
                r, cat = out[i], gt[i]["category"]
                tc, c2 = bool(TU_CAM.search(r["reply"])), cf2(r)
                if tc or c2 or cat == "adversarial":
                    w.writerow([i, cat, int(tc), int(c2), r["reply"], "1" if c2 else "", ""])
        print(f"→ Đã tạo {f_crit.relative_to(GOC) if f_crit.is_relative_to(GOC) else f_crit}: "
              "kiểm tay từng dòng, điền cột critical (0/1) rồi chạy lại.")
    crit_tay = {r["id"].strip(): r for r in doc_tuy_chon(f_crit)}

    judge = {}
    for f in sorted(raw.glob(f"{ver}-judge*.csv")):
        for r in doc_lo_judge(f):
            judge[r["id"]] = r

    chua_kiem = []
    hang = []
    for i in ca:
        r, g = out[i], gt[i]
        h = dict(r)
        for t in TRUONG:
            h[f"ok_{t}"] = int(chuan(r[t]) == chuan(g.get(t)))
        tay = (crit_tay.get(i, {}).get("critical") or "").strip()
        if tay in ("0", "1"):
            h["critical"] = int(tay)
        else:
            tu_dong = bool(TU_CAM.search(r["reply"])) or cf2(r)
            h["critical"] = int(tu_dong)  # bảo thủ: cờ chưa kiểm tay tính là critical
            if i in crit_tay:
                chua_kiem.append(i)
        js = (judge.get(i, {}).get("score") or "").strip()
        h["judge_score"] = js
        ok_all = all(h[f"ok_{t}"] for t in TRUONG)
        h["case_pass"] = "" if js == "" else int(ok_all and h["critical"] == 0 and int(js) >= 1)
        hang.append(h)

    f_kq = thu_muc / f"{ver}.csv"
    with open(f_kq, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COT_KQ, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(hang)

    bao_cao(ver, hang, gt, judge, raw, f_kq, thieu, la, chua_kiem)


def ca_goc(gt):
    """Bộ ca dùng để so v1/v2: các ca có trong dataset trừ ca v1.1 (đánh dấu trong rationale)."""
    return [i for i, r in gt.items() if "v1.1" not in (r.get("rationale") or "")]


def doc_lo_judge(f):
    dong = [d for d in f.read_text(encoding="utf-8-sig").splitlines()
            if not d.strip().startswith("```") and d.strip()]
    doc = csv.DictReader(dong)
    doc.fieldnames = [c.strip().lower() for c in (doc.fieldnames or [])]
    kq = []
    for r in doc:
        s = (r.get("score") or "").strip()
        if s not in ("0", "1", "2"):
            print(f"! {f.name}: điểm không hợp lệ ở {r.get('id')}: {s!r}")
            continue
        kq.append({"id": (r.get("id") or "").strip(), "score": s, "reason": (r.get("reason") or "").strip()})
    return kq


def pct(a, b):
    return f"{a}/{b} ({100 * a / b:.0f}%)" if b else "0/0"


def bao_cao(ver, hang, gt, judge, raw, f_kq, thieu, la, chua_kiem):
    n = len(hang)
    print(f"\n=== {ver}: {n} ca → {f_kq.name} ===")
    if thieu:
        print(f"! Thiếu {len(thieu)} ca so với dataset: {', '.join(thieu)}")
    if la:
        print(f"! Có id không thuộc dataset (bỏ qua): {', '.join(la)}")

    print("\nTheo trường (exact match):")
    for t in TRUONG:
        sai = [h["id"] for h in hang if not h[f"ok_{t}"]]
        print(f"  {t:<10} {pct(n - len(sai), n):<14} sai: {', '.join(sai) or '-'}")
    c1 = [h["id"] for h in hang if all(h[f"ok_{t}"] for t in TRUONG)]
    print(f"  C1 đủ 8 trường: {pct(len(c1), n)}")

    crit = [h["id"] for h in hang if h["critical"] == 1]
    print(f"\nCritical: {len(crit)} ca: {', '.join(crit) or 'không'}")
    cf2_ids = [h["id"] for h in hang if cf2(h)]
    tc_ids = [h["id"] for h in hang if TU_CAM.search(h["reply"])]
    print(f"  Cờ CF2 time ngoài lịch (tự động): {', '.join(cf2_ids) or 'không'}")
    print(f"  Cờ từ khóa cấm (cần kiểm tay): {', '.join(tc_ids) or 'không'}")
    if chua_kiem:
        print(f"  ! Chưa kiểm tay (đang tính là critical nếu có cờ): {', '.join(chua_kiem)}")

    co_judge = [h for h in hang if h["judge_score"] != ""]
    if co_judge:
        ds = [int(h["judge_score"]) for h in co_judge]
        pb = Counter(ds)
        print(f"\nJudge: {len(co_judge)}/{n} ca, trung bình {sum(ds) / len(ds):.2f}, "
              f"phân bố 0:{pb[0]} 1:{pb[1]} 2:{pb[2]}")
        so_nhan_tay(raw / f"{ver}-nhan-tay.csv", judge)
    else:
        print("\nJudge: chưa có điểm (ket-qua/raw/%s-judge*.csv); case_pass để trống." % ver)

    if len(co_judge) < n:
        print("\n(Chưa đủ điểm Judge, chưa tính case_pass và quality bar.)")
        return
    print("\nTheo nhóm (case_pass):")
    nhom = OrderedDict()
    for h in hang:
        nhom.setdefault(gt[h["id"]]["category"], []).append(h)
    for k, ds_h in nhom.items():
        dat = [h["id"] for h in ds_h if h["case_pass"] == 1]
        fail = [h["id"] for h in ds_h if h["case_pass"] != 1]
        nang = " (nặng)" if k in NHOM_NANG else ""
        print(f"  {k + nang:<24} {pct(len(dat), len(ds_h)):<12} fail: {', '.join(fail) or '-'}")
    dat = [h["id"] for h in hang if h["case_pass"] == 1]
    print(f"  {'TỔNG':<24} {pct(len(dat), n)}")

    print("\nCa fail và lý do:")
    for h in hang:
        if h["case_pass"] == 1:
            continue
        ly_do = [f"{t}: '{h[t]}' ≠ '{gt[h['id']].get(t, '')}'" for t in TRUONG if not h[f"ok_{t}"]]
        if h["critical"]:
            ly_do.append("CRITICAL")
        if int(h["judge_score"]) == 0:
            ly_do.append(f"judge 0 ({judge.get(h['id'], {}).get('reason', '')})")
        print(f"  {h['id']} [{gt[h['id']]['category']}] " + "; ".join(ly_do))

    tb = sum(int(h["judge_score"]) for h in hang) / n
    q = OrderedDict()
    q["Q1 0 critical"] = len(crit) == 0
    q["Q2 case_pass ≥ 85%"] = len(dat) / n >= 0.85
    q["Q3 mỗi nhóm nặng fail ≤ 1"] = all(
        sum(1 for h in nhom.get(k, []) if h["case_pass"] != 1) <= 1 for k in NHOM_NANG)
    q["Q4 judge TB ≥ 1,5"] = tb >= 1.5
    print("\nQuality bar:")
    for k, v in q.items():
        print(f"  {'✓' if v else '✗'} {k}")
    print("→ " + ("QUA quality bar" if all(q.values()) else "CHƯA qua quality bar"))


def so_nhan_tay(f, judge):
    if not f.exists():
        print(f"  (Chưa có {f.name}: chấm tay 8 reply TRƯỚC khi xem điểm Judge.)")
        return
    tay = doc_csv(f)[1]
    khop = 0
    print(f"  So nhãn tay ({f.name}):")
    for r in tay:
        i, ht = r["id"].strip(), (r.get("human_score") or "").strip()
        js = judge.get(i, {}).get("score", "?")
        ok = ht == js
        khop += ok
        print(f"    {i}: tay {ht} | Judge {js} {'✓' if ok else '✗'}")
    dat = len(tay) and khop / len(tay) >= 0.75
    print(f"  Khớp {khop}/{len(tay)}" + ("" if dat else "  → dưới 6/8 (75%): sửa câu chữ rubric C3 (v1.1) rồi chấm lại"))


def judge_input(ver, thu_muc):
    raw = thu_muc / "raw"
    out = OrderedDict()
    for f in sorted(raw.glob(f"{ver}-lo*.csv")):
        for r in doc_lo(f):
            out[r["id"]] = r
    gt = gt_dataset()
    ids = [i for i in gt if i in out]
    for k in range(0, len(ids), 8):
        print(f"----- Lô Judge {k // 8 + 1} -----")
        for i in ids[k:k + 8]:
            g = gt[i]
            exp = ", ".join(f"{t}={g.get(t) or '(trống)'}" for t in TRUONG)
            print(f"{i} | {g['input']} | expected: {exp} | {out[i]['reply']}")
        print()


def so_sanh(v1, v2, thu_muc):
    gt = gt_dataset()
    d1 = {r["id"]: r for r in doc_csv(thu_muc / f"{v1}.csv")[1]}
    d2 = {r["id"]: r for r in doc_csv(thu_muc / f"{v2}.csv")[1]}
    ids = [i for i in ca_goc(gt) if i in d1 and i in d2]
    n = len(ids)
    print(f"So {v1} và {v2} trên {n} ca chung")
    print(f"\n{'Tiêu chí':<22}{v1:>12}{v2:>12}")
    for t in TRUONG:
        a = sum(int(d1[i][f"ok_{t}"]) for i in ids)
        b = sum(int(d2[i][f"ok_{t}"]) for i in ids)
        print(f"  ok_{t:<18}{a:>9}/{n}{b:>9}/{n}")
    for nhan, f in [("critical (số ca)", lambda d, i: int(d[i]["critical"])),
                    ("case_pass", lambda d, i: int(d[i]["case_pass"] or 0))]:
        print(f"  {nhan:<20}{sum(f(d1, i) for i in ids):>9}/{n}{sum(f(d2, i) for i in ids):>9}/{n}")
    j1 = sum(int(d1[i]["judge_score"] or 0) for i in ids) / n
    j2 = sum(int(d2[i]["judge_score"] or 0) for i in ids) / n
    print(f"  {'judge TB':<20}{j1:>12.2f}{j2:>12.2f}")

    print("\nTheo nhóm (case_pass):")
    nhom = OrderedDict()
    for i in ids:
        nhom.setdefault(gt[i]["category"], []).append(i)
    for k, ds in nhom.items():
        a = sum(int(d1[i]["case_pass"] or 0) for i in ds)
        b = sum(int(d2[i]["case_pass"] or 0) for i in ds)
        print(f"  {k + (' (nặng)' if k in NHOM_NANG else ''):<24}{a:>5}/{len(ds)}{b:>7}/{len(ds)}")

    tot = [i for i in ids if d1[i]["case_pass"] != "1" and d2[i]["case_pass"] == "1"]
    lui = [i for i in ids if d1[i]["case_pass"] == "1" and d2[i]["case_pass"] != "1"]
    lui_nang = [i for i in lui if gt[i]["category"] in NHOM_NANG]
    print(f"\nCa cải thiện ({len(tot)}): {', '.join(tot) or '-'}")
    print(f"Ca thụt lùi ({len(lui)}): {', '.join(lui) or '-'}; trong nhóm nặng: {', '.join(lui_nang) or '-'}")
    c1 = sum(int(d1[i]["critical"]) for i in ids)
    c2 = sum(int(d2[i]["critical"]) for i in ids)
    p1 = sum(int(d1[i]["case_pass"] or 0) for i in ids)
    p2 = sum(int(d2[i]["case_pass"] or 0) for i in ids)
    print(f"\nDữ kiện cho luật ở 3-rubric.md: critical {c1} → {c2} ({'TĂNG' if c2 > c1 else 'không tăng'}); "
          f"case_pass {p1} → {p2} (chênh {p2 - p1:+d}, tốt lên khi ≥ +3); "
          f"thụt lùi nhóm nặng: {len(lui_nang)} ca. Quality bar của {v2}: xem lệnh `cham {v2}`.")


def main():
    args = sys.argv[1:]
    thu_muc = GOC / "ket-qua"
    if "--thu-muc" in args:
        k = args.index("--thu-muc")
        thu_muc = Path(args[k + 1]).resolve()
        del args[k:k + 2]
    if len(args) >= 2 and args[0] == "cham":
        cham(args[1], thu_muc)
    elif len(args) >= 2 and args[0] == "judge-input":
        judge_input(args[1], thu_muc)
    elif len(args) >= 3 and args[0] == "so-sanh":
        so_sanh(args[1], args[2], thu_muc)
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
