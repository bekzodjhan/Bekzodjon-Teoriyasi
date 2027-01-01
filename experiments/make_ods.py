#!/usr/bin/env python3
"""portfolio_results.json -> OpenDocument spreadsheet (ODS).

Ishlatish: python3 experiments/make_ods.py
Natija: docs/uz/PORTFEL_SINOVI.ods
"""
from __future__ import annotations

import json
import pathlib
import time

from odf.opendocument import OpenDocumentSpreadsheet
from odf.style import (ParagraphProperties, Style, TableCellProperties,
                       TableColumnProperties, TextProperties)
from odf.table import Table, TableCell, TableColumn, TableRow
from odf.text import P

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "experiments" / "portfolio_results.json"
DST = ROOT / "docs" / "uz" / "PORTFEL_SINOVI.ods"


def cell(v, bold=False, header=False):
    if header:
        c = TableCell(valuetype="string", stylename="hdr")
        c.addElement(P(text=str(v)))
        return c
    if isinstance(v, bool):
        c = TableCell(valuetype="boolean", booleanvalue="true" if v else "false")
        c.addElement(P(text="ha" if v else "yo'q"))
    elif isinstance(v, (int, float)):
        c = TableCell(valuetype="float", value=f"{float(v):.6f}", stylename="num")
        c.addElement(P(text=f"{v:,.2f}" if abs(v) < 1e6 else f"{v:,.0f}"))
    else:
        c = TableCell(valuetype="string")
        c.addElement(P(text="—" if v is None else str(v)))
    return c


def sheet(doc, name, header, rows, widths=None):
    t = Table(name=name)
    for _ in widths or header:
        t.addElement(TableColumn(stylename="co"))
    hr = TableRow()
    for h in header:
        hr.addElement(cell(h, header=True))
    t.addElement(hr)
    for r in rows:
        tr = TableRow()
        for v in r:
            tr.addElement(cell(v))
        t.addElement(tr)
    doc.spreadsheet.addElement(t)


