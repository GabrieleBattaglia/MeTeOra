# MeTeOra, le prove di Maiuscolo+Canc sul file che il motore tiene aperto.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 08/12/2026: nasce con la 3.31.20, rilievo R19 della revisione 1.

"""Il cestino fermava il motore solo se il nome del brano in corso era
identico, senza normcase; non scartava il seguente preparato; non
riprovava mentre mpv chiudeva il file nel suo filo; e saltava i conti dello
stop di V."""

import pytest

import questo_pc


@pytest.fixture
def cartella(finestra, monkeypatch, tmp_path):
    """Una cartella con due file, il cestino finto che toglie il file, e
    annotati gli stop e i file lasciati dal motore."""
    import os

    for nome in ("a.mp3", "b.mp3"):
        (tmp_path / nome).write_bytes(b"")
    pl = finestra._temporanea(str(tmp_path))
    voci = [finestra._aggiungi_voce(finestra.nodo_pc, "file", pl, brano) for brano in pl.brani]
    fatti = {"fermate": [], "lasciati": [], "tentativi": 0, "da_fallire": 0}

    def nel_cestino(percorso):
        fatti["tentativi"] += 1
        if fatti["tentativi"] <= fatti["da_fallire"]:
            return False
        os.remove(percorso)
        return True

    monkeypatch.setattr(questo_pc, "ha_il_cestino", lambda _percorso: True)
    monkeypatch.setattr(questo_pc, "nel_cestino", nel_cestino)
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo, genitore=None: True)
    monkeypatch.setattr(finestra, "_ferma", lambda sfumando: fatti["fermate"].append(sfumando))
    monkeypatch.setattr(finestra.motore, "lascia_il_file", lambda percorso: fatti["lasciati"].append(percorso))
    return pl, voci, fatti


def _in_corso(monkeypatch, finestra, percorso):
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda _motore: percorso))


def test_il_brano_in_corso_col_nome_in_maiuscolo_si_ferma(finestra, cartella, monkeypatch):
    pl, voci, fatti = cartella
    percorso = pl.brani[0].percorso
    _in_corso(monkeypatch, finestra, percorso.upper())
    finestra._al_cestino(voci[0])
    # Lo stop passa da _ferma, con i suoi conti, senza sfumare.
    assert fatti["fermate"] == [False] and fatti["lasciati"] == [percorso]


def test_il_seguente_preparato_si_scarta(finestra, cartella, monkeypatch):
    pl, voci, fatti = cartella
    _in_corso(monkeypatch, finestra, None)
    percorso = pl.brani[1].percorso
    finestra._preparato = (pl, pl.brani[1])
    finestra._al_cestino(voci[1])
    assert finestra._preparato is None and fatti["lasciati"] == [percorso] and fatti["fermate"] == []


def test_si_riprova_mentre_mpv_chiude_il_file(finestra, cartella, monkeypatch):
    pl, voci, fatti = cartella
    nome = pl.brani[0].nome_del_file
    _in_corso(monkeypatch, finestra, pl.brani[0].percorso)
    fatti["da_fallire"] = 2
    finestra._al_cestino(voci[0])
    assert fatti["tentativi"] == 3
    assert finestra._righe[-1].startswith(f"{nome} è nel cestino di Windows.")


def test_un_file_che_nessuno_tiene_non_si_riprova(finestra, cartella, monkeypatch):
    _pl, voci, fatti = cartella
    _in_corso(monkeypatch, finestra, None)
    fatti["da_fallire"] = 1
    finestra._al_cestino(voci[0])
    assert fatti["tentativi"] == 1 and fatti["fermate"] == []
    assert finestra._righe[-1].startswith("Non riesco a mandare nel cestino")


def test_la_selezione_ferma_il_brano_in_corso(finestra, cartella, monkeypatch):
    pl, voci, fatti = cartella
    _in_corso(monkeypatch, finestra, pl.brani[1].percorso.upper())
    monkeypatch.setattr(finestra, "_voci_selezionate", lambda: voci)
    finestra._cestina_selezione()
    assert fatti["fermate"] == [False]
    assert finestra._righe[-1].startswith("Nel cestino di Windows 2 file.")
