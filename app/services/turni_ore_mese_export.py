# @version: v1.0 — Ore del mese: PDF A4 orizzontale + Excel a tre fogli (2026-12-04)
# Modulo: dipendenti (sotto-modulo turni) — [core]
# -*- coding: utf-8 -*-
"""
Export «Ore del mese» per lo studio paghe.

Due file con gli stessi numeri, presi da turni_ore_mese_service.griglia():
- PDF: foglio presenze A4 orizzontale da leggere (dipendenti × giorni, totali).
- Excel: Riepilogo (una riga per dipendente), Calendario (la griglia),
  Dettaglio (una riga per dipendente e giorno, con entrate e uscite).

In attesa del mattone M.B PDF brand il template è inline, come il foglio turni.
Qui non si scrive niente sul DB: chi chiama ha già ufficializzato il mese.
"""

from __future__ import annotations

import html as _html
import io
from datetime import datetime
from typing import Any, Dict, List

SIGLA_ASSENZA = {"FERIE": "F", "MALATTIA": "M", "PERMESSO": "P"}


def _ore(v: float) -> str:
    """8.0 → '8' · 7.5 → '7,5' · 5.25 → '5,25' · 0 → ''."""
    if not v:
        return ""
    txt = f"{float(v):.2f}".rstrip("0").rstrip(".")
    return txt.replace(".", ",")


def _con_dati(g: Dict[str, Any]) -> List[Dict[str, Any]]:
    return [d for d in g["dipendenti"] if d["celle"]]


def _gruppi(g: Dict[str, Any]):
    dip = _con_dati(g)
    return (
        ("Fissi", [d for d in dip if not d["a_chiamata"]]),
        ("A chiamata", [d for d in dip if d["a_chiamata"]]),
    )


def _org() -> str:
    try:
        from app.utils.locale_strings import t as _t
        return _t("pdf.org_name", "TRGB")
    except Exception:
        return "TRGB"


def _ufficiale_txt(g: Dict[str, Any]) -> str:
    st = g.get("stato") or {}
    if not st.get("ufficiale_il"):
        return ""
    try:
        quando = datetime.strptime(st["ufficiale_il"], "%Y-%m-%d %H:%M:%S").strftime("%d/%m/%Y")
    except Exception:
        quando = st["ufficiale_il"]
    return f"Mese ufficiale dal {quando}"


def _cella_txt(c: Dict[str, Any]) -> str:
    sig = SIGLA_ASSENZA.get(c.get("assenza") or "", "")
    ore = _ore(c.get("ore") or 0)
    return f"{sig} {ore}".strip() if (sig and ore) else (sig or ore)


def _orari(c: Dict[str, Any], servizio: str) -> tuple:
    fatte = [r for r in c.get("righe", []) if r.get("lavorato") and r.get("servizio") == servizio]
    return (" + ".join(r["ora_inizio"] for r in fatte), " + ".join(r["ora_fine"] for r in fatte))


def nome_file(g: Dict[str, Any], est: str) -> str:
    return f"ore_{g['anno']}-{g['mese']:02d}.{est}"


# ============================================================
# PDF
# ============================================================
def pdf(g: Dict[str, Any]) -> bytes:
    giorni = g["giorni"]
    e = _html.escape

    testa = ['<th class="nm">Dipendente</th>']
    for d in giorni:
        cls = "sp" if (d["domenica"] or d["festivo"]) else ("ch" if d["chiuso"] else "")
        testa.append(f'<th class="{cls}">{d["sigla"]}<br>{d["giorno"]}</th>')
    testa += ['<th class="tt">Giorni</th>', '<th class="tt">Ore</th>',
              '<th class="tt">Dom.<br>fest.</th>', '<th class="tt">F</th>',
              '<th class="tt">M</th>', '<th class="tt">P</th>']

    righe: List[str] = []
    note: List[str] = []
    n_col = len(giorni) + 7
    for titolo, dip in _gruppi(g):
        if not dip:
            continue
        righe.append(f'<tr class="sec"><td colspan="{n_col}">{titolo}</td></tr>')
        for d in dip:
            celle = [f'<td class="nm">{e(d["cognome"])} {e(d["nome"])}'
                     f'<span class="tp">{e(d["tipo"])}</span></td>']
            for gg in giorni:
                c = d["celle"].get(gg["data"])
                cls = []
                if gg["domenica"] or gg["festivo"]:
                    cls.append("sp")
                elif gg["chiuso"]:
                    cls.append("ch")
                if c and c.get("assenza"):
                    cls.append("as")
                celle.append(f'<td class="{" ".join(cls)}">{_cella_txt(c) if c else ""}</td>')
                if c and c.get("note"):
                    note.append(f'{gg["giorno"]}/{g["mese"]} {e(d["cognome"])}: {e(c["note"])}')
            t = d["totali"]
            celle += [
                f'<td class="tt">{t["giorni"] or ""}</td>',
                f'<td class="tt b">{_ore(t["ore"])}</td>',
                f'<td class="tt">{_ore(t["ore_festive"])}</td>',
                f'<td class="tt">{t["ferie"] or ""}</td>',
                f'<td class="tt">{t["malattia"] or ""}</td>',
                f'<td class="tt">{t["permesso"] or ""}</td>',
            ]
            righe.append("<tr>" + "".join(celle) + "</tr>")

    festivi = [f'{d["giorno"]} ({d["nome_festivo"]})' for d in giorni
               if d["festivo"] and d["nome_festivo"] and not d["domenica"]]
    note_html = ""
    if note:
        note_html = '<div class="note"><b>Note</b><br>' + "<br>".join(note) + "</div>"
    generato = datetime.now().strftime("%d/%m/%Y %H:%M")

    doc = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Ore {e(g['titolo'])}</title>