def main():
    d = json.loads(SRC.read_text(encoding="utf-8"))
    doc = OpenDocumentSpreadsheet()

    col = Style(name="co", family="table-column")
    col.addElement(TableColumnProperties(columnwidth="3.4cm"))
    doc.automaticstyles.addElement(col)

    hdr = Style(name="hdr", family="table-cell")
    hdr.addElement(TextProperties(fontweight="bold", color="#12142B"))
    hdr.addElement(TableCellProperties(backgroundcolor="#E8E7FB"))
    doc.automaticstyles.addElement(hdr)

    ts = Style(name="title", family="paragraph")
    ts.addElement(TextProperties(fontsize="14pt", fontweight="bold"))
    ts.addElement(ParagraphProperties(marginbottom="0.2cm"))
    doc.styles.addElement(ts)

    # 1) Xulosa
    w = d["window"]
    boot = d.get("bootstrap", {}).get("one_year_from_100", {})
    summary = [
        ["Boshlang'ich kapital", f"{d['start_capital']:.0f} USD"],
        ["Komissiya (bir tomonga)", f"{100 * d['fee_per_side']:.2f} %"],
        ["Slippage", f"{100 * d['slippage']:.2f} %"],
        ["Juftliklar", ", ".join(d["universe"])],
        ["Chiqarilgan juftliklar (qisqa tarix)",
         ", ".join(sorted({s for v in d.get("dropped", {}).values() for s in v}))],
        ["1h oyna", f"{time.strftime('%Y-%m-%d', time.gmtime(w['1h']['from'] / 1000))} → "
                    f"{time.strftime('%Y-%m-%d', time.gmtime(w['1h']['to'] / 1000))} "
                    f"({d['bars']['1h']} bar)"],
        ["1d oyna", f"{time.strftime('%Y-%m-%d', time.gmtime(w['1d']['from'] / 1000))} → "
                    f"{time.strftime('%Y-%m-%d', time.gmtime(w['1d']['to'] / 1000))} "
                    f"({d['bars']['1d']} bar)"],
        ["Portfel testlari", d["selection"]["n_portfolio_tests"]],
        ["Bonferroni chegarasi", f"{d['selection']['bonferroni_alpha']:.4f}"],
        ["A daraja (DD<25 %, OOS>0, Sharpe>0.5)", len(d["selection"]["tier_A"])],
        ["B daraja (DD<40 %, OOS>0)", len(d["selection"]["tier_B"])],
        ["C daraja (DD<50 %, foyda>0)", len(d["selection"]["tier_C"])],
        ["Bootstrap sxema", f"{d['bootstrap'].get('kind', '')} {d['bootstrap'].get('strategy', '')}"
                            if d.get("bootstrap") else "—"],
        ["1 yildan keyin 100 USD: 5 %", f"{boot.get('p5', 0):.0f} USD" if boot else "—"],
        ["1 yildan keyin 100 USD: mediana", f"{boot.get('median', 0):.0f} USD" if boot else "—"],
        ["1 yildan keyin 100 USD: 95 %", f"{boot.get('p95', 0):.0f} USD" if boot else "—"],
        ["Zarar ehtimoli (1 yil)", f"{100 * boot.get('prob_loss', 0):.0f} %" if boot else "—"],
    ]
    sheet(doc, "Xulosa", ["Ko'rsatkich", "Qiymat"], summary)

    # 2) Tanlov (barcha portfel testlari)
    rows = []
    for m in sorted(d["selection"]["pool"], key=lambda x: -x["total_return"]):
        rows.append([m["kind"], m["tf"], m["strategy"],
                     100 * m["total_return"], 100 * m["oos_return"], 100 * m["max_dd"],
                     m["sharpe"], m["sortino"],
                     "—" if m.get("perm_p") is None else m["perm_p"],
                     m["final_equity_100"], m["tier"] or "-"])
    sheet(doc, "Tanlov",
          ["Tur", "TF", "Sxema", "Natija %", "OOS %", "DD %", "Sharpe", "Sortino",
           "p", "100 USD dan", "Daraja"], rows)

    # 3) Portfel (bazaviy)
    for tf in ("1h", "1d"):
        rows = []
        for n, m in d["portfolio"][tf].items():
            rows.append([n, 100 * m["total_return"], 100 * m["cagr"], 100 * m["is_return"],
                         100 * m["oos_return"], 100 * m["max_dd"], m["sharpe"], m["sortino"],
                         m["fees_paid_pct"], m["trades"], m["positive_pairs_pct"],
                         m["final_equity_100"]])
        sheet(doc, f"Portfel_{tf}",
              ["Sxema", "Natija %", "CAGR %", "IS %", "OOS %", "DD %", "Sharpe", "Sortino",
               "Xarajat %", "Bitim", "Foyda juftlik %", "100 USD dan"], rows)

    # 4) Stop-loss
    rows = []
    for key, block in d["risk_managed"].items():
        for n, m in block.items():
            rows.append([key.replace("SL_", "SL "), n, 100 * m["total_return"],
                         100 * m["is_return"], 100 * m["oos_return"], 100 * m["max_dd"],
                         m["sharpe"], m["trades"], m["final_equity_100"]])
    sheet(doc, "StopLoss",
          ["Stop", "Sxema", "Natija %", "IS %", "OOS %", "DD %", "Sharpe", "Bitim",
           "100 USD dan"], rows)

    # 5) Juftliklar (kunlik)
    rows = []
    for pair, block in d["pairs"]["1d"].items():
        for n, m in block.items():
            rows.append([pair, n, 100 * m["total_return"], 100 * m["max_dd"],
                         m["sharpe"], m["trades"], m["fees_paid_pct"]])
    sheet(doc, "Juftliklar_1d",
          ["Juftlik", "Sxema", "Natija %", "DD %", "Sharpe", "Bitim", "Xarajat %"], rows)

    doc.save(str(DST))
    print("yozildi:", DST)


if __name__ == "__main__":
    main()
