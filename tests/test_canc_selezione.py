# MeTeOra, le prove di Canc sulla selezione con le radio e le playlist dei siti.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 08/12/2026: nasce con la 3.31.18, rilievo R17 della revisione 1.

"""Canc su piu' voci non seguiva le regole di Canc su una voce sola: toglieva
le radio di radio-browser, lasciava nella plancia le voci delle Recenti
tolte, e ignorava in silenzio le playlist dei siti negli Indirizzi."""

import os
import re

import pytest

from playlist import Brano, Playlist

ALBUM = "https://x.it/album"


def _ultima(finestra):
    return re.sub(r" \d\d:\d\d$", "", finestra._righe[-1])


def _voce(finestra, radice, **cosa):
    """La voce sotto radice i cui dati hanno tutti i valori di cosa, per identita'."""
    return next(v for v in finestra._tutte_le_voci(radice) if all((finestra._dati(v) or {}).get(k) is x for k, x in cosa.items()))


@pytest.fixture
def domande(finestra, monkeypatch):
    fatte = []

    def conferma(domanda, titolo, genitore=None):
        fatte.append((domanda, titolo))
        return True

    monkeypatch.setattr(finestra, "_conferma", conferma)
    return fatte


def _recenti(finestra):
    for n in ("2", "1"):
        finestra.archivio.metti_la_radio(Brano(f"http://x/{n}.mp3", titolo=n, radio={"uuid": n, "paese": "IT"}))
    finestra.albero.Expand(finestra.nodo_radio)
    recenti = next(v for v in finestra._figli(finestra.nodo_radio) if finestra.albero.GetItemText(v).startswith("Recenti"))
    finestra.albero.Expand(recenti)
    return recenti


def _gruppo(finestra):
    gruppo = Playlist("Italia", [Brano("http://x/rai.mp3", titolo="Rai", radio={"uuid": "rai", "paese": "IT"})], cartella="")
    gruppo.radio_gruppo = True
    return gruppo, finestra._aggiungi_voce(finestra.nodo_radio, "brano", gruppo, gruppo.brani[0])


def _rock(finestra):
    finestra._aggiungi(None, [os.path.join("C:\\m", f) for f in ("a.mp3", "b.mp3")], nome="Rock")
    rock = next(pl for pl in finestra.archivio.playlist if pl.nome == "Rock")
    finestra.albero.Expand(_voce(finestra, finestra.nodo_playlist, playlist=rock))
    return rock


def _album(finestra):
    album = Playlist("Album", [Brano("https://x.it/t1", titolo="Uno")], indirizzo=ALBUM)
    finestra.archivio.in_rete.append(album)
    finestra._popola_playlist()
    finestra.albero.Expand(finestra.nodo_indirizzi)
    return album


def test_le_recenti_tolte_lasciano_la_plancia(finestra, monkeypatch, domande):
    recenti = _recenti(finestra)
    uno = finestra.archivio.radio.brani[0]
    monkeypatch.setattr(finestra, "_voci_selezionate", lambda: [_voce(finestra, recenti, brano=uno)])
    finestra._cancella_selezione()
    assert [b.titolo for b in finestra.archivio.radio.brani] == ["2"]
    assert finestra.albero.GetItemText(recenti) == "Recenti, 1 radio"
    assert [finestra._dati(v)["brano"].titolo for v in finestra._figli(recenti)] == ["2"]
    assert _ultima(finestra) == "Tolto 1 brano."


def test_le_radio_di_radio_browser_da_sole(finestra, monkeypatch, domande):
    gruppo, voce = _gruppo(finestra)
    monkeypatch.setattr(finestra, "_voci_selezionate", lambda: [voce])
    finestra._cancella_selezione()
    assert len(gruppo.brani) == 1 and domande == []
    assert _ultima(finestra) == "Le radio di radio-browser non si tolgono: Canc toglie quelle ascoltate di recente."


def test_le_radio_di_radio_browser_restano_con_gli_altri(finestra, monkeypatch, domande):
    gruppo, radio = _gruppo(finestra)
    rock = _rock(finestra)
    brano = _voce(finestra, finestra.nodo_playlist, brano=rock.brani[0])
    monkeypatch.setattr(finestra, "_voci_selezionate", lambda: [radio, brano])
    finestra._cancella_selezione()
    assert len(gruppo.brani) == 1 and [b.nome_del_file for b in rock.brani] == ["b.mp3"]
    assert _ultima(finestra) == "Tolto 1 brano. 1 radio di radio-browser è rimasta: non si toglie."


def test_le_playlist_dei_siti_si_tolgono(finestra, monkeypatch, domande):
    album = _album(finestra)
    monkeypatch.setattr(finestra, "_voci_selezionate", lambda: [_voce(finestra, finestra.nodo_indirizzi, playlist=album, tipo="playlist")])
    finestra._cancella_selezione()
    assert domande == [("Togliere dagli Indirizzi 1 playlist? Si riapre dal suo indirizzo.", "Indirizzi")]
    assert album not in finestra.archivio.in_rete
    assert _ultima(finestra) == "Eliminata 1 playlist."


def test_le_playlist_tue_e_dei_siti_insieme(finestra, monkeypatch, domande):
    album = _album(finestra)
    rock = _rock(finestra)
    voci = [_voce(finestra, finestra.nodo_indirizzi, playlist=album, tipo="playlist"), _voce(finestra, finestra.nodo_playlist, playlist=rock, tipo="playlist")]
    monkeypatch.setattr(finestra, "_voci_selezionate", lambda: voci)
    finestra._cancella_selezione()
    assert domande == [("Eliminare 2 playlist? I file restano sul disco. Quella del sito si riapre dal suo indirizzo.", "Elimina playlist")]
    assert album not in finestra.archivio.in_rete and rock not in finestra.archivio.playlist
    assert _ultima(finestra) == "Eliminate 2 playlist."


def test_le_playlist_tue_come_prima(finestra, monkeypatch, domande):
    rock = _rock(finestra)
    monkeypatch.setattr(finestra, "_voci_selezionate", lambda: [_voce(finestra, finestra.nodo_playlist, playlist=rock, tipo="playlist")])
    finestra._cancella_selezione()
    assert domande == [("Eliminare 1 playlist? I file restano sul disco.", "Elimina playlist")]
    assert _ultima(finestra) == "Eliminata 1 playlist."
