# MeTeOra, le prove di Maiuscolo+Canc sugli indirizzi in rete.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 08/12/2026: nasce con la 3.31.16, rilievo R16 della revisione 1.

"""Maiuscolo+Canc non guardava se il brano era un indirizzo: chiedeva di
mandare nel cestino il file https://..., con Si' fermava la radio e poi
falliva; con la selezione gli indirizzi entravano nei conti della domanda."""

import re

import pytest

import questo_pc

RADIO = "https://radio.example.com/flusso"


def _ultima(finestra):
    return re.sub(r" \d\d:\d\d$", "", finestra._righe[-1])


@pytest.fixture
def mista(finestra, monkeypatch, tmp_path):
    """Una playlist con un file vero e un indirizzo, il cestino finto, e
    ogni domanda e ogni stop annotati."""
    vero = tmp_path / "a.mp3"
    vero.write_bytes(b"")
    finestra._aggiungi(None, [str(vero), RADIO], nome="Mista")
    pl = next(p for p in finestra.archivio.playlist if p.nome == "Mista")
    fatti = {"domande": [], "cestinati": [], "fermate": 0}
    monkeypatch.setattr(questo_pc, "ha_il_cestino", lambda _percorso: True)

    def nel_cestino(percorso):
        fatti["cestinati"].append(percorso)
        return True

    def ferma():
        fatti["fermate"] += 1

    def conferma(domanda, titolo, genitore=None):
        fatti["domande"].append(domanda)
        return True

    monkeypatch.setattr(questo_pc, "nel_cestino", nel_cestino)
    monkeypatch.setattr(finestra.motore, "stop", ferma)
    monkeypatch.setattr(finestra, "_conferma", conferma)
    voci = [finestra._aggiungi_voce(finestra.nodo_pc, "brano", pl, brano) for brano in pl.brani]
    return pl, voci, fatti


def test_un_indirizzo_non_va_nel_cestino(finestra, mista, monkeypatch):
    pl, voci, fatti = mista
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda _motore: RADIO))
    finestra._al_cestino(voci[1])
    assert fatti == {"domande": [], "cestinati": [], "fermate": 0}
    assert RADIO in [b.percorso for b in pl.brani]
    assert _ultima(finestra) == f"{pl.brani[1].nome_del_file} è un indirizzo in rete, non un file: non va nel cestino. Canc lo toglie dalla lista."


def test_la_selezione_di_soli_indirizzi(finestra, mista, monkeypatch):
    _pl, voci, fatti = mista
    monkeypatch.setattr(finestra, "_voci_selezionate", lambda: [voci[1]])
    finestra._cestina_selezione()
    assert fatti["domande"] == [] and fatti["cestinati"] == []
    assert _ultima(finestra) == "Maiuscolo+Canc manda nel cestino i file: gli indirizzi in rete non ci vanno, Canc li toglie dalla lista."


def test_la_selezione_mista_lascia_gli_indirizzi(finestra, mista, monkeypatch):
    pl, voci, fatti = mista
    monkeypatch.setattr(finestra, "_voci_selezionate", lambda: voci)
    finestra._cestina_selezione()
    assert len(fatti["domande"]) == 1 and fatti["domande"][0].startswith("Mandare nel cestino di Windows 1 file?")
    assert len(fatti["cestinati"]) == 1 and RADIO not in fatti["cestinati"]
    assert [b.percorso for b in pl.brani] == [RADIO]
    assert _ultima(finestra) == "Nel cestino di Windows 1 file. 1 indirizzo in rete è rimasto: non va nel cestino."


def test_la_selezione_senza_indirizzi_come_prima(finestra, mista, monkeypatch):
    _pl, voci, _fatti = mista
    monkeypatch.setattr(finestra, "_voci_selezionate", lambda: voci[:1])
    finestra._cestina_selezione()
    assert _ultima(finestra) == "Nel cestino di Windows 1 file."
