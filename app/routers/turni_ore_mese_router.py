# @version: v1.0 — Ore del mese: griglia, correzioni, export PDF/Excel che ufficializza (2026-12-04)
# Modulo: dipendenti (sotto-modulo turni) — [core]
# -*- coding: utf-8 -*-
"""
Router «Ore del mese» — prefix /turni/ore-mese

  GET    /turni/ore-mese/?anno=&mese=        griglia dipendenti × giorni
  PUT    /turni/ore-mese/cella               salva la correzione di una cella
  DELETE /turni/ore-mese/cella?dipendente_id=&data=   «Torna al programmato»
  POST   /turni/ore-mese/esporta?anno=&mese=&formato=pdf|xlsx
         → rende il mese ufficiale (le bozze vanno sui turni veri) e dà il file

PERMESSI: tutto admin (superadmin implicito). Sono le ore che vanno in busta
paga e la scrittura tocca i turni veri: stesso livello della modifica dei turni.
La logica sta in turni_ore_mese_service / turni_ore_mese_export.
"""

from __future__ import annotations

import io
from datetime import date
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.services.permessi import richiede_ruoli
from app.services import turni_ore_mese_export as export
from app.services import turni_ore_mese_service as svc

router = APIRouter(prefix="/turni/ore-mese", tags=["Turni — Ore del mese"])

_admin = richiede_ruoli("admin", cosa="le ore del mese")

_MEDIA = {
    "pdf": "application/pdf",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


class RigaIn(BaseModel):
    turno_id: Optional[int] = None      # None = turno in più, non era in programma
    servizio: str                       # PRANZO / CENA
    ora_inizio: str
    ora_fine: str
    lavorato: bool = True               # False = turno in programma ma non fatto


class CellaIn(BaseModel):
    dipendente_id: int
    data: str                           # YYYY-MM-DD
    righe: List[RigaIn] = []
    assenza_tipo: Optional[str] = None  # FERIE / MALATTIA / PERMESSO / vuoto
    note: Optional[str] = None


def _mese_default(anno: Optional[int], mese: Optional[int]) -> tuple:
    """Senza parametri: il mese scorso (è quello che si manda allo studio)."""
    if anno and mese:
        return int(anno), int(mese)
    oggi = date.today()
    return (oggi.year - 1, 12) if oggi.month == 1 else (oggi.year, oggi.month - 1)


@router.get("/")
def get_ore_mese(
    anno: Optional[int] = Query(None),
    mese: Optional[int] = Query(None),
    user: Dict[str, Any] = Depends(_admin),
):
    a, m = _mese_default(anno, mese)
    try:
        return svc.griglia(a, m)
    except svc.OreMeseErrore as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/cella")
def put_cella(payload: CellaIn, user: Dict[str, Any] = Depends(_admin)):
    try:
        return svc.salva_correzione(
            dipendente_id=payload.dipendente_id,
            data=payload.data,
            righe=[r.dict() for r in payload.righe],
            assenza_tipo=payload.assenza_tipo,
            note=payload.note,
            utente=user.get("username") or "",
        )
    except svc.OreMeseErrore as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/cella")
def delete_cella(
    dipendente_id: int = Query(...),
    data: str = Query(...),
    user: Dict[str, Any] = Depends(_admin),
):
    try:
        return svc.annulla_correzione(dipendente_id, data)
    except svc.OreMeseErrore as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/esporta")
def post_esporta(
    anno: int = Query(...),
    mese: int = Query(...),
    formato: str = Query("pdf"),
    user: Dict[str, Any] = Depends(_admin),
):
    """Esportare rende il mese ufficiale: prima si applicano le bozze ai turni
    veri, poi si costruisce il file da quello che ora è nei turni."""
    formato = (formato or "").lower().strip()
    if formato not in _MEDIA:
        raise HTTPException(status_code=400, detail="formato deve essere pdf o xlsx")
    try:
        svc.ufficializza(anno, mese, user.get("username") or "", formato)
        g = svc.griglia(anno, mese)
    except svc.OreMeseErrore as e:
        raise HTTPException(status_code=400, detail=str(e))
    try:
        contenuto = export.pdf(g) if formato == "pdf" else export.xlsx(g)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Errore nella creazione del file: {e}")
    return StreamingResponse(
        io.BytesIO(contenuto),
        media_type=_MEDIA[formato],
        headers={
            "Content-Disposition": f'attachment; filename="{export.nome_file(g, formato)}"',
            "Cache-Control": "no-store",
        },
    )
