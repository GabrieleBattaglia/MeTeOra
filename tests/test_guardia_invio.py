# MeTeOra, le prove dell'Invio tenuto giu' nei dialoghi, con GuardiaInvio di GBwx.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 08/12/2026: nasce con la 3.31.29, rilievo R28 della revisione 1.

"""NVDA, nei campi di testo, rimanda l'Invio tenuto giu' come pressioni
nuove, che IsAutoRepeat non riconosce: l'Invio che ha aperto un dialogo
poteva chiuderlo subito, o aprire la prima voce della sua lista. Ogni
dialogo ora ha la sua GuardiaInvio: un Invio vale solo se arriva dopo la
grazia, contata dalla nascita del dialogo e dall'Invio precedente. Qui la
grazia e' di un minuto, e passa spostando indietro l'ultimo Invio."""

import re

import GBwx
import pytest
import wx

import dialoghi
from marcatori import Marcatori


@pytest.fixture
def genitore(app, monkeypatch):
    monkeypatch.setattr(GBwx, "_grazia_invio", lambda: 60.0)
    cornice = wx.Frame(None)
    yield cornice
    cornice.Destroy()


def _invio(dialogo, oggetto):
    evento = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
    evento.SetKeyCode(wx.WXK_RETURN)
    evento.SetEventObject(oggetto)
    dialogo._tasto(evento)
    return evento


def _passa_la_grazia(dialogo):
    dialogo.guardia.ultimo -= 120


@pytest.mark.parametrize("fai", ["donazione", "aggiornamento", "statistiche"])
def test_i_dialoghi_di_sola_lettura_non_si_chiudono_col_tasto_tenuto(genitore, monkeypatch, fai):
    if fai == "donazione":
        dialogo, chiusura = dialoghi.DialogoDonazione(genitore, "Offrimi un caffè."), wx.ID_NO
    elif fai == "aggiornamento":
        dialogo, chiusura = dialoghi.FinestraAggiornamento(genitore, "3.31.28", "3.32.0", "Novità."), wx.ID_NO
    else:
        dialogo, chiusura = dialoghi.FinestraStatistiche(genitore, "Statistiche.", {}), wx.ID_CANCEL
    try:
        finiti = []
        monkeypatch.setattr(dialogo, "EndModal", finiti.append)
        # L'Invio che arriva ancora dalla voce di menu non chiude, e non va al testo.
        assert not _invio(dialogo, dialogo.testo).GetSkipped()
        assert finiti == []
        # Ne arriva un altro, sempre dentro la grazia: il tasto e' ancora giu'.
        _passa_la_grazia(dialogo)
        dialogo.guardia.ultimo += 119
        _invio(dialogo, dialogo.testo)
        assert finiti == []
        # Lasciato il tasto, un Invio vero chiude.
        _passa_la_grazia(dialogo)
        _invio(dialogo, dialogo.testo)
        assert finiti == [chiusura]
    finally:
        dialogo.Destroy()


def test_nelle_statistiche_la_ricerca_va_avanti_premendo_di_fila(genitore, monkeypatch):
    dialogo = dialoghi.FinestraStatistiche(genitore, "Statistiche.", {})
    try:
        seguenti, finiti = [], []
        monkeypatch.setattr(dialogo, "_seguente", lambda: seguenti.append(1))
        monkeypatch.setattr(dialogo, "EndModal", finiti.append)
        dialogo._modello = re.compile("x")
        for _volta in range(3):
            _invio(dialogo, dialogo.testo)
        assert seguenti == [1, 1, 1] and finiti == []
    finally:
        dialogo.Destroy()


def test_le_liste_non_aprono_la_prima_voce_col_tasto_tenuto(genitore, monkeypatch, tmp_path):
    cambi = []
    impostazioni = dialoghi.FinestraImpostazioni(genitore, [("volume", "Volume della musica: 80")], lambda chiave, d: cambi.append(chiave))
    scelta = dialoghi.FinestraScelta(genitore, "Prova", ["uno", "due"])
    archivio = Marcatori(str(tmp_path / "marcatori.json"))
    archivio.carica()
    marcatori = dialoghi.FinestraMarcatori(genitore, archivio, {})
    try:
        scelte, rinominati = [], []
        monkeypatch.setattr(scelta, "EndModal", scelte.append)
        monkeypatch.setattr(marcatori, "_rinomina", lambda: rinominati.append(1))
        for dialogo in (impostazioni, scelta, marcatori):
            assert not _invio(dialogo, dialogo.lista).GetSkipped()
        assert (cambi, scelte, rinominati) == ([], [], [])
        for dialogo in (impostazioni, scelta, marcatori):
            _passa_la_grazia(dialogo)
            _invio(dialogo, dialogo.lista)
        assert (cambi, scelte, rinominati) == (["volume"], [wx.ID_OK], [1])
        # Subito dopo, un altro Invio e' ancora il tasto giu'.
        for dialogo in (impostazioni, scelta, marcatori):
            _invio(dialogo, dialogo.lista)
        assert (cambi, scelte, rinominati) == (["volume"], [wx.ID_OK], [1])
    finally:
        for dialogo in (impostazioni, scelta, marcatori):
            dialogo.Destroy()


def test_la_domanda_e_il_campo_di_testo(genitore):
    # La domanda con Si' e No ha No col fuoco: l'Invio tenuto giu' non
    # risponde. Il campo di testo non conferma. Dopo la grazia Invio passa ai
    # controlli di Windows, come prima.
    domanda = dialoghi.DialogoConferma(genitore, "Eliminare?", "Elimina")
    campo = dialoghi.DialogoTesto(genitore, "Nome:", "Rinomina", "M1")
    try:
        for dialogo, oggetto in ((domanda, domanda.no), (campo, campo)):
            assert not _invio(dialogo, oggetto).GetSkipped()
            _passa_la_grazia(dialogo)
            assert _invio(dialogo, oggetto).GetSkipped()
    finally:
        domanda.Destroy()
        campo.Destroy()