<style>
@page {{ size: A4 landscape; margin: 9mm; }}
body {{ font-family: Helvetica, Arial, sans-serif; font-size: 7.5pt; color: #111; }}
h1 {{ font-size: 13pt; margin: 0 0 1mm; }}
.sub {{ font-size: 8.5pt; color: #444; margin-bottom: 3mm; }}
table {{ width: 100%; border-collapse: collapse; table-layout: fixed; }}
th, td {{ border: 0.4pt solid #999; text-align: center; padding: 1.2mm 0.3mm; overflow: hidden; }}
th {{ font-weight: normal; font-size: 6.8pt; background: #f3f3f3; }}
.nm {{ width: 40mm; text-align: left; padding-left: 1.2mm; white-space: nowrap; }}
.tp {{ display: block; font-size: 6pt; color: #666; }}
.tt {{ width: 9.5mm; background: #fafafa; }}
.b {{ font-weight: bold; }}
.sp {{ background: #e6e6e6; }}
td.ch {{ background: #f5f5f5; }}
th.ch {{ color: #999; }}
.as {{ font-weight: bold; }}
.sec td {{ text-align: left; padding-left: 1.2mm; font-weight: bold; background: #ddd; }}
.leg {{ margin-top: 3mm; font-size: 7pt; color: #333; line-height: 1.5; }}
.note {{ margin-top: 2mm; font-size: 7pt; }}
.foot {{ margin-top: 3mm; font-size: 6.5pt; color: #777; display: flex; justify-content: space-between; }}
</style></head><body>
<h1>{e(_org())} — Ore lavorate, {e(g['titolo'])}</h1>
<div class="sub">Foglio presenze per lo studio paghe. {e(_ufficiale_txt(g))}</div>
<table><thead><tr>{''.join(testa)}</tr></thead><tbody>{''.join(righe)}</tbody></table>
<div class="leg">
Nelle celle: ore nette della giornata (in centesimi: 7,5 = 7 ore e 30 minuti), già tolta la pausa pasto
quando il turno copre il pasto dello staff. F = ferie · M = malattia · P = permesso.
Colonne grigie: domeniche e festivi{(' — festivi del mese: ' + ', '.join(festivi)) if festivi else ''}.
«Dom. fest.» = ore lavorate di domenica o in un festivo, già comprese nel totale «Ore».
Entrate e uscite di ogni giorno sono nel file Excel, foglio «Dettaglio».
</div>
{note_html}
<div class="foot"><span>TRGB Gestionale — Ore del mese</span><span>Generato il {generato}</span></div>
</body></html>"""

    from weasyprint import HTML as WeasyHTML
    return WeasyHTML(string=doc).write_pdf()


# ============================================================
# EXCEL
# ============================================================
def xlsx(g: Dict[str, Any]) -> bytes:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    grassetto = Font(bold=True)
    grigio = PatternFill("solid", fgColor="E6E6E6")
    testata = PatternFill("solid", fgColor="D9D9D9")
    sottile = Side(style="thin", color="999999")
    bordo = Border(left=sottile, right=sottile, top=sottile, bottom=sottile)
    centro = Alignment(horizontal="center", vertical="center")
    giorni = g["giorni"]
    dip = _con_dati(g)

    wb = Workbook()

    # ---- Riepilogo ------------------------------------------------
    ws = wb.active
    ws.title = "Riepilogo"
    ws.append([f"{_org()} — Ore lavorate, {g['titolo']}"])
    ws["A1"].font = Font(bold=True, size=13)
    ws.append([_ufficiale_txt(g)])
    ws.append([])
    colonne = ["Cognome", "Nome", "Codice fiscale", "Tipo", "Reparto", "Livello", "Qualifica",
               "Giorni lavorati", "Ore nette", "di cui dom./festivi",
               "Ferie (gg)", "Malattia (gg)", "Permesso (gg)"]
    ws.append(colonne)
    riga_testa = ws.max_row
    for c in ws[riga_testa]:
        c.font, c.fill, c.border = grassetto, testata, bordo
    for d in dip:
        t = d["totali"]
        ws.append([d["cognome"], d["nome"], d["codice_fiscale"], d["tipo"], d["reparto"],
                   d["livello"], d["qualifica"], t["giorni"], t["ore"], t["ore_festive"],
                   t["ferie"], t["malattia"], t["permesso"]])
        for c in ws[ws.max_row]:
            c.border = bordo
    for i, w in enumerate([18, 16, 19, 15, 10, 9, 20, 9, 10, 12, 9, 10, 10], start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = ws.cell(row=riga_testa + 1, column=1)
    ws.append([])
    ws.append(["Ore nette: tolta la pausa pasto quando il turno copre il pasto dello staff. "
               "Le ore sono in centesimi (7,5 = 7 ore e 30 minuti)."])

    # ---- Calendario -----------------------------------------------
    wc = wb.create_sheet("Calendario")
    wc.append(["Dipendente", "Tipo"] + [f"{d['sigla']} {d['giorno']}" for d in giorni]
              + ["Giorni", "Ore", "Dom./fest.", "F", "M", "P"])
    for c in wc[1]:
        c.font, c.fill, c.border, c.alignment = grassetto, testata, bordo, centro
    speciali = {i for i, d in enumerate(giorni) if d["domenica"] or d["festivo"]}
    for d in dip:
        riga: List[Any] = [f"{d['cognome']} {d['nome']}", d["tipo"]]
        for gg in giorni:
            c = d["celle"].get(gg["data"])
            if not c:
                riga.append(None)
                continue
            sig = SIGLA_ASSENZA.get(c.get("assenza") or "", "")
            ore = c.get("ore") or 0
            if sig and ore:
                riga.append(f"{sig} {_ore(ore)}")
            elif sig:
                riga.append(sig)
            else:
                riga.append(ore or None)
        t = d["totali"]
        riga += [t["giorni"], t["ore"], t["ore_festive"], t["ferie"], t["malattia"], t["permesso"]]
        wc.append(riga)
        for c in wc[wc.max_row]:
            c.border = bordo
            if c.column > 2:
                c.alignment = centro
    for i in speciali:
        col = i + 3
        for r in range(1, wc.max_row + 1):
            wc.cell(row=r, column=col).fill = grigio
    wc.column_dimensions["A"].width = 26
    wc.column_dimensions["B"].width = 14
    for i in range(len(giorni)):
        wc.column_dimensions[get_column_letter(i + 3)].width = 5.5
    for i in range(6):
        wc.column_dimensions[get_column_letter(len(giorni) + 3 + i)].width = 9
    wc.freeze_panes = "C2"

    # ---- Dettaglio ------------------------------------------------
    wd = wb.create_sheet("Dettaglio")
    wd.append(["Data", "Giorno", "Cognome", "Nome", "Codice fiscale", "Tipo", "Reparto",
               "Pranzo entrata", "Pranzo uscita", "Cena entrata", "Cena uscita",
               "Ore lorde", "Pausa (min)", "Ore nette", "Assenza",
               "Dom./festivo", "Corretta a mano", "Note"])
    for c in wd[1]:
        c.font, c.fill, c.border = grassetto, testata, bordo
    for d in dip:
        for gg in giorni:
            c = d["celle"].get(gg["data"])
            if not c or not (c.get("ore") or c.get("assenza")):
                continue
            pe, pu = _orari(c, "PRANZO")
            ce, cu = _orari(c, "CENA")
            aa, mm, dd = gg["data"].split("-")
            wd.append([
                f"{dd}/{mm}/{aa}", gg["nome"], d["cognome"], d["nome"], d["codice_fiscale"],
                d["tipo"], d["reparto"], pe, pu, ce, cu,
                c.get("lorde") or None, c.get("pausa_min") or None, c.get("ore") or None,
                (c.get("assenza") or "").capitalize(),
                "sì" if (gg["domenica"] or gg["festivo"]) else "",
                "sì" if c.get("corretta") else "",
                c.get("note") or "",
            ])
    for i, w in enumerate([11, 11, 18, 16, 19, 15, 10, 13, 13, 12, 12, 10, 11, 10, 10, 12, 14, 30],
                          start=1):
        wd.column_dimensions[get_column_letter(i)].width = w
    wd.freeze_panes = "A2"
    wd.auto_filter.ref = wd.dimensions

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
