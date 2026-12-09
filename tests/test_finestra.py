# MeTeOra, le prove della finestra principale, sul desktop nascosto.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 30/09/2026: nasce con la tappa 1. Nella 1.55.0 le prove di velocita', tono, equalizzatore e dissolvenza, e del passaggio fra due brani (tappa 4, issue 15). Nella 1.103.0 le prove delle statistiche. Nella 1.104.0 quelle della pulizia all'avvio, delle statistiche salvate subito e della rinomina che porta con se' il punto e lo storico. Nella 1.105.0 quelle di Dove sono, l'apostrofo. Nella 1.105.1 quella della riga In riproduzione con i nomi delle liste di Dove sono. Nella 1.109.0 quelle di Ordina e Mescola. Nella 1.110.0 quelle della durata residua, Maiuscolo con l'apostrofo. Nella 1.111.0 quelle dello stato della selezione dato a NVDA dalla plancia, con un client MSAA nel processo (issue 21). Nella 1.112.0 quelle dei dischi della pulizia, anche del loro file che non si legge, e la prova della pulizia che toglie i file spariti non fa piu' leggere allo schedario i file finti; poi Riconosci questo disco, la riga che lo indica e la Sentinella che guarda i dischi dei file usati; infine la domanda di Riconosci questo disco con il conto delle voci, e la riga e il suono della Sentinella. Nella 1.113.0 quelle dell'importazione delle playlist M3U, M3U8 e PLS. Nella 1.113.1 quella dell'etichetta di un file delle console con un sottobrano senza durata (issue 24). Nella 1.113.3 quella della Barra dei comandi per il mouse, che nell'errore dice il suo nome (issue 26). Nella 1.113.5 quelle delle statistiche scritte solo se cambiate, al piu' ogni mezz'ora. Nella 1.116.0 quelle delle schede audio che vanno e tornano, e del brano che riparte quando la sua uscita si perde. Nella 1.116.1 quella della scheda delle statistiche con la scelta che manca. Nella 1.116.2 quella dei suoni di piu' e meno fatti al volo. Nella 1.116.3 quella dei comandi da fermi (issue 39). Nella 1.119.0 quelle degli speaker Cast e della lista delle destinazioni. Nella 2.7.3 quelle della guida rapida, con ogni combinazione presa dalle tabelle dei tasti e le combinazioni di ogni tasto di seguito, nell'ordine della regola. Nella 3.1.0 i banchi scaricati nella cartella della prova, e le voci dei componenti aggiuntivi. Nella 3.2.0 il ramo Indirizzi fra i rami principali, e i componenti sono sei. Nella 3.3.0 il ramo Radio fra i rami principali, e gli indirizzi saltati dall'importazione sono rtsp e mms. Nella 3.5.0 i marker su T, il ramo Registrazioni fra i rami principali, e le voci delle registrazioni nelle impostazioni. Nella 3.7.0 F10 dice la console letta, e le voci nuove delle impostazioni. Nella 3.8.1 lo sfondo dei caratteri del cruscotto. Nella 3.26.9 la posizione attesa negli speaker finti. Nella 3.26.14 i capitoli dei siti e X su un capitolo. Nella 3.26.25 la ripartenza dopo una lettura interrotta. Nella 3.31.0 i File aperti. Nella 3.31.6 le prove della lettura in disparte degli alberi sono in test_finestra_alberi.py.

import contextlib
import ctypes
import datetime
import html
import math
import os
import re
import sys
import threading
import time
import types

import pytest
import wx

import finestra as modulo
from playlist import Brano

HVSC = r"E:\C64Music"
TURBO_OUTRUN = os.path.join(HVSC, r"MUSICIANS\T\Tel_Jeroen\Turbo_Outrun.sid")


def _tasto(f, carattere=None, codice=None, maiuscolo=False, ctrl=False, alt=False):
    """Manda alla finestra un tasto come lo manderebbe Windows a EVT_CHAR_HOOK."""
    evento = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
    if carattere is not None:
        evento.SetUnicodeKey(ord(carattere.upper()))
        evento.SetKeyCode(ord(carattere.upper()))
    else:
        evento.SetKeyCode(codice)
    evento.SetShiftDown(maiuscolo)
    evento.SetControlDown(ctrl)
    evento.SetAltDown(alt)
    evento.SetEventObject(f)
    f._tasto(evento)


def _etichette(f, voce):
    return [f.albero.GetItemText(v) for v in f._figli(voce)]


def _senza_ora(riga):
    """Una riga della console senza l'ora che ha in fondo."""
    return re.sub(r" \d\d:\d\d$", "", riga)


def _ultima(f):
    return _senza_ora(f._righe[-1])


def test_aree_nell_ordine_di_tabulazione(finestra):
    focalizzabili = [c for c in finestra.albero.GetParent().GetChildren() if c.AcceptsFocus()]
    assert focalizzabili == [finestra.albero, finestra.console, finestra.cruscotto]
    assert [c.GetName() for c in focalizzabili] == ["Plancia dei comandi", "Console", "Cruscotto"]


def test_rami_principali(finestra):
    assert _etichette(finestra, finestra.albero.GetRootItem()) == ["Preferiti, brani: 0, totali: 0", "Playlist", "Questo PC", "Questa rete", "Indirizzi, brani: 0, totali: 0", "Radio", "Registrazioni",
        "Apri file", "Statistiche", "Impostazioni"]
    assert _etichette(finestra, finestra.nodo_playlist) == ["Nuova playlist", "Importa playlist"]


def test_questo_pc_si_carica_all_espansione(finestra):
    assert not list(finestra._figli(finestra.nodo_pc))
    finestra.albero.Expand(finestra.nodo_pc)
    unita = _etichette(finestra, finestra.nodo_pc)
    assert unita and all(":\\" in u for u in unita)


def test_nuova_playlist_aggiungi_sposta_togli(finestra, suoni_annotati):
    finestra._comando_nuova_playlist()
    pl = finestra.archivio.playlist[0]
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "Playlist, brani: 0, totali: 0"
    finestra._aggiungi(pl, [r"C:\m\uno.mp3", r"C:\m\due.mp3", r"C:\m\tre.mp3"])
    assert _ultima(finestra) == "Aggiunti alla playlist Playlist: 3 brani, ora 3 brani."
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo)
    # Il filtro non e' una voce della playlist: NVDA conta solo i brani.
    assert _etichette(finestra, nodo) == ["uno.mp3", "due.mp3", "tre.mp3"]
    finestra._sposta(pl, pl.brani[2], "cima")
    nodo = next(finestra._figli(finestra.nodo_playlist))
    assert _etichette(finestra, nodo) == ["tre.mp3", "uno.mp3", "due.mp3"]
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "tre.mp3"
    finestra._salta(pl, pl.brani[1])
    assert _etichette(finestra, nodo)[1] == "uno.mp3, saltato"
    finestra._togli(pl, pl.brani[0])
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "uno.mp3, saltato"
    assert os.path.isfile(finestra.archivio.percorso)
    assert "brano_tolto" in suoni_annotati


def test_nomi_dei_segni_tradotti_nella_console(finestra, monkeypatch):
    # La console traduce il nome del segno; le statistiche lo tengono in italiano.
    monkeypatch.setattr(modulo, "tradotto", lambda testo: {"o accentata": "o grave"}.get(testo, testo))
    contati = []
    monkeypatch.setattr(finestra._statistiche, "senza_comando", contati.append)
    assert _premi(finestra, "ò") == "Il tasto o grave non ha un comando."
    assert contati == ["o accentata"]


def test_dove_della_ricerca_tradotto(monkeypatch):
    # OVUNQUE resta il segno italiano dei confronti, e si traduce quando si scrive.
    monkeypatch.setattr(modulo, "tradotto", lambda testo: {modulo.OVUNQUE: "everywhere"}.get(testo, testo))
    assert modulo.dove_detto(modulo.OVUNQUE) == "everywhere"
    assert modulo.dove_detto("nella playlist Rock") == "nella playlist Rock"


def test_segni_nel_catalogo():
    # pybabel legge N_: i nomi dei segni arrivano ai traduttori.
    modello = os.path.join(os.path.dirname(os.path.abspath(modulo.__file__)), "locales", "messages.pot")
    with open(modello, encoding="utf-8") as f:
        testo = f.read()
    assert all(f'msgid "{nome}"' in testo for nome in [*modulo.NOMI_DEI_SEGNI.values(), modulo.OVUNQUE])


def test_tasti_liberi_e_numpad(finestra, suoni_annotati):
    # Un tasto senza comando lo dice, con il suo suono, e non arriva
    # all'albero (tappa 9); il tastierino resta a NVDA, in silenzio.
    assert _premi(finestra, "ò") == "Il tasto o accentata non ha un comando." and suoni_annotati[-1] == "non_disponibile"
    assert _premi(finestra, "ì") == "Il tasto i accentata non ha un comando."
    # La H e' il segnalibro dalla 2.2.0: Maiuscolo con Z resta libero.
    assert _premi(finestra, "z", maiuscolo=True) == "Maiuscolo+Z non ha un comando."
    # L'apostrofo e' Dove sono dalla 1.105.0, e con il Maiuscolo la durata
    # residua dalla 1.110.0: la i accentata col Maiuscolo resta libera.
    assert _premi(finestra, "ì", maiuscolo=True) == "Maiuscolo+i accentata non ha un comando."
    righe, suonati = len(finestra._righe), len(suoni_annotati)
    _tasto(finestra, codice=wx.WXK_NUMPAD_ADD)
    assert len(finestra._righe) == righe and len(suoni_annotati) == suonati
    # Ctrl e Alt fuori dalla regola dei tasti a lettera vanno a Windows, come
    # Ctrl con C per copiare (issue 38).
    evento = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
    evento.SetKeyCode(ord("C"))
    evento.SetUnicodeKey(ord("C"))
    evento.SetControlDown(True)
    assert finestra._esegui_il_tasto(evento) is False and evento.GetSkipped()
    # Canc, con il suo codice 127, va all'albero come prima: non e' un
    # carattere senza comando.
    for maiuscolo in (False, True):
        evento = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
        evento.SetKeyCode(wx.WXK_DELETE)
        evento.SetUnicodeKey(wx.WXK_DELETE)
        evento.SetShiftDown(maiuscolo)
        assert finestra._esegui_il_tasto(evento) is False and evento.GetSkipped()
    assert len(finestra._righe) == righe and len(suoni_annotati) == suonati
    # I caratteri che arrivano fino all'albero, per esempio con AltGr, si fermano li'.
    for carattere, fermato in (("[", True), (" ", False)):
        evento = wx.KeyEvent(wx.wxEVT_CHAR)
        evento.SetUnicodeKey(ord(carattere))
        finestra._carattere_nell_albero(evento)
        assert evento.GetSkipped() is not fermato


def test_senza_niente_in_corso(finestra, suoni_annotati):
    _tasto(finestra, "c")
    assert _ultima(finestra) == "Non sta suonando niente."
    _tasto(finestra, "x")
    assert _ultima(finestra) == "I Preferiti sono vuoti: F4 ci mette il brano selezionato."
    finestra._seleziona(finestra.nodo_pc)
    _tasto(finestra, "x")
    assert _ultima(finestra).startswith("Niente da riprodurre")
    _tasto(finestra, "b")
    assert _ultima(finestra) == "Non c'è una playlist in riproduzione."


def test_un_dialogo_aperto_si_chiede_in_un_posto_solo(finestra, monkeypatch):
    # Rilievo R67: IsWindowEnabled con le firme dichiarate, in un metodo solo.
    import inspect

    assert "windll.user32.IsWindowEnabled" not in inspect.getsource(modulo)
    assert modulo._finestra_abilitata.argtypes == [ctypes.wintypes.HWND]
    assert not finestra._con_un_dialogo_aperto()
    monkeypatch.setattr(modulo, "_finestra_abilitata", lambda _h: 0)
    assert finestra._con_un_dialogo_aperto()


def test_limiti_dei_testi_dalle_costanti(finestra, monkeypatch):
    # Rilievo R65: i testi dicono i limiti di valori.py, non numeri scritti a mano.
    import registrazioni

    monkeypatch.setattr(modulo.valori, "PASSO_VOLUME_MASSIMO", 60)
    monkeypatch.setattr(modulo.valori, "SECONDI_MINIMI", 0.2)
    assert "da 1 a 60." in " ".join(finestra._campo("passo_volume")[1])
    assert "almeno 0.2," in " ".join(finestra._campo("passo_avanti")[1])
    assert finestra._volume_massimo() == 300 and finestra._volume_illeggibile() == "Il volume non si legge."
    speaker = type("Speaker", (), {"nome": "Cucina"})()
    monkeypatch.setattr(type(finestra.motore), "lontano", property(lambda _motore: speaker))
    assert finestra._volume_massimo() == 100 and finestra._volume_illeggibile() == "Il volume di Cucina non si legge."
    flac = registrazioni.FORMATI["flac"]
    assert flac.nome == "FLAC" and flac.estensione == ".flac" and not flac.con_perdita


def test_volume_di_prima_con_il_volume_che_non_si_legge(finestra, monkeypatch):
    # Rilievo R61: con un volume che non si legge, come quello di uno speaker
    # Cast che non risponde, niente resta None, e il volume di prima resta.
    finestra.impostazioni["volume_di_prima"] = 80
    monkeypatch.setattr(finestra, "_volume_attuale", lambda: None)
    assert _premi(finestra, "m", ctrl=True, maiuscolo=True) == "Il volume non si legge."
    assert finestra.impostazioni["volume_di_prima"] == 80


def test_volume_e_muto(finestra, suoni_annotati, equalizzatore_annotato):
    # Issue 38 (2.0.0): il volume tutto su M; Ctrl e Maiuscolo lo abbassano e lo alzano.
    finestra.motore.volume = 95
    _tasto(finestra, "m", maiuscolo=True)
    assert _ultima(finestra) == "Volume 100."
    _tasto(finestra, "m", maiuscolo=True)
    assert _ultima(finestra) == "Volume 105, amplificato oltre il 100."
    _tasto(finestra, "m", ctrl=True)
    assert _ultima(finestra) == "Volume 100."
    finestra.motore.volume = 298
    _tasto(finestra, "m", maiuscolo=True)
    _tasto(finestra, "m", maiuscolo=True)
    assert _ultima(finestra) == "Volume già al massimo, 300."
    # Suonano al volo il volume nuovo (1.116.2), e le statistiche li contano;
    # il limite ha ancora il suo preset.
    assert equalizzatore_annotato == [("volume", 100), ("volume", 105), ("volume", 100), ("volume", 300)]
    assert suoni_annotati[-1] == "volume_al_limite"
    assert finestra._statistiche.dati["eventi"]["volume_su"] == 3 and finestra._statistiche.dati["eventi"]["volume_giu"] == 1
    # M da sola lo dice, con i limiti, senza suono.
    suonati = len(suoni_annotati)
    assert _premi(finestra, "m") == "Volume 300, amplificato oltre il 100, da 0 a 300."
    assert len(suoni_annotati) == suonati
    # Ctrl e Alt con M: lo zero, che fa da muto; Ctrl e Maiuscolo con M il
    # volume di prima, che dallo zero al massimo resta quello di partenza.
    finestra.motore.volume = 80
    assert _premi(finestra, "m", ctrl=True, alt=True) == "Volume 0."
    assert finestra.impostazioni["volume_di_prima"] == 80
    assert _premi(finestra, "m") == "Volume 0, da 0 a 300. Ctrl e Maiuscolo con M lo riportano a 80."
    assert _premi(finestra, "m", alt=True) == "Volume 300, amplificato oltre il 100."
    assert _premi(finestra, "m", ctrl=True, maiuscolo=True) == "Volume 80."
    assert finestra.impostazioni["volume_di_prima"] == -1
    assert _premi(finestra, "m", ctrl=True, maiuscolo=True) == "Il volume non è stato portato al massimo o a zero: resta 80."
    # Il pulsante Muto della barra: a zero, e di nuovo come prima.
    finestra._comando_muto()
    assert _ultima(finestra) == "Volume 0."
    finestra._comando_muto()
    assert _ultima(finestra) == "Volume 80." and finestra.impostazioni["volume"] == 80


def test_console_tiene_le_ultime_righe_e_il_cursore(finestra):
    # Le righe le dicono le impostazioni.
    assert finestra.impostazioni["righe_della_console"] == 2000
    finestra.impostazioni["righe_della_console"] = 150
    finestra.console.SetInsertionPoint(0)
    for i in range(400):
        finestra.scrivi(f"riga {i}")
    assert 150 <= len(finestra._righe) <= 250
    assert finestra._righe[-1].startswith("riga 399")
    testo = finestra.console.GetValue().replace("\r\n", "\n").replace("\r", "\n")
    assert testo.split("\n") == finestra._righe
    assert finestra.console.GetInsertionPoint() == 0


def test_cruscotto_secondo_il_contesto(finestra):
    finestra._area_precedente = "albero"
    finestra._seleziona(finestra.nodo_pc)
    assert finestra.righe_del_cruscotto()[0] == "Tasti per Questo PC."
    finestra._area_precedente = "console"
    assert finestra.righe_del_cruscotto()[0] == "Tasti per la console."
    assert len(finestra.righe_del_cruscotto()) >= 5


def _aspetta(condizione, secondi=5):
    fine = time.time() + secondi
    while time.time() < fine:
        wx.Yield()
        if condizione():
            return True
        time.sleep(0.05)
    return False


@pytest.mark.skipif(not os.path.isfile(TURBO_OUTRUN), reason="serve la collezione HVSC")
def test_riproduzione_di_una_cartella_e_selezione_ferma(finestra, suoni_annotati):
    cartella = os.path.dirname(TURBO_OUTRUN)
    finestra._seleziona(finestra.nodo_pc)
    finestra._suona_file(TURBO_OUTRUN, cartella)
    assert _ultima(finestra).startswith(f"In riproduzione: {TURBO_OUTRUN}, ")
    assert "Sottobrano 1 di 12." in _ultima(finestra)
    assert _aspetta(lambda: (finestra.motore.posizione or 0) > 0.2)
    selezione = finestra._voce_corrente()
    _tasto(finestra, "b")
    assert finestra._voce_corrente() == selezione
    assert suoni_annotati[-1] == "successivo"
    _tasto(finestra, "c")
    assert _ultima(finestra).startswith("Pausa")
    _tasto(finestra, "x")
    assert _ultima(finestra).startswith("Riprende")
    _tasto(finestra, "v")
    assert finestra.motore.in_corso is None
    finestra._brano_finito()


def test_esc_chiude_e_salva(finestra, suoni_annotati):
    finestra._comando_nuova_playlist()
    _tasto(finestra, codice=wx.WXK_ESCAPE)
    assert finestra._chiusa
    assert suoni_annotati[-1] == "uscita"
    assert os.path.isfile(finestra.impostazioni.percorso)


def test_cruscotto_ricorda_il_cursore(finestra):
    finestra._area_precedente = "console"
    finestra._rinfresca_cruscotto()
    finestra.cruscotto.SetInsertionPoint(20)
    finestra._rinfresca_cruscotto()
    assert finestra.cruscotto.GetInsertionPoint() == 20
    finestra._area_precedente = "albero"
    finestra._rinfresca_cruscotto()
    assert finestra.cruscotto.GetInsertionPoint() == 0
    # Il fuoco che se ne va e ritorna: il cursore torna dove era.
    finestra.cruscotto.SetInsertionPoint(30)
    finestra._cruscotto_lasciato(wx.FocusEvent(wx.wxEVT_KILL_FOCUS))
    finestra.cruscotto.SetInsertionPoint(0)
    finestra._fuoco_al_cruscotto(wx.FocusEvent(wx.wxEVT_SET_FOCUS))
    wx.Yield()
    assert finestra.cruscotto.GetInsertionPoint() == 30


def test_console_riscrive_la_riga_della_stessa_categoria(finestra):
    finestra.motore.volume = 50
    righe = len(finestra._righe)
    _tasto(finestra, "m", maiuscolo=True)
    _tasto(finestra, "m", maiuscolo=True)
    _tasto(finestra, "m", ctrl=True)
    assert len(finestra._righe) == righe + 1
    assert _ultima(finestra) == "Volume 55."
    testo = finestra.console.GetValue().replace("\r\n", "\n").replace("\r", "\n")
    assert testo.split("\n") == finestra._righe
    finestra.scrivi("altro")
    _tasto(finestra, "m", maiuscolo=True)
    assert [_senza_ora(r) for r in finestra._righe[-2:]] == ["altro", "Volume 60."]


def test_la_console_segue_il_fondo_senza_spostare_il_cursore(finestra):
    # Gabriele, 3.17.1: chi guarda il karaoke vedeva la console tornare in
    # cima a ogni riga, perche' la vista seguiva il cursore rimesso dov'era.
    import ctypes

    import finestra as modulo

    def scorrimento():
        info = modulo._Scorrimento(ctypes.sizeof(modulo._Scorrimento), modulo._SIF_ALL)
        assert modulo._leggi_lo_scorrimento(finestra.console.GetHandle(), modulo._SB_VERT, ctypes.byref(info))
        return info.nPos, info.nMax - int(info.nPage)

    def scorri(verso):
        modulo._manda_messaggio(finestra.console.GetHandle(), modulo._WM_VSCROLL, verso, 0)

    finestra.SetSize((900, 700))
    finestra.Layout()
    finestra.console.SetInsertionPoint(0)
    for i in range(80):
        finestra.scrivi(f"Riga {i}", ora=False)
    # La vista e' in fondo, il cursore e' rimasto in cima.
    posizione, fondo = scorrimento()
    assert fondo > 0 and posizione >= fondo - modulo.TOLLERANZA_DEL_FONDO and finestra.console.GetInsertionPoint() == 0
    # Chi guarda sale a rileggere: la riga nuova non lo sposta.
    scorri(6)
    finestra.scrivi("Mentre rileggo", ora=False)
    assert scorrimento()[0] == 0 and not finestra._console_in_fondo()
    # Riscende in fondo: le righe nuove, anche quelle riscritte, si seguono di nuovo.
    scorri(modulo._SB_BOTTOM)
    finestra.scrivi("Volume 50.", "volume")
    finestra.scrivi("Volume 55.", "volume")
    finestra.scrivi("Dopo", ora=False)
    posizione, fondo = scorrimento()
    assert posizione >= fondo - modulo.TOLLERANZA_DEL_FONDO and finestra._console_in_fondo() and finestra.console.GetInsertionPoint() == 0


def _aspetta_l_apertura(finestra):
    """Aspetta l'esploratore e fa le fette rimaste dell'apertura, come il filo
    della finestra quando arrivano i suoi avvisi."""
    for _giro in range(1000):
        apertura = finestra._apertura
        if apertura is None:
            return
        if apertura.esploratore is not None and hasattr(apertura.esploratore, "aspetta"):
            apertura.esploratore.aspetta()
        finestra._passo_dell_apertura(apertura)
    raise AssertionError("L'apertura non finisce.")


class _EsploratoreFinto:
    """Un esploratore che non legge niente: gli avvisi li mette la prova in
    da_dare, e finisce quando la prova lo dice."""

    def __init__(self, radici, contatore=None, avvisa=None, cedi=None):
        self.radici, self.avvisa = list(radici), avvisa
        self.lette, self.in_lettura, self.finita, self.fermata = 0, None, False, False
        self.illeggibili, self.cartelle_mute, self.senza_risposta = 0, [], []
        self.da_dare = []

    def avvia(self):
        return self

    def ferma(self):
        self.fermata = True

    def prendi(self):
        dati, self.da_dare = self.da_dare, []
        return dati


def test_f9_dice_maiuscolo_apre_ctrl_chiude(finestra, suoni_annotati):
    # 2.7.0, tappa 17: tutto su F9, con la regola della issue 38. F9 da solo
    # dice lo stato, Maiuscolo apre il ramo con tutto dentro, Ctrl lo chiude.
    finestra._aggiungi(None, [os.path.join(r"C:\m", "uno.mp3")])
    finestra._seleziona(finestra.nodo_playlist)
    suonati = len(suoni_annotati)
    _tasto(finestra, codice=wx.WXK_F9)
    assert _ultima(finestra) == "Playlist: chiuso." and len(suoni_annotati) == suonati
    _tasto(finestra, codice=wx.WXK_F9, maiuscolo=True)
    _aspetta_l_apertura(finestra)
    nodo = next(finestra._figli(finestra.nodo_playlist))
    assert finestra.albero.IsExpanded(nodo)
    # La playlist con il suo brano, e i comandi del ramo, come Nuova playlist.
    assert _ultima(finestra) == "Aperto tutto dentro Playlist: 4 voci e 1 ramo aperto." and suoni_annotati[-1] == "apri_tutto"
    _tasto(finestra, codice=wx.WXK_F9)
    assert _ultima(finestra) == "Playlist: aperto, con 4 voci e 1 ramo aperto dentro."
    finestra._seleziona(next(finestra._figli(nodo)))
    _tasto(finestra, codice=wx.WXK_F9, ctrl=True)
    assert not finestra.albero.IsExpanded(nodo)
    assert finestra._voce_corrente() == nodo
    assert suoni_annotati[-1] == "chiudi_tutto"
    # F10 da solo dice la lettura della console (3.7.0), e non va a Windows.
    _tasto(finestra, codice=wx.WXK_F10)
    assert _ultima(finestra) == "La console non si legge da sola."


def test_maiuscolo_c_non_tocca_il_loop(finestra):
    # Dalla 1.58.0 il loop si toglie con Maiuscolo con X, a giro: Maiuscolo
    # con C e' libero.
    finestra.coda.loop_playlist = finestra.archivio.preferiti
    _tasto(finestra, "c", maiuscolo=True)
    assert finestra.coda.loop_playlist is finestra.archivio.preferiti


def _voce(f, radice, condizione):
    return next(v for v in f._tutte_le_voci(radice) if condizione(f._dati(v) or {}))


def _premi(f, carattere, maiuscolo=False, ctrl=False, alt=False):
    _tasto(f, carattere, maiuscolo=maiuscolo, ctrl=ctrl, alt=alt)
    return _ultima(f)


@pytest.mark.skipif(not os.path.isfile(TURBO_OUTRUN), reason="serve la collezione HVSC")
def test_sottobrani_nella_plancia(finestra, suoni_annotati, tmp_path):
    import shutil

    cartella = tmp_path / "sid"
    cartella.mkdir()
    shutil.copy(TURBO_OUTRUN, cartella)
    # Questo PC si carica prima: aprendosi dopo, cancellerebbe la cartella finta.
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "sid", data={"tipo": "cartella", "percorso": str(cartella), "caricato": False})
    finestra.albero.SetItemHasChildren(nodo, True)
    finestra.albero.Expand(nodo)
    voce_file = next(finestra._figli(nodo))
    assert finestra.albero.ItemHasChildren(voce_file)
    finestra.albero.Expand(voce_file)
    sottobrani = _etichette(finestra, voce_file)
    assert len(sottobrani) == 12 and sottobrani[2] == "Sottobrano 3 di 12, 3:00"
    finestra._seleziona(list(finestra._figli(voce_file))[2])
    assert "Sottobrano 3 di 12." in _premi(finestra, "x")
    assert _etichette(finestra, voce_file)[2].endswith(", in riproduzione")
    # Con il SID aperto, B e Z passano da un sottobrano all'altro.
    assert _premi(finestra, "b").endswith("Sottobrano 4 di 12.")
    assert suoni_annotati[-1] == "successivo"
    _premi(finestra, "z")
    assert finestra.motore.sottobrano == 3
    finestra.motore.stop()
    brano = finestra._dati(voce_file)["brano"]
    finestra._aggiungi(None, [Brano(brano.percorso, sottobrano=5)])
    pl = finestra.archivio.playlist[0]
    nodo_pl = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo_pl)
    assert _etichette(finestra, nodo_pl) == ["Turbo_Outrun.sid, sottobrano 5 di 12"]
    assert not finestra.albero.ItemHasChildren(next(finestra._figli(nodo_pl)))
    assert pl.brani[0].sottobrano == 5


def test_sottobrani_delle_console_nella_plancia(finestra, tmp_path):
    import chip

    if not chip.presente():
        pytest.skip("manca lib/libgme.dll: la mette strumenti/prepara_ambiente.py")
    from test_chip import nsf_di_prova

    cartella = tmp_path / "nes"
    cartella.mkdir()
    nsf_di_prova(cartella / "gioco.nsf")
    (cartella / "gioco.m3u").write_text("gioco.nsf::NSF,2,Il secondo,0:42,,3\ngioco.nsf::NSF,1,,1:05,,\n", encoding="cp1252")
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "nes", data={"tipo": "cartella", "percorso": str(cartella), "caricato": False})
    finestra.albero.SetItemHasChildren(nodo, True)
    finestra.albero.Expand(nodo)
    voce_file = next(finestra._figli(nodo))
    assert finestra.albero.GetItemText(voce_file).startswith("gioco.nsf")
    assert finestra.albero.ItemHasChildren(voce_file)
    finestra.albero.Expand(voce_file)
    # Il titolo del brano, se il .m3u lo dice; la durata comprende la dissolvenza.
    assert _etichette(finestra, voce_file) == ["Sottobrano 1 di 2, Il secondo, 0:45", "Sottobrano 2 di 2, 1:13"]


def test_il_fuoco_resta_sul_sottobrano_dopo_una_ricostruzione(finestra, tmp_path):
    import chip

    if not chip.presente():
        pytest.skip("manca lib/libgme.dll: la mette strumenti/prepara_ambiente.py")
    from test_chip import nsf_di_prova

    finestra._aggiungi(None, [nsf_di_prova(tmp_path / "gioco.nsf"), str(tmp_path / "altro.mp3")])
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo)
    gioco, altro = list(finestra._figli(nodo))
    finestra.albero.Expand(gioco)
    finestra._seleziona(list(finestra._figli(gioco))[1])
    # F4 su un altro brano rifa' il ramo Playlist: il fuoco torna sul
    # sottobrano, non sul suo file (tappa 9).
    finestra._ai_preferiti(finestra._dati(altro)["brano"])
    dati = finestra._dati(finestra._voce_corrente())
    assert dati["tipo"] == "sottobrano" and dati["numero"] == 2


def test_loop_a_b_con_maiuscolo_x(finestra, suoni_annotati):
    finestra._aggiungi(None, [os.path.join(r"C:\m", f"{n}.mp3") for n in range(1, 6)])
    pl = finestra.archivio.playlist[0]
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo)

    def scegli(n):
        finestra._seleziona(_voce(finestra, nodo, lambda d: d.get("brano") is pl.brani[n - 1]))

    finestra._seleziona(finestra.nodo_pc)
    assert _premi(finestra, "x", maiuscolo=True).startswith("Il loop si mette su un brano")
    assert suoni_annotati[-1] == "loop_non_qui"
    # Maiuscolo con X, a giro (1.58.0): punto A, punto B, loop tolto.
    scegli(2)
    assert _premi(finestra, "x", maiuscolo=True).startswith("Punto A del loop su 2.mp3.")
    assert suoni_annotati[-1] == "loop_a_messo"
    scegli(4)
    assert _premi(finestra, "x", maiuscolo=True) == "Loop fra 2.mp3 e 4.mp3: 3 brani. Maiuscolo+X lo toglie."
    assert suoni_annotati[-1] == "loop_b_messo"
    assert _etichette(finestra, nodo)[1] == "2.mp3, punto A del loop"
    assert _etichette(finestra, nodo)[3] == "4.mp3, punto B del loop"
    scegli(5)
    assert "fuori dal loop" in _premi(finestra, "x")
    assert suoni_annotati[-1] == "fuori_dal_loop"
    # Con A e B, Maiuscolo con X toglie tutti e due, da qualsiasi punto.
    finestra._seleziona(finestra.nodo_pc)
    assert _premi(finestra, "x", maiuscolo=True).startswith("Loop tolto")
    assert suoni_annotati[-1] == "loop_tolto" and finestra.coda.loop_playlist is None
    assert _etichette(finestra, nodo)[1] == "2.mp3" and _etichette(finestra, nodo)[3] == "4.mp3"
    # Il punto B sullo stesso brano del punto A: quel brano si ripete da solo.
    scegli(3)
    _tasto(finestra, "x", maiuscolo=True)
    assert _premi(finestra, "x", maiuscolo=True) == "Loop fra 3.mp3 e 3.mp3: 1 brano. Maiuscolo+X lo toglie."
    _tasto(finestra, "x", maiuscolo=True)
    # Maiuscolo con C e' libero.
    assert finestra.coda.loop_playlist is None and ("c", True) not in modulo.TASTI


def test_maiuscolo_canc_manda_nel_cestino(finestra, suoni_annotati, tmp_path, monkeypatch):
    import questo_pc

    cestinati = []
    monkeypatch.setattr(questo_pc, "nel_cestino", lambda p: cestinati.append(p) or True)
    risposte = [False, True, True]
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo: risposte.pop(0))
    for nome in ("a.mp3", "b.mp3"):
        (tmp_path / nome).write_bytes(b"")
    finestra._aggiungi(None, [str(tmp_path / "a.mp3"), str(tmp_path / "b.mp3")])
    pl = finestra.archivio.playlist[0]
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo)
    primo = next(finestra._figli(nodo))
    finestra._al_cestino(primo)
    assert _ultima(finestra) == "Il file resta dov'è." and not cestinati
    finestra._al_cestino(next(finestra._figli(next(finestra._figli(finestra.nodo_playlist)))))
    assert cestinati == [str(tmp_path / "a.mp3")]
    assert [b.nome_del_file for b in pl.brani] == ["b.mp3"]
    assert _ultima(finestra) == "a.mp3 è nel cestino di Windows."
    finestra.albero.Expand(finestra.nodo_pc)
    cartella = finestra.albero.AppendItem(finestra.nodo_pc, "prova", data={"tipo": "cartella", "percorso": str(tmp_path), "caricato": False})
    finestra.albero.SetItemHasChildren(cartella, True)
    finestra.albero.Expand(cartella)
    assert _etichette(finestra, cartella) == ["a.mp3", "b.mp3"]
    finestra._al_cestino(next(finestra._figli(cartella)))
    assert _etichette(finestra, cartella) == ["b.mp3"]
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "b.mp3"
    assert suoni_annotati[-1] == "cestino"


def test_cartella_suona_con_le_sottocartelle_e_f8_la_ritrova(finestra, monkeypatch):
    import tempfile

    suonati = []

    def suona(percorso, sottobrano=None, inizio=None, sfuma_lo_stesso=False, **_altro):
        suonati.append(percorso)
        finestra.motore._in_corso = percorso

    monkeypatch.setattr(finestra.motore, "suona", suona)
    # Lo schedario non legge i file finti: la sonda di libmpv li terrebbe
    # aperti mentre la cartella si cancella, e Windows la troverebbe in uso.
    monkeypatch.setattr(finestra.schedario, "chiedi", lambda _percorsi: None)
    # Una cartella visibile: le cartelle temporanee di Windows stanno sotto
    # AppData, che e' nascosta e in Questo PC non compare.
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) as radice:
        base = os.path.join(radice, "Musica")
        os.makedirs(os.path.join(base, "Dentro"))
        for percorso in (os.path.join(base, "uno.mp3"), os.path.join(base, "Dentro", "due.mp3")):
            open(percorso, "wb").close()
        finestra._riproduci_cartella(base)
        assert suonati == [os.path.join(base, "uno.mp3")]
        assert _ultima(finestra).endswith(", 1 di 2, cartella Musica.")
        _tasto(finestra, "b")
        assert suonati[-1] == os.path.join(base, "Dentro", "due.mp3")
        finestra._vai_al_brano()
        selezione = finestra._voce_corrente()
        assert finestra.albero.GetItemText(selezione) == "due.mp3, in riproduzione"
        # La plancia scrive le cartelle con le maiuscole vere del disco, che
        # possono non essere quelle del percorso della prova (sul PC gigante
        # la cartella e' Mine).
        assert os.path.normcase(finestra._dati(finestra.albero.GetItemParent(selezione))["percorso"]) == os.path.normcase(os.path.join(base, "Dentro"))
        finestra.motore._in_corso = None


def test_f8_ritrova_la_cartella_scritta_con_altre_maiuscole(finestra, monkeypatch):
    # 1.104.2: una cartella suonata con un percorso scritto in maiuscolo e'
    # la stessa che la plancia apre con le maiuscole vere del disco. Prima
    # diventavano due playlist temporanee, e F8 non ritrovava il brano.
    import tempfile

    def suona(percorso, sottobrano=None, inizio=None, sfuma_lo_stesso=False, **_altro):
        finestra.motore._in_corso = percorso

    monkeypatch.setattr(finestra.motore, "suona", suona)
    monkeypatch.setattr(finestra.schedario, "chiedi", lambda _percorsi: None)
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) as radice:
        base = os.path.join(radice, "Musica")
        os.makedirs(os.path.join(base, "Dentro"))
        for percorso in (os.path.join(base, "uno.mp3"), os.path.join(base, "Dentro", "due.mp3")):
            open(percorso, "wb").close()
        finestra._riproduci_cartella(base.upper())
        _tasto(finestra, "b")
        assert finestra.coda.corrente.percorso == os.path.join(base.upper(), "Dentro", "due.mp3")
        finestra._vai_al_brano()
        selezione = finestra._voce_corrente()
        assert finestra.albero.GetItemText(selezione) == "due.mp3, in riproduzione"
        assert finestra._dati(selezione)["brano"] is finestra.coda.corrente
        finestra.motore._in_corso = None


def test_preferiti(finestra, suoni_annotati):
    finestra._aggiungi(None, [os.path.join(r"C:\m", f"{n}.mp3") for n in range(1, 4)])
    pl = finestra.archivio.playlist[0]
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo)
    finestra._seleziona(list(finestra._figli(nodo))[1])
    _tasto(finestra, codice=wx.WXK_F4)
    assert _ultima(finestra) == "2.mp3 è nei Preferiti, che ora hanno 1 brano."
    assert finestra.albero.GetItemText(finestra.nodo_preferiti) == "Preferiti, brani: 1 (senza durata), totali: 1 (senza durata)"
    _tasto(finestra, codice=wx.WXK_F4)
    assert _ultima(finestra) == "2.mp3 è già nei Preferiti."
    preferito = finestra.archivio.preferiti.brani[0]
    assert preferito is not pl.brani[1] and preferito.percorso == pl.brani[1].percorso
    finestra._cancella(finestra.nodo_preferiti)
    assert _ultima(finestra).startswith("I Preferiti non si eliminano")
    finestra.albero.Expand(finestra.nodo_preferiti)
    finestra._cancella(next(finestra._figli(finestra.nodo_preferiti)))
    assert not finestra.archivio.preferiti.brani
    assert finestra.albero.GetItemText(finestra.nodo_preferiti) == "Preferiti, brani: 0, totali: 0"
    finestra.archivio.preferiti.brani.append(preferito)
    finestra._salva_archivio()
    from playlist import Archivio

    di_nuovo = Archivio(finestra.archivio.percorso)
    di_nuovo.carica()
    assert [b.percorso for b in di_nuovo.preferiti.brani] == [preferito.percorso]


@pytest.mark.skipif(not os.path.isfile(TURBO_OUTRUN), reason="serve la collezione HVSC")
def test_durate_delle_playlist(finestra):
    finestra._aggiungi(None, [TURBO_OUTRUN, Brano(TURBO_OUTRUN, sottobrano=3)])
    finestra.schedario.aspetta()
    finestra._schede_arrivate()
    nodo = next(finestra._figli(finestra.nodo_playlist))
    assert finestra.albero.GetItemText(nodo) == "Playlist, brani: 2 (8:34), totali: 2 (8:34)"
    # Il salvataggio va in disparte (3.31.32).
    finestra.schedario._scrittura.join()
    assert os.path.isfile(finestra.schedario.percorso)


def test_filtro_nella_plancia_e_nella_riproduzione(finestra, suoni_annotati, monkeypatch):
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("rock uno.mp3", "jazz due.mp3", "rock tre.mp3")])
    pl = finestra.archivio.playlist[0]
    risposte = iter(["rock|", "rock -tre"])

    class Finto:
        def __init__(self, *_a):
            self.testo = next(risposte)

        def __enter__(self):
            return self

        def __exit__(self, *_a):
            return False

        def ShowModal(self):
            return wx.ID_OK

    monkeypatch.setattr(modulo, "FinestraFiltro", Finto)
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra._seleziona(nodo)
    finestra._modifica_filtro(pl)
    assert any(r.startswith("Nel filtro non capisco") for r in finestra._righe)
    assert _ultima(finestra) == "Filtro di Playlist: rock -tre. Passa 1 brano su 3."
    # Il filtro sta nell'etichetta della playlist, e il fuoco resta lì.
    nodo = next(finestra._figli(finestra.nodo_playlist))
    assert finestra._voce_corrente() == nodo
    assert finestra.albero.GetItemText(nodo) == "Playlist, brani: 1 (senza durata), totali: 3 (senza durata), filtro: rock -tre"
    finestra.albero.Expand(nodo)
    assert _etichette(finestra, nodo) == ["rock uno.mp3"]
    assert finestra.coda.primo(pl) is pl.brani[0]
    finestra.coda.imposta(pl, pl.brani[0])
    assert finestra.coda.successivo() is None
    # Il menu della playlist ha il filtro, e Togli il filtro quando c'è.
    voci = dict(finestra._voci_del_menu(finestra._dati(nodo)))
    assert list(voci) == ["Riproduci", "Filtro", "Togli il filtro", "Rinomina", "Ordina", "Mescola", "Elimina", "Leggi i dettagli"]
    voci["Togli il filtro"]()
    assert _ultima(finestra).startswith("Filtro di Playlist svuotato")
    assert pl.filtro == ""
    assert [n for n, _a in finestra._voci_del_menu(finestra._dati(finestra.nodo_preferiti))] == ["Riproduci", "Filtro", "Ordina", "Mescola", "Leggi i dettagli"]
    from playlist import Archivio

    finestra._imposta_filtro(pl, "jazz")
    di_nuovo = Archivio(finestra.archivio.percorso)
    di_nuovo.carica()
    assert di_nuovo.playlist[0].filtro == "jazz"


def test_campo_del_filtro_ctrl_invio_va_a_capo(finestra):
    dialogo = modulo.FinestraFiltro(finestra, "Filtro di Prova", "rock", modulo.ISTRUZIONI_DEL_FILTRO)
    try:
        evento = wx.KeyEvent(wx.wxEVT_KEY_DOWN)
        evento.SetKeyCode(wx.WXK_RETURN)
        evento.SetControlDown(True)
        # In cima le istruzioni come commenti; il testo di prima arriva
        # selezionato nell'ultima riga.
        valore = dialogo.campo.GetValue().replace(chr(13), "")
        assert valore.startswith("$ Puoi usare questi comandi per comporre il filtro.\n$ ")
        assert valore.endswith("\nrock")
        assert dialogo.campo.GetStringSelection() == "rock"
        dialogo.campo.SetInsertionPointEnd()
        dialogo._tasto(evento)
        assert dialogo.campo.GetValue().replace(chr(13), "").endswith("rock" + chr(10))
        # Le righe di commento non contano.
        assert dialogo.testo == "rock"
        assert dialogo.campo.GetName() == "Filtro di Prova"
    finally:
        dialogo.Destroy()
    dialogo = modulo.FinestraFiltro(finestra, "Ricerca", "", modulo.ISTRUZIONI_DELLA_RICERCA)
    try:
        # Senza testo di prima il cursore aspetta sull'ultima riga, vuota.
        assert dialogo.campo.GetValue().endswith(chr(10))
        assert dialogo.campo.GetInsertionPoint() == dialogo.campo.GetLastPosition()
        assert dialogo.testo == ""
        assert "per comporre la ricerca" in dialogo.campo.GetValue()
    finally:
        dialogo.Destroy()


def test_gli_esempi_delle_istruzioni_funzionano():
    """Ogni esempio delle istruzioni del filtro c'è davvero, e si capisce."""
    from filtro import Filtro

    istruzioni = " ".join(modulo.ISTRUZIONI_DEL_FILTRO)
    for esempio in ("rob hubbard", "hubbard|galway", "-remix", "comm*do", "vol#", '"last ninja"', "t<=3:00", "t>90", "d>5m", "d<700k",
            "y<1990", "r>1", "k=sid", "k=audio", "k=video", "k=tracker", "k=midi", "k=flac", "a=hubbard", "n=commando", "p=c64music", "s=1", "s=0"):
        assert esempio in istruzioni, esempio
        Filtro(esempio)


def test_durate_nella_plancia(finestra):
    percorso = os.path.join(r"C:\m", "lungo.mp3")
    finestra._aggiungi(None, [percorso])
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo)
    assert _etichette(finestra, nodo)[0] == "lungo.mp3"
    # Rilievo R38 della revisione 1 (3.31.38): la scheda messa a mano in
    # schedario.schede arrivava nelle etichette solo se il filo dello
    # schedario aveva gia' annotato da se' una variazione per il file, e la
    # prova dipendeva dai suoi tempi. Ora si aspetta il filo, la finestra
    # prende le sue variazioni, e la scheda arriva dalla strada vera, che la
    # annota.
    finestra.schedario.aspetta()
    finestra._schede_arrivate()
    finestra.schedario.metti_la_scheda(percorso, {"dim": 1, "mod": 0, "durata": 125.5, "tag": {}, "sottobrani": None, "durate_sid": None})
    finestra._schede_arrivate()
    assert _etichette(finestra, nodo)[0] == "lungo.mp3, 2:05.500"


def _finto_motore(finestra, monkeypatch):
    suonati = []

    def suona(percorso, sottobrano=None, inizio=None, sfuma_lo_stesso=False, **_altro):
        suonati.append((os.path.basename(percorso), sottobrano))
        finestra.motore._in_corso = percorso
        finestra.motore.sottobrano = sottobrano

    monkeypatch.setattr(finestra.motore, "suona", suona)
    return suonati


def test_doppioni_della_finestra_in_un_posto_solo(finestra, monkeypatch, tmp_path):
    # Rilievo R57: gli aiuti che prendono il posto dei pezzi ripetuti.
    finestra._timer_a_fine_brano = True
    assert finestra._togli_il_timer() is True and finestra._togli_il_timer() is False
    monkeypatch.setattr(type(finestra.motore), "sottobrani", property(lambda _m: 0), raising=False)
    assert finestra._sottobrano_in_corso() is None
    a, b = str(tmp_path / "a.mp3"), str(tmp_path / "b.mp3")
    finestra._aggiungi(None, [a, b])
    pl = finestra.archivio.playlist[0]
    voci = finestra._voci_del_brano_nella_playlist(pl, pl.brani[0])
    assert [v[0] for v in voci] == ["Riproduci", "Sposta su", "Sposta giù", "Sposta in cima", "Sposta in fondo", "Saltato", "Togli dalla playlist"]
    nodo, = _playlist_di_prova(finestra)
    finestra.albero.Expand(nodo)
    seconda = _voce_di(finestra, nodo, "b.mp3")
    assert finestra._voce_del_brano(nodo, pl.brani[1], None) == seconda
    assert finestra._voce_del_brano(nodo, "nuova_playlist", "altro") == "altro"
    assert modulo.oggetto_della_voce({"tipo": "brano", "brano": pl.brani[0], "playlist": pl}) is pl.brani[0]
    assert modulo.oggetto_della_voce({"tipo": "playlist", "playlist": pl}) is pl
    assert modulo.oggetto_della_voce({"tipo": "sottobrano", "playlist": pl}) is None and modulo.oggetto_della_voce({}) is None


def test_le_temporanee_si_sfoltiscono(finestra, tmp_path):
    # Rilievo R58: dopo una passata ricorsiva restano solo le temporanee che
    # servono, quelle della coda, della lista che sta per suonare e della plancia.
    from alberi import Albero

    cartelle = {}
    for nome in ("uno", "due", "tre"):
        cartella = tmp_path / "radice" / nome
        cartella.mkdir(parents=True)
        (cartella / f"{nome}.mp3").write_bytes(b"")
        cartelle[nome] = str(cartella)
    uno = finestra._temporanea(cartelle["uno"])
    finestra._temporanea(cartelle["due"])
    finestra.coda.imposta(uno, uno.brani[0])
    ricorsiva = finestra._playlist_ricorsiva(Albero(cartelle["tre"]).leggi())
    tenute = set(finestra._temporanee)
    assert modulo.pulizia.norm(cartelle["uno"]) in tenute and modulo.pulizia.norm(cartelle["tre"]) in tenute
    assert modulo.pulizia.norm(cartelle["due"]) not in tenute
    # Il brano che suona dalla ricorsiva resta lo stesso nella sua cartella.
    finestra.coda.imposta(ricorsiva, ricorsiva.brani[0])
    finestra._playlist_ricorsiva(Albero(cartelle["due"]).leggi())
    assert finestra._temporanea(cartelle["tre"]).brani[0] is ricorsiva.brani[0]
    assert modulo.pulizia.norm(cartelle["uno"]) not in finestra._temporanee
    # Gli stessi file con le maiuscole cambiate restano la stessa lista.
    tre = finestra._temporanea(cartelle["tre"])
    assert finestra._temporanea(cartelle["tre"], [tre.brani[0].percorso.upper()]) is tre


def test_le_unita_di_rete_fuori_dal_totale_dal_codice(finestra, monkeypatch):
    # Rilievo R60: l'unita' di rete si riconosce dal codice di Windows, non
    # dal nome tradotto, che potrebbe coincidere con quello di un disco.
    import dettagli

    giga = 1024 ** 3
    # 4 e' DRIVE_REMOTE di Windows.
    unita = {"C:\\": (3, "disco", 1), "Z:\\": (4, "disco", 2)}
    monkeypatch.setattr(modulo.questo_pc, "unita", lambda: [(r, r.rstrip("\\")) for r in unita])
    monkeypatch.setattr(dettagli, "dati_dell_unita", lambda radice: {"radice": radice, "tipo": unita[radice][1], "codice_del_tipo": unita[radice][0],
        "pronta": True, "totale": 100 * giga, "libero": 40 * giga, "occupato": 60 * giga, "nome": "", "file_system": "NTFS", "volume": unita[radice][2]})
    righe = finestra._dettagli_di_questo_pc()
    assert any("100" in riga and "40" in riga for riga in righe[:3]), righe
    assert not any("200" in riga for riga in righe), righe


def test_aiuti_dei_percorsi():
    # Le cartelle si confrontano come fa Windows, senza barre scritte a mano.
    assert modulo.sta_sotto(r"E:\Musica\Rock", "e:\\musica\\") and modulo.sta_sotto(r"E:\musica", r"E:\Musica")
    assert modulo.sta_sotto(r"E:\x", "E:\\") and modulo.sta_sotto(r"\\nas\dati\x", "\\\\nas\\dati\\")
    assert not modulo.sta_sotto(r"E:\musica-vecchia", r"E:\musica")
    assert modulo.nome_della_cartella("E:\\musica\\Rock\\") == "Rock" and modulo.nome_della_cartella("E:/musica/Jazz/") == "Jazz"
    # Le radici restano intere, anche quella di una condivisione di rete.
    assert modulo.nome_della_cartella("E:\\") == "E:\\" and modulo.nome_della_cartella("\\\\nas\\dati\\") == "\\\\nas\\dati\\"


def test_valori_lunghi_dei_tag_nel_menu(finestra, monkeypatch):
    # Al piu' 83 caratteri con i puntini, come fa accorcia di GBUtils.
    lunghi = [{"nome": "Titolo", "valore": "a" * 81, "testo": True}, {"nome": "Album", "valore": "b" * 90, "testo": True}]
    monkeypatch.setattr(modulo.tag, "leggi_insieme", lambda _percorsi: (lunghi, []))
    voci = finestra._sottomenu_dei_tag(["x.mp3"])
    assert [etichetta for etichetta, _azione in voci] == ["Titolo: " + "a" * 81, "Album: " + "b" * 80 + "..."]


def test_suona_file_di_una_cartella_sparita(finestra, monkeypatch, suoni_annotati):
    # Una cartella che non si legge piu' vale come vuota, come in _temporanea.
    def sparita(_cartella):
        raise FileNotFoundError(2, "Impossibile trovare il percorso")

    monkeypatch.setattr(modulo.questo_pc, "contenuto", sparita)
    finestra._suona_file(os.path.join(r"C:\sparita", "a.mp3"), r"C:\sparita")
    assert _ultima(finestra) == "a.mp3 non c'è più." and suoni_annotati[-1] == "errore"


def test_rinomina_che_non_riesce_fa_ripartire_il_brano(finestra, monkeypatch, tmp_path):
    suonati = _finto_motore(finestra, monkeypatch)
    monkeypatch.setattr(finestra.motore, "lascia_il_file", lambda _percorso: None)
    vecchio, nuovo = str(tmp_path / "a.mp3"), str(tmp_path / "b.mp3")
    errori = [PermissionError(32, "Il file è in uso"), FileExistsError(17, "Il file esiste")]
    tentativi = []

    def rename(_vecchio, _nuovo):
        tentativi.append(1)
        raise errori[min(len(tentativi), len(errori)) - 1]

    monkeypatch.setattr(modulo.os, "rename", rename)
    # Il brano suonava: un errore che non e' di permesso lo fa ripartire comunque.
    finestra.motore._in_corso = vecchio
    with pytest.raises(FileExistsError):
        finestra._rinomina_sul_disco(vecchio, nuovo)
    assert suonati == [("a.mp3", None)] and len(tentativi) == 2
    # Il file non suonava: il permesso manca davvero, e non si aspetta.
    finestra.motore._in_corso = None
    errori[:] = [PermissionError(5, "Accesso negato")]
    tentativi.clear()
    inizio = time.monotonic()
    with pytest.raises(PermissionError):
        finestra._rinomina_sul_disco(vecchio, nuovo)
    assert time.monotonic() - inizio < modulo.SECONDI_PER_LASCIARE_IL_FILE / 2 and len(tentativi) == 2


def _motore_del_segnalibro(finestra, monkeypatch, posizione=75.0, durata=600.0):
    """Il motore finto per il segnalibro: annota anche il punto di partenza,
    e dice il punto e la durata che gli si danno."""
    suonati = []

    def suona(percorso, sottobrano=None, inizio=None, sfuma_lo_stesso=False, **_altro):
        suonati.append((os.path.basename(percorso), sottobrano, inizio))
        finestra.motore._in_corso = percorso
        finestra.motore.sottobrano = sottobrano

    monkeypatch.setattr(finestra.motore, "suona", suona)
    punto = [posizione]
    monkeypatch.setattr(type(finestra.motore), "posizione", property(lambda _self: punto[0]))
    monkeypatch.setattr(type(finestra.motore), "durata", property(lambda _self: durata))
    return suonati, punto


def test_il_segnalibro_si_mette_si_dice_e_si_toglie(finestra, monkeypatch, tmp_path, suoni_annotati):
    # Issue 37 (2.2.0): uno per tutto MeTeOra, nelle impostazioni, che restano.
    from impostazioni import Impostazioni

    _motore_del_segnalibro(finestra, monkeypatch)
    assert _premi(finestra, "h") == "Nessun segnalibro: Ctrl e Maiuscolo con H lo mettono sul brano che suona."
    _tasto(finestra, "h", ctrl=True, maiuscolo=True)
    assert _ultima(finestra) == "Niente da segnare: il segnalibro si mette sul brano che suona." and suoni_annotati[-1] == "non_disponibile"
    libro = [str(tmp_path / f"capitolo {n}.mp3") for n in (1, 2, 3)]
    finestra._aggiungi(None, libro)
    pl = finestra.archivio.playlist[0]
    finestra._suona(pl, pl.brani[1])
    _tasto(finestra, "h", ctrl=True, maiuscolo=True)
    assert suoni_annotati[-1] == "segnalibro_messo"
    assert _ultima(finestra) == f"Segnalibro su capitolo 2.mp3, a 1:15 di 10:00, nella playlist {pl.nome}. Maiuscolo con H ci torna."
    assert finestra.impostazioni["segnalibro"] == {"percorso": libro[1], "posizione": 75.0, "durata": 600.0, "sottobrano": None,
        "lista": "playlist", "nome": pl.nome, "indice": 1}
    salvate = Impostazioni(finestra.impostazioni.percorso)
    salvate.carica()
    assert salvate["segnalibro"] == finestra.impostazioni["segnalibro"]
    # Rimesso, si riscrive.
    _tasto(finestra, "h", ctrl=True, maiuscolo=True)
    assert _ultima(finestra).startswith("Segnalibro riscritto su capitolo 2.mp3")
    assert _premi(finestra, "h") == f"Segnalibro su capitolo 2.mp3, a 1:15 di 10:00, nella playlist {pl.nome}. Maiuscolo con H ci torna."
    # Rinominare la playlist se lo porta dietro.
    finestra.impostazioni["segnalibro"]["nome"] = "vecchia"
    _tasto(finestra, "h", ctrl=True)
    assert _ultima(finestra) == "Segnalibro tolto: era su capitolo 2.mp3, a 1:15 di 10:00, nella playlist vecchia."
    assert suoni_annotati[-1] == "segnalibro_tolto" and finestra.impostazioni["segnalibro"] == {}
    _tasto(finestra, "h", ctrl=True)
    assert _ultima(finestra) == "Nessun segnalibro da togliere."
    _tasto(finestra, "h", maiuscolo=True)
    assert _ultima(finestra) == "Nessun segnalibro: Ctrl e Maiuscolo con H lo mettono sul brano che suona."
    salvate.carica()
    assert salvate["segnalibro"] == {}


def test_maiuscolo_h_torna_al_segnalibro(finestra, monkeypatch, tmp_path, suoni_annotati):
    # Issue 37: il fuoco sul brano, con i suoi contenitori aperti, e il brano
    # che suona dal punto segnato, anche dopo altro e dopo la riapertura.
    suonati, punto = _motore_del_segnalibro(finestra, monkeypatch)
    libro = [str(tmp_path / f"capitolo {n}.mp3") for n in (1, 2, 3)]
    for percorso in libro:
        open(percorso, "wb").close()
    finestra._aggiungi(None, libro)
    finestra._aggiungi(None, [os.path.join(r"C:\m", "canzone.mp3")])
    libri, musica = finestra.archivio.playlist
    finestra._suona(libri, libri.brani[2])
    _tasto(finestra, "h", ctrl=True, maiuscolo=True)
    finestra._suona(musica, musica.brani[0])
    punto[0] = 3.0
    finestra._popola_playlist()
    finestra._seleziona(finestra.nodo_pc)
    _tasto(finestra, "h", maiuscolo=True)
    assert suonati[-1] == ("capitolo 3.mp3", None, 75.0) and finestra.coda.playlist is libri and finestra.coda.corrente is libri.brani[2]
    assert finestra.albero.GetItemText(finestra._voce_corrente()).startswith("capitolo 3.mp3")
    assert "al_segnalibro" in suoni_annotati and _ultima(finestra) == "Dal segnalibro, a 1:15."
    # Il file rinominato porta con se' il segnalibro.
    nuovo = str(tmp_path / "capitolo tre.mp3")
    os.rename(libro[2], nuovo)
    finestra._segui_la_rinomina(libro[2], nuovo, {})
    assert finestra.impostazioni["segnalibro"]["percorso"] == nuovo
    # Un file che non c'e' piu' lo dice.
    os.remove(nuovo)
    _tasto(finestra, "h", maiuscolo=True)
    assert _ultima(finestra) == f"Il file del segnalibro non c'è più: {nuovo}." and suoni_annotati[-1] == "errore"


@pytest.mark.skipif(not os.path.isfile(TURBO_OUTRUN), reason="serve la collezione HVSC")
def test_maiuscolo_h_e_f8_arrivano_al_sottobrano(finestra, monkeypatch, tmp_path):
    # Con un SID chiuso nella plancia, Maiuscolo con H e F8 si fermavano sul
    # file, il genitore del sottobrano segnato o che suona (Gabriele, 2.6.6).
    import shutil

    sid = tmp_path / "Turbo_Outrun.sid"
    shutil.copy(TURBO_OUTRUN, sid)
    suonati, _punto = _motore_del_segnalibro(finestra, monkeypatch)
    finestra._aggiungi(None, [str(sid)])
    pl = finestra.archivio.playlist[0]
    finestra.impostazioni["segnalibro"] = {"percorso": str(sid), "posizione": 75.0, "durata": 180.0, "sottobrano": 3,
                                           "lista": "playlist", "nome": pl.nome, "indice": 0}
    finestra._seleziona(finestra.nodo_pc)
    _tasto(finestra, "h", maiuscolo=True)
    assert suonati[-1] == ("Turbo_Outrun.sid", 3, 75.0)
    assert finestra.albero.GetItemText(finestra._voce_corrente()).startswith("Sottobrano 3 di 12")
    # F8, con i sottobrani chiusi, arriva anche lui al sottobrano che suona.
    voce_file = finestra.albero.GetItemParent(finestra._voce_corrente())
    finestra._seleziona(finestra.nodo_pc)
    finestra.albero.Collapse(voce_file)
    _tasto(finestra, codice=wx.WXK_F8)
    assert finestra.albero.GetItemText(finestra._voce_corrente()).startswith("Sottobrano 3 di 12")


def test_il_segnalibro_dalla_cartella(finestra, monkeypatch, tmp_path):
    # Issue 37: un brano suonato da una cartella torna dalla sua cartella,
    # anche se la plancia non la mostra.
    suonati, _punto = _motore_del_segnalibro(finestra, monkeypatch, posizione=0.0, durata=None)
    for nome in ("a.mp3", "b.mp3"):
        open(tmp_path / nome, "wb").close()
    finestra._suona_file(str(tmp_path / "b.mp3"), str(tmp_path))
    _tasto(finestra, "h", ctrl=True, maiuscolo=True)
    segno = finestra.impostazioni["segnalibro"]
    assert segno["lista"] == "disco" and segno["posizione"] == 0.0 and segno["indice"] == -1
    monkeypatch.setattr(finestra, "_apri_fino_a", lambda cartella: None)
    finestra._temporanee.clear()
    righe = len(finestra._righe)
    _tasto(finestra, "h", maiuscolo=True)
    assert suonati[-1] == ("b.mp3", None, 0.0) and finestra.coda.playlist.cartella == str(tmp_path)
    assert not any(r.endswith("Dal segnalibro, a 0:00.") for r in finestra._righe[righe:])


def test_avanzamento_segue_la_plancia(finestra, monkeypatch):
    suonati = _finto_motore(finestra, monkeypatch)
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("a.mp3", "b.mp3")])
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("c.mp3", "d.mp3")])
    prima, seconda = finestra.archivio.playlist
    # Si vede cio' che sta dentro rami tutti aperti, compreso il ramo Playlist.
    finestra.albero.Expand(finestra.nodo_playlist)
    nodi = list(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodi[0])
    finestra.albero.Expand(nodi[1])
    finestra._suona(prima, prima.brani[0])
    finestra._brano_finito()
    assert suonati[-1] == ("b.mp3", None)
    # Finita la prima playlist aperta, si entra nella seconda, aperta anche lei.
    finestra._brano_finito()
    assert suonati[-1] == ("c.mp3", None)
    assert finestra.coda.playlist is seconda
    finestra._brano_finito()
    finestra._brano_finito()
    assert suonati[-1] == ("d.mp3", None)
    assert _ultima(finestra) == "Fine: davanti non c'è altro da suonare."


def test_avanzamento_con_la_playlist_chiusa_segue_la_lista(finestra, monkeypatch):
    suonati = _finto_motore(finestra, monkeypatch)
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("a.mp3", "b.mp3")])
    finestra._aggiungi(None, [os.path.join(r"C:\m", "c.mp3")])
    prima = finestra.archivio.playlist[0]
    finestra._suona(prima, prima.brani[0])
    finestra._brano_finito()
    assert suonati[-1] == ("b.mp3", None)
    finestra._brano_finito()
    assert _ultima(finestra).startswith("Fine")


def test_avanzamento_con_la_playlist_aperta_si_ferma_dove_non_c_e_altro_di_aperto(finestra, monkeypatch):
    suonati = _finto_motore(finestra, monkeypatch)
    finestra._aggiungi(None, [os.path.join(r"C:\m", "a.mp3")])
    finestra._aggiungi(None, [os.path.join(r"C:\m", "c.mp3")])
    prima = finestra.archivio.playlist[0]
    finestra.albero.Expand(finestra.nodo_playlist)
    finestra.albero.Expand(next(finestra._figli(finestra.nodo_playlist)))
    finestra._suona(prima, prima.brani[0])
    finestra._brano_finito()
    # La seconda playlist e' chiusa: davanti non c'e' niente di aperto.
    assert suonati == [("a.mp3", None)]


@pytest.mark.skipif(not os.path.isfile(TURBO_OUTRUN), reason="serve la collezione HVSC")
def test_avanzamento_nei_sottobrani_aperti(finestra, monkeypatch, tmp_path):
    import shutil

    suonati = _finto_motore(finestra, monkeypatch)
    cartella = tmp_path / "sid"
    cartella.mkdir()
    shutil.copy(TURBO_OUTRUN, cartella)
    (cartella / "zeta.mp3").write_bytes(b"")
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "sid", data={"tipo": "cartella", "percorso": str(cartella), "caricato": False})
    finestra.albero.SetItemHasChildren(nodo, True)
    finestra.albero.Expand(nodo)
    voce_sid = next(finestra._figli(nodo))
    dati = finestra._dati(voce_sid)
    finestra.albero.Expand(voce_sid)
    finestra._suona(dati["playlist"], dati["brano"], sottobrano=11)
    finestra._brano_finito()
    assert suonati[-1] == ("Turbo_Outrun.sid", 12)
    finestra._brano_finito()
    assert suonati[-1] == ("zeta.mp3", None)
    # Con il SID chiuso, dal SID si passa subito al file dopo.
    finestra.albero.Collapse(voce_sid)
    finestra._suona(dati["playlist"], dati["brano"])
    finestra._brano_finito()
    assert suonati[-1] == ("zeta.mp3", None)


def test_maiuscolo_f8_aggancia_e_ctrl_f8_sgancia_la_selezione(finestra, monkeypatch, suoni_annotati):
    _finto_motore(finestra, monkeypatch)
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("a.mp3", "b.mp3")])
    pl = finestra.archivio.playlist[0]
    finestra._seleziona(finestra.nodo_pc)
    _tasto(finestra, codice=wx.WXK_F8, maiuscolo=True)
    assert finestra.impostazioni["insegui"] is True
    assert suoni_annotati[-1] == "insegui_acceso"
    # Maiuscolo aggancia soltanto, Ctrl sgancia (collaudo della 2.0.0).
    _tasto(finestra, codice=wx.WXK_F8, maiuscolo=True)
    assert finestra.impostazioni["insegui"] is True
    assert _ultima(finestra) == "Già così. Inseguimento agganciato: la selezione della plancia segue il brano che suona."
    finestra._suona(pl, pl.brani[1])
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "b.mp3, in riproduzione"
    _tasto(finestra, codice=wx.WXK_F8, ctrl=True)
    assert finestra.impostazioni["insegui"] is False
    finestra._seleziona(finestra.nodo_pc)
    finestra._suona(pl, pl.brani[0])
    assert finestra._voce_corrente() == finestra.nodo_pc
    from impostazioni import Impostazioni

    salvate = Impostazioni(finestra.impostazioni.percorso)
    salvate.carica()
    assert salvate["insegui"] is False


def _nomi(candidati):
    return [os.path.basename(c[1].percorso) for c in candidati]


def test_maiuscolo_n_accende_e_ctrl_n_spegne_la_riproduzione_casuale(finestra, suoni_annotati):
    # Issue 38 (2.0.0): Maiuscolo con N accende, Ctrl con N spegne, N da sola lo dice.
    _tasto(finestra, "n", maiuscolo=True)
    assert finestra.impostazioni["casuale"] is True and _salvate(finestra)["casuale"] is True
    assert suoni_annotati[-1] == "casuale_acceso"
    assert _ultima(finestra) == "Riproduzione casuale accesa: una volta per brano, poi ricomincia."
    assert _premi(finestra, "n", maiuscolo=True) == "Già così. Riproduzione casuale accesa: una volta per brano, poi ricomincia."
    assert _premi(finestra, "n") == "Riproduzione casuale accesa: una volta per brano, poi ricomincia."
    _tasto(finestra, "n", ctrl=True)
    assert finestra.impostazioni["casuale"] is False and _salvate(finestra)["casuale"] is False
    assert suoni_annotati[-1] == "casuale_spento"
    assert _ultima(finestra) == "Riproduzione casuale spenta: a fine brano si va avanti in ordine."


def test_riproduzione_casuale_nella_plancia(finestra, monkeypatch, suoni_annotati):
    suonati = _finto_motore(finestra, monkeypatch)
    rock, _jazz = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"), ("x.mp3", "y.mp3"))
    prima, seconda = finestra.archivio.playlist
    finestra.impostazioni["casuale"] = True
    finestra.impostazioni["modello_casuale"] = "totale"
    scelte = []

    def a_caso(candidati):
        scelte.append(_nomi(candidati))
        return candidati[-1]

    finestra._a_caso = a_caso
    finestra._suona(prima, prima.brani[0])
    finestra._brano_finito()
    # Fra tutte le voci suonabili che si vedono, tranne quella che suona.
    assert scelte == [["b.mp3", "c.mp3", "x.mp3", "y.mp3"]]
    assert suonati[-1] == ("y.mp3", None) and finestra.coda.playlist is seconda
    assert suoni_annotati[-1] == "brano_seguente_da_solo"
    # Una playlist chiusa esce dal campo.
    finestra.albero.Collapse(rock)
    finestra._brano_finito()
    assert scelte[-1] == ["x.mp3"] and suonati[-1] == ("x.mp3", None)
    # Dalla 1.74.0 anche B sceglie a caso, nello stesso campo, con il suo suono.
    _tasto(finestra, "b")
    assert scelte[-1] == ["y.mp3"] and suonati[-1] == ("y.mp3", None) and suoni_annotati[-1] == "successivo"


def test_riproduzione_casuale_nella_lista_e_nel_loop(finestra, monkeypatch, suoni_annotati):
    suonati = _finto_motore(finestra, monkeypatch)
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("a.mp3", "b.mp3", "c.mp3", "d.mp3")])
    pl = finestra.archivio.playlist[0]
    finestra.impostazioni["casuale"] = True
    finestra.impostazioni["modello_casuale"] = "totale"
    scelte = []

    def a_caso(candidati):
        scelte.append(_nomi(candidati))
        return candidati[0]

    finestra._a_caso = a_caso
    # La playlist e' chiusa: decide la lista.
    finestra._suona(pl, pl.brani[2])
    finestra._brano_finito()
    assert scelte[-1] == ["a.mp3", "b.mp3", "d.mp3"] and suonati[-1] == ("a.mp3", None)
    # Nel loop si sceglie fra A e B, e tornare indietro non e' il ritorno al
    # punto A.
    finestra.coda.loop_playlist, finestra.coda.punto_a, finestra.coda.punto_b = pl, pl.brani[1], pl.brani[2]
    finestra._suona(pl, pl.brani[2])
    finestra._brano_finito()
    assert scelte[-1] == ["b.mp3"] and suonati[-1] == ("b.mp3", None)
    assert suoni_annotati[-1] == "brano_seguente_da_solo"
    # Il loop su un brano solo lo ripete, come in ordine.
    finestra.coda.punto_a = finestra.coda.punto_b = pl.brani[3]
    finestra._suona(pl, pl.brani[3])
    finestra._brano_finito()
    assert len(scelte) == 2 and suonati[-1] == ("d.mp3", None)
    assert suoni_annotati[-1] == "ritorno_al_punto_a"
    # Senza altri brani nella lista, la riproduzione finisce.
    finestra.coda.togli_loop()
    for brano in pl.brani[:3]:
        brano.saltato = True
    finestra._brano_finito()
    assert _ultima(finestra).startswith("Fine")


def test_con_il_casuale_b_sceglie_a_caso_e_z_torna_indietro(finestra, monkeypatch, suoni_annotati):
    # 1.74.0, Gabriele: con la riproduzione casuale accesa B sceglie a caso,
    # con il mazzo, e Z torna ai brani suonati prima; dopo Z, B e
    # l'avanzamento automatico ripercorrono la storia prima di scegliere.
    pl, suonati, scelte = _mazzo_di_quattro(finestra, monkeypatch, "a_giro")
    finestra._suona(pl, pl.brani[0])
    _tasto(finestra, "b")
    _tasto(finestra, "b")
    assert scelte == [["b.mp3", "c.mp3", "d.mp3"], ["c.mp3", "d.mp3"]]
    assert [s[0] for s in suonati] == ["a.mp3", "b.mp3", "c.mp3"]
    _tasto(finestra, "z")
    assert suonati[-1] == ("b.mp3", None) and suoni_annotati[-1] == "precedente"
    _tasto(finestra, "z")
    assert suonati[-1] == ("a.mp3", None)
    _tasto(finestra, "z")
    assert _ultima(finestra) == "È il primo brano suonato a caso." and suoni_annotati[-1] == "nessun_altro_brano" and len(suonati) == 5
    # Avanti nella storia, senza nuove scelte: con B e a fine brano.
    _tasto(finestra, "b")
    assert suonati[-1] == ("b.mp3", None)
    finestra._brano_finito()
    assert suonati[-1] == ("c.mp3", None) and len(scelte) == 2
    # In fondo alla storia B torna a scegliere, dal mazzo: resta d.
    _tasto(finestra, "b")
    assert scelte[-1] == ["d.mp3"] and suonati[-1] == ("d.mp3", None)
    # Tornati indietro, un brano scelto da chi ascolta fa dimenticare il resto della storia.
    _tasto(finestra, "z")
    _tasto(finestra, "z")
    assert suonati[-1] == ("b.mp3", None)
    finestra._suona(pl, pl.brani[3])
    _tasto(finestra, "z")
    assert suonati[-1] == ("b.mp3", None)
    _tasto(finestra, "b")
    assert suonati[-1] == ("d.mp3", None)
    # Riaccendere il casuale fa ricominciare la storia da cio' che suona.
    finestra.motore._in_corso = pl.brani[3].percorso
    _tasto(finestra, "n", ctrl=True)
    _tasto(finestra, "n", maiuscolo=True)
    _tasto(finestra, "z")
    assert _ultima(finestra) == "È il primo brano suonato a caso."
    # A casuale spento Z e B vanno in ordine.
    _tasto(finestra, "n", ctrl=True)
    _tasto(finestra, "z")
    assert suonati[-1] == ("c.mp3", None)


def test_con_il_casuale_b_dice_la_fine_del_mazzo(finestra, monkeypatch, suoni_annotati):
    pl, suonati, _scelte = _mazzo_di_quattro(finestra, monkeypatch, "una_volta")
    finestra._suona(pl, pl.brani[0])
    for _ in range(3):
        _tasto(finestra, "b")
    assert [s[0] for s in suonati] == ["a.mp3", "b.mp3", "c.mp3", "d.mp3"]
    _tasto(finestra, "b")
    assert _ultima(finestra) == "Ogni brano del mazzo ha suonato una volta: B ricomincia un giro nuovo." and len(suonati) == 4
    _tasto(finestra, "b")
    assert len(suonati) == 5 and suonati[-1][0] != "d.mp3"


def _mazzo_di_quattro(finestra, monkeypatch, modello):
    """Una playlist chiusa di quattro brani, la riproduzione casuale accesa
    con il modello dato, e la scelta che prende sempre il primo candidato."""
    suonati = _finto_motore(finestra, monkeypatch)
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("a.mp3", "b.mp3", "c.mp3", "d.mp3")])
    finestra.impostazioni["casuale"] = True
    finestra.impostazioni["modello_casuale"] = modello
    scelte = []

    def a_caso(candidati):
        scelte.append(_nomi(candidati))
        return candidati[0]

    finestra._a_caso = a_caso
    return finestra.archivio.playlist[0], suonati, scelte


def test_riproduzione_casuale_una_volta_per_brano_poi_si_ferma(finestra, monkeypatch, suoni_annotati):
    pl, suonati, scelte = _mazzo_di_quattro(finestra, monkeypatch, "una_volta")
    finestra._suona(pl, pl.brani[0])
    for _ in range(3):
        finestra._brano_finito()
    # Ogni brano esce dal mazzo appena suona.
    assert scelte == [["b.mp3", "c.mp3", "d.mp3"], ["c.mp3", "d.mp3"], ["d.mp3"]]
    assert [s[0] for s in suonati] == ["a.mp3", "b.mp3", "c.mp3", "d.mp3"]
    # L'ultimo brano e' finito davvero: il motore non ha piu' niente.
    finestra.motore._in_corso = None
    finestra._brano_finito()
    assert _ultima(finestra) == "Fine: ogni brano del mazzo ha suonato una volta." and suoni_annotati[-1] == "fine_playlist"
    assert len(suonati) == 4
    # Il mazzo si e' rifatto: il brano scelto da chi ascolta esce, gli altri ci sono tutti.
    finestra._suona(pl, pl.brani[2])
    finestra._brano_finito()
    assert scelte[-1] == ["a.mp3", "b.mp3", "d.mp3"] and suonati[-1] == ("a.mp3", None)


def test_riproduzione_casuale_una_volta_per_brano_poi_ricomincia(finestra, monkeypatch, suoni_annotati):
    pl, suonati, scelte = _mazzo_di_quattro(finestra, monkeypatch, "a_giro")
    finestra._suona(pl, pl.brani[3])
    for _ in range(4):
        finestra._brano_finito()
    # Finito il mazzo si rimescola, e l'ultimo brano non torna subito.
    assert scelte == [["a.mp3", "b.mp3", "c.mp3"], ["b.mp3", "c.mp3"], ["c.mp3"], ["a.mp3", "b.mp3", "d.mp3"]]
    assert [s[0] for s in suonati] == ["d.mp3", "a.mp3", "b.mp3", "c.mp3", "a.mp3"]
    # Riaccendere la riproduzione casuale rifa' il mazzo: esce solo cio' che suona.
    _tasto(finestra, "n", maiuscolo=True)
    _tasto(finestra, "n", maiuscolo=True)
    finestra.motore._in_corso = pl.brani[0].percorso
    finestra._ricomincia_il_mazzo()
    finestra._brano_finito()
    assert scelte[-1] == ["b.mp3", "c.mp3", "d.mp3"]


def test_impostazioni_modello_della_riproduzione_casuale(finestra, monkeypatch, suoni_annotati):
    scelta = _SceltaFinta(0)
    monkeypatch.setattr(modulo, "FinestraScelta", scelta)
    lista = _ListaFinta()
    finestra._cambia_impostazione("modello_casuale", lista)
    titolo, righe, partenza = scelta.aperture[0]
    assert titolo == "Modello della riproduzione casuale" and partenza == 2
    assert righe == [
        "Casualità totale: ogni volta un brano qualsiasi, mai lo stesso due volte di fila",
        "Una volta per brano, poi si ferma: ogni brano suona una volta, poi la riproduzione finisce",
        "Una volta per brano, poi ricomincia: ogni brano suona una volta, poi si rimescola e si ricomincia",
    ]
    assert finestra.impostazioni["modello_casuale"] == "totale" and _salvate(finestra)["modello_casuale"] == "totale"
    assert lista.righe["modello_casuale"] == "Modello della riproduzione casuale: casualità totale"
    assert _ultima(finestra) == "La riproduzione casuale ora va con il modello casualità totale." and suoni_annotati[-1] == "impostazione_cambiata"
    _tasto(finestra, "n", maiuscolo=True)
    assert _ultima(finestra) == "Riproduzione casuale accesa: casualità totale."
    monkeypatch.setattr(modulo, "FinestraScelta", _SceltaFinta(None))
    finestra._cambia_impostazione("modello_casuale", lista)
    assert _ultima(finestra) == "Modello della riproduzione casuale non cambiato." and finestra.impostazioni["modello_casuale"] == "totale"


def test_apri_ramo_con_una_fila_che_si_vuota_dal_davanti(finestra, tmp_path):
    # Rilievo R74: la fila dei rami da aprire e' una deque, e apre tutto.
    import inspect

    assert ".pop(0)" not in inspect.getsource(finestra._apri_ramo)
    finestra._aggiungi(None, [str(tmp_path / "a.mp3"), str(tmp_path / "b.mp3")])
    aperti, fermato = finestra._apri_ramo(finestra.nodo_playlist)
    assert aperti >= 2 and not fermato and finestra.albero.IsExpanded(next(finestra._figli(finestra.nodo_playlist)))


def test_il_titolo_per_lo_speaker(finestra):
    # Rilievo R90: il motore chiede alla finestra il titolo del brano in corso.
    brano = Brano("https://www.youtube.com/watch?v=abc", titolo="Caruso")
    finestra.coda.imposta(finestra.archivio.playlist[0] if finestra.archivio.playlist else None, brano)
    assert finestra.motore.titolo_per_lo_speaker == finestra._titolo_per_lo_speaker
    assert finestra._titolo_per_lo_speaker("https://www.youtube.com/watch?v=abc") == "Caruso"
    assert finestra._titolo_per_lo_speaker("https://altro") is None


def test_una_radio_con_l_uuid_vuoto_torna_in_cima_alle_recenti(finestra):
    # Rilievo R73: una radio senza uuid gia' fra le Recenti si riconosce, e la
    # console dice che torna in cima, non che entra.
    finestra.archivio.metti_la_radio(Brano("http://x/a", titolo="Radio A", radio={"uuid": ""}))
    finestra._radio_tenuta(None, Brano("http://x/a", titolo="Radio A", radio={"uuid": ""}))
    assert _ultima(finestra) == "Radio A: un minuto di ascolto di fila, torna in cima alle Recenti."


def test_le_scelte_da_una_lista_in_un_posto_solo(finestra, monkeypatch, suoni_annotati):
    # Rilievo R72: impressi e modello casuale passano da _scegli_da_una_lista,
    # con il loro titolo e la loro frase dell'annullamento.
    import inspect

    for metodo in (finestra._scegli_come_leggere_gli_impressi, finestra._scegli_il_modello_casuale):
        assert "FinestraScelta" not in inspect.getsource(metodo)
    scelta = _SceltaFinta(1)
    monkeypatch.setattr(modulo, "FinestraScelta", scelta)
    finestra._scegli_come_leggere_gli_impressi(None)
    assert scelta.aperture[0][0] == "Sottotitoli impressi" and finestra.impostazioni["impressi"] == list(modulo.MODI_DEGLI_IMPRESSI)[1]
    assert _ultima(finestra).startswith("I sottotitoli impressi ora sono ")
    monkeypatch.setattr(modulo, "FinestraScelta", _SceltaFinta(None))
    finestra._scegli_come_leggere_gli_impressi(None)
    assert _ultima(finestra) == "Sottotitoli impressi non cambiati."


def test_ricerca_globale(finestra, monkeypatch, suoni_annotati, tmp_path):
    from filtro import Filtro

    monkeypatch.setattr(modulo, "PAGINA_DEI_RISULTATI", 2)
    cartella = tmp_path / "Musica"
    (cartella / "Dentro").mkdir(parents=True)
    for nome in ("rock uno.mp3", "jazz.mp3", "rock due.mp3", "Dentro/rock tre.flac", "Dentro/rock quattro.mp3", "Dentro/rock cinque.mp3"):
        (cartella / nome).write_bytes(b"")
    finestra._aggiungi(None, [str(cartella / "rock uno.mp3"), os.path.join(r"C:\m", "rock in playlist.mp3")])
    finestra._avvia_ricerca("rock", Filtro("rock"), unita=[str(cartella)])
    finestra._ricerca.aspetta()
    finestra._risultati_arrivati()
    radice = finestra.albero.GetRootItem()
    assert _etichette(finestra, radice)[:2] == ["Preferiti, brani: 0, totali: 0", "Risultati di rock: 6 trovati"]
    assert _ultima(finestra) == "Ricerca di rock finita: 6 risultati."
    # I risultati stanno dove stavano: sotto la loro playlist, o lungo il percorso della cartella.
    finestra.albero.Expand(finestra.nodo_risultati)
    rami = _etichette(finestra, finestra.nodo_risultati)
    assert rami[0] == "Playlist Playlist, 2 risultati"
    assert rami[1].endswith(", 4 risultati") and len(rami) == 2
    playlist = next(finestra._figli(finestra.nodo_risultati))
    finestra.albero.Expand(playlist)
    assert _etichette(finestra, playlist) == ["rock uno.mp3", "rock in playlist.mp3"]
    # Fino a Dentro con i rami veri: tre risultati, due alla volta.
    def risultato(nome):
        return next(b for b in finestra.risultati.brani if b.nome_del_file == nome)

    cinque = risultato("rock cinque.mp3")
    gruppo = finestra._albero_dei_risultati.gruppo_del_brano[id(cinque)]
    assert [g.nome for g in finestra._albero_dei_risultati.catena(gruppo)][-2:] == ["Musica", "Dentro"]
    dentro = finestra.albero.GetItemParent(finestra._apri_fino_al_risultato(cinque))
    assert finestra.albero.GetItemText(dentro) == "Dentro, 3 risultati"
    assert _etichette(finestra, dentro) == ["rock cinque.mp3", "rock quattro.mp3", "Mostra l'ultimo risultato"]
    musica = finestra.albero.GetItemParent(dentro)
    assert _etichette(finestra, musica) == ["Dentro, 3 risultati", "rock due.mp3"]
    altri = list(finestra._figli(dentro))[-1]
    finestra._seleziona(altri)
    # Un aggiornamento della ricerca non ricrea la voce, e il fuoco resta su
    # di lei (tappa 9).
    finestra._riempi_gruppo(dentro)
    assert list(finestra._figli(dentro))[-1] == altri and finestra._voce_corrente() == altri
    finestra._altri_risultati()
    assert _etichette(finestra, dentro) == ["rock cinque.mp3", "rock quattro.mp3", "rock tre.flac"]
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "rock tre.flac"
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("rock di dentro"))
    finestra._salva_risultati(finestra._dati(dentro)["gruppo"])
    assert finestra.archivio.playlist[-1].nome == "rock di dentro"
    assert len(finestra.archivio.playlist[-1].brani) == 3
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("tutti i rock"))
    finestra._salva_risultati()
    assert len(finestra.archivio.playlist[-1].brani) == 6
    # Una nuova ricerca sostituisce i Risultati.
    finestra._avvia_ricerca("jazz", Filtro("jazz"), unita=[str(cartella)])
    finestra._ricerca.aspetta()
    finestra._risultati_arrivati()
    assert finestra.albero.GetItemText(finestra.nodo_risultati) == "Risultati di jazz: 1 trovato"


def test_la_ricerca_ovunque_cerca_anche_in_rete(finestra, monkeypatch, suoni_annotati, tmp_path):
    # 1.73.0: Ctrl con la barra rovesciata passa alla ricerca le radici di
    # rete aggiunte a mano, per ultime; una ricerca in un ramo no. Alla fine la console dice
    # quali non hanno risposto, con il nome di Questa rete.
    from filtro import Filtro

    class RicercaFinta:
        def __init__(self, filtro, brani, schedario, avvisa=None, unita=None, rete=(), lettere_di_rete=False):
            self.rete, self.unita, self.lettere_di_rete = list(rete), unita, lettere_di_rete
            self.finita, self.fermata, self.senza_risposta, self.cartelle_mute = False, False, [], []

        def avvia(self):
            pass

        def ferma(self):
            self.fermata = True

        def quanti(self):
            return 0

        def pezzo(self, _inizio, _fine):
            return []

    monkeypatch.setattr(modulo, "Ricerca", RicercaFinta)
    monkeypatch.setattr(modulo.questa_rete, "percorsi_salvati", lambda: [("La box", "\\\\box\\dati")])
    finestra.impostazioni["percorsi_di_rete"] = ["\\\\nas\\musica"]
    finestra._avvia_ricerca("rock", Filtro("rock"))
    # Le condivisioni intere salvate in Windows no: solo i percorsi aggiunti a mano.
    assert finestra._ricerca.unita is None and finestra._ricerca.rete == ["\\\\nas\\musica"] and finestra._ricerca.lettere_di_rete
    assert _ultima(finestra) == "Cerco rock nelle playlist, nei dischi e in rete. I Risultati si riempiono mentre cerco."
    # Allo schedario non vanno i file delle radici mute, che lo terrebbero fermo.
    chiesti = []
    monkeypatch.setattr(finestra.schedario, "chiedi", chiesti.extend)
    finestra.risultati.brani[:] = [Brano(os.path.join(str(tmp_path), "rock.mp3")), Brano("\\\\nas\\musica\\rock.mp3")]
    finestra._ricerca.finita, finestra._ricerca.senza_risposta = True, ["\\\\box\\dati", "\\\\nas\\musica"]
    finestra._ricerca.cartelle_mute = ["\\\\box\\dati\\uno", "\\\\box\\dati\\due"]
    finestra._risultati_arrivati()
    assert _ultima(finestra) == ("Ricerca di rock finita: 2 risultati. In rete non hanno risposto: La box, \\\\nas\\musica. "
        "In rete 2 cartelle non hanno risposto, e la ricerca è andata avanti senza.")
    assert chiesti == [os.path.join(str(tmp_path), "rock.mp3")]
    finestra._avvia_ricerca("rock", Filtro("rock"), unita=[str(tmp_path)], dove="in Musica")
    assert finestra._ricerca.rete == [] and not finestra._ricerca.lettere_di_rete


def test_w_va_a_un_tempo_anche_dalla_fine(finestra, monkeypatch, suoni_annotati):
    salti = []
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda _self: r"C:\m\a.mp3"))
    monkeypatch.setattr(type(finestra.motore), "durata", property(lambda _self: 252.0))
    monkeypatch.setattr(finestra.motore, "vai_a", salti.append)
    for scritto, atteso, frase in (("4:00", 240.0, "Vado a 4:00 di 4:12."), ("-12", 240.0, "Vado a 4:00 di 4:12."), ("-1:30", 162.0, "Vado a 2:42 di 4:12.")):
        monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto(scritto))
        assert _premi(finestra, "w") == frase
        assert salti[-1] == atteso and suoni_annotati[-1] == "vai_a_tempo"
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("-5:00"))
    assert _premi(finestra, "w") == "-5:00 non è un tempo dentro il brano." and len(salti) == 3


def test_w_non_salta_se_intanto_e_partito_un_altro_brano(finestra, monkeypatch, suoni_annotati):
    # Rilievo R63: mentre il campo e' aperto il brano finisce e parte il
    # seguente; il tempo era per quello di prima, e non si salta.
    salti = []
    brano = [r"C:\m\a.mp3"]
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda _self: brano[0]))
    monkeypatch.setattr(type(finestra.motore), "durata", property(lambda _self: 252.0))
    monkeypatch.setattr(finestra.motore, "vai_a", salti.append)

    class Lento(_DialogoFinto):
        def ShowModal(self):
            brano[0] = r"C:\m\b.mp3"
            return super().ShowModal()

    monkeypatch.setattr(modulo, "DialogoTesto", Lento("4:00"))
    assert _premi(finestra, "w") == "Mentre il campo era aperto è partito un altro brano: non salto."
    assert salti == [] and suoni_annotati[-1] == "errore"


class _DialogoFinto:
    """Un DialogoTesto, o un campo del filtro, che risponde da solo. Con piu'
    risposte le da' una per volta, ripetendo l'ultima."""

    def __init__(self, *risposte):
        self.risposte = list(risposte)
        self.risposta = self.risposte[0]

    @property
    def testo(self):
        return self.risposta

    def __call__(self, *_a, **_k):
        self.risposta = self.risposte.pop(0) if len(self.risposte) > 1 else self.risposte[0]
        return self

    def __enter__(self):
        return self

    def __exit__(self, *_a):
        return False

    def ShowModal(self):
        return wx.ID_OK

    def GetValue(self):
        return self.risposta


class _DialogoAnnullato(_DialogoFinto):
    """Un campo, o un dialogo, chiuso con Esc."""

    def __init__(self):
        super().__init__("")

    def ShowModal(self):
        return wx.ID_CANCEL


def test_esc_nei_campi_lo_dice_con_il_suo_suono(finestra, monkeypatch, suoni_annotati):
    # Tappa 9: un campo chiuso con Esc non esce muto.
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoAnnullato())
    monkeypatch.setattr(modulo, "FinestraFiltro", _DialogoAnnullato())
    monkeypatch.setattr(modulo, "DialogoDiFile", _FileFinto(None))
    finestra._comando_nuova_playlist()
    pl = finestra.archivio.playlist[0]
    for comando, frase in (
            (lambda: _tasto(finestra, "e", ctrl=True), "Il salto indietro resta di 10 secondi."),
            (lambda: finestra._rinomina(pl), "Nome della playlist non cambiato."),
            (finestra._comando_apri_file, "Nessun file aperto."),
            (finestra._comando_aggiungi_percorso_di_rete, "Nessun percorso aggiunto."),
            (finestra._comando_cerca_in_console, "Ricerca nella console annullata."),
            (lambda: finestra._modifica_filtro(pl), "Filtro non cambiato.")):
        comando()
        assert _ultima(finestra) == frase and suoni_annotati[-2:] == ["domanda", "annullamento"]
    # Invio nella console senza una ricerca lo dice.
    evento = wx.KeyEvent(wx.wxEVT_KEY_DOWN)
    evento.SetKeyCode(wx.WXK_RETURN)
    finestra._tasto_nella_console(evento)
    assert _ultima(finestra) == "Nella console non c'è una ricerca: la barra rovesciata ne apre una." and suoni_annotati[-1] == "non_disponibile"


def test_le_conferme_hanno_si_e_no_e_si_chiudono_con_esc(finestra, monkeypatch, suoni_annotati):
    aperte = []

    class Conferma(_DialogoFinto):
        def __init__(self, genitore, domanda, titolo):
            aperte.append((genitore, domanda, titolo))
            super().__init__("")

        def ShowModal(self):
            return wx.ID_NO

    monkeypatch.setattr(modulo, "DialogoConferma", Conferma)
    assert finestra._conferma("Eliminare?", "Elimina playlist") is False
    assert aperte == [(finestra, "Eliminare?", "Elimina playlist")] and suoni_annotati[-1] == "domanda"
    # Un No a Elimina playlist ha il suono dell'annullamento.
    finestra._comando_nuova_playlist()
    finestra._elimina_playlist(finestra.archivio.playlist[0])
    assert _ultima(finestra) == "Eliminazione annullata." and suoni_annotati[-1] == "annullamento" and finestra.archivio.playlist


def test_una_voce_senza_menu_lo_dice(finestra, suoni_annotati):
    comando = next(v for v in finestra._figli(finestra.nodo_playlist) if finestra._dati(v).get("tipo") == "comando")
    finestra._menu(comando)
    assert _ultima(finestra) == "Nuova playlist non ha un menu: Invio lo esegue." and suoni_annotati[-1] == "non_disponibile"


def test_un_suono_aspetta_la_fine_di_quello_prima(finestra, monkeypatch, suoni_annotati):
    # Due suoni nello stesso istante si fondono: la domanda dopo un errore
    # aspetta che l'errore finisca (tappa 9).
    rimandati = []
    attesa = [0.2]
    monkeypatch.setattr(modulo.suoni, "attesa", lambda: attesa[0])
    monkeypatch.setattr(modulo.wx, "CallLater", lambda millesimi, funzione, *argomenti: rimandati.append((millesimi, funzione, argomenti)))
    finestra._domanda()
    assert "domanda" not in suoni_annotati and rimandati[0][0] == 230
    # Allo scadere si guarda di nuovo, e senza altri suoni parte.
    attesa[0] = 0.0
    _millesimi, funzione, argomenti = rimandati.pop()
    funzione(*argomenti)
    assert suoni_annotati[-1] == "domanda"
    # Se intanto il campo ha avuto un esito, per esempio Esc, la domanda
    # rimandata non suona piu'.
    attesa[0] = 0.2
    finestra._domanda()
    attesa[0] = 0.0
    finestra._annullato("Filtro non cambiato.")
    _millesimi, funzione, argomenti = rimandati.pop()
    funzione(*argomenti)
    assert suoni_annotati[-2:] == ["domanda", "annullamento"]


def test_v_ferma_il_brano_che_parte_dopo_un_errore(finestra, monkeypatch, suoni_annotati):
    suonati = _finto_motore(finestra, monkeypatch)
    rimandati = []
    monkeypatch.setattr(modulo.suoni, "attesa", lambda: 0.3)
    monkeypatch.setattr(modulo.wx, "CallLater", lambda millesimi, funzione, *argomenti: rimandati.append((funzione, argomenti)))
    _playlist_di_prova(finestra, ("a.mp3", "b.mp3"))
    pl = finestra.archivio.playlist[0]
    finestra.coda.imposta(pl, pl.brani[0])
    finestra._brano_in_errore(pl.brani[0].percorso)
    assert suoni_annotati[-1] == "errore" and not suonati
    # V prima della fine del suono dell'errore: il brano seguente non parte.
    finestra._comando_stop()
    assert _ultima(finestra) == "Stop: il brano seguente non parte." and suoni_annotati[-1] == "stop"
    funzione, argomenti = rimandati.pop(0)
    funzione(*argomenti)
    assert not suonati


def test_all_uscita_quello_che_non_si_salva_lo_dice_una_finestra(finestra, monkeypatch, suoni_annotati):
    messaggi = []
    monkeypatch.setattr(modulo.wx, "MessageBox", lambda testo, titolo, stile, genitore: messaggi.append((testo, titolo)))

    def guasto():
        raise OSError(28, "Spazio esaurito")

    monkeypatch.setattr(finestra.impostazioni, "salva", guasto)
    _tasto(finestra, codice=wx.WXK_ESCAPE)
    assert finestra._chiusa
    assert messaggi == [("MeTeOra non è riuscito a salvare le impostazioni: Spazio esaurito.", "MeTeOra, uscita")]
    assert suoni_annotati[-2:] == ["errore", "uscita"]


def _wav_di_prova(percorso, secondi=4):
    """Un WAV di silenzio, stereo a 48 kHz."""
    import wave

    with wave.open(str(percorso), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(48000)
        f.writeframes(bytes(4 * 48000 * secondi))
    return str(percorso)


def test_rinomina_file(finestra, monkeypatch, suoni_annotati, tmp_path):
    import json

    cartella = tmp_path / "Musica"
    cartella.mkdir()
    canzone = _wav_di_prova(cartella / "canzone.wav", 1)
    (cartella / "canzone.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nCiao\n", encoding="utf-8")
    (cartella / "canzone.it.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nCiao\n", encoding="utf-8")
    (cartella / "canzone.flac").write_bytes(b"")
    finestra._aggiungi(None, [canzone])
    pl = finestra.archivio.playlist[0]
    brano = pl.brani[0]
    k = finestra._chiave_dei_marker(canzone, leggi=True)
    finestra.marcatori.aggiungi(k, 0.5, canzone, finestra._durata_dei_marker(canzone)[0])
    # Esc, e lo stesso nome, non cambiano niente.
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoAnnullato())
    finestra._rinomina_file(brano)
    assert _ultima(finestra) == "Nome del file non cambiato." and suoni_annotati[-1] == "annullamento"
    # Un carattere che Windows non accetta, o un nome gia' preso, si rifiutano.
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("canzone: bis"))
    finestra._rinomina_file(brano)
    assert _ultima(finestra) == "Nel nome di un file non possono stare: due punti. Il nome resta canzone.wav." and suoni_annotati[-1] == "errore"
    _wav_di_prova(cartella / "occupato.wav", 1)
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("occupato"))
    finestra._rinomina_file(brano)
    assert _ultima(finestra) == f"In {cartella} c'è già occupato.wav: il nome resta canzone.wav."
    # L'estensione scritta per abitudine non si raddoppia; i sottotitoli
    # seguono il file, l'altro audio con lo stesso nome no.
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("Ballata.WAV"))
    finestra._rinomina_file(brano)
    nuovo = str(cartella / "Ballata.wav")
    assert _ultima(finestra) == "canzone.wav ora si chiama Ballata.wav. Con lui anche Ballata.it.srt, Ballata.srt." and suoni_annotati[-1] == "file_rinominato"
    assert sorted(os.listdir(cartella)) == ["Ballata.it.srt", "Ballata.srt", "Ballata.wav", "canzone.flac", "occupato.wav"]
    # La playlist, lo schedario e i marker seguono il nome nuovo.
    with open(finestra.archivio.percorso, encoding="utf-8") as f:
        salvate = f.read()
    assert brano.percorso == nuovo and json.dumps(nuovo)[1:-1] in salvate and json.dumps(canzone)[1:-1] not in salvate
    assert finestra.schedario.scheda(nuovo) is not None and finestra.schedario.scheda(canzone) is None
    assert [m["tempo"] for m in finestra.marcatori.elenco(finestra._chiave_dei_marker(nuovo))] == [0.5]
    # Un file che non c'e' piu' lo dice.
    os.remove(nuovo)
    finestra._rinomina_file(brano)
    assert _ultima(finestra) == f"Non trovo {nuovo} sul disco."


def test_rinomina_un_file_che_suona(finestra, monkeypatch, suoni_annotati, tmp_path):
    # mpv apre i file lasciando che Windows li rinomini: il brano continua,
    # con il nome nuovo. Se invece il file e' tenuto aperto, MeTeOra lo
    # lascia, lo rinomina e lo fa ripartire dal suo punto, in pausa se era
    # in pausa.
    canzone = _wav_di_prova(tmp_path / "canzone.wav", 6)
    finestra._aggiungi(None, [canzone])
    pl = finestra.archivio.playlist[0]
    finestra._suona(pl, pl.brani[0])
    fine = time.monotonic() + 10
    while time.monotonic() < fine and not (finestra.motore.posizione or 0) > 0.3:
        wx.Yield()
        time.sleep(0.02)
    finestra.motore.pausa(True)
    prima = finestra.motore.posizione
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("rinominata"))
    finestra._rinomina_file(pl.brani[0])
    nuovo = str(tmp_path / "rinominata.wav")
    assert os.path.isfile(nuovo) and not os.path.exists(canzone)
    assert _ultima(finestra) == "canzone.wav ora si chiama rinominata.wav."
    assert finestra.motore.in_corso == nuovo and finestra.motore.in_pausa
    fine = time.monotonic() + 10
    while time.monotonic() < fine and finestra.motore.posizione is None:
        wx.Yield()
        time.sleep(0.02)
    assert finestra.motore.posizione == pytest.approx(prima, abs=0.3)
    # Il file tenuto aperto: il primo tentativo fallisce come con Windows.
    vero_rename, tentativi, lasciati = os.rename, [], []
    lascia = finestra.motore.lascia_il_file

    def rename(vecchio, nuovo):
        tentativi.append(vecchio)
        if len(tentativi) == 1:
            raise PermissionError(32, "Il file è in uso da un altro processo")
        vero_rename(vecchio, nuovo)

    monkeypatch.setattr(modulo.os, "rename", rename)
    monkeypatch.setattr(finestra.motore, "lascia_il_file", lambda percorso: lasciati.append(percorso) or lascia(percorso))
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("di nuovo"))
    finestra._rinomina_file(pl.brani[0])
    monkeypatch.setattr(modulo.os, "rename", vero_rename)
    ancora = str(tmp_path / "di nuovo.wav")
    assert lasciati == [nuovo] and os.path.isfile(ancora) and _ultima(finestra) == "rinominata.wav ora si chiama di nuovo.wav."
    assert finestra.motore.in_corso == ancora and finestra.motore.in_pausa
    fine = time.monotonic() + 10
    while time.monotonic() < fine and finestra.motore.posizione is None:
        wx.Yield()
        time.sleep(0.02)
    assert finestra.motore.posizione == pytest.approx(prima, abs=0.3)
    finestra.motore.stop()


def test_i_tag_con_f11_e_il_sottomenu(finestra, monkeypatch, suoni_annotati, tmp_path):
    import tag

    canzone = _wav_di_prova(tmp_path / "canzone.wav", 1)
    altra = _wav_di_prova(tmp_path / "altra.wav", 1)
    finestra._aggiungi(None, [canzone, altra])
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo)
    prima, seconda = list(finestra._figli(nodo))
    finestra._seleziona(prima)
    # F11 scrive i tag nella console.
    _tasto(finestra, codice=wx.WXK_F11)
    righe = [_senza_ora(r) for r in finestra._righe]
    assert "Tag di canzone.wav." in righe and "Titolo: vuoto." in righe and suoni_annotati[-1] == "tag_letti"
    # Il menu del brano ha Leggi i tag e Modifica i tag, che legge i tag
    # solo alla scelta e apre il loro menu, una voce per tag (rilievo R53).
    menu_dei_tag, letture = [], []
    monkeypatch.setattr(finestra, "_apri_il_menu", lambda voci_del_menu, _voce: menu_dei_tag.append(voci_del_menu))
    leggi_insieme = modulo.tag.leggi_insieme
    monkeypatch.setattr(modulo.tag, "leggi_insieme", lambda percorsi: letture.append(percorsi) or leggi_insieme(percorsi))
    voci = dict(finestra._voci_del_menu(finestra._dati(prima)))
    assert "Leggi i tag" in voci and "Tag" not in voci and not letture
    voci["Modifica i tag"]()
    voci = {"Tag": menu_dei_tag[-1]}
    assert letture and voci["Tag"][0][0] == "Titolo: vuoto"
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("Ballata & co"))
    voci["Tag"][0][1]()
    assert _ultima(finestra) == "Titolo di canzone.wav: Ballata & co." and suoni_annotati[-2:] == ["domanda", "tag_cambiato"]
    assert finestra.schedario.scheda(canzone)["tag"]["titolo"] == "Ballata & co"
    dict(finestra._voci_del_menu(finestra._dati(prima)))["Modifica i tag"]()
    voci = {"Tag": menu_dei_tag[-1]}
    assert voci["Tag"][0][0] == "Titolo: Ballata & co"
    menu = wx.Menu()
    finestra._riempi_menu(menu, voci["Tag"][:1])
    assert menu.GetMenuItems()[0].GetItemLabelText() == "Titolo: Ballata & co"
    menu.Destroy()
    # Un anno scritto male non si scrive; lo stesso valore e Esc non cambiano niente.
    anno = next(azione for etichetta, azione in voci["Tag"] if etichetta.startswith("Anno"))
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("99"))
    anno()
    assert _ultima(finestra).startswith("99 non è un anno") and _ultima(finestra).endswith("Il tag Anno resta com'era.") and suoni_annotati[-1] == "errore"
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("Ballata & co"))
    voci["Tag"][0][1]()
    assert _ultima(finestra) == "Tag Titolo non cambiato." and suoni_annotati[-1] == "annullamento"
    # Il campo vuoto cancella il tag.
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto(""))
    voci["Tag"][0][1]()
    assert _ultima(finestra) == "Tag Titolo cancellato da canzone.wav." and suoni_annotati[-1] == "tag_cancellato"
    assert finestra.schedario.scheda(canzone)["tag"].get("titolo") is None
    # Piu' file insieme: dove i valori sono diversi la voce lo dice, e il
    # valore nuovo va in tutti.
    tag.scrivi(canzone, "album", "Uno")
    finestra._aggiungi_alla_selezione(seconda)
    # Il menu della selezione non legge i tag mentre si apre: li legge la voce scelta.
    voci = dict(finestra._voci_del_menu_della_selezione())
    assert voci["Leggi i tag"] == finestra._comando_leggi_i_tag and voci["Modifica i tag"] == finestra._comando_modifica_i_tag
    dei_tag = []
    finestra._con_i_file_dei_tag(dei_tag.extend)
    album = next((etichetta, azione) for etichetta, azione in finestra._sottomenu_dei_tag(dei_tag) if etichetta.startswith("Album"))
    assert album[0] == "Album: valori diversi"
    # Svuotare un tag con valori diversi chiede conferma: con No resta.
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto(""))
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo, genitore=None: False)
    album[1]()
    assert _ultima(finestra) == "Tag Album non cambiato." and suoni_annotati[-1] == "annullamento"
    assert next(t["valore"] for t in tag.leggi(canzone) if t["chiave"] == "album") == "Uno"
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("Raccolta"))
    album[1]()
    assert _ultima(finestra) == "Album di 2 file: Raccolta." and suoni_annotati[-1] == "tag_cambiato"
    assert [next(t["valore"] for t in tag.leggi(p) if t["chiave"] == "album") for p in (canzone, altra)] == ["Raccolta", "Raccolta"]
    # Maiuscolo+F11 apre subito il menu dei tag.
    # Da qui il menu si apre davvero, fino a PopupMenu.
    monkeypatch.delattr(finestra, "_apri_il_menu")
    aperti = []
    monkeypatch.setattr(finestra.albero, "PopupMenu", lambda menu, posizione: aperti.append([v.GetItemLabelText() for v in menu.GetMenuItems()]))
    finestra._azzera_la_selezione()
    finestra._seleziona(prima)
    _tasto(finestra, codice=wx.WXK_F11, maiuscolo=True)
    assert aperti and aperti[0][:3] == ["Titolo: vuoto", "Artista: vuoto", "Album: Raccolta"]
    # Un file senza tag che MeTeOra sappia leggere lo dice.
    finestra._aggiungi(None, [os.path.join(r"C:\m", "canzone.mid")])
    nodo_midi = list(finestra._figli(finestra.nodo_playlist))[1]
    finestra.albero.Expand(nodo_midi)
    finestra._azzera_la_selezione()
    finestra._seleziona(next(finestra._figli(nodo_midi)))
    _tasto(finestra, codice=wx.WXK_F11)
    assert _ultima(finestra).startswith("F11 legge i tag di un brano o di un file audio o video") and suoni_annotati[-1] == "non_disponibile"


def test_un_tag_scritto_mentre_il_brano_suona(finestra, monkeypatch, suoni_annotati, tmp_path):
    # mpv legge il file mentre mutagen lo riscrive: il brano si ferma un
    # istante e riparte dal suo punto, in pausa se era in pausa.
    import tag

    canzone = _wav_di_prova(tmp_path / "canzone.wav", 6)
    finestra._aggiungi(None, [canzone])
    pl = finestra.archivio.playlist[0]
    finestra._suona(pl, pl.brani[0])
    fine = time.monotonic() + 10
    while time.monotonic() < fine and not (finestra.motore.posizione or 0) > 0.3:
        wx.Yield()
        time.sleep(0.02)
    finestra.motore.pausa(True)
    prima = finestra.motore.posizione
    titolo = next(t for t in tag.leggi(canzone) if t["chiave"] == "titolo")
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("Mentre suona"))
    finestra._cambia_tag([canzone], titolo)
    assert _ultima(finestra) == "Titolo di canzone.wav: Mentre suona."
    assert finestra.motore.in_corso == canzone and finestra.motore.in_pausa
    fine = time.monotonic() + 10
    while time.monotonic() < fine and finestra.motore.posizione is None:
        wx.Yield()
        time.sleep(0.02)
    assert finestra.motore.posizione == pytest.approx(prima, abs=0.3)
    finestra.motore.stop()


class _RicercaFinta(_DialogoFinto):
    """Il campo della ricerca, che annota titolo e prima istruzione."""

    def __init__(self, risposta):
        super().__init__(risposta)
        self.aperture = []

    def __call__(self, genitore, titolo, testo, istruzioni):
        self.aperture.append((titolo, istruzioni[0]))
        return self


def test_la_barra_rovesciata_cerca_nel_ramo(finestra, monkeypatch, tmp_path):
    # 1.71.0: la barra rovesciata cerca nel ramo della plancia, Ctrl con la
    # barra rovesciata ovunque.
    cartella = tmp_path / "Amiga giochi"
    (cartella / "Turrican").mkdir(parents=True)
    (cartella / "Turrican" / "titolo.mp3").write_bytes(b"")
    campo = _RicercaFinta("titolo")
    avviate = []
    monkeypatch.setattr(modulo, "FinestraFiltro", campo)
    monkeypatch.setattr(finestra, "_avvia_ricerca", lambda testo, filtro, unita=None, brani=None, dove=modulo.OVUNQUE: avviate.append((testo, unita, brani, dove)))
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "Amiga giochi", data={"tipo": "cartella", "percorso": str(cartella), "caricato": False})
    finestra._seleziona(nodo)
    _tasto(finestra, "\\")
    assert campo.aperture[-1] == ("Ricerca in Amiga giochi", "Puoi usare questi comandi per comporre la ricerca, in Amiga giochi.")
    assert avviate[-1] == ("titolo", [str(cartella)], [], "in Amiga giochi")
    # Un brano di una playlist: la sua playlist sola.
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("a.mp3", "b.mp3")])
    nodo_pl = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo_pl)
    finestra._seleziona(next(finestra._figli(nodo_pl)))
    _tasto(finestra, "\\")
    pl = finestra.archivio.playlist[0]
    assert avviate[-1] == ("titolo", [], [(b, "Playlist Playlist") for b in pl.brani], "nella playlist Playlist")
    # Questo PC: tutti i dischi, e nessuna playlist.
    finestra._seleziona(finestra.nodo_pc)
    _tasto(finestra, "\\")
    assert avviate[-1] == ("titolo", None, [], "in Questo PC")
    # Ctrl con la barra rovesciata: ovunque, come prima la barra da sola.
    evento = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
    evento.SetKeyCode(ord("\\"))
    evento.SetUnicodeKey(ord("\\"))
    evento.SetControlDown(True)
    finestra._tasto(evento)
    assert campo.aperture[-1][0] == "Ricerca in tutto MeTeOra" and avviate[-1] == ("titolo", None, None, modulo.OVUNQUE)


def test_z_b_n_seguono_la_plancia(finestra, monkeypatch):
    suonati = _finto_motore(finestra, monkeypatch)
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("a.mp3", "b.mp3")])
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("c.mp3", "d.mp3")])
    prima, seconda = finestra.archivio.playlist
    finestra.albero.Expand(finestra.nodo_playlist)
    for nodo in list(finestra._figli(finestra.nodo_playlist))[:2]:
        finestra.albero.Expand(nodo)
    finestra._suona(prima, prima.brani[1])
    _tasto(finestra, "b")
    assert suonati[-1] == ("c.mp3", None)
    _tasto(finestra, "z")
    assert suonati[-1] == ("b.mp3", None)
    _tasto(finestra, "z")
    _tasto(finestra, "z")
    assert _ultima(finestra) == "È il primo brano."
    finestra._comando_casuale(scelta=lambda candidati: candidati[-1])
    assert suonati[-1] == ("d.mp3", None)
    assert finestra.coda.playlist is seconda


MANUALE_DI_PROVA = """<!doctype html>
<html lang="it"><head><meta charset="utf-8"><title>Prova</title><style>h2 { color: red; }</style></head>
<body>
<h1>Manuale di prova</h1>
<nav aria-label="Indice"><ul><li><a href="#guida-rapida">Guida rapida</a></li><li><a href="#altro">Altro</a></li></ul></nav>
<h2 id="guida-rapida">Guida   rapida</h2>
<h3 id="tasti">I tasti</h3>
<h4>L'aiuto</h4>
<ul>
<li><kbd>F1</kbd>: apre il manuale
    nel browser.</li>
<li><kbd>Maiuscolo con F8</kbd>: aggancia &amp; sgancia, e t&lt;=3:00 &egrave; giusto.</li>
<li>   </li>
<li>Una voce<ul><li>con un elenco dentro</li></ul>e la sua coda.</li>
</ul>
<p>Per esempio: k=sid <em>a=hubbard</em><br>t&gt;2:00.</p>
<h2 id="altro">Un altro capitolo</h2>
<p>Questo non c'entra.</p>
<h3>Neanche questo</h3>
</body></html>"""


def test_guida_rapida_su_un_html_piccolo():
    assert modulo.guida_rapida(MANUALE_DI_PROVA) == [
        "Guida rapida", "I tasti", "L'aiuto", "F1: apre il manuale nel browser.",
        "Maiuscolo con F8: aggancia & sgancia, e t<=3:00 è giusto.",
        "Una voce", "con un elenco dentro", "e la sua coda.",
        "Per esempio: k=sid a=hubbard t>2:00."]
    # Una guida in fondo al file finisce con il file; un file senza guida non ne ha.
    assert modulo.guida_rapida('<h2 id="guida-rapida">Guida</h2><ul><li>Ultima voce.</li></ul>') == ["Guida", "Ultima voce."]
    assert modulo.guida_rapida('<h1>Senza guida</h1><h2 id="altro">Altro</h2><p>Testo.</p>') == []
    assert modulo.guida_rapida("") == []


def test_guida_rapida_del_manuale_vero(finestra):
    righe = modulo.guida_rapida(finestra._leggi_risorsa("manuale.html"))
    assert len(righe) > 100
    assert righe[0] == "Guida rapida"
    for titolo in ("I tasti", "I comandi della ricerca e del filtro", "I colori"):
        assert titolo in righe, titolo
    assert righe.index("I tasti") < righe.index("I comandi della ricerca e del filtro") < righe.index("I colori")
    for riga in righe:
        assert riga and riga == riga.strip() and "  " not in riga and "\n" not in riga, riga
        assert not re.search(r"</?[A-Za-z][^>]*>", riga), riga
        assert not re.search(r"&(#\d+|#x[0-9a-fA-F]+|[A-Za-z]+);", riga), riga
    assert any(r.startswith("F12:") for r in righe) and any(r.startswith("X:") for r in righe)
    # La guida finisce dove comincia il secondo capitolo.
    assert "La finestra" not in righe


def test_f12_scrive_la_guida_rapida(finestra, suoni_annotati):
    _tasto(finestra, codice=wx.WXK_F12)
    righe = modulo.guida_rapida(finestra._leggi_risorsa("manuale.html"))
    stampate = finestra._righe[-len(righe):]
    assert stampate[:-1] == righe[:-1] and _senza_ora(stampate[-1]) == righe[-1]
    assert re.search(r" \d\d:\d\d$", stampate[-1]) and not re.search(r" \d\d:\d\d$", stampate[0])
    assert suoni_annotati[-1] == "elenco_dei_tasti"
    inizio = finestra._posizione_della_console
    testo = finestra.console.GetValue().replace("\r\n", "\n").replace("\r", "\n")
    assert testo[inizio:].startswith("Guida rapida\n")


def test_f12_senza_guida_lo_dice(finestra, suoni_annotati, monkeypatch):
    monkeypatch.setattr(finestra, "_leggi_risorsa", lambda nome: "<h1>Manuale</h1><p>Niente guida.</p>")
    _tasto(finestra, codice=wx.WXK_F12)
    assert _ultima(finestra) == "Nel manuale non trovo la guida rapida."
    assert suoni_annotati[-1] == "errore"


# I modificatori nei nomi della guida rapida, e il loro ordine nella regola
# dei tasti a lettera.
_MODIFICATORI_DELLA_GUIDA = {"Ctrl": modulo.CTRL, "Alt": modulo.ALT, "Maiuscolo": modulo.MAIUSCOLO}
_ORDINE_DELLA_REGOLA = [modulo.SOLO, modulo.CTRL, modulo.MAIUSCOLO, modulo.CTRL_MAIUSCOLO, modulo.ALT, modulo.CTRL_ALT, modulo.ALT_MAIUSCOLO]


def _tasto_della_guida(nome):
    """(tasto, modificatori) del nome con cui comincia una riga della guida:
    Ctrl e Alt con F9 e' ("f9", CTRL_ALT). Gli articoli non contano, e la
    barra verticale e' Maiuscolo con la barra rovesciata."""
    if nome == "Barra verticale":
        return "barra rovesciata", modulo.MAIUSCOLO
    modificatori = modulo.SOLO
    trovato = re.match(r"((?:Ctrl|Alt|Maiuscolo)(?: e (?:Ctrl|Alt|Maiuscolo))*) con (.+)", nome)
    if trovato:
        for parola in trovato.group(1).split(" e "):
            modificatori |= _MODIFICATORI_DELLA_GUIDA[parola]
        nome = trovato.group(2)
    return re.sub(r"^(?:la |il |lo |le |gli |i |l')", "", nome.lower()), modificatori


def _blocchi_della_guida(finestra):
    """Le righe dei tasti della guida rapida, come (tasto, modificatori), a
    blocchi: uno per i tasti di tutta la finestra e della plancia, poi uno
    per ogni sezione dei tasti che valgono solo in un posto."""
    testo = finestra._leggi_risorsa("manuale.html")
    titoli = {html.unescape(t) for t in re.findall(r"<h4>(.*?)</h4>", testo)}
    righe = modulo.guida_rapida(testo)
    righe = righe[righe.index("L'aiuto e l'uscita"):righe.index("I comandi della ricerca e del filtro")]
    blocchi = [[]]
    dopo_la_plancia = False
    for riga in righe:
        if riga in titoli:
            dopo_la_plancia = dopo_la_plancia or riga == "La selezione multipla"
            if dopo_la_plancia:
                blocchi.append([])
        else:
            blocchi[-1].append(_tasto_della_guida(riga.split(":", 1)[0]))
    return blocchi


def test_ogni_tasto_e_nella_guida_rapida(finestra):
    """Ogni tasto con un comando, con tutti i suoi modificatori, ha la sua
    riga nella guida rapida: i tasti a carattere e i tasti funzione dalle
    tabelle del codice, gli altri da questo elenco."""
    nella_guida = {tasto for blocco in _blocchi_della_guida(finestra) for tasto in blocco}
    tasti = {_tasto_della_guida(modulo.nome_del_carattere(carattere, modificatori)) for carattere, modificatori in modulo.TASTI}
    tasti |= {(modulo.NOMI_DEI_TASTI[codice].lower(), modificatori) for codice, modificatori in modulo.COMANDI_DEI_TASTI_FUNZIONE}
    tasti |= {(modulo.NOMI_DEI_TASTI[codice].lower(), modificatori) for codice in modulo.INTERRUTTORI for modificatori in (modulo.CTRL, modulo.MAIUSCOLO)}
    # Fuori dalle tabelle: la ricerca globale, le cifre, i tasti della plancia
    # e quelli che restano a Windows, come Alt con F4.
    tasti |= {("barra rovesciata", modulo.CTRL), ("cifre da 1 a 0", modulo.SOLO), ("cifre da 1 a 0", modulo.MAIUSCOLO),
        ("tab", modulo.SOLO), ("tab", modulo.MAIUSCOLO), ("f4", modulo.ALT), ("backspace", modulo.SOLO),
        ("backspace", modulo.MAIUSCOLO), ("canc", modulo.SOLO), ("canc", modulo.MAIUSCOLO), ("invio", modulo.SOLO),
        ("tasto applicazioni", modulo.SOLO), ("barra spaziatrice", modulo.SOLO), ("barra spaziatrice", modulo.CTRL),
        ("freccia sinistra", modulo.SOLO), ("freccia destra", modulo.SOLO)}
    assert not tasti - nella_guida, sorted(tasti - nella_guida)


def test_le_varianti_di_ogni_tasto_stanno_insieme_nella_guida(finestra):
    """Nella guida rapida ogni tasto ha tutte le sue combinazioni di seguito,
    nell'ordine della regola: da solo, Ctrl, Maiuscolo, Ctrl e Maiuscolo,
    Alt, Ctrl e Alt (Gabriele, collaudo della 2.7.2). Una riga di un tasto
    gia' detto, come Esc nella finestra del video, e' lo stesso tasto in un
    altro posto, e non conta."""
    for blocco in _blocchi_della_guida(finestra):
        nuove = list(dict.fromkeys(blocco))
        for tasto in {t for t, _m in nuove}:
            posti = [n for n, (t, _m) in enumerate(nuove) if t == tasto]
            assert posti == list(range(posti[0], posti[-1] + 1)), (tasto, nuove[posti[0]:posti[-1] + 1])
            ordine = [_ORDINE_DELLA_REGOLA.index(nuove[n][1]) for n in posti]
            assert ordine == sorted(ordine), (tasto, ordine)


def test_i_comandi_dei_tasti_funzione_esistono(finestra):
    for comando in [*modulo.COMANDI_DEI_TASTI_FUNZIONE.values(), *modulo.INTERRUTTORI.values()]:
        assert callable(getattr(finestra, comando)), comando


def test_f12_porta_il_cursore_all_inizio_della_guida(finestra):
    finestra.scrivi("una riga qualsiasi")
    finestra.console.SetInsertionPoint(0)
    _tasto(finestra, codice=wx.WXK_F12)
    for _ in range(5):
        wx.Yield()
    inizio = finestra._posizione_della_console
    assert finestra.console.GetInsertionPoint() == inizio
    testo = finestra.console.GetValue().replace("\r\n", "\n").replace("\r", "\n")
    assert testo[inizio:].startswith("Guida rapida")


def test_f1_apre_il_manuale_nel_browser(finestra, suoni_annotati, monkeypatch):
    # Il browser non si apre mai davvero: os.startfile annota soltanto.
    aperti = []
    monkeypatch.setattr(modulo.os, "startfile", aperti.append, raising=False)
    righe = len(finestra._righe)
    _tasto(finestra, codice=wx.WXK_F1)
    assert aperti == [modulo.percorsi.percorso_risorsa("manuale.html")]
    assert os.path.basename(aperti[0]) == "manuale.html" and os.path.isfile(aperti[0])
    # Il manuale non si scrive piu' nella console: una riga sola, che lo dice.
    assert len(finestra._righe) == righe + 1
    assert _ultima(finestra) == "Il manuale si apre nel browser."
    assert suoni_annotati[-1] == "manuale"


def test_f1_che_non_apre_il_browser_lo_dice(finestra, suoni_annotati, monkeypatch):
    def fallisce(percorso):
        raise OSError(1155, "Nessuna applicazione associata al file")

    monkeypatch.setattr(modulo.os, "startfile", fallisce, raising=False)
    _tasto(finestra, codice=wx.WXK_F1)
    assert _ultima(finestra) == "Non riesco ad aprire manuale.html: Nessuna applicazione associata al file."
    assert suoni_annotati[-1] == "errore"


def test_f1_senza_il_manuale_lo_dice(finestra, suoni_annotati, monkeypatch, tmp_path):
    aperti = []
    monkeypatch.setattr(modulo.os, "startfile", aperti.append, raising=False)
    monkeypatch.setattr(modulo.percorsi, "percorso_risorsa", lambda nome: str(tmp_path / nome))
    _tasto(finestra, codice=wx.WXK_F1)
    assert aperti == []
    assert _ultima(finestra) == "Non riesco ad aprire manuale.html: il file non c'è."
    assert suoni_annotati[-1] == "errore"


def test_f2_f3_scrivono_nella_console(finestra):
    for codice, prima in ((wx.WXK_F2, "Novità di MeTeOra"), (wx.WXK_F3, "Crediti di MeTeOra")):
        _tasto(finestra, codice=codice)
        for _ in range(5):
            wx.Yield()
        inizio = finestra._posizione_della_console
        testo = finestra.console.GetValue().replace("\r\n", "\n").replace("\r", "\n")
        assert testo[inizio:].startswith(prima)
        assert finestra.console.GetInsertionPoint() == inizio
    novita = modulo.righe_del_changelog(finestra._leggi_risorsa("CHANGELOG.md"))
    assert novita[0] == "Tutti i cambiamenti e le novità introdotte nelle versioni di MeTeOra."
    assert any(r.startswith("Versione 1.17.4 del 2026-09-30") for r in novita)
    assert not any(r.startswith(("#", "- ")) for r in novita)
    # 1.88.1: F2 scrive le versioni recenti, a versioni intere, e in fondo
    # dove leggere il changelog intero.
    scritte = [_senza_ora(r) for r in finestra._righe]
    inizio = len(scritte) - 1 - scritte[::-1].index("Novità di MeTeOra")
    righe_f2 = [r for r in scritte[inizio:] if not r.startswith("Crediti")]
    righe_f2 = righe_f2[:next(i for i, r in enumerate(righe_f2) if r.startswith("Le versioni precedenti"))  + 1]
    assert righe_f2[-1].startswith("Le versioni precedenti sono nel changelog intero: il file CHANGELOG.md, nella cartella ")
    assert righe_f2[-1].endswith("https://github.com/GabrieleBattaglia/MeTeOra/blob/main/CHANGELOG.md")
    assert len(righe_f2) <= modulo.RIGHE_DEL_CHANGELOG + 2 and righe_f2[2].startswith("Versione ")


def test_novita_recenti_a_versioni_intere():
    righe = ["Intro.", "Versione 3 del c", "a", "b", "Versione 2 del b", "c", "d", "e", "Versione 1 del a", "f"]
    assert modulo.novita_recenti(righe, 6) == (["Intro.", "Versione 3 del c", "a", "b"], True)
    assert modulo.novita_recenti(righe, 8) == (righe[:8], True)
    assert modulo.novita_recenti(righe, 100) == (righe, False)
    # La versione piu' recente c'e' sempre, anche lunga.
    assert modulo.novita_recenti(righe, 2) == (["Intro.", "Versione 3 del c", "a", "b"], True)


def test_ricerca_nella_console(finestra, suoni_annotati, monkeypatch):
    finestra.scrivi("primo volume")
    finestra.scrivi("niente")
    finestra.scrivi("secondo VOLUME")
    monkeypatch.setattr(modulo, "FinestraFiltro", _DialogoFinto("volume"))
    # La stessa barra rovesciata: con il fuoco nella console cerca li'.
    finestra.console.SetFocus()
    wx.Yield()
    _tasto(finestra, "\\")
    testo = "\n".join(finestra._righe).lower()
    primo = testo.find("volume")
    for _ in range(5):
        wx.Yield()
    assert finestra.console.GetInsertionPoint() == primo
    assert suoni_annotati[-1] == "trovato_in_console"
    invio = wx.KeyEvent(wx.wxEVT_KEY_DOWN)
    invio.SetKeyCode(wx.WXK_RETURN)
    finestra._tasto_nella_console(invio)
    secondo = testo.find("volume", primo + 1)
    assert finestra.console.GetInsertionPoint() == secondo
    finestra._tasto_nella_console(invio)
    assert finestra.console.GetInsertionPoint() == primo
    assert suoni_annotati[-1] == "ripartito_in_console"
    monkeypatch.setattr(modulo, "FinestraFiltro", _DialogoFinto("inesistente"))
    finestra._comando_cerca_in_console()
    assert _ultima(finestra) == "Nella console non c'è inesistente."
    # Fra virgolette le maiuscole contano; le virgolette aperte si spiegano
    # e il campo si riapre.
    monkeypatch.setattr(modulo, "FinestraFiltro", _DialogoFinto('"VOLUME', '"VOLUME"'))
    finestra._comando_cerca_in_console()
    assert any(r.startswith("Nella ricerca non capisco: Le virgolette non sono chiuse.") for r in finestra._righe)
    testo = "\n".join(finestra._righe)
    assert finestra.console.GetInsertionPoint() == testo.find("VOLUME")
    # Anche l'ora in fondo alle righe si trova, con il cancelletto per le cifre.
    ora = finestra._righe[0][-5:]
    monkeypatch.setattr(modulo, "FinestraFiltro", _DialogoFinto(f"{ora[:3]}#"))
    finestra._comando_cerca_in_console()
    assert finestra.console.GetInsertionPoint() == testo.find(ora)


def test_conti_delle_cartelle(finestra, tmp_path):
    base = tmp_path / "Disco"
    for cartella in ("Barzellette/Vecchie", "Profonda/a/b", "Testi", "Vuota/Anche questa"):
        (base / cartella).mkdir(parents=True)
    for nome in ("Barzellette/una.mp3", "Barzellette/due.mp3", "Barzellette/Vecchie/tre.mp3", "Barzellette/nota.txt", "Profonda/a/b/giu.mp3", "Testi/nota.txt"):
        (base / nome).write_bytes(b"")
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "Disco", data={"tipo": "cartella", "percorso": str(base), "caricato": False})
    finestra.albero.SetItemHasChildren(nodo, True)
    finestra.albero.Expand(nodo)
    # Prima dei conti si vedono tutte; il fuoco sta su una cartella vuota.
    assert _etichette(finestra, nodo) == ["Barzellette", "Profonda", "Testi", "Vuota"]
    finestra._seleziona(list(finestra._figli(nodo))[3])
    finestra.contatore.aspetta()
    finestra.schedario.aspetta()
    finestra._conti_arrivati()
    # Le cartelle senza niente da suonare, nemmeno sotto, spariscono; il
    # fuoco passa alla vicina che resta.
    assert _etichette(finestra, nodo) == ["Barzellette, 3 file", "Profonda, 1 file"]
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "Profonda, 1 file"
    # Riaprendo, quelle gia' contate non compaiono nemmeno.
    finestra.albero.Collapse(nodo)
    finestra.albero.DeleteChildren(nodo)
    finestra._dati(nodo)["caricato"] = False
    finestra.albero.Expand(nodo)
    assert _etichette(finestra, nodo) == ["Barzellette, 3 file", "Profonda, 1 file"]
    una = str(base / "Barzellette" / "una.mp3")
    # Le schede arrivano dal filo dello schedario, con la loro variazione.
    with finestra.schedario._lucchetto:
        finestra.schedario._metti(una, {"dim": 1, "mod": 0, "durata": 61.5, "tag": {}, "sottobrani": None, "durate_sid": None})
    finestra._schede_arrivate()
    assert _etichette(finestra, nodo)[0] == "Barzellette, 3 file, 1:01.500 in tutto, 2 senza durata"


def test_j_k_e_cifre_aprono_e_suonano(finestra, monkeypatch):
    suonati = _finto_motore(finestra, monkeypatch)
    finestra._aggiungi(None, [os.path.join(r"C:\m", "a.mp3")])
    finestra.archivio.nuova("Vuota")
    finestra.archivio.nuova("Terza", [os.path.join(r"C:\m", "c.mp3")])
    finestra._popola_playlist()
    prima, vuota, _terza = finestra.archivio.playlist
    finestra._seleziona(finestra.nodo_pc)
    _tasto(finestra, "j", maiuscolo=True)
    assert suonati[-1] == ("a.mp3", None)
    nodo = finestra._nodo_della_playlist(prima)
    assert finestra._voce_corrente() == nodo and finestra.albero.IsExpanded(nodo)
    _tasto(finestra, "j", maiuscolo=True)
    assert _ultima(finestra) == f"La playlist {vuota.nome} non ha niente da suonare."
    assert finestra._voce_corrente() == finestra._nodo_della_playlist(vuota)
    _tasto(finestra, "j", maiuscolo=True)
    assert suonati[-1] == ("c.mp3", None)
    _tasto(finestra, "j", maiuscolo=True)
    assert _ultima(finestra) == "È l'ultima playlist."
    _tasto(finestra, "j", ctrl=True)
    _tasto(finestra, "j", ctrl=True)
    assert suonati[-1] == ("a.mp3", None)
    _tasto(finestra, "3")
    assert suonati[-1] == ("c.mp3", None)
    # J da sola dice la playlist, Ctrl e Alt la prima, Alt l'ultima (issue 38).
    assert _premi(finestra, "j") == "Playlist 3 di 3, Terza."
    _tasto(finestra, "j", ctrl=True, alt=True)
    assert suonati[-1] == ("a.mp3", None)
    _tasto(finestra, "j", alt=True)
    assert suonati[-1] == ("c.mp3", None)
    _tasto(finestra, "0")
    assert _ultima(finestra) == "Non c'è la playlist numero 10: ne hai 3."


def _wav(percorso, secondi=3):
    import wave

    with wave.open(str(percorso), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(8000)
        f.writeframes(b"\0\0" * 8000 * secondi)


def test_i_comandi_da_fermi(finestra, tmp_path):
    # Issue 39 (1.116.3): da fermi, con un brano corrente, i comandi che si
    # muovono nel brano lo ricaricano in pausa all'inizio, dove X lo farebbe
    # ripartire, e rispondono come in pausa.
    brano = tmp_path / "canzone.wav"
    _wav(brano, 30)
    finestra._suona_file(str(brano), str(tmp_path))
    assert _aspetta(lambda: (finestra.motore.posizione or 0) > 0.2)
    _tasto(finestra, "v")
    assert finestra.motore.in_corso is None
    avvii = finestra._statistiche.sessione["brani"]
    _tasto(finestra, "q", maiuscolo=True)
    assert _ultima(finestra) == "Avanti a 0:10 di 0:30."
    assert finestra.motore.in_corso == str(brano) and finestra.motore.in_pausa
    _tasto(finestra, "q", ctrl=True)
    assert _ultima(finestra) == "Indietro a 0:00 di 0:30."
    # Alt con T e Y, la virgola, Dove sono e F8 rispondono anche loro da fermi.
    _tasto(finestra, "v")
    _tasto(finestra, "t", alt=True)
    assert _ultima(finestra) == "Questo brano non ha marker: T ne mette uno dove sei."
    _tasto(finestra, "v")
    _tasto(finestra, ",")
    assert _ultima(finestra) == "canzone.wav non ha capitoli."
    _tasto(finestra, "v")
    _tasto(finestra, "'")
    assert _ultima(finestra).startswith("0:00 di 0:30") and "in pausa" in _ultima(finestra)
    _tasto(finestra, "v")
    # F8 cerca il brano fermo nella plancia senza ricaricarlo; la cartella
    # temporanea della prova, a seconda della macchina, la plancia la
    # raggiunge oppure no.
    _tasto(finestra, codice=wx.WXK_F8)
    assert _ultima(finestra).startswith(("canzone.wav non è nella plancia", "Selezione su canzone.wav"))
    assert finestra.motore.in_corso is None
    # Il brano ricaricato conta come avviato solo quando riparte, qui con C.
    _tasto(finestra, "q", maiuscolo=True)
    assert finestra._statistiche.sessione["brani"] == avvii
    _tasto(finestra, "c")
    assert _ultima(finestra).startswith("Riprende") and not finestra.motore.in_pausa
    assert finestra._statistiche.sessione["brani"] == avvii + 1
    _tasto(finestra, "c")
    _tasto(finestra, "c")
    assert finestra._statistiche.sessione["brani"] == avvii + 1
    # T resta per il brano caricato: un marker all'inizio non servirebbe.
    _tasto(finestra, "v")
    _tasto(finestra, "t")
    assert _ultima(finestra) == "Non sta suonando niente: i marker si mettono nel brano che suona."
    # Senza un brano corrente non c'e' niente da ricaricare.
    finestra.coda.imposta(None, None)
    _tasto(finestra, "q", maiuscolo=True)
    assert _ultima(finestra) == "Non sta suonando niente."


def test_ripresa_all_avvio_in_pausa(app, tmp_path):
    from finestra import Finestra

    brano = tmp_path / "canzone.wav"
    _wav(brano, secondi=5)
    dati = tmp_path / "dati"
    dati.mkdir()
    prima = Finestra(ao="null", cartella_dati=str(dati))
    try:
        prima._aggiungi(None, [str(tmp_path / "altro.wav"), str(brano)])
        pl = prima.archivio.playlist[0]
        prima._suona(pl, pl.brani[1])
        # Un secondo pieno: la ripresa riparte dal punto salvato, e un margine
        # largo tiene la prova ferma anche sotto carico.
        assert _aspetta(lambda: (prima.motore.posizione or 0) > 1.0)
        prima.Close(force=True)
    finally:
        prima.Destroy()
    stato = prima.impostazioni["ripresa"]
    assert stato["tipo"] == "playlist" and stato["indice"] == 0 and stato["numero"] == 1 and stato["posizione"] > 1.0
    dopo = Finestra(ao="null", cartella_dati=str(dati))
    try:
        dopo.riprendi()
        assert dopo.coda.corrente is dopo.archivio.playlist[0].brani[1]
        assert dopo.motore.in_pausa
        assert _aspetta(lambda: (dopo.motore.posizione or 0) > 0.5)
        assert _ultima(dopo).startswith(f"Riprendo da dove eri: {brano}, in pausa a 0:0")
        assert dopo.albero.GetItemText(dopo._voce_corrente()) == "canzone.wav, 0:05, in riproduzione"
    finally:
        dopo.Close(force=True)
        dopo.Destroy()


def _playlist_di_prova(finestra, *gruppi):
    for nomi in gruppi:
        finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in nomi])
    finestra.albero.Expand(finestra.nodo_playlist)
    nodi = [finestra._nodo_della_playlist(pl) for pl in finestra.archivio.playlist]
    for nodo in nodi:
        finestra.albero.Expand(nodo)
    return nodi


def _voce_di(finestra, nodo, nome):
    return next(v for v in finestra._figli(nodo) if finestra.albero.GetItemText(v).startswith(nome))


def test_selezione_multipla_suona_come_playlist_invisibile(finestra, monkeypatch):
    suonati = _finto_motore(finestra, monkeypatch)
    rock, jazz = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"), ("x.mp3", "y.mp3"))
    finestra._seleziona(_voce_di(finestra, rock, "c.mp3"))
    # Un ramo selezionato vale per tutto cio' che contiene.
    finestra._aggiungi_alla_selezione(jazz)
    _tasto(finestra, "x")
    assert suonati[-1] == ("c.mp3", None)
    assert "1 di 3 della selezione" in _ultima(finestra)
    _tasto(finestra, "b")
    assert suonati[-1] == ("x.mp3", None)
    _tasto(finestra, "b")
    _tasto(finestra, "b")
    assert _ultima(finestra) == "È l'ultimo brano."
    finestra._brano_finito()
    assert _ultima(finestra).startswith("Fine")
    _tasto(finestra, "v")
    assert finestra.coda.playlist is None
    assert _ultima(finestra).startswith("Stop. La selezione suonata è chiusa")


def test_x_su_cio_che_suona_riparte_da_capo(finestra, monkeypatch, suoni_annotati):
    suonati = _finto_motore(finestra, monkeypatch)
    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3"))
    voce = _voce_di(finestra, rock, "a.mp3")
    finestra._seleziona(voce)
    _tasto(finestra, "x")
    _tasto(finestra, "x")
    assert suonati == [("a.mp3", None), ("a.mp3", None)]
    assert suoni_annotati[-1] == "da_capo"
    # In pausa, X riprende dal punto: e' cio' che usa la ripresa all'avvio.
    monkeypatch.setattr(type(finestra.motore), "in_pausa", property(lambda _self: True))
    monkeypatch.setattr(finestra.motore, "pausa", lambda valore=None, sfumando=False: False)
    _tasto(finestra, "x")
    assert _ultima(finestra).startswith("Riprende")


def test_nomi_delle_playlist_nel_menu_come_sono(finestra):
    # La e commerciale e la tabulazione di un nome sono testo, non comandi di wx.
    _playlist_di_prova(finestra, ("a.mp3",))
    finestra.archivio.playlist[0].nome = "Rock & Blues"
    finestra.archivio.nuova("AC&DC\tlive")
    menu = wx.Menu()
    finestra._riempi_menu(menu, [("Aggiungi alla playlist", finestra._menu_aggiungi(lambda: []))])
    sottomenu = menu.GetMenuItems()[0].GetSubMenu()
    assert [v.GetItemLabelText() for v in sottomenu.GetMenuItems()][:2] == ["Rock & Blues", "AC&DC live"]
    menu.Destroy()


def test_f4_sulla_selezione_senza_doppioni(finestra):
    # Lo stesso file da due liste entra nei Preferiti una volta, come con F4
    # su una voce sola.
    rock, jazz = _playlist_di_prova(finestra, ("a.mp3", "b.mp3"), ("a.mp3",))
    finestra._seleziona(_voce_di(finestra, rock, "a.mp3"))
    finestra._aggiungi_alla_selezione(_voce_di(finestra, rock, "b.mp3"))
    finestra._aggiungi_alla_selezione(jazz)
    _tasto(finestra, codice=wx.WXK_F4)
    assert _ultima(finestra) == "Aggiunti ai Preferiti 2 brani; 1 c'era già."
    assert sorted(b.nome_del_file for b in finestra.archivio.preferiti.brani) == ["a.mp3", "b.mp3"]


def test_canc_sulla_selezione_alza_solo_la_prima_lettera(finestra, monkeypatch):
    # capitalize abbasserebbe le maiuscole dentro la frase, come in tedesco.
    rock, jazz = _playlist_di_prova(finestra, ("a.mp3", "b.mp3"), ("x.mp3",))
    tradotte = {"tolto {n} brano": "{n} Lied entfernt"}
    originale = modulo.ngettext
    monkeypatch.setattr(modulo, "ngettext", lambda s, p, n: tradotte.get(s, originale(s, p, n)))
    monkeypatch.setattr(finestra, "_conferma", lambda *_a: True)
    finestra._seleziona(_voce_di(finestra, rock, "a.mp3"))
    finestra._aggiungi_alla_selezione(_voce_di(finestra, jazz, "x.mp3"))
    finestra._cancella_selezione()
    assert _ultima(finestra) == "2 Lied entfernt."


def test_canc_maiuscolo_canc_f4_e_crea_sulla_selezione(finestra, monkeypatch):
    import questo_pc

    rock, jazz, _terza = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"), ("x.mp3",), ("z.mp3",))
    pl_rock = finestra.archivio.playlist[0]
    finestra._seleziona(_voce_di(finestra, rock, "a.mp3"))
    finestra._aggiungi_alla_selezione(_voce_di(finestra, rock, "c.mp3"))
    finestra._aggiungi_alla_selezione(jazz)
    _tasto(finestra, codice=wx.WXK_F4)
    assert _ultima(finestra) == "Aggiunti ai Preferiti 3 brani."
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("mix"))
    finestra._crea_dalla_selezione()
    assert [b.nome_del_file for b in finestra.archivio.playlist[-1].brani] == ["a.mp3", "c.mp3", "x.mp3"]
    risposte = iter([True, True])
    monkeypatch.setattr(finestra, "_conferma", lambda *_a: next(risposte))
    rock = finestra._nodo_della_playlist(pl_rock)
    finestra.albero.Expand(rock)
    finestra._seleziona(_voce_di(finestra, rock, "a.mp3"))
    finestra._aggiungi_alla_selezione(_voce_di(finestra, rock, "b.mp3"))
    finestra._aggiungi_alla_selezione(finestra._nodo_della_playlist(finestra.archivio.playlist[2]))
    finestra._cancella_selezione()
    assert _ultima(finestra) == "Tolti 2 brani, eliminata 1 playlist."
    assert [b.nome_del_file for b in pl_rock.brani] == ["c.mp3"]
    # Il fuoco resta nella playlist su cui si lavorava, sulla voce che resta.
    voce = finestra._voce_corrente()
    assert finestra.albero.GetItemText(voce) == "c.mp3"
    assert finestra.albero.GetItemParent(voce) == finestra._nodo_della_playlist(pl_rock)
    assert finestra._voci_selezionate() == [voce]
    cestinati = []
    monkeypatch.setattr(questo_pc, "nel_cestino", lambda p: cestinati.append(os.path.basename(p)) or True)
    rock = finestra._nodo_della_playlist(pl_rock)
    finestra.albero.Expand(rock)
    finestra._seleziona(_voce_di(finestra, rock, "c.mp3"))
    finestra._aggiungi_alla_selezione(_voce_di(finestra, finestra._nodo_della_playlist(finestra.archivio.playlist[1]), "x.mp3"))
    finestra._cestina_selezione()
    assert sorted(cestinati) == ["c.mp3", "x.mp3"]
    assert _ultima(finestra) == "Nel cestino di Windows 2 file."
    assert not pl_rock.brani
    # La playlist e' rimasta vuota: il fuoco va su di lei.
    assert finestra._voce_corrente() == finestra._nodo_della_playlist(pl_rock)


def test_togli_con_il_filtro_resta_fra_i_brani_visibili(finestra):
    rock, = _playlist_di_prova(finestra, ("rock a.mp3", "jazz b.mp3", "rock c.mp3", "jazz d.mp3"))
    pl = finestra.archivio.playlist[0]
    finestra._seleziona(rock)
    finestra._imposta_filtro(pl, "rock")
    rock = finestra._nodo_della_playlist(pl)
    finestra.albero.Expand(rock)
    finestra._seleziona(_voce_di(finestra, rock, "rock c.mp3"))
    finestra._togli(pl, pl.brani[2])
    # Dopo c'e' solo jazz d.mp3, che il filtro nasconde: si torna su rock a.mp3.
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "rock a.mp3"
    finestra._togli(pl, pl.brani[0])
    assert finestra._voce_corrente() == finestra._nodo_della_playlist(pl)


def test_barra_verticale_apre_il_filtro_della_plancia_anche_dalla_console(finestra, monkeypatch, suoni_annotati):
    rock, = _playlist_di_prova(finestra, ("rock a.mp3", "jazz b.mp3"))
    pl = finestra.archivio.playlist[0]
    finestra._seleziona(_voce_di(finestra, rock, "jazz b.mp3"))
    finestra.console.SetFocus()
    wx.Yield()
    monkeypatch.setattr(modulo, "FinestraFiltro", _DialogoFinto("rock"))
    _tasto(finestra, "|")
    assert pl.filtro == "rock"
    # Il brano col fuoco non passa piu' il filtro: il fuoco va sulla sua playlist.
    nodo = finestra._nodo_della_playlist(pl)
    assert finestra._voce_corrente() == nodo
    assert finestra.albero.GetItemText(nodo).endswith(", filtro: rock")
    # Maiuscolo con la barra rovesciata e' lo stesso tasto.
    monkeypatch.setattr(modulo, "FinestraFiltro", _DialogoFinto(""))
    _tasto(finestra, "\\", maiuscolo=True)
    assert pl.filtro == "" and suoni_annotati[-1] == "filtro_tolto"
    finestra._seleziona(finestra.nodo_pc)
    _tasto(finestra, "|")
    assert _ultima(finestra).startswith("Il filtro c'è nelle playlist e nei Preferiti")


def test_problemi_interni_nella_console(finestra, monkeypatch, suoni_annotati):
    import sys
    import threading

    def problema():
        try:
            {}["chiave"]
        except KeyError as e:
            return type(e), e, e.__traceback__

    finestra._problema(*problema())
    riga = _ultima(finestra)
    assert riga.startswith("Problema interno: KeyError, 'chiave', in test_finestra.py alla riga ")
    assert riga.endswith(", problema.") and suoni_annotati[-1] == "problema"
    # Lo stesso problema di seguito riscrive la sua riga, senza suono.
    suoni_annotati.clear()
    finestra._problema(*problema())
    assert _ultima(finestra) == riga[:-1] + ", 2 volte." and not suoni_annotati
    # Agganciati i fili, un problema in un altro filo arriva nella console.
    monkeypatch.setattr(sys, "excepthook", sys.excepthook)
    monkeypatch.setattr(threading, "excepthook", lambda _argomenti: None)
    finestra.ascolta_i_problemi()
    filo = threading.Thread(target=lambda: 1 / 0)
    filo.start()
    filo.join()
    assert _aspetta(lambda: _ultima(finestra).startswith("Problema interno: ZeroDivisionError, division by zero"))


def test_occorrenza_della_console_segue_il_taglio(finestra, monkeypatch):
    for riga in ("Riga \U0001f3b5 da togliere.", "Volume 60.", "Volume 75."):
        finestra.scrivi(riga)
    monkeypatch.setattr(modulo, "FinestraFiltro", _DialogoFinto("volume #"))
    finestra._comando_cerca_in_console()
    inizio, fine = finestra._occorrenza
    assert "\n".join(finestra._righe)[inizio:fine] == "Volume 60"
    # Il taglio dalla cima sposta anche l'occorrenza ricordata.
    finestra._taglia_la_console(2)
    inizio, fine = finestra._occorrenza
    assert "\n".join(finestra._righe)[inizio:fine] == "Volume 60"
    # Tolta la sua riga, l'occorrenza non c'e' piu'.
    finestra._taglia_la_console(1)
    assert finestra._occorrenza is None


def test_ricerca_nella_console_jolly_emoji_e_non_trovato(finestra, monkeypatch):
    finestra.scrivi("In riproduzione: \U0001f3b5 Intro.mp3")
    finestra.scrivi("Volume 60.")
    finestra.scrivi("Volume 75.")
    invio = wx.KeyEvent(wx.wxEVT_KEY_DOWN)
    invio.SetKeyCode(wx.WXK_RETURN)
    testo = "\n".join(finestra._righe)
    finestra.console.SetFocus()
    wx.Yield()
    # Il cancelletto in fondo: Invio passa al numero seguente, non a un suo pezzo.
    monkeypatch.setattr(modulo, "FinestraFiltro", _DialogoFinto("volume #"))
    finestra._comando_cerca_in_console()
    for _ in range(5):
        wx.Yield()
    primo = testo.find("Volume 60")
    # L'emoji vale due posizioni nel controllo: il cursore cade comunque sulla V.
    punto = finestra.console.GetInsertionPoint()
    assert finestra.console.GetRange(punto, punto + 6) == "Volume"
    assert finestra._dalla_console(punto) == primo
    finestra._tasto_nella_console(invio)
    assert finestra._dalla_console(finestra.console.GetInsertionPoint()) == testo.find("Volume 75")
    # Con il cancelletto in testa Invio salta da un numero all'altro, interi.
    monkeypatch.setattr(modulo, "FinestraFiltro", _DialogoFinto("#."))
    finestra._comando_cerca_in_console()
    trovate = [finestra._occorrenza]
    for _ in range(3):
        finestra._tasto_nella_console(invio)
        trovate.append(finestra._occorrenza)
    assert trovate == [m.span() for m in re.finditer(r"\d+\.", testo)][:4]
    # La riga che dice che il testo non c'e' non viene ritrovata dopo.
    monkeypatch.setattr(modulo, "FinestraFiltro", _DialogoFinto("inesistente"))
    finestra._comando_cerca_in_console()
    finestra._comando_cerca_in_console()
    assert sum(r.startswith("Nella console non c'è inesistente.") for r in finestra._righe) == 1
    # L'asterisco da solo si spiega e il campo si riapre.
    monkeypatch.setattr(modulo, "FinestraFiltro", _DialogoFinto("*", ""))
    finestra._comando_cerca_in_console()
    assert any("l'asterisco da solo trova qualsiasi cosa" in r for r in finestra._righe)


def test_campo_del_filtro_riprende_il_testo_attaccato_a_un_commento(finestra):
    dialogo = modulo.FinestraFiltro(finestra, "Filtro di Prova", "", modulo.ISTRUZIONI_DEL_FILTRO)
    try:
        # Un Backspace di troppo: l'ultima riga finisce in coda all'ultima istruzione.
        valore = dialogo.campo.GetValue().replace(chr(13), "").rstrip(chr(10)) + "jazz"
        dialogo.campo.SetValue(valore)
        assert dialogo.testo == "jazz"
        dialogo.campo.SetValue(valore + "\n$ un mio commento\nrock")
        assert dialogo.testo == "jazz\nrock"
        # Le istruzioni restano righe intere, senza a capo automatici.
        assert dialogo.campo.HasFlag(wx.HSCROLL)
    finally:
        dialogo.Destroy()


def test_playlist_chiusa_si_ricarica_quando_la_si_riapre(finestra):
    nodo, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3"))
    pl = finestra.archivio.playlist[0]
    finestra._seleziona(nodo)
    finestra._imposta_filtro(pl, "t<3:00")
    nodo = finestra._nodo_della_playlist(pl)
    finestra.albero.Expand(nodo)
    # Senza schede nessun brano passa, ma la playlist resta un ramo.
    assert not list(finestra._figli(nodo)) and finestra.albero.ItemHasChildren(nodo)
    for brano in pl.brani:
        finestra.schedario.schede[brano.percorso] = {"dim": 1, "mod": 0, "durata": 60.0, "tag": {}, "sottobrani": None, "durate_sid": None}
    finestra._schede_arrivate()
    finestra.albero.Collapse(nodo)
    finestra.albero.Expand(nodo)
    assert _etichette(finestra, nodo) == ["a.mp3, 1:00", "b.mp3, 1:00"]
    # Chiusa e riaperta, la playlist ricarica l'elenco con il filtro di adesso.
    pl.filtro = "a.mp3"
    finestra.albero.Collapse(nodo)
    finestra.albero.Expand(nodo)
    assert _etichette(finestra, nodo) == ["a.mp3, 1:00"]


def test_cartella_aperta_con_file_nuovi_non_sparisce(finestra, tmp_path):
    base = tmp_path / "Disco"
    (base / "Musica" / "Download").mkdir(parents=True)
    (base / "Musica" / "vecchio.mp3").write_bytes(b"")
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "Disco", data={"tipo": "cartella", "percorso": str(base), "caricato": False})
    finestra.albero.SetItemHasChildren(nodo, True)
    finestra.albero.Expand(nodo)
    finestra.contatore.aspetta()
    finestra._conti_arrivati()
    # Il contatore ha letto Download vuota; poi ci arriva un file.
    (base / "Musica" / "Download" / "nuovo.mp3").write_bytes(b"")
    musica = next(finestra._figli(nodo))
    finestra.albero.Expand(musica)
    download = _voce(finestra, musica, lambda d: d.get("tipo") == "cartella")
    finestra.albero.Expand(download)
    finestra._seleziona(next(finestra._figli(download)))
    finestra.contatore.aspetta()
    finestra._conti_arrivati()
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "nuovo.mp3"
    assert finestra.albero.GetItemText(download).startswith("Download, 1 file")
    # Aggiorna su Questo PC rifa' tutti i conti.
    finestra.contatore.conti[str(base)] = []
    finestra._aggiorna_ramo(finestra.nodo_pc)
    assert str(base) not in finestra.contatore.conti


def test_cestino_nei_risultati_senza_doppioni(finestra, monkeypatch, tmp_path):
    import questo_pc
    from filtro import Filtro

    cartella = tmp_path / "Musica"
    cartella.mkdir()
    for nome in ("rock a.mp3", "rock b.mp3", "rock c.mp3", "rock d.mp3"):
        (cartella / nome).write_bytes(b"")
    finestra._avvia_ricerca("rock", Filtro("rock"), unita=[str(cartella)])
    finestra._ricerca.aspetta()
    finestra._risultati_arrivati()
    gruppo = finestra._albero_dei_risultati.radice
    while not gruppo.brani:
        gruppo = gruppo.elenco_dei_gruppi[0]
    voce = finestra._apri_fino_al_risultato(gruppo.brani[0])
    ramo = finestra.albero.GetItemParent(voce)
    finestra._seleziona(voce)
    finestra._aggiungi_alla_selezione(finestra.albero.GetNextSibling(voce))
    monkeypatch.setattr(questo_pc, "nel_cestino", lambda _p: True)
    monkeypatch.setattr(finestra, "_conferma", lambda *_a: True)
    finestra._cestina_selezione()
    finestra._aggiorna_risultati()
    assert [b.nome_del_file for b in finestra.risultati.brani] == ["rock c.mp3", "rock d.mp3"]
    assert _etichette(finestra, ramo) == ["rock c.mp3", "rock d.mp3"]
    assert finestra.albero.GetItemText(ramo).endswith(", 2 risultati")
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "rock c.mp3"


def test_stampa_intera_anche_con_poche_righe(finestra):
    finestra.impostazioni["righe_della_console"] = 100
    for i in range(200):
        finestra.scrivi(f"riga {i}")
    _tasto(finestra, codice=wx.WXK_F2)
    for _ in range(5):
        wx.Yield()
    inizio = finestra._posizione_della_console
    testo = finestra.console.GetValue().replace("\r\n", "\n").replace("\r", "\n")
    assert testo[inizio:].startswith("Novità di MeTeOra")


def test_problemi_riconosciuti_anche_nel_pacchetto():
    # Nel pacchetto di PyInstaller i passi hanno solo il nome del file.
    assert modulo._passo_nostro("finestra.py")
    assert not modulo._passo_nostro("random.py")
    avviso = ("Unhandled exception on python-mpv event loop: boom\nTraceback (most recent call last):\n"
        f'  File "{os.path.abspath(modulo.__file__)}", line 12, in _evento\nValueError: boom')
    assert modulo.riga_dell_avviso(avviso) == "Problema interno nel motore: Unhandled exception on python-mpv event loop: boom, in finestra.py alla riga 12, _evento."


def test_un_calcolo_per_voce_per_playlist_e_per_selezione(finestra, monkeypatch):
    nodo, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"))
    pl = finestra.archivio.playlist[0]
    chiamate = {}

    def conta(nome):
        originale = getattr(finestra, nome)

        def contata(*argomenti, **chiavi):
            chiamate[nome] = chiamate.get(nome, 0) + 1
            return originale(*argomenti, **chiavi)

        monkeypatch.setattr(finestra, nome, contata)

    for nome in ("_ha_sottobrani", "_marker_della_voce", "_conto", "_colore_della_selezione"):
        conta(nome)
    # Una voce nuova guarda sottobrani e marker una volta sola.
    finestra._aggiungi_voce(nodo, "brano", pl, pl.brani[0])
    assert chiamate == {"_ha_sottobrani": 1, "_marker_della_voce": 1}
    # Una playlist senza filtro conta i brani una volta sola.
    chiamate.clear()
    finestra._etichetta_della_playlist(pl)
    assert chiamate == {"_conto": 1}
    # Il colore della selezione si calcola una volta per tutte le voci.
    chiamate.clear()
    finestra._imposta_la_selezione(list(finestra._figli(nodo)))
    assert chiamate == {"_colore_della_selezione": 1}


def test_nel_pacchetto_la_libreria_non_e_nostra(monkeypatch):
    # Nel pacchetto anche random e mpv vengono dalla cartella del programma.
    cartella = os.path.dirname(os.path.abspath(modulo.__file__))
    for nome in ("random", "mpv"):
        finto = types.ModuleType(nome)
        finto.__file__ = os.path.join(cartella, nome + ".py")
        monkeypatch.setitem(sys.modules, "finto_" + nome, finto)
        assert not modulo._passo_nostro(nome + ".py")
    # Dai sorgenti una cartella sorella con lo stesso inizio non e' nostra.
    assert not modulo._passo_nostro(os.path.join(cartella + "-lavori", "finestra.py"))
    assert modulo._passo_nostro(os.path.join(cartella, "finestra.py"))


def test_elenco_dei_moduli_in_pari():
    cartella = os.path.dirname(os.path.abspath(modulo.__file__))
    presenti = {os.path.splitext(n)[0] for n in os.listdir(cartella) if n.endswith(".py")}
    assert presenti == set(modulo.MODULI_DI_METEORA)


@pytest.mark.skipif(not os.path.isfile(TURBO_OUTRUN), reason="serve la collezione HVSC")
def test_dopo_canc_il_fuoco_resta_sul_sottobrano(finestra, monkeypatch):
    finestra._aggiungi(None, [TURBO_OUTRUN, os.path.join(r"C:\m", "a.mp3"), os.path.join(r"C:\m", "b.mp3")])
    pl = finestra.archivio.playlist[0]
    nodo, = _playlist_di_prova(finestra)
    sid = _voce_di(finestra, nodo, "Turbo_Outrun.sid")
    finestra.albero.Expand(sid)
    finestra._seleziona(_voce_di(finestra, nodo, "a.mp3"))
    finestra._aggiungi_alla_selezione(_voce_di(finestra, nodo, "b.mp3"))
    # Con Ctrl e le frecce il fuoco va su un sottobrano, fuori dalla selezione.
    finestra._sposta_il_cursore(list(finestra._figli(sid))[3])
    finestra._cancella_selezione()
    assert [b.nome_del_file for b in pl.brani] == ["Turbo_Outrun.sid"]
    assert finestra.albero.GetItemText(finestra._voce_corrente()).startswith("Sottobrano 4 di 12")


def _nell_albero(finestra, codice, maiuscolo=False, ctrl=False):
    evento = wx.KeyEvent(wx.wxEVT_KEY_DOWN)
    evento.SetKeyCode(codice)
    evento.SetShiftDown(maiuscolo)
    evento.SetControlDown(ctrl)
    finestra._tasto_nell_albero(evento)


def _selezionate(finestra):
    return sorted(finestra.albero.GetItemText(v) for v in finestra._voci_selezionate())


def test_maiuscolo_e_ctrl_con_le_frecce_senza_passare_dall_albero(finestra):
    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3", "d.mp3"))
    finestra.albero.SetFocus()
    finestra._seleziona(_voce_di(finestra, rock, "b.mp3"))
    _nell_albero(finestra, wx.WXK_DOWN, maiuscolo=True)
    # Maiuscolo lasciato e ripremuto arriva da solo alla plancia: l'ancora resta.
    _nell_albero(finestra, wx.WXK_SHIFT, maiuscolo=True)
    _nell_albero(finestra, wx.WXK_DOWN, maiuscolo=True)
    assert _selezionate(finestra) == ["b.mp3", "c.mp3", "d.mp3"]
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "d.mp3"
    # Tornando indietro la selezione si restringe verso l'ancora, e la supera.
    for _ in range(3):
        _nell_albero(finestra, wx.WXK_UP, maiuscolo=True)
    assert _selezionate(finestra) == ["a.mp3", "b.mp3"]
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "a.mp3"
    # Ctrl muove solo il fuoco: le selezioni restano, la voce d'arrivo no.
    _nell_albero(finestra, wx.WXK_DOWN, ctrl=True)
    _nell_albero(finestra, wx.WXK_DOWN, ctrl=True)
    assert _selezionate(finestra) == ["a.mp3", "b.mp3"]
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "c.mp3"
    # Dopo Ctrl l'ancora resta, come in Esplora risorse: Maiuscolo con Fine
    # seleziona da b fino in fondo.
    _nell_albero(finestra, wx.WXK_END, maiuscolo=True)
    assert _selezionate(finestra) == sorted(["b.mp3", "c.mp3", "d.mp3", "Nuova playlist", "Importa playlist", "Questo PC", "Questa rete",
        "Indirizzi, brani: 0, totali: 0", "Radio", "Registrazioni", "Apri file", "Statistiche", "Impostazioni"])
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "Impostazioni"
    # Un altro tasto lascia l'ancora: si riparte dalla voce col fuoco.
    _nell_albero(finestra, wx.WXK_LEFT)
    _nell_albero(finestra, wx.WXK_UP, maiuscolo=True)
    assert _selezionate(finestra) == ["Impostazioni", "Statistiche"]


def test_dopo_ctrl_i_comandi_agiscono_sulla_voce_selezionata(finestra, monkeypatch):
    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"))
    pl = finestra.archivio.playlist[0]
    finestra._seleziona(_voce_di(finestra, rock, "a.mp3"))
    _nell_albero(finestra, wx.WXK_DOWN, ctrl=True)
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "b.mp3"
    # Canc toglie a, la voce selezionata, non b che ha solo il fuoco.
    _nell_albero(finestra, wx.WXK_DELETE)
    assert [b.nome_del_file for b in pl.brani] == ["b.mp3", "c.mp3"]


def test_backspace_risale_chiudendo(finestra, suoni_annotati):
    rock, _jazz = _playlist_di_prova(finestra, ("a.mp3", "b.mp3"), ("x.mp3",))
    finestra._seleziona(_voce_di(finestra, rock, "b.mp3"))
    _nell_albero(finestra, wx.WXK_BACK)
    assert finestra._voce_corrente() == rock and not finestra.albero.IsExpanded(rock)
    assert suoni_annotati[-1] == "risali" and _ultima(finestra) == "Chiuso Playlist."
    _nell_albero(finestra, wx.WXK_BACK)
    assert finestra._voce_corrente() == finestra.nodo_playlist and not finestra.albero.IsExpanded(finestra.nodo_playlist)
    # Le due righe sono una sola, riscritta.
    assert sum(r.startswith("Chiuso ") for r in finestra._righe) == 1
    _nell_albero(finestra, wx.WXK_BACK)
    assert _ultima(finestra) == "Sei già al primo livello della plancia."


def test_maiuscolo_backspace_risale_all_antenato(finestra, tmp_path, suoni_annotati):
    # In Questo PC: dal fondo di una cartella annidata all'unita', che resta
    # aperta con i rami dentro di lei chiusi.
    base = tmp_path / "Disco"
    (base / "Musica" / "Album").mkdir(parents=True)
    (base / "Libri").mkdir()
    (base / "Musica" / "Album" / "x.mp3").write_bytes(b"")
    (base / "Libri" / "y.mp3").write_bytes(b"")
    finestra.albero.Expand(finestra.nodo_pc)
    unita = finestra.albero.AppendItem(finestra.nodo_pc, "Disco", data={"tipo": "unita", "percorso": str(base), "caricato": False})
    finestra.albero.SetItemHasChildren(unita, True)
    finestra.albero.Expand(unita)
    musica = _voce(finestra, unita, lambda d: d.get("percorso") == str(base / "Musica"))
    finestra.albero.Expand(musica)
    album = next(finestra._figli(musica))
    finestra.albero.Expand(album)
    finestra._seleziona(next(finestra._figli(album)))
    _nell_albero(finestra, wx.WXK_BACK, maiuscolo=True)
    assert finestra._voce_corrente() == unita and finestra.albero.IsExpanded(unita)
    assert not finestra.albero.IsExpanded(musica) and not finestra.albero.IsExpanded(album)
    assert suoni_annotati[-1] == "risali_all_antenato" and _ultima(finestra) == "Risalito a Disco."
    # Nel ramo Playlist l'antenato e' la playlist.
    rock, = _playlist_di_prova(finestra, ("a.mp3",))
    finestra._seleziona(next(finestra._figli(rock)))
    _nell_albero(finestra, wx.WXK_BACK, maiuscolo=True)
    assert finestra._voce_corrente() == rock and finestra.albero.IsExpanded(rock)
    # Gia' sull'antenato non si sale: si dice, con il suono del limite.
    _nell_albero(finestra, wx.WXK_BACK, maiuscolo=True)
    assert finestra._voce_corrente() == rock
    assert suoni_annotati[-1] == "nessun_altro_brano" and _ultima(finestra) == f"Sei già su {finestra._dati(rock)['playlist'].nome}, non si risale oltre."
    # I Preferiti sono una playlist al primo livello: da un loro brano si va a loro.
    finestra._seleziona(next(finestra._figli(rock)))
    _tasto(finestra, codice=wx.WXK_F4)
    finestra.albero.Expand(finestra.nodo_preferiti)
    finestra._seleziona(next(finestra._figli(finestra.nodo_preferiti)))
    _nell_albero(finestra, wx.WXK_BACK, maiuscolo=True)
    assert finestra._voce_corrente() == finestra.nodo_preferiti and finestra.albero.IsExpanded(finestra.nodo_preferiti)
    assert suoni_annotati[-1] == "risali_all_antenato"
    finestra._seleziona(finestra.nodo_pc)
    _nell_albero(finestra, wx.WXK_BACK, maiuscolo=True)
    assert _ultima(finestra) == "Sei già al primo livello della plancia."


def _in_pausa_a(finestra, secondi):
    finestra.motore.vai_a(secondi)
    assert _aspetta(lambda: abs((finestra.motore.posizione or -1) - secondi) < 0.002)


def test_marker_t_r_y_e_le_varianti_con_maiuscolo(finestra, monkeypatch, suoni_annotati, tmp_path):
    brano = tmp_path / "canzone.wav"
    _wav(brano, secondi=5)
    finestra._aggiungi(None, [str(brano)])
    pl = finestra.archivio.playlist[0]
    finestra._suona(pl, pl.brani[0])
    finestra.motore.pausa(True)
    assert _aspetta(lambda: finestra.motore.posizione is not None)
    _in_pausa_a(finestra, 1.0)
    assert _premi(finestra, "t") == "Marker M1 a 0:01."
    assert suoni_annotati[-1] == "marker_messo"
    _in_pausa_a(finestra, 3.25)
    assert _premi(finestra, "t") == "Marker M2 a 0:03.250."
    # Il brano nella plancia dice quanti marker ha, e li mostra aperto.
    nodo = finestra._nodo_della_playlist(pl)
    finestra.albero.Expand(finestra.nodo_playlist)
    finestra.albero.Expand(nodo)
    voce = next(finestra._figli(nodo))
    assert finestra.albero.GetItemText(voce).startswith("canzone.wav, 0:05, 2 marker")
    finestra.albero.Expand(voce)
    assert _etichette(finestra, voce) == ["M1, 0:01", "M2, 0:03.250"]
    # R va al marker prima e porta li' il fuoco della plancia; Y a quello dopo.
    assert _premi(finestra, "y", ctrl=True) == "M1, 0:01."
    assert suoni_annotati[-1] == "marker_indietro"
    assert _aspetta(lambda: abs((finestra.motore.posizione or -1) - 1.0) < 0.002)
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "M1, 0:01"
    assert _premi(finestra, "y", ctrl=True) == "È il primo marker."
    # T sul marker lo rinomina.
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("Intro"))
    assert _premi(finestra, "t") == "Il marker M1, a 0:01, ora si chiama Intro."
    assert suoni_annotati[-1] == "marker_rinominato"
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "Intro, 0:01"
    assert _premi(finestra, "y", maiuscolo=True) == "M2, 0:03.250."
    assert _premi(finestra, "y", maiuscolo=True) == "È l'ultimo marker."
    # Invio sul marker lo rinomina, Canc lo elimina.
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("Ritornello"))
    evento = wx.TreeEvent(wx.wxEVT_TREE_ITEM_ACTIVATED, finestra.albero, finestra._voce_corrente())
    finestra._invio(evento)
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "Ritornello, 0:03.250"
    _nell_albero(finestra, wx.WXK_DELETE)
    assert _ultima(finestra) == "Eliminato il marker Ritornello, a 0:03.250."
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "Intro, 0:01"
    # Le varianti con Maiuscolo. Restano Intro a 1 secondo e due marker
    # nuovi; il nome automatico riparte dal numero piu' alto rimasto.
    for t in (2.5, 4.0):
        _in_pausa_a(finestra, t)
        _premi(finestra, "t")
    assert [m["nome"] for m in finestra.marcatori.elenco(finestra._contesto_dei_marker("")[0])] == ["Intro", "M1", "M2"]
    # Fermi su M1: Maiuscolo con R e con Y tolgono gli altri, ma non lui.
    _in_pausa_a(finestra, 2.5)
    assert _premi(finestra, "t", ctrl=True) == "Tolto 1 marker prima di 0:02.500."
    assert suoni_annotati[-1] == "marker_tolti_prima"
    assert _premi(finestra, "t", ctrl=True, maiuscolo=True) == "Tolto 1 marker dopo 0:02.500."
    assert suoni_annotati[-1] == "marker_tolti_dopo"
    assert _premi(finestra, "t", ctrl=True, maiuscolo=True) == "Non ci sono marker da togliere dopo 0:02.500."
    assert [m["nome"] for m in finestra.marcatori.elenco(finestra._contesto_dei_marker("")[0])] == ["M1"]
    # Maiuscolo con T li toglie tutti, anche quello su cui si e'.
    assert _premi(finestra, "t", maiuscolo=True) == "Tolto 1 marker in tutto il brano."
    assert suoni_annotati[-1] == "marker_tolti_tutti"
    etichetta = finestra.albero.GetItemText(next(finestra._figli(finestra._nodo_della_playlist(pl))))
    assert etichetta.startswith("canzone.wav, 0:05") and "marker" not in etichetta
    # Il file dei marker si salva.
    from marcatori import Marcatori

    salvati = Marcatori(finestra.marcatori.percorso)
    salvati.carica()
    assert not salvati.voci


def test_marker_condivisi_dalle_copie_identiche(finestra, tmp_path):
    import shutil

    prima = tmp_path / "uno" / "canzone.wav"
    seconda = tmp_path / "due" / "canzone.wav"
    prima.parent.mkdir()
    seconda.parent.mkdir()
    _wav(prima, secondi=3)
    shutil.copy(prima, seconda)
    finestra._aggiungi(None, [str(prima)])
    finestra._aggiungi(None, [str(seconda)])
    uno, due = finestra.archivio.playlist
    finestra._suona(uno, uno.brani[0])
    finestra.motore.pausa(True)
    assert _aspetta(lambda: finestra.motore.posizione is not None)
    _in_pausa_a(finestra, 1.5)
    _premi(finestra, "t")
    # La seconda copia, in un'altra playlist e in un'altra cartella, ha lo stesso marker.
    finestra.schedario.leggi_subito(str(seconda))
    finestra.albero.Expand(finestra.nodo_playlist)
    nodo = finestra._nodo_della_playlist(due)
    finestra.albero.Expand(nodo)
    voce = next(finestra._figli(nodo))
    assert finestra.albero.GetItemText(voce).endswith("1 marker")
    finestra.albero.Expand(voce)
    assert _etichette(finestra, voce) == ["M1, 0:01.500"]


def _brano_con_marker(finestra, tmp_path, tempi, secondi=6, nome="canzone.wav"):
    """Una playlist con un WAV e i suoi marker, il brano in pausa e aperto nella plancia."""
    brano = tmp_path / nome
    _wav(brano, secondi=secondi)
    finestra._aggiungi(None, [str(brano)])
    pl = finestra.archivio.playlist[-1]
    finestra._suona(pl, pl.brani[0])
    finestra.motore.pausa(True)
    assert _aspetta(lambda: finestra.motore.posizione is not None)
    for t in tempi:
        _in_pausa_a(finestra, t)
        _premi(finestra, "t")
    finestra.albero.Expand(finestra.nodo_playlist)
    nodo = finestra._nodo_della_playlist(pl)
    finestra.albero.Expand(nodo)
    voce = next(finestra._figli(nodo))
    finestra.albero.Expand(voce)
    return pl, voce


def test_marker_correzioni_della_revisione(finestra, tmp_path, suoni_annotati):
    # Un'altra playlist aperta, che Canc sui marker non deve chiudere.
    finestra._aggiungi(None, [os.path.join(r"C:\m", "altro.mp3")])
    _pl, voce = _brano_con_marker(finestra, tmp_path, (1.0, 2.0, 3.0))
    altro = finestra._nodo_della_playlist(finestra.archivio.playlist[0])
    finestra.albero.Expand(altro)
    marker = list(finestra._figli(voce))
    # Ai capi, fuori da un marker, il messaggio dice com'e'.
    _in_pausa_a(finestra, 0.5)
    assert _premi(finestra, "y", ctrl=True) == "Prima di qui non ci sono marker."
    _in_pausa_a(finestra, 4.0)
    assert _premi(finestra, "y", maiuscolo=True) == "Dopo di qui non ci sono marker."
    # X su un marker fa come sul suo brano: in pausa lo riprende dal punto.
    finestra._seleziona(marker[2])
    _tasto(finestra, "x")
    assert not finestra.motore.in_pausa and suoni_annotati[-1] == "ripresa"
    # E mentre suona lo fa ripartire da capo.
    _tasto(finestra, "x")
    assert suoni_annotati[-1] == "da_capo"
    assert _aspetta(lambda: (finestra.motore.posizione or 9) < 1.0)
    finestra.motore.pausa(True)
    # Ctrl porta il fuoco su M2, Canc elimina M1 selezionato: il fuoco resta su M2.
    finestra._seleziona(marker[0])
    _nell_albero(finestra, wx.WXK_DOWN, ctrl=True)
    _nell_albero(finestra, wx.WXK_DELETE)
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "M2, 0:02"
    # Canc sui due marker rimasti: l'altra playlist resta aperta, il fuoco va sul brano.
    rimasti = list(finestra._figli(voce))
    finestra._seleziona(rimasti[0])
    finestra._aggiungi_alla_selezione(rimasti[1])
    finestra._cancella_selezione()
    assert _ultima(finestra) == "Eliminati 2 marker."
    assert finestra.albero.IsExpanded(altro)
    assert finestra._voce_corrente() == voce
    # Senza brano in corso, i messaggi dicono cosa fare; da fermi, con un
    # brano corrente, R lo ricaricherebbe in pausa (issue 39), e allora la
    # coda si svuota.
    finestra.motore.stop()
    finestra.coda.imposta(None, None)
    assert _premi(finestra, "y", ctrl=True).startswith("Non sta suonando niente: Ctrl con Y e Maiuscolo con Y saltano")
    assert _premi(finestra, "t", maiuscolo=True).endswith("si tolgono con Canc sulla loro voce nella plancia.")


def test_r_mentre_suona_va_oltre_il_marker_appena_raggiunto(finestra, tmp_path):
    _brano_con_marker(finestra, tmp_path, (2.0, 5.0), secondi=12)
    _in_pausa_a(finestra, 8.0)
    finestra.motore.pausa(False)
    assert _premi(finestra, "y", ctrl=True) == "M2, 0:05."
    assert _aspetta(lambda: (finestra.motore.posizione or 0) > 5.2)
    assert _premi(finestra, "y", ctrl=True) == "M1, 0:02."
    finestra.motore.pausa(True)


def test_copia_aperta_prima_della_scheda_diventa_un_ramo(finestra, monkeypatch, tmp_path):
    import shutil

    (tmp_path / "due").mkdir()
    _brano_con_marker(finestra, tmp_path, (1.0,), secondi=3)
    copia = tmp_path / "due" / "canzone.wav"
    shutil.copy(tmp_path / "canzone.wav", copia)
    # Lo schedario non ha ancora letto la copia quando la plancia la mostra.
    monkeypatch.setattr(finestra.schedario, "chiedi", lambda _percorsi: None)
    finestra._aggiungi(None, [str(copia)])
    nodo = finestra._nodo_della_playlist(finestra.archivio.playlist[-1])
    finestra.albero.Expand(nodo)
    voce = next(finestra._figli(nodo))
    assert not finestra.albero.ItemHasChildren(voce)
    finestra.schedario.leggi_subito(str(copia))
    finestra._schede_arrivate()
    assert finestra.albero.ItemHasChildren(voce) and finestra.albero.GetItemText(voce).endswith("1 marker")
    finestra.albero.Expand(voce)
    assert _etichette(finestra, voce) == ["M1, 0:01"]


def test_le_cifre_e_j_k_non_aprono_i_marker(finestra, monkeypatch, tmp_path):
    pl, voce = _brano_con_marker(finestra, tmp_path, (1.0,), secondi=3)
    finestra.motore.stop()
    finestra.albero.Collapse(voce)
    finestra.albero.Collapse(finestra._nodo_della_playlist(pl))
    _finto_motore(finestra, monkeypatch)
    finestra._seleziona(finestra.nodo_pc)
    _tasto(finestra, "1")
    nodo = finestra._nodo_della_playlist(pl)
    assert finestra.albero.IsExpanded(nodo)
    assert not finestra.albero.IsExpanded(next(finestra._figli(nodo)))


@pytest.mark.skipif(not os.path.isfile(TURBO_OUTRUN), reason="serve la collezione HVSC")
def test_sid_fuori_dalla_collezione_usa_il_percorso(finestra, tmp_path):
    import shutil

    durata, numero = finestra._durata_dei_marker(TURBO_OUTRUN, 1)
    assert durata == 475.0 and numero == 1
    copia = tmp_path / "Turbo_Outrun.sid"
    shutil.copy(TURBO_OUTRUN, copia)
    # Fuori dal database la durata non si sa: i tre minuti predefiniti non valgono.
    assert finestra._durata_dei_marker(str(copia), 1) == (None, 1)
    assert finestra._chiave_dei_marker(str(copia), 1).startswith("percorso|")


def test_marker_non_salvati_si_salvano_all_uscita(app, tmp_path):
    from finestra import Finestra
    from marcatori import Marcatori

    f = Finestra(ao="null", cartella_dati=str(tmp_path))
    try:
        f.marcatori.aggiungi("a.mp3|1.000", 0.5, r"C:\a.mp3", 1.0)
        assert f.marcatori.modificato
        f.Close(force=True)
    finally:
        f.Destroy()
    salvati = Marcatori(str(tmp_path / modulo.FILE_MARCATORI))
    salvati.carica()
    assert [m["nome"] for m in salvati.elenco("a.mp3|1.000")] == ["M1"]


def test_maiuscolo_con_le_cifre_va_ai_primi_dieci_marker(finestra, tmp_path, suoni_annotati):
    pl, voce = _brano_con_marker(finestra, tmp_path, (1.0, 2.0, 3.0))
    finestra._seleziona(voce)
    # Maiuscolo con 2, come lo da' Windows con la cifra.
    assert _premi(finestra, "2", maiuscolo=True) == "M2, 0:02."
    assert _aspetta(lambda: abs((finestra.motore.posizione or -1) - 2.0) < 0.05)
    # Il fuoco resta sul brano: X lo fa ancora ripartire da capo.
    assert finestra._voce_corrente() == voce
    _tasto(finestra, "x")
    assert suoni_annotati[-1] == "da_capo"
    assert _aspetta(lambda: (finestra.motore.posizione or 9) < 1.0)
    finestra.motore.pausa(True)
    # Maiuscolo con 3, come lo da' con il segno della tastiera italiana.
    assert _premi(finestra, "£", maiuscolo=True) == "M3, 0:03."
    finestra.motore.pausa(True)
    assert _premi(finestra, "5", maiuscolo=True) == "Non c'è il marker 5: canzone.wav ne ha 3."
    assert suoni_annotati[-1] == "nessun_altro_brano"
    # Il brano fermo riparte dal marker.
    finestra.motore.stop()
    finestra._seleziona(voce)
    _tasto(finestra, "!", maiuscolo=True)
    assert finestra.motore.in_corso == pl.brani[0].percorso
    assert _aspetta(lambda: abs((finestra.motore.posizione or -1) - 1.0) < 0.05)
    finestra.motore.pausa(True)
    finestra._seleziona(finestra.nodo_pc)
    assert _premi(finestra, "1", maiuscolo=True).startswith("Maiuscolo con le cifre va ai marker del brano su cui sta la plancia")


def test_maiuscolo_con_le_cifre_resta_sulla_copia_della_plancia(finestra, tmp_path):
    pl, _voce_in_playlist = _brano_con_marker(finestra, tmp_path, (1.0, 2.0, 3.0))
    # Lo stesso file nei Preferiti, mentre suona dalla playlist.
    finestra._ai_preferiti(pl.brani[0])
    finestra.albero.Expand(finestra.nodo_preferiti)
    preferito = next(finestra._figli(finestra.nodo_preferiti))
    finestra._seleziona(preferito)
    assert _premi(finestra, "3", maiuscolo=True) == "M3, 0:03."
    finestra.motore.pausa(True)
    assert finestra._voce_corrente() == preferito
    # Con il brano fermo la console dice anche da quale marker parte.
    finestra.motore.stop()
    finestra._seleziona(preferito)
    _tasto(finestra, "1", maiuscolo=True)
    assert _ultima(finestra) == "Dal marker M1, 0:01."
    finestra.motore.pausa(True)


def test_frecce_aprono_e_chiudono_i_rami_con_un_suono(finestra, suoni_annotati):
    finestra._aggiungi(None, [os.path.join(r"C:\m", "a.mp3")])
    finestra.albero.Expand(finestra.nodo_playlist)
    nodo = next(finestra._figli(finestra.nodo_playlist))
    suoni_annotati.clear()
    # La freccia vale finche' dura la sua pressione; i comandi non suonano.
    _nell_albero(finestra, wx.WXK_RIGHT)
    assert finestra._freccia_nell_albero
    finestra.albero.Expand(nodo)
    assert suoni_annotati == ["ramo_aperto"]
    finestra.albero.Collapse(nodo)
    assert suoni_annotati == ["ramo_aperto", "ramo_chiuso"]
    wx.Yield()
    assert not finestra._freccia_nell_albero
    finestra.albero.Expand(nodo)
    finestra.albero.Collapse(nodo)
    assert suoni_annotati == ["ramo_aperto", "ramo_chiuso"]


def test_beep_del_livello_quando_cambia_livello(finestra, livelli_annotati):
    import suoni

    assert round(suoni.frequenza_del_livello(1), 2) == 261.63
    assert round(suoni.frequenza_del_livello(5), 2) == 523.25
    finestra._aggiungi(None, [os.path.join(r"C:\m", "a.mp3")])
    finestra.albero.Expand(finestra.nodo_playlist)
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo)
    # Un tasto che porta il fuoco dal secondo al terzo livello suona il terzo.
    finestra._seleziona(nodo)
    _nell_albero(finestra, wx.WXK_DOWN)
    finestra._seleziona(next(finestra._figli(nodo)))
    wx.Yield()
    assert livelli_annotati == [3]
    # Restando allo stesso livello, niente beep.
    _nell_albero(finestra, wx.WXK_DOWN)
    wx.Yield()
    assert livelli_annotati == [3]
    # Backspace risale al secondo livello.
    _nell_albero(finestra, wx.WXK_BACK)
    wx.Yield()
    assert livelli_annotati == [3, 2]


def test_beep_del_livello_dopo_dialoghi_comandi_e_non_dalla_console(finestra, monkeypatch, tmp_path, livelli_annotati):
    import questo_pc
    import suoni

    assert suoni.frequenza_del_livello(30) == suoni.frequenza_del_livello(17)
    for nome in ("a.mp3", "b.mp3"):
        (tmp_path / nome).write_bytes(b"")
    finestra._aggiungi(None, [str(tmp_path / "a.mp3")])
    finestra._aggiungi(None, [str(tmp_path / "b.mp3")])
    finestra.albero.Expand(finestra.nodo_playlist)
    prima, seconda = (finestra._nodo_della_playlist(pl) for pl in finestra.archivio.playlist)
    finestra.albero.Expand(prima)
    finestra.albero.Expand(seconda)
    # Un tasto che apre una conferma: il livello si guarda quando ha finito.
    monkeypatch.setattr(finestra, "_conferma", lambda *_a: True)
    monkeypatch.setattr(questo_pc, "nel_cestino", lambda _p: True)
    finestra._seleziona(next(finestra._figli(prima)))
    _nell_albero(finestra, wx.WXK_DELETE, maiuscolo=True)
    assert livelli_annotati == [2]
    # Un comando della finestra, Ctrl con F9, dal brano alla sua playlist. La
    # cancellazione ha ricostruito il ramo Playlist: le voci si riprendono.
    seconda = finestra._nodo_della_playlist(finestra.archivio.playlist[1])
    finestra.albero.Expand(seconda)
    finestra._seleziona(next(finestra._figli(seconda)))
    _tasto(finestra, codice=wx.WXK_F9, ctrl=True)
    assert livelli_annotati == [2, 2]
    # Dalla console il livello della plancia non suona.
    finestra.albero.Expand(seconda)
    finestra._seleziona(next(finestra._figli(seconda)))
    finestra.console.SetFocus()
    wx.Yield()
    _tasto(finestra, codice=wx.WXK_F9, ctrl=True)
    assert livelli_annotati == [2, 2]


def test_maiuscolo_con_le_cifre_dal_marker_col_fuoco(finestra, tmp_path):
    _pl, voce = _brano_con_marker(finestra, tmp_path, (1.0, 2.0, 3.0))
    marker = list(finestra._figli(voce))
    finestra._seleziona(marker[0])
    assert _premi(finestra, "3", maiuscolo=True) == "M3, 0:03."
    assert finestra._voce_corrente() == marker[0]
    finestra.motore.pausa(True)


def _beep_rimandato(finestra, monkeypatch, ritardi):
    """Il suono del comando dura ancora per i ritardi dati, e il fuoco e'
    dove dice la lista fuoco: sul desktop nascosto la finestra non e'
    attiva, e FindFocus non troverebbe la plancia."""
    import suoni

    monkeypatch.setattr(suoni, "attesa", lambda: ritardi.pop(0) if ritardi else 0.0)

    # Senza il ciclo della finestra i timer di wx non scattano: allo scadere
    # la funzione arriva con CallAfter, che wx.Yield esegue.
    def piu_tardi(millesimi, funzione, *argomenti):
        def scadenza():
            time.sleep(millesimi / 1000)
            wx.CallAfter(funzione, *argomenti)

        threading.Thread(target=scadenza, daemon=True).start()

    monkeypatch.setattr(wx, "CallLater", piu_tardi)
    fuoco = [finestra.albero]
    monkeypatch.setattr(wx.Window, "FindFocus", staticmethod(lambda: fuoco[0]))
    return fuoco


def test_beep_del_livello_aspetta_il_suono_del_comando(finestra, monkeypatch, livelli_annotati):
    rock, = _playlist_di_prova(finestra, ("a.mp3",))
    finestra._seleziona(next(finestra._figli(rock)))
    # Il suono di Backspace dura ancora: il beep arriva dopo, non sopra.
    _beep_rimandato(finestra, monkeypatch, [0.1])
    _nell_albero(finestra, wx.WXK_BACK)
    assert livelli_annotati == []
    assert _aspetta(lambda: livelli_annotati == [2])


def test_beep_rimandato_senza_un_filo(finestra, monkeypatch, livelli_annotati):
    # L'attesa e' quella di _dopo_il_suono, non un filo per ogni cambio.
    def vietato(*_a, **_k):
        raise AssertionError("un filo per il beep")

    monkeypatch.setattr(threading, "Timer", vietato)
    rock, = _playlist_di_prova(finestra, ("a.mp3",))
    finestra._seleziona(next(finestra._figli(rock)))
    _beep_rimandato(finestra, monkeypatch, [0.1])
    with contextlib.suppress(AssertionError):
        _nell_albero(finestra, wx.WXK_BACK)
    assert _aspetta(lambda: livelli_annotati == [2])


def test_beep_rimandato_superato_dal_tasto_dopo_tace(finestra, monkeypatch, livelli_annotati):
    rock, = _playlist_di_prova(finestra, ("a.mp3",))
    finestra._seleziona(next(finestra._figli(rock)))
    # Due Backspace di fila, mentre suona ancora il primo: il beep del
    # livello intermedio non arriva sopra il secondo suono, tace.
    _beep_rimandato(finestra, monkeypatch, [0.1, 0.1, 0.1])
    _nell_albero(finestra, wx.WXK_BACK)
    _nell_albero(finestra, wx.WXK_BACK)
    assert _aspetta(lambda: livelli_annotati == [1])
    _aspetta(lambda: False, secondi=0.4)
    assert livelli_annotati == [1]


def test_beep_rimandato_tace_se_il_fuoco_lascia_la_plancia(finestra, monkeypatch, livelli_annotati):
    rock, = _playlist_di_prova(finestra, ("a.mp3",))
    finestra._seleziona(next(finestra._figli(rock)))
    fuoco = _beep_rimandato(finestra, monkeypatch, [0.1])
    _nell_albero(finestra, wx.WXK_BACK)
    # Mentre il beep aspetta si apre un dialogo, che prende il fuoco.
    fuoco[0] = None
    _aspetta(lambda: False, secondi=0.4)
    assert livelli_annotati == []


# La finestra delle impostazioni, 1.51.0.

AUTOMATICA = {"indice": 18, "dispositivo": "Altoparlanti (Realtek(R) Audio)", "interfaccia": "Windows WASAPI", "breve": "WASAPI", "latenza": 3.0,
    "esclusiva": False}
ASIO = {"indice": 16, "dispositivo": "Realtek ASIO", "interfaccia": "ASIO", "breve": "ASIO", "latenza": 23.219954648526077, "esclusiva": True}


class _CampoFinto:
    """Il campo di una voce delle impostazioni, che risponde da solo: una
    risposta per ogni apertura, None per Annulla. Annota titolo, testo di
    partenza e istruzioni di ogni apertura, e sa se e' aperto."""

    def __init__(self, *risposte):
        self.risposte = list(risposte)
        self.aperture = []
        self.aperto = False

    def __call__(self, genitore, titolo, testo, istruzioni):
        self.aperture.append({"titolo": titolo, "testo": testo, "istruzioni": list(istruzioni)})
        self.risposta = self.risposte.pop(0)
        return self

    def __enter__(self):
        self.aperto = True
        return self

    def __exit__(self, *_a):
        self.aperto = False
        return False

    def ShowModal(self):
        return wx.ID_CANCEL if self.risposta is None else wx.ID_OK

    @property
    def testo(self):
        return self.risposta


class _ListaFinta:
    """La finestra delle impostazioni, che annota le righe riscritte e se il
    campo era ancora aperto quando e' successo."""

    def __init__(self, campo=None):
        self.campo = campo
        self.righe = {}
        self.a_campo_aperto = []

    def aggiorna(self, chiave, testo):
        self.righe[chiave] = testo
        self.a_campo_aperto.append(bool(self.campo and self.campo.aperto))

    def IsShown(self):
        return True


def _cambia(finestra, monkeypatch, chiave, *risposte):
    """Cambia una voce delle impostazioni scrivendo le risposte nel campo."""
    campo = _CampoFinto(*risposte)
    monkeypatch.setattr(modulo, "FinestraFiltro", campo)
    lista = _ListaFinta(campo)
    finestra._cambia_impostazione(chiave, lista)
    return campo, lista


def _salvate(finestra):
    from impostazioni import Impostazioni

    salvate = Impostazioni(finestra.impostazioni.percorso)
    salvate.carica()
    return salvate


def test_il_piu_apre_le_impostazioni(finestra, monkeypatch, suoni_annotati):
    # Il piu', da solo, da tutta la finestra (Gabriele, 2.6.0).
    aperte = []

    class Finta:
        def __init__(self, genitore, voci, al_cambio):
            aperte.append(genitore)

        def __enter__(self):
            return self

        def __exit__(self, *_a):
            return False

        def ShowModal(self):
            return wx.ID_CANCEL

    monkeypatch.setattr(modulo, "FinestraImpostazioni", Finta)
    _tasto(finestra, "+")
    assert aperte == [finestra] and suoni_annotati[-1] == "impostazioni"


def test_impostazioni_si_aprono_con_le_loro_voci(finestra, monkeypatch, suoni_annotati):
    monkeypatch.setattr(modulo.schede_audio, "in_uso", lambda elenco=None: AUTOMATICA)
    _midi_finti(finestra, monkeypatch, presente=False)
    aperte = []

    class Finta:
        def __init__(self, genitore, voci, al_cambio):
            aperte.append((genitore, voci, al_cambio))

        def __enter__(self):
            return self

        def __exit__(self, *_a):
            return False

        def ShowModal(self):
            return wx.ID_CANCEL

    monkeypatch.setattr(modulo, "FinestraImpostazioni", Finta)
    voce = _voce(finestra, finestra.albero.GetRootItem(), lambda d: d.get("comando") == "impostazioni")
    finestra._seleziona(voce)
    finestra._invio(wx.TreeEvent(wx.wxEVT_TREE_ITEM_ACTIVATED, finestra.albero, voce))
    assert suoni_annotati[-1] == "impostazioni"
    genitore, voci, al_cambio = aperte[0]
    assert genitore is finestra and al_cambio == finestra._cambia_impostazione
    assert voci == [
        ("volume", "Volume della musica: 100"),
        ("passo_volume", "Passo del volume: 5"),
        ("volume_effetti", "Volume degli effetti: 50%"),
        ("replaygain", "Volume uniforme (ReplayGain): spento"),
        ("scheda_audio", "Scheda audio: Automatica (Altoparlanti (Realtek(R) Audio), WASAPI)"),
        ("scheda_effetti", "Scheda degli effetti: la stessa della musica"),
        ("passo_indietro", "Salto indietro di Ctrl+Q: 10 secondi"),
        ("passo_avanti", "Salto avanti di Maiuscolo+Q: 10 secondi"),
        ("velocita", "Velocità: 1"),
        ("tono", "Tono: 0 semitoni"),
        ("bande", "Equalizzatore: piatto, tutte le bande a 0 dB"),
        ("dissolvenza", "Dissolvenza: spenta, 4 secondi"),
        ("casuale", "Riproduzione casuale (Ctrl+N, Maiuscolo+N): no"),
        ("modello_casuale", "Modello della riproduzione casuale: una volta per brano, poi ricomincia"),
        ("ripetizione", "Ripetizione (Maiuscolo+V): spenta"),
        ("video", "Video (Ctrl+F1, Maiuscolo+F1): no"),
        ("sottotitoli", "Sottotitoli letti (D): no"),
        ("sintesi", "Sintesi di sottotitoli e karaoke: automatica, adesso NVDA"),
        ("destinazione", "Dove vanno sottotitoli e karaoke: alla sintesi e al braille"),
        ("console_letta", "Lettura della console: spenta"),
        ("karaoke", "Testo del karaoke: per riga"),
        ("anticipo_karaoke", "Anticipo del karaoke: 0 ms"),
        ("altezza_karaoke", "Dimensione del karaoke a tutto schermo: la riga da cantare alta il 10% dello schermo"),
        ("colore_karaoke", "Colore della riga da cantare: automatico, quello che risalta di più sullo sfondo della console"),
        ("celle_braille", "Celle della barra braille: 0, il testo intero"),
        ("lettura_minima", "Tempo minimo di lettura in braille: 2000 ms"),
        ("banco_midi", "Banco dei suoni MIDI: nessuno, si sceglie al primo MIDI"),
        ("componenti", "Componenti aggiuntivi: nessuno installato, 6 disponibili"),
        ("formato_registrazioni", "Formato e qualità delle registrazioni: MP3 a 128 kbps, canali della sorgente"),
        ("cartella_registrazioni", f"Cartella delle registrazioni: Registrazioni, accanto ai dati di MeTeOra: {modulo.registrazioni.cartella()}"),
        ("apri_cartella_registrazioni", "Vai alla cartella delle registrazioni: la apre in Esplora risorse, come Ctrl e Alt con R"),
        ("insegui", "Inseguimento della plancia (Ctrl+F8, Maiuscolo+F8): no"),
        ("ripresa_oltre", "Punto lasciato dei file lunghi: oltre 10 minuti"),
        ("lingua", "Lingua: italiano"),
        ("caratteri", "Dimensioni dei caratteri: quelle di Windows"),
        ("colori_testo", "Colori dei caratteri: quelli di Windows"),
        ("colori_sfondo", "Colori dello sfondo: quelli di Windows"),
        ("barra_dei_comandi", "Barra dei comandi per il mouse: sì"),
        ("stato_della_selezione", "Stato della selezione per lo screen reader: sì"),
        ("righe_della_console", "Righe della console: 2000"),
        ("salva_console", "Salva console: scrive la console in un file di testo"),
        ("marcatori", "Marcatori: nessuno"),
        ("importa_marcatori", "Importa marcatori: da un file esportato da MeTeOra"),
        ("associazioni", "Associazioni dei formati: solo dal programma compilato"),
        ("impressi", "Sottotitoli impressi: letti al volo, mentre il video suona, con circa mezzo secondo di ritardo"),
        ("dona", "Dona per questo progetto: offri un caffè all'autore, con PayPal"),
        ("entra_al_pub", "Entra al PUB (gruppo di supporto): prepara la mail che ti iscrive alla lista di supporto"),
        ("chiedi_aiuto_al_pub", "Chiedi aiuto al PUB: prepara una mail alla lista, con la tua domanda e le informazioni del computer"),
    ]


def test_impostazioni_nella_finestra_vera(finestra, monkeypatch):
    """Invio sulla lista vera apre il campo, e la riga cambia prima che il campo si chiuda."""
    monkeypatch.setattr(modulo.schede_audio, "in_uso", lambda elenco=None: None)
    dialogo = modulo.FinestraImpostazioni(finestra, finestra._voci_delle_impostazioni(), finestra._cambia_impostazione)
    try:
        assert dialogo.lista.GetString(3) == "Volume uniforme (ReplayGain): spento"
        assert dialogo.lista.GetString(4) == "Scheda audio: Automatica"
        campo = _CampoFinto("7")
        monkeypatch.setattr(modulo, "FinestraFiltro", campo)
        dialogo.lista.SetSelection(1)
        evento = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
        evento.SetKeyCode(wx.WXK_RETURN)
        evento.SetEventObject(dialogo.lista)
        dialogo._tasto(evento)
        assert dialogo.lista.GetString(1) == "Passo del volume: 7"
        assert dialogo.lista.GetSelection() == 1
        assert campo.aperture[0]["titolo"] == "Passo del volume"
    finally:
        dialogo.Destroy()


def test_impostazioni_valori_buoni_corretti_e_sbagliati(finestra, monkeypatch, suoni_annotati):
    # Un valore sbagliato riapre il campo con l'errore in testa al titolo e il
    # testo scritto; uno oltre il limite si corregge, e la console lo dice.
    campo, lista = _cambia(finestra, monkeypatch, "passo_volume", " x ", "70")
    errore = "Passo del volume: x non è un numero; scrivi un numero intero da 1 a 50."
    assert [a["titolo"] for a in campo.aperture] == ["Passo del volume", f"{errore} Passo del volume"]
    assert [a["testo"] for a in campo.aperture] == ["5", "x"]
    istruzioni = campo.aperture[0]["istruzioni"]
    assert "Adesso è 5." in istruzioni and istruzioni[-1] == modulo.REGOLA_DEL_DOLLARO
    assert finestra.impostazioni["passo_volume"] == 50 and _salvate(finestra)["passo_volume"] == 50
    assert suoni_annotati[-4:] == ["domanda", "errore", "domanda", "impostazione_cambiata"]
    assert _senza_ora(finestra._righe[-2]) == errore
    assert _ultima(finestra) == "Ctrl con M e Maiuscolo con M ora cambiano il volume di 50. Passo del volume: 70 è oltre il massimo, ho messo 50."
    # La riga della lista si riscrive mentre il campo e' ancora li'.
    assert lista.righe == {"passo_volume": "Passo del volume: 50"} and lista.a_campo_aperto == [True]
    # Annulla non cambia niente.
    _campo, lista = _cambia(finestra, monkeypatch, "passo_volume", None)
    assert _ultima(finestra) == "Passo del volume non cambiato." and finestra.impostazioni["passo_volume"] == 50 and not lista.righe
    # Il volume della musica vale subito, e si salva subito.
    _cambia(finestra, monkeypatch, "volume", "150")
    assert finestra.motore.volume == 150 and _salvate(finestra)["volume"] == 150
    assert _ultima(finestra) == "Il volume della musica ora è 150, amplificato oltre il 100."
    campo, lista = _cambia(finestra, monkeypatch, "volume_effetti", "35%")
    assert campo.aperture[0]["testo"] == "50"
    assert finestra.impostazioni["volume_effetti"] == 0.35 and lista.righe["volume_effetti"] == "Volume degli effetti: 35%"
    assert _ultima(finestra) == "Gli effetti sonori ora suonano al 35%."
    # I salti di Q ed E, anche con la virgola, almeno di un decimo.
    _campo, lista = _cambia(finestra, monkeypatch, "passo_indietro", "2,5")
    assert finestra.impostazioni["passo_indietro"] == 2.5 and lista.righe["passo_indietro"] == "Salto indietro di Ctrl+Q: 2.5 secondi"
    _cambia(finestra, monkeypatch, "passo_avanti", "0.05")
    assert finestra.impostazioni["passo_avanti"] == 0.1
    assert _ultima(finestra) == "Il salto avanti ora è di 0.1 secondi. Salto avanti di Maiuscolo+Q: 0.05 è sotto il minimo, ho messo 0.1."
    campo, _lista = _cambia(finestra, monkeypatch, "passo_indietro", "1:30")
    assert campo.aperture[0]["testo"] == "2.5" and finestra.impostazioni["passo_indietro"] == 90
    salvate = _salvate(finestra)
    assert (salvate["volume_effetti"], salvate["passo_indietro"], salvate["passo_avanti"]) == (0.35, 90, 0.1)


def test_impostazioni_inseguimento(finestra, monkeypatch, suoni_annotati):
    inseguiti = []
    monkeypatch.setattr(finestra, "_insegui", lambda: inseguiti.append(True))
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda _self: r"C:\m\a.mp3"))
    campo, lista = _cambia(finestra, monkeypatch, "insegui", "forse", "Sì")
    assert [a["testo"] for a in campo.aperture] == ["no", "forse"]
    assert campo.aperture[1]["titolo"].startswith("Inseguimento della plancia: forse non è né sì né no; scrivi sì o no.")
    assert finestra.impostazioni["insegui"] is True and _salvate(finestra)["insegui"] is True and inseguiti == [True]
    assert lista.righe["insegui"] == "Inseguimento della plancia (Ctrl+F8, Maiuscolo+F8): sì"
    assert _ultima(finestra) == "Inseguimento agganciato: la selezione della plancia segue il brano che suona."
    _cambia(finestra, monkeypatch, "insegui", "spento")
    assert finestra.impostazioni["insegui"] is False and inseguiti == [True]
    assert _ultima(finestra) == "Inseguimento sganciato: la selezione resta dove la lasci."


def test_impostazioni_stato_della_selezione(finestra, monkeypatch, suoni_annotati):
    # Issue 21, dalla revisione: il campo della voce, il salvataggio, la riga
    # della finestra e quella della console; spenta e riaccesa, l'oggetto
    # della plancia resta lo stesso, attaccato.
    accessibile = finestra._accessibile
    assert accessibile is not None
    campo, lista = _cambia(finestra, monkeypatch, "stato_della_selezione", "forse", "no")
    assert [a["testo"] for a in campo.aperture] == ["sì", "forse"]
    assert campo.aperture[1]["titolo"].startswith("Stato della selezione per lo screen reader: forse non è né sì né no; scrivi sì o no.")
    assert "Adesso è acceso." in campo.aperture[0]["istruzioni"]
    assert finestra.impostazioni["stato_della_selezione"] is False and _salvate(finestra)["stato_della_selezione"] is False
    assert lista.righe["stato_della_selezione"] == "Stato della selezione per lo screen reader: no"
    assert _ultima(finestra) == "Stato della selezione per lo screen reader spento: la plancia risponde a NVDA come un albero di Windows."
    assert finestra.albero.GetAccessible() is accessibile
    campo, lista = _cambia(finestra, monkeypatch, "stato_della_selezione", "sì")
    assert [a["testo"] for a in campo.aperture] == ["no"] and "Adesso è spento." in campo.aperture[0]["istruzioni"]
    assert finestra.impostazioni["stato_della_selezione"] is True and _salvate(finestra)["stato_della_selezione"] is True
    assert lista.righe["stato_della_selezione"] == "Stato della selezione per lo screen reader: sì"
    assert _ultima(finestra) == "Stato della selezione per lo screen reader acceso: nella plancia NVDA dice non selezionato sulle voci fuori dalla selezione."
    assert finestra.albero.GetAccessible() is finestra._accessibile is accessibile


def test_impostazioni_riproduzione_casuale(finestra, monkeypatch, suoni_annotati):
    campo, lista = _cambia(finestra, monkeypatch, "casuale", "forse", "acceso")
    assert [a["testo"] for a in campo.aperture] == ["no", "forse"]
    assert campo.aperture[1]["titolo"].startswith("Riproduzione casuale: forse non è né sì né no; scrivi sì o no.")
    assert "Adesso è spenta." in campo.aperture[0]["istruzioni"]
    assert finestra.impostazioni["casuale"] is True and _salvate(finestra)["casuale"] is True
    assert lista.righe["casuale"] == "Riproduzione casuale (Ctrl+N, Maiuscolo+N): sì"
    assert _ultima(finestra) == "Riproduzione casuale accesa: una volta per brano, poi ricomincia."
    _cambia(finestra, monkeypatch, "casuale", "no")
    assert finestra.impostazioni["casuale"] is False
    assert _ultima(finestra) == "Riproduzione casuale spenta: a fine brano si va avanti in ordine."


def test_impostazioni_barra_dei_comandi(finestra, monkeypatch, suoni_annotati):
    # L'errore dice il nome della sua voce, non quello dell'Inseguimento
    # della plancia (issue 26).
    campo, lista = _cambia(finestra, monkeypatch, "barra_dei_comandi", "forse", "  ", "spento")
    errore = "Barra dei comandi per il mouse: forse non è né sì né no; scrivi sì o no."
    assert [a["testo"] for a in campo.aperture] == ["sì", "forse", ""]
    assert campo.aperture[1]["titolo"] == f"{errore} Barra dei comandi per il mouse"
    assert campo.aperture[2]["titolo"].startswith("Barra dei comandi per il mouse: manca la risposta; scrivi sì o no.")
    assert "Adesso è accesa." in campo.aperture[0]["istruzioni"]
    assert suoni_annotati[-6:] == ["domanda", "errore", "domanda", "errore", "domanda", "impostazione_cambiata"]
    assert finestra.impostazioni["barra_dei_comandi"] is False and _salvate(finestra)["barra_dei_comandi"] is False
    assert lista.righe["barra_dei_comandi"] == "Barra dei comandi per il mouse: no"
    assert _ultima(finestra) == "Barra dei comandi per il mouse spenta."


def test_impostazioni_righe_della_console_tagliano_subito(finestra, monkeypatch):
    for i in range(400):
        finestra.scrivi(f"riga {i}")
    finestra.console.SetInsertionPoint(finestra.console.GetLastPosition())
    _campo, lista = _cambia(finestra, monkeypatch, "righe_della_console", "150")
    # Le 150 righe piu' recenti, senza il margine di 100, piu' quella che lo dice.
    assert len(finestra._righe) == 151 and finestra._righe[0].startswith("riga 250")
    testo = finestra.console.GetValue().replace("\r\n", "\n").replace("\r", "\n")
    assert testo.split("\n") == finestra._righe
    assert _ultima(finestra) == "La console ora tiene 150 righe." and lista.righe["righe_della_console"] == "Righe della console: 150"
    _cambia(finestra, monkeypatch, "righe_della_console", "50")
    assert len(finestra._righe) == 101 and finestra.impostazioni["righe_della_console"] == 100
    assert _ultima(finestra) == "La console ora tiene 100 righe. Righe della console: 50 è sotto il minimo, ho messo 100."


def _colore_del_testo(controllo, posizione=0):
    attributi = wx.TextAttr()
    controllo.GetStyle(posizione, attributi)
    return tuple(attributi.GetTextColour())[:3]


def _minimo_del_cruscotto(f):
    """Cinque righe del suo carattere, ma non oltre un terzo della finestra,
    e non meno di due righe."""
    riga = f.cruscotto.GetCharHeight()
    terzo = f.albero.GetParent().GetClientSize().height // 3
    return max(riga * 2 + 8, min(riga * 6 + 8, terzo)) if terzo > 0 else riga * 6 + 8


def test_cruscotto_al_massimo_un_terzo_della_finestra(finestra, monkeypatch):
    # Con caratteri a 72 punti in una finestra bassa, come un portatile, il
    # cruscotto non si mangia plancia e console (Gabriele, 1 ottobre 2026).
    finestra.SetSize(wx.Size(1200, 700))
    wx.Yield()
    _cambia(finestra, monkeypatch, "caratteri", "72")
    wx.Yield()
    pannello = finestra.albero.GetParent()
    riga = finestra.cruscotto.GetCharHeight()
    assert finestra.cruscotto.GetMinSize().GetHeight() == max(riga * 2 + 8, pannello.GetClientSize().height // 3)
    assert finestra.albero.GetSize().GetHeight() > riga and finestra.console.GetSize().GetHeight() > riga
    # Con un carattere che ci sta, le cinque righe tornano.
    _cambia(finestra, monkeypatch, "caratteri", "12")
    riga = finestra.cruscotto.GetCharHeight()
    assert riga * 6 + 8 <= pannello.GetClientSize().height // 3
    assert finestra.cruscotto.GetMinSize().GetHeight() == riga * 6 + 8


def test_altezza_del_cruscotto_dalle_costanti(finestra, monkeypatch):
    # I numeri della misura hanno un nome, e la misura li usa.
    finestra.SetSize(wx.Size(1200, 1000))
    wx.Yield()
    monkeypatch.setattr(modulo, "ALTEZZE_DEL_CRUSCOTTO", 3)
    monkeypatch.setattr(modulo, "MARGINE_DEL_CRUSCOTTO", 4)
    finestra._misura_il_cruscotto()
    assert finestra.cruscotto.GetMinSize().GetHeight() == finestra.cruscotto.GetCharHeight() * 3 + 4


def test_impostazioni_caratteri_e_colori(finestra, monkeypatch):
    di_sistema = wx.SystemSettings.GetFont(wx.SYS_DEFAULT_GUI_FONT).GetPointSize()
    campo, lista = _cambia(finestra, monkeypatch, "caratteri", "12 14 16")
    assert campo.aperture[0]["testo"] == ""
    assert [c.GetFont().GetPointSize() for c in (finestra.albero, finestra.console, finestra.cruscotto)] == [12, 14, 16]
    # Il cruscotto si rimisura sul carattere nuovo.
    assert finestra.cruscotto.GetMinSize().GetHeight() == _minimo_del_cruscotto(finestra)
    assert lista.righe["caratteri"] == "Dimensioni dei caratteri: plancia 12, console 14, cruscotto 16"
    assert _ultima(finestra) == "Dimensioni dei caratteri: plancia 12, console 14, cruscotto 16."
    assert _salvate(finestra)["caratteri"] == {"p": 12, "c": 14, "t": 16}
    campo, lista = _cambia(finestra, monkeypatch, "colori_testo", "p31.31.31 c0.50.0 t100.0.0")
    assert campo.aperture[0]["testo"] == ""
    assert [tuple(c.GetForegroundColour())[:3] for c in (finestra.albero, finestra.console, finestra.cruscotto)] == [(79, 79, 79), (0, 128, 0), (255, 0, 0)]
    assert lista.righe["colori_testo"] == "Colori dei caratteri: plancia 31.31.31, console 0.50.0, cruscotto 100.0.0"
    # Il testo che arriva nella console, e quello del cruscotto riscritto, hanno il colore.
    finestra.scrivi("una riga colorata")
    assert _colore_del_testo(finestra.console, finestra.console.GetLastPosition() - 3) == (0, 128, 0)
    finestra._area_precedente = "console"
    assert finestra._rinfresca_cruscotto()
    assert _colore_del_testo(finestra.cruscotto) == (255, 0, 0)
    # Un carattere nuovo, dopo i colori, non li porta via.
    campo, _lista = _cambia(finestra, monkeypatch, "caratteri", "20")
    assert campo.aperture[0]["testo"] == "12 14 16"
    assert finestra.console.GetFont().GetPointSize() == 20
    assert _colore_del_testo(finestra.console) == (0, 128, 0) and _colore_del_testo(finestra.cruscotto) == (255, 0, 0)
    _cambia(finestra, monkeypatch, "colori_sfondo", "t100.100.80")
    assert tuple(finestra.cruscotto.GetBackgroundColour())[:3] == (255, 255, 204)
    # Anche i caratteri hanno lo sfondo, che NVDA legge con Insert e F (3.8.1).
    attributi = wx.TextAttr()
    finestra.cruscotto.GetStyle(0, attributi)
    assert tuple(attributi.GetBackgroundColour())[:3] == (255, 255, 204) and _colore_del_testo(finestra.cruscotto) == (255, 0, 0)
    # La lettera da sola riporta l'area ai colori di Windows; le altre restano.
    campo, lista = _cambia(finestra, monkeypatch, "colori_testo", "p")
    assert campo.aperture[0]["testo"] == "p31.31.31 c0.50.0 t100.0.0"
    assert finestra.albero.GetForegroundColour() == wx.SystemSettings.GetColour(wx.SYS_COLOUR_WINDOWTEXT)
    assert tuple(finestra.console.GetForegroundColour())[:3] == (0, 128, 0)
    assert lista.righe["colori_testo"] == "Colori dei caratteri: console 0.50.0, cruscotto 100.0.0; le altre aree di Windows"
    assert _salvate(finestra)["colori_testo"] == {"c": [0, 50, 0], "t": [100, 0, 0]}
    # Il campo vuoto riporta i caratteri a quelli di Windows.
    _cambia(finestra, monkeypatch, "caratteri", "")
    assert {c.GetFont().GetPointSize() for c in (finestra.albero, finestra.console, finestra.cruscotto)} == {di_sistema}
    assert _ultima(finestra) == "Dimensioni dei caratteri: quelle di Windows."
    # Un valore sbagliato non tocca niente.
    campo, _lista = _cambia(finestra, monkeypatch, "colori_sfondo", "x50.50.50", None)
    assert campo.aperture[1]["titolo"].startswith("Colori dello sfondo: in x50.50.50, x non è un'area")
    assert _ultima(finestra) == "Colori dello sfondo non cambiati."


def test_caratteri_e_colori_all_avvio(app, tmp_path):
    """I caratteri e i colori salvati si danno alle aree gia' nella costruzione,
    prima di misurare il cruscotto."""
    import json

    from finestra import Finestra

    (tmp_path / modulo.FILE_IMPOSTAZIONI).write_text(json.dumps({"caratteri": {"t": 18}, "colori_testo": {"c": [100, 0, 0]}}), encoding="utf-8")
    f = Finestra(ao="null", cartella_dati=str(tmp_path))
    try:
        assert f.cruscotto.GetFont().GetPointSize() == 18
        assert f.cruscotto.GetMinSize().GetHeight() == _minimo_del_cruscotto(f)
        assert tuple(f.console.GetForegroundColour())[:3] == (255, 0, 0)
        assert _colore_del_testo(f.console) == (255, 0, 0)
        # Le aree senza impostazioni restano di Windows, mai toccate.
        assert not f.albero.UseForegroundColour() and not f.console.UseBackgroundColour()
        f.Close(force=True)
    finally:
        f.Destroy()


class _Fermo(datetime.datetime):
    """Un orologio fermo alle 15:42 del 1 ottobre 2026."""

    @classmethod
    def now(cls, tz=None):
        return cls(2026, 10, 1, 15, 42)


def test_salva_console(finestra, monkeypatch, tmp_path, suoni_annotati):
    monkeypatch.setattr(modulo, "datetime", types.SimpleNamespace(datetime=_Fermo))
    finestra.scrivi("Una riga con un'emoji 🎵")
    righe = list(finestra._righe)
    lista = _ListaFinta()
    finestra._cambia_impostazione("salva_console", lista)
    nome = f"MeTeOra-V{modulo.version.VERSION.replace('.', '_')}-2026_10_01-15_42.txt"
    assert (tmp_path / nome).read_text(encoding="utf-8") == "\n".join(righe)
    assert suoni_annotati[-1] == "console_salvata"
    assert _ultima(finestra) == f"Console salvata in {nome}, nella cartella del programma: {len(righe)} righe."
    # Nello stesso minuto il secondo file ha -2 in fondo, il terzo -3.
    finestra._cambia_impostazione("salva_console", lista)
    finestra._cambia_impostazione("salva_console", lista)
    secondo, terzo = tmp_path / nome.replace(".txt", "-2.txt"), tmp_path / nome.replace(".txt", "-3.txt")
    assert terzo.is_file() and secondo.read_text(encoding="utf-8") == "\n".join([*righe, finestra._righe[-3]])
    assert not lista.righe
    # Una cartella che non si scrive: la console lo dice.
    percorso = finestra.impostazioni.percorso
    finestra.impostazioni.percorso = str(tmp_path / "manca" / "imp.json")
    try:
        finestra._salva_console()
    finally:
        finestra.impostazioni.percorso = percorso
    assert suoni_annotati[-1] == "errore" and _ultima(finestra).startswith("Non riesco a salvare la console: ")


class _FileFinto:
    """Il dialogo di un file, che risponde da solo con un percorso, o con
    Annulla se il percorso e' None; annota le sue aperture."""

    def __init__(self, percorso):
        self.percorso = percorso
        self.aperture = []

    def __call__(self, genitore, messaggio, **opzioni):
        self.aperture.append((genitore, messaggio, opzioni))
        return self

    def __enter__(self):
        return self

    def __exit__(self, *_a):
        return False

    def ShowModal(self):
        return wx.ID_CANCEL if self.percorso is None else wx.ID_OK

    def GetPath(self):
        return str(self.percorso)


def _finestra_delle_impostazioni(finestra, monkeypatch):
    """La finestra delle impostazioni vera, mai mostrata, genitore dei dialoghi veri."""
    monkeypatch.setattr(modulo.schede_audio, "in_uso", lambda elenco=None: None)
    return modulo.FinestraImpostazioni(finestra, finestra._voci_delle_impostazioni(), finestra._cambia_impostazione)


def test_finestra_dei_marcatori(finestra, monkeypatch, tmp_path, suoni_annotati):
    import dialoghi
    from marcatori import Marcatori

    _pl, voce = _brano_con_marker(finestra, tmp_path, (1.0, 2.0, 3.0))
    lista = _finestra_delle_impostazioni(finestra, monkeypatch)
    viste = []
    conferme = []
    cercati = []

    def righe(dialogo):
        return [dialogo.lista.GetItemText(i) for i in range(dialogo.lista.GetItemCount())]

    def copione(dialogo):
        viste.append(righe(dialogo))
        # La barra rovesciata cerca con i suoi tre suoni, non con quelli della
        # ricerca nella console: trovato, ripartito dalla cima, non trovato.
        monkeypatch.setattr(dialoghi, "DialogoTesto", _DialogoFinto("m2", "m2", "assolo"))
        for _ in range(3):
            dialogo._cerca()
            cercati.append((dialogo.lista.GetFocusedItem(), suoni_annotati[-1]))
        dialogo.lista.Select(1, False)
        dialogo.lista.Select(0)
        dialogo.lista.Focus(0)
        # Invio rinomina la riga col fuoco.
        monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("Intro"))
        dialogo._rinomina()
        viste.append(righe(dialogo))
        # Canc su una riga sola la elimina senza chiedere.
        dialogo.lista.Select(0, False)
        dialogo.lista.Select(1)
        dialogo.lista.Focus(1)
        dialogo._elimina()
        viste.append(righe(dialogo))
        # Esporta selezionati, nel file scelto, senza percorsi.
        dialogo.lista.Select(0)
        monkeypatch.setattr(modulo, "DialogoDiFile", _FileFinto(tmp_path / "esportati"))
        dialogo._esporta()
        # Canc su due righe chiede conferma, con la finestra dei marcatori come genitore.
        monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo, genitore: conferme.append((domanda, genitore)) or True)
        dialogo._elimina()
        viste.append(righe(dialogo))
        return wx.ID_CANCEL

    monkeypatch.setattr(dialoghi.FinestraMarcatori, "ShowModal", copione)
    try:
        finestra._cambia_impostazione("marcatori", lista)
        assert lista.lista.GetString(list(modulo.VOCI_DELLE_IMPOSTAZIONI).index("marcatori")) == "Marcatori: nessuno"
    finally:
        lista.Destroy()
    brano = str(tmp_path / "canzone.wav")
    assert viste[0] == [f"{brano}\\M1, 0:01", f"{brano}\\M2, 0:02", f"{brano}\\M3, 0:03"]
    assert cercati == [(1, "trovato_nei_marcatori"), (1, "ripartito_nei_marcatori"), (1, "non_trovato_nei_marcatori")]
    assert any(_senza_ora(r) == "Nei marcatori non c'è assolo." for r in finestra._righe)
    assert viste[1][0] == f"{brano}\\Intro, 0:01"
    assert viste[2] == [f"{brano}\\Intro, 0:01", f"{brano}\\M3, 0:03"]
    assert viste[3] == ["Nessun marcatore."]
    assert len(conferme) == 1 and conferme[0][0] == "Eliminare 2 marker?" and isinstance(conferme[0][1], dialoghi.FinestraMarcatori)
    # L'esportazione: un file .json, con i due marker scelti e senza percorsi.
    _genitore, messaggio, opzioni = modulo.DialogoDiFile.aperture[0]
    assert messaggio == "Esporta marcatori" and opzioni["defaultFile"] == modulo.FILE_DELL_ESPORTAZIONE and opzioni["defaultDir"] == str(tmp_path)
    assert opzioni["style"] == wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT
    esportate = Marcatori.leggi_esportazione(str(tmp_path / "esportati.json"))
    assert [(v["file"], [m["nome"] for m in v["marker"]]) for v in esportate] == [("canzone.wav", ["Intro", "M3"])]
    assert "percorsi" not in (tmp_path / "esportati.json").read_text(encoding="utf-8")
    # I suoni, le righe della console e la plancia rinfrescata.
    assert [s for s in suoni_annotati if s != "domanda"][-8:] == ["marcatori", "trovato_nei_marcatori", "ripartito_nei_marcatori", "non_trovato_nei_marcatori",
        "marker_rinominato", "marker_eliminato", "marcatori_esportati", "marker_eliminato"]
    assert any(_senza_ora(r) == "Esportati 2 marker di 1 file in esportati.json." for r in finestra._righe)
    assert _ultima(finestra) == "Eliminati 2 marker."
    etichetta = finestra.albero.GetItemText(voce)
    assert etichetta.startswith("canzone.wav, 0:06") and "marker" not in etichetta
    salvati = Marcatori(finestra.marcatori.percorso)
    salvati.carica()
    assert not salvati.voci


def test_marcatori_cancella_tutto(finestra, monkeypatch, tmp_path, suoni_annotati):
    import dialoghi

    _pl, voce = _brano_con_marker(finestra, tmp_path, (1.0, 2.0))
    finestra.marcatori.aggiungi("altro.mp3|9.000", 4.0, r"C:\m\altro.mp3", 9.0)
    lista = _finestra_delle_impostazioni(finestra, monkeypatch)
    risposte = [False, True]
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo, genitore: risposte.pop(0))

    def copione(dialogo):
        for _ in range(3):
            dialogo._cancella_tutto()
        return wx.ID_CANCEL

    monkeypatch.setattr(dialoghi.FinestraMarcatori, "ShowModal", copione)
    assert finestra._riga_dell_impostazione("marcatori") == "Marcatori: 3 in 2 file"
    try:
        finestra._cambia_impostazione("marcatori", lista)
        assert lista.lista.GetString(list(modulo.VOCI_DELLE_IMPOSTAZIONI).index("marcatori")) == "Marcatori: nessuno"
    finally:
        lista.Destroy()
    righe = [_senza_ora(r) for r in finestra._righe[-3:]]
    # La terza volta la lista dice gia' che non ci sono marcatori.
    assert righe == ["I marcatori restano dove sono.", "Cancellati tutti i marcatori: 3 marker in 2 file.", "Non ci sono marcatori."]
    assert suoni_annotati[-1] == "non_disponibile" and "marcatori_cancellati" in suoni_annotati
    assert not finestra.marcatori.voci and not list(finestra._figli(voce))


def test_importa_marcatori(finestra, monkeypatch, tmp_path, suoni_annotati):
    import json

    from marcatori import Marcatori

    _pl, voce = _brano_con_marker(finestra, tmp_path, (1.0,))
    k = next(iter(finestra.marcatori.voci))
    durata = finestra.marcatori.voci[k]["durata"]
    # Un marker entro la tolleranza di quello che c'e' gia', e uno nuovo.
    esportazione = tmp_path / "da importare.json"
    esportazione.write_text(json.dumps({"formato": "MeTeOra - Marcatori", "versione": 1, "marcatori": [{"file": "Canzone.WAV", "durata": durata,
        "sottobrano": None, "marker": [{"tempo": 1.002, "nome": "Doppione"}, {"tempo": 2.5, "nome": "Strofa"}]}]}), encoding="utf-8")
    monkeypatch.setattr(modulo, "DialogoDiFile", _FileFinto(esportazione))
    lista = _ListaFinta()
    finestra._cambia_impostazione("importa_marcatori", lista)
    assert modulo.DialogoDiFile.aperture[0][2]["style"] == wx.FD_OPEN | wx.FD_FILE_MUST_EXIST
    assert suoni_annotati[-1] == "marcatori_importati" and _ultima(finestra) == "Importato 1 marcatore, 1 c'era già."
    assert _etichette(finestra, voce) == ["M1, 0:01", "Strofa, 0:02.500"]
    assert lista.righe == {"marcatori": "Marcatori: 2 in 1 file"}
    salvati = Marcatori(finestra.marcatori.percorso)
    salvati.carica()
    assert [m["nome"] for m in salvati.elenco(k)] == ["M1", "Strofa"]
    # La seconda volta non aggiunge niente.
    finestra._cambia_impostazione("importa_marcatori", lista)
    assert _ultima(finestra) == "Importati 0 marcatori, 2 c'erano già."
    # Un file che non e' un'esportazione, e Annulla.
    rotto = tmp_path / "rotto.json"
    rotto.write_text("non è json", encoding="utf-8")
    monkeypatch.setattr(modulo, "DialogoDiFile", _FileFinto(rotto))
    finestra._cambia_impostazione("importa_marcatori", lista)
    assert suoni_annotati[-1] == "errore" and _ultima(finestra) == "rotto.json non è un'esportazione dei marcatori di MeTeOra: non è un file JSON."
    monkeypatch.setattr(modulo, "DialogoDiFile", _FileFinto(None))
    finestra._cambia_impostazione("importa_marcatori", lista)
    assert _ultima(finestra) == "Importazione annullata."


class _SceltaFinta:
    """La scelta da una lista, che risponde da sola con un indice, o con
    Annulla se l'indice e' None; annota titolo, righe e scelta di partenza."""

    def __init__(self, indice):
        self.indice = indice
        self.aperture = []
        # Se ogni apertura aveva il filtro (1.119.0).
        self.filtri = []

    def __call__(self, genitore, titolo, voci, scelta, con_filtro=False):
        self.aperture.append((titolo, list(voci), scelta))
        self.filtri.append(con_filtro)
        return self

    def __enter__(self):
        return self

    def __exit__(self, *_a):
        return False

    def ShowModal(self):
        return wx.ID_CANCEL if self.indice is None else wx.ID_OK

    def GetSelection(self):
        return self.indice


def _esito(uscita, automatica=False, mancante=False, musica=True):
    return {"uscita": uscita, "dispositivo": uscita["dispositivo"] if uscita else None, "interfaccia": uscita["interfaccia"] if uscita else None,
        "automatica": automatica, "mancante": mancante, "musica": musica, "mpv": "auto"}


class _ProvaFinta:
    """Acusticator.riproduci, che non apre niente: annota la forma del
    buffer di silenzio e dice se la scheda si e' aperta come le si chiede."""

    def __init__(self, aperta=True):
        self.aperta = aperta
        self.prove = []

    def __call__(self, buffer, fs=None, sync=False):
        assert not buffer.any(), "la prova deve essere silenzio"
        self.prove.append(buffer.shape)
        return self.aperta


def test_ctrl_maiuscolo_x_apre_la_scheda_audio(finestra, monkeypatch, suoni_annotati):
    # La lista della voce Scheda audio da tutta la finestra, senza la
    # finestra delle impostazioni (Gabriele, 2.6.0).
    import GBUtils

    monkeypatch.setattr(modulo.schede_audio, "uscite", lambda: [AUTOMATICA, ASIO])
    monkeypatch.setattr(modulo.schede_audio, "in_uso", lambda elenco=None: AUTOMATICA)
    monkeypatch.setattr(modulo.schede_audio, "automatica", lambda: AUTOMATICA)
    monkeypatch.setattr(modulo.schede_audio, "applica", lambda scelta, motore, avvio=False: _esito(ASIO))
    monkeypatch.setattr(GBUtils.Acusticator, "riproduci", _ProvaFinta())
    scelta = _SceltaFinta(2)
    genitori = []

    def apri(genitore, *argomenti, **opzioni):
        genitori.append(genitore)
        return scelta(genitore, *argomenti, **opzioni)

    monkeypatch.setattr(modulo, "FinestraScelta", apri)
    assert _premi(finestra, "x", maiuscolo=True, ctrl=True) == "Scheda audio: Realtek ASIO, ASIO."
    assert genitori == [finestra] and scelta.aperture[0][0] == "Scheda audio" and scelta.filtri == [True]
    assert finestra.impostazioni["scheda_audio"] == {"dispositivo": "Realtek ASIO", "interfaccia": "ASIO"}
    assert suoni_annotati[-2:] == ["domanda", "scheda_audio"]
    monkeypatch.setattr(modulo, "FinestraScelta", _SceltaFinta(None))
    assert _premi(finestra, "x", maiuscolo=True, ctrl=True) == "Scheda audio non cambiata."


def test_scheda_audio(finestra, monkeypatch, suoni_annotati):
    import GBUtils

    applicate = []
    esiti = {"Realtek ASIO": _esito(ASIO, musica=False), "": _esito(AUTOMATICA, automatica=True), AUTOMATICA["dispositivo"]: _esito(AUTOMATICA)}

    def applica(scelta, motore, avvio=False):
        assert motore is finestra.motore and not avvio
        applicate.append(dict(scelta))
        return esiti[scelta.get("dispositivo", "")]

    monkeypatch.setattr(modulo.schede_audio, "uscite", lambda: [AUTOMATICA, ASIO])
    monkeypatch.setattr(modulo.schede_audio, "in_uso", lambda elenco=None: AUTOMATICA)
    monkeypatch.setattr(modulo.schede_audio, "automatica", lambda: AUTOMATICA)
    monkeypatch.setattr(modulo.schede_audio, "applica", applica)
    prova = _ProvaFinta()
    monkeypatch.setattr(GBUtils.Acusticator, "riproduci", prova)
    # La scheda ASIO: la musica non la ritrova, e la console lo dice.
    scelta = _SceltaFinta(2)
    monkeypatch.setattr(modulo, "FinestraScelta", scelta)
    lista = _ListaFinta()
    finestra._cambia_impostazione("scheda_audio", lista)
    assert scelta.aperture == [("Scheda audio", ["Automatica: Altoparlanti (Realtek(R) Audio), WASAPI, 3 ms", "Altoparlanti (Realtek(R) Audio), WASAPI, 3 ms",
        "Realtek ASIO, ASIO, 23.2 ms, esclusiva: può zittire NVDA"], 0)]
    assert applicate == [{"dispositivo": "Realtek ASIO", "interfaccia": "ASIO"}]
    assert finestra.impostazioni["scheda_audio"] == {"dispositivo": "Realtek ASIO", "interfaccia": "ASIO"}
    assert _salvate(finestra)["scheda_audio"] == {"dispositivo": "Realtek ASIO", "interfaccia": "ASIO"}
    assert suoni_annotati[-2:] == ["domanda", "scheda_audio"]
    assert _ultima(finestra) == "Scheda audio: Realtek ASIO, ASIO. La musica non la ritrova, e suona sulla scheda di Windows."
    assert lista.righe == {"scheda_audio": "Scheda audio: Realtek ASIO, ASIO"}
    # La scheda si e' provata con un centesimo di secondo di silenzio stereo.
    assert prova.prove == [(modulo.SILENZIO_DI_PROVA, 2)]
    # La scheda che gli effetti non aprono: si torna all'automatica. Il suono
    # della scheda non parte, tanto non si sentirebbe: suona l'errore.
    prova.aperta = False
    scelta = _SceltaFinta(1)
    monkeypatch.setattr(modulo, "FinestraScelta", scelta)
    finestra._cambia_impostazione("scheda_audio", lista)
    assert scelta.aperture[0][2] == 2
    assert applicate[1:] == [{"dispositivo": AUTOMATICA["dispositivo"], "interfaccia": "Windows WASAPI"}, {}]
    assert finestra.impostazioni["scheda_audio"] == {} and _salvate(finestra)["scheda_audio"] == {}
    assert suoni_annotati[-2:] == ["domanda", "errore"]
    assert _ultima(finestra) == ("La scheda audio Altoparlanti (Realtek(R) Audio), WASAPI non si apre. "
        "Torno alla scelta automatica, Altoparlanti (Realtek(R) Audio), WASAPI.")
    assert lista.righe["scheda_audio"] == "Scheda audio: Automatica (Altoparlanti (Realtek(R) Audio), WASAPI)"
    # L'automatica, scelta di nuovo, e Annulla.
    prova.aperta = True
    monkeypatch.setattr(modulo, "FinestraScelta", _SceltaFinta(0))
    finestra._cambia_impostazione("scheda_audio", lista)
    assert applicate[-1] == {} and _ultima(finestra) == "Scheda audio: Automatica (Altoparlanti (Realtek(R) Audio), WASAPI)."
    monkeypatch.setattr(modulo, "FinestraScelta", _SceltaFinta(None))
    finestra._cambia_impostazione("scheda_audio", lista)
    assert _ultima(finestra) == "Scheda audio non cambiata." and len(applicate) == 4

    # Un elenco che non si legge: la console lo dice.
    def guasto():
        raise OSError("PortAudio non risponde")

    monkeypatch.setattr(modulo.schede_audio, "uscite", guasto)
    finestra._cambia_impostazione("scheda_audio", lista)
    assert suoni_annotati[-1] == "errore" and _ultima(finestra) == "Non riesco a leggere le schede audio: PortAudio non risponde."


def test_scheda_audio_con_gli_effetti_a_zero(finestra, monkeypatch, suoni_annotati):
    import GBUtils

    import suoni

    # Con il volume degli effetti a zero nessun suono parte, come in suoni.suona
    # vero: la prova d'apertura della scheda deve farsi lo stesso.
    annota = suoni.suona
    monkeypatch.setattr(suoni, "suona", lambda evento, volume=0.5, sync=False: volume > 0 and annota(evento, volume, sync))
    finestra.impostazioni["volume_effetti"] = 0.0
    applicate = []

    def applica(scelta, motore, avvio=False):
        applicate.append(dict(scelta))
        return _esito(ASIO, musica=False) if scelta else _esito(AUTOMATICA, automatica=True)

    monkeypatch.setattr(modulo.schede_audio, "uscite", lambda: [AUTOMATICA, ASIO])
    monkeypatch.setattr(modulo.schede_audio, "in_uso", lambda elenco=None: AUTOMATICA)
    monkeypatch.setattr(modulo.schede_audio, "applica", applica)
    prova = _ProvaFinta(aperta=False)
    monkeypatch.setattr(GBUtils.Acusticator, "riproduci", prova)
    monkeypatch.setattr(modulo, "FinestraScelta", _SceltaFinta(2))
    lista = _ListaFinta()
    finestra._cambia_impostazione("scheda_audio", lista)
    # La scheda ASIO non si apre: si torna all'automatica, e la console lo dice.
    assert prova.prove == [(modulo.SILENZIO_DI_PROVA, 2)]
    assert applicate == [{"dispositivo": "Realtek ASIO", "interfaccia": "ASIO"}, {}]
    assert finestra.impostazioni["scheda_audio"] == {} and _salvate(finestra)["scheda_audio"] == {}
    assert _ultima(finestra) == "La scheda audio Realtek ASIO, ASIO non si apre. Torno alla scelta automatica, Altoparlanti (Realtek(R) Audio), WASAPI."
    assert lista.righe["scheda_audio"] == "Scheda audio: Automatica (Altoparlanti (Realtek(R) Audio), WASAPI)"
    # Muti anche il suono della scheda e quello dell'errore.
    assert suoni_annotati == []


def test_scheda_audio_all_avvio(app, tmp_path, monkeypatch, suoni_annotati):
    import json

    import GBUtils

    from finestra import Finestra

    cuffie = {"dispositivo": "Cuffie USB", "interfaccia": "Windows WASAPI"}
    (tmp_path / modulo.FILE_IMPOSTAZIONI).write_text(json.dumps({"scheda_audio": cuffie}), encoding="utf-8")
    chiamate = []
    # Una scheda che manca, o che non si applica, non si prova.
    prova = _ProvaFinta()
    monkeypatch.setattr(GBUtils.Acusticator, "riproduci", prova)

    def mancante(scelta, motore, avvio=False):
        chiamate.append((dict(scelta), avvio))
        return _esito(AUTOMATICA, automatica=True, mancante=True)

    monkeypatch.setattr(modulo.schede_audio, "applica", mancante)
    f = Finestra(ao="null", cartella_dati=str(tmp_path))
    try:
        assert chiamate == [(cuffie, True)] and prova.prove == []
        righe = [_senza_ora(r) for r in f._righe]
        assert "La scheda audio scelta, Cuffie USB, non c'è: uso quella automatica, Altoparlanti (Realtek(R) Audio), WASAPI." in righe
        # La scelta resta, per quando le cuffie tornano.
        assert f.impostazioni["scheda_audio"] == cuffie
        assert f._riga_dell_impostazione("scheda_audio") == "Scheda audio: Cuffie USB, WASAPI, non c'è: uso quella automatica"
        f.Close(force=True)
    finally:
        f.Destroy()

    def guasta(scelta, motore, avvio=False):
        raise RuntimeError("PortAudio non risponde")

    monkeypatch.setattr(modulo.schede_audio, "applica", guasta)
    f = Finestra(ao="null", cartella_dati=str(tmp_path))
    try:
        assert "Non riesco a usare la scheda audio scelta, Cuffie USB: PortAudio non risponde." in [_senza_ora(r) for r in f._righe]
        assert prova.prove == []
        f.Close(force=True)
    finally:
        f.Destroy()


def test_scheda_audio_all_avvio_che_non_si_apre(app, tmp_path, monkeypatch, suoni_annotati):
    import json

    import GBUtils

    from finestra import Finestra

    cuffie = {"dispositivo": "Cuffie USB", "interfaccia": "Windows WASAPI"}
    percorso = tmp_path / modulo.FILE_IMPOSTAZIONI
    percorso.write_text(json.dumps({"scheda_audio": cuffie}), encoding="utf-8")
    chiamate = []
    uscita = {**AUTOMATICA, "indice": 30, "dispositivo": "Cuffie USB"}

    def applica(scelta, motore, avvio=False):
        chiamate.append((dict(scelta), avvio))
        return _esito(uscita) if scelta else _esito(AUTOMATICA, automatica=True)

    monkeypatch.setattr(modulo.schede_audio, "applica", applica)
    monkeypatch.setattr(modulo.schede_audio, "in_uso", lambda elenco=None: AUTOMATICA)
    # Le cuffie ci sono, ma un altro programma le tiene: gli effetti non le aprono.
    prova = _ProvaFinta(aperta=False)
    monkeypatch.setattr(GBUtils.Acusticator, "riproduci", prova)
    f = Finestra(ao="null", cartella_dati=str(tmp_path))
    try:
        assert prova.prove == [(modulo.SILENZIO_DI_PROVA, 2)]
        assert chiamate == [(cuffie, True), ({}, False)]
        assert "La scheda audio scelta, Cuffie USB, non si apre: uso quella automatica." in [_senza_ora(r) for r in f._righe]
        # Il suono arriva dopo quello dell'avvio (tappa 9).
        wx.Yield()
        assert "errore" in suoni_annotati
        # La scelta resta, anche nel file, per quando le cuffie tornano libere.
        assert f.impostazioni["scheda_audio"] == cuffie
        assert f._riga_dell_impostazione("scheda_audio") == "Scheda audio: Cuffie USB, WASAPI, non si apre: uso quella automatica"
        f.Close(force=True)
    finally:
        f.Destroy()
    assert json.loads(percorso.read_text(encoding="utf-8"))["scheda_audio"] == cuffie
    # Quando si aprono, niente da dire e niente da cambiare.
    chiamate.clear()
    suoni_annotati.clear()
    prova.aperta = True
    f = Finestra(ao="null", cartella_dati=str(tmp_path))
    try:
        assert chiamate == [(cuffie, True)] and len(prova.prove) == 2
        assert not any("Cuffie USB" in r for r in f._righe) and "errore" not in suoni_annotati
        assert f._riga_dell_impostazione("scheda_audio") == "Scheda audio: Cuffie USB, WASAPI"
        f.Close(force=True)
    finally:
        f.Destroy()
    # Con la scelta automatica, all'avvio non si prova niente.
    percorso.write_text(json.dumps({"scheda_audio": {}}), encoding="utf-8")
    chiamate.clear()
    f = Finestra(ao="null", cartella_dati=str(tmp_path))
    try:
        assert chiamate == [({}, True)] and len(prova.prove) == 2
        f.Close(force=True)
    finally:
        f.Destroy()


# Velocita', tono, equalizzatore e dissolvenza, 1.55.0 (tappa 4, issue 15).


CUFFIE = {"indice": 25, "dispositivo": "Cuffie (WH-1000XM4)", "interfaccia": "Windows WASAPI", "breve": "WASAPI", "latenza": 3.0, "esclusiva": False}


def _uscite_finte(finestra, monkeypatch, esiti, in_uso=AUTOMATICA):
    """applica e in_uso sostituiti: applica risponde con gli esiti in fila e
    annota le scelte; in_uso dice la scheda degli effetti prima della
    rilettura, e si cambia scrivendo stato["in_uso"]."""
    import GBUtils

    stato = {"in_uso": in_uso, "applicate": []}

    def applica(scelta, motore, avvio=False):
        assert motore is finestra.motore and not avvio
        stato["applicate"].append(dict(scelta))
        return esiti.pop(0)

    monkeypatch.setattr(modulo.schede_audio, "applica", applica)
    monkeypatch.setattr(modulo.schede_audio, "in_uso", lambda elenco=None: stato["in_uso"])
    stato["prova"] = _ProvaFinta()
    monkeypatch.setattr(GBUtils.Acusticator, "riproduci", stato["prova"])
    return stato


def test_la_scheda_scelta_va_e_torna(finestra, monkeypatch, suoni_annotati, riletture_annotate):
    scelta = {"dispositivo": CUFFIE["dispositivo"], "interfaccia": "Windows WASAPI"}
    finestra.impostazioni["scheda_audio"] = scelta
    finestra._scheda_in_disparte = None
    esiti = [_esito(AUTOMATICA, automatica=True, mancante=True), _esito(AUTOMATICA, automatica=True, mancante=True), _esito(CUFFIE)]
    stato = _uscite_finte(finestra, monkeypatch, esiti, in_uso=CUFFIE)
    # Le cuffie si spengono: PortAudio si rilegge, si passa all'automatica, e
    # la scelta salvata resta.
    finestra._rileggi_le_uscite()
    assert riletture_annotate == [True] and stato["applicate"] == [scelta]
    assert finestra._scheda_in_disparte == modulo.SCHEDA_MANCANTE and finestra.impostazioni["scheda_audio"] == scelta
    assert suoni_annotati[-1] == "scheda_sparita"
    assert _ultima(finestra) == "La scheda audio scelta, Cuffie (WH-1000XM4), non c'è più: uso quella automatica, Altoparlanti (Realtek(R) Audio), WASAPI."
    assert finestra._riga_dell_impostazione("scheda_audio") == "Scheda audio: Cuffie (WH-1000XM4), WASAPI, non c'è: uso quella automatica"
    # Un altro cambio mentre mancano ancora: la console non lo ripete.
    righe = len(finestra._righe)
    stato["in_uso"] = AUTOMATICA
    finestra._rileggi_le_uscite()
    assert len(finestra._righe) == righe and finestra._scheda_in_disparte == modulo.SCHEDA_MANCANTE
    # Le cuffie tornano: musica ed effetti ci rientrano, provate come all'avvio.
    finestra._rileggi_le_uscite()
    assert finestra._scheda_in_disparte is None and stato["prova"].prove == [(modulo.SILENZIO_DI_PROVA, 2)]
    assert suoni_annotati[-1] == "scheda_tornata"
    assert _ultima(finestra) == "La scheda audio scelta, Cuffie (WH-1000XM4), è tornata: musica ed effetti suonano di nuovo lì."
    assert finestra._scheda_per_le_statistiche == "Cuffie (WH-1000XM4), WASAPI"
    assert riletture_annotate == [True] * 3


def test_la_scheda_delle_statistiche_e_quella_che_suona(finestra, monkeypatch):
    # Con la scheda scelta che manca, o che non si apre, si suona
    # sull'automatica: e' lei che prende il tempo d'ascolto (1.116.1).
    monkeypatch.setattr(modulo.schede_audio, "in_uso", lambda elenco=None: AUTOMATICA)
    finestra.impostazioni["scheda_audio"] = {"dispositivo": CUFFIE["dispositivo"], "interfaccia": "Windows WASAPI"}
    for perche in (modulo.SCHEDA_MANCANTE, modulo.SCHEDA_CHE_NON_SI_APRE):
        finestra._scheda_in_disparte = perche
        finestra._aggiorna_la_scheda_delle_statistiche()
        assert finestra._scheda_per_le_statistiche == "Automatica (Altoparlanti (Realtek(R) Audio), WASAPI)"
    finestra._scheda_in_disparte = None
    finestra._aggiorna_la_scheda_delle_statistiche()
    assert finestra._scheda_per_le_statistiche == "Cuffie (WH-1000XM4), WASAPI"


def test_la_scheda_scelta_che_c_e_ma_non_si_apre(finestra, monkeypatch, suoni_annotati):
    scelta = {"dispositivo": CUFFIE["dispositivo"], "interfaccia": "Windows WASAPI"}
    finestra.impostazioni["scheda_audio"] = scelta
    finestra._scheda_in_disparte = None
    esiti = [_esito(CUFFIE), _esito(AUTOMATICA, automatica=True), _esito(CUFFIE)]
    stato = _uscite_finte(finestra, monkeypatch, esiti, in_uso=CUFFIE)
    # Il motore ha perso l'uscita, ma la scheda c'e' ancora: la musica non la
    # apre, e fino al prossimo cambio si resta sull'automatica.
    finestra._uscita_persa = True
    finestra._rileggi_le_uscite()
    assert stato["applicate"] == [scelta, {}] and not finestra._uscita_persa
    assert finestra._scheda_in_disparte == modulo.SCHEDA_CHE_NON_SI_APRE
    assert suoni_annotati[-1] == "errore"
    assert _ultima(finestra) == "La scheda audio scelta, Cuffie (WH-1000XM4), non si apre: uso quella automatica, Altoparlanti (Realtek(R) Audio), WASAPI."
    # Al cambio seguente si riprova, e questa volta si apre.
    finestra._rileggi_le_uscite()
    assert finestra._scheda_in_disparte is None and suoni_annotati[-1] == "scheda_tornata"


def test_l_automatica_segue_la_scheda_di_windows(finestra, monkeypatch, suoni_annotati, riletture_annotate):
    finestra.impostazioni["scheda_audio"] = {}
    stato = _uscite_finte(finestra, monkeypatch, [_esito(CUFFIE, automatica=True), _esito(CUFFIE, automatica=True)])
    finestra._rileggi_le_uscite()
    assert stato["applicate"] == [{}] and stato["prova"].prove == []
    assert suoni_annotati[-1] == "scheda_di_windows"
    assert _ultima(finestra) == "La scheda audio di Windows ora è Cuffie (WH-1000XM4), WASAPI: musica ed effetti suonano lì."
    # La stessa scheda di prima: niente da dire.
    righe, suonati = len(finestra._righe), len(suoni_annotati)
    stato["in_uso"] = CUFFIE
    finestra._rileggi_le_uscite()
    assert len(finestra._righe) == righe and len(suoni_annotati) == suonati and riletture_annotate == [True, True]


def test_le_schede_che_non_si_rileggono(finestra, monkeypatch, suoni_annotati):
    import GBUtils

    def guasta():
        raise OSError("PortAudio non risponde")

    monkeypatch.setattr(GBUtils, "rileggi_dispositivi_audio", guasta)
    finestra._rileggi_le_uscite()
    assert suoni_annotati[-1] == "errore"
    assert _ultima(finestra) == "Le schede audio sono cambiate, ma non riesco a rileggerle: PortAudio non risponde."


def test_i_cambi_delle_uscite_si_aspettano(finestra):
    # Gli avvisi arrivano a grappoli: si rilegge una volta sola, dopo l'ultimo.
    finestra._uscite_cambiate()
    prima = finestra._attesa_delle_uscite
    finestra._uscite_cambiate()
    try:
        assert prima is not finestra._attesa_delle_uscite and not prima.IsRunning() and finestra._attesa_delle_uscite.IsRunning()
    finally:
        finestra._attesa_delle_uscite.Stop()


def test_l_uscita_persa_fa_ripartire_il_brano(finestra, monkeypatch):
    suonati, errori, cambi = [], [], []
    monkeypatch.setattr(finestra.motore, "suona", lambda percorso, sottobrano=None, inizio=None, in_pausa=False, **_altro:
                        suonati.append((percorso, sottobrano, inizio, in_pausa)))
    monkeypatch.setattr(finestra, "_brano_in_errore", errori.append)
    monkeypatch.setattr(finestra, "_uscite_cambiate", lambda: cambi.append(True))
    brano = os.path.join(r"C:\m", "lungo.mp3")
    finestra.motore.dispositivo = "wasapi/{cuffie}"
    finestra._punto_di_ripresa = (brano, None, 42.5)
    # Le cuffie si spengono: la musica passa alla scheda di Windows, e il
    # brano riparte dal punto annotato.
    finestra._uscita_persa_dal_motore(brano, None)
    assert finestra.motore.dispositivo == "auto" and finestra._uscita_persa
    assert suonati == [(brano, None, 42.5, False)] and cambi == [True] and errori == []
    # Un punto di un altro brano non vale: si riparte da capo.
    finestra.motore.dispositivo = "wasapi/{cuffie}"
    finestra._uscita_persa_dal_motore(os.path.join(r"C:\m", "altro.mp3"), None)
    assert suonati[-1] == (os.path.join(r"C:\m", "altro.mp3"), None, None, False)
    # Gia' sulla scheda di Windows: e' un errore come gli altri.
    finestra._uscita_persa_dal_motore(brano, None)
    assert errori == [brano] and len(suonati) == 2


def test_una_lettura_interrotta_riparte_dal_punto(finestra, monkeypatch):
    # Un video sull'Iliadbox passava al seguente a 56 minuti su 110, senza
    # errori: il motore lo vede, e la finestra lo fa ripartire un secondo
    # prima, dicendolo; se si ferma di nuovo li', lo dice e basta (collaudo
    # di Gabriele, 18 novembre 2026).
    suonati = []
    monkeypatch.setattr(finestra.motore, "suona", lambda percorso, sottobrano=None, inizio=None, in_pausa=False, **_altro:
                        suonati.append((percorso, sottobrano, inizio, in_pausa)))
    video = os.path.join(r"\\iliadbox_Server\iliadbox\Video", "La Bibbia.mp4")
    finestra._fine_anticipata(video, None, 3365.0)
    assert suonati == [(video, None, 3364.0, False)]
    assert finestra._righe[-1].startswith("La lettura di La Bibbia.mp4 si è interrotta a 56:05, prima della fine: riprendo da lì.")
    assert finestra._statistiche.dati["conti"]["riprese_dopo_la_fine_anticipata"] == 1
    finestra._fine_anticipata(video, None, 3366.0, False)
    assert len(suonati) == 1 and finestra._righe[-1].startswith("La Bibbia.mp4 si ferma ancora a 56:06, prima della durata che dichiara: finisce lì.")


def test_il_punto_di_ripresa(finestra, monkeypatch):
    finestra._annota_il_punto_di_ripresa()
    assert finestra._punto_di_ripresa is None
    brano = os.path.join(r"C:\m", "lungo.mp3")
    finestra.motore._in_corso = brano
    monkeypatch.setattr(type(finestra.motore), "posizione", property(lambda _m: 12.5))
    finestra._annota_il_punto_di_ripresa()
    assert finestra._punto_di_ripresa == (brano, None, 12.5)
    finestra.motore._in_corso = None


def test_la_scelta_della_scheda_rilegge_se_serve(finestra, monkeypatch):
    chieste = []
    monkeypatch.setattr(modulo.schede_audio, "rileggi_se_serve", lambda motore: chieste.append(motore) or False)
    monkeypatch.setattr(modulo.schede_audio, "uscite", lambda: [AUTOMATICA])
    monkeypatch.setattr(modulo.schede_audio, "in_uso", lambda elenco=None: AUTOMATICA)
    monkeypatch.setattr(modulo, "FinestraScelta", _SceltaFinta(None))
    finestra._cambia_impostazione("scheda_audio", _ListaFinta())
    assert chieste == [finestra.motore] and _ultima(finestra) == "Scheda audio non cambiata."


class _SpeakerFinto:
    """Il lettore lontano come lo vedono la finestra e il motore: annota i
    comandi, e il volume va da 0 a 100."""

    nome = "Cucina"

    def __init__(self):
        self.chiamate = []
        self.percorso = self.sottobrano = self.sottobrani = None
        self.in_pausa = False
        self.posizione = None
        self.durata = 30.0
        self.volume = 40
        self.muto = False

    def suona(self, percorso, sottobrano=None, sottobrani=None, inizio=None, in_pausa=False, midi_reso=False, titolo=None):
        self.chiamate.append(("suona", os.path.basename(percorso), inizio, in_pausa))
        self.percorso, self.in_pausa, self.posizione = percorso, in_pausa, inizio or 0.0
        self.sottobrano, self.sottobrani = sottobrano, sottobrani

    def pausa(self, valore=None):
        self.in_pausa = (not self.in_pausa) if valore is None else valore
        return self.in_pausa

    def stop(self):
        self.percorso = self.sottobrano = self.sottobrani = None

    def finisce(self):
        """Il brano finito sullo speaker, come lo lascia il lettore lontano:
        il percorso se ne va, il sottobrano resta (2.6.4)."""
        self.percorso = None

    def salta(self, secondi):
        self.chiamate.append(("salta", secondi))

    def vai_a(self, secondi):
        self.chiamate.append(("vai_a", secondi))

    def chiudi(self, attendi=True):
        self.chiamate.append(("chiudi", attendi))

    @property
    def posizione_attesa(self):
        # Quella che il motore da' alla finestra (15 novembre 2026): qui la stessa.
        return self.posizione


_CUCINA = {"uuid": "6d9b1c3e", "nome": "Cucina", "modello": "Google Home Speaker", "produttore": "Google Inc.", "tipo": "audio",
           "indirizzo": "192.168.1.72", "porta": 8009}
_OVUNQUE = {"uuid": "a1b2", "nome": "ovunque", "modello": "Google Cast Group", "produttore": "Google Inc.", "tipo": "group",
            "indirizzo": "192.168.1.33", "porta": 32230}


class _RicercaCastFinta:
    def __init__(self, apparecchi):
        self.elenco = apparecchi

    def apparecchi(self):
        return [dict(v) for v in self.elenco]

    def ferma(self):
        pass


def test_la_lista_delle_destinazioni_con_gli_speaker(finestra, monkeypatch):
    # Una lista sola, con il filtro: schede del PC e speaker Cast (1.119.0).
    import GBUtils

    monkeypatch.setattr(modulo.schede_audio, "uscite", lambda: [AUTOMATICA, ASIO])
    monkeypatch.setattr(modulo.schede_audio, "in_uso", lambda elenco=None: AUTOMATICA)
    monkeypatch.setattr(GBUtils.Acusticator, "riproduci", _ProvaFinta())
    finestra._ricerca_cast = _RicercaCastFinta([_CUCINA, _OVUNQUE])
    collegati = []
    monkeypatch.setattr(finestra, "_collega_lo_speaker", lambda voce, salva=False, genitore=None: collegati.append((voce["nome"], salva)))
    scelta = _SceltaFinta(3)
    monkeypatch.setattr(modulo, "FinestraScelta", scelta)
    finestra._cambia_impostazione("scheda_audio", _ListaFinta())
    assert scelta.aperture[0][1][3:] == ["Cucina, speaker Cast, Google Home Speaker", "ovunque, gruppo Cast"]
    assert scelta.filtri == [True] and collegati == [("Cucina", True)]
    # Con lo speaker scelto, la lista parte da lui.
    finestra.impostazioni["scheda_audio"] = {"cast": "a1b2", "nome": "ovunque", "pc": {}}
    scelta = _SceltaFinta(None)
    monkeypatch.setattr(modulo, "FinestraScelta", scelta)
    finestra._cambia_impostazione("scheda_audio", _ListaFinta())
    assert scelta.aperture[0][2] == 4 and _ultima(finestra) == "Scheda audio non cambiata."


@pytest.mark.skipif(not os.path.isfile(TURBO_OUTRUN), reason="serve la collezione HVSC")
def test_sullo_speaker_il_sottobrano_seguente(finestra, tmp_path):
    # Con GabryBar, finito il sottobrano 4 ripartiva il primo: il lettore
    # lontano cancellava il sottobrano a fine brano, e la plancia trovava il
    # SID invece del 4 (Gabriele, 2.6.4).
    import shutil

    cartella = tmp_path / "sid"
    cartella.mkdir()
    shutil.copy(TURBO_OUTRUN, cartella)
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "sid", data={"tipo": "cartella", "percorso": str(cartella), "caricato": False})
    finestra.albero.SetItemHasChildren(nodo, True)
    finestra.albero.Expand(nodo)
    voce_file = next(finestra._figli(nodo))
    finestra.albero.Expand(voce_file)
    speaker = _SpeakerFinto()
    finestra._speaker_collegato(_CUCINA, speaker, True, None)
    finestra._seleziona(list(finestra._figli(voce_file))[3])
    _premi(finestra, "x")
    assert speaker.chiamate[-1][1] == "Turbo_Outrun.sid" and speaker.sottobrano == 4
    speaker.finisce()
    finestra._brano_finito()
    assert speaker.chiamate[-1][1] == "Turbo_Outrun.sid" and speaker.sottobrano == 5
    assert _etichette(finestra, voce_file)[4].endswith(", in riproduzione")


def test_lo_speaker_cast(finestra, monkeypatch, tmp_path, suoni_annotati, equalizzatore_annotato, sintesi_finta):
    brano = tmp_path / "canzone.wav"
    _wav(brano, 30)
    finestra._suona_file(str(brano), str(tmp_path))
    assert _aspetta(lambda: (finestra.motore.posizione or 0) > 0.2)
    speaker = _SpeakerFinto()
    finestra._speaker_collegato(_CUCINA, speaker, True, None)
    # La musica passa allo speaker da dove era, e la scelta si salva con la
    # scheda del PC, che resta per gli effetti.
    assert finestra.motore.lontano is speaker and speaker.chiamate[0][:2] == ("suona", "canzone.wav") and speaker.chiamate[0][2] > 0.1
    assert finestra.impostazioni["scheda_audio"] == {"cast": "6d9b1c3e", "nome": "Cucina", "pc": {}}
    assert _ultima(finestra) == ("Suono su Cucina, speaker Cast, Google Home Speaker. Gli effetti restano sul PC; "
                                 "dissolvenza, equalizzatore, velocità e tono sullo speaker non valgono.")
    assert suoni_annotati[-1] == "scheda_audio" and finestra._statistiche.dati["conti"]["speaker_scelti"] == 1
    assert finestra._scheda_per_le_statistiche == "Speaker Cucina"
    assert finestra._riga_dell_impostazione("scheda_audio") == "Scheda audio: Cucina, speaker Cast"
    # Ctrl e Maiuscolo con M cambiano il volume dello speaker, da 0 a 100.
    _tasto(finestra, "m", maiuscolo=True)
    assert speaker.volume == 45 and _ultima(finestra) == "Volume di Cucina 45." and equalizzatore_annotato[-1] == ("volume", 45)
    speaker.volume = 100
    _tasto(finestra, "m", maiuscolo=True)
    assert _ultima(finestra) == "Volume di Cucina già al massimo, 100. Oltre il 100 si amplifica solo sulle schede del PC."
    # Velocita', tono, equalizzatore e dissolvenza sullo speaker non valgono:
    # lo dicono anche alla sintesi e al braille (collaudo della 2.6.0).
    for carattere, cosa in (("a", "La velocità"), ("f", "Il tono"), ("o", "L'equalizzatore"), ("u", "L'equalizzatore"), ("l", "La dissolvenza"),
                            ("k", "La dissolvenza")):
        for ctrl in (False, True):
            _tasto(finestra, carattere, maiuscolo=not ctrl, ctrl=ctrl)
            assert _ultima(finestra) == f"{cosa} su Cucina non vale: vale sulle schede del PC."
            assert sintesi_finta.detti[-1] == ("nvda", _ultima(finestra)) and suoni_annotati[-1] == "non_disponibile"
    assert finestra.impostazioni["velocita"] == 1.0 and not finestra.impostazioni["dissolvenza"]["accesa"]
    # I tasti da soli dicono il valore, e che sullo speaker non vale.
    for carattere in "afuopkl":
        assert _premi(finestra, carattere).endswith(". Su Cucina non vale: vale sulle schede del PC."), carattere
    assert "non vale" not in _premi(finestra, "q") and "non vale" not in _premi(finestra, "m")
    # M dice il volume dello speaker; Ctrl e Alt lo portano a zero, Ctrl e
    # Maiuscolo a quello di prima (issue 38).
    speaker.volume = 60
    assert _premi(finestra, "m") == "Volume di Cucina 60, da 0 a 100."
    _tasto(finestra, "m", ctrl=True, alt=True)
    assert speaker.volume == 0 and _ultima(finestra) == "Volume di Cucina 0."
    _tasto(finestra, "m", ctrl=True, maiuscolo=True)
    assert speaker.volume == 60 and _ultima(finestra) == "Volume di Cucina 60."
    # Lo speaker che non risponde: la musica torna sul PC da dove era.
    speaker.posizione = 12.0
    finestra._speaker_perso(OSError("spento"))
    assert finestra.motore.lontano is None and finestra.motore.in_corso == str(brano) and speaker.chiamate[-1] == ("chiudi", False)
    assert _ultima(finestra) == "Lo speaker Cucina non risponde più: suono sul PC, da dove eri."
    assert suoni_annotati[-1] == "scheda_sparita" and finestra._speaker_atteso == "6d9b1c3e"
    assert _aspetta(lambda: abs((finestra.motore.posizione or 0) - 12) < 1.5)
    # Quando torna la musica ci rientra, e l'assenza conta per il primato.
    altro = _SpeakerFinto()
    finestra._speaker_collegato(_CUCINA, altro, False, None)
    assert finestra.motore.lontano is altro and finestra._speaker_atteso is None
    assert _ultima(finestra) == "Lo speaker Cucina è tornato: la musica suona di nuovo lì." and suoni_annotati[-1] == "scheda_tornata"
    assert "assenza_della_scelta" in finestra._statistiche.dati["record"]
    # Una scheda del PC scelta dalla lista riporta la musica sul PC.
    _uscite_finte(finestra, monkeypatch, [_esito(AUTOMATICA, automatica=True)])
    finestra._usa_la_scheda({}, _ListaFinta())
    assert finestra.motore.lontano is None and finestra.motore.in_corso == str(brano) and altro.chiamate[-1] == ("chiudi", False)
    assert finestra.impostazioni["scheda_audio"] == {}


def test_lo_speaker_atteso_all_avvio(finestra, monkeypatch):
    # Lo speaker scelto che all'avvio non c'e': si suona sul PC, e quando
    # la ricerca lo vede ci si collega (1.119.0).
    finestra.impostazioni["scheda_audio"] = {"cast": "6d9b1c3e", "nome": "Cucina", "pc": {}}
    finestra._speaker_atteso = "6d9b1c3e"
    finestra._speaker_non_ancora_arrivato()
    assert _ultima(finestra) == "Lo speaker scelto, Cucina, non c'è: suono sul PC finché non compare."
    assert finestra._riga_dell_impostazione("scheda_audio") == "Scheda audio: Cucina, speaker Cast, non c'è: uso il PC"
    collegati = []
    monkeypatch.setattr(finestra, "_collega_lo_speaker", lambda voce, salva=False, genitore=None: collegati.append((voce["nome"], salva)))
    finestra._ricerca_cast = _RicercaCastFinta([_OVUNQUE])
    finestra._apparecchi_cambiati()
    assert collegati == []
    finestra._ricerca_cast.elenco.append(_CUCINA)
    finestra._apparecchi_cambiati()
    assert collegati == [("Cucina", False)]


def test_velocita_e_tono_coi_tasti(finestra, suoni_annotati):
    righe = len(finestra._righe)
    assert _premi(finestra, "a", maiuscolo=True) == "Velocità 1.05."
    assert _premi(finestra, "a", maiuscolo=True) == "Velocità 1.1."
    assert finestra.motore.velocita == 1.1 and finestra.impostazioni["velocita"] == 1.1
    # La riga della velocita' si riscrive: una sola, per il display braille.
    assert len(finestra._righe) == righe + 1
    assert _premi(finestra, "a", ctrl=True) == "Velocità 1.05."
    assert _premi(finestra, "a", ctrl=True, maiuscolo=True) == "Velocità 1, la normale."
    assert suoni_annotati[-4:] == ["velocita_su", "velocita_su", "velocita_giu", "velocita_normale"]
    assert finestra.motore.velocita == 1.0
    for _ in range(11):
        _tasto(finestra, "a", ctrl=True)
    assert _ultima(finestra) == "Velocità già al minimo, 0.5." and suoni_annotati[-1] == "velocita_al_limite"
    assert finestra.motore.velocita == 0.5 and _salvate(finestra)["velocita"] == 0.5
    # Una velocita' fuori passo, scritta a mano nel file, arriva al limite.
    finestra.impostazioni["velocita"] = 1.98
    assert _premi(finestra, "a", maiuscolo=True) == "Velocità 2."
    assert _premi(finestra, "a", maiuscolo=True) == "Velocità già al massimo, 2."
    assert len(finestra._righe) == righe + 1
    # H alza e F abbassa, come D e A per la velocita' (1.58.1).
    assert _premi(finestra, "f", maiuscolo=True) == "Tono +1 semitono."
    assert _premi(finestra, "f", maiuscolo=True) == "Tono +2 semitoni."
    assert finestra.motore.tono == 2 and len(finestra._righe) == righe + 2
    assert _premi(finestra, "f", ctrl=True) == "Tono +1 semitono."
    assert _premi(finestra, "f", ctrl=True, maiuscolo=True) == "Tono 0 semitoni, il normale."
    assert suoni_annotati[-4:] == ["tono_su", "tono_su", "tono_giu", "tono_normale"]
    for _ in range(13):
        _tasto(finestra, "f", ctrl=True)
    assert _ultima(finestra) == "Tono già al minimo, -12 semitoni." and suoni_annotati[-1] == "tono_al_limite"
    assert finestra.motore.tono == -12 and _salvate(finestra)["tono"] == -12
    for _ in range(25):
        _tasto(finestra, "f", maiuscolo=True)
    assert _ultima(finestra) == "Tono già al massimo, +12 semitoni." and finestra.motore.tono == 12
    # Le righe di stato stanno nei quaranta caratteri del display braille.
    assert all(len(_senza_ora(r)) <= 40 for r in finestra._righe[righe:])


def test_equalizzatore_coi_tasti(finestra, suoni_annotati, equalizzatore_annotato):
    righe = len(finestra._righe)
    # Si parte dalla prima banda, e U li' si ferma.
    assert _premi(finestra, "u", ctrl=True) == "Banda 1, 60 Hz: 0 dB. È la prima."
    assert suoni_annotati[-1] == "banda_al_limite"
    assert _premi(finestra, "u", maiuscolo=True) == "Banda 2, 150 Hz: 0 dB."
    assert _premi(finestra, "u", maiuscolo=True) == "Banda 3, 400 Hz: 0 dB."
    assert _premi(finestra, "o", maiuscolo=True) == "Banda 3, 400 Hz: +1 dB."
    # I suoni al volo: la banda scelta e il guadagno dato (1.58.0).
    assert equalizzatore_annotato == [("banda", 1), ("banda", 2), ("guadagno", 1)]
    assert finestra.motore.bande == [0, 0, 1, 0, 0, 0, 0]
    for _ in range(12):
        _tasto(finestra, "o", maiuscolo=True)
    assert _ultima(finestra) == "Banda 3, 400 Hz: +12 dB, il massimo." and suoni_annotati[-1] == "guadagno_al_limite"
    assert _premi(finestra, "o", ctrl=True) == "Banda 3, 400 Hz: +11 dB." and equalizzatore_annotato[-1] == ("guadagno", 11)
    for _ in range(4):
        _tasto(finestra, "u", maiuscolo=True)
    assert _premi(finestra, "u", maiuscolo=True) == "Banda 7, 12000 Hz: 0 dB. È l'ultima."
    for _ in range(13):
        _tasto(finestra, "o", ctrl=True)
    assert _ultima(finestra) == "Banda 7, 12000 Hz: -12 dB, il minimo."
    assert finestra.motore.bande == [0, 0, 11, 0, 0, 0, -12] and _salvate(finestra)["bande"] == [0, 0, 11, 0, 0, 0, -12]
    assert _premi(finestra, "u", ctrl=True) == "Banda 6, 6000 Hz: 0 dB." and equalizzatore_annotato[-1] == ("banda", 5)
    _tasto(finestra, "u", maiuscolo=True)
    assert _premi(finestra, "o", ctrl=True, maiuscolo=True) == "Banda 7, 12000 Hz: 0 dB, azzerata." and suoni_annotati[-1] == "banda_azzerata"
    assert finestra.motore.bande == [0, 0, 11, 0, 0, 0, 0]
    assert _premi(finestra, "p", ctrl=True, maiuscolo=True) == "Equalizzatore azzerato, tutte a 0 dB." and suoni_annotati[-1] == "bande_azzerate"
    assert finestra.motore.bande == [0] * 7 and _salvate(finestra)["bande"] == [0] * 7
    # Una riga sola, riscritta, e nei quaranta caratteri.
    assert len(finestra._righe) == righe + 1 and len(_ultima(finestra)) <= 40


def test_dissolvenza_coi_tasti(finestra, suoni_annotati):
    # Issue 38 (2.0.0): L la dissolvenza, Maiuscolo la accende e Ctrl la
    # spegne; K la sua durata, di mezzo secondo alla volta.
    assert finestra.motore.dissolvenza == 0
    assert _premi(finestra, "l") == "Dissolvenza spenta, 4 secondi."
    assert _premi(finestra, "l", maiuscolo=True) == "Dissolvenza accesa, 4 secondi."
    assert suoni_annotati[-1] == "dissolvenza_accesa" and finestra.motore.dissolvenza == 4.0
    assert _salvate(finestra)["dissolvenza"] == {"accesa": True, "secondi": 4.0}
    assert _premi(finestra, "l", maiuscolo=True) == "La dissolvenza è già accesa, 4 secondi."
    assert _premi(finestra, "k", maiuscolo=True) == "Dissolvenza accesa, 4.5 secondi."
    assert suoni_annotati[-1] == "dissolvenza_durata" and finestra.motore.dissolvenza == 4.5
    assert _premi(finestra, "k", alt=True) == "Dissolvenza accesa, 15 secondi."
    assert _premi(finestra, "k", maiuscolo=True) == "Durata della dissolvenza già al massimo, 15 secondi." and suoni_annotati[-1] == "nessun_altro_brano"
    assert _premi(finestra, "k") == "Durata della dissolvenza 15 secondi, da 0.5 secondi a 15 secondi; la dissolvenza è accesa."
    assert _premi(finestra, "k", ctrl=True, alt=True) == "Dissolvenza accesa, 0.5 secondi."
    assert _premi(finestra, "k", ctrl=True) == "Durata della dissolvenza già al minimo, 0.5 secondi."
    assert _premi(finestra, "k", ctrl=True, maiuscolo=True) == "Dissolvenza accesa, 4 secondi."
    assert _premi(finestra, "l", ctrl=True) == "Dissolvenza spenta, 4 secondi."
    assert suoni_annotati[-1] == "dissolvenza_spenta" and finestra.motore.dissolvenza == 0
    # La durata cambia anche a dissolvenza spenta, e resta.
    assert _premi(finestra, "k", ctrl=True) == "Dissolvenza spenta, 3.5 secondi."
    assert finestra.motore.dissolvenza == 0 and _salvate(finestra)["dissolvenza"] == {"accesa": False, "secondi": 3.5}
    assert _premi(finestra, "l", maiuscolo=True) == "Dissolvenza accesa, 3.5 secondi." and finestra.motore.dissolvenza == 3.5


def test_impostazioni_di_velocita_tono_equalizzatore_e_dissolvenza(finestra, monkeypatch, suoni_annotati):
    campo, lista = _cambia(finestra, monkeypatch, "velocita", "1.07")
    assert campo.aperture[0]["testo"] == "1" and "Adesso è 1." in campo.aperture[0]["istruzioni"]
    assert campo.aperture[0]["istruzioni"][-1] == modulo.REGOLA_DEL_DOLLARO
    assert finestra.motore.velocita == 1.05 and _salvate(finestra)["velocita"] == 1.05
    assert lista.righe["velocita"] == "Velocità: 1.05"
    assert _ultima(finestra) == "La velocità ora è 1.05. Velocità: 1.07 va a passi di 0.05, ho messo 1.05."
    campo, lista = _cambia(finestra, monkeypatch, "tono", "su", "+15")
    assert [a["testo"] for a in campo.aperture] == ["0", "su"]
    assert campo.aperture[1]["titolo"] == "Tono: su non è un numero; scrivi un numero intero da -12 a +12. Tono"
    assert finestra.motore.tono == 12 and _salvate(finestra)["tono"] == 12 and lista.righe["tono"] == "Tono: +12 semitoni"
    assert _ultima(finestra) == "Il tono ora è di +12 semitoni. Tono: +15 è oltre il massimo, ho messo +12."
    campo, _lista = _cambia(finestra, monkeypatch, "tono", "0")
    assert campo.aperture[0]["testo"] == "+12" and _ultima(finestra) == "Il tono ora è di 0 semitoni, il normale."
    campo, lista = _cambia(finestra, monkeypatch, "bande", "1 2 3", "0 0 +2 0 0 0 -3")
    assert campo.aperture[0]["testo"] == "0 0 0 0 0 0 0"
    assert campo.aperture[1]["titolo"].startswith("Equalizzatore: 1 2 3 sono 3 valori;")
    assert finestra.motore.bande == [0, 0, 2, 0, 0, 0, -3] and _salvate(finestra)["bande"] == [0, 0, 2, 0, 0, 0, -3]
    assert lista.righe["bande"] == "Equalizzatore: 0 0 +2 0 0 0 -3 dB"
    assert _ultima(finestra) == "L'equalizzatore ora è 0 0 +2 0 0 0 -3 dB."
    campo, _lista = _cambia(finestra, monkeypatch, "bande", "")
    assert campo.aperture[0]["testo"] == "0 0 +2 0 0 0 -3"
    assert finestra.motore.bande == [0] * 7 and _ultima(finestra) == "L'equalizzatore ora è piatto, tutte le bande a 0 dB."
    campo, lista = _cambia(finestra, monkeypatch, "dissolvenza", "2,5")
    assert campo.aperture[0]["testo"] == "spenta, 4 secondi"
    assert finestra.motore.dissolvenza == 2.5 and _salvate(finestra)["dissolvenza"] == {"accesa": True, "secondi": 2.5}
    assert lista.righe["dissolvenza"] == "Dissolvenza: accesa, 2.5 secondi"
    assert _ultima(finestra) == "La dissolvenza ora è accesa, 2.5 secondi."
    # No la spegne, e la durata resta per quando si riaccende.
    _cambia(finestra, monkeypatch, "dissolvenza", "no")
    assert finestra.motore.dissolvenza == 0 and finestra.impostazioni["dissolvenza"] == {"accesa": False, "secondi": 2.5}
    assert _ultima(finestra) == "La dissolvenza ora è spenta, 2.5 secondi."
    assert suoni_annotati.count("impostazione_cambiata") == 7


def test_avvio_con_velocita_tono_equalizzatore_e_dissolvenza_salvati(app, tmp_path):
    import json

    from finestra import Finestra

    percorso = tmp_path / modulo.FILE_IMPOSTAZIONI
    percorso.write_text(json.dumps({"velocita": 1.25, "tono": -2, "bande": [3, 0, 0, 0, 0, 0, -4], "dissolvenza": {"accesa": True, "secondi": 2.5}}),
        encoding="utf-8")
    f = Finestra(ao="null", cartella_dati=str(tmp_path))
    try:
        assert (f.motore.velocita, f.motore.tono, f.motore.bande, f.motore.dissolvenza) == (1.25, -2, [3, 0, 0, 0, 0, 0, -4], 2.5)
        assert [_senza_ora(r) for r in f._righe][1] == "Velocità 1.25 e tono -2 semitoni: Ctrl e Maiuscolo con A e con F li riportano al normale."
        assert f._riga_dell_impostazione("bande") == "Equalizzatore: +3 0 0 0 0 0 -4 dB"
        assert f._riga_dell_impostazione("dissolvenza") == "Dissolvenza: accesa, 2.5 secondi"
        f.Close(force=True)
    finally:
        f.Destroy()
    # Solo il tono fuori dal normale, e la dissolvenza spenta: il motore non la fa.
    percorso.write_text(json.dumps({"tono": 3, "dissolvenza": {"accesa": False, "secondi": 2.5}}), encoding="utf-8")
    f = Finestra(ao="null", cartella_dati=str(tmp_path))
    try:
        assert f.motore.velocita == 1.0 and f.motore.dissolvenza == 0
        assert [_senza_ora(r) for r in f._righe][1] == "Tono +3 semitoni: Ctrl e Maiuscolo con F lo riportano al normale."
        f.Close(force=True)
    finally:
        f.Destroy()


def test_avvio_normale_non_dice_niente_di_velocita_e_tono(finestra):
    assert not any(r.startswith(("Velocità", "Tono")) for r in finestra._righe)
    assert (finestra.motore.velocita, finestra.motore.tono, finestra.motore.bande, finestra.motore.dissolvenza) == (1.0, 0, [0] * 7, 0)


def _motore_che_prepara(finestra, monkeypatch):
    """Il motore finto, che sa anche preparare il seguente."""
    suonati = _finto_motore(finestra, monkeypatch)
    preparati = []

    def prepara(percorso, sottobrano=None):
        preparati.append((os.path.basename(percorso), sottobrano))
        return True

    monkeypatch.setattr(finestra.motore, "prepara", prepara)
    return suonati, preparati


def _entra(finestra, percorso, sottobrano=None, sottobrani=None):
    """Il preparato entra, come lo fa entrare il motore: il motore passa a lui
    e poi avvisa la finestra."""
    finestra.motore._in_corso = percorso
    finestra.motore.sottobrano = sottobrano
    finestra.motore.sottobrani = sottobrani
    finestra._passaggio(percorso, sottobrano)


def test_passaggio_con_la_dissolvenza(finestra, monkeypatch, suoni_annotati):
    suonati, preparati = _motore_che_prepara(finestra, monkeypatch)
    rock, jazz = _playlist_di_prova(finestra, ("a.mp3", "b.mp3"), ("x.mp3", "y.mp3"))
    prima, seconda = finestra.archivio.playlist
    finestra._suona(prima, prima.brani[0])
    finestra._prepara_il_seguente()
    assert preparati == [("b.mp3", None)]
    # Il preparato entra: la coda passa a lui, senza suonarlo di nuovo, e la
    # plancia lo dice.
    _entra(finestra, prima.brani[1].percorso)
    assert finestra.coda.corrente is prima.brani[1] and suonati == [("a.mp3", None)]
    assert suoni_annotati[-1] == "brano_seguente_da_solo"
    assert _ultima(finestra) == f"In riproduzione: {prima.brani[1].percorso}, 2 di 2, playlist {prima.nome}."
    assert finestra.albero.GetItemText(_voce_di(finestra, rock, "b.mp3")) == "b.mp3, in riproduzione"
    # La plancia cambia dopo la preparazione: x diventa saltato, e al passaggio
    # si suona il giusto, y, che entra sfumando dal punto in cui si e'.
    finestra._prepara_il_seguente()
    assert preparati[-1] == ("x.mp3", None)
    seconda.brani[0].saltato = True
    _entra(finestra, seconda.brani[0].percorso)
    assert suonati[-1] == ("y.mp3", None) and finestra.coda.corrente is seconda.brani[1]
    assert suoni_annotati[-1] == "brano_seguente_da_solo"
    # Un avviso superato non conta: dopo la preparazione, B ha suonato altro.
    seconda.brani[0].saltato = False
    finestra._suona(prima, prima.brani[1])
    finestra._prepara_il_seguente()
    assert preparati[-1] == ("x.mp3", None)
    _tasto(finestra, "b")
    righe = list(finestra._righe)
    _entra(finestra, seconda.brani[0].percorso)
    assert finestra._righe == righe and finestra.coda.corrente is seconda.brani[0]
    # Senza piu' niente da suonare nella plancia, al passaggio il brano che
    # entra si scarta: il motore rimette quello che esce, che finisce da solo,
    # e solo alla sua fine vera la console dice Fine.
    annullati = []

    def annulla_il_passaggio():
        annullati.append(os.path.basename(finestra.motore.in_corso))
        finestra.motore._in_corso = prima.brani[1].percorso
        return True

    finestra._suona(prima, prima.brani[1])
    finestra._prepara_il_seguente()
    finestra.albero.Collapse(jazz)
    righe = list(finestra._righe)
    with monkeypatch.context() as patch:
        patch.setattr(finestra.motore, "annulla_il_passaggio", annulla_il_passaggio)
        _entra(finestra, seconda.brani[0].percorso)
    assert annullati == ["x.mp3"] and finestra._righe == righe
    assert finestra.motore.in_corso == prima.brani[1].percorso and finestra.coda.corrente is prima.brani[1]
    finestra.motore._in_corso = None
    finestra._brano_finito()
    assert suoni_annotati[-1] == "fine_playlist" and _ultima(finestra) == "Fine: davanti non c'è altro da suonare."
    # Se chi esce non c'e' piu', il motore ferma tutto e il Fine arriva subito.
    finestra.albero.Expand(jazz)
    finestra._suona(prima, prima.brani[1])
    finestra._prepara_il_seguente()
    finestra.albero.Collapse(jazz)
    _entra(finestra, seconda.brani[0].percorso)
    assert finestra.motore.in_corso is None and finestra.coda.corrente is prima.brani[1]
    assert suoni_annotati[-1] == "fine_playlist" and _ultima(finestra) == "Fine: davanti non c'è altro da suonare."
    # Alla fine della lista non c'e' niente da preparare.
    preparati.clear()
    finestra._suona(seconda, seconda.brani[1])
    finestra._prepara_il_seguente()
    assert not preparati


def test_passaggio_con_la_dissolvenza_nel_loop(finestra, monkeypatch, suoni_annotati):
    _suonati, preparati = _motore_che_prepara(finestra, monkeypatch)
    _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"))
    pl = finestra.archivio.playlist[0]
    finestra.coda.loop_playlist, finestra.coda.punto_a, finestra.coda.punto_b = pl, pl.brani[0], pl.brani[1]
    finestra._suona(pl, pl.brani[1])
    finestra._prepara_il_seguente()
    assert preparati == [("a.mp3", None)]
    _entra(finestra, pl.brani[0].percorso)
    assert finestra.coda.corrente is pl.brani[0] and suoni_annotati[-1] == "ritorno_al_punto_a"


def test_riproduzione_casuale_con_la_dissolvenza_tiene_la_scelta(finestra, monkeypatch, suoni_annotati):
    suonati, preparati = _motore_che_prepara(finestra, monkeypatch)
    _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3", "d.mp3"))
    pl = finestra.archivio.playlist[0]
    finestra.impostazioni["casuale"] = True
    finestra.impostazioni["modello_casuale"] = "totale"
    estratti = iter([2, 0, 1])
    finestra._a_caso = lambda candidati: candidati[next(estratti)]
    finestra._suona(pl, pl.brani[0])
    finestra._prepara_il_seguente()
    assert preparati == [("d.mp3", None)]
    # Al passaggio il ricontrollo trova la stessa scelta, senza estrarre di
    # nuovo: entra il preparato, e non si suona altro.
    _entra(finestra, pl.brani[3].percorso)
    assert finestra.coda.corrente is pl.brani[3] and suonati == [("a.mp3", None)]
    assert suoni_annotati[-1] == "brano_seguente_da_solo"
    # Se il brano scelto non si puo' piu' suonare, si estrae di nuovo.
    finestra._prepara_il_seguente()
    assert preparati[-1] == ("a.mp3", None)
    pl.brani[0].saltato = True
    _entra(finestra, pl.brani[0].percorso)
    assert suonati[-1] == ("c.mp3", None) and finestra.coda.corrente is pl.brani[2]


def test_passaggio_al_giusto_che_e_lo_stesso_file(finestra, monkeypatch, suoni_annotati):
    """Al ricontrollo il seguente giusto e' lo stesso file del preparato, in
    un'altra playlist: suona gia' dall'inizio, e si sposta solo la coda,
    senza farlo ripartire."""
    suonati, preparati = _motore_che_prepara(finestra, monkeypatch)
    _playlist_di_prova(finestra, ("a.mp3", "b.mp3"), ("b.mp3", "y.mp3"))
    prima, seconda = finestra.archivio.playlist
    finestra._suona(prima, prima.brani[0])
    finestra._prepara_il_seguente()
    assert preparati == [("b.mp3", None)]
    prima.brani[1].saltato = True
    _entra(finestra, prima.brani[1].percorso)
    assert suonati == [("a.mp3", None)]
    assert finestra.coda.playlist is seconda and finestra.coda.corrente is seconda.brani[0]
    assert suoni_annotati[-1] == "brano_seguente_da_solo"
    assert _ultima(finestra) == f"In riproduzione: {seconda.brani[0].percorso}, 1 di 2, playlist {seconda.nome}."


def _sid_finto(percorso, sottobrani, iniziale):
    """Un SID con la sola intestazione PSID, che basta per i sottobrani: il
    motore finto non lo suona."""
    intestazione = bytearray(0x7C)
    intestazione[0:4] = b"PSID"
    intestazione[0x04:0x06] = (2).to_bytes(2, "big")
    intestazione[0x06:0x08] = (0x7C).to_bytes(2, "big")
    intestazione[0x0E:0x10] = sottobrani.to_bytes(2, "big")
    intestazione[0x10:0x12] = iniziale.to_bytes(2, "big")
    percorso.write_bytes(bytes(intestazione) + b"\x00\x10\x60")
    return str(percorso)


def test_passaggio_al_sid_come_brano_in_un_altra_playlist(finestra, monkeypatch, tmp_path, suoni_annotati):
    """Il preparato e' un SID suonato come brano, che il motore fa entrare con
    il suo sottobrano iniziale; al ricontrollo il seguente giusto e' lo
    stesso SID, come brano, in un'altra playlist: e' gia' entrato, e si
    sposta solo la coda, senza suonarlo di nuovo. Prima la guardia vedeva
    un sottobrano diverso (nessuno contro l'iniziale) e lo richiedeva al
    motore, che lo fa ripartire da capo."""
    suonati, preparati = _motore_che_prepara(finestra, monkeypatch)
    sid = _sid_finto(tmp_path / "s.sid", sottobrani=3, iniziale=2)
    _playlist_di_prova(finestra, ("a.mp3", sid), (sid, "y.mp3"))
    prima, seconda = finestra.archivio.playlist
    finestra._suona(prima, prima.brani[0])
    finestra._prepara_il_seguente()
    assert preparati == [("s.sid", None)]
    prima.brani[1].saltato = True
    _entra(finestra, sid, 2, 3)
    assert suonati == [("a.mp3", None)]
    assert finestra.coda.playlist is seconda and finestra.coda.corrente is seconda.brani[0]
    assert suoni_annotati[-1] == "brano_seguente_da_solo"
    assert _ultima(finestra) == f"In riproduzione: {sid}, 1 di 2, playlist {seconda.nome}. Sottobrano 2 di 3."


@pytest.mark.skipif(not os.path.isfile(TURBO_OUTRUN), reason="serve la collezione HVSC")
def test_passaggio_con_la_dissolvenza_fra_i_sottobrani(finestra, monkeypatch, tmp_path, suoni_annotati):
    """Al passaggio il motore ha gia' il sottobrano che entra: il ricontrollo
    parte da quello che esce, o troverebbe il seguente del seguente."""
    import shutil

    suonati, preparati = _motore_che_prepara(finestra, monkeypatch)
    cartella = tmp_path / "sid"
    cartella.mkdir()
    shutil.copy(TURBO_OUTRUN, cartella)
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "sid", data={"tipo": "cartella", "percorso": str(cartella), "caricato": False})
    finestra.albero.SetItemHasChildren(nodo, True)
    finestra.albero.Expand(nodo)
    voce_sid = next(finestra._figli(nodo))
    dati = finestra._dati(voce_sid)
    finestra.albero.Expand(voce_sid)
    finestra._suona(dati["playlist"], dati["brano"], sottobrano=3)
    finestra._prepara_il_seguente()
    assert preparati == [("Turbo_Outrun.sid", 4)]
    _entra(finestra, dati["brano"].percorso, 4, 12)
    assert suonati == [("Turbo_Outrun.sid", 3)]
    assert suoni_annotati[-1] == "brano_seguente_da_solo" and _ultima(finestra).endswith("Sottobrano 4 di 12.")


def test_passaggio_vero_con_la_dissolvenza(finestra, tmp_path, suoni_annotati):
    """Il motore vero, sull'uscita nulla: il seguente si prepara, entra
    sfumando e la coda lo segue; alla fine dell'ultimo la lista finisce."""
    a, b = tmp_path / "a.wav", tmp_path / "b.wav"
    _wav(a, secondi=2)
    _wav(b, secondi=2)
    finestra._aggiungi(None, [str(a), str(b)])
    pl = finestra.archivio.playlist[0]
    finestra.impostazioni["dissolvenza"] = {"accesa": True, "secondi": 0.5}
    finestra._applica_la_dissolvenza()
    finestra._suona(pl, pl.brani[0])
    assert _aspetta(lambda: finestra.coda.corrente is pl.brani[1], secondi=10)
    assert finestra.motore.in_corso == str(b)
    assert suoni_annotati[-1] == "brano_seguente_da_solo"
    assert _ultima(finestra) == f"In riproduzione: {b}, 2 di 2, playlist {pl.nome}."
    assert _aspetta(lambda: _ultima(finestra) == "Fine: davanti non c'è altro da suonare.", secondi=10)
    assert suoni_annotati[-1] == "fine_playlist"


def test_passaggio_vero_ricontrolla_la_plancia(finestra, tmp_path, suoni_annotati):
    """Il motore vero: preparato b, b diventa saltato prima del passaggio, e
    al passaggio si suona c, che entra sfumando al posto di b."""
    wav = [tmp_path / f"{nome}.wav" for nome in "abc"]
    for percorso in wav:
        _wav(percorso, secondi=2)
    nodo, = _playlist_di_prova(finestra, [str(p) for p in wav])
    pl = finestra.archivio.playlist[0]
    finestra.impostazioni["dissolvenza"] = {"accesa": True, "secondi": 0.5}
    finestra._applica_la_dissolvenza()
    finestra._suona(pl, pl.brani[0])
    assert _aspetta(lambda: finestra._preparato is not None, secondi=10)
    assert finestra._preparato[1] is pl.brani[1]
    pl.brani[1].saltato = True
    assert _aspetta(lambda: finestra.coda.corrente is pl.brani[2], secondi=10)
    assert _aspetta(lambda: finestra.motore.in_corso == str(wav[2]) and (finestra.motore.posizione or 0) > 0.2, secondi=10)
    assert suoni_annotati[-1] == "brano_seguente_da_solo"
    assert finestra.albero.GetItemText(_voce_di(finestra, nodo, "c.wav")).endswith("in riproduzione")


def test_passaggio_vero_senza_piu_un_seguente(finestra, monkeypatch, tmp_path, suoni_annotati):
    """Il motore vero: preparato b, b diventa saltato prima del passaggio, e
    davanti non c'e' altro. b si scarta, a arriva in fondo, e solo dopo la
    console dice Fine, come senza la dissolvenza."""
    wav = [tmp_path / f"{nome}.wav" for nome in "ab"]
    for percorso in wav:
        _wav(percorso, secondi=3)
    _playlist_di_prova(finestra, [str(p) for p in wav])
    pl = finestra.archivio.playlist[0]
    finestra.impostazioni["dissolvenza"] = {"accesa": True, "secondi": 1.0}
    finestra._applica_la_dissolvenza()
    passaggi = []
    passaggio = finestra._passaggio

    def spia(percorso, sottobrano):
        passaggi.append(os.path.basename(percorso))
        passaggio(percorso, sottobrano)

    monkeypatch.setattr(finestra, "_passaggio", spia)
    inizio = time.time()
    finestra._suona(pl, pl.brani[0])
    assert _aspetta(lambda: finestra._preparato is not None, secondi=10)
    pl.brani[1].saltato = True
    posizioni = []

    def finito():
        if finestra.motore.in_corso == str(wav[0]):
            posizioni.append(finestra.motore.posizione or 0)
        return _ultima(finestra) == "Fine: davanti non c'è altro da suonare."

    assert _aspetta(finito, secondi=10)
    # Il passaggio e' cominciato a 1,5 secondi dalla fine di a; prima Fine
    # arrivava li', e a si interrompeva di colpo.
    assert passaggi == ["b.wav"]
    assert time.time() - inizio > 2.3 and max(posizioni) > 2.3
    assert suoni_annotati[-1] == "fine_playlist" and finestra.coda.corrente is pl.brani[0]
    assert finestra.motore.in_corso is None and all(lettore.percorso is None for lettore in finestra.motore._lettori)


def test_con_la_dissolvenza_sfumano_stop_pausa_da_capo_e_marker(finestra, monkeypatch, tmp_path):
    """Con la dissolvenza accesa (1.58.0) V, C, X da capo e i salti ai marker
    del brano in corso chiedono la sfumatura al motore; spenta, restano
    netti. Il motore e' quello vero, su ao=null; qui si guarda cosa chiede
    la finestra."""
    pl, _voce = _brano_con_marker(finestra, tmp_path, [1.0, 3.0])
    finestra.motore.vai_a(0.5)
    finestra.motore.pausa(False)
    assert _aspetta(lambda: not finestra.motore.in_pausa and 0.4 < (finestra.motore.posizione or 0) < 0.9)
    chiamate = []
    vero_suona, vera_pausa, vero_stop = finestra.motore.suona, finestra.motore.pausa, finestra.motore.stop
    monkeypatch.setattr(finestra.motore, "suona", lambda *a, **k: chiamate.append(("suona", k.get("inizio"), k.get("sfuma_lo_stesso"))) or vero_suona(*a, **k))
    monkeypatch.setattr(finestra.motore, "vai_a", lambda s: chiamate.append(("vai_a", s)))
    monkeypatch.setattr(finestra.motore, "pausa", lambda valore=None, sfumando=False: chiamate.append(("pausa", sfumando)) or vera_pausa(valore, sfumando))
    monkeypatch.setattr(finestra.motore, "stop", lambda sfumando=False: chiamate.append(("stop", sfumando)) or vero_stop(sfumando))
    # Spenta: il marker e' un salto netto.
    _tasto(finestra, "y", maiuscolo=True)
    assert chiamate[-1][0] == "vai_a"
    _premi(finestra, "l", maiuscolo=True)
    assert finestra.motore.dissolvenza > 0
    _tasto(finestra, "y", maiuscolo=True)
    assert chiamate[-1] == ("suona", 1.0, True)
    # X sul brano che suona lo fa ripartire da capo, sfumando.
    finestra._seleziona(next(finestra._figli(finestra._nodo_della_playlist(pl))))
    _tasto(finestra, "x")
    assert chiamate[-1] == ("suona", None, True)
    _tasto(finestra, "c")
    assert chiamate[-1] == ("pausa", True)
    _tasto(finestra, "v")
    assert chiamate[-1] == ("stop", True)


def test_dopo_un_salto_lontano_la_console_dice_l_attesa_del_sid(finestra, monkeypatch, suoni_annotati):
    salti = []
    attese = {"secondi": 9.2}
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda _self: r"C:\m\a.sid"))
    monkeypatch.setattr(type(finestra.motore), "posizione", property(lambda _self: 0.5))
    monkeypatch.setattr(type(finestra.motore), "durata", property(lambda _self: 180.0))
    monkeypatch.setattr(finestra.motore, "salta", salti.append)
    monkeypatch.setattr(finestra.motore, "vai_a", salti.append)
    monkeypatch.setattr(finestra.motore, "attesa_del_sid", lambda secondi: attese["secondi"])
    _tasto(finestra, "q", maiuscolo=True)
    assert [_senza_ora(r) for r in finestra._righe[-2:]] == ["Avanti a 0:10 di 3:00.", "Il SID si prepara fino a 0:10: circa 9 secondi."]
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("2:48"))
    assert _premi(finestra, "w") == "Il SID si prepara fino a 2:48: circa 9 secondi."
    # Sotto il secondo e mezzo non si dice niente.
    attese["secondi"] = 1.4
    assert _premi(finestra, "w") == "Vado a 2:48 di 3:00." and suoni_annotati[-1] == "vai_a_tempo"


def _video_finto(finestra, monkeypatch, tracce):
    """Il motore finto del video: un brano in corso con le tracce date, e le
    chiamate annotate in una lista."""
    chiamate = []
    stato = {"in_corso": r"C:\m\film.mkv", "tracce": tracce, "indice": 0}
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda _self: stato["in_corso"]))
    monkeypatch.setattr(finestra.motore, "tracce", lambda: stato["tracce"] if stato["in_corso"] else None)
    monkeypatch.setattr(finestra.motore, "indice_attivo", lambda: stato["indice"])
    monkeypatch.setattr(finestra.motore, "imposta_il_video", lambda finestre: chiamate.append(("video", finestre)))
    monkeypatch.setattr(finestra.motore, "scegli_traccia", lambda tipo, numero: chiamate.append((tipo, numero)))
    monkeypatch.setattr(finestra.motore, "rapporto", lambda valore: chiamate.append(("rapporto", valore)))
    return stato, chiamate


def _tracce(video=True, audio=1, sottotitoli=0, scelto_audio=0, scelto_sub=None):
    return {"video": video,
            "audio": [{"id": i + 1, "lang": "ita" if i == 0 else "eng", "selected": i == scelto_audio, "codec": "aac"} for i in range(audio)],
            "sub": [{"id": i + 1, "lang": "ita", "title": f"Traccia {i + 1}", "selected": i == scelto_sub, "codec": "subrip"} for i in range(sottotitoli)]}


def test_il_video_aspetta_la_chiusura_dei_dialoghi_e_la_ripresa(finestra, monkeypatch, suoni_annotati):
    stato, _chiamate = _video_finto(finestra, monkeypatch, _tracce())
    finestra.impostazioni["video"] = True
    # Con un dialogo aperto la finestra principale e' disabilitata: il video
    # aspetta che torni attiva, per non rubare il fuoco al dialogo (tappa 9).
    finestra.Enable(False)
    try:
        finestra._aggiorna_il_video()
        assert (finestra._video is None or not finestra._video.IsShown()) and finestra._video_rimandato
    finally:
        finestra.Enable(True)
    finestra._all_attivazione(wx.ActivateEvent(wx.wxEVT_ACTIVATE, True))
    wx.Yield()
    assert finestra._video.IsShown() and not finestra._video_rimandato
    # Esc nella finestra la nasconde per il brano, e lo dice.
    finestra._nascondi_a_mano()
    assert not finestra._video.IsShown() and suoni_annotati[-1] == "video_nascosto"
    # Il brano ripreso all'avvio in pausa apre la finestra con X, non subito.
    pausa = [True]
    monkeypatch.setattr(type(finestra.motore), "in_pausa", property(lambda _self: pausa[0]))
    stato["in_corso"] = r"C:\m\altro.mkv"
    finestra._video_in_attesa = stato["in_corso"]
    finestra._aggiorna_il_video()
    assert not finestra._video.IsShown()
    pausa[0] = False
    finestra._riprende_il_video()
    assert finestra._video.IsShown() and finestra._video_in_attesa is None
    finestra._nascondi_il_video()


def test_maiuscolo_f1_accende_il_video_e_ctrl_f1_lo_spegne(finestra, monkeypatch, suoni_annotati):
    stato, chiamate = _video_finto(finestra, monkeypatch, _tracce())
    _tasto(finestra, codice=wx.WXK_F1, maiuscolo=True)
    assert finestra.impostazioni["video"] is True and _salvate(finestra)["video"] is True
    assert "video_acceso" in suoni_annotati
    assert any(_senza_ora(r) == "Video acceso: i video si vedono in una finestra sopra MeTeOra, e i brani da cantare a tutto schermo." for r in finestra._righe)
    video = finestra._video
    assert video is not None and video.IsShown() and video.GetTitle() == "film.mkv, video, MeTeOra"
    assert chiamate[0] == ("video", video.finestre())
    # Maiuscolo accende soltanto, Ctrl spegne (collaudo della 2.0.0).
    _tasto(finestra, codice=wx.WXK_F1, maiuscolo=True)
    assert finestra.impostazioni["video"] is True and video.IsShown()
    assert _ultima(finestra) == "Già così. Video acceso: i video si vedono in una finestra sopra MeTeOra, e i brani da cantare a tutto schermo."
    # Un brano senza video la chiude; uno con il video la riapre, senza ridare
    # al motore le finestre.
    stato["tracce"] = _tracce(video=False)
    finestra._aggiorna_il_video()
    assert not video.IsShown()
    stato["tracce"] = _tracce()
    finestra._aggiorna_il_video()
    assert video.IsShown() and chiamate.count(("video", video.finestre())) == 1
    # Con la dissolvenza il pannello segue il lettore che suona.
    stato["indice"] = 1
    finestra._aggiorna_il_video()
    assert video.pannelli[1].IsShown() and not video.pannelli[0].IsShown()
    # Allo stop sparisce.
    stato["in_corso"] = None
    finestra._aggiorna_il_video()
    assert not video.IsShown()
    # Spento, il motore smette di disegnare, e dei video si sente l'audio.
    stato["in_corso"] = r"C:\m\film.mkv"
    _tasto(finestra, codice=wx.WXK_F1, ctrl=True)
    assert finestra.impostazioni["video"] is False and chiamate[-1] == ("video", None)
    assert suoni_annotati[-1] == "video_spento" and not video.IsShown()
    assert _ultima(finestra) == "Video spento: dei video si sente solo l'audio, e il karaoke non si vede."


def test_esc_nella_finestra_del_video_la_nasconde_per_quel_brano(finestra, monkeypatch, suoni_annotati):
    stato, _chiamate = _video_finto(finestra, monkeypatch, _tracce())
    finestra.impostazioni["video"] = True
    finestra._aggiorna_il_video()
    video = finestra._video
    evento = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
    evento.SetKeyCode(wx.WXK_ESCAPE)
    video._tasto(evento)
    assert not video.IsShown() and not finestra._chiusa
    # Per lo stesso brano non si riapre; per il brano dopo si'.
    finestra._aggiorna_il_video()
    assert not video.IsShown()
    # Maiuscolo con F1, a video acceso, la riapre (2.0.2); e di nuovo Esc.
    _tasto(finestra, codice=wx.WXK_F1, maiuscolo=True)
    assert video.IsShown() and _ultima(finestra) == "Video acceso: i video si vedono in una finestra sopra MeTeOra, e i brani da cantare a tutto schermo."
    video._tasto(evento)
    assert not video.IsShown()
    stato["in_corso"] = r"C:\m\altro.mkv"
    finestra._aggiorna_il_video()
    assert video.IsShown()
    # Gli altri tasti passano alla finestra principale.
    evento = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
    evento.SetUnicodeKey(ord("M"))
    evento.SetKeyCode(ord("M"))
    evento.SetShiftDown(True)
    volume = finestra.motore.volume
    video._tasto(evento)
    assert finestra.motore.volume > volume


def test_d_sceglie_i_sottotitoli_senza_giro(finestra, monkeypatch, suoni_annotati):
    # Issue 38 (2.0.0): D al posto del giro di Maiuscolo con F2. Maiuscolo con
    # D la scelta dopo, Ctrl con D quella prima, Alt con D l'ultima, Ctrl e
    # Alt con D spenti; ci si ferma alla prima e all'ultima.
    stato, chiamate = _video_finto(finestra, monkeypatch, _tracce(video=False, sottotitoli=2))
    assert _premi(finestra, "d") == "Sottotitoli letti spenti; scelta 1 di 3: spenti, 2 tracce."
    _tasto(finestra, "d", maiuscolo=True)
    assert chiamate[-1] == ("sid", "1") and finestra.impostazioni["sottotitoli"] is True
    assert _ultima(finestra) == "Sottotitoli letti, traccia 1 di 2, italiano, Traccia 1, subrip." and suoni_annotati[-1] == "sottotitoli_accesi"
    stato["tracce"] = _tracce(video=False, sottotitoli=2, scelto_sub=0)
    _tasto(finestra, "d", maiuscolo=True)
    assert chiamate[-1] == ("sid", "2")
    stato["tracce"] = _tracce(video=False, sottotitoli=2, scelto_sub=1)
    assert _premi(finestra, "d", maiuscolo=True).startswith("È già l'ultima scelta.") and suoni_annotati[-1] == "nessun_altro_brano"
    assert chiamate[-1] == ("sid", "2")
    _tasto(finestra, "d", ctrl=True)
    assert chiamate[-1] == ("sid", "1")
    _tasto(finestra, "d", ctrl=True, alt=True)
    assert chiamate[-1] == ("sid", "no") and finestra.impostazioni["sottotitoli"] is False
    assert _ultima(finestra) == "Sottotitoli letti spenti." and suoni_annotati[-1] == "sottotitoli_spenti"
    assert _salvate(finestra)["sottotitoli"] is False
    _tasto(finestra, "d", alt=True)
    assert chiamate[-1] == ("sid", "2")
    # Su un brano senza sottotitoli li spegne e li accende per i brani dopo.
    stato["tracce"] = _tracce(video=False)
    _tasto(finestra, "d", ctrl=True)
    assert _ultima(finestra) == "Sottotitoli letti spenti." and finestra.impostazioni["sottotitoli"] is False
    _tasto(finestra, "d", maiuscolo=True)
    assert _ultima(finestra) == "Sottotitoli letti accesi; questo brano non ne ha." and finestra.impostazioni["sottotitoli"] is True
    stato["tracce"] = _tracce(video=False, sottotitoli=1)
    finestra._aggiorna_il_video()
    assert chiamate[-1] == ("sid", "1")


def test_i_sottotitoli_letti_vanno_alla_sintesi_e_nella_console(finestra, sintesi_finta):
    finestra._sottotitolo("Prima riga\ndi prova")
    assert not sintesi_finta.detti
    finestra.impostazioni["sottotitoli"] = True
    finestra._sottotitolo("Prima riga\ndi prova")
    assert sintesi_finta.detti == [("nvda", "Prima riga di prova")] and _ultima(finestra) == "Prima riga di prova"
    # Senza screen reader attivi va alla voce di Windows; scelta a mano, a quella.
    sintesi_finta.attive["nvda"] = False
    finestra._sottotitolo("Seconda")
    assert sintesi_finta.detti[-1] == ("sapi5", "Seconda")
    finestra.impostazioni["sintesi"] = "jaws"
    sintesi_finta.attive["jaws"] = True
    finestra._sottotitolo("Terza")
    assert sintesi_finta.detti[-1] == ("jaws", "Terza")


def test_g_sceglie_la_traccia_audio_senza_giro(finestra, monkeypatch, suoni_annotati):
    # Issue 38 (2.0.0): G al posto del giro di Maiuscolo con F3.
    stato, chiamate = _video_finto(finestra, monkeypatch, _tracce(audio=1))
    _tasto(finestra, "g", maiuscolo=True)
    assert _ultima(finestra) == "Questo brano ha una traccia audio sola." and suoni_annotati[-1] == "non_disponibile"
    stato["tracce"] = _tracce(audio=2, scelto_audio=0)
    assert _premi(finestra, "g").startswith("Traccia audio 1 di 2")
    _tasto(finestra, "g", maiuscolo=True)
    assert chiamate[-1] == ("aid", "2") and _ultima(finestra) == "Traccia audio 2 di 2, inglese, aac." and suoni_annotati[-1] == "traccia_audio"
    stato["tracce"] = _tracce(audio=2, scelto_audio=1)
    assert _premi(finestra, "g", maiuscolo=True) == "È già l'ultima traccia audio: 2 di 2, inglese, aac." and suoni_annotati[-1] == "nessun_altro_brano"
    _tasto(finestra, "g", ctrl=True, alt=True)
    assert chiamate[-1] == ("aid", "1")
    stato["tracce"] = _tracce(audio=2, scelto_audio=0)
    _tasto(finestra, "g", alt=True)
    assert chiamate[-1] == ("aid", "2")
    stato["in_corso"] = None
    _tasto(finestra, "g", maiuscolo=True)
    assert _ultima(finestra) == "Non sta suonando niente."


def test_f5_schermo_intero_e_i_il_rapporto(finestra, monkeypatch, suoni_annotati):
    _stato, chiamate = _video_finto(finestra, monkeypatch, _tracce())
    _tasto(finestra, codice=wx.WXK_F5, maiuscolo=True)
    assert _ultima(finestra) == "La finestra del video non è aperta." and suoni_annotati[-1] == "non_disponibile"
    finestra.impostazioni["video"] = True
    finestra._aggiorna_il_video()
    _tasto(finestra, codice=wx.WXK_F5, maiuscolo=True)
    assert finestra._video.IsFullScreen() and suoni_annotati[-1] == "schermo_intero"
    # Maiuscolo mette lo schermo intero, Ctrl lo toglie (collaudo della 2.0.0).
    _tasto(finestra, codice=wx.WXK_F5, maiuscolo=True)
    assert finestra._video.IsFullScreen() and _ultima(finestra) == "Già così. Video a schermo intero."
    _tasto(finestra, codice=wx.WXK_F5, ctrl=True)
    assert not finestra._video.IsFullScreen() and suoni_annotati[-1] == "schermo_in_finestra" and _ultima(finestra) == "Video in finestra."
    _tasto(finestra, codice=wx.WXK_F5, ctrl=True)
    assert not finestra._video.IsFullScreen() and _ultima(finestra) == "Già così. Video in finestra."
    # Esc a schermo intero lo toglie, come Ctrl con F5.
    _tasto(finestra, codice=wx.WXK_F5, maiuscolo=True)
    esc = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
    esc.SetKeyCode(wx.WXK_ESCAPE)
    finestra._video._tasto(esc)
    assert finestra._video.IsShown() and not finestra._video.IsFullScreen() and _ultima(finestra) == "Video in finestra."
    # Il rapporto dell'immagine con I, senza giro (issue 38).
    for _ in range(3):
        _tasto(finestra, "i", maiuscolo=True)
    assert [c for c in chiamate if c[0] == "rapporto"] == [("rapporto", "16:9"), ("rapporto", "4:3"), ("rapporto", "2.33:1")]
    assert _ultima(finestra) == "Rapporto dell'immagine: 21:9, 4 di 4." and suoni_annotati[-1] == "rapporto"
    assert _premi(finestra, "i", maiuscolo=True) == "È già l'ultimo. Rapporto dell'immagine: 21:9, 4 di 4."
    assert _premi(finestra, "i") == "Rapporto dell'immagine: 21:9, 4 di 4."
    _tasto(finestra, "i", ctrl=True, maiuscolo=True)
    assert chiamate[-1] == ("rapporto", "-1") and _ultima(finestra) == "Rapporto dell'immagine: quello del video, 1 di 4."
    _tasto(finestra, "i", alt=True)
    assert chiamate[-1] == ("rapporto", "2.33:1")
    _tasto(finestra, "i", ctrl=True)
    assert chiamate[-1] == ("rapporto", "4:3")
    _tasto(finestra, "i", ctrl=True, alt=True)
    assert chiamate[-1] == ("rapporto", "-1")


def test_i_sottotitoli_che_scorrono_non_si_ridicono(finestra, sintesi_finta):
    # Gabriele, 3.19.1: i sottotitoli automatici di YouTube scorrono su due
    # righe, e la riga di sotto sale sopra nel sottotitolo dopo: si dice solo
    # la riga nuova. Sono quelli veri di un video di Superquark.
    finestra.impostazioni["sottotitoli"] = True
    for testo in ("Caruso morì In pratica stette male fu\nportato a Napoli e da viveva in questa", "portato a Napoli e da viveva in questa\n",
            "portato a Napoli e da viveva in questa\nsuite dove gli amici mi Ospitarono a", "suite dove gli amici mi Ospitarono a\nSorrento e allora"):
        finestra._sottotitolo(testo)
    assert [testo for _chiave, testo in sintesi_finta.detti] == ["Caruso morì In pratica stette male fu portato a Napoli e da viveva in questa",
        "suite dove gli amici mi Ospitarono a", "Sorrento e allora"]
    assert finestra._righe[-3:] == [testo for _chiave, testo in sintesi_finta.detti]
    assert finestra._statistiche.dati["conti"]["righe_scorrevoli_saltate"] == 1
    # Uguale a quello di prima, come un ritornello, si dice intero; dopo un
    # salto il sottotitolo si dice intero, anche se comincia con l'ultima riga.
    finestra._sottotitolo("suite dove gli amici mi Ospitarono a\nSorrento e allora")
    assert sintesi_finta.detti[-1][1] == "suite dove gli amici mi Ospitarono a Sorrento e allora"
    finestra._testo_superato()
    finestra._sottotitolo("Sorrento e allora\nmi fecero vedere")
    assert sintesi_finta.detti[-1][1] == "Sorrento e allora mi fecero vedere"


def test_impostazioni_video_sottotitoli_e_sintesi(finestra, monkeypatch, suoni_annotati, sintesi_finta):
    _stato, chiamate = _video_finto(finestra, monkeypatch, _tracce())
    _campo, lista = _cambia(finestra, monkeypatch, "video", "sì")
    assert finestra.impostazioni["video"] is True and finestra._video.IsShown()
    assert lista.righe["video"] == "Video (Ctrl+F1, Maiuscolo+F1): sì"
    _cambia(finestra, monkeypatch, "video", "no")
    assert chiamate[-1] == ("video", None) and not finestra._video.IsShown()
    _campo, lista = _cambia(finestra, monkeypatch, "sottotitoli", "acceso")
    assert finestra.impostazioni["sottotitoli"] is True and lista.righe["sottotitoli"] == "Sottotitoli letti (D): sì"
    # La sintesi: l'automatica e le uscite che rispondono adesso.
    scelta = _SceltaFinta(2)
    monkeypatch.setattr(modulo, "FinestraScelta", scelta)
    lista = _ListaFinta()
    finestra._cambia_impostazione("sintesi", lista)
    titolo, righe, partenza = scelta.aperture[0]
    assert titolo == "Sintesi di sottotitoli e karaoke" and partenza == 0
    assert righe == ["Automatica: lo screen reader attivo, altrimenti la voce di Windows", "NVDA", "La voce di Windows, SAPI5"]
    assert finestra.impostazioni["sintesi"] == "sapi5" and _salvate(finestra)["sintesi"] == "sapi5"
    assert lista.righe["sintesi"] == "Sintesi di sottotitoli e karaoke: la voce di Windows, SAPI5"
    # Una scelta che non risponde piu' resta in fondo alla lista, e lo dice.
    finestra.impostazioni["sintesi"] = "jaws"
    scelta = _SceltaFinta(None)
    monkeypatch.setattr(modulo, "FinestraScelta", scelta)
    finestra._cambia_impostazione("sintesi", _ListaFinta())
    assert scelta.aperture[0][1][-1] == "JAWS, che adesso non risponde" and scelta.aperture[0][2] == 3
    assert _ultima(finestra) == "Sintesi di sottotitoli e karaoke non cambiata."

def _mouse_finto(barra_, posizione):
    """Il mouse, l'orologio, la finestra attiva e i menu di una barra, finti:
    posizione e' una lista con il punto di adesso."""
    barra_._posizione_del_mouse = lambda: posizione[0]
    barra_._finestra_attiva = lambda: True
    barra_._occupata = lambda: False


def _messaggio(barra_, messaggio, punto):
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32")
    user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.SendMessageW(barra_.GetHandle(), messaggio, 1 if messaggio == 0x0201 else 0, (punto.y << 16) | (punto.x & 0xFFFF))


def test_la_barra_del_tempo_della_finestra_del_video(finestra, monkeypatch, suoni_annotati):
    # 1.88.0 (Gabriele): sopra il video la barra dei comandi, con la linea del
    # tempo larga quasi quanto il video; un clic salta in quel punto, con il
    # riscontro di W, e trascinando si salta dove si lascia. Il cursore di
    # Windows di prima non c'e' piu'.
    import barra as modulo_barra

    _video_finto(finestra, monkeypatch, _tracce())
    salti = []
    durata = [120.0]
    monkeypatch.setattr(type(finestra.motore), "posizione", property(lambda _self: 30.0))
    monkeypatch.setattr(type(finestra.motore), "durata", property(lambda _self: durata[0]))
    monkeypatch.setattr(finestra.motore, "vai_a", salti.append)
    finestra.impostazioni["video"] = True
    finestra._aggiorna_il_video()
    video = finestra._video
    b = video.barra
    assert isinstance(b, modulo_barra.BarraDeiComandi) and b._sopra is video and b._linea is not None
    assert not any(isinstance(c, wx.Slider) for c in video.GetChildren())
    assert not b.CanAcceptFocus() and b.comandi()[:7] == ["precedente", "indietro", "play", "pausa", "stop", "avanti", "successivo"]
    video.SetClientSize(1200, 700)
    area = b._area_della_finestra()
    posizione = [wx.Point(area.x + area.width // 2, area.y + area.height // 3)]
    _mouse_finto(b, posizione)
    for passo in range(3):
        posizione[0] = wx.Point(posizione[0].x + 4 * passo, posizione[0].y)
        b.guarda()
    assert b.IsShown() and b.GetClientSize().width == round(area.width * modulo_barra.LARGHEZZA_CON_IL_TEMPO)
    linea = b._linea
    meta = wx.Point(linea.x + linea.width // 2, linea.y + linea.height // 2)
    # Un clic a meta' della linea, arrivato muovendosi: salta a meta' del brano.
    _messaggio(b, 0x0200, meta - wx.Point(3, 0))
    _messaggio(b, 0x0200, meta)
    assert b._sul_tempo is not None
    _messaggio(b, 0x0201, meta)
    _messaggio(b, 0x0202, meta)
    assert len(salti) == 1 and abs(salti[0] - 60.0) < 0.5
    assert _ultima(finestra).startswith("Vado a 1:00 di 2:00") and suoni_annotati[-1] == "vai_a_tempo"
    # Trascinando da un quarto a tre quarti si salta dove si lascia; intanto
    # la barra resta, anche con il tempo che passa.
    quarto = wx.Point(linea.x + linea.width // 4, meta.y)
    tre_quarti = wx.Point(linea.x + linea.width * 3 // 4, meta.y)
    _messaggio(b, 0x0201, quarto)
    _messaggio(b, 0x0200, tre_quarti)
    b._orologio = lambda: 10 ** 6
    b.guarda()
    assert b.IsShown() and b._trascinando is not None
    _messaggio(b, 0x0202, tre_quarti)
    assert len(salti) == 2 and abs(salti[1] - 90.0) < 0.5 and b._trascinando is None
    # Dopo il rilascio la barra scrive il punto lasciato.
    assert abs(b._sul_tempo - 0.75) < 0.01
    # Un doppio clic sulla linea salta una volta sola.
    _messaggio(b, 0x0200, meta)
    _messaggio(b, 0x0201, meta)
    _messaggio(b, 0x0202, meta)
    _messaggio(b, 0x0203, meta)
    _messaggio(b, 0x0202, meta)
    assert len(salti) == 3
    # Il brano che cambia durante il trascinamento: il salto non si fa.
    _messaggio(b, 0x0201, quarto)
    durata[0] = 300.0
    _messaggio(b, 0x0202, tre_quarti)
    assert len(salti) == 3
    durata[0] = 120.0
    # La barra nascosta a meta' trascinamento lascia il mouse, e non salta.
    _messaggio(b, 0x0201, quarto)
    assert b.HasCapture()
    b.nascondi()
    assert not b.HasCapture() and b._trascinando is None and len(salti) == 3
    # Senza la durata, la linea non salta.
    b._mostra()
    durata[0] = None
    _messaggio(b, 0x0200, meta - wx.Point(2, 0))
    _messaggio(b, 0x0200, meta)
    _messaggio(b, 0x0201, meta)
    _messaggio(b, 0x0202, meta)
    assert len(salti) == 3
    # Chiudere MeTeOra con il mouse preso dalla linea non fa cadere wx.
    durata[0] = 120.0
    _messaggio(b, 0x0200, meta - wx.Point(2, 0))
    _messaggio(b, 0x0200, meta)
    _messaggio(b, 0x0201, meta)
    assert b.HasCapture()
    finestra.Close(force=True)
    assert not b.HasCapture()


def test_la_barra_del_video_e_quella_principale_non_si_incontrano(finestra, monkeypatch):
    # 1.88.0: ognuna compare solo quando la sua finestra e' attiva.
    _video_finto(finestra, monkeypatch, _tracce())
    finestra.impostazioni["video"] = True
    finestra._aggiorna_il_video()
    principale, video = finestra.barra, finestra._video.barra
    area = principale._area_della_finestra()
    posizione = [wx.Point(area.x + area.width // 2, area.y + area.height // 3)]
    attiva = ["video"]
    for b, nome in ((principale, "principale"), (video, "video")):
        _mouse_finto(b, posizione)
        b._finestra_attiva = lambda nome=nome: attiva[0] == nome

    def muovi():
        for passo in range(3):
            posizione[0] = wx.Point(posizione[0].x + 3 + passo, posizione[0].y)
            principale.guarda()
            video.guarda()

    muovi()
    assert video.IsShown() and not principale.IsShown()
    attiva[0] = "principale"
    muovi()
    assert principale.IsShown() and not video.IsShown()
    # La voce delle impostazioni le spegne tutte e due.
    finestra._applica_l_impostazione("barra_dei_comandi", False)
    assert not principale._timer.IsRunning() and not video._timer.IsRunning()
    assert not principale.IsShown() and not video.IsShown()


def _rete_finta(finestra, monkeypatch, tmp_path):
    """Questa rete senza rete: un percorso salvato che e' una cartella
    temporanea con un brano, un computer con una cartella condivisa, e le
    ricerche in disparte che aspettano la prova."""
    import questa_rete

    musica = tmp_path / "musica"
    musica.mkdir()
    (musica / "canzone.mp3").write_bytes(b"")
    stato = {"raggiungibile": True, "ricerche": []}

    def leggi_in_rete(cartella, attesa=None, fermo=None):
        # 1.85.5: i rami di rete si leggono sempre, con la lettura protetta.
        if not stato["raggiungibile"]:
            raise modulo.NonRisponde(cartella)
        return modulo.questo_pc.contenuto(cartella)

    monkeypatch.setattr(modulo, "leggi_in_rete", leggi_in_rete)
    monkeypatch.setattr(questa_rete, "percorsi_salvati", lambda cartella=None: [("nas (server)", str(musica))])
    monkeypatch.setattr(questa_rete, "computer", lambda: [("NAS", r"\\NAS")])
    monkeypatch.setattr(questa_rete, "condivisioni", lambda server: [("film", str(musica))])
    monkeypatch.setattr(questa_rete, "raggiungibile", lambda percorso, attesa=3.0: stato["raggiungibile"])
    monkeypatch.setattr(questa_rete, "in_disparte", lambda lavoro, al_termine: stato["ricerche"].append((lavoro, al_termine)))
    return stato


def test_questa_rete_mostra_i_percorsi_i_computer_e_il_comando(finestra, monkeypatch, tmp_path, suoni_annotati):
    stato = _rete_finta(finestra, monkeypatch, tmp_path)
    finestra.impostazioni["percorsi_di_rete"] = [r"\\server\video"]
    finestra.albero.Expand(finestra.nodo_rete)
    assert _etichette(finestra, finestra.nodo_rete) == ["nas (server)", r"\\server\video", "Computer della rete", "Aggiungi un percorso di rete"]
    # Il percorso salvato si apre come una cartella di Questo PC, e tiene il suo nome.
    salvato = next(finestra._figli(finestra.nodo_rete))
    finestra.albero.Expand(salvato)
    assert _etichette(finestra, salvato) == ["canzone.mp3"]
    finestra._aggiorna_cartelle()
    assert finestra.albero.GetItemText(salvato).startswith("nas (server)")
    # Una cartella che non risponde non si apre, e lo si dice.
    stato["raggiungibile"] = False
    a_mano = list(finestra._figli(finestra.nodo_rete))[1]
    finestra.albero.Expand(a_mano)
    assert _ultima(finestra).startswith(r"\\server\video non risponde") and _ultima(finestra).endswith("Riaprendo il ramo si riprova.")
    assert suoni_annotati[-1] == "errore"
    assert finestra._dati(a_mano)["caricato"] is False
    # I computer si cercano in disparte, con una voce d'attesa.
    computer = list(finestra._figli(finestra.nodo_rete))[2]
    finestra.albero.Expand(computer)
    assert _etichette(finestra, computer) == ["Cerco i computer della rete..."] and suoni_annotati[-1] == "ricerca_avviata"
    lavoro, _al_termine = stato["ricerche"].pop()
    finestra._trovati_nella_rete(finestra._dati(computer), lavoro())
    assert _etichette(finestra, computer) == ["NAS"] and _ultima(finestra) == "Trovato 1 computer nella rete." and suoni_annotati[-1] == "ricerca_finita"
    nas = next(finestra._figli(computer))
    finestra.albero.Expand(nas)
    lavoro, _al_termine = stato["ricerche"].pop()
    finestra._trovati_nella_rete(finestra._dati(nas), lavoro())
    assert _etichette(finestra, nas) == ["film"] and _ultima(finestra) == "NAS: 1 cartella condivisa."
    # Una ricerca finita dopo che il suo ramo e' stato rifatto non tocca niente.
    finestra._aggiorna_ramo(finestra.nodo_rete)
    finestra._trovati_nella_rete({"tipo": "computer_della_rete"}, [("Altro", r"\\Altro")])


def test_aggiungere_e_togliere_un_percorso_di_rete(finestra, monkeypatch, tmp_path, suoni_annotati):
    _rete_finta(finestra, monkeypatch, tmp_path)
    finestra.albero.Expand(finestra.nodo_rete)
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("server"))
    finestra._comando_aggiungi_percorso_di_rete()
    assert _ultima(finestra) == r"server non è un percorso di rete: si scrive come \\server\cartella." and not finestra.impostazioni["percorsi_di_rete"]
    import questa_rete

    monkeypatch.setattr(questa_rete, "raggiungibile", lambda percorso, attesa=3.0: False)
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto(r" \\server\video/ "))
    finestra._comando_aggiungi_percorso_di_rete()
    assert finestra.impostazioni["percorsi_di_rete"] == [r"\\server\video"] and _salvate(finestra)["percorsi_di_rete"] == [r"\\server\video"]
    assert _ultima(finestra) == r"Aggiunto a Questa rete \\server\video. Adesso non risponde, ma lo tengo." and suoni_annotati[-1] == "percorso_aggiunto"
    assert r"\\server\video" in _etichette(finestra, finestra.nodo_rete)
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == r"\\server\video"
    finestra._comando_aggiungi_percorso_di_rete()
    assert _ultima(finestra) == r"\\server\video è già in Questa rete."
    # Il menu del percorso scritto a mano ha Togli il percorso; Canc lo toglie.
    voce = finestra._voce_corrente()
    assert "Togli il percorso" in [nome for nome, _azione in finestra._voci_del_menu(finestra._dati(voce))]
    finestra._cancella(voce)
    assert finestra.impostazioni["percorsi_di_rete"] == [] and r"\\server\video" not in _etichette(finestra, finestra.nodo_rete)
    assert _ultima(finestra) == r"Tolto da Questa rete \\server\video. I file restano dove sono." and suoni_annotati[-1] == "percorso_tolto"
    # Canc su un percorso salvato in Windows non toglie niente.
    finestra._cancella(next(finestra._figli(finestra.nodo_rete)))
    assert _ultima(finestra) == "Qui Canc non cancella niente."


def _banco_finto(cartella, nome="Banco.sf2"):
    """Un banco General MIDI senza campioni: basta a e_un_banco e a general_midi."""
    from test_midi import banco_di_prova

    return banco_di_prova(cartella / nome)


def _midi_finti(finestra, monkeypatch, presente=True):
    """FluidSynth finto e il lavoro in disparte fatto subito, con wx.CallAfter
    che chiama al momento: la preparazione dei MIDI senza fili ne' rete."""
    stato = {"presente": presente, "scaricati": []}
    # I banchi scaricati nella cartella dei dati della prova, non accanto al
    # programma: le righe da scaricare non dipendono dalla macchina (3.1.0).
    banchi = os.path.join(os.path.dirname(finestra.impostazioni.percorso), "banchi")
    monkeypatch.setattr(modulo.midi, "cartella_dei_banchi", lambda: banchi)
    monkeypatch.setattr(modulo.midi, "fluidsynth_presente", lambda: stato["presente"])
    monkeypatch.setattr(modulo.midi, "scarica_fluidsynth", lambda avanza=None: stato.update(presente=True) or stato["scaricati"].append("fluidsynth"))
    monkeypatch.setattr(modulo, "midi_in_disparte", lambda lavoro, al_termine: al_termine(lavoro()))
    monkeypatch.setattr(modulo.wx, "CallAfter", lambda funzione, *argomenti, **chiavi: funzione(*argomenti, **chiavi))
    monkeypatch.setattr(type(finestra.motore), "banco_midi", property(lambda self: stato.get("banco"), lambda self, banco: stato.update(banco=banco)))
    return stato


def test_il_primo_midi_scarica_fluidsynth_cerca_i_banchi_e_poi_suona(finestra, monkeypatch, tmp_path, suoni_annotati):
    suonati = _finto_motore(finestra, monkeypatch)
    stato = _midi_finti(finestra, monkeypatch, presente=False)
    banco = _banco_finto(tmp_path)
    monkeypatch.setattr(modulo.midi, "cerca_banchi", lambda radici=None, avvisa=None, fermo=None: [(banco, 30_000_000)])
    finestra._aggiungi(None, [str(tmp_path / "canzone.mid")])
    pl = finestra.archivio.playlist[0]
    # Chi rifiuta non sente niente, e sa dove prepararli.
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo, genitore=None: False)
    finestra._suona(pl, pl.brani[0])
    assert not suonati and _ultima(finestra).startswith("I MIDI restano da preparare")
    domande = []
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo, genitore=None: domande.append(domanda) or True)
    scelta = _SceltaFinta(0)
    monkeypatch.setattr(modulo, "FinestraScelta", scelta)
    finestra._suona(pl, pl.brani[0])
    assert "Scarico FluidSynth e cerco nei dischi" in domande[0] and stato["scaricati"] == ["fluidsynth"]
    titolo, righe, _partenza = scelta.aperture[0]
    assert titolo == "Banco dei suoni MIDI" and righe == [f"Banco, 28.6 MB, in {tmp_path}", "Scarica FluidR3 GM, circa 141.5 MB", "Scarica GeneralUser GS, circa 30.8 MB",
        "Scarica MS Basic, circa 48.9 MB"]
    for evento in ("scaricamento_avviato", "scaricamento_finito", "ricerca_avviata", "ricerca_finita", "impostazione_cambiata"):
        assert evento in suoni_annotati
    assert finestra.impostazioni["banco_midi"] == banco and _salvate(finestra)["banco_midi"] == banco and stato["banco"] == banco
    assert suonati == [("canzone.mid", None)]


def test_senza_banchi_nei_dischi_si_scarica_fluidr3(finestra, monkeypatch, tmp_path, suoni_annotati):
    suonati = _finto_motore(finestra, monkeypatch)
    _midi_finti(finestra, monkeypatch)
    banco = _banco_finto(tmp_path, "FluidR3_GM.sf2")
    monkeypatch.setattr(modulo.midi, "cerca_banchi", lambda radici=None, avvisa=None, fermo=None: [])
    monkeypatch.setattr(modulo.midi, "scarica_fluidr3", lambda avanza=None: avanza(50, 100) or banco)
    domande = []
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo, genitore=None: domande.append(domanda) or True)
    finestra._aggiungi(None, [str(tmp_path / "canzone.mid")])
    pl = finestra.archivio.playlist[0]
    finestra._suona(pl, pl.brani[0])
    assert domande[1].startswith("Scarico FluidR3 GM") and finestra.impostazioni["banco_midi"] == banco
    assert any(_senza_ora(r) == "FluidR3 GM: 50%." for r in finestra._righe)
    assert suonati == [("canzone.mid", None)] and "scaricamento_finito" in suoni_annotati


def test_un_midi_senza_banco_non_si_prepara_per_la_dissolvenza(finestra, monkeypatch, tmp_path):
    _suonati, preparati = _motore_che_prepara(finestra, monkeypatch)
    _midi_finti(finestra, monkeypatch)
    _playlist_di_prova(finestra, ("a.mp3", "b.mid"))
    pl = finestra.archivio.playlist[0]
    finestra._suona(pl, pl.brani[0])
    finestra._prepara_il_seguente()
    assert preparati == []


def test_impostazioni_banco_dei_suoni_midi(finestra, monkeypatch, tmp_path, suoni_annotati):
    _midi_finti(finestra, monkeypatch)
    banco = _banco_finto(tmp_path)
    # Scrivi il percorso: un file che non e' un banco si rifiuta.
    monkeypatch.setattr(modulo, "FinestraScelta", _SceltaFinta(1))
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto(str(tmp_path / "niente.sf2")))
    lista = _ListaFinta()
    finestra._cambia_impostazione("banco_midi", lista)
    assert _ultima(finestra).endswith("non è un banco di suoni: serve un file sf2 o sf3.") and not finestra.impostazioni["banco_midi"]
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto(f'"{banco}"'))
    finestra._cambia_impostazione("banco_midi", lista)
    assert finestra.impostazioni["banco_midi"] == banco and lista.righe["banco_midi"] == "Banco dei suoni MIDI: Banco.sf2"
    assert _ultima(finestra) == "I MIDI suonano con il banco Banco.sf2." and suoni_annotati[-1] == "impostazione_cambiata"
    os.remove(banco)
    assert finestra._riga_dell_impostazione("banco_midi") == f"Banco dei suoni MIDI: {banco}, che non si trova più"


class _InvitoFinto:
    """La finestra dell'invito a offrire un caffe', senza finestra: annota i
    testi e risponde come le si dice."""

    def __init__(self, risposta=wx.ID_NO):
        self.risposta = risposta
        self.testi = []

    def __call__(self, genitore, testo):
        self.testi.append(testo)
        return self

    def __enter__(self):
        return self

    def __exit__(self, *_argomenti):
        return False

    def ShowModal(self):
        return self.risposta


def _donazione(monkeypatch, esito):
    """Donazione di GBUtils sostituita: annota gli argomenti e restituisce
    esito, o lo solleva se e' un'eccezione."""
    import GBUtils

    chiamate = []

    def finta(**argomenti):
        chiamate.append(argomenti)
        if isinstance(esito, Exception):
            raise esito
        return esito

    monkeypatch.setattr(GBUtils, "Donazione", finta)
    return chiamate


def test_alla_chiusura_nessun_invito_a_offrire_un_caffe(finestra, monkeypatch, suoni_annotati):
    # 1.102.4, Gabriele: l'invito resta solo come voce delle impostazioni;
    # alla chiusura non si sorteggia nemmeno.
    chiamate = _donazione(monkeypatch, "Offrimi un caffè.")
    invito = _InvitoFinto()
    monkeypatch.setattr(modulo, "DialogoDonazione", invito)
    finestra._alla_chiusura(types.SimpleNamespace(Skip=lambda: None))
    assert chiamate == [] and invito.testi == []
    assert suoni_annotati[-1] == "uscita" and "donazione" not in suoni_annotati


def test_la_voce_dona_per_questo_progetto(finestra, monkeypatch, suoni_annotati):
    # Dalle impostazioni l'invito compare sempre.
    chiamate = _donazione(monkeypatch, "Offrimi un caffè.")
    invito = _InvitoFinto(wx.ID_YES)
    monkeypatch.setattr(modulo, "DialogoDonazione", invito)
    assert finestra._riga_dell_impostazione("dona") == "Dona per questo progetto: offri un caffè all'autore, con PayPal"
    finestra._cambia_impostazione("dona", None)
    assert chiamate == [{"lang": "it", "probabilita": 100, "stampa": False}]
    assert invito.testi == ["Offrimi un caffè."] and suoni_annotati[-1] == "donazione"
    assert _ultima(finestra) == "PayPal si apre nel browser: grazie di cuore!"
    # Chiuso con Chiudi, la console non dice niente di nuovo.
    invito.risposta = wx.ID_NO
    righe = len(finestra._righe)
    finestra._cambia_impostazione("dona", None)
    assert len(finestra._righe) == righe and len(invito.testi) == 2


def test_le_voci_del_pub(finestra, monkeypatch, suoni_annotati, tmp_path):
    # Issue 30 (2.1.0): Entra al PUB e Chiedi aiuto al PUB, accanto a Dona per
    # questo progetto. La finestra di GBwx e le informazioni del computer
    # sono finte: niente si apre e niente si legge davvero. Senza registri
    # nella cartella del programma, niente casella (2.4.0).
    import GBUtils
    import GBwx

    chiamate, esiti = [], [True]

    def finestra_mail(genitore, titolo, destinatario, oggetto, corpo, spiegazione, passi, pulsanti, senza_posta="", casella=None):
        chiamate.append({"titolo": titolo, "destinatario": destinatario, "oggetto": oggetto, "corpo": corpo, "spiegazione": spiegazione,
            "passi": passi, "pulsanti": pulsanti, "senza_posta": senza_posta, "casella": casella})
        return esiti.pop(0)

    monkeypatch.setattr(modulo.percorsi, "cartella_programma", lambda: str(tmp_path))

    monkeypatch.setattr(GBwx, "finestra_mail", finestra_mail)
    monkeypatch.setattr(GBUtils, "informazioni_di_sistema", lambda separatore=".": [("windows", "Windows 11 Pro"), ("processore", "Ryzen"),
        ("nuclei", 32), ("screen_reader", "NVDA 2026.3"), ("scala", None), ("compilato", False)])
    monkeypatch.setattr(modulo.schede_audio, "in_uso", lambda elenco=None: {"dispositivo": "Cuffie", "interfaccia": "Windows WASAPI"})
    finestra._cambia_impostazione("entra_al_pub", None)
    mail = chiamate[-1]
    assert suoni_annotati[-1] == "pub_entra" and mail["titolo"] == "Entra al PUB, il gruppo di supporto"
    assert mail["destinatario"] == GBUtils.PUB_ISCRIZIONE and "{programma}" in mail["spiegazione"]
    assert [testo for _istruzione, testo in mail["passi"]] == [GBUtils.PUB_ISCRIZIONE, None]
    assert mail["pulsanti"]["apri"] == "&Apri nel programma di posta" and mail["senza_posta"].startswith("Non trovo un programma di posta")
    assert _ultima(finestra) == "La mail d'iscrizione al PUB è pronta: spediscila tu."
    # Chiedi aiuto: la versione nell'oggetto, la riga della domanda, il
    # programma, la scheda audio con l'interfaccia, il computer; le
    # informazioni che non si leggono restano fuori.
    esiti.append(False)
    prima = len(suoni_annotati)
    finestra._cambia_impostazione("chiedi_aiuto_al_pub", None)
    mail = chiamate[-1]
    assert suoni_annotati[prima] == "pub_aiuto"
    assert mail["destinatario"] == GBUtils.PUB_GRUPPO and mail["oggetto"] == f"Chiedo per MeTeOra {modulo.version.VERSION}"
    assert mail["corpo"].split("\n") == [
        "Scrivi qui la tua domanda, al posto di questa riga.",
        "Informazioni su MeTeOra e sul computer di chi scrive:",
        f"Programma: MeTeOra {modulo.version.VERSION}, dai sorgenti",
        "Scheda audio: Automatica (Cuffie, WASAPI)",
        "Sistema operativo: Windows 11 Pro",
        "Processore: Ryzen",
        "Nuclei logici: 32",
        "Screen reader: NVDA 2026.3",
    ]
    assert [testo for _istruzione, testo in mail["passi"]] == [GBUtils.PUB_GRUPPO, mail["oggetto"], mail["corpo"], None]
    assert mail["casella"] is None and "spunta la casella" not in mail["spiegazione"]
    assert _ultima(finestra) == "Chiedi aiuto al PUB: niente di preparato."
    assert finestra._statistiche.dati["conti"]["mail_al_pub_pronte"] == 1


def test_chiedi_aiuto_al_pub_con_i_registri(finestra, monkeypatch, tmp_path):
    # 2.4.0, Gabriele: con i registri degli errori o dei crash accanto al
    # programma, la casella; spuntata, il file ripulito da allegare, il passo
    # in piu' e il suo percorso negli appunti dopo Apri.
    import GBUtils
    import GBwx

    (tmp_path / "MeTeOra - Errori.log").write_text("Problema in C:\\Users\\Utente\\Music\\a.mp3 su GABRYBAT: l'utente aspetta.\n", encoding="utf-8")
    (tmp_path / "MeTeOra - Crash precedente.log").write_text("Fatal Python error\n", encoding="utf-8")
    monkeypatch.setattr(modulo.percorsi, "cartella_programma", lambda: str(tmp_path))
    monkeypatch.setenv("USERNAME", "Utente")
    monkeypatch.setenv("COMPUTERNAME", "GabryBat")
    monkeypatch.setattr(GBUtils, "informazioni_di_sistema", lambda separatore=".": [("windows", "Windows 11 Pro")])
    monkeypatch.setattr(modulo.schede_audio, "in_uso", lambda elenco=None: None)
    viste = {}

    def finestra_mail(genitore, titolo, destinatario, oggetto, corpo, spiegazione, passi, pulsanti, senza_posta="", casella=None):
        viste["spiegazione"], viste["casella"] = spiegazione, casella
        viste["spuntata"] = casella[1](True)
        return True

    monkeypatch.setattr(GBwx, "finestra_mail", finestra_mail)
    finestra._cambia_impostazione("chiedi_aiuto_al_pub", None)
    etichetta, _cambi = viste["casella"]
    assert etichetta == "&Includi anche i registri degli errori" and "spunta la casella qui sotto" in viste["spiegazione"]
    cambi = viste["spuntata"]
    registri = str(tmp_path / "MeTeOra - Registri per il PUB.txt")
    assert cambi["appunti"] == registri and len(cambi["passi"]) == 5 and cambi["passi"][3][1] == registri
    assert cambi["corpo"].endswith("In allegato i registri degli errori di MeTeOra, ripuliti dal nome dell'utente e del computer.")
    assert "Allega alla mail anche il file MeTeOra - Registri per il PUB.txt" in cambi["spiegazione"]
    with open(registri, encoding="utf-8") as f:
        righe = f.read().splitlines()
    assert righe[0].startswith(f"Registri di MeTeOra {modulo.version.VERSION}, preparati il ")
    assert righe[1:] == ["Dal registro degli errori, tutto:", "Problema in C:\\Users\\<utente>\\Music\\a.mp3 su <computer>: l'utente aspetta.",
        "Dal resoconto del crash MeTeOra - Crash precedente.log, tutto:", "Fatal Python error"]
    assert finestra._statistiche.dati["conti"]["registri_al_pub"] == 1

def test_cartella_vuota_e_cestino(tmp_path):
    # 1.76.0: vuota anche con sottocartelle vuote o i soli file di servizio;
    # un file vero, anche nascosto o che MeTeOra non suona, la rende piena.
    import questo_pc

    vuota = tmp_path / "vuota"
    (vuota / "dentro" / "piu dentro").mkdir(parents=True)
    (vuota / "desktop.ini").write_text("[.ShellClassInfo]")
    (vuota / "dentro" / "Thumbs.db").write_bytes(b"")
    assert questo_pc.cartella_vuota(str(vuota))
    (vuota / "dentro" / "piu dentro" / "note.txt").write_text("una nota")
    assert not questo_pc.cartella_vuota(str(vuota))
    assert questo_pc.ha_il_cestino(str(tmp_path)) and not questo_pc.ha_il_cestino("\\\\server\\cartella\\a.mp3")


def test_maiuscolo_canc_su_una_cartella_vuota(finestra, suoni_annotati, tmp_path, monkeypatch):
    import questo_pc

    cestinati, domande = [], []
    monkeypatch.setattr(questo_pc, "nel_cestino", lambda p: cestinati.append(p) or True)
    risposte = [False, True]
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo: domande.append((domanda, titolo)) or risposte.pop(0))
    (tmp_path / "Vuota" / "Dentro").mkdir(parents=True)
    (tmp_path / "Piena").mkdir()
    (tmp_path / "Piena" / "copertina.jpg").write_bytes(b"")
    finestra.albero.Expand(finestra.nodo_pc)
    vuota = finestra.albero.AppendItem(finestra.nodo_pc, "Vuota", data={"tipo": "cartella", "percorso": str(tmp_path / "Vuota"), "caricato": False})
    piena = finestra.albero.AppendItem(finestra.nodo_pc, "Piena", data={"tipo": "cartella", "percorso": str(tmp_path / "Piena"), "caricato": False})
    # Una cartella con dei file resta, senza domande.
    finestra._al_cestino(piena)
    assert not domande and suoni_annotati[-1] == "non_disponibile"
    assert _ultima(finestra) == "Piena non è vuota: ci sono dei file, anche se MeTeOra magari non li suona. Maiuscolo+Canc manda nel cestino solo le cartelle vuote."
    # Quella vuota chiede, con No che la lascia dov'e'.
    finestra._al_cestino(vuota)
    assert domande[-1] == (f"Mandare nel cestino di Windows la cartella vuota {tmp_path / 'Vuota'}?", "Manda nel cestino")
    assert _ultima(finestra) == "La cartella resta dov'è." and not cestinati
    finestra._seleziona(vuota)
    finestra._al_cestino(vuota)
    assert cestinati == [str(tmp_path / "Vuota")] and suoni_annotati[-1] == "cestino"
    assert _ultima(finestra) == "La cartella Vuota è nel cestino di Windows."
    # La voce sparisce, e la selezione va sulla vicina.
    assert "Vuota" not in _etichette(finestra, finestra.nodo_pc) and finestra.albero.GetItemText(finestra._voce_corrente()) == "Piena"


def test_maiuscolo_canc_dove_il_cestino_non_c_e(finestra, suoni_annotati, tmp_path, monkeypatch):
    # In rete e sulle chiavette Windows cancella per sempre: la domanda e la
    # risposta lo dicono, invece di parlare del cestino.
    import questo_pc

    domande = []
    monkeypatch.setattr(questo_pc, "nel_cestino", lambda p: True)
    monkeypatch.setattr(questo_pc, "ha_il_cestino", lambda p: False)
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo: domande.append((domanda, titolo)) or True)
    (tmp_path / "a.mp3").write_bytes(b"")
    finestra._aggiungi(None, [str(tmp_path / "a.mp3")])
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo)
    finestra._al_cestino(next(finestra._figli(nodo)))
    assert domande[-1][1] == "Cancella per sempre" and domande[-1][0].startswith(f"Cancellare per sempre il file {tmp_path / 'a.mp3'}? Lì il cestino di Windows non c'è.")
    assert _ultima(finestra) == "a.mp3 è cancellato per sempre."
    # Un percorso di Questa rete non e' una cartella da cestinare.
    finestra.albero.Expand(finestra.nodo_rete)
    radice = finestra.albero.AppendItem(finestra.nodo_rete, "nas", data={"tipo": "cartella", "percorso": "\\\\nas\\musica", "nome": "nas", "caricato": False})
    finestra._al_cestino(radice)
    assert _ultima(finestra) == "nas è un percorso di rete, non una cartella da cestinare." and len(domande) == 1


def _dettagli_subito(finestra, monkeypatch):
    """I dettagli raccolti subito, nel filo della prova."""
    monkeypatch.setattr(finestra, "_in_disparte", lambda lavoro, al_termine: al_termine(lavoro()))


def test_f11_su_una_cartella_scrive_i_dettagli(finestra, monkeypatch, suoni_annotati, tmp_path):
    # 1.77.0, Gabriele: su un contenitore F11 scrive i dettagli nella console.
    _dettagli_subito(finestra, monkeypatch)
    (tmp_path / "Disco" / "Dentro").mkdir(parents=True)
    (tmp_path / "Disco" / "a.mp3").write_bytes(b"x" * 2048)
    (tmp_path / "Disco" / "Dentro" / "note.txt").write_bytes(b"x")
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "Disco", data={"tipo": "cartella", "percorso": str(tmp_path / "Disco"), "caricato": False})
    finestra._seleziona(nodo)
    _tasto(finestra, codice=wx.WXK_F11)
    assert suoni_annotati[-1] == "dettagli"
    righe = [r.split(" - ")[0] for r in finestra._righe[-8:]]
    assert f"Cartella Disco: {tmp_path / 'Disco'}." in "\n".join(finestra._righe[-10:])
    assert any("Da suonare: 1 file, sottocartelle comprese, 2.0 KB." in r for r in finestra._righe[-10:])
    assert any("Tutti i file: 2, 2.0 KB, nascosti e di ogni tipo compresi." in r for r in finestra._righe[-10:]), righe
    # Il menu della cartella ha la voce che fa lo stesso.
    assert "Leggi i dettagli" in [nome for nome, _azione in finestra._voci_del_menu(finestra._dati(nodo))]


def test_f11_su_una_playlist_e_sul_ramo_playlist(finestra, monkeypatch, suoni_annotati, tmp_path):
    _dettagli_subito(finestra, monkeypatch)
    for nome in ("a.mp3", "b.sid"):
        (tmp_path / nome).write_bytes(b"x" * 1024)
    finestra._aggiungi(None, [str(tmp_path / "a.mp3"), str(tmp_path / "b.sid"), os.path.join(r"C:\sparito", "c.mp3")])
    pl = finestra.archivio.playlist[0]
    pl.brani[1].saltato = True
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra._seleziona(nodo)
    _tasto(finestra, codice=wx.WXK_F11)
    testo = "\n".join(finestra._righe[-8:])
    assert f"Playlist {pl.nome}: 3 brani." in testo and "Sul disco: 2.0 KB." in testo and "Tipi: mp3 2, sid 1." in testo
    assert "Saltati: 1." in testo and f"Mancanti sul disco: 1; il primo è {os.path.join(r'C:\sparito', 'c.mp3')}." in testo
    finestra._seleziona(finestra.nodo_playlist)
    _tasto(finestra, codice=wx.WXK_F11)
    assert any(f"{pl.nome}: 3 brani" in r for r in finestra._righe[-3:]) and any("Playlist: 1, con 3 brani in tutto." in r for r in finestra._righe[-5:])


def test_il_cestino_rifa_i_conti_e_la_cartella_dice_vuota(finestra, monkeypatch, suoni_annotati, tmp_path):
    # 1.77.0, Gabriele: dopo il cestino i conti delle cartelle si rifanno, e
    # una cartella rimasta senza niente da suonare resta, e dice (vuota).
    import questo_pc

    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo: True)

    def nel_cestino(percorso):
        os.remove(percorso)
        return True

    monkeypatch.setattr(questo_pc, "nel_cestino", nel_cestino)
    base = tmp_path / "Disco"
    (base / "Musica").mkdir(parents=True)
    for nome in ("uno.mp3", "due.mp3"):
        (base / "Musica" / nome).write_bytes(b"")
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "Disco", data={"tipo": "cartella", "percorso": str(base), "caricato": False})
    finestra.albero.SetItemHasChildren(nodo, True)
    finestra.albero.Expand(nodo)
    finestra.contatore.aspetta()
    finestra._conti_arrivati()
    musica = next(finestra._figli(nodo))
    assert finestra.albero.GetItemText(musica) == "Musica, 2 file"
    finestra.albero.Expand(musica)
    for _ in range(2):
        finestra._al_cestino(next(finestra._figli(musica)))
        finestra.contatore.aspetta()
        finestra._conti_arrivati()
    # La cartella resta, e dice (vuota).
    assert finestra.albero.GetItemText(musica) == "Musica (vuota)"


def test_il_cestino_di_una_cartella_non_perde_i_conti_di_sopra(finestra, monkeypatch, suoni_annotati, tmp_path):
    # Revisione 1.77.0: svuotata e poi cestinata una cartella, la cartella che
    # la conteneva dice ancora i suoi conti.
    import shutil

    import questo_pc

    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo: True)

    def nel_cestino(percorso):
        if os.path.isdir(percorso):
            shutil.rmtree(percorso)
        else:
            os.remove(percorso)
        return True

    monkeypatch.setattr(questo_pc, "nel_cestino", nel_cestino)
    base = tmp_path / "Disco"
    (base / "Musica" / "X").mkdir(parents=True)
    (base / "Musica" / "X" / "a.mp3").write_bytes(b"")
    (base / "Musica" / "b.mp3").write_bytes(b"")
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "Disco", data={"tipo": "cartella", "percorso": str(base), "caricato": False})
    finestra.albero.SetItemHasChildren(nodo, True)
    finestra.albero.Expand(nodo)
    finestra.contatore.aspetta()
    finestra._conti_arrivati()
    musica = next(finestra._figli(nodo))
    finestra.albero.Expand(musica)
    finestra.contatore.aspetta()
    finestra._conti_arrivati()
    x = next(v for v in finestra._figli(musica) if (finestra._dati(v) or {}).get("tipo") == "cartella")
    finestra.albero.Expand(x)
    finestra._al_cestino(next(finestra._figli(x)))
    finestra.contatore.aspetta()
    finestra._conti_arrivati()
    assert finestra.albero.GetItemText(x) == "X (vuota)" and finestra.albero.GetItemText(musica) == "Musica, 1 file"
    # Il nome nella frase e' quello della cartella, senza l'etichetta.
    finestra._al_cestino(x)
    assert _ultima(finestra) == "La cartella X è nel cestino di Windows."
    finestra.contatore.aspetta()
    finestra._conti_arrivati()
    assert finestra.albero.GetItemText(musica) == "Musica, 1 file"


def test_i_dettagli_del_menu_e_quelli_in_ritardo(finestra, monkeypatch, suoni_annotati, tmp_path):
    # Revisione 1.77.0: la voce del menu vale per la voce del menu, anche se
    # il fuoco si sposta; i dettagli che arrivano quando il fuoco e' altrove
    # si scrivono senza portarlo via.
    rimandati = []
    monkeypatch.setattr(finestra, "_in_disparte", lambda lavoro, al_termine: rimandati.append((lavoro, al_termine)))
    portati = []
    monkeypatch.setattr(finestra, "_porta_il_cursore", portati.append)
    (tmp_path / "Disco").mkdir()
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "Disco", data={"tipo": "cartella", "percorso": str(tmp_path / "Disco"), "caricato": False})
    voci = dict(finestra._voci_del_menu(finestra._dati(nodo)))
    finestra._seleziona(finestra.nodo_playlist)
    voci["Leggi i dettagli"]()
    lavoro, al_termine = rimandati[-1]
    righe = lavoro()
    assert righe[0] == f"Cartella Disco: {tmp_path / 'Disco'}."
    al_termine(righe)
    assert not portati and suoni_annotati[-1] == "dettagli"
    assert any(r.startswith(f"Cartella Disco: {tmp_path / 'Disco'}.") for r in finestra._righe[-3:])
    # Un F11 sui tag interrompe i dettagli chiesti prima: quando arrivano, tacciono.
    finestra._seleziona(nodo)
    _tasto(finestra, codice=wx.WXK_F11)
    lavoro, al_termine = rimandati[-1]
    righe_prima = len(finestra._righe)
    finestra._dettagli_attesi = None
    al_termine(lavoro())
    assert len(finestra._righe) == righe_prima


def test_le_cartelle_di_rete_che_non_rispondono(finestra, monkeypatch, suoni_annotati, tmp_path):
    # 1.77.1: un conto parziale lo dice l'etichetta, e la cartella non
    # sparisce. 1.85.5: l'etichetta dice che e' una cartella a non rispondere,
    # non la rete; un ramo di una radice lasciata perdere si apre lo stesso, e
    # la radice torna viva, con i conti parziali da rifare (collaudo della
    # 1.85.2: l'Iliadbox rispondeva, e MeTeOra diceva il contrario).
    (tmp_path / "Rete" / "Muta").mkdir(parents=True)
    (tmp_path / "Rete" / "canzone.mp3").write_bytes(b"")
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "Muta", data={"tipo": "cartella", "percorso": str(tmp_path / "Rete" / "Muta"), "caricato": False})
    finestra.contatore.conti[str(tmp_path / "Rete" / "Muta")] = []
    finestra.contatore.parziali.add(str(tmp_path / "Rete" / "Muta"))
    finestra._aggiorna_cartelle()
    assert finestra.albero.GetItemText(nodo) == "Muta (conto incompleto: una cartella di rete non risponde)"
    finestra.contatore.conti[str(tmp_path / "Rete" / "Muta")] = [str(tmp_path / "a.mp3")]
    finestra._aggiorna_cartelle()
    assert finestra.albero.GetItemText(nodo) == "Muta, almeno 1 file: una cartella di rete non risponde"
    monkeypatch.setattr(modulo, "in_rete", lambda percorso: True)
    richiesti = []
    vero_chiedi = finestra.contatore.chiedi
    monkeypatch.setattr(finestra.contatore, "chiedi", lambda cartelle: (richiesti.extend(cartelle), vero_chiedi([]))[1])
    radice = os.path.splitdrive(str(tmp_path))[0].lower()
    finestra.contatore.mute.add(radice)
    # Il conto parziale di chi contiene il ramo: lo rifa' solo la radice tornata viva.
    finestra.contatore.conti[str(tmp_path)] = []
    finestra.contatore.parziali.add(str(tmp_path))
    # La prova dei tre secondi non si fa piu': la prima lettura dell'Iliadbox ne chiede quasi tre.
    sondate = []
    monkeypatch.setattr(modulo.questa_rete, "raggiungibile", lambda percorso, attesa=3.0: sondate.append(percorso) or False)
    figlio = finestra.albero.AppendItem(finestra.nodo_pc, "Altra", data={"tipo": "cartella", "percorso": str(tmp_path / "Rete"), "caricato": False})
    finestra.albero.SetItemHasChildren(figlio, True)
    finestra.albero.Expand(figlio)
    assert "canzone.mp3" in _etichette(finestra, figlio) and radice not in finestra.contatore.mute and sondate == []
    assert str(tmp_path) in richiesti and str(tmp_path) not in finestra.contatore.parziali
    assert str(tmp_path / "Rete" / "Muta") in richiesti and str(tmp_path / "Rete" / "Muta") not in finestra.contatore.parziali
    # Un ramo che tace lo dice, si riapre per riprovare, e il contatore non lo rilegge.
    monkeypatch.setattr(modulo, "leggi_in_rete", lambda cartella, attesa=None, fermo=None: (_ for _ in ()).throw(modulo.NonRisponde(cartella)))
    altro = finestra.albero.AppendItem(finestra.nodo_pc, "Spenta", data={"tipo": "cartella", "percorso": str(tmp_path / "Spenta"), "caricato": False})
    finestra.albero.SetItemHasChildren(altro, True)
    finestra.albero.Expand(altro)
    assert suoni_annotati[-1] == "errore" and _ultima(finestra) == (f"{tmp_path / 'Spenta'} non risponde: il computer o il disco di rete sono "
        "spenti, la rete non c'è, o la condivisione si è fermata. Riaprendo il ramo si riprova.")
    assert not list(finestra._figli(altro)) and finestra._dati(altro)["caricato"] is False
    assert str(tmp_path / "Spenta").lower() in finestra.contatore.cartelle_mute and radice not in finestra.contatore.mute


def _plancia_di_prova(finestra, monkeypatch, tmp_path):
    """Una playlist con tre brani e un'unita' finta in Questo PC, con due
    cartelle; il lavoro a pezzi dell'apertura si fa tutto subito."""
    for cartella in ("Uno/Dentro", "Due"):
        (tmp_path / "Disco" / cartella).mkdir(parents=True)
    for nome in ("Uno/a.mp3", "Uno/Dentro/b.mp3", "Due/c.mp3"):
        (tmp_path / "Disco" / nome).write_bytes(b"")
    monkeypatch.setattr(modulo.questo_pc, "unita", lambda: [(str(tmp_path / "Disco"), "Prova")])
    # Gli avvisi dei fili del contatore e dello schedario si mettono in fila,
    # e li esegue il filo della finestra; l'apertura aspetta i conti delle
    # cartelle, qui con l'attesa del contatore, mai mentre il contatore le
    # cede il passo.
    rimandate = []

    def subito(funzione, *argomenti):
        if threading.current_thread() is threading.main_thread():
            funzione(*argomenti)
        else:
            rimandate.append((funzione, argomenti))

    def piu_tardi(_ms, funzione, *argomenti):
        if threading.current_thread() is threading.main_thread() and not finestra._cedi.is_set():
            finestra.contatore.aspetta()
            while rimandate:
                rimandata, suoi = rimandate.pop(0)
                rimandata(*suoi)
        funzione(*argomenti)

    monkeypatch.setattr(modulo.wx, "CallAfter", subito)
    monkeypatch.setattr(modulo.wx, "CallLater", piu_tardi)
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("a.mp3", "b.mp3", "c.mp3")])


def test_alt_f9_apre_tutta_la_plancia_e_ctrl_alt_f9_la_chiude(finestra, monkeypatch, suoni_annotati, tmp_path):
    # 1.79.0, Gabriele: tutta la plancia si apre, con un suono all'inizio e uno
    # alla fine, e si chiude. Dalla 2.7.0 con Alt e con Ctrl e Alt con F9, e
    # anche Questo PC e Questa rete: nella plancia entrano solo le cartelle con
    # qualcosa da suonare, in ordine e prima dei file; Computer della rete resta
    # chiuso. In rete, come la ricerca, i percorsi scritti a mano e non le
    # condivisioni salvate in Windows: il Samba dell'Iliadbox lasciava appesa
    # una lettura, e MeTeOra non si chiudeva (collaudo della 2.7.0).
    _plancia_di_prova(finestra, monkeypatch, tmp_path)
    (tmp_path / "Disco" / "Vuota" / "Sotto").mkdir(parents=True)
    for condivisione in ("Salvata", "A mano"):
        (tmp_path / condivisione).mkdir()
        (tmp_path / condivisione / "d.mp3").write_bytes(b"")
    monkeypatch.setattr(modulo.questa_rete, "percorsi_salvati", lambda: [("Salvata (box)", str(tmp_path / "Salvata"))])
    finestra.impostazioni["percorsi_di_rete"] = [str(tmp_path / "A mano")]
    _tasto(finestra, codice=wx.WXK_F9, alt=True)
    _aspetta_l_apertura(finestra)
    assert suoni_annotati[-1] == "plancia_aperta"
    assert _ultima(finestra).startswith("Aperta tutta la plancia: ") and _ultima(finestra).endswith(", da 7 cartelle lette.")
    salvata, a_mano = (next(v for v in finestra._figli(finestra.nodo_rete) if finestra._dati(v).get("percorso") == str(tmp_path / n))
        for n in ("Salvata", "A mano"))
    assert finestra.albero.IsExpanded(a_mano) and len(list(finestra._figli(a_mano))) == 1
    assert not finestra.albero.IsExpanded(salvata) and finestra._dati(salvata)["caricato"] is False
    playlist = next(finestra._figli(finestra.nodo_playlist))
    assert finestra.albero.IsExpanded(finestra.nodo_playlist) and finestra.albero.IsExpanded(playlist)
    disco = next(finestra._figli(finestra.nodo_pc))
    assert finestra.albero.IsExpanded(finestra.nodo_pc) and finestra.albero.IsExpanded(disco)
    cartelle = list(finestra._figli(disco))
    assert [finestra._dati(v)["percorso"] for v in cartelle] == [str(tmp_path / "Disco" / n) for n in ("Due", "Uno")]
    uno = cartelle[1]
    assert finestra.albero.IsExpanded(uno)
    dentro = [(finestra._dati(v)["tipo"], finestra._nome_della_voce(v)) for v in finestra._figli(uno)]
    assert [tipo for tipo, _nome in dentro] == ["cartella", "file"] and dentro[0][1] == "Dentro"
    assert finestra.albero.IsExpanded(next(finestra._figli(uno)))
    assert finestra.albero.IsExpanded(finestra.nodo_rete)
    computer = next(v for v in finestra._figli(finestra.nodo_rete) if finestra._dati(v).get("tipo") == "computer_della_rete")
    assert not finestra.albero.IsExpanded(computer)
    # Ctrl e Alt con F9 chiude tutto; il fuoco sulla voce di primo livello
    # che conteneva quella di prima.
    finestra._seleziona(next(finestra._figli(uno)))
    _tasto(finestra, codice=wx.WXK_F9, ctrl=True, alt=True)
    assert suoni_annotati[-1] == "chiudi_la_plancia" and _ultima(finestra) == "Chiusa tutta la plancia."
    assert not any(finestra.albero.IsExpanded(v) for v in finestra._figli(finestra.albero.GetRootItem()))
    assert finestra._voce_corrente() == finestra.nodo_pc


def test_i_tasti_non_fermano_l_apertura_ctrl_maiuscolo_f9_si(finestra, monkeypatch, suoni_annotati, tmp_path):
    # 2.7.0: mentre l'esploratore legge si naviga, e F9 dice a che punto e';
    # la fermano Ctrl e Maiuscolo con F9, e le cartelle non finite si
    # ricaricano alla prossima apertura.
    _plancia_di_prova(finestra, monkeypatch, tmp_path)
    monkeypatch.setattr(modulo, "Esploratore", _EsploratoreFinto)
    finestra.albero.Expand(finestra.nodo_pc)
    disco = next(finestra._figli(finestra.nodo_pc))
    finestra._seleziona(disco)
    _tasto(finestra, codice=wx.WXK_F9, maiuscolo=True)
    esploratore = finestra._apertura.esploratore
    assert esploratore.radici == [str(tmp_path / "Disco")]
    assert suoni_annotati[-1] == "apri_la_plancia"
    assert _ultima(finestra) == "Apro tutto dentro Prova: ci vuole un po', e intanto puoi navigare. Ctrl e Maiuscolo con F9 mi fermano."
    _tasto(finestra, codice=wx.WXK_DOWN)
    assert finestra._apertura is not None
    esploratore.lette, esploratore.in_lettura = 7, r"D:\Musica"
    finestra._seleziona(disco)
    _tasto(finestra, codice=wx.WXK_F9)
    assert _ultima(finestra) == r"Prova: chiuso. Apertura dentro Prova in corso: finora 0 rami e 0 voci, 7 cartelle lette, sto leggendo D:\Musica."
    _tasto(finestra, codice=wx.WXK_F9, ctrl=True, maiuscolo=True)
    assert esploratore.fermata and finestra._apertura is None and suoni_annotati[-1] == "annullamento"
    assert _ultima(finestra) == "Apertura dentro Prova fermata: i rami aperti fin qui restano aperti."
    assert finestra._dati(disco)["caricato"] is False and finestra.albero.ItemHasChildren(disco)
    _tasto(finestra, codice=wx.WXK_F9, ctrl=True, maiuscolo=True)
    assert _ultima(finestra) == "Non c'è un'apertura in corso." and suoni_annotati[-1] == "non_disponibile"


def test_ctrl_f9_ferma_solo_l_apertura_che_tocca(finestra, monkeypatch, suoni_annotati, tmp_path):
    _plancia_di_prova(finestra, monkeypatch, tmp_path)
    monkeypatch.setattr(modulo, "Esploratore", _EsploratoreFinto)
    finestra.albero.Expand(finestra.nodo_pc)
    disco = next(finestra._figli(finestra.nodo_pc))
    finestra._seleziona(disco)
    _tasto(finestra, codice=wx.WXK_F9, maiuscolo=True)
    # Una playlist chiusa mentre si apre il disco: l'apertura va avanti.
    finestra.albero.Expand(finestra.nodo_playlist)
    playlist = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(playlist)
    finestra._seleziona(next(finestra._figli(playlist)))
    _tasto(finestra, codice=wx.WXK_F9, ctrl=True)
    assert finestra._apertura is not None and not _ultima(finestra).endswith("Apertura fermata.")
    # Il disco stesso: l'apertura si ferma.
    finestra._seleziona(disco)
    _tasto(finestra, codice=wx.WXK_F9, ctrl=True)
    assert finestra._apertura is None and _ultima(finestra) == "Chiuso tutto dentro Prova. Apertura fermata."


def test_le_voci_tolte_mentre_si_apre(finestra, monkeypatch, suoni_annotati, tmp_path):
    # 2.7.0: si naviga durante l'apertura, e una voce puo' sparire, per esempio
    # con il cestino: gli avvisi che la riguardano si lasciano cadere.
    _plancia_di_prova(finestra, monkeypatch, tmp_path)
    monkeypatch.setattr(modulo, "Esploratore", _EsploratoreFinto)
    finestra.albero.Expand(finestra.nodo_pc)
    disco = next(finestra._figli(finestra.nodo_pc))
    finestra._seleziona(disco)
    _tasto(finestra, codice=wx.WXK_F9, maiuscolo=True)
    apertura = finestra._apertura
    radice = str(tmp_path / "Disco")
    uno = os.path.join(radice, "Uno")
    apertura.esploratore.da_dare = [("cartella", radice, uno)]
    finestra._passo_dell_apertura(apertura)
    voce = apertura.voce(uno)
    assert voce is not None and finestra.albero.GetItemParent(voce) == disco
    finestra.albero.Delete(voce)
    assert apertura.voce(uno) is None
    apertura.esploratore.da_dare = [("file", uno, ([], [os.path.join(uno, "a.mp3")])), ("cartella", uno, os.path.join(uno, "Dentro")), ("finita", uno),
        ("finita", radice)]
    apertura.esploratore.finita = True
    finestra._passo_dell_apertura(apertura)
    assert finestra._apertura is None
    assert list(finestra._figli(disco)) == [] and _ultima(finestra) == "Niente da suonare dentro Prova."


def test_la_precedenza_ai_tasti(finestra, monkeypatch, tmp_path):
    # 2.7.1, dal collaudo della 2.7.0: mentre Questo PC si apriva NVDA
    # tardava di secondi. A ogni tasto il lavoro in disparte aspetta un attimo:
    # i fili del contatore, dello schedario e dell'esploratore guardano lo
    # stesso segnale, e la fetta dell'apertura si rimanda.
    _plancia_di_prova(finestra, monkeypatch, tmp_path)
    monkeypatch.setattr(modulo, "Esploratore", _EsploratoreFinto)
    finestra.albero.Expand(finestra.nodo_pc)
    disco = next(finestra._figli(finestra.nodo_pc))
    finestra._seleziona(disco)
    _tasto(finestra, codice=wx.WXK_F9, maiuscolo=True)
    apertura = finestra._apertura
    assert not finestra._cedi.is_set()
    finestra._precedenza_ai_tasti = 0.5
    _tasto(finestra, codice=wx.WXK_DOWN)
    assert finestra._cedi.is_set() and finestra.contatore.cedi.is_set() and finestra.schedario.cedi.is_set()
    assert 0.0 < finestra._cedi.trattenuto() <= 0.5
    rimandate = []
    monkeypatch.setattr(modulo.wx, "CallLater", lambda ms, funzione, *argomenti: rimandate.append((ms, funzione)))
    radice = str(tmp_path / "Disco")
    apertura.esploratore.da_dare = [("cartella", radice, os.path.join(radice, "Uno"))]
    finestra._passo_dell_apertura(apertura)
    assert apertura.esploratore.da_dare and rimandate and 0 < rimandate[-1][0] <= 500 and apertura.pianificato
    # Un modificatore da solo non conta.
    finestra._cedi = modulo.Cedi()
    _tasto(finestra, codice=wx.WXK_SHIFT)
    assert not finestra._cedi.is_set()


def test_tante_etichette_si_scrivono_a_pezzi(finestra, monkeypatch):
    # 2.7.0: con 12.600 cartelle aperte SetItemText una per una fermava la
    # finestra, e anche Freeze, per il Thaw; da ETICHETTE_A_PEZZI in su si
    # scrivono a pezzi, e una voce tolta intanto non si scrive.
    pianificati = []
    monkeypatch.setattr(modulo.wx, "CallLater", lambda _ms, funzione, *argomenti: pianificati.append(funzione))
    poche = [finestra.albero.AppendItem(finestra.nodo_pc, f"Voce {n}") for n in range(3)]
    finestra._scrivi_le_etichette([(voce, f"Nuova {n}") for n, voce in enumerate(poche)])
    assert [finestra.albero.GetItemText(v) for v in poche] == ["Nuova 0", "Nuova 1", "Nuova 2"] and not pianificati
    quante = modulo.ETICHETTE_A_PEZZI + 10
    voci = [finestra.albero.AppendItem(finestra.nodo_pc, f"Voce {n}") for n in range(quante)]
    finestra._scrivi_le_etichette([(voce, f"Nuova {n}") for n, voce in enumerate(voci)])
    assert len(pianificati) == 1 and finestra.albero.GetItemText(voci[0]) == "Voce 0"
    finestra.albero.Delete(voci.pop())
    while pianificati:
        pianificati.pop()()
    assert [finestra.albero.GetItemText(v) for v in voci] == [f"Nuova {n}" for n in range(quante - 1)]
    assert not finestra._etichette_in_attesa


def test_un_ramo_chiuso_a_mano_resta_chiuso(finestra, monkeypatch, suoni_annotati, tmp_path):
    # 2.7.0: chi naviga mentre si apre puo' chiudere un ramo con la freccia
    # sinistra, e le voci che arrivano dopo non lo riaprono.
    _plancia_di_prova(finestra, monkeypatch, tmp_path)
    monkeypatch.setattr(modulo, "Esploratore", _EsploratoreFinto)
    finestra.albero.Expand(finestra.nodo_pc)
    disco = next(finestra._figli(finestra.nodo_pc))
    finestra._seleziona(disco)
    _tasto(finestra, codice=wx.WXK_F9, maiuscolo=True)
    apertura = finestra._apertura
    radice = str(tmp_path / "Disco")
    apertura.esploratore.da_dare = [("cartella", radice, os.path.join(radice, "Due"))]
    finestra._passo_dell_apertura(apertura)
    assert finestra.albero.IsExpanded(disco)
    finestra.albero.Collapse(disco)
    apertura.esploratore.da_dare = [("cartella", radice, os.path.join(radice, "Uno"))]
    finestra._passo_dell_apertura(apertura)
    assert not finestra.albero.IsExpanded(disco) and len(list(finestra._figli(disco))) == 2


def test_l_inizio_si_dice_solo_se_dura(finestra, monkeypatch, suoni_annotati, tmp_path):
    # 1.83.2: un'apertura che dura suona l'inizio, e la fine aspetta che
    # l'inizio sia finito; una istantanea suona solo la fine.
    _plancia_di_prova(finestra, monkeypatch, tmp_path)
    monkeypatch.setattr(modulo, "Esploratore", _EsploratoreFinto)
    rimandati = []
    monkeypatch.setattr(finestra, "_dopo_il_suono", lambda funzione, *argomenti: rimandati.append((funzione, argomenti)))
    finestra.albero.Expand(finestra.nodo_pc)
    disco = next(finestra._figli(finestra.nodo_pc))
    finestra._seleziona(disco)
    _tasto(finestra, codice=wx.WXK_F9, maiuscolo=True)
    assert suoni_annotati[-1] == "apri_la_plancia"
    apertura = finestra._apertura
    radice = str(tmp_path / "Disco")
    uno = os.path.join(radice, "Uno")
    apertura.esploratore.da_dare = [("cartella", radice, uno), ("file", uno, ([], [os.path.join(uno, "a.mp3")])), ("finita", uno), ("finita", radice)]
    apertura.esploratore.lette = 3
    apertura.esploratore.finita = True
    finestra._passo_dell_apertura(apertura)
    assert _ultima(finestra) == "Aperto tutto dentro Prova: 2 voci e 1 ramo aperto, da 3 cartelle lette."
    assert [f.__name__ for f, _a in rimandati] == ["_suono"] and rimandati[0][1] == ("apri_tutto",)
    # Un ramo in memoria finisce subito: solo il suono di fine.
    finestra._seleziona(finestra.nodo_playlist)
    _tasto(finestra, codice=wx.WXK_F9, maiuscolo=True)
    assert finestra._apertura is None and suoni_annotati[-1] == "apri_tutto"


class _LetturaFinta:
    """Una lettura di sottotitoli_ocr finta: annota chi la crea e la ferma."""

    create = None

    def __init__(self, motore, dici, lingua, guasto=None):
        self.lingua, self.dici, self.guasto, self.fermata = lingua, dici, guasto, False
        _LetturaFinta.create.append(self)

    def avvia(self):
        return self

    def ferma(self):
        self.fermata = True

    def nuovo_sottotitolo(self):
        self.dici("letto")


def _ocr_finto(finestra, monkeypatch):
    import ocr
    import sottotitoli_ocr

    _LetturaFinta.create = []
    immagini = type("LetturaDelleImmaginiFinta", (_LetturaFinta,), {"tipo": "immagini"})
    impressi = type("LetturaDegliImpressiFinta", (_LetturaFinta,), {"tipo": "impressi"})
    monkeypatch.setattr(sottotitoli_ocr, "LetturaDelleImmagini", immagini)
    monkeypatch.setattr(sottotitoli_ocr, "LetturaDegliImpressi", impressi)
    # Il testo del karaoke dal video (3.28.0), finto anche lui.
    import karaoke_dal_video

    _KaraokeFinto.create = []
    monkeypatch.setattr(karaoke_dal_video, "LetturaDelKaraoke", _KaraokeFinto)
    monkeypatch.setattr(ocr, "disponibile", lambda: True)
    monkeypatch.setattr(ocr, "lingua_per", lambda etichetta: "en-US" if etichetta == "eng" else "it-IT")
    video_letto = []
    monkeypatch.setattr(finestra.motore, "leggi_il_video", lambda serve, oscura=False: video_letto.append(serve))
    return video_letto


def test_maiuscolo_f2_con_le_immagini_e_gli_impressi(finestra, monkeypatch, suoni_annotati):
    # 1.80.0, Gabriele: una traccia a immagini la legge il riconoscimento; in
    # fondo al giro, sui video, i sottotitoli impressi, letti al volo.
    tracce = _tracce(sottotitoli=2)
    tracce["sub"][1].update(codec="dvd_subtitle", lang="eng", title="")
    stato, chiamate = _video_finto(finestra, monkeypatch, tracce)
    video_letto = _ocr_finto(finestra, monkeypatch)
    _tasto(finestra, "d", maiuscolo=True)
    assert chiamate[-1] == ("sid", "1") and finestra._lettura is None
    stato["tracce"] = _tracce(sottotitoli=2, scelto_sub=0)
    stato["tracce"]["sub"][1].update(codec="dvd_subtitle", lang="eng", title="")
    _tasto(finestra, "d", maiuscolo=True)
    assert chiamate[-1] == ("sid", "2") and finestra._lettura.tipo == "immagini" and finestra._lettura.lingua == "en-US"
    assert _ultima(finestra).endswith("È fatta di immagini: la legge il riconoscimento dei caratteri di Windows.") and video_letto[-1] is True
    # Il sottotitolo che comincia arriva alla lettura, che lo legge.
    finestra._sottotitolo_a_immagini()
    stato["tracce"] = _tracce(sottotitoli=2, scelto_sub=1)
    stato["tracce"]["sub"][1].update(codec="dvd_subtitle", lang="eng", title="")
    # Dalla 3.28.0, prima degli impressi, il testo del karaoke dal video.
    _tasto(finestra, "d", maiuscolo=True)
    assert chiamate[-1] == ("sid", "no") and finestra._lettura.tipo == "karaoke" and _LetturaFinta.create[0].fermata
    stato["tracce"] = _tracce(sottotitoli=2)
    stato["tracce"]["sub"][1].update(codec="dvd_subtitle", lang="eng", title="")
    _tasto(finestra, "d", maiuscolo=True)
    assert chiamate[-1] == ("sid", "no") and finestra.impostazioni["impressi_scelti"] and finestra._lettura.tipo == "impressi"
    assert _KaraokeFinto.create[0].fermata
    assert _ultima(finestra) == "Sottotitoli impressi, letti al volo." and finestra.impostazioni["sottotitoli"] is True
    assert _LetturaFinta.create[0].fermata
    stato["tracce"] = _tracce(sottotitoli=2)
    _tasto(finestra, "d", ctrl=True, alt=True)
    assert _ultima(finestra) == "Sottotitoli letti spenti." and finestra._lettura is None and not finestra.impostazioni["impressi_scelti"]
    assert video_letto[-1] is False and finestra.impostazioni["sottotitoli"] is False


def test_gli_impressi_con_la_passata(finestra, monkeypatch, suoni_annotati, tmp_path):
    # Con la passata scelta nelle impostazioni: senza file la passata parte e
    # intanto si legge al volo; finita, il file diventa la traccia del video.
    import sottotitoli_ocr

    stato, chiamate = _video_finto(finestra, monkeypatch, _tracce())
    _ocr_finto(finestra, monkeypatch)
    finestra.impostazioni["impressi"] = "passata"
    passate = []

    class PassataFinta:
        def __init__(self, video, lingua, avanza, finita):
            self.video, self.lingua, self.avanza, self.finita = video, lingua, avanza, finita
            passate.append(self)

        def avvia(self):
            return self

        def ferma(self):
            pass

    monkeypatch.setattr(sottotitoli_ocr, "PassataDegliImpressi", PassataFinta)
    aggiunti = []
    monkeypatch.setattr(finestra.motore, "aggiungi_sottotitoli", lambda percorso, titolo, lingua, scegli=True: aggiunti.append((percorso, titolo, lingua, scegli)))
    # Gli impressi sono l'ultima scelta: dalla 3.28.0, prima di loro, c'e' il testo del karaoke dal video.
    _tasto(finestra, "d", alt=True)
    assert len(passate) == 1 and passate[0].video == stato["in_corso"] and finestra._lettura.tipo == "impressi"
    assert "passata_avviata" in suoni_annotati
    assert _ultima(finestra) == "Sottotitoli impressi, letti al volo mentre la passata li prepara per le volte dopo."
    file_scritto = tmp_path / "film.impressi.it.srt"
    file_scritto.write_text("1\n00:00:01,000 --> 00:00:02,000\nCiao\n", encoding="utf-8")
    finestra._passata_avanza(stato["in_corso"], 50)
    assert _ultima(finestra) == "Passata dei sottotitoli impressi di film.mkv: 50%."
    finestra._passata_finita(stato["in_corso"], str(file_scritto))
    assert aggiunti == [(str(file_scritto), "Sottotitoli impressi", "it", True)] and finestra._lettura is None and suoni_annotati[-1] == "passata_finita"
    # Con il file gia' fatto, che il motore ha aggiunto come traccia, il passo
    # degli impressi sceglie quello; e il giro dopo arriva a spenti.
    stato["tracce"] = _tracce(sottotitoli=1)
    stato["tracce"]["sub"][0]["title"] = "Sottotitoli impressi"
    finestra.impostazioni["sottotitoli"] = False
    finestra.impostazioni["impressi_scelti"] = False
    _tasto(finestra, "d", alt=True)
    assert chiamate[-1] == ("sid", "1") and _ultima(finestra) == "Sottotitoli impressi, dal file della passata fatta prima." and len(passate) == 1
    stato["tracce"] = _tracce(sottotitoli=1, scelto_sub=0)
    stato["tracce"]["sub"][0]["title"] = "Sottotitoli impressi"
    _tasto(finestra, "d", ctrl=True, alt=True)
    assert _ultima(finestra) == "Sottotitoli letti spenti." and chiamate[-1] == ("sid", "no")


def test_l_impostazione_degli_impressi(finestra, monkeypatch, suoni_annotati):
    lista = _ListaFinta()
    monkeypatch.setattr(modulo, "FinestraScelta", _SceltaFinta(1))
    finestra._cambia_impostazione("impressi", lista)
    assert finestra.impostazioni["impressi"] == "passata" and _salvate(finestra)["impressi"] == "passata"
    assert finestra._riga_dell_impostazione("impressi") == "Sottotitoli impressi: letti prima, con una passata che salva accanto al video un file usato le volte dopo"


def test_il_motore_aggiunge_i_file_delle_passate(finestra, tmp_path):
    # Un video appena aperto: i file delle passate fatte prima diventano tracce.
    (tmp_path / "Film.impressi.it.srt").write_text("")
    comandi, avvisi = [], []

    def comando(*argomenti, risposta=None):
        comandi.append(argomenti)
        if risposta is not None:
            risposta(None, None)

    film = str(tmp_path / "Film.mkv")
    lettore = types.SimpleNamespace(percorso=film, _richieste=1, comando=comando)
    # L'avviso del caricamento arriva quando mpv ha aggiunto il file: chi
    # legge le tracce lo trova.
    finestra.motore._aggiungi_le_passate(lettore, film, 1, lambda: avvisi.append(len(comandi)))
    assert comandi == [("sub-add", str(tmp_path / "Film.impressi.it.srt"), "auto", "Sottotitoli impressi", "it")] and avvisi == [1]
    finestra.motore._aggiungi_le_passate(lettore, str(tmp_path / "Film.mp3"), 1, lambda: avvisi.append(len(comandi)))
    assert len(comandi) == 1 and avvisi == [1, 1]
    # Revisione 1.83.0: un video ricaricato intanto non prende le passate.
    lettore._richieste = 2
    finestra.motore._aggiungi_le_passate(lettore, film, 1, lambda: avvisi.append(len(comandi)))
    assert len(comandi) == 1 and avvisi == [1, 1, 1]


def test_senza_riconoscimento_l_ultima_scelta_e_la_traccia(finestra, monkeypatch, suoni_annotati):
    import ocr

    stato, _chiamate = _video_finto(finestra, monkeypatch, _tracce(sottotitoli=1))
    monkeypatch.setattr(ocr, "disponibile", lambda: False)
    _tasto(finestra, "d", maiuscolo=True)
    stato["tracce"] = _tracce(sottotitoli=1, scelto_sub=0)
    # Senza il riconoscimento gli impressi non ci sono: la traccia e' l'ultima scelta.
    assert _premi(finestra, "d", maiuscolo=True).startswith("È già l'ultima scelta.")
    _tasto(finestra, "d", ctrl=True)
    assert _ultima(finestra) == "Sottotitoli letti spenti." and finestra.impostazioni["sottotitoli"] is False
    stato["tracce"] = _tracce()
    _tasto(finestra, "d", maiuscolo=True)
    assert _ultima(finestra) == "Sottotitoli letti accesi; questo brano non ne ha."


def test_la_traccia_a_immagini_scelta_all_apertura_si_legge(finestra, monkeypatch, suoni_annotati):
    # Revisione 1.80.0: la prima traccia scelta da MeTeOra all'apertura del
    # brano, se e' a immagini, fa partire la lettura.
    tracce = _tracce(sottotitoli=1)
    tracce["sub"][0].update(codec="hdmv_pgs_subtitle", lang="eng")
    _stato, chiamate = _video_finto(finestra, monkeypatch, tracce)
    video_letto = _ocr_finto(finestra, monkeypatch)
    finestra.impostazioni["sottotitoli"] = True
    finestra._aggiorna_il_video()
    assert ("sid", "1") in chiamate and finestra._lettura.tipo == "immagini" and finestra._lettura.lingua == "en-US" and video_letto[-1] is True


def test_la_passata_finita_non_toglie_la_traccia_scelta(finestra, monkeypatch, suoni_annotati, tmp_path):
    # Revisione 1.80.0: chi durante la passata ha scelto un'altra traccia la
    # tiene; il file si aggiunge per le volte dopo.
    import sottotitoli_ocr

    stato, _chiamate = _video_finto(finestra, monkeypatch, _tracce(sottotitoli=1))
    _ocr_finto(finestra, monkeypatch)
    aggiunti = []
    monkeypatch.setattr(finestra.motore, "aggiungi_sottotitoli", lambda percorso, titolo, lingua, scegli=True: aggiunti.append(scegli))
    finestra._passata = types.SimpleNamespace(video=stato["in_corso"], lingua="it-IT", ferma=lambda: None)
    finestra.impostazioni["sottotitoli"] = True
    finestra.impostazioni["impressi_scelti"] = False
    file_scritto = tmp_path / "film.impressi.it.srt"
    file_scritto.write_text("1\n00:00:01,000 --> 00:00:02,000\nCiao\n", encoding="utf-8")
    finestra._passata_finita(stato["in_corso"], str(file_scritto))
    assert aggiunti == [False] and "Alt con D li sceglie" in _ultima(finestra)
    # Una passata che non trova niente non si rifa' nella stessa sessione.
    finestra._passata = types.SimpleNamespace(video=stato["in_corso"], lingua="it-IT", ferma=lambda: None)
    finestra._passata_finita(stato["in_corso"], None)
    assert stato["in_corso"] in finestra._passate_vuote
    assert sottotitoli_ocr.VELOCITA_DELLA_PASSATA == 5


def test_le_impostazioni_del_karaoke(finestra, monkeypatch, suoni_annotati, sintesi_finta):
    impostati = []
    monkeypatch.setattr(finestra.motore, "imposta_il_karaoke", lambda modo, anticipo: impostati.append((modo, anticipo)))
    # Dove vanno sottotitoli e karaoke: solo al braille.
    scelta = _SceltaFinta(2)
    monkeypatch.setattr(modulo, "FinestraScelta", scelta)
    lista = _ListaFinta()
    finestra._cambia_impostazione("destinazione", lista)
    assert scelta.aperture[0] == ("Dove vanno sottotitoli e karaoke", ["Alla sintesi e al braille", "Solo alla sintesi", "Solo al braille"], 0)
    assert finestra.impostazioni["destinazione"] == "braille" and _salvate(finestra)["destinazione"] == "braille"
    assert lista.righe["destinazione"] == "Dove vanno sottotitoli e karaoke: solo al braille"
    assert _ultima(finestra) == "Sottotitoli e karaoke ora vanno solo al braille."
    finestra.impostazioni["sottotitoli"] = True
    finestra._sottotitolo("Prima riga")
    assert sintesi_finta.braille == [("nvda", "Prima riga")] and not sintesi_finta.detti and _ultima(finestra) == "Prima riga"
    # Il testo del karaoke per strofa: il motore rifa' la traccia.
    monkeypatch.setattr(modulo, "FinestraScelta", _SceltaFinta(1))
    finestra._cambia_impostazione("karaoke", lista)
    assert finestra.impostazioni["karaoke"] == "strofa" and impostati[-1] == ("strofa", 0)
    assert lista.righe["karaoke"] == "Testo del karaoke: per strofa, dove il file le segna; altrimenti per riga"
    # Annullata, la scelta resta.
    monkeypatch.setattr(modulo, "FinestraScelta", _SceltaFinta(None))
    finestra._cambia_impostazione("karaoke", lista)
    assert finestra.impostazioni["karaoke"] == "strofa" and len(impostati) == 1 and _ultima(finestra) == "Testo del karaoke: non cambiato."
    # L'anticipo, in millesimi, con il limite.
    _campo, lista = _cambia(finestra, monkeypatch, "anticipo_karaoke", "500")
    assert finestra.impostazioni["anticipo_karaoke"] == 500 and impostati[-1] == ("strofa", 500)
    assert lista.righe["anticipo_karaoke"] == "Anticipo del karaoke: 500 ms"
    assert _ultima(finestra) == "Il testo del karaoke ora arriva 500 millesimi prima del canto."
    _cambia(finestra, monkeypatch, "anticipo_karaoke", "20000")
    assert finestra.impostazioni["anticipo_karaoke"] == 10000
    _cambia(finestra, monkeypatch, "anticipo_karaoke", "0")
    assert _ultima(finestra) == "Il testo del karaoke ora arriva quando comincia il canto."
    # La dimensione e il colore della vista del karaoke (Gabriele, 3.20.0).
    _campo, lista = _cambia(finestra, monkeypatch, "altezza_karaoke", "15%")
    assert finestra.impostazioni["altezza_karaoke"] == 15 and _ultima(finestra) == "La riga da cantare ora è alta il 15% dello schermo."
    assert lista.righe["altezza_karaoke"] == "Dimensione del karaoke a tutto schermo: la riga da cantare alta il 15% dello schermo"
    _campo, lista = _cambia(finestra, monkeypatch, "colore_karaoke", "100.50.0")
    assert finestra.impostazioni["colore_karaoke"] == [100, 50, 0] and _ultima(finestra) == "La riga da cantare ora ha il colore 100.50.0."
    assert lista.righe["colore_karaoke"] == "Colore della riga da cantare: 100.50.0"
    assert finestra._misure_del_karaoke() == (0.15, (255, 128, 0))
    _cambia(finestra, monkeypatch, "colore_karaoke", "")
    assert finestra.impostazioni["colore_karaoke"] == [] and finestra._misure_del_karaoke() == (0.15, None)
    assert _ultima(finestra) == "La riga da cantare ora ha il colore automatico, quello che risalta di più sullo sfondo della console."


def test_maiuscolo_f2_sul_testo_del_karaoke(finestra, monkeypatch, suoni_annotati):
    tracce = _tracce(video=False, sottotitoli=1)
    tracce["sub"][0].update(title="Testo del karaoke, dal MIDI", lang=None)
    stato, chiamate = _video_finto(finestra, monkeypatch, tracce)
    _tasto(finestra, "d", maiuscolo=True)
    assert chiamate[-1] == ("sid", "1") and _ultima(finestra) == "Testo del karaoke letto, dal MIDI."
    stato["tracce"] = _tracce(video=False, sottotitoli=1, scelto_sub=0)
    _tasto(finestra, "d", ctrl=True, alt=True)
    assert _ultima(finestra) == "Sottotitoli letti spenti."
    # Accesi, il prossimo brano con il testo lo prende da solo.
    stato["tracce"] = tracce
    finestra.impostazioni["sottotitoli"] = True
    finestra._aggiorna_il_video()
    assert chiamate[-1] == ("sid", "1")


class _LettoreDelKaraoke:
    """Un lettore del motore finto: annota i comandi, tiene la lista delle
    tracce come farebbe mpv, e con trattieni tiene in sospeso le risposte."""

    def __init__(self, percorso):
        import motore

        self.percorso, self._richieste, self.pronto = percorso, 1, True
        self.karaoke = self.formato_imposto = None
        self.dal_vivo, self.titolo_in_onda = False, None
        self.karaoke_in_volo = self.karaoke_da_rifare = False
        self.comandi, self.in_sospeso, self.trattieni = [], [], False
        self.mpv = types.SimpleNamespace(track_list=[])
        self.aggiungi_testo = types.MethodType(motore._Lettore.aggiungi_testo, self)

    def comando(self, *argomenti, risposta=None):
        self.comandi.append(argomenti)
        tracce = self.mpv.track_list
        if argomenti[0] == "sub-add":
            tracce.append({"type": "sub", "id": max((t["id"] for t in tracce), default=0) + 1, "title": argomenti[3], "selected": argomenti[2] == "select"})
        elif argomenti[0] == "sub-remove":
            tracce[:] = [t for t in tracce if str(t["id"]) != argomenti[1]]
        elif argomenti[:2] == ("set", "sid"):
            for traccia in tracce:
                traccia["selected"] = str(traccia["id"]) == argomenti[2]
        if risposta is not None:
            if self.trattieni:
                self.in_sospeso.append(risposta)
            else:
                risposta(None, None)


def test_il_motore_aggiunge_il_testo_del_karaoke(finestra, tmp_path, monkeypatch):
    brano = tmp_path / "Canzone.mp3"
    brano.write_bytes(b"")
    (tmp_path / "Canzone.lrc").write_text("[00:01.00]Prima\n[00:02.00]Seconda\n", encoding="utf-8")
    avvisi = []
    lettore = _LettoreDelKaraoke(str(brano))
    finestra.motore._aggiungi_le_tracce(lettore, str(brano), 1, lambda: avvisi.append(len(lettore.comandi)))
    comandi = lettore.comandi
    assert comandi[0][0] == "sub-add" and comandi[0][2:] == ("auto", "Testo del karaoke, dal file LRC") and avvisi == [1]
    assert comandi[0][1].startswith("memory://1\n00:00:01,000 --> 00:00:02,000\nPrima\n") and lettore.karaoke[0] == "lrc"
    assert not lettore.karaoke_in_volo
    # Un brano ricaricato intanto, anche lo stesso, non prende il testo del
    # caricamento di prima: lo mette il suo.
    lettore._richieste = 2
    finestra.motore._aggiungi_le_tracce(lettore, str(brano), 1, lambda: avvisi.append(len(lettore.comandi)))
    assert len(comandi) == 1 and avvisi == [1, 1]
    # Un brano reso in RAM ha il formato WAV imposto: per l'aggiunta diventa
    # quello dei sottotitoli, fino al brano dopo.
    lettore = _LettoreDelKaraoke(str(brano))
    lettore.formato_imposto = "wav"
    finestra.motore._aggiungi_le_tracce(lettore, str(brano), 1)
    assert [c[:3] for c in lettore.comandi] == [("set", "file-local-options/demuxer-lavf-format", "srt"), ("sub-add", lettore.comandi[1][1], "auto")]
    # Un video, anche musicale, con il suo .lrc: le passate, poi il testo.
    video = tmp_path / "Clip.mkv"
    video.write_bytes(b"")
    (tmp_path / "Clip.lrc").write_text("[00:01.00]Dal video\n", encoding="utf-8")
    lettore = _LettoreDelKaraoke(str(video))
    finestra.motore._aggiungi_le_tracce(lettore, str(video), 1, lambda: avvisi.append("video"))
    assert [t["title"] for t in lettore.mpv.track_list] == ["Testo del karaoke, dal file LRC"] and avvisi[-1] == "video"


def test_il_karaoke_si_rifa_una_traccia_alla_volta(finestra, tmp_path, monkeypatch):
    # Revisione 1.82.0: due aggiunte insieme lasciavano due tracce, una con
    # l'anticipo vecchio; ora la seconda aspetta la prima, e resta l'ultima.
    brano = tmp_path / "Canzone.mp3"
    brano.write_bytes(b"")
    (tmp_path / "Canzone.lrc").write_text("[00:01.00]Prima\n[00:02.00]Seconda\n", encoding="utf-8")
    lettore = _LettoreDelKaraoke(str(brano))
    monkeypatch.setattr(finestra.motore, "_lettori", (lettore,))
    lettore.trattieni = True
    finestra.motore._aggiungi_le_tracce(lettore, str(brano), 1)
    assert lettore.karaoke_in_volo and len(lettore.mpv.track_list) == 1
    finestra.motore.imposta_il_karaoke("riga", 500)
    assert lettore.karaoke_da_rifare and len(lettore.mpv.track_list) == 1
    # Arriva la prima: la traccia si sceglie, e parte la seconda, con l'anticipo.
    lettore.mpv.track_list[0]["selected"] = True
    lettore.in_sospeso.pop(0)(None, None)
    assert len(lettore.mpv.track_list) == 2 and lettore.comandi[-1][1].startswith("memory://1\n00:00:00,500 --> ")
    # Arriva la seconda: la vecchia se ne va, e la scelta passa alla nuova.
    lettore.in_sospeso.pop(0)(None, None)
    assert [(t["id"], t["selected"]) for t in lettore.mpv.track_list] == [(2, True)]
    assert not lettore.karaoke_in_volo and not lettore.karaoke_da_rifare
    # Senza niente in volo si rifa' subito.
    lettore.trattieni = False
    finestra.motore.imposta_il_karaoke("strofa", 500)
    assert [(t["id"], t["selected"]) for t in lettore.mpv.track_list] == [(3, True)]


def test_gli_impressi_scelti_non_fermano_il_karaoke(finestra, monkeypatch, suoni_annotati):
    # Revisione 1.82.0: gli impressi scelti su un video valgono solo sui video.
    tracce = _tracce(video=False, sottotitoli=1)
    tracce["sub"][0].update(title="Testo del karaoke, dal MIDI", lang=None)
    stato, chiamate = _video_finto(finestra, monkeypatch, tracce)
    finestra.impostazioni["impressi_scelti"] = True
    finestra.impostazioni["sottotitoli"] = True
    finestra._aggiorna_il_video()
    assert chiamate[-1] == ("sid", "1")
    stato["tracce"] = _tracce(video=False, sottotitoli=1)
    stato["tracce"]["sub"][0].update(title="Testo del karaoke, dal MIDI", lang=None)
    _tasto(finestra, "d", maiuscolo=True)
    assert _ultima(finestra) == "Testo del karaoke letto, dal MIDI."


def test_la_destinazione_dice_se_il_braille_non_arriva(finestra, monkeypatch, suoni_annotati, sintesi_finta):
    sintesi_finta.attive["nvda"] = False
    monkeypatch.setattr(modulo, "FinestraScelta", _SceltaFinta(2))
    finestra._cambia_impostazione("destinazione", _ListaFinta())
    assert _ultima(finestra) == ("Sottotitoli e karaoke ora vanno solo al braille. Con la voce di Windows, SAPI5, il braille non arriva: "
        "ce l'hanno NVDA e JAWS.")
    monkeypatch.setattr(modulo, "FinestraScelta", _SceltaFinta(1))
    finestra._cambia_impostazione("destinazione", _ListaFinta())
    assert _ultima(finestra) == "Sottotitoli e karaoke ora vanno solo alla sintesi."


def test_la_barra_braille_a_blocchi(finestra, monkeypatch, suoni_annotati, sintesi_finta):
    # 1.83.0: alla voce il testo intero, subito; al braille i blocchi in fila.
    monkeypatch.setattr(finestra.motore, "resto_del_sottotitolo", lambda: 9.0)
    _campo, lista = _cambia(finestra, monkeypatch, "celle_braille", "20")
    assert finestra.impostazioni["celle_braille"] == 20 and lista.righe["celle_braille"] == "Celle della barra braille: 20"
    assert _ultima(finestra) == "Sottotitoli e karaoke ora arrivano al braille in blocchi di 20 celle al più."
    _campo, lista = _cambia(finestra, monkeypatch, "lettura_minima", "50")
    assert finestra.impostazioni["lettura_minima"] == 100 and lista.righe["lettura_minima"] == "Tempo minimo di lettura in braille: 100 ms"
    _cambia(finestra, monkeypatch, "lettura_minima", "1500")
    assert _ultima(finestra) == "Ogni blocco ora resta sulla barra braille almeno 1500 millesimi."
    finestra.impostazioni["sottotitoli"] = True
    finestra._sottotitolo("Partir effacer sur le Gange la douleur pouvoir parler à un ange")
    assert sintesi_finta.detti == [("nvda", "Partir effacer sur le Gange la douleur pouvoir parler à un ange")]
    assert sintesi_finta.braille == [("nvda", "Partir effacer sur")] and finestra._braille.in_fila == 3
    assert _ultima(finestra) == "Partir effacer sur le Gange la douleur pouvoir parler à un ange"
    # Spenti i sottotitoli, la fila si svuota; e anche a ogni salto del motore.
    finestra._applica_l_impostazione("sottotitoli", False)
    assert finestra._braille.in_fila == 0
    finestra.impostazioni["sottotitoli"] = True
    finestra._sottotitolo("Partir effacer sur le Gange la douleur pouvoir parler à un ange")
    assert finestra._braille.in_fila == 3
    finestra.motore.salta(5)
    assert finestra._braille.in_fila == 0
    finestra._sottotitolo("Partir effacer sur le Gange la douleur pouvoir parler à un ange")
    finestra.motore.stop()
    assert finestra._braille.in_fila == 0
    finestra.impostazioni["sottotitoli"] = False
    # Con 0 celle il testo arriva intero; solo alla sintesi, al braille niente.
    finestra.impostazioni.update(sottotitoli=True, celle_braille=0)
    finestra._braille.svuota()
    finestra._sottotitolo("Seconda riga")
    assert sintesi_finta.braille[-1] == ("nvda", "Seconda riga")
    finestra.impostazioni["destinazione"] = "sintesi"
    finestra._braille.svuota()
    finestra._sottotitolo("Terza riga")
    assert sintesi_finta.braille[-1] == ("nvda", "Seconda riga") and sintesi_finta.detti[-1] == ("nvda", "Terza riga")


def test_maiuscolo_f9_su_un_disco_lascia_fuori_le_cartelle_vuote(finestra, monkeypatch, suoni_annotati, tmp_path):
    # 1.83.1: aprendo un ramo intero le cartelle vuote non suonano una per una,
    # la cacofonia del collaudo della 1.83.0. Dalla 2.7.0 non entrano nemmeno
    # nella plancia, e la fine dice quante cartelle si sono lette.
    base = tmp_path / "Disco"
    for cartella in ("Musica", "Vuota", "Anche questa"):
        (base / cartella).mkdir(parents=True)
    (base / "Musica" / "a.mp3").write_bytes(b"")
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "Disco", data={"tipo": "cartella", "percorso": str(base), "caricato": False})
    finestra.albero.SetItemHasChildren(nodo, True)
    finestra._seleziona(nodo)
    _tasto(finestra, codice=wx.WXK_F9, maiuscolo=True)
    _aspetta_l_apertura(finestra)
    assert "niente_da_suonare" not in suoni_annotati and suoni_annotati[-1] == "apri_tutto"
    assert _ultima(finestra) == "Aperto tutto dentro Disco: 2 voci e 1 ramo aperto, da 4 cartelle lette."
    assert [finestra._nome_della_voce(v) for v in finestra._figli(nodo)] == ["Musica"]
    # Aperta a mano, una cartella vuota suona come prima.
    vuota = finestra.albero.AppendItem(nodo, "Vuota", data={"tipo": "cartella", "percorso": str(base / "Vuota"), "caricato": False})
    finestra.albero.SetItemHasChildren(vuota, True)
    finestra.albero.Expand(vuota)
    assert suoni_annotati[-1] == "niente_da_suonare"
    # Un ramo senza niente da suonare lo dice.
    soltanto_vuote = tmp_path / "Soltanto vuote"
    (soltanto_vuote / "Niente").mkdir(parents=True)
    altro = finestra.albero.AppendItem(finestra.nodo_pc, "Soltanto vuote", data={"tipo": "cartella", "percorso": str(soltanto_vuote), "caricato": False})
    finestra.albero.SetItemHasChildren(altro, True)
    finestra._seleziona(altro)
    _tasto(finestra, codice=wx.WXK_F9, maiuscolo=True)
    _aspetta_l_apertura(finestra)
    assert _ultima(finestra) == "Niente da suonare dentro Soltanto vuote." and not finestra.albero.ItemHasChildren(altro)


def test_i_totali_delle_cartelle_si_ricordano(finestra, monkeypatch, tmp_path):
    # 1.83.1: il totale si somma una volta, e lo aggiornano le variazioni
    # dello schedario; risommare tutto a ogni rinfresco fermava la finestra.
    base = tmp_path / "Disco"
    (base / "Musica").mkdir(parents=True)
    for nome in ("a.mp3", "b.mp3"):
        (base / "Musica" / nome).write_bytes(b"")
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "Disco", data={"tipo": "cartella", "percorso": str(base), "caricato": False})
    finestra.albero.SetItemHasChildren(nodo, True)
    finestra.albero.Expand(nodo)
    # Il conto del disco lo chiederebbe chi lo contiene, aprendosi.
    finestra.contatore.chiedi([str(base)])
    finestra.contatore.aspetta()
    finestra.schedario.aspetta()
    finestra._aggiorna_cartelle()
    somme = []
    vera = finestra.schedario.totale_delle_durate
    monkeypatch.setattr(finestra.schedario, "totale_delle_durate", lambda percorsi: somme.append(len(percorsi)) or vera(percorsi))
    finestra._aggiorna_cartelle()
    assert somme == []
    with finestra.schedario._lucchetto:
        finestra.schedario._metti(str(base / "Musica" / "a.mp3"), {"dim": 1, "mod": 0, "durata": 30.0, "tag": {}, "sottobrani": None, "durate_sid": None})
        finestra.schedario._metti(str(base / "Musica" / "b.mp3"), {"dim": 1, "mod": 0, "durata": 90.0, "tag": {}, "sottobrani": None, "durate_sid": None})
    finestra._aggiorna_cartelle()
    assert somme == [] and finestra.albero.GetItemText(nodo) == "Disco, 2 file, 2:00 in tutto"
    musica = next(finestra._figli(nodo))
    assert finestra.albero.GetItemText(musica) == "Musica, 2 file, 2:00 in tutto"
    # Una durata che cambia, o che sparisce, si toglie dal totale.
    with finestra.schedario._lucchetto:
        finestra.schedario._metti(str(base / "Musica" / "b.mp3"), {"dim": 2, "mod": 0, "durata": 60.0, "tag": {}, "sottobrani": None, "durate_sid": None})
        finestra.schedario._metti(str(base / "Musica" / "a.mp3"), None)
    finestra._aggiorna_cartelle()
    assert finestra.albero.GetItemText(nodo) == "Disco, 2 file, 1:00 in tutto, 1 senza durata"


def test_i_rinfreschi_si_accorpano_e_i_fili_cedono_il_passo(finestra, monkeypatch):
    # 1.83.1: piu' avvisi ravvicinati fanno un rinfresco solo, a distanza dal
    # precedente, e mentre rinfresca la finestra i fili aspettano.
    pianificati, visti = [], []
    monkeypatch.setattr(modulo.wx, "CallLater", lambda ms, funzione, *argomenti: pianificati.append((ms, funzione)))
    monkeypatch.setattr(finestra, "_schede_arrivate", lambda: visti.append(("schede", finestra.schedario.cedi.is_set(), finestra.contatore.cedi.is_set())))
    monkeypatch.setattr(finestra, "_conti_arrivati", lambda: visti.append(("conti", finestra._cedi.is_set())))
    finestra._rinfresco_chiesto("conti")
    finestra._rinfresco_chiesto("schede")
    finestra._rinfresco_chiesto("conti")
    assert len(pianificati) == 1
    pianificati.pop()[1]()
    assert visti == [("schede", True, True)] and not finestra._cedi.is_set()
    # Il prossimo aspetta tre volte la durata dell'ultimo.
    finestra._prossimo_rinfresco = time.monotonic() + 2
    finestra._rinfresco_chiesto("conti")
    assert pianificati[-1][0] > 1500
    pianificati.pop()[1]()
    assert visti[-1] == ("conti", True)


def test_la_durata_vera_di_musepack_e_dsf(finestra, monkeypatch, tmp_path):
    # 1.83.3: libmpv stima male la durata dei Musepack SV8 e dei DSF; quella
    # vera la sa mutagen, e il motore la usa anche per la dissolvenza.
    import motore

    monkeypatch.setattr(motore, "_durata_da_mutagen", lambda percorso: 84.976)
    brano = tmp_path / "Choral.mpc"
    brano.write_bytes(b"")
    lettore = _LettoreDelKaraoke(str(brano))
    lettore.durata_vera = None
    finestra.motore._aggiungi_le_tracce(lettore, str(brano), 1)
    assert lettore.durata_vera == 84.976
    lettore.mpv = types.SimpleNamespace(time_pos=10.0, duration=83.592)
    assert motore._Lettore.leggi(lettore) == (10.0, 84.976)
    # Gli altri formati tengono la durata di libmpv.
    altro = _LettoreDelKaraoke(str(tmp_path / "a.mp3"))
    altro.durata_vera = None
    finestra.motore._aggiungi_le_tracce(altro, str(tmp_path / "a.mp3"), 1)
    assert altro.durata_vera is None


def test_l_aggiornamento_nella_finestra(finestra, monkeypatch, suoni_annotati):
    # 1.84.0: la proposta, l'avanzamento e la chiusura, senza l'invito alla donazione.
    risposte = [wx.ID_NO, wx.ID_YES]
    aperte = []

    class Finta:
        def __init__(self, genitore, attuale, nuova, novita, attesa=None):
            aperte.append((attuale, nuova, novita, attesa))

        def __enter__(self):
            return self

        def __exit__(self, *_argomenti):
            return False

        def ShowModal(self):
            return risposte.pop(0)

    monkeypatch.setattr(modulo, "FinestraAggiornamento", Finta)
    assert finestra.proponi_l_aggiornamento("1.83.3", "1.84.0", "novita'", 120) is False
    assert suoni_annotati[-1] == "annullamento" and _ultima(finestra) == "Aggiornamento rimandato: te lo ripropongo al prossimo avvio."
    assert finestra.proponi_l_aggiornamento("1.83.3", "1.84.0", "novita'", 120) is True
    assert suoni_annotati[-1] == "aggiornamento" and aperte[0] == ("1.83.3", "1.84.0", "novita'", 120)
    finestra.avanzamento_dell_aggiornamento(30, 100)
    finestra.avanzamento_dell_aggiornamento(60, 100)
    assert _ultima(finestra) == "Aggiornamento: 60%." and not any(r.startswith("Aggiornamento: 30%") for r in finestra._righe)
    inviti = []
    monkeypatch.setattr(finestra, "_invito_alla_donazione", lambda genitore: inviti.append(genitore))
    finestra.chiudi_per_aggiornare()
    assert finestra.chiusa and inviti == []


def test_le_chiusure_da_sole_aspettano_il_dialogo_aperto(finestra, monkeypatch):
    # Rilievo R70: con un dialogo aperto la chiusura per l'aggiornamento e
    # quella dopo il salvataggio delle registrazioni aspettano; l'aggiornamento
    # oltre ATTESA_DELL_AGGIORNAMENTO si rimanda, e MeTeOra resta aperto.
    rimandate, adesso = [], [100.0]
    monkeypatch.setattr(modulo, "_finestra_abilitata", lambda _h: 0)
    monkeypatch.setattr(modulo.wx, "CallLater", lambda attesa, funzione, *argomenti: rimandate.append(funzione))
    monkeypatch.setattr(finestra, "_orologio_delle_registrazioni", lambda: adesso[0])
    finestra.chiudi_per_aggiornare()
    assert not finestra.chiusa and rimandate == [finestra.chiudi_per_aggiornare]
    adesso[0] += modulo.ATTESA_DELL_AGGIORNAMENTO + 1
    finestra.chiudi_per_aggiornare()
    assert not finestra.chiusa and len(rimandate) == 1 and finestra._aggiornamento_chiesto is None
    assert _ultima(finestra) == "Aggiornamento rimandato: te lo ripropongo al prossimo avvio."
    monkeypatch.setattr(finestra, "_da_salvare", lambda: False)
    finestra._chiusura_chiesta = "normale"
    try:
        finestra._prosegui_la_chiusura()
        assert not finestra.chiusa and rimandate[-1] == finestra._prosegui_la_chiusura
        assert not _ultima(finestra).startswith("Registrazioni salvate")
    finally:
        finestra._chiusura_chiesta = None


def test_dopo_l_aggiornamento_la_console_lo_dice(app, tmp_path):
    import json

    from finestra import Finestra

    (tmp_path / "MeTeOra - Impostazioni.json").write_text(json.dumps({"versione": "1.0.0"}), encoding="utf-8")
    f = Finestra(ao="null", cartella_dati=str(tmp_path))
    try:
        assert any(r.startswith(f"MeTeOra è stato aggiornato dalla 1.0.0 alla {modulo.version.VERSION}: F2") for r in f._righe)
        assert f.impostazioni["versione"] == modulo.version.VERSION
    finally:
        f.Close(force=True)
        f.Destroy()
    g = Finestra(ao="null", cartella_dati=str(tmp_path))
    try:
        assert not any("è stato aggiornato" in r for r in g._righe)
    finally:
        g.Close(force=True)
        g.Destroy()


def test_i_crediti_dicono_licenza_garanzia_e_sorgenti(finestra):
    # 1.85.0: la GPL 3 chiede nell'interfaccia il copyright, la licenza, la garanzia assente e dove leggere la licenza.
    finestra._crediti()
    testo = "\n".join(_senza_ora(r) for r in finestra._righe)
    assert "Copyright (C) 2026 Gabriele Battaglia (IZ4APU)." in testo
    assert "GNU General Public License, versione 3 o, a tua scelta, qualunque versione successiva. È distribuito senza alcuna garanzia." in testo
    assert "nel file LICENSE accanto al programma" in testo and "licenze\\SORGENTI.txt" in testo
    assert "Licenza: GPL 3." not in testo
    # 2.4.0, Gabriele: i sostenitori, subito dopo gli autori.
    righe = [_senza_ora(r) for r in finestra._righe]
    autori = next(i for i, r in enumerate(righe) if r.startswith("Autori: "))
    assert righe[autori + 1] == "Grazie a chi sostiene MeTeOra con una donazione: Massimo Diana."


def test_restano_le_uscite_libere():
    # 1.85.0: ZDSR, Dolphin, System Access e PC-Talker hanno DLL proprietarie, fuori dal pacchetto.
    import GBsintesi

    assert list(GBsintesi.USCITE) == ["nvda", "jaws", "sapi5"]
    assert {"nvda", "jaws"} == GBsintesi.CON_IL_BRAILLE


def test_una_cartella_di_rete_parziale_resta_da_riaprire(finestra, monkeypatch, tmp_path):
    # Revisione della 1.85.5: una cartella con il conto parziale e vuoto resta
    # nella plancia quando si rilegge chi la contiene, per poterla riaprire.
    (tmp_path / "Rete" / "Backup").mkdir(parents=True)
    (tmp_path / "Rete" / "Vuota").mkdir()
    monkeypatch.setattr(modulo, "in_rete", lambda percorso: True)
    finestra.contatore.conti[str(tmp_path / "Rete" / "Backup")] = []
    finestra.contatore.parziali.add(str(tmp_path / "Rete" / "Backup"))
    finestra.contatore.conti[str(tmp_path / "Rete" / "Vuota")] = []
    finestra.albero.Expand(finestra.nodo_pc)
    voce = finestra.albero.AppendItem(finestra.nodo_pc, "Rete", data={"tipo": "cartella", "percorso": str(tmp_path / "Rete"), "caricato": False})
    finestra.albero.SetItemHasChildren(voce, True)
    finestra.albero.Expand(voce)
    assert _etichette(finestra, voce) == ["Backup (conto incompleto: una cartella di rete non risponde)"]


def test_un_ramo_di_rete_che_sbaglia_subito_resta_da_riaprire(finestra, monkeypatch, suoni_annotati, tmp_path):
    # Revisione della 1.85.5: la rete che manca del tutto risponde subito con
    # un errore, come il percorso di rete non trovato (53): il ramo resta da
    # riaprire; l'accesso negato (5) resta un errore della cartella.
    monkeypatch.setattr(modulo, "in_rete", lambda percorso: True)
    errore = [53]

    def leggi_in_rete(cartella, attesa=None, fermo=None):
        raise OSError(None, "Impossibile trovare il percorso di rete", None, errore[0])

    monkeypatch.setattr(modulo, "leggi_in_rete", leggi_in_rete)
    finestra.albero.Expand(finestra.nodo_pc)
    voce = finestra.albero.AppendItem(finestra.nodo_pc, "Box", data={"tipo": "cartella", "percorso": str(tmp_path / "Box"), "caricato": False})
    finestra.albero.SetItemHasChildren(voce, True)
    finestra.albero.Expand(voce)
    assert suoni_annotati[-1] == "errore" and _ultima(finestra).endswith("Riaprendo il ramo si riprova.")
    assert finestra._dati(voce)["caricato"] is False and finestra.albero.ItemHasChildren(voce)
    assert str(tmp_path / "Box").lower() not in finestra.contatore.cartelle_mute
    errore[0] = 5
    altra = finestra.albero.AppendItem(finestra.nodo_pc, "Chiusa", data={"tipo": "cartella", "percorso": str(tmp_path / "Chiusa"), "caricato": False})
    finestra.albero.SetItemHasChildren(altra, True)
    finestra.albero.Expand(altra)
    assert _ultima(finestra).startswith(f"Non riesco a leggere {tmp_path / 'Chiusa'}") and not finestra.albero.ItemHasChildren(altra)


def test_aggiorna_su_questa_rete_riprova_le_cartelle_di_rete(finestra, monkeypatch):
    # Revisione della 1.85.5: Aggiorna su Questa rete dimentica i conti di
    # rete e le mute, come promette il manuale; i conti dei dischi restano.
    import contatore as modulo_contatore

    monkeypatch.setattr(modulo_contatore, "in_rete", lambda percorso: percorso.startswith("\\\\"))
    conta = finestra.contatore
    rete, disco = "\\\\box\\dati\\Video", "C:\\Musica"
    conta.conti.update({rete: [], disco: ["C:\\Musica\\a.mp3"]})
    conta.parziali.add(rete)
    conta.non_risponde("\\\\box\\dati\\Backup")
    conta.mute.add("\\\\box\\dati")
    finestra._aggiorna_ramo(finestra.nodo_rete)
    assert rete not in conta.conti and not conta.parziali and not conta.mute and not conta.cartelle_mute
    assert conta.conti[disco] == ["C:\\Musica\\a.mp3"]


def test_il_ramo_di_rete_dice_l_errore_di_windows(finestra, monkeypatch, suoni_annotati, tmp_path):
    # Revisione della 1.85.5: un errore di rete lascia il ramo da riaprire e ne
    # dice il testo; un errore che non e' della rete, come 1117, e' della
    # cartella.
    monkeypatch.setattr(modulo, "in_rete", lambda percorso: True)
    errore = [OSError(None, "Impossibile trovare il percorso di rete", None, 53)]

    def leggi_in_rete(cartella, attesa=None, fermo=None):
        raise errore[0]

    monkeypatch.setattr(modulo, "leggi_in_rete", leggi_in_rete)
    finestra.albero.Expand(finestra.nodo_pc)
    voce = finestra.albero.AppendItem(finestra.nodo_pc, "Box", data={"tipo": "cartella", "percorso": str(tmp_path / "Box"), "caricato": False})
    finestra.albero.SetItemHasChildren(voce, True)
    finestra.albero.Expand(voce)
    assert _ultima(finestra) == f"{tmp_path / 'Box'} non risponde: Impossibile trovare il percorso di rete. Riaprendo il ramo si riprova."
    errore[0] = OSError(None, "Errore di I/O sul dispositivo", None, 1117)
    altra = finestra.albero.AppendItem(finestra.nodo_pc, "Guasta", data={"tipo": "cartella", "percorso": str(tmp_path / "Guasta"), "caricato": False})
    finestra.albero.SetItemHasChildren(altra, True)
    finestra.albero.Expand(altra)
    assert _ultima(finestra) == f"Non riesco a leggere {tmp_path / 'Guasta'}: Errore di I/O sul dispositivo" and not finestra.albero.ItemHasChildren(altra)


def test_aggiorna_su_un_ramo_di_rete_rifa_i_conti_delle_sorelle(finestra, monkeypatch, tmp_path):
    # Revisione della 1.85.5: Aggiorna su un ramo di una radice lasciata
    # perdere la fa tornare viva, e i conti parziali delle altre sue cartelle
    # si rifanno.
    (tmp_path / "Rete" / "Video").mkdir(parents=True)
    monkeypatch.setattr(modulo, "in_rete", lambda percorso: True)
    richiesti = []
    vero_chiedi = finestra.contatore.chiedi
    monkeypatch.setattr(finestra.contatore, "chiedi", lambda cartelle: (richiesti.extend(cartelle), vero_chiedi([]))[1])
    radice = os.path.splitdrive(str(tmp_path))[0].lower()
    sorella = str(tmp_path / "Rete" / "Musica")
    finestra.contatore.mute.add(radice)
    finestra.contatore.conti[sorella] = []
    finestra.contatore.parziali.add(sorella)
    finestra.albero.Expand(finestra.nodo_pc)
    voce = finestra.albero.AppendItem(finestra.nodo_pc, "Video", data={"tipo": "cartella", "percorso": str(tmp_path / "Rete" / "Video"), "caricato": False})
    finestra.albero.SetItemHasChildren(voce, True)
    finestra._aggiorna_ramo(voce)
    assert sorella in richiesti and radice not in finestra.contatore.mute and sorella not in finestra.contatore.parziali


def test_il_cestino_rifa_i_conti_che_dimentica_restituisce(finestra, suoni_annotati, tmp_path, monkeypatch):
    # Revisione della 1.85.5: le cartelle che dimentica torna da ricontare,
    # quando la radice di rete torna viva, si chiedono al contatore.
    import questo_pc

    monkeypatch.setattr(questo_pc, "nel_cestino", lambda p: True)
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo: True)
    monkeypatch.setattr(finestra.contatore, "dimentica", lambda percorso, anche_sopra=True: ["\\\\box\\dati\\Musica"])
    richiesti = []
    monkeypatch.setattr(finestra.contatore, "chiedi", richiesti.extend)
    (tmp_path / "Vuota").mkdir()
    finestra.albero.Expand(finestra.nodo_pc)
    vuota = finestra.albero.AppendItem(finestra.nodo_pc, "Vuota", data={"tipo": "cartella", "percorso": str(tmp_path / "Vuota"), "caricato": False})
    finestra._seleziona(vuota)
    finestra._al_cestino(vuota)
    assert suoni_annotati[-1] == "cestino" and "\\\\box\\dati\\Musica" in richiesti


def test_aggiorna_su_questa_rete_riconta_le_unita_di_rete_di_questo_pc(finestra, monkeypatch):
    # Revisione della 1.85.5: le cartelle di rete aperte sotto Questo PC, come
    # un'unita' di rete con la lettera, si ricontano dopo Aggiorna su Questa rete.
    import contatore as modulo_contatore

    monkeypatch.setattr(modulo_contatore, "in_rete", lambda percorso: percorso.startswith("Z:"))
    richiesti = []
    monkeypatch.setattr(finestra.contatore, "chiedi", richiesti.extend)
    finestra.albero.Expand(finestra.nodo_pc)
    voce = finestra.albero.AppendItem(finestra.nodo_pc, "Video", data={"tipo": "cartella", "percorso": "Z:\\Video", "caricato": True})
    finestra.albero.AppendItem(voce, "film.mkv", data={"tipo": "attesa"})
    finestra.contatore.conti.update({"Z:\\Video": ["Z:\\Video\\film.mkv"], "Z:\\Altro": []})
    finestra._aggiorna_ramo(finestra.nodo_rete)
    assert richiesti == ["Z:\\Video"] and "Z:\\Video" not in finestra.contatore.conti


def test_f11_in_rete_aspetta_come_la_plancia(finestra, monkeypatch, tmp_path):
    # Revisione della 1.85.5: F11 su una cartella di rete aspetta otto secondi,
    # non tre; anche il censimento dei brani.
    import dettagli

    attese = []
    monkeypatch.setattr(modulo.questa_rete, "raggiungibile", lambda percorso, attesa=3.0: attese.append(attesa) or False)
    monkeypatch.setattr(modulo, "in_rete", lambda percorso: True)
    righe = finestra._dettagli_della_cartella(str(tmp_path), False, lambda: False)
    assert righe[-1].endswith("non risponde: la rete o il disco sono spenti, o lontani.")
    monkeypatch.setattr(dettagli, "in_rete", lambda percorso: True)
    assert dettagli.censisci_brani([str(tmp_path / "a.mp3")])["lontani"] == 1
    assert attese == [modulo.questa_rete.ATTESA_IN_SOTTOFONDO] * 2 and modulo.questa_rete.ATTESA_IN_SOTTOFONDO == 8.0


def test_ctrl_f12_spegne_e_maiuscolo_f12_riaccende_i_tasti_rapidi(finestra, suoni_annotati):
    # 1.86.0 (Gabriele): spenti, lettere, cifre e segni vanno ai controlli; i
    # tasti funzione restano; a ogni avvio sono accesi.
    assert finestra._tasti_rapidi is True
    # Maiuscolo con F12 accende soltanto, Ctrl con F12 spegne (collaudo della 2.0.0).
    _tasto(finestra, codice=wx.WXK_F12, maiuscolo=True)
    assert finestra._tasti_rapidi is True and _ultima(finestra) == "Già così. Tasti rapidi accesi."
    _tasto(finestra, codice=wx.WXK_F12, ctrl=True)
    assert finestra._tasti_rapidi is False and suoni_annotati[-1] == "tasti_spenti"
    assert _ultima(finestra) == "Tasti rapidi spenti: le lettere cercano nella plancia per iniziale. Maiuscolo con F12 li riaccende."
    _tasto(finestra, codice=wx.WXK_F12, ctrl=True)
    assert finestra._tasti_rapidi is False and _ultima(finestra).startswith("Già così. Tasti rapidi spenti")
    righe, suonati = len(finestra._righe), len(suoni_annotati)
    finestra._fuoco_nella_plancia = lambda: True
    for carattere, maiuscolo in (("x", False), ("b", True), ("1", False), ("\\", False), ("[", False)):
        evento = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
        evento.SetUnicodeKey(ord(carattere.upper()))
        evento.SetKeyCode(ord(carattere.upper()))
        evento.SetShiftDown(maiuscolo)
        assert finestra._esegui_il_tasto(evento) is False and evento.GetSkipped(), carattere
    assert len(finestra._righe) == righe and len(suoni_annotati) == suonati
    # Fuori dalla plancia il carattere non arriva al controllo, che suonerebbe
    # l'avviso di Windows: lo dice la console, sempre sulla stessa riga.
    finestra._fuoco_nella_plancia = lambda: False
    for carattere in ("x", "y"):
        evento = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
        evento.SetUnicodeKey(ord(carattere.upper()))
        evento.SetKeyCode(ord(carattere.upper()))
        assert finestra._esegui_il_tasto(evento) is True and not evento.GetSkipped()
    assert len(finestra._righe) == righe + 1 and suoni_annotati[-1] == "non_disponibile"
    assert _ultima(finestra) == "Tasti rapidi spenti: le lettere cercano solo nella plancia, F5. Maiuscolo con F12 li riaccende."
    # Nella plancia il carattere arriva all'albero, per la ricerca per iniziale.
    evento = wx.KeyEvent(wx.wxEVT_CHAR)
    evento.SetUnicodeKey(ord("p"))
    finestra._carattere_nell_albero(evento)
    assert evento.GetSkipped()
    # Il cruscotto lo dice per primo.
    assert finestra.righe_del_cruscotto()[0] == "Tasti rapidi spenti: lettere, cifre e segni vanno alla plancia, che cerca per iniziale; Maiuscolo con F12 li riaccende."
    # I tasti funzione restano: F7 porta al cruscotto.
    _tasto(finestra, codice=wx.WXK_F7)
    assert suoni_annotati[-1] == "cruscotto"
    _tasto(finestra, codice=wx.WXK_F12, maiuscolo=True)
    assert finestra._tasti_rapidi is True and suoni_annotati[-1] == "tasti_accesi" and _ultima(finestra) == "Tasti rapidi accesi."
    assert not finestra.righe_del_cruscotto()[0].startswith("Tasti rapidi spenti")
    evento = wx.KeyEvent(wx.wxEVT_CHAR)
    evento.SetUnicodeKey(ord("p"))
    finestra._carattere_nell_albero(evento)
    assert not evento.GetSkipped()
    _tasto(finestra, "z", maiuscolo=True)
    assert _ultima(finestra) == "Maiuscolo+Z non ha un comando."


def test_con_i_tasti_spenti_l_albero_cerca_per_iniziale(finestra):
    # 1.86.0: la prova vera della ricerca per iniziale dell'albero di Windows,
    # con un carattere mandato al controllo come lo manda la tastiera.
    import ctypes

    wm_char = 0x0102
    radice = finestra.albero.AppendItem(finestra.albero.GetRootItem(), "Prova delle iniziali", data={"tipo": "comando", "comando": "impostazioni"})
    voci = {nome: finestra.albero.AppendItem(radice, nome, data={"tipo": "comando", "comando": "impostazioni"}) for nome in ("Alfa", "Beta", "Gamma")}
    finestra.albero.Expand(radice)
    finestra._seleziona(voci["Alfa"])

    def scrivi(lettera):
        ctypes.windll.user32.SendMessageW(finestra.albero.GetHandle(), wm_char, ord(lettera), 0)
        wx.Yield()

    scrivi("g")
    assert finestra.albero.GetItemText(finestra.albero.GetFocusedItem()) == "Alfa"
    finestra._tasti_rapidi = False
    scrivi("g")
    assert finestra.albero.GetItemText(finestra.albero.GetFocusedItem()) == "Gamma"
    # La selezione segue il fuoco: i comandi agiscono su Gamma, non su Alfa.
    assert finestra.albero.GetItemText(finestra._voce_di_lavoro()) == "Gamma"
    assert [finestra.albero.GetItemText(v) for v in finestra._voci_selezionate()] == ["Gamma"]


def test_i_file_aperti_da_windows(finestra, monkeypatch, suoni_annotati, tmp_path):
    # 1.91.0: dalla riga di comando, da un'altra copia o trascinati, i file
    # arrivati insieme suonano come una lista sola, che non entra fra le
    # playlist; dalla 3.31.0 e' quella dei File aperti, in ordine.
    suonati = _finto_motore(finestra, monkeypatch)
    for nome in ("b.mp3", "a.flac", "testo.txt"):
        (tmp_path / nome).write_bytes(b"")
    (tmp_path / "album").mkdir()
    (tmp_path / "album" / "c.ogg").write_bytes(b"")
    finestra.apri_dall_esterno([str(tmp_path / "b.mp3"), str(tmp_path / "testo.txt")])
    finestra.apri_dall_esterno([str(tmp_path / "a.flac"), str(tmp_path / "album"), str(tmp_path / "b.mp3")])
    assert finestra._apertura_esterna_pianificata
    finestra._apri_i_percorsi()
    assert suonati == [("a.flac", None)]
    pl = finestra.coda.playlist
    assert pl.nome == "File aperti" and [os.path.basename(b.percorso) for b in pl.brani] == ["a.flac", "b.mp3", "c.ogg"]
    assert pl not in finestra.archivio.playlist and pl is finestra.file_aperti
    assert any(_senza_ora(r) == "MeTeOra non suona testo.txt: non è un formato che conosce, o non c'è." for r in finestra._righe)
    # Una cartella sola suona come X su di lei.
    cartelle = []
    monkeypatch.setattr(finestra, "_riproduci_cartella", cartelle.append)
    finestra.apri_dall_esterno([str(tmp_path / "album")])
    finestra._apri_i_percorsi()
    assert cartelle == [str(tmp_path / "album")]
    # Niente da suonare: lo si dice.
    finestra.apri_dall_esterno([str(tmp_path / "testo.txt")])
    finestra._apri_i_percorsi()
    assert suoni_annotati[-1] == "niente_da_suonare" and _ultima(finestra) == "Niente da suonare in quello che arriva da Windows."


def test_i_file_aperti_nel_loro_ramo(finestra, monkeypatch, suoni_annotati, tmp_path):
    # 3.31.0, segnalato da Marco Bernini: piu' file aperti insieme da Esplora
    # risorse fanno una playlist temporanea, nel ramo File aperti, che suona
    # dal primo, va avanti e si ferma all'ultimo; si salva come playlist e si
    # chiude dal suo menu.
    suonati = _finto_motore(finestra, monkeypatch)
    cartella = tmp_path / "Concerto"
    cartella.mkdir()
    for nome in ("Traccia 10.mp3", "Traccia 2.mp3", "Traccia 1.mp3", "Traccia 3.mp3"):
        (cartella / nome).write_bytes(b"")
    # Le copie lanciate da Esplora risorse arrivano in un ordine qualsiasi.
    for nome in ("Traccia 10.mp3", "Traccia 2.mp3", "Traccia 1.mp3"):
        finestra.apri_dall_esterno([str(cartella / nome)], "copia")
    finestra._apri_i_percorsi()
    pl = finestra.file_aperti
    assert [os.path.basename(b.percorso) for b in pl.brani] == ["Traccia 1.mp3", "Traccia 2.mp3", "Traccia 10.mp3"]
    assert suonati == [("Traccia 1.mp3", None)] and finestra.coda.playlist is pl and pl not in finestra.archivio.playlist
    assert any(_senza_ora(r) == "3 file aperti insieme: sono nel ramo File aperti della plancia." for r in finestra._righe)
    nodo = finestra.nodo_file_aperti
    radice = list(finestra._figli(finestra.albero.GetRootItem()))
    assert radice[radice.index(finestra.nodo_preferiti) + 1] == nodo
    assert finestra.albero.GetItemText(nodo) == "File aperti, brani: 3 (senza durata)"
    assert [n for n, _a in finestra._voci_del_menu(finestra._dati(nodo))] == ["Riproduci", "Salva come playlist", "Chiudi", "Leggi i dettagli"]
    assert finestra._nome_della_voce(nodo) == "File aperti"
    finestra._seleziona(nodo)
    assert finestra._ramo_della_ricerca()[0] == "nei File aperti"
    finestra.albero.Expand(nodo)
    assert [finestra._dati(v)["brano"] for v in finestra._figli(nodo)] == pl.brani
    # La copia arrivata in ritardo, a tre secondi al piu' dall'arrivo prima,
    # che riparte a ogni arrivo, vi si aggiunge al suo posto; la voce nuova si
    # inserisce, e il fuoco resta sulla sua voce. Cio' che suona non cambia.
    finestra._ultimo_arrivo_da_windows -= modulo.ACCODA_I_FILE_DA_WINDOWS - 0.5
    fuoco = list(finestra._figli(nodo))[2]
    finestra._seleziona(fuoco)
    finestra.apri_dall_esterno([str(cartella / "Traccia 3.mp3")], "copia")
    finestra._apri_i_percorsi()
    assert finestra.file_aperti is pl and suonati == [("Traccia 1.mp3", None)]
    assert [os.path.basename(b.percorso) for b in pl.brani] == ["Traccia 1.mp3", "Traccia 2.mp3", "Traccia 3.mp3", "Traccia 10.mp3"]
    assert [finestra._dati(v)["brano"] for v in finestra._figli(nodo)] == pl.brani
    assert finestra._voce_corrente() == fuoco and finestra._dati(fuoco)["brano"] is pl.brani[3]
    assert finestra.albero.GetItemText(nodo) == "File aperti, brani: 4 (senza durata)"
    assert _ultima(finestra) == "Aggiunto ai File aperti 1 file: ora sono 4."
    # Va avanti da sola e, con la ripetizione spenta, si ferma all'ultimo.
    assert finestra.impostazioni["ripetizione"] == "spenta"
    for _brano in range(4):
        finestra._brano_finito()
    assert [s[0] for s in suonati] == ["Traccia 1.mp3", "Traccia 2.mp3", "Traccia 3.mp3", "Traccia 10.mp3"]
    # Salva come playlist, con il nome della cartella proposto.
    risposta = _DialogoFinto("Il concerto")
    monkeypatch.setattr(modulo, "DialogoTesto", risposta)
    finestra._salva_i_file_aperti()
    salvata = finestra.archivio.playlist[-1]
    assert salvata.nome == "Il concerto" and [b.percorso for b in salvata.brani] == [b.percorso for b in pl.brani]
    assert all(a is not b for a, b in zip(salvata.brani, pl.brani, strict=True))
    # Un gruppo nuovo, passati i tre secondi, ne prende il posto nello stesso ramo.
    finestra._ultimo_arrivo_da_windows -= modulo.ACCODA_I_FILE_DA_WINDOWS + 1
    finestra.apri_dall_esterno([str(cartella / "Traccia 3.mp3"), str(cartella / "Traccia 2.mp3")], "copia")
    finestra._apri_i_percorsi()
    assert finestra.nodo_file_aperti == nodo and finestra.file_aperti is not pl
    assert suonati[-1] == ("Traccia 2.mp3", None) and finestra.albero.GetItemText(nodo) == "File aperti, brani: 2 (senza durata)"
    assert not finestra.albero.IsExpanded(nodo)
    # Un file solo, dopo, suona da se', come prima.
    finestra._ultimo_arrivo_da_windows -= modulo.ACCODA_I_FILE_DA_WINDOWS + 1
    finestra.apri_dall_esterno([str(cartella / "Traccia 1.mp3")], "copia")
    finestra._apri_i_percorsi()
    assert finestra.coda.playlist.nome == "file aperto" and len(finestra.file_aperti.brani) == 2
    assert suonati[-1] == ("Traccia 1.mp3", None)
    # Chiudi toglie il ramo, e il fuoco va alla voce dopo.
    finestra._seleziona(nodo)
    finestra._chiudi_i_file_aperti()
    assert finestra.nodo_file_aperti is None and finestra.file_aperti is None
    assert finestra._voce_corrente() == finestra.nodo_playlist and suoni_annotati[-1] == "ramo_chiuso"
    assert _ultima(finestra) == "Il ramo File aperti è chiuso."
    # La chiusura si conta a parte, non fra i rami chiusi con le frecce.
    assert finestra._statistiche.dati["eventi"].get("ramo_chiuso", 0) == 0
    conti = finestra._statistiche.dati["conti"]
    assert conti["liste_dei_file_aperti"] == 2 and conti["file_nei_file_aperti"] == 6 and conti["playlist_dai_file_aperti"] == 1
    assert conti["file_aperti_chiusi"] == 1


def test_i_file_aperti_che_arrivano_alla_spicciolata(finestra, monkeypatch, tmp_path):
    # Revisione della 3.31.0: il primo file arrivato da solo entra nei File
    # aperti con il gruppo che lo segue; i nuovi che vanno davanti al primo,
    # mentre il primo suona ancora, fanno ripartire dal primo; un brano
    # scelto intanto, invece, continua.
    suonati = _finto_motore(finestra, monkeypatch)
    for nome in ("a.mp3", "b.mp3", "c.mp3", "d.mp3", "e.mp3"):
        (tmp_path / nome).write_bytes(b"")
    finestra.apri_dall_esterno([str(tmp_path / "c.mp3")], "copia")
    finestra._apri_i_percorsi()
    assert finestra.file_aperti is None and suonati == [("c.mp3", None)]
    finestra.apri_dall_esterno([str(tmp_path / "d.mp3"), str(tmp_path / "e.mp3")], "copia")
    finestra._apri_i_percorsi()
    pl = finestra.file_aperti
    assert [os.path.basename(b.percorso) for b in pl.brani] == ["c.mp3", "d.mp3", "e.mp3"] and suonati[-1] == ("c.mp3", None)
    assert finestra.coda.playlist is pl
    finestra.apri_dall_esterno([str(tmp_path / "a.mp3")], "copia")
    finestra._apri_i_percorsi()
    assert [os.path.basename(b.percorso) for b in pl.brani] == ["a.mp3", "c.mp3", "d.mp3", "e.mp3"] and suonati[-1] == ("a.mp3", None)
    # Ora suona un altro brano della lista: quello resta.
    finestra._suona(pl, pl.brani[2])
    finestra.apri_dall_esterno([str(tmp_path / "b.mp3")], "copia")
    finestra._apri_i_percorsi()
    assert len(pl.brani) == 5 and suonati[-1] == ("d.mp3", None)


def test_il_trascinamento_sulla_finestra(finestra, monkeypatch):
    arrivati = []
    # Dalla 1.103.0 il trascinamento dice anche da dove arrivano, per le statistiche.
    monkeypatch.setattr(finestra, "apri_dall_esterno", lambda percorsi, da=None: arrivati.append((percorsi, da)))
    for controllo in (finestra.albero, finestra.console, finestra.cruscotto):
        bersaglio = controllo.GetDropTarget()
        assert isinstance(bersaglio, modulo._Trascinamento)
        assert bersaglio.OnDropFiles(0, 0, ["C:\\m\\a.mp3"]) is True
    wx.Yield()
    assert arrivati == [(["C:\\m\\a.mp3"], "trascinamento")] * 3


def test_le_associazioni_dalle_impostazioni(finestra, monkeypatch, suoni_annotati):
    # 1.91.0: solo dal programma compilato; registra, poi la pagina delle app
    # predefinite; oppure toglie.
    import sys as modulo_sys

    finestra._associa_i_formati(None)
    assert suoni_annotati[-1] == "non_disponibile" and "solo dal programma compilato" in _ultima(finestra)
    monkeypatch.setattr(modulo_sys, "frozen", True, raising=False)
    fatti, scelte = [], [0, 1]

    class Scelta:
        def __init__(self, _genitore, titolo, righe, selezione):
            fatti.append(("scelta", titolo, len(righe), selezione))

        def __enter__(self):
            return self

        def __exit__(self, *_argomenti):
            return False

        def ShowModal(self):
            return wx.ID_OK

        def GetSelection(self):
            return scelte.pop(0)

    monkeypatch.setattr(modulo, "FinestraScelta", Scelta)
    monkeypatch.setattr(modulo.associazioni, "registra", lambda eseguibile: fatti.append(("registra", eseguibile)) or 150)
    monkeypatch.setattr(modulo.associazioni, "togli", lambda: fatti.append(("togli",)))
    monkeypatch.setattr(modulo.associazioni, "apri_le_app_predefinite", lambda: fatti.append(("pagina",)))
    finestra._associa_i_formati(None)
    assert fatti == [("scelta", "Associazioni dei formati", 2, 0), ("registra", modulo_sys.executable), ("pagina",)]
    assert _ultima(finestra).startswith("MeTeOra ora compare in Apri con per 150 formati.")
    finestra._associa_i_formati(None)
    assert fatti[-1] == ("togli",) and _ultima(finestra) == "MeTeOra non è più nelle associazioni dei formati."


def test_i_file_lunghi_riprendono_dal_punto_lasciato(finestra, monkeypatch, tmp_path):
    # 1.92.0: un file piu' lungo del limite riprende dal punto lasciato; X da
    # capo, i file corti e la fine del brano no.
    chiamate = []
    stato = {"in_corso": None, "durata": 3600.0, "posizione": 0.0}
    monkeypatch.setattr(finestra.motore, "suona", lambda percorso, sottobrano=None, inizio=None, **_altro: chiamate.append((percorso, inizio))
        or stato.update(in_corso=percorso))
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda _self: stato["in_corso"]))
    monkeypatch.setattr(type(finestra.motore), "durata", property(lambda _self: stato["durata"]))
    monkeypatch.setattr(type(finestra.motore), "posizione", property(lambda _self: stato["posizione"]))
    finestra.motore.sottobrani = None
    libro = r"C:\m\libro.m4b"
    pl = modulo.Playlist("prova", [modulo.Brano(libro), modulo.Brano(r"C:\m\canzone.mp3")], cartella="")
    finestra.posizioni.ricorda(libro, 1500, 3600)
    finestra._suona(pl, pl.brani[0])
    assert chiamate[-1] == (libro, 1500.0)
    assert any(_senza_ora(r) == "Riprendo da 25:00, dove l'avevi lasciato: X lo fa ripartire da capo." for r in finestra._righe)
    # X da capo riparte dall'inizio.
    finestra._suona(pl, pl.brani[0], "da_capo")
    assert chiamate[-1] == (libro, None)
    # Mentre suona, il giro ricorda il punto; lo stop anche.
    stato["posizione"] = 2000.0
    finestra._ricorda_la_posizione()
    assert finestra.posizioni.dove(libro) == 2000.0
    stato["posizione"] = 2100.0
    monkeypatch.setattr(finestra.motore, "stop", lambda sfumando=False: None)
    finestra._comando_stop()
    assert finestra.posizioni.dove(libro) == 2100.0
    # Un file corto non ha un punto.
    stato["durata"] = 200.0
    stato["in_corso"] = r"C:\m\canzone.mp3"
    stato["posizione"] = 100.0
    finestra._ricorda_la_posizione()
    assert finestra.posizioni.dove(r"C:\m\canzone.mp3") is None
    # Con il limite a 0 nessun file riprende.
    finestra.impostazioni["ripresa_oltre"] = 0
    finestra._suona(pl, pl.brani[0])
    assert chiamate[-1] == (libro, None)
    finestra.impostazioni["ripresa_oltre"] = 10
    # Arrivato alla fine, il file dimentica il punto.
    finestra.coda.imposta(pl, pl.brani[0])
    monkeypatch.setattr(finestra, "_seguente_automatico", lambda: None)
    monkeypatch.setattr(finestra, "_fine_della_lista", lambda: None)
    finestra._brano_finito()
    assert finestra.posizioni.dove(libro) is None


def test_le_posizioni_si_salvano_ogni_tanto(finestra, tmp_path):
    finestra.posizioni.ricorda(r"C:\m\film.mkv", 600, 7200)
    for _ in range(modulo.GIRI_PER_SALVARE):
        finestra._giro_delle_posizioni(None)
    assert (tmp_path / modulo.FILE_POSIZIONI).exists() and not finestra.posizioni.modificate


def test_virgola_e_punto_vanno_ai_capitoli(finestra, monkeypatch, suoni_annotati):
    # 1.93.0: virgola e punto, con i capitoli di libmpv; oltre i primi secondi
    # la virgola torna all'inizio del capitolo.
    stato = {"posizione": 700.0}
    salti = []
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda _self: r"C:\m\libro.m4b"))
    monkeypatch.setattr(type(finestra.motore), "posizione", property(lambda _self: stato["posizione"]))
    monkeypatch.setattr(finestra.motore, "capitoli", lambda: [(0.0, "Uno"), (600.0, "Due"), (1200.0, "")])
    monkeypatch.setattr(finestra.motore, "vai_a", lambda secondi: salti.append(secondi) or stato.update(posizione=secondi))
    _tasto(finestra, ",", maiuscolo=True)
    assert salti == [1200.0] and suoni_annotati[-1] == "capitolo_successivo" and _ultima(finestra) == "Capitolo 3 di 3, 20:00."
    _tasto(finestra, ",", maiuscolo=True)
    assert _ultima(finestra) == "È l'ultimo capitolo." and len(salti) == 1
    stato["posizione"] = 1210.0
    _tasto(finestra, ",", ctrl=True)
    assert salti[-1] == 1200.0 and suoni_annotati[-1] == "capitolo_precedente"
    _tasto(finestra, ",", ctrl=True)
    assert salti[-1] == 600.0 and _ultima(finestra) == "Capitolo 2 di 3: Due, 10:00."
    _tasto(finestra, ",", ctrl=True)
    _tasto(finestra, ",", ctrl=True)
    assert salti[-1] == 0.0 and _ultima(finestra) == "È il primo capitolo."
    # La virgola da sola dice il capitolo; Alt l'ultimo, Ctrl e Alt il primo (issue 38).
    assert _premi(finestra, ",").startswith("Capitolo 1 di 3")
    _tasto(finestra, ",", alt=True)
    assert salti[-1] == 1200.0 and _ultima(finestra).startswith("Capitolo 3 di 3")
    assert _premi(finestra, ",", alt=True) == "Sei già nell'ultimo capitolo."
    _tasto(finestra, ",", ctrl=True, alt=True)
    assert salti[-1] == 0.0
    # Senza capitoli, lo si dice; e con i capitoli dei tag nello schedario si va lo stesso.
    monkeypatch.setattr(finestra.motore, "capitoli", lambda: [])
    _tasto(finestra, ",", maiuscolo=True)
    assert _ultima(finestra) == "libro.m4b non ha capitoli."
    finestra.schedario.schede[r"C:\m\libro.m4b"] = {"durata": 1800.0, "capitoli": [[0, "A"], [900, "B"]]}
    _tasto(finestra, ",", maiuscolo=True)
    assert salti[-1] == 900.0


def test_i_capitoli_dei_video_dei_siti(finestra, monkeypatch, suoni_annotati):
    # Gabriele, 15 novembre 2026: i capitoli di un video di YouTube, dalla
    # scheda di yt-dlp nello schedario; quelli senza nome si dicono con il
    # numero e il tempo, senza il segnaposto di yt-dlp.
    import indirizzi

    pagina = "https://www.youtube.com/watch?v=prova"
    finestra.schedario.metti_la_scheda(pagina, indirizzi.scheda_dell_info({"title": "Corso", "duration": 900, "chapters": [
        {"start_time": 0, "title": "<Untitled Chapter 1>"}, {"start_time": 379.0, "title": "How do we write Code?"}]}))
    stato = {"posizione": 100.0}
    salti = []
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda _self: pagina))
    monkeypatch.setattr(type(finestra.motore), "posizione", property(lambda _self: stato["posizione"]))
    monkeypatch.setattr(finestra.motore, "vai_a", lambda secondi: salti.append(secondi) or stato.update(posizione=secondi))
    assert _premi(finestra, ",") == "Capitolo 1 di 2, 0:00."
    _tasto(finestra, ",", maiuscolo=True)
    assert salti == [379.0] and suoni_annotati[-1] == "capitolo_successivo" and _ultima(finestra) == "Capitolo 2 di 2: How do we write Code?, 6:19."
    _tasto(finestra, ",", ctrl=True, alt=True)
    assert salti[-1] == 0.0 and suoni_annotati[-1] == "capitolo_precedente" and _ultima(finestra) == "Capitolo 1 di 2, 0:00."


def test_x_su_un_capitolo_suona_il_verso_del_salto(finestra, monkeypatch, suoni_annotati):
    # Gabriele, 15 novembre 2026: X su un capitolo della plancia, con il
    # brano che suona, fa il suono del capitolo precedente quando torna
    # indietro, anche all'inizio di quello in cui si e', e quello del
    # successivo quando va avanti.
    libro = Brano(r"C:\m\libro.m4b")
    stato = {"posizione": 700.0}
    salti = []
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda _self: libro.percorso))
    monkeypatch.setattr(type(finestra.motore), "posizione", property(lambda _self: stato["posizione"]))
    monkeypatch.setattr(finestra, "_vai_a", lambda secondi: salti.append(secondi) or stato.update(posizione=secondi))
    monkeypatch.setattr(finestra.coda, "corrente", libro)

    def capitolo(numero, secondi):
        return {"numero": numero, "totale": 3, "titolo": "", "secondi": secondi, "brano": libro, "playlist": None}

    finestra._suona_il_capitolo(capitolo(3, 1200.0))
    assert salti == [1200.0] and suoni_annotati[-1] == "capitolo_successivo" and _ultima(finestra) == "Capitolo 3 di 3, 20:00."
    finestra._suona_il_capitolo(capitolo(1, 0.0))
    assert salti[-1] == 0.0 and suoni_annotati[-1] == "capitolo_precedente"
    stato["posizione"] = 650.0
    finestra._suona_il_capitolo(capitolo(2, 600.0))
    assert salti[-1] == 600.0 and suoni_annotati[-1] == "capitolo_precedente"


def test_i_capitoli_nella_plancia(finestra, monkeypatch):
    # 1.93.0: un file con i capitoli nella scheda diventa un ramo; X su un
    # capitolo suona il file da li'.
    chiamate = []
    monkeypatch.setattr(finestra.motore, "suona", lambda percorso, sottobrano=None, inizio=None, **_altro: chiamate.append((percorso, inizio)))
    libro = r"C:\m\libro.m4b"
    finestra.schedario.schede[libro] = {"dim": 1, "mod": 0, "durata": 1800.0, "tag": {}, "capitoli": [[0, "Inizio"], [900, "Meta'"]]}
    finestra._aggiungi(None, [libro, r"C:\m\canzone.mp3"])
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo)
    file_libro, file_canzone = list(finestra._figli(nodo))
    assert finestra.albero.ItemHasChildren(file_libro) and not finestra.albero.ItemHasChildren(file_canzone)
    finestra.albero.Expand(file_libro)
    assert _etichette(finestra, file_libro) == ["Capitolo 1 di 2: Inizio, 0:00", "Capitolo 2 di 2: Meta', 15:00"]
    secondo = list(finestra._figli(file_libro))[1]
    finestra._seleziona(secondo)
    _tasto(finestra, "x")
    assert chiamate[-1] == (libro, 900.0)
    assert any(_senza_ora(r) == "Dal capitolo 2 di 2: Meta', 15:00." for r in finestra._righe)


def test_maiuscolo_v_cambia_la_ripetizione_a_giro(finestra, suoni_annotati):
    # 1.94.0: del brano, della lista, spenta; e la scelta si salva.
    _tasto(finestra, "v", maiuscolo=True)
    assert finestra.impostazioni["ripetizione"] == "brano" and _salvate(finestra)["ripetizione"] == "brano"
    assert suoni_annotati[-1] == "ripetizione_brano" and _ultima(finestra) == "Ripetizione del brano: quando finisce, ricomincia."
    _tasto(finestra, "v", maiuscolo=True)
    assert suoni_annotati[-1] == "ripetizione_lista" and _ultima(finestra) == "Ripetizione della lista: dopo l'ultimo brano, si riparte dal primo."
    _tasto(finestra, "v", maiuscolo=True)
    assert finestra.impostazioni["ripetizione"] == "spenta" and _salvate(finestra)["ripetizione"] == "spenta"
    assert suoni_annotati[-1] == "ripetizione_spenta" and _ultima(finestra) == "Ripetizione spenta."
    assert any(riga.startswith("Ripetizione (Maiuscolo+V): spenta") for _chiave, riga in finestra._voci_delle_impostazioni())


def test_ripetizione_del_brano(finestra, monkeypatch, suoni_annotati):
    # 1.94.0: il brano che finisce da solo ricomincia, anche nel loop, senza
    # il suono del ritorno al punto A; B va avanti lo stesso.
    suonati = _finto_motore(finestra, monkeypatch)
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("a.mp3", "b.mp3")])
    pl = finestra.archivio.playlist[0]
    finestra.impostazioni["ripetizione"] = "brano"
    finestra._suona(pl, pl.brani[0])
    finestra._brano_finito()
    finestra._brano_finito()
    assert suonati == [("a.mp3", None)] * 3 and suoni_annotati[-1] == "brano_seguente_da_solo"
    _tasto(finestra, "b")
    assert suonati[-1] == ("b.mp3", None)
    finestra.coda.loop_playlist, finestra.coda.punto_a, finestra.coda.punto_b = pl, pl.brani[0], pl.brani[1]
    finestra._brano_finito()
    assert suonati[-1] == ("b.mp3", None) and suoni_annotati[-1] == "brano_seguente_da_solo"
    # Il brano saltato non si ripete: nel loop si torna al punto A.
    pl.brani[1].saltato = True
    finestra._brano_finito()
    assert suonati[-1] == ("a.mp3", None) and suoni_annotati[-1] == "ritorno_al_punto_a"


def test_ripetizione_della_lista(finestra, monkeypatch, suoni_annotati):
    # 1.94.0: con la playlist chiusa decide la lista, che dopo l'ultimo
    # riparte dal primo.
    suonati = _finto_motore(finestra, monkeypatch)
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("a.mp3", "b.mp3")])
    pl = finestra.archivio.playlist[0]
    finestra.impostazioni["ripetizione"] = "lista"
    finestra._suona(pl, pl.brani[1])
    finestra._brano_finito()
    assert suonati[-1] == ("a.mp3", None) and not any(r.startswith("Fine") for r in finestra._righe)
    finestra._brano_finito()
    assert suonati[-1] == ("b.mp3", None)


def test_ripetizione_della_lista_nella_plancia(finestra, monkeypatch):
    # 1.94.0: se decide la plancia, si riparte dalla prima voce suonabile
    # che vi si vede, anche in un'altra playlist.
    suonati = _finto_motore(finestra, monkeypatch)
    _playlist_di_prova(finestra, ("a.mp3", "b.mp3"), ("c.mp3", "d.mp3"))
    _prima, seconda = finestra.archivio.playlist
    finestra.impostazioni["ripetizione"] = "lista"
    finestra._suona(seconda, seconda.brani[1])
    finestra._brano_finito()
    assert suonati[-1] == ("a.mp3", None)


def test_ripetizione_della_lista_con_il_mazzo_finito(finestra, monkeypatch, suoni_annotati):
    # 1.94.0: con la casuale una volta per brano, il mazzo finito si rimescola;
    # 1.96.11: come nel modello a giro, l'ultimo suonato conta gia' nel giro
    # nuovo, anche se il motore, a brano finito, non lo ha piu'.
    pl, suonati, scelte = _mazzo_di_quattro(finestra, monkeypatch, "una_volta")
    finestra.impostazioni["ripetizione"] = "lista"
    finestra._suona(pl, pl.brani[0])
    for _ in range(3):
        finestra._brano_finito()
    finestra.motore._in_corso = None
    finestra._brano_finito()
    assert scelte[-1] == ["a.mp3", "b.mp3", "c.mp3"] and suonati[-1] == ("a.mp3", None) and len(suonati) == 5
    finestra.motore._in_corso = None
    finestra._brano_finito()
    assert scelte[-1] == ["b.mp3", "c.mp3"]


def test_la_ripetizione_spenta_prima_del_passaggio_annulla_il_giro_nuovo(finestra, monkeypatch, suoni_annotati):
    # 1.96.11: il giro nuovo aperto preparando la dissolvenza si annulla se
    # la ripetizione della lista si spegne prima del passaggio.
    pl, suonati, _scelte = _mazzo_di_quattro(finestra, monkeypatch, "una_volta")
    finestra.impostazioni["ripetizione"] = "lista"
    monkeypatch.setattr(finestra.motore, "prepara", lambda *_a: True)
    monkeypatch.setattr(finestra.motore, "annulla_il_passaggio", lambda: True)
    finestra._suona(pl, pl.brani[0])
    for _ in range(3):
        finestra._brano_finito()
    finestra._prepara_il_seguente()
    assert finestra._preparato[1] is pl.brani[0]
    _tasto(finestra, "v", maiuscolo=True)
    assert finestra.impostazioni["ripetizione"] == "spenta"
    finestra.motore._in_corso = pl.brani[0].percorso
    finestra._passaggio(pl.brani[0].percorso, None)
    assert finestra.coda.corrente is pl.brani[3] and finestra._mazzo_finito
    finestra.motore._in_corso = None
    finestra._brano_finito()
    assert _ultima(finestra) == "Fine: ogni brano del mazzo ha suonato una volta." and len(suonati) == 4


def test_la_casuale_fra_file_che_non_si_suonano_si_ferma(finestra, monkeypatch, suoni_annotati):
    # 1.96.11: con la ripetizione della lista o il modello a giro, quando
    # nessun brano si e' suonato ci si ferma.
    pl, suonati, _scelte = _mazzo_di_quattro(finestra, monkeypatch, "una_volta")
    monkeypatch.setattr(modulo.suoni, "attesa", lambda: 0.0)
    finestra.impostazioni["ripetizione"] = "lista"
    finestra._suona(pl, pl.brani[0])
    for _ in range(4):
        finestra.motore._in_corso = None
        finestra._brano_in_errore(finestra.coda.corrente.percorso)
    assert len(suonati) == 4 and _ultima(finestra) == "Fine: nessun brano si riesce a suonare." and suoni_annotati[-1] == "fine_playlist"


def test_ripetizione_dopo_un_errore(finestra, monkeypatch, suoni_annotati):
    # 1.94.0: il brano che non si suona non si ripete; 1.96.11: quando non se
    # n'e' suonato nessuno ci si ferma, finche' chi ascolta non sceglie.
    suonati = _finto_motore(finestra, monkeypatch)
    monkeypatch.setattr(modulo.suoni, "attesa", lambda: 0.0)
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("a.mp3", "b.mp3")])
    pl = finestra.archivio.playlist[0]

    def errore():
        finestra.motore._in_corso = None
        finestra._brano_in_errore(finestra.coda.corrente.percorso)

    finestra.impostazioni["ripetizione"] = "brano"
    finestra._suona(pl, pl.brani[0])
    errore()
    assert suonati[-1] == ("b.mp3", None)
    finestra.impostazioni["ripetizione"] = "lista"
    errore()
    assert len(suonati) == 2 and _ultima(finestra) == "Fine: nessun brano si riesce a suonare."
    # Un brano scelto da chi ascolta chiude la catena: si riparte di nuovo.
    finestra._suona(pl, pl.brani[1])
    errore()
    assert suonati[-1] == ("a.mp3", None)


def test_maiuscolo_s_imposta_e_toglie_il_timer(finestra, monkeypatch, suoni_annotati):
    # 1.95.0: i minuti, la fine del brano, 0 che lo toglie, e i valori sbagliati.
    adesso = [1000.0]
    finestra._adesso = lambda: adesso[0]
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("45"))
    _tasto(finestra, "s", maiuscolo=True)
    assert suoni_annotati[-1] == "timer_impostato" and _ultima(finestra).startswith("Timer impostato: la riproduzione si ferma fra 45 minuti, alle ")
    assert finestra._sveglia_del_timer.IsRunning() and finestra._timer_scade == 1000.0 + 45 * 60
    adesso[0] += 30 * 60 + 1
    assert finestra._frase_del_timer().startswith("Adesso scade fra 15 minuti, alle ")
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("f"))
    _tasto(finestra, "s", maiuscolo=True)
    assert not finestra._sveglia_del_timer.IsRunning() and finestra._timer_a_fine_brano and finestra._timer_scade is None
    assert _ultima(finestra) == "Timer impostato: la riproduzione si ferma alla fine del brano."
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("0"))
    _tasto(finestra, "s", maiuscolo=True)
    assert suoni_annotati[-1] == "timer_tolto" and _ultima(finestra) == "Timer tolto." and not finestra._timer_a_fine_brano
    _tasto(finestra, "s", maiuscolo=True)
    assert _ultima(finestra) == "Non c'era un timer da togliere."
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("mezz'ora"))
    _tasto(finestra, "s", maiuscolo=True)
    assert suoni_annotati[-1] == "errore" and _ultima(finestra).endswith("Oppure f, per fermarla alla fine del brano. Timer non cambiato.")
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoAnnullato())
    _tasto(finestra, "s", maiuscolo=True)
    assert _ultima(finestra) == "Timer non cambiato. Adesso non c'è un timer."


def _timer_che_sfuma(finestra, monkeypatch):
    """Un brano che suona, l'orologio del timer in mano alla prova e le
    attenuazioni chieste al motore, in una lista."""
    suonati = _finto_motore(finestra, monkeypatch)
    adesso = [1000.0]
    finestra._adesso = lambda: adesso[0]
    attenuazioni = []
    monkeypatch.setattr(type(finestra.motore), "attenuazione",
        property(lambda _self: attenuazioni[-1] if attenuazioni else 1.0, lambda _self, valore: attenuazioni.append(valore)))
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("a.mp3", "b.mp3")])
    pl = finestra.archivio.playlist[0]
    finestra._suona(pl, pl.brani[0])
    return pl, suonati, adesso, attenuazioni


def test_il_timer_scaduto_sfuma_e_ferma(finestra, monkeypatch, suoni_annotati):
    # 1.95.0: venti secondi di sfumatura, con il coseno, poi lo stop e il
    # volume pieno a motore fermo.
    _pl, _suonati, adesso, attenuazioni = _timer_che_sfuma(finestra, monkeypatch)
    finestra._scade_il_timer()
    assert _ultima(finestra) == "Timer scaduto: la musica sfuma." and finestra._orologio_della_sfumatura.IsRunning()
    assert finestra._frase_del_timer() == "Adesso il timer è scaduto, e la musica sta sfumando."
    adesso[0] += modulo.SFUMATURA_DEL_TIMER / 2
    finestra._passo_della_sfumatura()
    assert attenuazioni[-1] == pytest.approx(math.cos(math.pi / 4))
    adesso[0] += modulo.SFUMATURA_DEL_TIMER / 2
    finestra._passo_della_sfumatura()
    assert attenuazioni[-2:] == [pytest.approx(0.0, abs=1e-9), 1.0] and finestra.motore.in_corso is None
    assert suoni_annotati[-1] == "timer_scaduto" and _ultima(finestra) == "Timer scaduto: riproduzione fermata."
    assert not finestra._orologio_della_sfumatura.IsRunning()
    # Senza niente che suona, scade e basta.
    finestra._scade_il_timer()
    assert _ultima(finestra) == "Timer scaduto." and len(attenuazioni) == 3


def test_la_sfumatura_del_timer_la_fermano_x_e_v(finestra, monkeypatch, suoni_annotati):
    # 1.95.0: un brano scelto da chi ascolta torna al volume pieno; V ferma
    # senza la dissolvenza, perche' la musica sta gia' sfumando.
    pl, _suonati, adesso, attenuazioni = _timer_che_sfuma(finestra, monkeypatch)
    finestra._scade_il_timer()
    adesso[0] += 5
    finestra._passo_della_sfumatura()
    # Il volume pieno lo riporta il motore, con il brano nuovo (1.96.11).
    chiamate = []
    monkeypatch.setattr(finestra.motore, "suona", lambda percorso, *_a, **k: chiamate.append((os.path.basename(percorso), k.get("a_volume_pieno"))))
    finestra._suona(pl, pl.brani[1])
    assert chiamate == [("b.mp3", True)] and finestra._inizio_della_sfumatura is None and attenuazioni[-1] < 1.0
    finestra._suona(pl, pl.brani[0])
    assert chiamate[-1] == ("a.mp3", False)
    fermi = []
    monkeypatch.setattr(finestra.motore, "stop", lambda sfumando=False: fermi.append(sfumando))
    finestra._scade_il_timer()
    _tasto(finestra, "v")
    assert fermi == [False] and attenuazioni[-1] == 1.0 and suoni_annotati[-1] == "stop"


def test_il_timer_alla_fine_del_brano(finestra, monkeypatch, suoni_annotati):
    # 1.95.0: niente si prepara per la dissolvenza, e a fine brano ci si ferma.
    _pl, suonati, _adesso, _attenuazioni = _timer_che_sfuma(finestra, monkeypatch)
    finestra._timer_a_fine_brano = True
    assert finestra._seguente_automatico() is None
    finestra._brano_finito()
    assert suonati == [("a.mp3", None)] and suoni_annotati[-1] == "timer_scaduto"
    assert _ultima(finestra) == "Timer scaduto: il brano è finito, e la riproduzione si ferma." and not finestra._timer_a_fine_brano


def test_il_volume_uniforme_si_sceglie_da_una_lista(finestra, monkeypatch, suoni_annotati):
    # 1.96.0: la voce delle impostazioni, che vale subito per il motore.
    assert finestra.motore.replaygain == "spento"
    scelta = _SceltaFinta(2)
    monkeypatch.setattr(modulo, "FinestraScelta", scelta)
    lista = _ListaFinta()
    finestra._cambia_impostazione("replaygain", lista)
    assert scelta.aperture == [("Volume uniforme (ReplayGain)", ["Spento", "Per brano", "Per album"], 0)]
    assert finestra.motore.replaygain == "album" and _salvate(finestra)["replaygain"] == "album"
    assert lista.righe == {"replaygain": "Volume uniforme (ReplayGain): per album"}
    assert _ultima(finestra).startswith("Volume uniforme per album: ")
    monkeypatch.setattr(modulo, "FinestraScelta", _SceltaFinta(None))
    finestra._cambia_impostazione("replaygain", lista)
    assert finestra.motore.replaygain == "album" and _ultima(finestra) == "Volume uniforme (ReplayGain): non cambiato."


def test_la_sfumatura_del_timer_passa_fra_due_brani(finestra, monkeypatch, suoni_annotati):
    # 1.96.11: il motore fermo fra un brano e l'altro non chiude la
    # sfumatura; in fondo, il brano che sta per partire non parte.
    _pl, suonati, adesso, attenuazioni = _timer_che_sfuma(finestra, monkeypatch)
    monkeypatch.setattr(modulo.suoni, "attesa", lambda: 1.0)
    rimandati = []
    monkeypatch.setattr(modulo.wx, "CallLater", lambda millesimi, funzione, *argomenti: rimandati.append((funzione, argomenti)))
    finestra._scade_il_timer()
    finestra.motore._in_corso = None
    finestra._brano_in_errore(finestra.coda.corrente.percorso)
    adesso[0] += 10
    finestra._passo_della_sfumatura()
    assert finestra._inizio_della_sfumatura is not None and attenuazioni[-1] < 1.0
    adesso[0] += 10
    finestra._passo_della_sfumatura()
    assert _ultima(finestra) == "Timer scaduto: riproduzione fermata." and attenuazioni[-1] == 1.0
    # Il seguente dopo l'errore, e una fine di brano gia' in coda, non partono.
    avanzamenti = [a for _f, a in rimandati if a and getattr(a[0], "__name__", "") == "_avanza_dopo_l_errore"]
    assert avanzamenti
    finestra._avanza_dopo_l_errore(avanzamenti[-1][1])
    finestra._brano_finito()
    assert suonati == [("a.mp3", None)]


def test_la_domanda_del_timer_ferma_la_sfumatura_finche_e_aperta(finestra, monkeypatch, suoni_annotati):
    # 1.96.11: mentre la domanda e' aperta il tempo della sfumatura e della
    # sveglia non corre, e Esc dice il timer di dopo.
    _pl, _suonati, adesso, _attenuazioni = _timer_che_sfuma(finestra, monkeypatch)

    class Lenta(_DialogoAnnullato):
        def ShowModal(self):
            adesso[0] += 60
            return wx.ID_CANCEL

    finestra._scade_il_timer()
    adesso[0] += 5
    monkeypatch.setattr(modulo, "DialogoTesto", Lenta())
    _tasto(finestra, "s", maiuscolo=True)
    assert adesso[0] - finestra._inizio_della_sfumatura == 5 and finestra._orologio_della_sfumatura.IsRunning()
    assert _ultima(finestra) == "Timer non cambiato. Adesso il timer è scaduto, e la musica sta sfumando."
    finestra._togli_il_timer()
    # La sveglia dei minuti riparte dalla sua scadenza; passata, scade subito.
    finestra._timer_scade = adesso[0] + 90
    _tasto(finestra, "s", maiuscolo=True)
    assert finestra._sveglia_del_timer.IsRunning() and finestra._timer_scade == adesso[0] + 30
    finestra._sveglia_del_timer.Stop()
    finestra._timer_scade = adesso[0] + 30
    _tasto(finestra, "s", maiuscolo=True)
    assert finestra._inizio_della_sfumatura is not None


def test_la_sfumatura_chiusa_durante_la_domanda_non_riparte(finestra, monkeypatch, suoni_annotati):
    # Rilievo R64: uno stop venuto da fuori, mentre la domanda del timer e'
    # aperta, chiude la sfumatura; dopo la domanda non riparte.
    _pl, _suonati, adesso, _attenuazioni = _timer_che_sfuma(finestra, monkeypatch)

    class ConStop(_DialogoAnnullato):
        def ShowModal(self):
            finestra._ferma(sfumando=False)
            return wx.ID_CANCEL

    finestra._scade_il_timer()
    adesso[0] += 5
    monkeypatch.setattr(modulo, "DialogoTesto", ConStop())
    _tasto(finestra, "s", maiuscolo=True)
    try:
        assert finestra._inizio_della_sfumatura is None and not finestra._orologio_della_sfumatura.IsRunning()
        assert _ultima(finestra) == "Timer non cambiato. Adesso non c'è un timer."
    finally:
        finestra._togli_il_timer()


class _TVITEMW(ctypes.Structure):
    _fields_ = [("mask", ctypes.c_uint), ("hItem", ctypes.c_void_p), ("state", ctypes.c_uint), ("stateMask", ctypes.c_uint),
                ("pszText", ctypes.c_wchar_p), ("cchTextMax", ctypes.c_int), ("iImage", ctypes.c_int), ("iSelectedImage", ctypes.c_int),
                ("cChildren", ctypes.c_int), ("lParam", ctypes.c_void_p)]


@contextlib.contextmanager
def _fuochi_nella_plancia(finestra):
    """I fuochi che la plancia manda, come li riceve NVDA: la lista dei nomi
    delle voci, e pompa, che li fa arrivare."""
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.SendMessageW.restype = ctypes.c_ssize_t
    user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t]
    procedura = ctypes.WINFUNCTYPE(None, wintypes.HANDLE, wintypes.DWORD, wintypes.HWND, wintypes.LONG, wintypes.LONG, wintypes.DWORD, wintypes.DWORD)
    user32.SetWinEventHook.restype = wintypes.HANDLE
    user32.SetWinEventHook.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.HMODULE, procedura, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD]
    user32.UnhookWinEvent.argtypes = [wintypes.HANDLE]
    hwnd = finestra.albero.GetHandle()
    fuochi = []

    def ricevi(_aggancio, evento, finestra_evento, _oggetto, figlio, _filo, _tempo):
        if finestra_evento == hwnd and evento == 0x8005 and figlio > 0:  # EVENT_OBJECT_FOCUS
            voce = user32.SendMessageW(hwnd, 0x1100 + 42, figlio, 0)  # TVM_MAPACCIDTOHTREEITEM
            spazio = ctypes.create_unicode_buffer(200)
            dati = _TVITEMW(mask=1, hItem=voce, pszText=ctypes.cast(spazio, ctypes.c_wchar_p), cchTextMax=200)
            user32.SendMessageW(hwnd, 0x1100 + 62, 0, ctypes.addressof(dati))  # TVM_GETITEMW
            fuochi.append(spazio.value)

    def pompa():
        # Gli eventi agganciati arrivano quando il filo guarda la sua coda:
        # la si guarda con un filtro che non prende niente, cosi' non si
        # smista nessun messaggio delle finestre delle altre prove.
        messaggio = wintypes.MSG()
        fine = time.monotonic() + 0.3
        while time.monotonic() < fine:
            user32.PeekMessageW(ctypes.byref(messaggio), None, 0x7FFF, 0x7FFF, 0)  # PM_NOREMOVE
            time.sleep(0.01)

    richiamo = procedura(ricevi)
    aggancio = user32.SetWinEventHook(0x8005, 0x8005, None, richiamo, os.getpid(), 0, 0)
    try:
        pompa()
        fuochi.clear()
        yield fuochi, pompa
    finally:
        user32.UnhookWinEvent(aggancio)


def test_la_plancia_non_manda_fuochi_sulla_voce_di_prima(finestra):
    # 1.98.0, il problema di Andrea: con wx.TR_MULTIPLE ogni freccia mandava
    # a NVDA un fuoco anche sulla voce di prima, e NVDA a volte leggeva quella.
    # Qui ci si aggancia agli stessi eventi che riceve NVDA.
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3", "d.mp3"))
    finestra.Show()
    finestra.albero.SetFocus()
    finestra._seleziona(_voce_di(finestra, rock, "a.mp3"))
    hwnd = finestra.albero.GetHandle()
    with _fuochi_nella_plancia(finestra) as (fuochi, pompa):
        # La freccia giu' vera, con il bit dei tasti estesi: la muove Windows.
        user32.SendMessageW(hwnd, 0x0100, 0x28, 0x01500001)
        user32.SendMessageW(hwnd, 0x0101, 0x28, 0xC1500001)
        pompa()
        assert fuochi and set(fuochi) == {"b.mp3"}
        fuochi.clear()
        _nell_albero(finestra, wx.WXK_DOWN, maiuscolo=True)
        pompa()
        assert fuochi and set(fuochi) == {"c.mp3"}
        fuochi.clear()
        _nell_albero(finestra, wx.WXK_DOWN, ctrl=True)
        pompa()
        assert fuochi and set(fuochi) == {"d.mp3"}
        fuochi.clear()
        finestra._seleziona(_voce_di(finestra, rock, "a.mp3"))
        pompa()
        assert fuochi and set(fuochi) == {"a.mp3"}


def test_il_rinfresco_dei_preferiti_non_porta_il_fuoco_su_playlist(finestra):
    # Issue 29 (2.0.6): a fine pulizia all'avvio, con il fuoco sulla voce dei
    # Preferiti, il loro rinfresco portava per un attimo la selezione su
    # Playlist, e NVDA diceva Playlist, non selezionato, prima di tornare.
    import pulizia

    _playlist_di_prova(finestra, ("a.mp3", "b.mp3"))
    preferiti = finestra.archivio.preferiti
    preferiti.brani[:] = [Brano(os.path.join(r"C:\m", f"{n}.mp3")) for n in ("x", "y", "z")]
    finestra._popola_playlist()
    finestra.Show()
    finestra.albero.SetFocus()
    finestra._seleziona(finestra.nodo_preferiti)
    with _fuochi_nella_plancia(finestra) as (fuochi, pompa):
        # Come a fine pulizia: un file sparito si toglie dai Preferiti.
        assert finestra._togli_i_brani_spariti({pulizia.norm(os.path.join(r"C:\m", "z.mp3"))}) == 1
        pompa()
        assert fuochi == [] and finestra._voce_corrente() == finestra.nodo_preferiti
        # Con il fuoco su un brano dei Preferiti, il passaggio e' sulla loro
        # voce, che resta, e mai su Playlist.
        finestra.albero.Expand(finestra.nodo_preferiti)
        finestra._seleziona(_voce_di(finestra, finestra.nodo_preferiti, "y.mp3"))
        pompa()
        fuochi.clear()
        assert finestra._togli_i_brani_spariti({pulizia.norm(os.path.join(r"C:\m", "x.mp3"))}) == 1
        pompa()
        assert not any(f.startswith("Playlist") for f in fuochi), fuochi
        assert finestra.albero.GetItemText(finestra._voce_corrente()).startswith("y.mp3")


def _clic(finestra, voce, ctrl=False, maiuscolo=False):
    finestra.albero.EnsureVisible(voce)
    rettangolo = finestra.albero.GetBoundingRect(voce, textOnly=True)
    evento = wx.MouseEvent(wx.wxEVT_LEFT_DOWN)
    evento.SetPosition(wx.Point(rettangolo.x + 2, rettangolo.y + rettangolo.height // 2))
    evento.SetControlDown(ctrl)
    evento.SetShiftDown(maiuscolo)
    finestra._clic_nell_albero(evento)


def test_la_selezione_multipla_e_di_meteora(finestra):
    # 1.98.0: Ctrl+Spazio, Maiuscolo con le frecce, i colori, i clic con Ctrl
    # e Maiuscolo, la freccia che la chiude e la voce tolta dalla plancia.
    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3", "d.mp3"))
    finestra.Show()
    finestra.albero.SetFocus()
    a, b, c, d = (_voce_di(finestra, rock, n) for n in ("a.mp3", "b.mp3", "c.mp3", "d.mp3"))
    finestra._seleziona(a)
    assert finestra._voci_selezionate() == [a] and finestra._selezione is None
    _nell_albero(finestra, wx.WXK_SPACE, ctrl=True)
    assert finestra._voci_selezionate() == [] and _ultima(finestra) == "Non selezionata: a.mp3. Nessuna voce selezionata."
    _nell_albero(finestra, wx.WXK_SPACE, ctrl=True)
    assert finestra._voci_selezionate() == [a]
    _nell_albero(finestra, wx.WXK_DOWN, maiuscolo=True)
    assert finestra._voci_selezionate() == [a, b] and _ultima(finestra) == "Selezionata: b.mp3. 2 voci selezionate."
    assert finestra.albero.GetItemBackgroundColour(a) == finestra._colore_della_selezione()
    assert not finestra.albero.GetItemTextColour(a).IsOk()
    # Il clic con Ctrl aggiunge una voce lontana, nell'ordine della plancia.
    _clic(finestra, d, ctrl=True)
    assert finestra._voci_selezionate() == [a, b, d] and finestra._voce_corrente() == d
    # Il clic con Maiuscolo seleziona dall'ancora, d, fino alla voce cliccata.
    _clic(finestra, b, maiuscolo=True)
    assert finestra._voci_selezionate() == [b, c, d] and finestra._voce_corrente() == b
    assert not finestra.albero.GetItemBackgroundColour(a).IsOk()
    # Una freccia senza modificatori chiude la selezione multipla, e i colori tornano.
    _nell_albero(finestra, wx.WXK_UP)
    assert finestra._selezione is None and not finestra.albero.GetItemBackgroundColour(c).IsOk()
    # Il clic semplice fa lo stesso.
    finestra._aggiungi_alla_selezione(c)
    _clic(finestra, a)
    assert finestra._selezione is None
    # Una voce tolta dalla plancia esce dalla selezione.
    finestra._seleziona(a)
    finestra._aggiungi_alla_selezione(b)
    finestra.albero.Delete(b)
    assert finestra._voci_selezionate() == [a]


# Lo stato della selezione per lo screen reader (issue 21): un client MSAA
# nel processo, con le chiamate di IAccessible per posto nella tabella.
_oleacc = ctypes.WinDLL("oleacc")
_oleacc.AccessibleObjectFromWindow.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
_oleacc.AccessibleObjectFromWindow.restype = ctypes.c_long
_oleaut32 = ctypes.WinDLL("oleaut32")
_oleaut32.SysFreeString.argtypes = [ctypes.c_void_p]
_oleaut32.VariantClear.argtypes = [ctypes.c_void_p]
_SELEZIONATO, _SELEZIONABILE, _A_SELEZIONE_MULTIPLA = 0x2, 0x200000, 0x1000000


def _msaa_testo(oggetto, indice, numero):
    import accessibilita

    uscita = ctypes.c_void_p()
    esito = accessibilita.chiama(oggetto, indice, accessibilita.figlio(numero), ctypes.byref(uscita), tipi=(accessibilita.VARIANT, ctypes.POINTER(ctypes.c_void_p)))
    testo = ctypes.wstring_at(uscita.value) if uscita.value else None
    _oleaut32.SysFreeString(uscita.value)
    return esito, testo


def _msaa_stato(oggetto, numero, indice=14):
    """accState, o accRole con l'indice 13, come (esito, vt, valore)."""
    import accessibilita

    uscita = accessibilita.VARIANT()
    esito = accessibilita.chiama(oggetto, indice, accessibilita.figlio(numero), ctypes.byref(uscita), tipi=(accessibilita.VARIANT, ctypes.POINTER(accessibilita.VARIANT)))
    letto = (esito, uscita.vt, uscita.u.lVal & 0xFFFFFFFF)
    _oleaut32.VariantClear(ctypes.byref(uscita))
    return letto


def _msaa_lettura(oggetto, numero):
    """Tutto cio' che un client legge di una voce, o della plancia con 0."""
    import accessibilita

    misure = [ctypes.c_long() for _ in range(4)]
    posto = accessibilita.chiama(oggetto, 22, *(ctypes.byref(m) for m in misure), accessibilita.figlio(numero), tipi=(ctypes.POINTER(ctypes.c_long),) * 4 + (accessibilita.VARIANT,))
    return {"nome": _msaa_testo(oggetto, 10, numero), "valore": _msaa_testo(oggetto, 11, numero), "descrizione": _msaa_testo(oggetto, 12, numero),
        "ruolo": _msaa_stato(oggetto, numero, 13), "stato": _msaa_stato(oggetto, numero), "aiuto": _msaa_testo(oggetto, 15, numero),
        "scorciatoia": _msaa_testo(oggetto, 17, numero), "azione": _msaa_testo(oggetto, 20, numero), "posto": (posto, [m.value for m in misure])}


def _msaa_della_plancia(finestra):
    """L'oggetto che NVDA riceve dalla plancia, chiesto con WM_GETOBJECT come
    fa lui, e quello standard di Windows: tutti e due da rilasciare."""
    import accessibilita

    oggetto = ctypes.c_void_p()
    hwnd = finestra.albero.GetHandle()
    assert _oleacc.AccessibleObjectFromWindow(hwnd, 0xFFFFFFFC, ctypes.addressof(accessibilita.IID_IACCESSIBLE), ctypes.byref(oggetto)) == 0
    return oggetto.value, accessibilita.oggetto_standard(hwnd)


def _wm_getobject(finestra):
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32")
    user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.SendMessageW.restype = ctypes.c_ssize_t
    return user32.SendMessageW(finestra.albero.GetHandle(), 0x003D, 0, 0xFFFFFFFC)


def _numeri_delle_voci(finestra):
    import accessibilita

    return [(voce, accessibilita.numero_della_voce(finestra.albero.GetHandle(), int(voce.GetID()))) for voce in finestra._tutte_le_voci()]


def _confronta_con_windows(finestra, oggetto, standard):
    """Ogni voce si legge come dall'oggetto standard, tranne selezionata,
    che segue la selezione di MeTeOra, e selezionabile, sempre acceso."""
    for voce, numero in _numeri_delle_voci(finestra):
        nostra, di_windows = _msaa_lettura(oggetto, numero), _msaa_lettura(standard, numero)
        stato, stato_di_windows = nostra.pop("stato"), di_windows.pop("stato")
        assert nostra == di_windows, finestra.albero.GetItemText(voce)
        assert stato[:2] == stato_di_windows[:2] == (0, 3)
        assert (stato[2] ^ stato_di_windows[2]) & ~_SELEZIONATO == 0 and stato[2] & _SELEZIONABILE
        assert bool(stato[2] & _SELEZIONATO) == finestra._e_selezionata(voce), finestra.albero.GetItemText(voce)


def test_la_plancia_da_a_nvda_lo_stato_della_selezione(finestra):
    # Issue 21: con la voce delle impostazioni accesa, di partenza, la
    # plancia risponde a WM_GETOBJECT con il suo oggetto, che legge tutto
    # come Windows tranne lo stato della selezione di MeTeOra.
    import accessibilita

    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3", "d.mp3"))
    finestra.Show()
    finestra.albero.SetFocus()
    a, b, c, d = (_voce_di(finestra, rock, n) for n in ("a.mp3", "b.mp3", "c.mp3", "d.mp3"))
    finestra._seleziona(a)
    assert finestra.impostazioni["stato_della_selezione"] is True and _wm_getobject(finestra) != 0
    oggetto, standard = _msaa_della_plancia(finestra)
    try:
        # Senza la selezione multipla e' tutto come per Windows.
        _confronta_con_windows(finestra, oggetto, standard)
        # La plancia stessa si dichiara a selezione multipla, e nient'altro cambia.
        nostra, di_windows = _msaa_lettura(oggetto, 0), _msaa_lettura(standard, 0)
        assert nostra.pop("stato")[2] == di_windows.pop("stato")[2] | _A_SELEZIONE_MULTIPLA and nostra == di_windows
        # Ctrl+Spazio toglie a: per Windows resta selezionata.
        _nell_albero(finestra, wx.WXK_SPACE, ctrl=True)
        _, numero_di_a = next(x for x in _numeri_delle_voci(finestra) if x[0] == a)
        assert not _msaa_stato(oggetto, numero_di_a)[2] & _SELEZIONATO and _msaa_stato(standard, numero_di_a)[2] & _SELEZIONATO
        _confronta_con_windows(finestra, oggetto, standard)
        # Maiuscolo con giu', poi Ctrl con giu' due volte: d col fuoco, fuori dalla selezione.
        _nell_albero(finestra, wx.WXK_DOWN, maiuscolo=True)
        _nell_albero(finestra, wx.WXK_DOWN, ctrl=True)
        _nell_albero(finestra, wx.WXK_DOWN, ctrl=True)
        assert finestra._voci_selezionate() == [a, b] and finestra._voce_corrente() == d
        _confronta_con_windows(finestra, oggetto, standard)
        _, numero_di_d = next(x for x in _numeri_delle_voci(finestra) if x[0] == d)
        assert not _msaa_stato(oggetto, numero_di_d)[2] & _SELEZIONATO
        # Una freccia chiude la selezione: di nuovo come per Windows.
        _nell_albero(finestra, wx.WXK_UP)
        finestra._sposta_il_cursore(c)
        _confronta_con_windows(finestra, oggetto, standard)
    finally:
        accessibilita.rilascia(oggetto)
        accessibilita.rilascia(standard)


def test_lo_stato_della_selezione_spento_e_quello_di_windows(finestra, tmp_path):
    # Issue 21: spenta la voce, l'oggetto attaccato risponde come Windows
    # anche con la selezione multipla; da spenta all'avvio non si attacca, e
    # riaccesa si attacca subito.
    import json

    import accessibilita
    from finestra import Finestra

    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"))
    a, b, c = (_voce_di(finestra, rock, n) for n in ("a.mp3", "b.mp3", "c.mp3"))
    finestra._seleziona(a)
    finestra._aggiungi_alla_selezione(c)
    finestra._sposta_il_cursore(b)
    frase = finestra._applica_l_impostazione("stato_della_selezione", False)
    assert frase == "Stato della selezione per lo screen reader spento: la plancia risponde a NVDA come un albero di Windows."
    assert finestra._riga_dell_impostazione("stato_della_selezione") == "Stato della selezione per lo screen reader: no"
    oggetto, standard = _msaa_della_plancia(finestra)
    try:
        for _voce, numero in [(None, 0), *_numeri_delle_voci(finestra)]:
            assert _msaa_lettura(oggetto, numero) == _msaa_lettura(standard, numero)
    finally:
        accessibilita.rilascia(oggetto)
        accessibilita.rilascia(standard)
    cartella = tmp_path / "spento"
    cartella.mkdir()
    (cartella / modulo.FILE_IMPOSTAZIONI).write_text(json.dumps({"stato_della_selezione": False}), encoding="utf-8")
    f = Finestra(ao="null", cartella_dati=str(cartella))
    try:
        assert f._accessibile is None and f.albero.GetAccessible() is None and _wm_getobject(f) == 0
        frase = f._applica_l_impostazione("stato_della_selezione", True)
        assert frase.startswith("Stato della selezione per lo screen reader acceso: nella plancia NVDA dice non selezionato")
        assert f.albero.GetAccessible() is f._accessibile is not None and _wm_getobject(f) != 0
        f.Close(force=True)
    finally:
        f.Destroy()


def test_lo_stato_della_selezione_converte_ogni_stato(finestra, monkeypatch):
    # Issue 21: gli stati di wx hanno altri valori, e wx li riconverte uno
    # per uno. Ogni stato che si puo' dare torna uguale; uno che wx
    # perderebbe lascia lo stato intero a Windows.
    import accessibilita

    finestra.Show()
    oggetto, standard = _msaa_della_plancia(finestra)
    finto = {}
    monkeypatch.setattr(accessibilita, "stato_di", lambda _oggetto, _numero: finto["stato"])
    try:
        di_windows = _msaa_stato(standard, 0)[2]
        persi = []
        for nome, bit in accessibilita.STATI.items():
            finto["stato"] = bit
            atteso = bit | _A_SELEZIONE_MULTIPLA if bit in accessibilita.DA_MSAA_A_WX else di_windows
            letto = _msaa_stato(oggetto, 0)
            if letto != (0, 3, atteso):
                persi.append((nome, hex(letto[2]), hex(atteso)))
        assert persi == []
        assert {nome for nome, bit in accessibilita.STATI.items() if bit not in accessibilita.DA_MSAA_A_WX} == {
            "SIZEABLE", "MOVEABLE", "LINKED", "TRAVERSED", "PROTECTED", "HASPOPUP"}
    finally:
        accessibilita.rilascia(oggetto)
        accessibilita.rilascia(standard)


def test_un_errore_nello_stato_della_selezione_lascia_rispondere_windows(finestra, monkeypatch):
    # Issue 21: un'eccezione dentro GetState non arriva a NVDA, che sente lo
    # stato di Windows; la pila va nel registro degli errori una volta sola.
    import accessibilita
    import registro

    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3"))
    finestra._seleziona(_voce_di(finestra, rock, "a.mp3"))
    finestra._aggiungi_alla_selezione(_voce_di(finestra, rock, "b.mp3"))
    scritti = []
    monkeypatch.setattr(registro, "problema", lambda *argomenti: scritti.append(argomenti[1]))
    oggetto, standard = _msaa_della_plancia(finestra)

    def rotto(_oggetto, _numero):
        raise RuntimeError("stato rotto")

    monkeypatch.setattr(accessibilita, "stato_di", rotto)
    try:
        for _voce, numero in [(None, 0), *_numeri_delle_voci(finestra)]:
            assert _msaa_stato(oggetto, numero) == _msaa_stato(standard, numero)
        assert len(scritti) == 1 and str(scritti[0]) == "stato rotto"
    finally:
        accessibilita.rilascia(oggetto)
        accessibilita.rilascia(standard)


def test_la_freccia_che_muove_windows_non_fa_dire_non_selezionato(finestra):
    # Issue 21: freccia sinistra, e la ricerca per iniziale a tasti rapidi
    # spenti, chiudono la selezione multipla con un CallAfter, dopo che
    # Windows ha gia' mosso il fuoco. Se NVDA chiede prima, la voce d'arrivo
    # e' gia' selezionata.
    import accessibilita

    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"))
    finestra.Show()
    finestra.albero.SetFocus()
    a, b, c = (_voce_di(finestra, rock, n) for n in ("a.mp3", "b.mp3", "c.mp3"))
    finestra._seleziona(c)
    finestra._aggiungi_alla_selezione(a)
    oggetto, standard = _msaa_della_plancia(finestra)
    try:
        numero_di = {int(v.GetID()): n for v, n in _numeri_delle_voci(finestra)}
        _nell_albero(finestra, wx.WXK_LEFT)
        # Qui Windows sale al ramo della playlist, fuori dalla selezione.
        finestra._sposta_il_cursore(rock)
        assert finestra._selezione is not None
        assert _msaa_stato(oggetto, numero_di[int(rock.GetID())])[2] & _SELEZIONATO
        assert not _msaa_stato(oggetto, numero_di[int(c.GetID())])[2] & _SELEZIONATO
        wx.Yield()
        assert finestra._selezione is None and finestra._fuoco_prima_della_freccia is None
        _confronta_con_windows(finestra, oggetto, standard)
        # Senza una freccia in corso la voce fuori dalla selezione non lo e'.
        finestra._seleziona(c)
        finestra._aggiungi_alla_selezione(a)
        finestra._sposta_il_cursore(b)
        assert not _msaa_stato(oggetto, numero_di[int(b.GetID())])[2] & _SELEZIONATO
        # La ricerca per iniziale, a tasti rapidi spenti: qui Windows va da c
        # a b, fuori dalla selezione, e per NVDA vale cio' che dice Windows.
        finestra._sposta_il_cursore(c)
        finestra._tasti_rapidi = False
        evento = wx.KeyEvent(wx.wxEVT_CHAR)
        evento.SetUnicodeKey(ord("b"))
        finestra._carattere_nell_albero(evento)
        assert evento.GetSkipped()
        finestra._sposta_il_cursore(b)
        assert finestra._selezione is not None and finestra._fuoco_prima_della_freccia == int(c.GetID())
        assert _msaa_stato(oggetto, numero_di[int(b.GetID())])[2] & _SELEZIONATO
        assert not _msaa_stato(oggetto, numero_di[int(c.GetID())])[2] & _SELEZIONATO
        wx.Yield()
        assert finestra._selezione is None and finestra._fuoco_prima_della_freccia is None
        _confronta_con_windows(finestra, oggetto, standard)
    finally:
        accessibilita.rilascia(oggetto)
        accessibilita.rilascia(standard)


@contextlib.contextmanager
def _cambi_di_stato(finestra):
    """Gli EVENT_OBJECT_STATECHANGE della plancia, raccolti nel processo con
    SetWinEventHook: la lista dei cambi, come (oggetto, figlio), che parte
    vuota, e la funzione che fa arrivare quelli gia' mandati."""
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    procedura = ctypes.WINFUNCTYPE(None, wintypes.HANDLE, wintypes.DWORD, wintypes.HWND, wintypes.LONG, wintypes.LONG, wintypes.DWORD, wintypes.DWORD)
    user32.SetWinEventHook.restype = wintypes.HANDLE
    user32.SetWinEventHook.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.HMODULE, procedura, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD]
    user32.UnhookWinEvent.argtypes = [wintypes.HANDLE]
    hwnd = finestra.albero.GetHandle()
    cambi = []

    def ricevi(_aggancio, evento, finestra_evento, oggetto, figlio, _filo, _tempo):
        if finestra_evento == hwnd and evento == 0x800A:  # EVENT_OBJECT_STATECHANGE
            cambi.append((oggetto, figlio))

    def pompa():
        messaggio = wintypes.MSG()
        fine = time.monotonic() + 0.3
        while time.monotonic() < fine:
            user32.PeekMessageW(ctypes.byref(messaggio), None, 0x7FFF, 0x7FFF, 0)  # PM_NOREMOVE
            time.sleep(0.01)

    richiamo = procedura(ricevi)
    aggancio = user32.SetWinEventHook(0x800A, 0x800A, None, richiamo, os.getpid(), 0, 0)
    try:
        pompa()
        cambi.clear()
        yield cambi, pompa
    finally:
        user32.UnhookWinEvent(aggancio)


def test_ctrl_spazio_annuncia_a_nvda_lo_stato_della_voce(finestra):
    # Issue 21: lo stato che cambia senza che il fuoco si muova, con
    # Ctrl+Spazio e con il clic con Ctrl sulla voce col fuoco, si annuncia
    # con un EVENT_OBJECT_STATECHANGE; le frecce non ne mandano, e con la
    # voce spenta nemmeno Ctrl+Spazio.
    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3", "d.mp3"))
    finestra.Show()
    finestra.albero.SetFocus()
    a, d = (_voce_di(finestra, rock, n) for n in ("a.mp3", "d.mp3"))
    finestra._seleziona(a)
    numero_di = {int(v.GetID()): n for v, n in _numeri_delle_voci(finestra)}
    with _cambi_di_stato(finestra) as (cambi, pompa):
        _nell_albero(finestra, wx.WXK_SPACE, ctrl=True)
        pompa()
        assert cambi == [(-4, numero_di[int(a.GetID())])]
        _nell_albero(finestra, wx.WXK_SPACE, ctrl=True)
        pompa()
        assert cambi == [(-4, numero_di[int(a.GetID())])] * 2
        cambi.clear()
        _nell_albero(finestra, wx.WXK_DOWN, maiuscolo=True)
        _nell_albero(finestra, wx.WXK_DOWN, ctrl=True)
        _clic(finestra, d, ctrl=True)
        pompa()
        assert cambi == []
        _clic(finestra, d, ctrl=True)
        pompa()
        assert cambi == [(-4, numero_di[int(d.GetID())])]
        cambi.clear()
        finestra._applica_l_impostazione("stato_della_selezione", False)
        _nell_albero(finestra, wx.WXK_SPACE, ctrl=True)
        pompa()
        assert cambi == []


def test_la_selezione_chiusa_a_fuoco_fermo_si_annuncia(finestra, suoni_annotati):
    # Issue 21, dalla revisione: la selezione multipla che si chiude mentre
    # la voce col fuoco ne e' fuori fa diventare la voce selezionata. Se il
    # fuoco resta li', con freccia giu' sull'ultima voce, con F9 sul ramo
    # chiuso che ha il fuoco o con il clic sulla voce col fuoco, Windows non
    # manda niente, e MeTeOra annuncia il cambio dopo il tasto. Niente se la
    # freccia muove il fuoco, anche sinistra prima della chiusura, o se la
    # voce col fuoco era nella selezione.
    import accessibilita

    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"))
    finestra.Show()
    finestra.albero.SetFocus()
    a, b, c = (_voce_di(finestra, rock, n) for n in ("a.mp3", "b.mp3", "c.mp3"))
    ultima = finestra._ultima_visibile()
    penultima = finestra._prima(ultima)
    finestra._seleziona(a)
    numero_di = {int(v.GetID()): n for v, n in _numeri_delle_voci(finestra)}
    oggetto, standard = _msaa_della_plancia(finestra)
    try:
        with _cambi_di_stato(finestra) as (cambi, pompa):
            # Ctrl+Fine porta il fuoco sull'ultima voce, fuori dalla
            # selezione; freccia giu', che Windows non muove, la chiude.
            _nell_albero(finestra, wx.WXK_END, ctrl=True)
            assert finestra._voce_corrente() == ultima and finestra._voci_selezionate() == [a]
            assert not _msaa_stato(oggetto, numero_di[int(ultima.GetID())])[2] & _SELEZIONATO
            _nell_albero(finestra, wx.WXK_DOWN)
            pompa()
            assert cambi == []
            wx.Yield()
            pompa()
            assert finestra._selezione is None and cambi == [(-4, numero_di[int(ultima.GetID())])]
            assert _msaa_stato(oggetto, numero_di[int(ultima.GetID())])[2] & _SELEZIONATO
            # La voce col fuoco nella selezione: niente.
            cambi.clear()
            _nell_albero(finestra, wx.WXK_UP, maiuscolo=True)
            _nell_albero(finestra, wx.WXK_DOWN, maiuscolo=True)
            assert finestra._selezione is not None and finestra._voci_selezionate() == [ultima]
            _nell_albero(finestra, wx.WXK_END)
            wx.Yield()
            pompa()
            assert finestra._selezione is None and cambi == []
            # La freccia che muove il fuoco: basta il fuoco.
            _nell_albero(finestra, wx.WXK_UP, ctrl=True)
            assert finestra._voce_corrente() == penultima
            _nell_albero(finestra, wx.WXK_UP)
            finestra._sposta_il_cursore(finestra._prima(penultima))
            wx.Yield()
            pompa()
            assert finestra._selezione is None and cambi == []
            # F9 sul ramo chiuso che ha il fuoco, fuori dalla selezione.
            finestra._seleziona(a)
            finestra._aggiungi_alla_selezione(b)
            finestra._sposta_il_cursore(rock)
            finestra.albero.Collapse(rock)
            wx.Yield()
            pompa()
            cambi.clear()
            finestra._chiudi_tutto()
            wx.Yield()
            pompa()
            assert finestra._selezione is None and cambi == [(-4, numero_di[int(rock.GetID())])]
            # Il clic semplice sulla voce col fuoco, fuori dalla selezione. La
            # playlist riaperta ha voci nuove.
            finestra.albero.Expand(rock)
            a, b, c = (_voce_di(finestra, rock, n) for n in ("a.mp3", "b.mp3", "c.mp3"))
            numero_di = {int(v.GetID()): n for v, n in _numeri_delle_voci(finestra)}
            finestra._seleziona(a)
            finestra._aggiungi_alla_selezione(b)
            finestra._sposta_il_cursore(c)
            wx.Yield()
            pompa()
            cambi.clear()
            _clic(finestra, c)
            wx.Yield()
            pompa()
            assert finestra._selezione is None and cambi == [(-4, numero_di[int(c.GetID())])]
            # Freccia sinistra, che Windows muove prima che la selezione si
            # chiuda: NVDA ha gia' sentito la voce d'arrivo selezionata.
            cambi.clear()
            finestra._aggiungi_alla_selezione(a)
            _nell_albero(finestra, wx.WXK_LEFT)
            finestra._sposta_il_cursore(rock)
            wx.Yield()
            pompa()
            assert finestra._selezione is None and finestra._voce_corrente() == rock and cambi == []
    finally:
        accessibilita.rilascia(oggetto)
        accessibilita.rilascia(standard)


def test_il_clic_destro_porta_il_fuoco_sulla_voce(finestra, monkeypatch):
    # 1.98.0, dalla revisione: con TR_MULTIPLE lo faceva wx. Su una voce non
    # selezionata il menu e' il suo, e lei la sola selezionata; su una voce
    # della selezione il menu e' quello della selezione.
    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3", "d.mp3"))
    a, b, c, d = (_voce_di(finestra, rock, n) for n in ("a.mp3", "b.mp3", "c.mp3", "d.mp3"))
    aperti = []
    monkeypatch.setattr(finestra, "_menu", lambda voce: aperti.append((voce, finestra._voci_selezionate())))
    finestra._seleziona(a)
    finestra._menu_da_evento(wx.TreeEvent(wx.wxEVT_TREE_ITEM_MENU, finestra.albero, c))
    assert aperti[-1] == (c, [c]) and finestra._voce_corrente() == c
    finestra._seleziona(a)
    finestra._aggiungi_alla_selezione(b)
    finestra._menu_da_evento(wx.TreeEvent(wx.wxEVT_TREE_ITEM_MENU, finestra.albero, b))
    assert aperti[-1] == (b, [a, b]) and finestra._voce_corrente() == b
    finestra._menu_da_evento(wx.TreeEvent(wx.wxEVT_TREE_ITEM_MENU, finestra.albero, d))
    assert aperti[-1] == (d, [d]) and finestra._selezione is None


def test_la_selezione_resta_in_ordine_e_al_rinfresco(finestra, tmp_path):
    # 1.98.0, dalla revisione: l'ordine e' quello della plancia anche dopo un
    # inserimento; il rinfresco del ramo Playlist rimette la selezione intera,
    # anche le voci di fuori, e la voce col fuoco solo se c'era.
    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"))
    a, b, c = (_voce_di(finestra, rock, n) for n in ("a.mp3", "b.mp3", "c.mp3"))
    finestra._seleziona(c)
    finestra._aggiungi_alla_selezione(a)
    nuova = finestra.albero.InsertItem(rock, 0, "z.mp3")
    finestra._aggiungi_alla_selezione(nuova)
    assert [finestra.albero.GetItemText(v) for v in finestra._voci_selezionate()] == ["z.mp3", "a.mp3", "c.mp3"]
    finestra.albero.Delete(nuova)
    # Una voce di Questo PC nella selezione, e il fuoco su b, fuori dalla selezione.
    (tmp_path / "f.mp3").write_bytes(b"")
    finestra.albero.Expand(finestra.nodo_pc)
    cartella = finestra.albero.AppendItem(finestra.nodo_pc, "cartella", data={"tipo": "cartella", "percorso": str(tmp_path), "caricato": False})
    finestra.albero.SetItemHasChildren(cartella, True)
    finestra.albero.Expand(cartella)
    f = next(finestra._figli(cartella))
    finestra._aggiungi_alla_selezione(f)
    finestra._sposta_il_cursore(b)
    prima = sorted(finestra.albero.GetItemText(v) for v in finestra._voci_selezionate())
    finestra._popola_playlist()
    dopo = sorted(finestra.albero.GetItemText(v) for v in finestra._voci_selezionate())
    assert dopo == prima == ["a.mp3", "c.mp3", "f.mp3"]
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "b.mp3"


def test_una_selezione_grande_non_ferma_la_finestra(finestra):
    # 1.98.0, dalla revisione: Maiuscolo con Fine su migliaia di brani
    # costa una passata, non una per voce.
    nomi = [f"brano {i:04}.mp3" for i in range(3000)]
    rock, = _playlist_di_prova(finestra, nomi)
    finestra._seleziona(_voce_di(finestra, rock, nomi[0]))
    inizio = time.perf_counter()
    for _ in range(3):
        finestra._muovi_il_fuoco(wx.WXK_END, allarga=True)
        selezionate = finestra._voci_selezionate()
    assert len(selezionate) > 3000 and time.perf_counter() - inizio < 5


def test_t_su_un_capitolo_non_fa_perdere_il_posto(finestra):
    # 1.98.1, dalla revisione della 1.98.0: rinfrescando i marker il fuoco su
    # un capitolo si ritrova, come quello su un marker.
    libro = r"C:\m\libro.m4b"
    finestra.schedario.schede[libro] = {"dim": 1, "mod": 0, "durata": 1800.0, "tag": {}, "capitoli": [[0, "Inizio"], [900, "Meta'"]]}
    finestra._aggiungi(None, [libro])
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo)
    voce_libro = next(finestra._figli(nodo))
    finestra.albero.Expand(voce_libro)
    secondo = list(finestra._figli(voce_libro))[1]
    numero = finestra._dati(secondo)["numero"]
    finestra._seleziona(secondo)
    finestra._rinfresca_i_marker(finestra._chiave_della_voce(finestra._dati(voce_libro)))
    dati = finestra._dati(finestra._voce_corrente())
    assert dati.get("tipo") == "capitolo" and dati.get("numero") == numero


# Le statistiche (1.103.0).


class _FinestraStatisticheFinta:
    """Al posto della finestra delle statistiche: annota testo e azioni."""

    aperte = None

    def __init__(self, genitore, testo, azioni):
        type(self).aperte.append((genitore, testo, azioni))

    def __enter__(self):
        return self

    def __exit__(self, *_a):
        return False

    def ShowModal(self):
        return wx.ID_CANCEL


def test_la_voce_statistiche_apre_la_pagina_e_maiuscolo_con_f7_anche(finestra, monkeypatch, suoni_annotati, tmp_path):
    aperte = []
    monkeypatch.setattr(_FinestraStatisticheFinta, "aperte", aperte)
    monkeypatch.setattr(modulo, "FinestraStatistiche", _FinestraStatisticheFinta)
    monkeypatch.setattr(finestra, "_in_disparte", lambda lavoro, al_termine: al_termine(lavoro()))
    voce = _voce(finestra, finestra.albero.GetRootItem(), lambda d: d.get("comando") == "statistiche")
    assert finestra.albero.GetItemText(voce) == "Statistiche"
    finestra._seleziona(voce)
    finestra._invio(wx.TreeEvent(wx.wxEVT_TREE_ITEM_ACTIVATED, finestra.albero, voce))
    assert suoni_annotati[-1] == "statistiche"
    genitore, testo, azioni = aperte[0]
    assert genitore is finestra
    righe = testo.split("\n")
    # Raccolte da un giorno della settimana, come da lunedì 19 ottobre (1.104.0).
    assert righe[0].startswith(f"Statistiche di MeTeOra {modulo.version.VERSION}, raccolte da ")
    assert "Sezione 1 di 24, in breve." in righe and "Sezione 24 di 24, tutti gli eventi." in righe
    assert "Avvii di MeTeOra: 1." in righe
    assert "Playlist: nessuna, oltre ai Preferiti." in righe and "Preferiti: 0 brani." in righe and "Schedario: ancora vuoto." in righe
    # Maiuscolo con F7, da tutta la finestra; il tasto si conta.
    _tasto(finestra, codice=wx.WXK_F7, maiuscolo=True)
    assert len(aperte) == 2
    dati = finestra._statistiche.dati
    assert dati["tasti"]["Maiuscolo con F7"] == 1 and dati["eventi"]["statistiche"] == 2
    # Azzera, dopo la conferma: il testo nuovo dice l'azzeramento, e il file c'e'.
    monkeypatch.setattr(finestra, "_conferma", lambda *_a, **_k: True)
    nuovo = azioni["azzera"](finestra)
    assert "Azzerate 1 volta" in nuovo and suoni_annotati[-1] == "statistiche_azzerate"
    assert (tmp_path / "MeTeOra - Statistiche.json").is_file()
    monkeypatch.setattr(finestra, "_conferma", lambda *_a, **_k: False)
    assert azioni["azzera"](finestra) is None
    assert _ultima(finestra) == "Le statistiche restano come sono."


def test_le_statistiche_contano_brani_tasti_e_uscita(finestra, monkeypatch, tmp_path):
    import json

    _finto_motore(finestra, monkeypatch)
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n in ("a.mp3", "b.mp3", "c.mp3")])
    pl = finestra.archivio.playlist[0]
    finestra._suona(pl, pl.brani[0])
    finestra._brano_finito()
    finestra._comando_successivo()
    dati = finestra._statistiche.dati
    assert dati["modi"] == {"play": 1, "brano_seguente_da_solo": 1, "successivo": 1}
    assert dati["conti"]["finiti"] == 1 and dati["conti"]["lasciati"] == 1 and dati["formati"][".mp3"]["avvii"] == 3
    assert dati["conti"]["brani_aggiunti"] == 3 and dati["conti"]["aggiunte"] == 1
    assert dati["eventi"]["play"] == 1 and dati["eventi"]["brano_seguente_da_solo"] == 1 and dati["eventi"]["successivo"] == 1
    assert set(dati["sorgenti"]) <= {f"playlist {pl.nome}"}
    # V ferma il brano: e' lasciato. I tasti si contano per nome.
    _tasto(finestra, "v")
    _tasto(finestra, "a", ctrl=True)
    assert dati["conti"]["lasciati"] == 2 and dati["tasti"]["V"] == 1 and dati["tasti"]["Ctrl con A"] == 1
    # Un tasto senza comando.
    _tasto(finestra, "z", maiuscolo=True)
    assert dati["senza_comando"] == {"Maiuscolo con Z": 1}
    finestra.apri_dall_esterno([], "trascinamento")
    assert dati["conti"]["aperti_col_trascinamento"] == 1
    # All'uscita il file si scrive, con la sessione chiusa.
    finestra.Close(force=True)
    salvate = json.loads((tmp_path / "MeTeOra - Statistiche.json").read_text(encoding="utf-8"))
    assert salvate["sessione_aperta"] is False and salvate["conti"]["chiusure_regolari"] == 1 and salvate["conti"]["avvii"] == 1


def test_l_istruzione_delle_sezioni_non_conta_le_righe():
    # Senza azzeramenti le sezioni stanno alla terza riga, dopo alla quarta (1.104.0).
    assert modulo.ISTRUZIONI_DELLE_STATISTICHE[5].endswith("le sezioni le elenca la riga che comincia con Le sezioni.")


def test_ogni_minuto_si_svuota_il_file_del_crash(finestra, monkeypatch):
    svuotati = []
    monkeypatch.setattr(modulo.registro, "sopravvissuto", lambda: svuotati.append(True) or 0)
    finestra._giri_delle_statistiche = modulo.GIRI_IN_UN_MINUTO - 2
    finestra._giro_delle_statistiche(None)
    assert svuotati == []
    finestra._giro_delle_statistiche(None)
    assert svuotati == [True]


def test_le_statistiche_si_scrivono_solo_se_cambiate_al_piu_ogni_mezz_ora(finestra, monkeypatch):
    # 1.113.5, chiesto da Gabriele per il disco: con MeTeOra fermo il file non
    # si scrive; cambiate, si scrive al piu' ogni MINUTI_FRA_I_SALVATAGGI_DELLE_STATISTICHE.
    scritture = []
    monkeypatch.setattr(modulo.registro, "sopravvissuto", lambda: 0)
    monkeypatch.setattr(finestra._statistiche, "salva_in_disparte", lambda al_guasto=None: scritture.append(True))

    def minuti(quanti):
        for _ in range(quanti):
            finestra._giri_delle_statistiche = modulo.GIRI_IN_UN_MINUTO - 1
            finestra._giro_delle_statistiche(None)

    mezz_ora = modulo.MINUTI_FRA_I_SALVATAGGI_DELLE_STATISTICHE
    finestra._statistiche.modificate = False
    finestra._minuti_dal_salvataggio_delle_statistiche = 0
    # Fermo per piu' di mezz'ora: il tempo passa, ma niente di vero cambia.
    minuti(mezz_ora + 10)
    assert scritture == [] and not finestra._statistiche.modificate
    # Un conto cambia: dopo piu' di mezz'ora senza scrivere, si scrive al
    # giro del minuto dopo, e i minuti ripartono.
    finestra._statistiche.conta("aperti_col_trascinamento")
    minuti(1)
    assert scritture == [True] and finestra._minuti_dal_salvataggio_delle_statistiche == 0
    # Ancora cambiate: non prima di un'altra mezz'ora.
    minuti(mezz_ora - 1)
    assert scritture == [True]
    minuti(1)
    assert scritture == [True, True]


# La pulizia all'avvio e le statistiche salvate subito (1.104.0).


class _PuliziaFinta:
    """Al posto della pulizia vera: annota cosa guarderebbe; la fine la
    chiama la prova, come farebbe il filo."""

    fatte = None

    def __init__(self, percorsi, finita, cedi=None, dischi=None, dischi_ignoti=False, da_togliere=()):
        self.percorsi, self.finita, self.cedi, self.dischi, self.fermata = set(percorsi), finita, cedi, dischi, False
        self.dischi_ignoti, self.da_togliere = dischi_ignoti, list(da_togliere)
        type(self).fatte.append(self)

    def avvia(self):
        return self

    def ferma(self):
        self.fermata = True


@pytest.fixture
def pulizia_finta(monkeypatch):
    fatte = []
    monkeypatch.setattr(_PuliziaFinta, "fatte", fatte)
    monkeypatch.setattr(modulo.pulizia, "Pulizia", _PuliziaFinta)
    monkeypatch.setattr(modulo.suoni, "attesa", lambda: 0.0)
    return fatte


def _esito_della_pulizia(mancanti=(), saltate=None, nomi_veri=None, contese=None, dischi=None, non_riconosciute=None):
    return {"mancanti": {modulo.pulizia.norm(p) for p in mancanti}, "saltate": saltate or {}, "contese": contese or {},
        "non_riconosciute": non_riconosciute or {}, "dischi": dischi or {}, "nomi_veri": nomi_veri or {}, "controllati": 0}


def _fine_della_pulizia(lavoro, esito):
    """La fine come arriva dal filo: con wx.CallAfter, nel filo della finestra."""
    lavoro.finita(esito)
    wx.Yield()


def test_un_errore_alla_fine_della_pulizia_non_la_lascia_in_corso(finestra, pulizia_finta, tmp_path, monkeypatch):
    # Rilievo R104: un'eccezione nel filo della pulizia, dentro finita,
    # lasciava la finestra convinta che la pulizia fosse in corso.
    brano = tmp_path / "resta.wav"
    _wav_di_prova(brano, 1)
    finestra._aggiungi(None, [str(brano)])
    finestra._comincia_la_pulizia()
    lavoro = pulizia_finta[0]

    def rotta(*_argomenti):
        raise ValueError("strano")

    monkeypatch.setattr(modulo.marcatori, "indice_delle_copie", rotta)
    _fine_della_pulizia(lavoro, _esito_della_pulizia())
    assert finestra._pulizia is None and _ultima(finestra) == "La pulizia all'avvio non è riuscita: ValueError: strano."


def test_dopo_l_avvio_le_statistiche_sono_subito_sul_disco(finestra, pulizia_finta, tmp_path):
    import json

    percorso = tmp_path / "MeTeOra - Statistiche.json"
    assert not percorso.exists()
    finestra.dopo_l_avvio()
    finestra._statistiche._scrittura.join(5)
    salvate = json.loads(percorso.read_text(encoding="utf-8"))
    assert salvate["sessione_aperta"] is True and salvate["conti"]["avvii"] == 1
    # Senza niente da guardare, come al primo avvio, la pulizia non parte.
    assert pulizia_finta == []


def test_la_pulizia_all_avvio_toglie_i_file_spariti(finestra, pulizia_finta, suoni_annotati, tmp_path, monkeypatch):
    # Lo schedario non legge in sottofondo i file finti: li terrebbe aperti
    # mentre la prova cancella via.wav, e Windows lo troverebbe in uso. Le
    # schede che servono le legge la prova, con leggi_subito.
    monkeypatch.setattr(finestra.schedario, "chiedi", lambda _percorsi: None)
    cartella = tmp_path / "Musica"
    cartella.mkdir()
    resta = _wav_di_prova(cartella / "resta.wav", 1)
    via = _wav_di_prova(cartella / "via.wav", 1)
    finestra._aggiungi(None, [resta, via, via])
    pl = finestra.archivio.playlist[0]
    finestra.archivio.preferiti.brani.append(Brano(via))
    for p in (resta, via):
        finestra.schedario.leggi_subito(p)
    k = finestra._chiave_dei_marker(via, leggi=True)
    finestra.marcatori.aggiungi(k, 0.5, via, finestra._durata_dei_marker(via)[0])
    finestra.posizioni.ricorda(via, 600.0, 3600.0)
    finestra._statistiche.brano_avviato(via)
    finestra._statistiche.brano_fermato()
    os.remove(via)
    finestra.dopo_l_avvio()
    lavoro = pulizia_finta[0]
    assert {resta, via} <= lavoro.percorsi and lavoro.cedi is finestra._cedi
    assert suoni_annotati[-1] == "pulizia_avviata" and _ultima(finestra) == "Pulizia all'avvio: controllo 2 voci."
    # Una seconda richiesta, mentre la prima lavora, non ne avvia un'altra.
    finestra._comincia_la_pulizia()
    assert len(pulizia_finta) == 1
    _fine_della_pulizia(lavoro, _esito_della_pulizia([via]))
    assert [b.percorso for b in pl.brani] == [resta] and finestra.archivio.preferiti.brani == []
    assert finestra.schedario.scheda(via) is None and finestra.schedario.scheda(resta) is not None
    assert via not in finestra.marcatori.percorsi_noti() and finestra.posizioni.percorsi() == []
    assert via not in finestra._statistiche.percorsi_dei_brani()
    with open(finestra.archivio.percorso, encoding="utf-8") as f:
        assert "via.wav" not in f.read()
    conti = finestra._statistiche.dati["conti"]
    assert (conti["pulizie"], conti["pulizia_schede"], conti["pulizia_brani"], conti["pulizia_marker"], conti["pulizia_punti"], conti["pulizia_storico"]) == (1, 1, 3, 1, 1, 1)
    assert suoni_annotati[-1] == "pulizia_finita"
    assert _ultima(finestra) == ("Pulizia finita, 1 file sparito. Tolti dallo schedario 1; da playlist e Preferiti 3 brani; dai marker 1 voce con 1 marker; "
        "punti da riprendere 1; dallo storico delle statistiche 1 brano.")
    assert finestra._pulizia is None


def test_la_pulizia_lascia_le_unita_che_non_rispondono_e_il_brano_che_suona(finestra, pulizia_finta, monkeypatch, tmp_path):
    suona = str(tmp_path / "suona.mp3")
    finestra.archivio.preferiti.brani.append(Brano(suona))
    monkeypatch.setattr(finestra.motore._attivo, "percorso", suona)
    finestra.dopo_l_avvio()
    _fine_della_pulizia(pulizia_finta[0], _esito_della_pulizia([suona], saltate={"G:": 3}))
    assert [b.percorso for b in finestra.archivio.preferiti.brani] == [suona]
    assert _ultima(finestra) == "Pulizia finita: c'è ancora tutto. Non risponde G:, e 3 voci restano per il prossimo avvio."
    assert finestra._statistiche.dati["conti"]["pulizia_radici_saltate"] == 1


def test_la_pulizia_toglie_i_doppioni_dello_schedario_con_le_maiuscole_sbagliate(finestra, pulizia_finta, tmp_path):
    giusto = _wav_di_prova(tmp_path / "Canzone.wav", 1)
    sbagliato = str(tmp_path / "canzone.wav")
    finestra.schedario.leggi_subito(giusto)
    with finestra.schedario._lucchetto:
        finestra.schedario.schede[sbagliato] = dict(finestra.schedario.schede[giusto])
    finestra.dopo_l_avvio()
    _fine_della_pulizia(pulizia_finta[0], _esito_della_pulizia(nomi_veri={modulo.pulizia.norm(sbagliato): giusto}))
    assert finestra.schedario.scheda(sbagliato) is None and finestra.schedario.scheda(giusto) is not None
    assert _ultima(finestra) == "Pulizia finita: c'è ancora tutto. Tolta dallo schedario 1 scheda doppia, scritta con le maiuscole diverse dal disco."
    conti = finestra._statistiche.dati["conti"]
    assert conti["pulizia_doppioni"] == 1 and "pulizia_schede" not in conti


def test_la_pulizia_lascia_il_doppione_che_una_playlist_usa(finestra, pulizia_finta, tmp_path):
    # Tolta la scheda, il brano scritto cosi' resterebbe senza durata, e la
    # scheda si rileggerebbe e tornerebbe a ogni avvio.
    giusto = _wav_di_prova(tmp_path / "Canzone.wav", 1)
    sbagliato = str(tmp_path / "canzone.wav")
    finestra.schedario.leggi_subito(giusto)
    with finestra.schedario._lucchetto:
        finestra.schedario.schede[sbagliato] = dict(finestra.schedario.schede[giusto])
    finestra.archivio.preferiti.brani.append(Brano(sbagliato))
    finestra.dopo_l_avvio()
    _fine_della_pulizia(pulizia_finta[0], _esito_della_pulizia(nomi_veri={modulo.pulizia.norm(sbagliato): giusto}))
    assert finestra.schedario.scheda(sbagliato) is not None and _ultima(finestra) == "Pulizia finita: c'è ancora tutto."


def test_la_pulizia_porta_i_marker_sulla_copia_spostata(finestra, pulizia_finta, tmp_path):
    # Una cartella spostata con Esplora risorse: la voce dei marker conosce
    # solo il posto vecchio, ma lo schedario conosce la copia nel posto nuovo.
    (tmp_path / "Vecchia").mkdir()
    (tmp_path / "Nuova").mkdir()
    prima = _wav_di_prova(tmp_path / "Vecchia" / "brano.wav", 1)
    dopo = _wav_di_prova(tmp_path / "Nuova" / "brano.wav", 1)
    k = finestra._chiave_dei_marker(prima, leggi=True)
    finestra.marcatori.aggiungi(k, 0.5, prima, finestra._durata_dei_marker(prima)[0])
    finestra.schedario.leggi_subito(dopo)
    os.remove(prima)
    finestra.dopo_l_avvio()
    _fine_della_pulizia(pulizia_finta[0], _esito_della_pulizia([prima]))
    assert finestra.marcatori.percorsi_noti() == {dopo} and [m["tempo"] for m in finestra.marcatori.elenco(k)] == [0.5]
    assert _ultima(finestra) == "Pulizia finita, 1 file sparito. Tolti dallo schedario 1."


def test_la_pulizia_non_toglie_cio_che_torna_in_uso_mentre_guarda(finestra, pulizia_finta, tmp_path):
    vecchio, via, tornato = str(tmp_path / "Brano (1).mp3"), str(tmp_path / "Brano.mp3"), str(tmp_path / "tornato.mp3")
    finestra.archivio.preferiti.brani.append(Brano(via))
    finestra.archivio.preferiti.brani.append(Brano(vecchio))
    finestra.dopo_l_avvio()
    # Mentre la pulizia guarda: Brano (1).mp3 si rinomina nel nome di quello
    # sparito, e un file sparito torna e si rimette nei Preferiti.
    finestra._segui_la_rinomina(vecchio, via, {})
    finestra.archivio.preferiti.brani.append(Brano(tornato))
    _fine_della_pulizia(pulizia_finta[0], _esito_della_pulizia([via, tornato]))
    assert sorted(os.path.basename(b.percorso) for b in finestra.archivio.preferiti.brani) == ["Brano.mp3", "Brano.mp3", "tornato.mp3"]
    assert _ultima(finestra) == "Pulizia finita: c'è ancora tutto."


def test_la_pulizia_aspetta_la_fine_dei_dialoghi_e_si_ferma_all_uscita(finestra, pulizia_finta, monkeypatch, suoni_annotati, tmp_path):
    via = str(tmp_path / "via.mp3")
    finestra.archivio.preferiti.brani.append(Brano(via))
    finestra.dopo_l_avvio()
    lavoro = pulizia_finta[0]
    rimandate = []
    monkeypatch.setattr(modulo, "_finestra_abilitata", lambda _h: 0)
    monkeypatch.setattr(modulo.wx, "CallLater", lambda ms, f, *a: rimandate.append((ms, f, a)))
    _fine_della_pulizia(lavoro, _esito_della_pulizia([via]))
    assert len(finestra.archivio.preferiti.brani) == 1 and rimandate and rimandate[0][0] == 500
    monkeypatch.setattr(modulo, "_finestra_abilitata", lambda _h: 1)
    _ms, funzione, argomenti = rimandate[0]
    funzione(*argomenti)
    assert finestra.archivio.preferiti.brani == []
    # Un guasto del lavoro lo dice la console.
    finestra.archivio.preferiti.brani.append(Brano(via))
    finestra.dopo_l_avvio()
    _fine_della_pulizia(pulizia_finta[-1], {"errore": "disco in fiamme"})
    assert _ultima(finestra) == "La pulizia all'avvio non è riuscita: disco in fiamme" and suoni_annotati[-1] == "errore"
    conti = finestra._statistiche.dati["conti"]
    assert conti["pulizie"] == 1 and conti["pulizie_non_riuscite"] == 1
    # All'uscita una pulizia a meta' si ferma, e quel che porterebbe non arriva.
    assert len(finestra.archivio.preferiti.brani) == 1
    finestra.dopo_l_avvio()
    ultima = pulizia_finta[-1]
    finestra.Close(force=True)
    assert ultima.fermata
    # Senza wx.Yield: la finestra chiusa si distrugge al primo giro del ciclo.
    finestra._pulizia_finita(_esito_della_pulizia([via]))
    assert len(finestra.archivio.preferiti.brani) == 1


def test_la_pulizia_ricorda_i_dischi_e_salta_le_lettere_contese(finestra, pulizia_finta, tmp_path):
    import json

    lontano, via = "G:\\Musica\\lontano.mp3", str(tmp_path / "via.mp3")
    finestra.archivio.preferiti.brani.extend([Brano(lontano), Brano(via)])
    finestra.dopo_l_avvio()
    # La prima volta la pulizia non conosce nessun disco, e il file dei
    # dischi, che non c'e', non e' un errore.
    assert pulizia_finta[0].dischi == {} and not pulizia_finta[0].dischi_ignoti
    ricordi = {"F:": {"disco": "1A2B-3C4D"}, "G:": {"disco": "5E6F-7A8B", "altri": ["9F00-0001"]}, "H:": {"altri": ["0000-0005"]}}
    _fine_della_pulizia(pulizia_finta[0], _esito_della_pulizia([via], contese={"G:": 3}, non_riconosciute={"H:": 2}, dischi=ricordi))
    assert [b.percorso for b in finestra.archivio.preferiti.brani] == [lontano]
    # Riconosci questo disco si suggerisce solo per la lettera usata da
    # dischi diversi: H:, vista con un disco solo, si dice soltanto saltata.
    assert _ultima(finestra) == ("Pulizia finita, 1 file sparito. Tolti da playlist e Preferiti 1 brano. "
        "Saltata G:, usata da dischi diversi: le sue 3 voci restano. Saltata H:, non riconosco il disco che risponde: le sue 2 voci restano. "
        "Per riconoscere il disco di adesso, Riconosci questo disco nel menu di G: in Questo PC.")
    conti = finestra._statistiche.dati["conti"]
    assert conti["pulizia_dischi_diversi"] == 1 and conti["pulizia_dischi_non_riconosciuti"] == 1
    percorso = tmp_path / "MeTeOra - Dischi.json"
    assert json.loads(percorso.read_text(encoding="utf-8")) == {modulo.pulizia.nome_del_computer(): {"lettere": ricordi}} and not finestra.dischi.modificati
    # La pulizia dopo li conosce, in una copia tutta sua.
    finestra.dopo_l_avvio()
    assert pulizia_finta[1].dischi == ricordi
    pulizia_finta[1].dischi["G:"]["altri"].append("0000-0001")
    assert finestra.dischi.conosciuti() == ricordi


def test_la_riga_delle_lettere_contese():
    frase = modulo.Finestra._frase_della_pulizia
    assert frase(0, 0, 0, 0, 0, 0, 0, 0, {}, {"F:": 1}) == "Pulizia finita: c'è ancora tutto. Saltata F:, usata da dischi diversi: la sua voce resta."
    assert frase(0, 0, 0, 0, 0, 0, 0, 0, {"H:": 2}, {"G:": 3, "F:": 1}) == ("Pulizia finita: c'è ancora tutto. Non risponde H:, e 2 voci restano "
        "per il prossimo avvio. Saltate F:, G:, usate da dischi diversi: le loro 4 voci restano.")
    # Le lettere a cui risponde un disco che non riconosce, da sole o con le contese.
    assert frase(0, 0, 0, 0, 0, 0, 0, 0, {}, {}, {"G:": 1}) == ("Pulizia finita: c'è ancora tutto. "
        "Saltata G:, non riconosco il disco che risponde: la sua voce resta.")
    assert frase(1, 0, 0, 1, 0, 0, 0, 0, {}, {"F:": 2}, {"E:": 5, "C:": 7}) == ("Pulizia finita, 1 file sparito. Tolti da playlist e Preferiti "
        "1 brano. Saltata F:, usata da dischi diversi: le sue 2 voci restano. Saltate C:, E:, non riconosco i dischi che rispondono: "
        "le loro 12 voci restano.")
    # In fondo, dove si sbloccano le lettere da riconoscere: una, o piu'.
    assert frase(0, 0, 0, 0, 0, 0, 0, 0, {}, {"F:": 30}, {}, ["F:"]) == ("Pulizia finita: c'è ancora tutto. Saltata F:, usata da dischi diversi: "
        "le sue 30 voci restano. Per riconoscere il disco di adesso, Riconosci questo disco nel menu di F: in Questo PC.")
    assert frase(0, 0, 0, 0, 0, 0, 0, 0, {}, {"G:": 1, "F:": 2}, {"H:": 1}, ["H:", "G:", "F:"]).endswith(
        "Saltata H:, non riconosco il disco che risponde: la sua voce resta. "
        "Per riconoscere i dischi di adesso, Riconosci questo disco nel menu di F:, di G: e di H: in Questo PC.")


def test_il_file_dei_dischi_che_non_si_legge(app, tmp_path, pulizia_finta, suoni_annotati):
    # Le lettere contese non si rileggono da nessuna parte: il file resta
    # com'e', la console lo dice con il suono dell'errore, e la pulizia salta
    # ogni lettera senza imparare niente.
    from finestra import Finestra

    percorso = tmp_path / modulo.FILE_DISCHI
    percorso.write_text('{"F:": {"disco": "1A2B-3C4D",}}', encoding="utf-8")
    f = Finestra(ao="null", cartella_dati=str(tmp_path))
    try:
        righe = [_senza_ora(r) for r in f._righe]
        assert any(r.startswith("Il file dei dischi della pulizia non si legge, e resta com'è: ") and r.endswith(
            "Finché non si legge, la pulizia all'avvio salta tutte le unità con la lettera.") for r in righe), righe
        wx.Yield()
        assert "errore" in suoni_annotati
        f.archivio.preferiti.brani.append(Brano("F:\\Musica\\a.mp3"))
        f.dopo_l_avvio()
        assert pulizia_finta[0].dischi_ignoti and pulizia_finta[0].dischi == {}
        _fine_della_pulizia(pulizia_finta[0], _esito_della_pulizia(non_riconosciute={"F:": 1}, dischi={"F:": {"disco": "5E6F-7A8B"}}))
        assert _ultima(f) == "Pulizia finita: c'è ancora tutto. Saltata F:, non riconosco il disco che risponde: la sua voce resta."
        assert not f.dischi.modificati
        # Riconosci questo disco non c'e', e chiamato lo stesso dice perche'.
        assert "Riconosci questo disco" not in [e for e, _a in f._voci_del_menu({"tipo": "unita", "percorso": "F:\\", "etichetta": "F:\\"})]
        f._riconosci_il_disco("F:\\")
        assert _ultima(f).startswith("Il file dei dischi della pulizia non si legge: ") and _ultima(f).endswith(
            ". Finché non si legge, F: non si può riconoscere.")
        f.Close(force=True)
    finally:
        f.Destroy()
    assert percorso.read_text(encoding="utf-8") == '{"F:": {"disco": "1A2B-3C4D",}}'


def test_i_dischi_non_salvati_si_salvano_all_uscita(finestra, pulizia_finta, monkeypatch, tmp_path):
    import json

    def disco_pieno():
        raise OSError(28, "Spazio su disco insufficiente")

    finestra.archivio.preferiti.brani.append(Brano(str(tmp_path / "a.mp3")))
    finestra.dopo_l_avvio()
    salva = finestra.dischi.salva
    monkeypatch.setattr(finestra.dischi, "salva", disco_pieno)
    _fine_della_pulizia(pulizia_finta[0], _esito_della_pulizia(dischi={"F:": {"disco": "1A2B-3C4D"}}))
    assert finestra.dischi.modificati and finestra._statistiche.dati["conti"]["salvataggi_non_riusciti"] == 1
    monkeypatch.setattr(finestra.dischi, "salva", salva)
    finestra.Close(force=True)
    assert json.loads((tmp_path / "MeTeOra - Dischi.json").read_text(encoding="utf-8")) == {modulo.pulizia.nome_del_computer(): {"lettere": {"F:": {"disco": "1A2B-3C4D"}}}}


def test_i_dischi_hanno_le_copie(tmp_path):
    # Le copie dell'avvio si fanno con l'elenco di finestra, in meteora.py e
    # nel banco. Dalla 3.31.121 pulisci_i_dati non c'e' piu' (rilievo R125).
    import copie

    assert modulo.FILE_DISCHI in modulo.FILE_CON_LE_COPIE
    (tmp_path / modulo.FILE_DISCHI).write_text("{}", encoding="utf-8")
    assert copie.ruota(str(tmp_path), modulo.FILE_CON_LE_COPIE) == []
    assert (tmp_path / copie.CARTELLA / f"{modulo.FILE_DISCHI}.1").is_file()


# Riconosci questo disco e la Sentinella (1.112.0).


PRIMO, SECONDO = "1A2B-3C4D", "5E6F-7A8B"
UNITA_F = {"tipo": "unita", "percorso": "F:\\", "etichetta": "F:\\Chiavetta", "caricato": False}


def _voci(f, dati):
    return [etichetta for etichetta, _azione in f._voci_del_menu(dati)]


def _nel_file_dei_dischi(cartella):
    """Le lettere di questo computer nel file dei dischi, e i nomi dei
    computer che ci sono: qui il MachineGuid non si legge, e non c'e'."""
    import json

    tutti = json.loads((cartella / modulo.FILE_DISCHI).read_text(encoding="utf-8"))
    assert list(tutti) == [modulo.pulizia.nome_del_computer()] and list(tutti[modulo.pulizia.nome_del_computer()]) == ["lettere"], tutti
    return tutti[modulo.pulizia.nome_del_computer()]["lettere"]


@pytest.fixture
def risposte(monkeypatch, finestra):
    """Chi risponde a ogni lettera per Riconosci questo disco, e il conto
    delle sue voci, senza chiedere niente ai dischi veri: la domanda torna
    subito, come se il filo a parte avesse gia' finito, e la risposta arriva
    con wx.CallAfter come quella vera; "" per una lettera che non risponde.
    Il conto e' (voci, mancanti), (0, 0) se la prova non lo dice. Le domande
    con Si' e No della finestra le annota domande, e le risponde si, una
    dopo l'altra: Si' quando sono finite."""
    stato = types.SimpleNamespace(chi={}, conti={}, chieste=[], domande=[], si=[])

    def chiedi(lettera, percorsi, fatto, fermo=None, cedi=None):
        stato.chieste.append((lettera, set(percorsi)))
        fatto(stato.chi.get(lettera, ""), stato.conti.get(lettera, (0, 0)))

    def conferma(domanda, titolo, genitore=None):
        stato.domande.append((domanda, titolo))
        return stato.si.pop(0) if stato.si else True

    monkeypatch.setattr(modulo.pulizia, "chiedi_il_conto", chiedi)
    monkeypatch.setattr(finestra, "_conferma", conferma)
    return stato


def test_riconosci_questo_disco_solo_sulle_lettere_contese(finestra):
    # La voce compare solo dove serve, sulle lettere che la pulizia salta.
    normali = ["Riproduci", "Crea playlist da qui", "Aggiungi alla playlist", "Aggiorna", "Leggi i dettagli"]
    assert _voci(finestra, UNITA_F) == normali
    finestra.dischi.aggiorna({"F:": {"disco": PRIMO}, "G:": {"visti": [PRIMO]}})
    assert _voci(finestra, UNITA_F) == normali and _voci(finestra, {**UNITA_F, "percorso": "G:\\"}) == normali
    finestra.dischi.aggiorna({"F:": {"disco": PRIMO, "altri": [SECONDO]}})
    assert _voci(finestra, UNITA_F) == [*normali[:4], "Riconosci questo disco", "Leggi i dettagli"]
    # Anche con un disco solo visto, che non e' mai stato il suo; mai su una cartella.
    finestra.dischi.aggiorna({"H:": {"altri": [PRIMO]}})
    assert "Riconosci questo disco" in _voci(finestra, {**UNITA_F, "percorso": "H:\\"})
    assert "Riconosci questo disco" not in _voci(finestra, {"tipo": "cartella", "percorso": "F:\\Musica", "caricato": False})


def test_riconosci_questo_disco(finestra, risposte, suoni_annotati, tmp_path, monkeypatch):
    finestra.dischi.aggiorna({"F:": {"disco": PRIMO, "altri": [SECONDO]}})
    risposte.chi["F:"], risposte.conti["F:"] = SECONDO, (120, 30)
    # Il conto si fa sui percorsi che la pulizia guarderebbe: schedario,
    # playlist e Preferiti, marker, punti da riprendere e storico.
    monkeypatch.setattr(finestra.schedario, "istantanea", lambda: {"F:\\Musica\\schedario.mp3": {}})
    finestra.archivio.preferiti.brani.append(Brano("F:\\Musica\\preferito.mp3"))
    finestra.posizioni.ricorda("G:\\Libri\\lungo.mp3", 600.0, 3600.0)
    # Dal menu dell'unita', come lo sceglie chi ascolta. Prima la domanda,
    # con il conto delle voci che la prossima pulizia togliera'; No, o Esc,
    # annulla.
    risposte.si.append(False)
    dict(finestra._voci_del_menu(UNITA_F))["Riconosci questo disco"]()
    wx.Yield()
    assert risposte.chieste == [("F:", {"F:\\Musica\\schedario.mp3", "F:\\Musica\\preferito.mp3", "G:\\Libri\\lungo.mp3"})]
    assert risposte.domande == [("F: diventa del disco che risponde adesso; delle 120 voci di F:, 30 sono di file che qui non ci sono e la prossima "
        "pulizia le toglierà. Riconosco?", "Riconosci questo disco")]
    assert _ultima(finestra) == "Il disco di F: resta da riconoscere: la pulizia all'avvio continua a saltarla."
    assert suoni_annotati[-1] == "annullamento" and finestra.dischi.contesa("F:") and not (tmp_path / modulo.FILE_DISCHI).exists()
    # Con Si'.
    finestra._riconosci_il_disco("F:\\")
    wx.Yield()
    assert len(risposte.domande) == 2
    assert _ultima(finestra) == ("Disco di F: riconosciuto: è quello che risponde adesso. Dal prossimo avvio la pulizia controlla F:, "
        "e toglie le voci dei file che su questo disco non ci sono.")
    assert suoni_annotati[-1] == "disco_riconosciuto"
    # Non e' piu' contesa, la voce sparisce, e il file e' gia' salvato.
    assert not finestra.dischi.contesa("F:") and "Riconosci questo disco" not in _voci(finestra, UNITA_F)
    assert _nel_file_dei_dischi(tmp_path) == {"F:": {"disco": SECONDO}} and not finestra.dischi.modificati
    # Le statistiche lo contano dal suo evento, per la salute.
    assert finestra._statistiche.dati["eventi"]["disco_riconosciuto"] == 1
    # Di nuovo con lo stesso disco: lo dice senza domanda, e niente cambia.
    finestra._riconosci_il_disco("F:\\")
    wx.Yield()
    assert len(risposte.domande) == 2
    assert _ultima(finestra) == "Il disco di F: è già quello riconosciuto: la pulizia all'avvio la controlla."
    assert suoni_annotati[-1] == "non_disponibile"


def test_la_domanda_di_riconosci_questo_disco():
    domanda = modulo.Finestra._domanda_del_riconoscimento
    inizio = "F: diventa del disco che risponde adesso; "
    assert domanda("F:", (120, 30)) == (inizio + "delle 120 voci di F:, 30 sono di file che qui non ci sono e la prossima pulizia le toglierà. "
        "Riconosco?")
    assert domanda("F:", (120, 1)) == inizio + "delle 120 voci di F:, 1 è di un file che qui non c'è e la prossima pulizia la toglierà. Riconosco?"
    assert domanda("F:", (12, 12)) == inizio + "le 12 voci di F: sono tutte di file che qui non ci sono, e la prossima pulizia le toglierà. Riconosco?"
    assert domanda("F:", (12, 0)) == inizio + "le 12 voci di F: sono tutte di file che ci sono, e la prossima pulizia non toglierà niente. Riconosco?"
    assert domanda("F:", (1, 1)) == inizio + "l'unica voce di F: è di un file che qui non c'è, e la prossima pulizia la toglierà. Riconosco?"
    assert domanda("F:", (1, 0)) == inizio + "l'unica voce di F: è di un file che c'è, e la prossima pulizia non toglierà niente. Riconosco?"
    assert domanda("F:", (0, 0)) == inizio + "di F: non conosco nessuna voce, e la prossima pulizia non avrà niente da togliere. Riconosco?"
    # Il conto che non si e' potuto fare: senza numeri.
    assert domanda("F:", None) == (inizio + "le sue voci non si sono potute contare, e la prossima pulizia toglierà quelle dei file che qui non ci sono. "
        "Riconosco?")


def test_riconosci_questo_disco_aspetta_il_conto_e_i_dialoghi(finestra, risposte, suoni_annotati, monkeypatch):
    # Mentre il conto lavora la lettera non se ne chiede un altro; la
    # domanda aspetta che si chiuda un dialogo aperto, come la fine della
    # pulizia, e a finestra chiusa non arriva piu'.
    finestra.dischi.aggiorna({"F:": {"disco": PRIMO, "altri": [SECONDO]}})
    fatti = []
    monkeypatch.setattr(modulo.pulizia, "chiedi_il_conto", lambda lettera, percorsi, fatto, fermo=None, cedi=None: fatti.append((fatto, fermo)))
    finestra._riconosci_il_disco("F:\\")
    finestra._riconosci_il_disco("F:\\")
    assert len(fatti) == 1 and _ultima(finestra) == "Sto ancora contando le voci di F:, e la domanda arriva appena ho finito."
    assert suoni_annotati[-1] == "non_disponibile"
    rimandate = []
    monkeypatch.setattr(modulo, "_finestra_abilitata", lambda _h: 0)
    monkeypatch.setattr(modulo.wx, "CallLater", lambda ms, f, *a: rimandate.append((ms, f, a)))
    fatto, fermo = fatti[0]
    fatto(SECONDO, (3, 1))
    wx.Yield()
    assert risposte.domande == [] and rimandate and rimandate[0][0] == 500 and finestra.dischi.contesa("F:")
    monkeypatch.setattr(modulo, "_finestra_abilitata", lambda _h: 1)
    _ms, funzione, argomenti = rimandate[0]
    funzione(*argomenti)
    assert len(risposte.domande) == 1 and not finestra.dischi.contesa("F:")
    # Finito il conto, se ne puo' chiedere un altro; all'uscita si ferma.
    finestra.dischi.aggiorna({"F:": {"disco": SECONDO, "altri": [PRIMO]}})
    finestra._riconosci_il_disco("F:\\")
    assert len(fatti) == 2 and not fermo()
    fatto, fermo = fatti[1]
    finestra.Close(force=True)
    assert fermo()
    # Senza wx.Yield: la finestra chiusa si distrugge al primo giro del ciclo.
    finestra._disco_da_riconoscere("F:", PRIMO, (3, 1))
    assert len(risposte.domande) == 1


def test_riconosci_questo_disco_con_la_lettera_che_non_risponde(finestra, risposte, suoni_annotati, monkeypatch):
    def disco_pieno():
        raise OSError(28, "Spazio su disco insufficiente")

    finestra.dischi.aggiorna({"G:": {"altri": [PRIMO]}})
    finestra._riconosci_il_disco("G:\\")
    wx.Yield()
    # Niente domanda: non c'e' un disco da riconoscere.
    assert _ultima(finestra) == "G: non risponde, o non dice quale disco c'è: il disco resta da riconoscere." and suoni_annotati[-1] == "errore"
    assert finestra.dischi.contesa("G:") and risposte.domande == []
    # Il file che non si salva ci riprova all'uscita.
    salva = finestra.dischi.salva
    monkeypatch.setattr(finestra.dischi, "salva", disco_pieno)
    risposte.chi["G:"] = SECONDO
    finestra._riconosci_il_disco("G:\\")
    wx.Yield()
    assert suoni_annotati[-1] == "disco_riconosciuto" and finestra.dischi.modificati
    assert finestra._statistiche.dati["conti"]["salvataggi_non_riusciti"] == 1
    monkeypatch.setattr(finestra.dischi, "salva", salva)
    finestra.Close(force=True)
    assert not finestra.dischi.modificati
    # Una risposta che arriva a finestra chiusa non conta. Senza wx.Yield:
    # la finestra chiusa si distrugge al primo giro del ciclo.
    finestra._disco_da_riconoscere("H:", PRIMO, (0, 0))
    assert "H:" not in finestra.dischi.conosciuti()


def test_riconosci_mentre_la_pulizia_lavora(finestra, pulizia_finta, risposte):
    # La pulizia ha la copia di prima, con F: contesa: quando finisce non la
    # rende di nuovo contesa, e la riga non dice piu' di riconoscerla.
    finestra.dischi.aggiorna({"F:": {"disco": PRIMO, "altri": [SECONDO]}})
    finestra.archivio.preferiti.brani.append(Brano("F:\\Musica\\a.mp3"))
    finestra.dopo_l_avvio()
    assert pulizia_finta[0].dischi == {"F:": {"disco": PRIMO, "altri": [SECONDO]}}
    risposte.chi["F:"] = SECONDO
    finestra._riconosci_il_disco("F:\\")
    wx.Yield()
    _fine_della_pulizia(pulizia_finta[0], _esito_della_pulizia(contese={"F:": 1}, dischi={"F:": {"disco": PRIMO, "altri": [SECONDO, "9F00-0001"]}}))
    assert finestra.dischi.conosciuti() == {"F:": {"disco": SECONDO}} and len(risposte.domande) == 1
    assert _ultima(finestra) == "Pulizia finita: c'è ancora tutto. Saltata F:, usata da dischi diversi: la sua voce resta."


def test_riconosci_dopo_la_sentinella_mentre_la_pulizia_lavora(finestra, pulizia_finta, risposte, tmp_path):
    # F: e' della prima chiavetta, e la pulizia la legge cosi': i file della
    # seconda le mancano. Intanto la seconda prende F:, la Sentinella la
    # rende contesa, e chi ascolta segue la riga e la riconosce. Alla fine
    # della pulizia F: non e' piu' contesa, ma i file della seconda restano
    # dappertutto: li guarda il prossimo avvio, sul disco riconosciuto. Le
    # voci delle altre lettere si tolgono come sempre.
    prima, seconda, via = "F:\\Prima\\a.mp3", "F:\\Seconda\\b.mp3", str(tmp_path / "via.mp3")
    finestra.archivio.preferiti.brani.extend(Brano(p) for p in (prima, seconda, via))
    finestra.dischi.aggiorna({"F:": {"disco": PRIMO}})
    finestra.dopo_l_avvio()
    assert pulizia_finta[0].dischi == {"F:": {"disco": PRIMO}}
    finestra._disco_visto("F:", SECONDO)
    assert finestra.dischi.contesa("F:")
    risposte.chi["F:"], risposte.conti["F:"] = SECONDO, (2, 1)
    finestra._riconosci_il_disco("F:\\")
    wx.Yield()
    assert finestra.dischi.conosciuti() == {"F:": {"disco": SECONDO}} and len(risposte.domande) == 1
    _fine_della_pulizia(pulizia_finta[0], _esito_della_pulizia([seconda, via]))
    assert [b.percorso for b in finestra.archivio.preferiti.brani] == [prima, seconda]
    assert finestra.dischi.conosciuti() == {"F:": {"disco": SECONDO}}
    assert _ultima(finestra) == "Pulizia finita, 1 file sparito. Tolti da playlist e Preferiti 1 brano."


def test_la_lettera_contesa_alla_fine_della_pulizia_si_dice(finestra, pulizia_finta, suoni_annotati):
    # La prima volta che la pulizia incontra F: ne impara il disco, mentre la
    # Sentinella ci aveva visto un'altra chiavetta, la prima e quindi senza
    # riga: insieme la lettera e' contesa, le voci restano, e dopo la riga
    # della pulizia lo si dice come la Sentinella, con la sua riga e il suo
    # suono. G:, che la riga della pulizia nomina gia', non si dice di nuovo.
    seconda = "F:\\Seconda\\b.mp3"
    finestra.archivio.preferiti.brani.extend([Brano("F:\\Prima\\a.mp3"), Brano(seconda), Brano("G:\\Musica\\c.mp3")])
    finestra.dopo_l_avvio()
    righe = len(finestra._righe)
    finestra._disco_visto("F:", SECONDO)
    finestra._disco_visto("G:", SECONDO)
    assert "disco_diverso" not in suoni_annotati
    _fine_della_pulizia(pulizia_finta[0], _esito_della_pulizia([seconda], non_riconosciute={"G:": 1},
        dischi={"F:": {"disco": PRIMO}, "G:": {"altri": [PRIMO]}}))
    assert finestra.dischi.conosciuti() == {"F:": {"disco": PRIMO, "altri": [SECONDO]}, "G:": {"altri": [SECONDO, PRIMO]}}
    assert seconda in [b.percorso for b in finestra.archivio.preferiti.brani]
    assert [_senza_ora(r) for r in finestra._righe[righe:]] == [
        "Pulizia finita: c'è ancora tutto. Saltata G:, non riconosco il disco che risponde: la sua voce resta.",
        "F: ha un disco diverso da quello che conosco: le sue voci restano, e la pulizia la salta finché non usi Riconosci questo disco "
        "nel menu di F: in Questo PC."]
    assert suoni_annotati[-2:] == ["pulizia_finita", "disco_diverso"] and suoni_annotati.count("disco_diverso") == 1
    assert finestra._statistiche.dati["eventi"]["disco_diverso"] == 1


def test_riconosci_questo_disco_con_un_altro_disco_mentre_chiede(finestra, risposte, suoni_annotati, monkeypatch):
    # Mentre la domanda aspetta, la Sentinella vede un terzo disco in F: e
    # lo dice: il Si' non riconosce niente, perche' cancellerebbe il disco
    # appena visto, che magari e' quello di adesso.
    monkeypatch.setattr(modulo.suoni, "attesa", lambda: 0.0)
    finestra.dischi.aggiorna({"F:": {"disco": PRIMO, "altri": [SECONDO]}})
    risposte.chi["F:"] = SECONDO
    conferma, visti = finestra._conferma, []

    def con_la_sentinella(domanda, titolo, genitore=None):
        for chi in visti:
            finestra._disco_visto("F:", chi)
        return conferma(domanda, titolo, genitore)

    monkeypatch.setattr(finestra, "_conferma", con_la_sentinella)
    visti.append("9F00-0001")
    finestra._riconosci_il_disco("F:\\")
    wx.Yield()
    assert finestra.dischi.conosciuti() == {"F:": {"disco": PRIMO, "altri": [SECONDO, "9F00-0001"]}}
    assert _ultima(finestra) == ("Intanto a F: ha risposto un altro disco: il disco resta da riconoscere. "
        "Per riconoscere quello di adesso, scegli di nuovo Riconosci questo disco.")
    assert suoni_annotati[-2:] == ["disco_diverso", "non_disponibile"] and "disco_riconosciuto" not in suoni_annotati
    # Dischi gia' visti nella lettera non cambiano niente: il Si' riconosce.
    visti[:] = [PRIMO, SECONDO]
    finestra._riconosci_il_disco("F:\\")
    wx.Yield()
    assert finestra.dischi.conosciuti() == {"F:": {"disco": SECONDO}} and suoni_annotati[-1] == "disco_riconosciuto"


def test_la_lettera_contesa_mentre_la_pulizia_lavora_tiene_le_sue_voci(finestra, pulizia_finta, tmp_path):
    # La prima volta di F:, con le voci di due chiavette: la pulizia trova la
    # prima, ne impara il disco e da' per mancanti i file della seconda. G:
    # e' gia' della prima, e la pulizia la trova senza un file. Prima che le
    # voci si tolgano, la seconda chiavetta prende F: e poi G:, e la
    # Sentinella la vede: le due lettere sono contese, e i file della
    # seconda, solo staccati quando la pulizia guardava, restano dappertutto.
    # Le voci delle altre lettere si tolgono come sempre. F:, che per la
    # Sentinella era il primo disco visto, diventa contesa alla fine della
    # pulizia, e lo si dice dopo la sua riga.
    prima, seconda, altra, via = "F:\\Prima\\a.mp3", "F:\\Seconda\\b.mp3", "G:\\Seconda\\c.mp3", str(tmp_path / "via.mp3")
    finestra.archivio.preferiti.brani.extend(Brano(p) for p in (prima, seconda, altra, via))
    letto = _wav_di_prova(tmp_path / "letto.wav", 1)
    finestra.schedario.leggi_subito(letto)
    with finestra.schedario._lucchetto:
        finestra.schedario.schede[seconda] = dict(finestra.schedario.schede[letto])
    finestra.dischi.aggiorna({"G:": {"disco": PRIMO}})
    finestra.dopo_l_avvio()
    # La fine arriva dal filo con wx.CallAfter: prima che la finestra la
    # prenda, la Sentinella.
    pulizia_finta[0].finita(_esito_della_pulizia([seconda, altra, via], dischi={"F:": {"disco": PRIMO}}))
    finestra._disco_visto("F:", SECONDO)
    finestra._disco_visto("G:", SECONDO)
    wx.Yield()
    assert finestra.dischi.conosciuti() == {"F:": {"disco": PRIMO, "altri": [SECONDO]}, "G:": {"disco": PRIMO, "altri": [SECONDO]}}
    assert [b.percorso for b in finestra.archivio.preferiti.brani] == [prima, seconda, altra]
    assert finestra.schedario.scheda(seconda) is not None
    assert [_senza_ora(r) for r in finestra._righe[-2:]] == ["Pulizia finita, 1 file sparito. Tolti da playlist e Preferiti 1 brano.",
        "F: ha un disco diverso da quello che conosco: le sue voci restano, e la pulizia la salta finché non usi Riconosci questo disco "
        "nel menu di F: in Questo PC."]


def test_la_sentinella_guarda_i_file_che_la_finestra_usa(finestra, monkeypatch, tmp_path):
    # Ogni volta che MeTeOra usa un file la Sentinella ne guarda il disco:
    # suonato, aggiunto a una playlist o ai Preferiti, letto dallo schedario,
    # con la cartella aperta nella plancia. Lo schedario non legge in
    # sottofondo: le lettere delle prove possono non esserci, o essere un
    # lettore di schede vuoto.
    assert finestra.schedario.letto == finestra._sentinella.guarda
    monkeypatch.setattr(finestra.schedario, "chiedi", lambda _percorsi: None)
    guardati = []
    monkeypatch.setattr(finestra._sentinella, "guarda", lambda *percorsi: guardati.extend(percorsi))
    finestra._aggiungi(None, ["F:\\Musica\\a.mp3", "G:\\Musica\\b.mp3"])
    assert guardati == ["F:\\Musica\\a.mp3", "G:\\Musica\\b.mp3"]
    guardati.clear()
    finestra._ai_preferiti(Brano("H:\\Musica\\c.mp3"))
    assert guardati == ["H:\\Musica\\c.mp3"]
    guardati.clear()
    finestra._crea_dai_file("J:\\Dischi", "Dischi", ["J:\\Dischi\\d.mp3"])
    assert guardati == ["J:\\Dischi\\d.mp3"]
    guardati.clear()
    brano = _wav_di_prova(tmp_path / "suona.wav", 1)
    cartella = finestra.albero.AppendItem(finestra.nodo_pc, "prova", data={"tipo": "cartella", "percorso": str(tmp_path), "caricato": False})
    finestra.albero.SetItemHasChildren(cartella, True)
    finestra.albero.Expand(cartella)
    assert guardati == [str(tmp_path)]
    guardati.clear()
    finestra._suona_file(brano, str(tmp_path))
    assert guardati == [brano]


def test_la_sentinella_guarda_la_selezione_il_seguente_e_la_ripresa(finestra, monkeypatch, tmp_path):
    # F4 su piu' voci selezionate, il seguente preparato per la dissolvenza
    # e la ripresa all'avvio, con il motore finto: niente suona davvero.
    monkeypatch.setattr(finestra.schedario, "chiedi", lambda _percorsi: None)
    _motore_che_prepara(finestra, monkeypatch)
    guardati = []
    monkeypatch.setattr(finestra._sentinella, "guarda", lambda *percorsi: guardati.extend(percorsi))
    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"))
    finestra._seleziona(_voce_di(finestra, rock, "a.mp3"))
    finestra._aggiungi_alla_selezione(_voce_di(finestra, rock, "c.mp3"))
    guardati.clear()
    finestra._f4()
    assert guardati == ["C:\\m\\a.mp3", "C:\\m\\c.mp3"]
    pl = finestra.archivio.playlist[-1]
    finestra._suona(pl, pl.brani[0])
    guardati.clear()
    finestra._prepara_il_seguente()
    assert guardati == ["C:\\m\\b.mp3"]
    guardati.clear()
    brano = _wav_di_prova(tmp_path / "ripreso.wav", 1)
    finestra.impostazioni["ripresa"] = {"percorso": brano, "posizione": 0.5}
    finestra.riprendi()
    assert guardati == [brano]


def _aspetta_i_dischi(f, attesi, secondi=5):
    """Aspetta che i dischi visti dalla Sentinella, nel suo filo, arrivino
    con wx.CallAfter nel filo della finestra."""
    scadenza = time.monotonic() + secondi
    while f.dischi.conosciuti() != attesi and time.monotonic() < scadenza:
        wx.Yield()
        time.sleep(0.01)
    return f.dischi.conosciuti() == attesi


def test_la_sentinella_rende_contesa_la_lettera_e_la_salva(finestra, monkeypatch, tmp_path, suoni_annotati):
    # Una chiavetta in F:, poi un'altra, usate a MeTeOra aperto: la lettera
    # diventa contesa, e si salva subito; il menu offre di riconoscerla.
    chi = {"F:": PRIMO}
    monkeypatch.setattr(modulo.pulizia, "_identita", lambda radice: chi.get(radice))
    monkeypatch.setattr(finestra.schedario, "chiedi", lambda _percorsi: None)
    monkeypatch.setattr(modulo.suoni, "attesa", lambda: 0.0)
    righe = len(finestra._righe)
    finestra._aggiungi(None, ["F:\\Musica\\a.mp3"])
    assert _aspetta_i_dischi(finestra, {"F:": {"visti": [PRIMO]}})
    assert _nel_file_dei_dischi(tmp_path) == {"F:": {"visti": [PRIMO]}}
    # Il primo disco visto non e' una contesa: la Sentinella non dice niente.
    assert "disco_diverso" not in suoni_annotati and not any("disco diverso" in r for r in finestra._righe[righe:])
    chi["F:"] = SECONDO
    finestra._sentinella._memoria = 0.0
    finestra._ai_preferiti(Brano("F:\\Musica\\b.mp3"))
    assert _aspetta_i_dischi(finestra, {"F:": {"altri": [PRIMO, SECONDO]}})
    assert _nel_file_dei_dischi(tmp_path) == {"F:": {"altri": [PRIMO, SECONDO]}}
    assert "Riconosci questo disco" in _voci(finestra, UNITA_F)
    # La contesa la dice subito, con la riga e il suono suo (Gabriele).
    frase = ("F: ha un disco diverso da quello che conosco: le sue voci restano, e la pulizia la salta finché non usi Riconosci questo disco "
        "nel menu di F: in Questo PC.")
    dette = [r for r in map(_senza_ora, finestra._righe[righe:]) if "disco diverso" in r]
    assert dette == [frase] and suoni_annotati.count("disco_diverso") == 1
    # Una volta sola per lettera e per disco: lo stesso disco visto di
    # nuovo, e quello di prima che torna, tacciono; un terzo disco si dice.
    finestra._disco_visto("F:", SECONDO)
    finestra._disco_visto("F:", PRIMO)
    assert suoni_annotati.count("disco_diverso") == 1
    finestra._disco_visto("F:", "9F00-0001")
    assert suoni_annotati.count("disco_diverso") == 2 and _ultima(finestra) == frase
    assert finestra._statistiche.dati["eventi"]["disco_diverso"] == 2


def test_il_disco_visto_non_salvato_si_salva_all_uscita(finestra, monkeypatch, tmp_path):
    def disco_pieno():
        raise OSError(28, "Spazio su disco insufficiente")

    salva = finestra.dischi.salva
    monkeypatch.setattr(finestra.dischi, "salva", disco_pieno)
    finestra._disco_visto("F:", PRIMO)
    assert finestra.dischi.modificati and finestra._statistiche.dati["conti"]["salvataggi_non_riusciti"] == 1
    # Lo stesso disco di nuovo non cambia niente, e non si riprova.
    finestra._disco_visto("F:", PRIMO)
    assert finestra._statistiche.dati["conti"]["salvataggi_non_riusciti"] == 1
    monkeypatch.setattr(finestra.dischi, "salva", salva)
    finestra.Close(force=True)
    assert _nel_file_dei_dischi(tmp_path) == {"F:": {"visti": [PRIMO]}}
    # A finestra chiusa non conta piu' niente.
    finestra._disco_visto("G:", PRIMO)
    assert "G:" not in finestra.dischi.conosciuti()


def test_la_rinomina_porta_con_se_il_punto_e_lo_storico(finestra, tmp_path):
    vecchio, nuovo = str(tmp_path / "vecchio.mp3"), str(tmp_path / "nuovo.mp3")
    finestra.posizioni.ricorda(vecchio, 600.0, 3600.0)
    finestra._statistiche.brano_avviato(vecchio)
    finestra._statistiche.brano_fermato()
    finestra._segui_la_rinomina(vecchio, nuovo, {})
    assert finestra.posizioni.dove(nuovo) == 600.0 and finestra.posizioni.dove(vecchio) is None
    brani = finestra._statistiche.dati["brani"]
    assert vecchio not in brani and brani[nuovo]["volte"] == 1


# Dove sono, l'apostrofo (tappa 14 b, 1.105.0).


def _in_corso_per_dove_sono(finestra, monkeypatch, pl, brano, **stato):
    """Il brano che suona, senza il motore: la coda, il file in corso e le
    proprieta' del lettore, che le prove cambiano nello stato restituito."""
    finestra.coda.imposta(pl, brano)
    finestra.motore._in_corso = brano.percorso
    valori_del_lettore = {"posizione": 83.4, "durata": 296.7, "in_pausa": False, "muto": False, "velocita": 1.0, "tono": 0, **stato}
    for nome in valori_del_lettore:
        monkeypatch.setattr(type(finestra.motore), nome, property(lambda _self, n=nome: valori_del_lettore[n]))
    return valori_del_lettore


def _dove_sono(finestra):
    _tasto(finestra, "'")
    return _ultima(finestra)


def test_dove_sono_senza_niente_in_corso(finestra, suoni_annotati, sintesi_finta):
    niente = "Non sta suonando niente."
    assert _dove_sono(finestra) == niente and suoni_annotati[-1] == "niente_da_suonare"
    # Come F8, ma anche alla sintesi e al braille, come la riga (ritocco della 1.105.0).
    assert sintesi_finta.detti == [("nvda", niente)] and sintesi_finta.braille == [("nvda", niente)]
    # La coda ricorda il brano anche dopo lo stop: conta il motore, come per F8.
    finestra._aggiungi(None, [r"C:\m\a.mp3"])
    pl = finestra.archivio.playlist[0]
    finestra.coda.imposta(pl, pl.brani[0])
    assert _dove_sono(finestra) == niente and sintesi_finta.detti[-1] == ("nvda", niente)
    # Con la voce delle impostazioni su solo alla sintesi, la barra non la riceve.
    finestra.impostazioni["destinazione"] = "sintesi"
    braille = len(sintesi_finta.braille)
    assert _dove_sono(finestra) == niente and len(sintesi_finta.detti) == 3 and len(sintesi_finta.braille) == braille


def test_dove_sono_dice_tempo_brano_e_lista(finestra, monkeypatch, suoni_annotati, sintesi_finta):
    _playlist_di_prova(finestra, [f"{n:02d}.mp3" for n in range(1, 13)])
    pl = finestra.archivio.playlist[0]
    pl.nome = "Dalla"
    pl.brani[2].percorso = r"C:\m\Caruso.mp3"
    stato = _in_corso_per_dove_sono(finestra, monkeypatch, pl, pl.brani[2], in_pausa=True)
    finestra._seleziona(finestra.nodo_pc)
    voce, fuoco, righe = finestra._voce_corrente(), wx.Window.FindFocus(), len(finestra._righe)
    riga = "1:23 di 4:56, mancano 3:33, Caruso.mp3, 3 di 12, playlist Dalla, in pausa."
    assert _dove_sono(finestra) == riga and suoni_annotati[-1] == "dove_sono"
    assert len(finestra._righe) == righe + 1 and re.search(r" \d\d:\d\d$", finestra._righe[-1])
    # Alla sintesi e al braille senza l'ora; la selezione e il fuoco non si muovono.
    assert sintesi_finta.detti == [("nvda", riga)] and sintesi_finta.braille == [("nvda", riga)]
    assert finestra._voce_corrente() == voce and wx.Window.FindFocus() == fuoco
    # Premuto di nuovo, la riga si riscrive.
    stato["in_pausa"] = False
    stato["posizione"] = 3723.9
    stato["durata"] = 7200.0
    assert _dove_sono(finestra) == "1:02:03 di 2:00:00, mancano 57:57, Caruso.mp3, 3 di 12, playlist Dalla."
    assert len(finestra._righe) == righe + 1
    # Il mancante si conta dai secondi interi che la riga dice, e oltre la fine resta a zero.
    stato["posizione"], stato["durata"] = 59.9, 61.2
    assert _dove_sono(finestra).startswith("0:59 di 1:01, mancano 0:02, ")
    stato["posizione"] = 70.0
    assert _dove_sono(finestra).startswith("1:10 di 1:01, mancano 0:00, ")


def test_dove_sono_quando_il_tempo_non_si_sa(finestra, monkeypatch):
    finestra._aggiungi(None, [r"C:\m\a.mp3", r"C:\m\b.mp3"])
    pl = finestra.archivio.playlist[0]
    stato = _in_corso_per_dove_sono(finestra, monkeypatch, pl, pl.brani[1], posizione=None, durata=None)
    # Il lettore non e' ancora pronto: niente punto interrogativo.
    assert _dove_sono(finestra) == f"il tempo non si sa ancora, b.mp3, 2 di 2, playlist {pl.nome}."
    # La durata, se si sa, dallo schedario, come nella plancia.
    finestra.schedario.schede[r"C:\m\b.mp3"] = {"dim": 1, "mod": 0, "durata": 125.5, "tag": {}, "sottobrani": None, "durate_sid": None}
    assert _dove_sono(finestra).startswith("il tempo non si sa ancora, dura 2:05, b.mp3, ")
    stato["posizione"] = 10.0
    assert _dove_sono(finestra).startswith("0:10 di 2:05, mancano 1:55, ")
    del finestra.schedario.schede[r"C:\m\b.mp3"]
    assert _dove_sono(finestra).startswith("0:10, la durata non si sa, b.mp3, ")


def test_dove_sono_la_durata_del_sottobrano(finestra, monkeypatch):
    """Mentre un SID si prepara dopo un salto, la durata viene dal database
    dei sottobrani, per il sottobrano che suona, non per quello della voce
    ne' dallo schedario."""
    finestra._aggiungi(None, [r"C:\m\a.sid"])
    pl = finestra.archivio.playlist[0]
    pl.brani[0].sottobrano = 1
    stato = _in_corso_per_dove_sono(finestra, monkeypatch, pl, pl.brani[0], posizione=None, durata=None)
    finestra.schedario.schede[r"C:\m\a.sid"] = {"dim": 1, "mod": 0, "durata": 999.0, "tag": {}, "sottobrani": None, "durate_sid": None}
    monkeypatch.setattr(modulo.sottobrani, "durate", lambda percorso: [100.0, 125.0] if percorso == r"C:\m\a.sid" else None)
    finestra.motore.sottobrano, finestra.motore.sottobrani = 2, 3
    assert _dove_sono(finestra) == f"il tempo non si sa ancora, dura 2:05, a.sid, playlist {pl.nome}, sottobrano 2 di 3."
    # Oltre la lista delle durate, la durata non si sa.
    finestra.motore.sottobrano = 3
    assert _dove_sono(finestra) == f"il tempo non si sa ancora, a.sid, playlist {pl.nome}, sottobrano 3 di 3."
    # Con il punto noto, il mancante si conta sulla durata del sottobrano.
    finestra.motore.sottobrano = 2
    stato["posizione"] = 10.0
    assert _dove_sono(finestra) == f"0:10 di 2:05, mancano 1:55, a.sid, playlist {pl.nome}, sottobrano 2 di 3."


def test_dove_sono_conta_come_la_plancia(finestra, monkeypatch):
    _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3", "d.mp3"))
    pl = finestra.archivio.playlist[0]
    pl.nome = "Rock"
    _in_corso_per_dove_sono(finestra, monkeypatch, pl, pl.brani[2])
    # Senza filtro si contano tutti i brani, saltati compresi.
    pl.brani[0].saltato = True
    assert _dove_sono(finestra).endswith(", c.mp3, 3 di 4, playlist Rock.")
    # Con il filtro, fra i brani che lo passano, come l'etichetta della playlist.
    pl.filtro = "-b"
    assert _dove_sono(finestra).endswith(", c.mp3, 2 di 3 col filtro, playlist Rock.")
    assert finestra._etichetta_della_playlist(pl) == "Rock, brani: 3 (senza durata), totali: 4 (senza durata), filtro: -b"
    # Il brano che il filtro, arrivato dopo, lascia fuori.
    _in_corso_per_dove_sono(finestra, monkeypatch, pl, pl.brani[1])
    assert _dove_sono(finestra).endswith(", b.mp3, fuori dal filtro, 2 di 4 in tutto, playlist Rock.")
    # Segnato come saltato mentre suona, e poi tolto dalla lista.
    pl.filtro = ""
    pl.brani[1].saltato = True
    assert _dove_sono(finestra).endswith(", b.mp3, 2 di 4, playlist Rock, saltato.")
    brano = pl.brani[1]
    pl.brani.remove(brano)
    assert _dove_sono(finestra).endswith(", b.mp3, non è più nella playlist Rock, saltato.")


def test_dove_sono_nomi_delle_liste(finestra, monkeypatch):
    from playlist import Playlist

    def riga(pl, brano):
        _in_corso_per_dove_sono(finestra, monkeypatch, pl, brano)
        return _dove_sono(finestra).removeprefix("1:23 di 4:56, mancano 3:33, ")

    preferiti = finestra.archivio.preferiti
    preferiti.brani.append(Brano(r"C:\m\a.mp3"))
    # Con un brano solo, solo il nome della lista.
    assert riga(preferiti, preferiti.brani[0]) == "a.mp3, Preferiti."
    preferiti.brani.append(Brano(r"C:\m\b.mp3"))
    assert riga(preferiti, preferiti.brani[1]) == "b.mp3, 2 di 2, Preferiti."
    tolto = preferiti.brani.pop()
    assert riga(preferiti, tolto) == "b.mp3, non è più nei Preferiti."
    selezione = Playlist("Selezione", [Brano(r"C:\m\a.mp3"), Brano(r"C:\m\b.mp3"), Brano(r"C:\m\c.mp3")], cartella="")
    selezione.selezione = True
    assert riga(selezione, selezione.brani[1]) == "b.mp3, 2 di 3 della selezione."
    cartella = Playlist("Musica", [Brano(r"C:\m\Musica\a.mp3"), Brano(r"C:\m\Musica\b.mp3")], cartella=r"C:\m\Musica")
    assert riga(cartella, cartella.brani[0]) == "a.mp3, 1 di 2, cartella Musica."
    cartella.ricorsiva = True
    assert riga(cartella, cartella.brani[0]) == "a.mp3, 1 di 2, cartella Musica con le sottocartelle."
    unita = Playlist("E:\\", [Brano(r"E:\a.mp3"), Brano(r"E:\Musica\b.mp3")], cartella="e:\\")
    unita.ricorsiva = True
    assert riga(unita, unita.brani[1]) == "b.mp3, 2 di 2, unità E: con le sottocartelle."
    aperto = Playlist("file aperto", [Brano(r"C:\m\a.mp3")], cartella="")
    assert riga(aperto, aperto.brani[0]) == "a.mp3, file aperto."
    aperti = Playlist("file aperti", [Brano(r"C:\m\a.mp3"), Brano(r"C:\m\b.mp3")], cartella="")
    assert riga(aperti, aperti.brani[1]) == "b.mp3, 2 di 2, file aperti."
    # Una playlist eliminata mentre suonava resta una playlist.
    finestra._aggiungi(None, [r"C:\m\a.mp3", r"C:\m\b.mp3"])
    salvata = finestra.archivio.playlist[0]
    finestra.archivio.elimina(salvata)
    assert riga(salvata, salvata.brani[0]) == f"a.mp3, 1 di 2, playlist {salvata.nome}."


def _ricerca_finta(finestra, monkeypatch, testo):
    """I Risultati di una ricerca che non cerca niente, nati come per una
    ricerca vera: le prove li riempiono a mano."""
    from filtro import Filtro

    class RicercaFinta:
        def __init__(self, *_argomenti, **_opzioni):
            self.finita = self.fermata = False

        def avvia(self):
            pass

        def ferma(self):
            self.fermata = True

        def quanti(self):
            return 0

        def pezzo(self, _inizio, _fine):
            return []

    monkeypatch.setattr(modulo, "Ricerca", RicercaFinta)
    monkeypatch.setattr(modulo.questa_rete, "percorsi_salvati", lambda: [])
    finestra._avvia_ricerca(testo, Filtro(testo), unita=[])
    return finestra.risultati


def test_dove_sono_nei_risultati(finestra, monkeypatch):
    """I Risultati si chiamano cosi' anche dopo una ricerca nuova, se il
    brano che suona viene da quelli di prima."""
    prima = _ricerca_finta(finestra, monkeypatch, "rock")
    prima.brani[:] = [Brano(r"C:\m\rock.mp3"), Brano(r"C:\m\hard rock.mp3")]
    _in_corso_per_dove_sono(finestra, monkeypatch, prima, prima.brani[1])
    assert _dove_sono(finestra).endswith(", hard rock.mp3, 2 di 2, Risultati.")
    assert _ricerca_finta(finestra, monkeypatch, "jazz") is not prima
    assert _dove_sono(finestra).endswith(", hard rock.mp3, 2 di 2, Risultati.")


def test_dove_sono_le_aggiunte(finestra, monkeypatch, suoni_annotati):
    finestra._aggiungi(None, [r"C:\m\a.sid", r"C:\m\libro.m4b"])
    pl = finestra.archivio.playlist[0]
    stato = _in_corso_per_dove_sono(finestra, monkeypatch, pl, pl.brani[0], in_pausa=True, muto=True, velocita=1.25, tono=2)
    finestra.motore.sottobrano, finestra.motore.sottobrani = 2, 5
    finestra.impostazioni["ripetizione"] = "lista"
    finestra.impostazioni["casuale"] = True
    finestra._timer_a_fine_brano = True
    finestra.coda.loop_playlist, finestra.coda.punto_a, finestra.coda.punto_b = pl, pl.brani[0], pl.brani[1]
    assert _dove_sono(finestra) == (f"1:23 di 4:56, mancano 3:33, a.sid, 1 di 2, playlist {pl.nome}, in pausa, sottobrano 2 di 5, ripetizione della lista, "
        "riproduzione casuale, timer alla fine del brano, loop A-B, muto, velocità 1.25, tono più 2 semitoni.")
    # Il timer a minuti, e quello scaduto che sfuma; il tono che scende.
    finestra._timer_a_fine_brano = False
    monkeypatch.setattr(finestra, "_adesso", lambda: 1000.0)
    finestra._timer_scade = 1125.0
    stato.update(in_pausa=False, muto=False, velocita=1.0, tono=-1)
    finestra.impostazioni["ripetizione"] = "brano"
    finestra.impostazioni["casuale"] = False
    finestra.coda.togli_loop()
    assert _dove_sono(finestra).endswith(", sottobrano 2 di 5, ripetizione del brano, timer fra 3 minuti, tono meno 1 semitono.")
    finestra._timer_scade = 1030.0
    assert _dove_sono(finestra).endswith(", timer fra 1 minuto, tono meno 1 semitono.")
    finestra._timer_scade = None
    finestra._inizio_della_sfumatura = 990.0
    assert _dove_sono(finestra).endswith(", timer scaduto, la musica sfuma, tono meno 1 semitono.")
    finestra._inizio_della_sfumatura = None
    # Il capitolo, con il titolo, per i file che ne hanno; un loop col solo punto A non conta.
    finestra.motore.sottobrano = finestra.motore.sottobrani = None
    finestra.coda.loop_playlist, finestra.coda.punto_a = pl, pl.brani[1]
    _in_corso_per_dove_sono(finestra, monkeypatch, pl, pl.brani[1], posizione=125.0)
    finestra.impostazioni["ripetizione"] = "spenta"
    monkeypatch.setattr(finestra.motore, "capitoli", lambda: [(0.0, "Inizio"), (60.0, "Il ritorno"), (120.0, "")])
    assert _dove_sono(finestra) == f"2:05 di 4:56, mancano 2:51, libro.m4b, 2 di 2, playlist {pl.nome}, capitolo 3 di 3."
    _in_corso_per_dove_sono(finestra, monkeypatch, pl, pl.brani[1], posizione=60.2)
    assert _dove_sono(finestra).endswith(", capitolo 2 di 3: Il ritorno.")
    # Un SID di un sottobrano solo non dice il sottobrano.
    monkeypatch.setattr(finestra.motore, "capitoli", lambda: [])
    finestra.motore.sottobrano, finestra.motore.sottobrani = 1, 1
    assert _dove_sono(finestra) == f"1:00 di 4:56, mancano 3:56, libro.m4b, 2 di 2, playlist {pl.nome}."
    assert suoni_annotati.count("dove_sono") == 7


def test_dove_sono_segue_le_impostazioni_dei_sottotitoli(finestra, monkeypatch, sintesi_finta):
    finestra._aggiungi(None, [r"C:\m\a.mp3"])
    pl = finestra.archivio.playlist[0]
    _in_corso_per_dove_sono(finestra, monkeypatch, pl, pl.brani[0])
    riga = f"1:23 di 4:56, mancano 3:33, a.mp3, playlist {pl.nome}."
    finestra.impostazioni["destinazione"] = "sintesi"
    assert _dove_sono(finestra) == riga and sintesi_finta.detti == [("nvda", riga)] and not sintesi_finta.braille
    finestra.impostazioni["destinazione"] = "braille"
    assert _dove_sono(finestra) == riga and len(sintesi_finta.detti) == 1 and sintesi_finta.braille == [("nvda", riga)]
    # Al braille a blocchi, come i sottotitoli: il primo subito, gli altri in
    # fila. La riga di prima, ancora sulla barra, lascia il posto alla nuova.
    finestra.impostazioni["celle_braille"] = 20
    _dove_sono(finestra)
    assert sintesi_finta.braille[-1] == ("nvda", "1:23 di 4:56,") and finestra._braille.in_fila > 0
    finestra._braille.svuota()
    finestra.impostazioni["celle_braille"] = 0
    # La sintesi scelta, e nessuna uscita: resta la riga della console.
    finestra.impostazioni["destinazione"] = "entrambi"
    finestra.impostazioni["sintesi"] = "jaws"
    sintesi_finta.attive["jaws"] = True
    _dove_sono(finestra)
    assert sintesi_finta.detti[-1] == ("jaws", riga)
    sintesi_finta.presenti.clear()
    finestra._sintesi = modulo.GBsintesi.Sintesi()
    detti = len(sintesi_finta.detti)
    assert _dove_sono(finestra) == riga and len(sintesi_finta.detti) == detti


def test_dove_sono_si_riscrive_anche_sulla_barra(finestra, monkeypatch, sintesi_finta):
    """Due pressioni di seguito, senza svuotare la fila a mano: i blocchi
    della riga di prima non arrivano piu' alla barra, e il primo della riga
    nuova arriva subito, come la riga riscritta nella console. Un testo dei
    sottotitoli in fila resta. L'orologio della coda e' fermo e le sue attese
    non scadono mai: nessun blocco passa da solo."""
    finestra._braille = modulo.GBsintesi.Coda(finestra._mostra_in_braille, lambda _secondi, _funzione: types.SimpleNamespace(Stop=lambda: None), lambda: 0.0)
    finestra._aggiungi(None, [r"C:\m\a.mp3"])
    pl = finestra.archivio.playlist[0]
    stato = _in_corso_per_dove_sono(finestra, monkeypatch, pl, pl.brani[0])
    finestra.impostazioni.update(destinazione="braille", celle_braille=20)
    _dove_sono(finestra)
    in_fila = finestra._braille.in_fila
    assert sintesi_finta.braille == [("nvda", "1:23 di 4:56,")] and in_fila > 0
    stato["posizione"] = 84.6
    _dove_sono(finestra)
    assert sintesi_finta.braille == [("nvda", "1:23 di 4:56,"), ("nvda", "1:24 di 4:56,")] and finestra._braille.in_fila == in_fila
    # Un sottotitolo arrivato in mezzo resta in fila, prima della riga nuova.
    finestra._braille.aggiungi("Una riga del sottotitolo", 20, 2.0)
    stato["posizione"] = 85.7
    _dove_sono(finestra)
    assert sintesi_finta.braille[-1] == ("nvda", "Una riga del") and finestra._braille.in_fila == 1 + in_fila + 1
    # Con la riga solo alla sintesi, la barra non ha niente da togliere.
    finestra.impostazioni["destinazione"] = "sintesi"
    _dove_sono(finestra)
    assert finestra._rapporto_in_braille is None


def test_dove_sono_interrompe_la_voce(finestra, monkeypatch, sintesi_finta):
    """Ritocco della 1.105.0: la riga di Dove sono, e la frase di F8,
    interrompono la voce che sta parlando, anche la riga di prima, perche'
    la voce di Windows, che da sola non interrompe, accodava le pressioni
    ravvicinate. I sottotitoli invece si dicono uno dopo l'altro."""
    finestra.impostazioni.update(sintesi="sapi5", sottotitoli=True)
    assert _dove_sono(finestra) == "Non sta suonando niente."
    assert sintesi_finta.interrotti == [("sapi5", "Non sta suonando niente.")]
    finestra._aggiungi(None, [r"C:\m\a.mp3"])
    pl = finestra.archivio.playlist[0]
    stato = _in_corso_per_dove_sono(finestra, monkeypatch, pl, pl.brani[0])
    prima = _dove_sono(finestra)
    stato["posizione"] = 84.6
    dopo = _dove_sono(finestra)
    assert sintesi_finta.interrotti[1:] == [("sapi5", prima), ("sapi5", dopo)]
    finestra._sottotitolo("Una riga del sottotitolo")
    assert sintesi_finta.detti[-1] == ("sapi5", "Una riga del sottotitolo") and len(sintesi_finta.interrotti) == 3


def test_dove_sono_nelle_statistiche(finestra):
    import statistiche

    assert finestra._comandi_dei_tasti()["apostrofo"] == "dove_sono"
    assert statistiche.DESCRIZIONI_DEI_COMANDI["dove_sono"] == "dove sono"
    assert statistiche.NOMI_DEGLI_EVENTI["dove_sono"] == "dove sono, con l'apostrofo"


# La riga In riproduzione, con i nomi delle liste di Dove sono (1.105.1).


def test_riga_di_avvio_con_i_nomi_delle_liste(finestra, monkeypatch, suoni_annotati):
    """La riga di un brano che parte chiama la lista come Dove sono:
    Preferiti e Risultati, non piu' playlist Preferiti e cartella Risultati,
    ma senza con le sottocartelle. Il resto resta com'era: il percorso
    intero, il posto nella lista, solo il nome con un brano solo, e la
    selezione."""
    from playlist import Playlist

    _finto_motore(finestra, monkeypatch)

    def riga(pl, brano):
        finestra._suona(pl, brano)
        return _ultima(finestra)

    preferiti = finestra.archivio.preferiti
    preferiti.brani.append(Brano(r"C:\m\a.mp3"))
    assert riga(preferiti, preferiti.brani[0]) == r"In riproduzione: C:\m\a.mp3, Preferiti."
    preferiti.brani.append(Brano(r"C:\m\b.mp3"))
    assert riga(preferiti, preferiti.brani[1]) == r"In riproduzione: C:\m\b.mp3, 2 di 2, Preferiti."
    assert suoni_annotati[-1] == "play"
    risultati = _ricerca_finta(finestra, monkeypatch, "rock")
    risultati.brani[:] = [Brano(r"C:\m\rock.mp3"), Brano(r"C:\m\hard rock.mp3")]
    assert riga(risultati, risultati.brani[1]) == r"In riproduzione: C:\m\hard rock.mp3, 2 di 2, Risultati."
    # Dopo una ricerca nuova, quelli di prima restano Risultati.
    assert _ricerca_finta(finestra, monkeypatch, "jazz") is not risultati
    assert riga(risultati, risultati.brani[0]) == r"In riproduzione: C:\m\rock.mp3, 1 di 2, Risultati."
    solo = _ricerca_finta(finestra, monkeypatch, "blues")
    solo.brani[:] = [Brano(r"C:\m\blues.mp3")]
    assert riga(solo, solo.brani[0]) == r"In riproduzione: C:\m\blues.mp3, Risultati."
    # Le playlist, le cartelle e la selezione come prima.
    finestra._aggiungi(None, [r"C:\m\a.mp3", r"C:\m\b.mp3"])
    pl = finestra.archivio.playlist[0]
    assert riga(pl, pl.brani[1]) == f"In riproduzione: {pl.brani[1].percorso}, 2 di 2, playlist {pl.nome}."
    cartella = Playlist("Musica", [Brano(r"C:\m\Musica\a.mp3"), Brano(r"C:\m\Musica\b.mp3")], cartella=r"C:\m\Musica")
    assert riga(cartella, cartella.brani[0]) == r"In riproduzione: C:\m\Musica\a.mp3, 1 di 2, cartella Musica."
    selezione = Playlist("Selezione", [Brano(r"C:\m\a.mp3"), Brano(r"C:\m\b.mp3"), Brano(r"C:\m\c.mp3")], cartella="")
    selezione.selezione = True
    assert riga(selezione, selezione.brani[1]) == r"In riproduzione: C:\m\b.mp3, 2 di 3 della selezione."
    # Con il nome di Dove sono cambiano anche le unita' e i file aperti da
    # Windows, che prima erano cartella file aperti. Con le sottocartelle lo
    # dice solo Dove sono: nella riga di avvio allungherebbe ogni riga.
    cartella.ricorsiva = True
    assert riga(cartella, cartella.brani[1]) == r"In riproduzione: C:\m\Musica\b.mp3, 2 di 2, cartella Musica."
    unita = Playlist("E:\\", [Brano(r"E:\a.mp3"), Brano(r"E:\Musica\b.mp3")], cartella="E:\\")
    unita.ricorsiva = True
    assert riga(unita, unita.brani[0]) == r"In riproduzione: E:\a.mp3, 1 di 2, unità E:."
    assert finestra._nome_della_lista(unita) == "unità E: con le sottocartelle"
    aperti = Playlist("file aperti", [Brano(r"C:\m\a.mp3"), Brano(r"C:\m\b.mp3")], cartella="")
    assert riga(aperti, aperti.brani[1]) == r"In riproduzione: C:\m\b.mp3, 2 di 2, file aperti."
    aperto = Playlist("file aperto", [Brano(r"C:\m\a.mp3")], cartella="")
    assert riga(aperto, aperto.brani[0]) == r"In riproduzione: C:\m\a.mp3, file aperto."


# Ordina e Mescola nel menu della playlist e dei Preferiti (tappa 14 c).


def _playlist_con_le_schede(finestra, nome, voci):
    """Una playlist dell'archivio con brani in C:\\m, che non c'e', e le loro
    schede finte: voci sono coppie (nome del file, scheda o None). Le schede
    si mettono dopo che lo schedario ha finito di cercare i file, cosi' non
    le toglie."""
    finestra._aggiungi(None, [os.path.join(r"C:\m", n) for n, _s in voci], nome=nome)
    finestra.schedario.aspetta()
    pl = finestra.archivio.playlist[-1]
    for brano, (_n, scheda) in zip(pl.brani, voci, strict=True):
        if scheda is not None:
            finestra.schedario.schede[brano.percorso] = {"dim": 1, "mod": 0, "durata": None, "sottobrani": None, "durate_sid": None, **scheda}
    return pl


def _ordine(pl):
    return [b.nome_del_file for b in pl.brani]


def _voci_di(finestra, nodo):
    return dict(finestra._voci_del_menu(finestra._dati(nodo)))


def test_ordina_inverti_mescola_e_l_ordine_di_prima(finestra, monkeypatch, suoni_annotati):
    pl = _playlist_con_le_schede(finestra, "Rock", [("d.mp3", {"tag": {"autore": "Queen"}}), ("c.mp3", {"tag": {"autore": "Abba"}}),
        ("b.mp3", {"tag": {}}), ("a.mp3", {"tag": {"autore": "The Beatles"}}), ("e.mp3", None)])
    chiesti = []
    monkeypatch.setattr(finestra.schedario, "chiedi", lambda percorsi: chiesti.append(list(percorsi)) or 0)
    nodo = finestra._nodo_della_playlist(pl)
    finestra._seleziona(nodo)
    voci = _voci_di(finestra, nodo)
    # Il posto del piano 3.10, e Ordina e' l'unico sottomenu del menu della playlist.
    assert list(voci) == ["Riproduci", "Filtro", "Rinomina", "Ordina", "Mescola", "Elimina", "Leggi i dettagli"]
    assert [n for n, _a in voci["Ordina"]] == ["Per nome del file", "Per percorso", "Per titolo", "Per autore", "Per album", "Per anno", "Per durata",
        "Inverti l'ordine"]
    dict(voci["Ordina"])["Per autore"]()
    # Il brano senza autore e quello che lo schedario non ha ancora letto
    # vanno in fondo, ma la riga li conta a parte.
    non_letto = "1 senza autore e 1 non ancora letto dallo schedario in fondo. Quando lo schedario l'ha letto, un nuovo Ordina lo mette al suo posto."
    assert _ultima(finestra) == f"Rock ordinata per autore: 5 brani, {non_letto}" and suoni_annotati[-1] == "playlist_ordinata"
    assert _ordine(pl) == ["c.mp3", "d.mp3", "a.mp3", "b.mp3", "e.mp3"]
    # La scheda che manca si chiede allo schedario, senza aspettarla.
    assert chiesti == [[os.path.join(r"C:\m", "e.mp3")]]
    # Il fuoco resta sulla playlist, e l'ordine si salva subito.
    assert finestra.albero.GetItemText(finestra._voce_corrente()).startswith("Rock, brani: 5")
    from playlist import Archivio

    di_nuovo = Archivio(finestra.archivio.percorso)
    di_nuovo.carica()
    assert [b.nome_del_file for b in di_nuovo.playlist[0].brani] == ["c.mp3", "d.mp3", "a.mp3", "b.mp3", "e.mp3"]
    # Dopo un riordino il sottomenu ha Ordine di prima, prima di Inverti l'ordine.
    sottomenu = dict(_voci_di(finestra, finestra._nodo_della_playlist(pl))["Ordina"])
    assert list(sottomenu)[-2:] == ["Ordine di prima", "Inverti l'ordine"]
    # Lo stesso ordine non salva niente e lascia l'ordine di prima com'era.
    prima = pl.ordine_di_prima
    sottomenu["Per autore"]()
    assert _ultima(finestra) == f"Rock è già ordinata per autore, {non_letto}" and suoni_annotati[-1] == "nessun_altro_brano"
    assert pl.ordine_di_prima is prima
    sottomenu["Inverti l'ordine"]()
    assert _ultima(finestra) == "Rock in ordine inverso: 5 brani." and suoni_annotati[-1] == "ordine_invertito"
    assert _ordine(pl) == ["e.mp3", "b.mp3", "a.mp3", "d.mp3", "c.mp3"]
    dict(_voci_di(finestra, finestra._nodo_della_playlist(pl))["Ordina"])["Ordine di prima"]()
    assert _ultima(finestra) == "Rock di nuovo nell'ordine di prima: 5 brani." and suoni_annotati[-1] == "ordine_ripristinato"
    assert _ordine(pl) == ["c.mp3", "d.mp3", "a.mp3", "b.mp3", "e.mp3"]
    # Usato, Ordine di prima sparisce fino al prossimo riordino.
    assert "Ordine di prima" not in dict(_voci_di(finestra, finestra._nodo_della_playlist(pl))["Ordina"])
    finestra._mescola_a_caso = lambda brani: brani.sort(key=lambda b: b.percorso)
    _voci_di(finestra, finestra._nodo_della_playlist(pl))["Mescola"]()
    assert _ultima(finestra) == "Rock mescolata: 5 brani." and suoni_annotati[-1] == "playlist_mescolata"
    assert _ordine(pl) == ["a.mp3", "b.mp3", "c.mp3", "d.mp3", "e.mp3"]
    finestra._mescola(pl)
    assert _ultima(finestra) == "Mescolando, l'ordine di Rock è venuto uguale a prima: niente cambia." and suoni_annotati[-1] == "nessun_altro_brano"
    # Le statistiche contano le playlist ordinate, invertite, mescolate e rimesse.
    eventi = finestra._statistiche.dati["eventi"]
    assert [eventi.get(e) for e in ("playlist_ordinata", "ordine_invertito", "playlist_mescolata", "ordine_ripristinato")] == [1, 1, 1, 1]


def test_la_riga_di_ordina_conta_a_parte_i_non_ancora_letti():
    in_fondo = modulo.Finestra._in_fondo
    assert in_fondo("autore", 0, 0, 340) == ("", "")
    assert in_fondo("autore", 12, 0, 340) == (", 12 senza autore in fondo", "")
    assert in_fondo("album", 340, 0, 340) == (", tutti senza album, in ordine di percorso", "")
    avviso = " Quando lo schedario li ha letti, un nuovo Ordina li mette al loro posto."
    assert in_fondo("autore", 212, 200, 340) == (", 12 senza autore e 200 non ancora letti dallo schedario in fondo", avviso)
    assert in_fondo("autore", 200, 200, 340) == (", 200 non ancora letti dallo schedario in fondo", avviso)
    assert in_fondo("album", 340, 340, 340) == (", tutti non ancora letti dallo schedario, in ordine di percorso", avviso)
    assert in_fondo("album", 340, 200, 340) == (", 140 senza album e 200 non ancora letti dallo schedario, tutti in ordine di percorso", avviso)


def test_ordina_e_mescola_nei_preferiti_e_con_pochi_brani(finestra, suoni_annotati):
    voci = _voci_di(finestra, finestra.nodo_preferiti)
    assert list(voci) == ["Riproduci", "Filtro", "Ordina", "Mescola", "Leggi i dettagli"]
    voci["Mescola"]()
    assert _ultima(finestra) == "Nei Preferiti non ci sono brani: niente da mescolare." and suoni_annotati[-1] == "non_disponibile"
    finestra.archivio.preferiti.brani.append(Brano(r"C:\m\z.mp3"))
    finestra._ordina(finestra.archivio.preferiti, "nome")
    assert _ultima(finestra) == "Nei Preferiti c'è un brano solo: niente da ordinare."
    finestra.archivio.preferiti.brani.append(Brano(r"C:\m\a.mp3"))
    finestra._ordina(finestra.archivio.preferiti, "nome")
    assert _ultima(finestra) == "Preferiti ordinati per nome del file: 2 brani." and suoni_annotati[-1] == "playlist_ordinata"
    assert finestra._voce_corrente() == finestra.nodo_preferiti
    finestra._ordina(finestra.archivio.preferiti, "nome")
    assert _ultima(finestra) == "I Preferiti sono già ordinati per nome del file."
    finestra._inverti(finestra.archivio.preferiti)
    assert _ultima(finestra) == "Preferiti in ordine inverso: 2 brani."
    pl = _playlist_con_le_schede(finestra, "Sola", [("x.mp3", None)])
    finestra._inverti(pl)
    assert _ultima(finestra) == "In Sola c'è un brano solo: niente da invertire." and suoni_annotati[-1] == "non_disponibile"
    # Il cruscotto della playlist e dei Preferiti dice le voci nuove.
    assert all("Ordina" in modulo.TASTI_DEL_CONTESTO[tipo][1] and "Mescola" in modulo.TASTI_DEL_CONTESTO[tipo][1] for tipo in ("playlist", "preferiti"))


def test_ordina_e_mescola_la_playlist_che_suona(finestra, monkeypatch, suoni_annotati):
    suonati = _finto_motore(finestra, monkeypatch)
    pl = _playlist_con_le_schede(finestra, "Rock", [(n, None) for n in ("d.mp3", "c.mp3", "b.mp3", "a.mp3")])
    a, b, c, d = pl.brani[3], pl.brani[2], pl.brani[1], pl.brani[0]
    finestra._suona(pl, c)
    quanti = len(suonati)
    finestra._ordina(pl, "nome")
    # Il brano continua a suonare, al suo posto nell'ordine nuovo, e
    # l'avanzamento riparte da li'.
    assert _ultima(finestra) == "Rock ordinata per nome del file: 4 brani; quello in riproduzione ora è il 3 di 4."
    assert finestra.coda.corrente is c and len(suonati) == quanti and finestra.coda.successivo() is d
    # Con Mescola il brano in riproduzione va in cima, e gli altri dopo.
    finestra._mescola_a_caso = lambda brani: brani.reverse()
    finestra._mescola(pl)
    assert _ultima(finestra) == "Rock mescolata: 4 brani; quello in riproduzione ora è in cima."
    assert pl.brani == [c, d, b, a] and finestra.coda.successivo() is d
    # Un loop A-B si toglie; con il solo punto A resta.
    finestra.coda.loop_playlist, finestra.coda.punto_a, finestra.coda.punto_b = pl, d, b
    finestra._inverti(pl)
    assert _ultima(finestra) == "Rock in ordine inverso: 4 brani; quello in riproduzione ora è il 4 di 4. Il loop A-B è tolto: fra A e B sarebbero finiti altri brani."
    assert finestra.coda.loop_playlist is None and pl.brani == [a, b, d, c]
    finestra.coda.loop_playlist, finestra.coda.punto_a = pl, d
    finestra._ordina(pl, "percorso")
    assert finestra.coda.loop_playlist is pl and finestra.coda.punto_a is d and "loop" not in _ultima(finestra)
    # Resta anche il loop con A e B sullo stesso brano, che non copre altri brani.
    finestra.coda.punto_b = d
    finestra._inverti(pl)
    assert _ultima(finestra) == "Rock in ordine inverso: 4 brani; quello in riproduzione ora è il 2 di 4."
    assert finestra.coda.loop_playlist is pl and finestra.coda.punto_a is d and finestra.coda.punto_b is d
    finestra._ordina(pl, "percorso")
    assert finestra.coda.punto_b is d and "loop" not in _ultima(finestra) and pl.brani == [a, b, c, d]
    # Con il filtro, la riga conta i nascosti e il posto come la plancia.
    pl.filtro = "-d.mp3"
    finestra._mescola_a_caso = lambda brani: None
    finestra._inverti(pl)
    assert _ultima(finestra) == "Rock in ordine inverso: 4 brani, anche quello nascosto dal filtro; quello in riproduzione ora è il 1 di 3 col filtro."
    # Fermo, il brano non si dice piu'.
    finestra.motore._in_corso = None
    finestra._ordina(pl, "percorso")
    assert _ultima(finestra) == "Rock ordinata per percorso: 4 brani, anche quello nascosto dal filtro."
    # Nessuna scheda ancora letta: la riga lo dice, e non li chiama senza album.
    finestra._ordina(pl, "album")
    assert _ultima(finestra) == ("Rock è già ordinata per album, tutti non ancora letti dallo schedario, in ordine di percorso. "
        "Quando lo schedario li ha letti, un nuovo Ordina li mette al loro posto.")
    finestra.schedario.aspetta()
    # Nessun brano con il dato, come Per album su una raccolta di SID.
    for brano in pl.brani:
        finestra.schedario.schede[brano.percorso] = {"dim": 1, "mod": 0, "durata": None, "tag": {"autore": "Abba"}, "sottobrani": None, "durate_sid": None}
    finestra._ordina(pl, "album")
    assert _ultima(finestra) == "Rock è già ordinata per album, tutti senza album, in ordine di percorso."


def test_ordina_tiene_aperti_il_sid_e_il_brano_con_i_marker(finestra, monkeypatch, suoni_annotati):
    # Dopo un riordino i brani aperti dentro la playlist restano aperti: un
    # SID che suona un sottobrano, con l'avanzamento deciso dalla plancia,
    # passa poi al sottobrano dopo, non al brano dopo il SID. Il SID non c'e'
    # sul disco: la sua intestazione e la cartella senza database delle
    # durate si mettono in memoria.
    import songlengths

    suonati = _finto_motore(finestra, monkeypatch)
    sid = os.path.join(r"C:\m", "s.sid")
    monkeypatch.setitem(songlengths._intestazioni, sid, {"titolo": "S", "autore": "X", "copyright": "", "sottobrani": 3, "iniziale": 1})
    monkeypatch.setitem(songlengths._database_della_cartella, r"C:\m", (None, songlengths.time.monotonic()))
    pl = _playlist_con_le_schede(finestra, "Rock", [("d.mp3", None), ("s.sid", None), ("c.mp3", None)])
    d, s, c = pl.brani
    finestra.marcatori.aggiungi(finestra._chiave_dei_marker(c.percorso), 0.5, c.percorso)
    finestra.albero.Expand(finestra.nodo_playlist)
    nodo = finestra._nodo_della_playlist(pl)
    finestra.albero.Expand(nodo)
    for voce in finestra._figli(nodo):
        if finestra._dati(voce)["brano"] is not d:
            finestra.albero.Expand(voce)
    finestra._seleziona(nodo)
    finestra._suona(pl, s, sottobrano=2)
    finestra._ordina(pl, "nome")
    nodo = finestra._nodo_della_playlist(pl)
    voci = list(finestra._figli(nodo))
    assert [finestra._dati(v)["brano"] for v in voci] == [c, d, s]
    assert [finestra.albero.IsExpanded(v) for v in voci] == [True, False, True]
    assert finestra._voce_corrente() == nodo
    finestra._brano_finito()
    assert suonati[-1] == ("s.sid", 3)


# La durata residua, Maiuscolo con l'apostrofo (tappa 14 d, 1.110.0).


def _schedario_annotato(finestra, monkeypatch):
    """Lo schedario non legge niente, e le richieste si annotano: va fermato
    prima di aggiungere i brani, perche' il suo filo, non trovando i file
    finti, toglierebbe le loro schede mentre la prova le usa."""
    chiesti = []
    monkeypatch.setattr(finestra.schedario, "chiedi", lambda percorsi: chiesti.append(set(percorsi)))
    return chiesti


def _con_le_durate(finestra, brani, durate):
    """Le schede finte dei brani, con le durate date, None per un brano mai letto."""
    for brano, durata in zip(brani, durate, strict=True):
        if durata is None:
            finestra.schedario.schede.pop(brano.percorso, None)
        else:
            finestra.schedario.schede[brano.percorso] = {"dim": 1, "mod": 0, "durata": durata, "tag": {}, "sottobrani": None, "durate_sid": None}


def _cinque_brani(finestra, monkeypatch, **stato):
    """Una playlist chiusa nella plancia, quindi decide la lista: cinque brani
    da 100, 200, 300, 400 e 500 secondi, e suona il terzo, a 50 secondi.
    L'orologio e' fermo alle 15:42."""
    chiesti = _schedario_annotato(finestra, monkeypatch)
    finestra._aggiungi(None, [os.path.join(r"C:\m", f"{n}.mp3") for n in ("uno", "due", "tre", "quattro", "cinque")])
    pl = finestra.archivio.playlist[0]
    pl.nome = "Rock"
    _con_le_durate(finestra, pl.brani, [100.0, 200.0, 300.0, 400.0, 500.0])
    chiesti.clear()
    lettore = _in_corso_per_dove_sono(finestra, monkeypatch, pl, pl.brani[2], **{"posizione": 50.0, "durata": 299.0, **stato})
    monkeypatch.setattr(modulo, "datetime", types.SimpleNamespace(datetime=_Fermo, timedelta=datetime.timedelta))
    assert finestra._voce_che_suona() is None
    return pl, chiesti, lettore


def _durata_residua(finestra):
    _tasto(finestra, "'", maiuscolo=True)
    return _ultima(finestra)


def test_durata_residua_senza_niente_in_corso(finestra, suoni_annotati, sintesi_finta):
    niente = "Non sta suonando niente."
    assert _durata_residua(finestra) == niente and suoni_annotati[-1] == "niente_da_suonare"
    # Come F8, ma anche alla sintesi, interrompendo la voce, e al braille,
    # come in Dove sono (ritocco della 1.110.0).
    assert sintesi_finta.detti == [("nvda", niente)] and sintesi_finta.interrotti == [("nvda", niente)] and sintesi_finta.braille == [("nvda", niente)]
    # La coda ricorda il brano anche dopo lo stop: conta il motore, come per F8.
    finestra._aggiungi(None, [r"C:\m\a.mp3"])
    pl = finestra.archivio.playlist[0]
    finestra.coda.imposta(pl, pl.brani[0])
    assert _durata_residua(finestra) == niente and sintesi_finta.interrotti[-1] == ("nvda", niente)
    # Con la voce delle impostazioni su solo alla sintesi, la barra non la riceve.
    finestra.impostazioni["destinazione"] = "sintesi"
    braille = len(sintesi_finta.braille)
    assert _durata_residua(finestra) == niente and len(sintesi_finta.interrotti) == 3 and len(sintesi_finta.braille) == braille
    assert finestra._durata_residua_in_braille is None


def test_durata_residua_della_lista(finestra, monkeypatch, suoni_annotati, sintesi_finta):
    pl, chiesti, lettore = _cinque_brani(finestra, monkeypatch)
    finestra._seleziona(finestra.nodo_pc)
    voce, fuoco, righe = finestra._voce_corrente(), wx.Window.FindFocus(), len(finestra._righe)
    # Trascorsi i brani prima e il punto del terzo, mancanti il suo resto e i
    # brani dopo; la durata del brano che suona e' quella dello schedario.
    riga = "Mancano 19:10 di 25:00, trascorsi 5:50, 23.3% ascoltato, finisce verso le 16:01, brano 3 di 5, playlist Rock."
    assert _durata_residua(finestra) == riga and suoni_annotati[-1] == "durata_residua"
    assert len(finestra._righe) == righe + 1 and not chiesti
    assert sintesi_finta.detti == [("nvda", riga)] and sintesi_finta.braille == [("nvda", riga)]
    assert finestra._voce_corrente() == voce and wx.Window.FindFocus() == fuoco
    # In pausa niente ora di fine; ripremuto, il tasto riscrive la sua riga.
    lettore["in_pausa"] = True
    assert _durata_residua(finestra) == "Mancano 19:10 di 25:00, trascorsi 5:50, 23.3% ascoltato, in pausa, brano 3 di 5, playlist Rock."
    assert len(finestra._righe) == righe + 1
    # A un'altra velocita' anche il tempo vero di ascolto, e l'ora di fine con
    # lui: subito dopo il mancante, e il totale dopo, con in tutto.
    lettore.update(in_pausa=False, velocita=1.5)
    assert _durata_residua(finestra) == ("Mancano 19:10, alla velocità 1.5 sono 12:46, in tutto 25:00, trascorsi 5:50, 23.3% ascoltato, finisce verso le 15:54, "
        "brano 3 di 5, playlist Rock.")
    lettore["velocita"] = 1.0
    # I saltati non si contano e si dicono; i brani senza durata si dicono,
    # e lo schedario li legge.
    pl.brani[0].saltato = True
    finestra.schedario.schede.pop(pl.brani[4].percorso)
    assert _durata_residua(finestra) == ("Mancano 10:50 di 15:00, trascorsi 4:10, 27.8% ascoltato, finisce verso le 15:52, brano 3 di 5, playlist Rock, "
        "1 saltato escluso, 1 brano senza durata.")
    assert chiesti == [{pl.brani[4].percorso}]
    # I brani nascosti dal filtro non contano, e non sono esclusi.
    pl.filtro = "-quattro"
    assert _durata_residua(finestra) == ("Mancano 4:10 di 8:20, trascorsi 4:10, 50.0% ascoltato, finisce verso le 15:46, brano 3 di 4 col filtro, playlist Rock, "
        "1 saltato escluso, 1 brano senza durata.")


def test_durata_residua_segue_la_plancia(finestra, monkeypatch):
    """Decide la plancia: si contano le voci suonabili che si vedono, anche
    nell'altra playlist aperta dopo; il numero cambia aprendo e chiudendo i
    rami."""
    _schedario_annotato(finestra, monkeypatch)
    prima, seconda = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"), ("x.mp3", "y.mp3"))
    rock, jazz = finestra.archivio.playlist
    _con_le_durate(finestra, rock.brani + jazz.brani, [60.0, 120.0, 180.0, 240.0, 300.0])
    _in_corso_per_dove_sono(finestra, monkeypatch, rock, rock.brani[1], posizione=30.0)
    monkeypatch.setattr(modulo, "datetime", types.SimpleNamespace(datetime=_Fermo, timedelta=datetime.timedelta))
    assert _durata_residua(finestra) == (f"Mancano 13:30 di 15:00, trascorsi 1:30, 10.0% ascoltato, finisce verso le 15:55, brano 2 di 3, playlist {rock.nome}, "
        "con i rami aperti della plancia, 5 brani in tutto.")
    # Chiusa la seconda playlist, resta la prima.
    finestra.albero.Collapse(seconda)
    riga = f"Mancano 4:30 di 6:00, trascorsi 1:30, 25.0% ascoltato, finisce verso le 15:46, brano 2 di 3, playlist {rock.nome}."
    assert _durata_residua(finestra) == riga
    # Con la ripetizione della lista la plancia riparte dalla sua prima voce.
    finestra.impostazioni["ripetizione"] = "lista"
    assert _durata_residua(finestra) == (f"Mancano 4:30 di 6:00, trascorsi 1:30, 25.0% ascoltato, il giro finisce verso le 15:46, brano 2 di 3, playlist {rock.nome}, "
        "poi si riparte dalla prima voce della plancia.")
    # Chiusa anche la prima, decide la lista, con gli stessi numeri.
    finestra.albero.Collapse(prima)
    assert _durata_residua(finestra) == (f"Mancano 4:30 di 6:00, trascorsi 1:30, 25.0% ascoltato, il giro finisce verso le 15:46, brano 2 di 3, playlist {rock.nome}, "
        "poi la lista ricomincia.")
    # Una voce saltata che si vede non conta, e si dice.
    finestra.impostazioni["ripetizione"] = "spenta"
    finestra.albero.Expand(prima)
    finestra.albero.Expand(seconda)
    jazz.brani[0].saltato = True
    assert _durata_residua(finestra) == (f"Mancano 9:30 di 11:00, trascorsi 1:30, 13.6% ascoltato, finisce verso le 15:51, brano 2 di 3, playlist {rock.nome}, "
        "con i rami aperti della plancia, 4 brani in tutto, 1 saltato escluso.")


def test_durata_residua_senza_le_voci_sopra_la_lista(finestra, monkeypatch):
    """Decide la plancia, e sopra la lista che suona c'e' un'altra playlist
    aperta, come i Preferiti in cima: l'avanzamento va solo avanti, quindi
    il trascorso parte dalla prima voce della lista che suona, e le voci
    sopra non contano, nemmeno fra i saltati. Con la casuale, che pesca fra
    tutte le voci che si vedono, contano tutte."""
    _schedario_annotato(finestra, monkeypatch)
    _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"), ("x.mp3", "y.mp3"))
    rock, jazz = finestra.archivio.playlist
    _con_le_durate(finestra, rock.brani + jazz.brani, [3600.0, 3600.0, 3600.0, 60.0, 120.0])
    _in_corso_per_dove_sono(finestra, monkeypatch, jazz, jazz.brani[0], posizione=30.0)
    monkeypatch.setattr(modulo, "datetime", types.SimpleNamespace(datetime=_Fermo, timedelta=datetime.timedelta))
    assert _durata_residua(finestra) == f"Mancano 2:30 di 3:00, trascorsi 0:30, 16.7% ascoltato, finisce verso le 15:44, brano 1 di 2, playlist {jazz.nome}."
    _in_corso_per_dove_sono(finestra, monkeypatch, jazz, jazz.brani[1], posizione=30.0)
    rock.brani[0].saltato = True
    numeri = "Mancano 1:30 di 3:00, trascorsi 1:30, 50.0% ascoltato"
    assert _durata_residua(finestra) == f"{numeri}, finisce verso le 15:43, brano 2 di 2, playlist {jazz.nome}."
    # Con la ripetizione della lista le voci sopra tornano nel giro dopo.
    finestra.impostazioni["ripetizione"] = "lista"
    assert _durata_residua(finestra) == f"{numeri}, il giro finisce verso le 15:43, brano 2 di 2, playlist {jazz.nome}, poi si riparte dalla prima voce della plancia."
    finestra.impostazioni["ripetizione"] = "spenta"
    # La casuale pesca da tutte le voci che si vedono, anche quelle sopra.
    finestra.impostazioni.update(casuale=True, modello_casuale="una_volta")
    finestra._mazzo = {(id(jazz), id(jazz.brani[1]), None)}
    assert _durata_residua(finestra) == (f"Casuale: suonati 1 di 4, nel mazzo restano 2:02:30 di 2:03:00, trascorsi 0:30, 0.4% ascoltato, finisce verso le 17:44, "
        f"brano 2 di 2, playlist {jazz.nome}, con i rami aperti della plancia, 4 brani in tutto, 1 saltato escluso.")


def test_durata_residua_con_la_riproduzione_casuale(finestra, monkeypatch):
    pl, _chiesti, lettore = _cinque_brani(finestra, monkeypatch)
    finestra.impostazioni.update(casuale=True, modello_casuale="una_volta")
    # Usciti dal mazzo il primo, il quarto e il brano che suona.
    finestra._mazzo = {(id(pl), id(pl.brani[i]), None) for i in (0, 2, 3)}
    riga = "Casuale: suonati 3 di 5, nel mazzo restano 15:50 di 25:00, trascorsi 9:10, 36.7% ascoltato, finisce verso le 15:57, brano 3 di 5, playlist Rock."
    assert _durata_residua(finestra) == riga
    # Il mazzo che ricomincia, da solo o con la ripetizione della lista.
    finestra.impostazioni["modello_casuale"] = "a_giro"
    a_giro = riga.replace("finisce", "il giro finisce").replace("playlist Rock.", "playlist Rock, poi il mazzo si rimescola.")
    assert _durata_residua(finestra) == a_giro
    finestra.impostazioni.update(modello_casuale="una_volta", ripetizione="lista")
    assert _durata_residua(finestra) == a_giro
    finestra.impostazioni["ripetizione"] = "spenta"
    # Dopo Z l'avanzamento ripercorre prima la storia in avanti: il quarto,
    # gia' uscito, suonera' di nuovo, e conta fra quelli che restano.
    finestra._storia = [(pl, pl.brani[i], None) for i in (0, 2, 3)]
    finestra._nella_storia = 1
    assert _durata_residua(finestra) == ("Casuale: suonati 2 di 5, nel mazzo restano 22:30 di 25:00, trascorsi 2:30, 10.0% ascoltato, finisce verso le 16:04, "
        "brano 3 di 5, playlist Rock.")
    # A mazzo finito non si finisce con il brano che suona: prima la storia,
    # anche con un brano di un'altra playlist, che si aggiunge.
    finestra._aggiungi(None, [r"C:\m\altro.mp3"])
    altra = finestra.archivio.playlist[1]
    _con_le_durate(finestra, altra.brani, [60.0])
    finestra._mazzo = {(id(pl), id(b), None) for b in pl.brani}
    finestra._storia = [(pl, b, None) for b in pl.brani] + [(altra, altra.brani[0], None)]
    finestra._nella_storia = 2
    assert _durata_residua(finestra) == ("Casuale: suonati 3 di 5, nel mazzo restano 20:10 di 26:00, trascorsi 5:50, 22.4% ascoltato, finisce verso le 16:02, "
        "brano 3 di 5, playlist Rock.")
    # Senza la storia davanti: il mazzo e' finito, e la riga finisce con il brano.
    finestra._nella_storia = len(finestra._storia) - 1
    assert _durata_residua(finestra).startswith("Casuale: suonati 5 di 5, nel mazzo restano 4:10 di 25:00, trascorsi 20:50, 83.3% ascoltato, finisce verso le 15:46, ")
    finestra._storia, finestra._nella_storia = [], -1
    # Il mazzo decide anche nel loop A-B: finito, la musica si ferma, e non
    # si torna al punto A; a giro si rimescola.
    coda = finestra.coda
    coda.loop_playlist, coda.punto_a, coda.punto_b = pl, pl.brani[1], pl.brani[3]
    finestra._mazzo = {(id(pl), id(pl.brani[i]), None) for i in (1, 2, 3)}
    nel_loop = "Casuale: suonati 3 di 3, nel mazzo restano 4:10 di 15:00, trascorsi 10:50, 72.2% ascoltato, finisce verso le 15:46, brano 3 di 5, playlist Rock."
    assert _durata_residua(finestra) == nel_loop
    assert finestra._seguente_automatico() is None and finestra._mazzo_finito
    finestra.impostazioni["modello_casuale"] = "a_giro"
    assert _durata_residua(finestra) == nel_loop.replace("finisce", "il giro finisce").replace("playlist Rock.", "playlist Rock, poi il mazzo si rimescola.")
    coda.togli_loop()
    finestra._mazzo_finito = False
    # La casualita' totale non finisce mai: il resto del brano e il totale.
    finestra.impostazioni.update(modello_casuale="totale", ripetizione="spenta")
    lettore["velocita"] = 2.0
    assert _durata_residua(finestra) == "Del brano mancano 4:10, alla velocità 2 sono 2:05, in tutto 25:00, ordine casuale senza fine, brano 3 di 5, playlist Rock."
    # Senza la durata del brano che suona, lo dice.
    finestra.schedario.schede.pop(pl.brani[2].percorso)
    lettore.update(velocita=1.0, durata=None)
    assert _durata_residua(finestra).startswith("Del brano la durata non si sa, in tutto 20:50, ordine casuale senza fine, ")


def test_durata_residua_ripetizioni_loop_e_timer(finestra, monkeypatch):
    pl, _chiesti, lettore = _cinque_brani(finestra, monkeypatch)
    numeri = "Mancano 19:10 di 25:00, trascorsi 5:50, 23.3% ascoltato"
    finestra.impostazioni["ripetizione"] = "lista"
    assert _durata_residua(finestra) == f"{numeri}, il giro finisce verso le 16:01, brano 3 di 5, playlist Rock, poi la lista ricomincia."
    finestra.impostazioni["ripetizione"] = "brano"
    assert _durata_residua(finestra) == f"{numeri}, brano 3 di 5, playlist Rock, il brano si ripete: la lista non va avanti finché la ripetizione resta accesa."
    # Un brano saltato non si ripete.
    pl.brani[2].saltato = True
    assert _durata_residua(finestra) == f"{numeri}, finisce verso le 16:01, brano 3 di 5, playlist Rock."
    pl.brani[2].saltato = False
    finestra.impostazioni["ripetizione"] = "spenta"
    # Il loop A-B: dall'inizio di A alla fine di B, poi di nuovo ad A.
    coda = finestra.coda
    coda.loop_playlist, coda.punto_a, coda.punto_b = pl, pl.brani[1], pl.brani[3]
    assert _durata_residua(finestra) == ("Mancano 10:50 di 15:00, trascorsi 4:10, 27.8% ascoltato, il giro finisce verso le 15:52, brano 3 di 5, playlist Rock, "
        "poi si torna al punto A.")
    # Il brano fuori dal loop: dopo di lui tutto il loop.
    coda.punto_a, coda.punto_b = pl.brani[0], pl.brani[1]
    assert _durata_residua(finestra) == ("Mancano 9:10 di 10:00, trascorsi 0:50, 8.3% ascoltato, il giro finisce verso le 15:51, brano 3 di 5, playlist Rock, "
        "il brano è fuori dal loop: poi si va al punto A.")
    # A e B sullo stesso brano: si ripete lui; il solo punto A non conta.
    coda.punto_a = coda.punto_b = pl.brani[2]
    assert _durata_residua(finestra) == "Suona un brano solo: mancano 4:10, brano 3 di 5, playlist Rock, il brano si ripete."
    coda.punto_b = None
    assert _durata_residua(finestra) == f"{numeri}, finisce verso le 16:01, brano 3 di 5, playlist Rock."
    coda.togli_loop()
    # Il timer a minuti si dice solo se ferma la musica prima della fine.
    monkeypatch.setattr(finestra, "_adesso", lambda: 1000.0)
    finestra._timer_scade = 1600.0
    assert _durata_residua(finestra) == f"{numeri}, finisce verso le 16:01, brano 3 di 5, playlist Rock, ma il timer ferma la musica alle 15:52."
    lettore["in_pausa"] = True
    assert _durata_residua(finestra) == f"{numeri}, in pausa, brano 3 di 5, playlist Rock, il timer ferma la musica alle 15:52."
    lettore["in_pausa"] = False
    finestra._timer_scade = 3000.0
    assert _durata_residua(finestra) == f"{numeri}, finisce verso le 16:01, brano 3 di 5, playlist Rock."
    # Con un giro che ricomincia la musica non finisce: il timer si dice
    # sempre, e con il ma solo se scade dentro il giro.
    finestra.impostazioni["ripetizione"] = "lista"
    giro = f"{numeri}, il giro finisce verso le 16:01, brano 3 di 5, playlist Rock, poi la lista ricomincia"
    assert _durata_residua(finestra) == f"{giro}, il timer ferma la musica alle 16:15."
    finestra._timer_scade = 1600.0
    assert _durata_residua(finestra) == f"{giro}, ma il timer ferma la musica alle 15:52."
    finestra.impostazioni["ripetizione"] = "spenta"
    # Il timer alla fine del brano, e quello scaduto che sfuma, fermano tutto prima.
    finestra._timer_scade = None
    finestra._timer_a_fine_brano = True
    finestra.impostazioni["ripetizione"] = "lista"
    assert _durata_residua(finestra) == f"{numeri}, brano 3 di 5, playlist Rock, il timer ferma la musica alla fine di questo brano, verso le 15:46."
    finestra._timer_a_fine_brano = False
    finestra._inizio_della_sfumatura = 990.0
    assert _durata_residua(finestra) == f"{numeri}, brano 3 di 5, playlist Rock, il timer è scaduto, e la musica sta sfumando."
    finestra._inizio_della_sfumatura = None


def test_durata_residua_un_brano_solo_tolto_e_senza_durate(finestra, monkeypatch):
    from playlist import Playlist

    aperto = Playlist("file aperto", [Brano(r"C:\m\solo.mp3")], cartella="")
    chiesti = _schedario_annotato(finestra, monkeypatch)
    _con_le_durate(finestra, aperto.brani, [300.0])
    lettore = _in_corso_per_dove_sono(finestra, monkeypatch, aperto, aperto.brani[0], posizione=50.0, durata=None)
    monkeypatch.setattr(modulo, "datetime", types.SimpleNamespace(datetime=_Fermo, timedelta=datetime.timedelta))
    assert _durata_residua(finestra) == "Suona un brano solo: mancano 4:10, finisce verso le 15:46, file aperto."
    lettore["velocita"] = 1.25
    assert _durata_residua(finestra) == "Suona un brano solo: mancano 4:10, alla velocità 1.25 sono 3:20, finisce verso le 15:45, file aperto."
    lettore["velocita"] = 1.0
    # Se lo schedario non la sa, la durata del lettore, se credibile.
    finestra.schedario.schede.clear()
    assert _durata_residua(finestra) == "Suona un brano solo, e la sua durata non si sa, file aperto."
    assert chiesti[-1] == {r"C:\m\solo.mp3"}
    lettore["durata"] = 299.0
    assert _durata_residua(finestra) == "Suona un brano solo: mancano 4:09, finisce verso le 15:46, file aperto."
    lettore["durata"] = 9e9
    assert _durata_residua(finestra) == "Suona un brano solo, e la sua durata non si sa, file aperto."
    # Una fine che non e' oggi dice il giorno.
    _con_le_durate(finestra, aperto.brani, [40050.0])
    assert _durata_residua(finestra) == "Suona un brano solo: mancano 11:06:40, finisce verso le 02:48 di domani, file aperto."
    _con_le_durate(finestra, aperto.brani, [200050.0])
    assert _durata_residua(finestra) == "Suona un brano solo: mancano 55:33:20, finisce verso le 23:15 di sabato 3 ottobre 2026, file aperto."


def test_durata_residua_del_brano_tolto_e_delle_durate_ignote(finestra, monkeypatch):
    pl, chiesti, lettore = _cinque_brani(finestra, monkeypatch)
    # Il brano che suona, senza durata, si conta fra quelli senza durata.
    finestra.schedario.schede.pop(pl.brani[2].percorso)
    lettore["durata"] = None
    assert _durata_residua(finestra) == ("Mancano 15:00 di 20:50, trascorsi 5:50, 28.0% ascoltato, finisce verso le 15:57, brano 3 di 5, playlist Rock, "
        "1 brano senza durata.")
    assert chiesti == [{pl.brani[2].percorso}]
    # Nessuna durata nota: lo dice, e le chiede tutte.
    finestra.schedario.schede.clear()
    assert _durata_residua(finestra) == "Nessuna durata è nota, brano 3 di 5, playlist Rock."
    assert chiesti[-1] == {b.percorso for b in pl.brani}
    # Tolto dalla lista mentre suona: dopo di lui la Coda riparte dal primo.
    _con_le_durate(finestra, pl.brani, [100.0, 200.0, 300.0, 400.0, 500.0])
    pl.brani.remove(finestra.coda.corrente)
    assert _durata_residua(finestra) == ("Mancano 24:10 di 25:00, trascorsi 0:50, 3.3% ascoltato, finisce verso le 16:06, non è più nella playlist Rock, "
        "dopo si riparte dal primo brano.")


def test_durata_residua_dei_sid(finestra, monkeypatch):
    """Il sottobrano che suona conta con la durata del motore; gli altri SID
    con quella della scheda, o i secondi a cui il motore li ferma."""
    _schedario_annotato(finestra, monkeypatch)
    finestra._aggiungi(None, [r"C:\m\a.sid", r"C:\m\b.mp3", r"C:\m\c.sid"])
    pl = finestra.archivio.playlist[0]
    _con_le_durate(finestra, pl.brani, [None, 200.0, None])
    sid = {"dim": 1, "mod": 0, "tag": {}}
    finestra.schedario.schede[r"C:\m\a.sid"] = {**sid, "durata": 100.0, "sottobrani": 4, "durate_sid": [100.0, None, 120.0]}
    # Fuori dalla collezione HVSC: nessuna durata, e il motore lo ferma a 3:00.
    finestra.schedario.schede[r"C:\m\c.sid"] = {**sid, "durata": None, "sottobrani": 3, "durate_sid": None}
    assert [finestra._durata_nel_conto(Brano(r"C:\m\a.sid"), n) for n in (None, 1, 2, 3, 4)] == [100.0, 100.0, 180.0, 120.0, 180.0]
    assert finestra._durata_nel_conto(Brano(r"C:\m\a.sid", sottobrano=3)) == 120.0
    assert finestra._durata_nel_conto(Brano(r"C:\m\c.sid")) == 180.0
    # Un SID che non si legge non ha sottobrani nella scheda, ne' durata.
    finestra.schedario.schede[r"C:\m\d.sid"] = {**sid, "durata": None, "sottobrani": None, "durate_sid": None}
    assert finestra._durata_nel_conto(Brano(r"C:\m\d.sid")) is None
    # Suona il secondo sottobrano di a.sid, che il database dice di 2:05.
    monkeypatch.setattr(modulo.sottobrani, "durate", lambda percorso: [100.0, 125.0] if percorso == r"C:\m\a.sid" else None)
    _in_corso_per_dove_sono(finestra, monkeypatch, pl, pl.brani[0], posizione=25.0, durata=None)
    finestra.motore.sottobrano, finestra.motore.sottobrani = 2, 4
    monkeypatch.setattr(modulo, "datetime", types.SimpleNamespace(datetime=_Fermo, timedelta=datetime.timedelta))
    assert _durata_residua(finestra) == f"Mancano 8:00 di 8:25, trascorsi 0:25, 5.0% ascoltato, finisce verso le 15:50, brano 1 di 3, playlist {pl.nome}."


def test_durata_residua_dei_sid_nella_plancia(finestra, monkeypatch):
    """Decide la plancia, con un SID aperto: contano i suoi sottobrani che si
    vedono, nell'ordine in cui la plancia li suonera', e quello che suona e'
    il sottobrano del motore. Aperto, un SID saltato esclude i suoi
    sottobrani uno per uno, come la plancia li salta; chiuso, conta una
    volta. Il SID e' finto: le sue informazioni le danno sottobrani.info e
    sottobrani.durate sostituiti."""
    _schedario_annotato(finestra, monkeypatch)
    sid = r"C:\m\a.sid"
    monkeypatch.setattr(modulo.sottobrani, "info", lambda percorso: {"sottobrani": 4, "titoli": []} if percorso == sid else None)
    monkeypatch.setattr(modulo.sottobrani, "durate", lambda percorso: [100.0, 125.0, 150.0, 120.0] if percorso == sid else None)
    nodo, = _playlist_di_prova(finestra, ("a.sid", "b.mp3", "c.mp3"))
    pl = finestra.archivio.playlist[0]
    _con_le_durate(finestra, pl.brani[1:], [200.0, 300.0])
    finestra.schedario.schede[sid] = {"dim": 1, "mod": 0, "tag": {}, "durata": 100.0, "sottobrani": 4, "durate_sid": [100.0, 125.0, 150.0, 120.0]}
    voce_del_sid = _voce_di(finestra, nodo, "a.sid")
    finestra.albero.Expand(voce_del_sid)
    _in_corso_per_dove_sono(finestra, monkeypatch, pl, pl.brani[0], posizione=25.0, durata=None)
    finestra.motore.sottobrano, finestra.motore.sottobrani = 2, 4
    monkeypatch.setattr(modulo, "datetime", types.SimpleNamespace(datetime=_Fermo, timedelta=datetime.timedelta))
    prima, dopo, esclusi, plancia, fuori = finestra._campo_della_durata_residua(pl, pl.brani[0])
    assert [(b.nome_del_file, n) for _pl, b, n in prima] == [("a.sid", 1)]
    assert [(b.nome_del_file, n) for _pl, b, n in dopo] == [("a.sid", 3), ("a.sid", 4), ("b.mp3", None), ("c.mp3", None)]
    assert (esclusi, plancia, fuori) == (0, True, False)
    assert _durata_residua(finestra) == f"Mancano 14:30 di 16:35, trascorsi 2:05, 12.6% ascoltato, finisce verso le 15:56, brano 1 di 3, playlist {pl.nome}."
    # Suona b.mp3, e il SID e' saltato: aperto, i suoi quattro sottobrani
    # sono esclusi; chiuso, il SID conta una volta, come nella lista.
    _in_corso_per_dove_sono(finestra, monkeypatch, pl, pl.brani[1], posizione=50.0, durata=None)
    finestra.motore.sottobrano = finestra.motore.sottobrani = None
    pl.brani[0].saltato = True
    numeri = f"Mancano 7:30 di 8:20, trascorsi 0:50, 10.0% ascoltato, finisce verso le 15:49, brano 2 di 3, playlist {pl.nome}"
    assert _durata_residua(finestra) == f"{numeri}, 4 saltati esclusi."
    finestra.albero.Collapse(voce_del_sid)
    assert _durata_residua(finestra) == f"{numeri}, 1 saltato escluso."


def test_durata_residua_al_passaggio_della_dissolvenza(finestra, monkeypatch):
    """Il motore ha gia' il brano che entra, la coda e' ancora su quello che
    esce: conta quello del motore."""
    pl, _chiesti, _lettore = _cinque_brani(finestra, monkeypatch)
    finestra.motore._in_corso = pl.brani[3].percorso
    finestra._preparato = (pl, pl.brani[3], None)
    try:
        assert _durata_residua(finestra) == "Mancano 14:10 di 25:00, trascorsi 10:50, 43.3% ascoltato, finisce verso le 15:56, brano 4 di 5, playlist Rock."
    finally:
        finestra._preparato = None


def test_durata_residua_tasti_e_statistiche(finestra, monkeypatch, suoni_annotati):
    import statistiche

    _cinque_brani(finestra, monkeypatch)
    nomi = []
    monkeypatch.setattr(finestra._statistiche, "tasto", nomi.append)
    riga = "Mancano 19:10 di 25:00, trascorsi 5:50, 23.3% ascoltato, finisce verso le 16:01, brano 3 di 5, playlist Rock."
    # Maiuscolo con l'apostrofo puo' arrivare come apostrofo o come punto
    # interrogativo, con il Maiuscolo o senza: e' sempre lo stesso tasto.
    for carattere, maiuscolo in (("'", True), ("?", False), ("?", True)):
        assert _premi(finestra, carattere, maiuscolo) == riga and suoni_annotati[-1] == "durata_residua"
    assert nomi == ["Maiuscolo con apostrofo"] * 3
    assert finestra._comandi_dei_tasti()["Maiuscolo con apostrofo"] == "durata_residua"
    assert statistiche.DESCRIZIONI_DEI_COMANDI["durata_residua"] == "durata residua"
    assert statistiche.NOMI_DEGLI_EVENTI["durata_residua"] == "durata residua, con Maiuscolo e l'apostrofo"


def test_durata_residua_si_riscrive_anche_sulla_barra(finestra, monkeypatch, sintesi_finta):
    """Come Dove sono: sulla barra la riga nuova prende il posto della sua di
    prima, e non tocca quella di Dove sono. L'orologio della coda del braille
    e' fermo e le sue attese non scadono mai."""
    finestra._braille = modulo.GBsintesi.Coda(finestra._mostra_in_braille, lambda _secondi, _funzione: types.SimpleNamespace(Stop=lambda: None), lambda: 0.0)
    _pl, _chiesti, lettore = _cinque_brani(finestra, monkeypatch)
    finestra.impostazioni.update(destinazione="braille", celle_braille=20)
    _durata_residua(finestra)
    in_fila = finestra._braille.in_fila
    assert sintesi_finta.braille == [("nvda", "Mancano 19:10 di")] and in_fila > 0
    lettore["posizione"] = 51.0
    _durata_residua(finestra)
    assert sintesi_finta.braille[-1] == ("nvda", "Mancano 19:09 di") and finestra._braille.in_fila == in_fila
    # La riga di Dove sono va in fila dopo; la durata residua seguente toglie
    # solo la sua di prima, e sulla barra arriva Dove sono, che resta.
    _tasto(finestra, "'")
    con_dove_sono = finestra._braille.in_fila
    assert finestra._rapporto_in_braille is not None and con_dove_sono > in_fila
    lettore["posizione"] = 52.0
    riga = _durata_residua(finestra)
    assert sintesi_finta.braille[-1] == ("nvda", "0:51 di 4:59,") and finestra._braille.in_fila == con_dove_sono
    # Dopo lo stop anche la frase di F8 prende il posto della riga di prima,
    # in fila dopo Dove sono, che resta sulla barra: via i blocchi della riga,
    # dentro i due della frase, Non sta suonando e niente (ritocco della
    # 1.110.0).
    # Senza un brano corrente: con il brano fermo, dalla 1.116.3, la durata
    # residua lo ricarica in pausa (issue 39).
    finestra.motore._in_corso = None
    finestra.coda.imposta(None, None)
    assert _durata_residua(finestra) == "Non sta suonando niente."
    assert modulo.GBsintesi.blocchi("Non sta suonando niente.", 20) == ["Non sta suonando", "niente."]
    assert sintesi_finta.braille[-1] == ("nvda", "0:51 di 4:59,")
    assert finestra._braille.in_fila == con_dove_sono - len(modulo.GBsintesi.blocchi(riga, 20)) + 2


def test_durata_residua_interrompe_la_voce(finestra, monkeypatch, sintesi_finta):
    # Ritocco della 1.110.0: come Dove sono, la riga interrompe la voce che
    # sta parlando, anche la sua di prima; la voce di Windows le accodava. E
    # come in Dove sono la interrompe anche la frase di F8.
    _pl, _chiesti, lettore = _cinque_brani(finestra, monkeypatch)
    finestra.impostazioni["sintesi"] = "sapi5"
    prima = _durata_residua(finestra)
    lettore["posizione"] = 51.0
    dopo = _durata_residua(finestra)
    assert prima != dopo and sintesi_finta.interrotti == [("sapi5", prima), ("sapi5", dopo)]
    # Senza un brano corrente: con il brano fermo, dalla 1.116.3, la durata
    # residua lo ricarica in pausa (issue 39).
    finestra.motore._in_corso = None
    finestra.coda.imposta(None, None)
    assert _durata_residua(finestra) == "Non sta suonando niente."
    assert sintesi_finta.interrotti[2:] == [("sapi5", "Non sta suonando niente.")]



# L'importazione delle playlist di altri programmi (Gabriele, 20 ottobre 2026, 1.113.0).

class _FileScelti(_FileFinto):
    """Il dialogo dei file a selezione multipla, che risponde con piu' percorsi."""

    def GetPaths(self):
        return [str(p) for p in self.percorso]


@pytest.fixture
def cartella_visibile():
    """Una cartella accanto al progetto: le temporanee di Windows stanno sotto
    AppData, che e' nascosta."""
    import tempfile

    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) as radice:
        yield radice


def _importazione_subito(finestra, monkeypatch):
    """La lettura e il controllo dei file fatti subito, nel filo della prova,
    con il guasto che arriva come nel filo vero. Lo schedario non legge i
    file finti, che la sonda di libmpv terrebbe aperti mentre la cartella si
    cancella; i suoni non si aspettano, e le attese rimandate si annotano."""

    def subito(lavoro, al_termine, nome="", guasto=None):
        try:
            esito = lavoro()
        except Exception as errore:
            if guasto is None:
                raise
            esito = guasto(errore)
        al_termine(esito)

    monkeypatch.setattr(finestra, "_in_disparte", subito)
    monkeypatch.setattr(finestra.schedario, "chiedi", lambda _percorsi: None)
    monkeypatch.setattr(modulo.suoni, "attesa", lambda: 0.0)
    rimandate = []
    monkeypatch.setattr(modulo.wx, "CallLater", lambda ms, f, *a: rimandate.append((ms, f, a)))
    return rimandate


def _file(percorso, testo="", codifica="utf-8"):
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    with open(percorso, "w", encoding=codifica, newline="") as f:
        f.write(testo)
    return percorso


def test_il_ramo_playlist_ha_il_comando_importa_playlist(finestra, monkeypatch, suoni_annotati):
    finestra._comando_nuova_playlist()
    assert _etichette(finestra, finestra.nodo_playlist) == ["Playlist, brani: 0, totali: 0", "Nuova playlist", "Importa playlist"]
    assert [nome for nome, _azione in finestra._voci_del_menu({"tipo": "radice_playlist"})] == ["Nuova playlist", "Importa playlist", "Leggi i dettagli"]
    assert "Importa playlist" in modulo.TASTI_DEL_CONTESTO["radice_playlist"][1]
    # Il fuoco sul comando si ritrova quando il ramo si ricostruisce.
    finestra._seleziona(list(finestra._figli(finestra.nodo_playlist))[-1])
    finestra._popola_playlist()
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "Importa playlist"
    # Invio lo esegue: la finestra dei file, a selezione multipla; Annulla non importa niente.
    monkeypatch.setattr(modulo, "DialogoDiFile", _FileFinto(None))
    finestra._esegui_invio(types.SimpleNamespace(GetItem=finestra._voce_corrente))
    _genitore, titolo, opzioni = modulo.DialogoDiFile.aperture[0]
    assert titolo == "Importa playlist" and opzioni["style"] & wx.FD_MULTIPLE
    assert opzioni["wildcard"] == "Playlist (*.m3u;*.m3u8;*.pls)|*.m3u;*.m3u8;*.pls|Tutti i file (*.*)|*.*"
    assert _ultima(finestra) == "Nessuna playlist importata." and suoni_annotati[-2:] == ["domanda", "annullamento"]
    # Eliminata l'ultima playlist, il fuoco va su Nuova playlist, come prima.
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo: True)
    finestra._elimina_playlist(finestra.archivio.playlist[0])
    assert finestra.albero.GetItemText(finestra._voce_corrente()) == "Nuova playlist"


def test_importa_playlist_dal_comando(finestra, monkeypatch, suoni_annotati, cartella_visibile):
    import json

    _importazione_subito(finestra, monkeypatch)
    suonati = _finto_motore(finestra, monkeypatch)
    musica = os.path.join(cartella_visibile, "Musica")
    os.makedirs(os.path.join(musica, "Album"))
    for nome in ("uno.mp3", "due.flac"):
        _file(os.path.join(musica, nome))
    m3u = _file(os.path.join(musica, "Rock anni 80.m3u"), "#EXTM3U\n#EXTINF:10,Uno\nuno.mp3\nrtsp://radio.example/flusso\nmanca.mp3\nAlbum\ndue.flac\nuno.mp3\n")
    finestra._aggiungi(None, [os.path.join(musica, "due.flac")], nome="Rock anni 80")
    finestra._seleziona(finestra.nodo_preferiti)
    monkeypatch.setattr(modulo, "DialogoDiFile", _FileScelti([m3u, os.path.join(musica, "uno.mp3")]))
    finestra._comando_importa_playlist()
    # Un file che non e' una playlist lo si dice; la playlist prende il nome del file, con il numero se c'e' gia'.
    assert "uno.mp3: non è una playlist. MeTeOra importa i file m3u, m3u8 e pls." in [_senza_ora(r) for r in finestra._righe]
    pl = finestra.archivio.playlist[1]
    assert pl.nome == "Rock anni 80 2" and [b.percorso for b in pl.brani] == [os.path.join(musica, n) for n in ("uno.mp3", "due.flac", "uno.mp3")]
    assert pl.origine == {"percorso": m3u, "data": os.path.getmtime(m3u), "dimensione": os.path.getsize(m3u)}
    assert [_senza_ora(r) for r in finestra._righe[-4:]] == [
        f"Importata la playlist Rock anni 80 2: 3 brani, da {m3u}. Saltate 3 voci: 1 file che non c'è, 1 indirizzo in rete, 1 cartella.",
        "Saltata rtsp://radio.example/flusso: indirizzo in rete.",
        f"Saltata {os.path.join(musica, 'manca.mp3')}: file che non c'è.",
        f"Saltata {os.path.join(musica, 'Album')}: cartella.",
    ]
    assert suoni_annotati[-1] == "playlist_creata" and suonati == []
    # Dal comando si salva soltanto, e la selezione va sulla playlist nuova, come con Nuova playlist.
    assert finestra.albero.GetItemText(finestra._voce_corrente()).startswith("Rock anni 80 2, brani: 3")
    with open(finestra.archivio.percorso, encoding="utf-8") as f:
        assert json.load(f)["playlist"][1]["origine"]["percorso"] == m3u
    conti = finestra._statistiche.dati["conti"]
    assert conti["playlist_importate"] == 1 and conti["brani_importati"] == 3
    righe = modulo.statistiche.Pagina(finestra._statistiche, "", None, None, {}, {}, {}).le_playlist()
    assert "importate 1, da una selezione o dal menu 1," in righe[0] and righe[1].startswith("Playlist importate da un M3U o da un PLS: 1, con 3 brani;")
    # F11 sulla playlist dice da dove viene.
    _tasto(finestra, codice=wx.WXK_F11)
    assert f"Importata da {m3u}." in [_senza_ora(r) for r in finestra._righe[-8:]]


def test_una_playlist_gia_importata_si_riusa_o_si_rilegge(finestra, monkeypatch, suoni_annotati, cartella_visibile):
    _importazione_subito(finestra, monkeypatch)
    suonati = _finto_motore(finestra, monkeypatch)
    musica = os.path.join(cartella_visibile, "Musica")
    for nome in ("a.mp3", "b.mp3", "c.mp3"):
        _file(os.path.join(musica, nome))
    m3u = _file(os.path.join(musica, "Rock.m3u"), "a.mp3\nb.mp3\n")
    finestra._importa_le_playlist([m3u], "seleziona")
    pl, = finestra.archivio.playlist
    # Rinominata, con un filtro e un loop, arriva da Windows con il file com'era: si usa lei, e suona.
    pl.nome, pl.filtro = "Rock anni 80", "mp3"
    finestra.coda.loop_playlist, finestra.coda.punto_a = pl, pl.brani[0]
    finestra.apri_dall_esterno([m3u])
    finestra._apri_i_percorsi()
    assert finestra.archivio.playlist == [pl] and suonati == [("a.mp3", None)] and finestra.coda.playlist is pl
    assert f"La playlist Rock anni 80 viene già da {m3u}." in [_senza_ora(r) for r in finestra._righe[-3:]]
    assert suoni_annotati[-2:] == ["playlist_gia_importata", "file_aperto"]
    # Il file cambia: la domanda; No ed Esc tengono quella che c'e'.
    with open(m3u, "a", encoding="utf-8") as f:
        f.write("c.mp3\n")
    domande = []
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo: domande.append((domanda, titolo)) or False)
    finestra._importa_le_playlist([m3u], "seleziona")
    assert domande == [("Rock.m3u è cambiato dopo l'importazione. Rileggerlo, perdendo le modifiche fatte in MeTeOra?", "Importa playlist")]
    assert _ultima(finestra) == "La playlist Rock anni 80 resta com'è." and suoni_annotati[-1] == "annullamento" and len(pl.brani) == 2
    # Si': cambiano solo i brani, e il loop su di lei si toglie; il brano che suona continua, poi B riparte dal primo.
    # Il fuoco su uno dei brani di prima va sulla playlist.
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo)
    finestra._seleziona(next(finestra._figli(nodo)))
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo: True)
    finestra._importa_le_playlist([m3u])
    assert finestra._dati(finestra._voce_corrente())["playlist"] is pl and finestra._dati(finestra._voce_corrente())["tipo"] == "playlist"
    assert finestra.archivio.playlist == [pl] and (pl.nome, pl.filtro) == ("Rock anni 80", "mp3")
    assert [os.path.basename(b.percorso) for b in pl.brani] == ["a.mp3", "b.mp3", "c.mp3"] and finestra.coda.loop_playlist is None
    assert _ultima(finestra) == f"Riletta la playlist Rock anni 80: 3 brani, da {m3u}." and suoni_annotati[-1] == "playlist_riletta"
    assert pl.origine["dimensione"] == os.path.getsize(m3u) and pl.indice(finestra.coda.corrente) is None
    assert finestra.coda.successivo() is pl.brani[0]
    # Riletto un'altra volta, ora che e' com'era, non chiede piu'.
    finestra._importa_le_playlist([m3u])
    assert _ultima(finestra) == f"La playlist Rock anni 80 viene già da {m3u}."


def test_le_playlist_da_windows_e_da_apri_file(finestra, monkeypatch, suoni_annotati, cartella_visibile):
    _importazione_subito(finestra, monkeypatch)
    suonati = _finto_motore(finestra, monkeypatch)
    musica = os.path.join(cartella_visibile, "Musica")
    a, b = _file(os.path.join(musica, "a.mp3")), _file(os.path.join(musica, "b.mp3"))
    uno = _file(os.path.join(musica, "uno.m3u8"), "\ufeffa.mp3\n")
    due = _file(os.path.join(musica, "due.pls"), "[playlist]\nFile1=b.mp3\nNumberOfEntries=1\n")
    finestra._seleziona(finestra.nodo_preferiti)
    # Arrivate insieme si importano una per una, e suona la prima; la selezione non si sposta.
    finestra.apri_dall_esterno([uno, due])
    finestra._apri_i_percorsi()
    assert [p.nome for p in finestra.archivio.playlist] == ["uno", "due"]
    assert suonati == [("a.mp3", None)] and finestra.coda.playlist is finestra.archivio.playlist[0]
    assert finestra._voce_corrente() == finestra.nodo_preferiti
    # Con altri file suonano quelli, come file aperti, e la playlist si importa soltanto.
    tre = _file(os.path.join(musica, "tre.m3u"), "a.mp3\n")
    finestra.apri_dall_esterno([tre, b])
    finestra._apri_i_percorsi()
    assert suonati[-1] == ("b.mp3", None) and len(suonati) == 2 and finestra.coda.playlist.nome == "file aperto"
    assert finestra.archivio.playlist[-1].nome == "tre"
    # Apri file ha il filtro delle playlist, e una playlist scelta li' si importa e suona.
    quattro = _file(os.path.join(musica, "quattro.m3u"), f"{a}\n")
    monkeypatch.setattr(modulo, "DialogoDiFile", _FileFinto(quattro))
    finestra._comando_apri_file()
    filtri = modulo.DialogoDiFile.aperture[0][2]["wildcard"].split("|")
    assert "*.m3u;*.m3u8" in filtri[1] and "*.mp3" in filtri[1] and filtri[2:] == ["Playlist (*.m3u;*.m3u8;*.pls)", "*.m3u;*.m3u8;*.pls", "Tutti i file (*.*)", "*.*"]
    assert finestra.archivio.playlist[-1].nome == "quattro" and suonati[-1] == ("a.mp3", None) and finestra.coda.playlist is finestra.archivio.playlist[-1]
    # Una playlist che non c'e' piu' resta fra i file che MeTeOra non suona.
    finestra.apri_dall_esterno([os.path.join(musica, "sparita.m3u")])
    finestra._apri_i_percorsi()
    assert _ultima(finestra) == "Niente da suonare in quello che arriva da Windows."


def test_le_playlist_senza_niente_da_importare(finestra, monkeypatch, suoni_annotati, cartella_visibile):
    _importazione_subito(finestra, monkeypatch)
    radio = _file(os.path.join(cartella_visibile, "radio.m3u"), "#EXTM3U\nrtsp://a.example/1\nmms://b.example/2\n")
    finestra._importa_le_playlist([radio])
    assert finestra.archivio.playlist == [] and suoni_annotati[-1] == "niente_da_suonare"
    assert [_senza_ora(r) for r in finestra._righe[-3:]] == ["Niente da importare da radio.m3u. Saltate 2 voci: indirizzi in rete.",
        "Saltata rtsp://a.example/1: indirizzo in rete.", "Saltata mms://b.example/2: indirizzo in rete."]
    vuota = _file(os.path.join(cartella_visibile, "vuota.m3u"), "#EXTM3U\n")
    finestra._importa_le_playlist([vuota])
    assert _ultima(finestra) == "Niente da importare da vuota.m3u: non ha nessuna voce."
    gioco = _file(os.path.join(cartella_visibile, "gioco.m3u"), "gioco.nsf::NSF,1,Titolo,2:30\n", "cp1252")
    finestra._importa_le_playlist([gioco])
    assert _ultima(finestra) == "Niente da importare da gioco.m3u: è la lista dei brani di gioco.nsf, che MeTeOra usa già da sola quando suona gioco.nsf."
    finestra._importa_le_playlist([os.path.join(cartella_visibile, "sparita.m3u")])
    assert _ultima(finestra).startswith("Non riesco a leggere sparita.m3u: ") and suoni_annotati[-1] == "errore"
    # Un guasto del controllo lo dice la console, e la coda va avanti con la seguente.
    _file(os.path.join(cartella_visibile, "a.mp3"))
    buona = _file(os.path.join(cartella_visibile, "buona.m3u"), "a.mp3\n")

    def guasto(*_a, **_k):
        raise RuntimeError("disco in fiamme")

    monkeypatch.setattr(modulo.pulizia, "controlla", guasto)
    finestra._importa_le_playlist([buona, radio])
    assert "Non riesco a controllare i file di buona.m3u: RuntimeError: disco in fiamme" in [_senza_ora(r) for r in finestra._righe]
    assert _ultima(finestra) == "Saltata mms://b.example/2: indirizzo in rete." and finestra.archivio.playlist == []
    assert finestra._importazione is None and finestra._da_importare == []


def test_il_resoconto_e_le_radici_che_non_rispondono(finestra, monkeypatch, suoni_annotati, cartella_visibile):
    # Come la pulizia: le voci di una radice che non risponde restano, senza
    # controllo; la console elenca fino a venti voci saltate.
    _importazione_subito(finestra, monkeypatch)
    a = _file(os.path.join(cartella_visibile, "a.mp3"))
    m3u = _file(os.path.join(cartella_visibile, "Misto.m3u"), "\n".join(["a.mp3", r"F:\lontano\b.mp3", r"F:\lontano\c.mp3", *[f"rtsp://radio/{n}" for n in range(25)]]))
    controllati = []

    def controlla(percorsi, fermo=None, cedi=None):
        controllati.append((list(percorsi), cedi))
        return {"mancanti": set(), "saltate": {"F:": 2}, "nomi_veri": {}, "controllati": 1}

    monkeypatch.setattr(modulo.pulizia, "controlla", controlla)
    finestra._seleziona(finestra.nodo_preferiti)
    finestra._importa_le_playlist([m3u])
    assert controllati == [([a, r"F:\lontano\b.mp3", r"F:\lontano\c.mp3"], finestra._cedi)]
    assert len(finestra.archivio.playlist[0].brani) == 3 and finestra._voce_corrente() == finestra.nodo_preferiti
    righe = [_senza_ora(r) for r in finestra._righe[-22:]]
    assert righe[0] == f"Importata la playlist Misto: 3 brani, da {m3u}. Saltate 25 voci: indirizzi in rete. Tenute senza controllo 2 voci di F:, che non risponde."
    assert righe[1] == "Saltata rtsp://radio/0: indirizzo in rete." and righe[20] == "Saltata rtsp://radio/19: indirizzo in rete."
    assert righe[21] == "E altre 5 voci saltate." and re.search(r" \d\d:\d\d$", finestra._righe[-1]) and not re.search(r" \d\d:\d\d$", finestra._righe[-2])


def test_le_frasi_del_resoconto():
    voce = modulo.importazione.Voce
    assert modulo.frase_delle_saltate([voce("x", r"E:\x.mp3", "mancante")]) == "Saltata 1 voce: file che non c'è."
    assert modulo.frase_delle_saltate([voce("x", None, "indirizzo"), voce("y", r"E:\y", "cartella"), voce("z", None, "indirizzo")]) == (
        "Saltate 3 voci: 2 indirizzi in rete, 1 cartella.")
    assert modulo.righe_delle_saltate([voce(str(n), None, "indirizzo") for n in range(21)])[-1] == "E un'altra voce saltata."
    assert modulo.frase_delle_tenute({"F:": 1}) == "Tenuta senza controllo 1 voce di F:, che non risponde."
    assert modulo.frase_delle_tenute({"G:": 2, "F:": 1, "\\\\nas\\musica": 3}) == (
        "Tenute senza controllo 6 voci di F:, G: e \\\\nas\\musica, che non rispondono.")


def test_l_importazione_aspetta_la_fine_dei_dialoghi(finestra, monkeypatch, cartella_visibile):
    rimandate = _importazione_subito(finestra, monkeypatch)
    _file(os.path.join(cartella_visibile, "a.mp3"))
    m3u = _file(os.path.join(cartella_visibile, "Rock.m3u"), "a.mp3\n")
    monkeypatch.setattr(modulo, "_finestra_abilitata", lambda _h: 0)
    finestra._importa_le_playlist([m3u])
    assert finestra.archivio.playlist == []
    attese = [(f, a) for ms, f, a in rimandate if ms == 500]
    assert len(attese) == 1
    # Il file e' gia' letto: chi avvisa che la lettura tarda non scrive
    # niente, anche se l'esito aspetta ancora la fine del dialogo.
    righe = list(finestra._righe)
    for funzione, argomenti in [(f, a) for ms, f, a in rimandate if ms == 800]:
        funzione(*argomenti)
    assert finestra._righe == righe
    # Un'altra playlist arrivata intanto aspetta la sua volta.
    finestra._importa_le_playlist([m3u])
    assert len(finestra._da_importare) == 1
    monkeypatch.setattr(modulo, "_finestra_abilitata", lambda _h: 1)
    funzione, argomenti = attese[0]
    funzione(*argomenti)
    assert len(finestra.archivio.playlist) == 1 and _ultima(finestra) == f"La playlist Rock viene già da {m3u}."
    assert finestra._importazione is None and finestra._da_importare == []


def test_l_importazione_lunga_lo_dice_e_chi_aspetta_anche(finestra, monkeypatch, cartella_visibile):
    # Su una condivisione lenta lettura e controllo tardano: dopo un attimo
    # la console lo dice, e lo dice anche per la playlist rimasta in coda.
    rimandate = _importazione_subito(finestra, monkeypatch)
    in_corso = []
    monkeypatch.setattr(finestra, "_in_disparte", lambda lavoro, al_termine, nome="", guasto=None: in_corso.append((lavoro, al_termine)))

    def scaduti():
        # Le attese di 800 millisecondi chieste fin qui, tolte ed eseguite.
        for voce in [v for v in rimandate if v[0] == 800]:
            rimandate.remove(voce)
            voce[1](*voce[2])

    def finito():
        lavoro, al_termine = in_corso.pop(0)
        al_termine(lavoro())

    _file(os.path.join(cartella_visibile, "a.mp3"))
    rock = _file(os.path.join(cartella_visibile, "Rock.m3u"), "a.mp3\n")
    pop = _file(os.path.join(cartella_visibile, "Pop.m3u"), "a.mp3\n")
    finestra._importa_le_playlist([rock])
    scaduti()
    assert _ultima(finestra) == "Leggo Rock.m3u: ci vuole qualche secondo."
    finestra._importa_le_playlist([pop])
    scaduti()
    assert _ultima(finestra) == "Pop.m3u aspetta che finisca l'importazione di Rock.m3u."
    # Il file e' letto: ora tarda il controllo.
    finito()
    scaduti()
    assert _ultima(finestra) == "Controllo i file di Rock.m3u: ci vuole qualche secondo."
    finito()
    assert [p.nome for p in finestra.archivio.playlist] == ["Rock"]
    # Poi tocca a Pop.m3u, che finisce in fretta: nessun avviso.
    finito()
    finito()
    righe = list(finestra._righe)
    scaduti()
    assert finestra._righe == righe and [p.nome for p in finestra.archivio.playlist] == ["Rock", "Pop"]
    assert finestra._importazione is None and in_corso == []
    # Piu' playlist in coda insieme si dicono con la prima.
    finestra._importa_le_playlist([rock])
    finestra._importa_le_playlist([pop, rock, pop])
    scaduti()
    assert _ultima(finestra) == "Pop.m3u e altre 2 playlist aspettano che finisca l'importazione di Rock.m3u."


def test_la_rilettura_senza_niente_da_rileggere(finestra, monkeypatch, suoni_annotati, cartella_visibile):
    # Si' alla domanda, ma nel file cambiato non c'e' niente da importare:
    # la playlist resta com'e', e si va avanti come con No.
    _importazione_subito(finestra, monkeypatch)
    suonati = _finto_motore(finestra, monkeypatch)
    musica = os.path.join(cartella_visibile, "Musica")
    _file(os.path.join(musica, "a.mp3"))
    m3u = _file(os.path.join(musica, "Rock.m3u"), "a.mp3\n")
    finestra._importa_le_playlist([m3u])
    pl, = finestra.archivio.playlist
    brani = list(pl.brani)
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo: True)
    # Svuotato: arrivato da Windows, suona quella che c'e'.
    _file(m3u, "#EXTM3U\n")
    finestra.apri_dall_esterno([m3u])
    finestra._apri_i_percorsi()
    assert "Niente da rileggere da Rock.m3u: non ha nessuna voce, e la playlist Rock resta com'è." in [_senza_ora(r) for r in finestra._righe[-3:]]
    assert pl.brani == brani and suonati == [("a.mp3", None)] and finestra.coda.playlist is pl
    assert suoni_annotati[-2:] == ["niente_da_suonare", "file_aperto"]
    # Voci tutte saltate: dal comando, la selezione va su di lei.
    _file(m3u, "rtsp://radio/x\nmanca.mp3\n")
    finestra._seleziona(finestra.nodo_preferiti)
    finestra._importa_le_playlist([m3u], "seleziona")
    assert [_senza_ora(r) for r in finestra._righe[-3:]] == [
        "Niente da rileggere da Rock.m3u: la playlist Rock resta com'è. Saltate 2 voci: 1 file che non c'è, 1 indirizzo in rete.",
        "Saltata rtsp://radio/x: indirizzo in rete.", f"Saltata {os.path.join(musica, 'manca.mp3')}: file che non c'è."]
    assert pl.brani == brani and finestra._dati(finestra._voce_corrente())["playlist"] is pl
    assert finestra._importazione is None and finestra._da_importare == []
    # Eliminata mentre si controllano i file: si importa da capo.
    _file(m3u, "a.mp3\na.mp3\n")

    def controlla(percorsi, fermo=None, cedi=None):
        finestra._elimina_playlist(pl)
        return {"mancanti": set(), "saltate": {}, "nomi_veri": {}, "controllati": 1}

    monkeypatch.setattr(modulo.pulizia, "controlla", controlla)
    finestra._importa_le_playlist([m3u])
    nuova, = finestra.archivio.playlist
    assert nuova is not pl and nuova.nome == "Rock" and len(nuova.brani) == 2 and nuova.origine["dimensione"] == os.path.getsize(m3u)
    assert _ultima(finestra) == f"Importata la playlist Rock: 2 brani, da {m3u}." and suoni_annotati[-1] == "playlist_creata"


def test_importa_playlist_con_due_playlist_seleziona_la_prima(finestra, monkeypatch, cartella_visibile):
    _importazione_subito(finestra, monkeypatch)
    _file(os.path.join(cartella_visibile, "a.mp3"))
    uno = _file(os.path.join(cartella_visibile, "Uno.m3u"), "a.mp3\n")
    due = _file(os.path.join(cartella_visibile, "Due.pls"), "[playlist]\nFile1=a.mp3\nFile2=a.mp3\n")
    finestra._seleziona(finestra.nodo_preferiti)
    monkeypatch.setattr(modulo, "DialogoDiFile", _FileScelti([uno, due]))
    finestra._comando_importa_playlist()
    assert [(p.nome, len(p.brani)) for p in finestra.archivio.playlist] == [("Uno", 1), ("Due", 2)]
    assert finestra._dati(finestra._voce_corrente())["playlist"] is finestra.archivio.playlist[0]
    assert finestra.albero.GetItemText(finestra._voce_corrente()).startswith("Uno, brani: 1")


# L'etichetta di un file delle console con un sottobrano senza durata (issue 24).


def test_file_delle_console_con_un_sottobrano_senza_durata(finestra, monkeypatch):
    # libgme puo' non sapere la durata di un sottobrano: la plancia somma
    # quelle note e dice a parte quanti ne restano senza, come per le
    # cartelle, invece di cadere con la somma di un None. Il file non c'e':
    # le sue informazioni prendono il posto di quelle di libgme. Dalla
    # 3.31.99 la memoria di chip e' legata a dimensione e data del file, che
    # qui non c'e' (rilievo R107).
    import chip

    gioco = os.path.join(r"C:\m", "gioco.nsf")
    durate = [150.0, 120.0, None, 240.0, 240.0]
    sue = {"sottobrani": 5, "iniziale": 1, "durate": durate, "titoli": [""] * 5, "titolo": "Gioco", "autore": "", "copyright": "", "sistema": ""}
    vera = chip.info
    monkeypatch.setattr(chip, "info", lambda percorso: sue if percorso == gioco else vera(percorso))
    pl = _playlist_con_le_schede(finestra, "Console", [("gioco.nsf", {"durata": 150.0, "sottobrani": 5, "durate_sid": durate})])
    finestra.albero.Expand(finestra.nodo_playlist)
    nodo = finestra._nodo_della_playlist(pl)
    finestra.albero.Expand(nodo)
    assert _etichette(finestra, nodo) == ["gioco.nsf, 5 sottobrani, 12:30 in tutto, 1 senza durata"]
    # Con tutte le durate, il totale e basta.
    finestra.schedario.schede[gioco]["durate_sid"] = [150.0, 120.0, 30.0, 240.0, 240.0]
    finestra._aggiorna_etichette()
    assert _etichette(finestra, nodo) == ["gioco.nsf, 5 sottobrani, 13:00 in tutto"]


def test_file_delle_console_senza_durate_da_libgme(finestra, tmp_path):
    # Tutta la catena: libgme, lo schedario e la plancia. Un .m3u che nomina
    # brani che il file non ha li lascia senza durata; se li nomina tutti
    # cosi', la scheda c'e' lo stesso, e resta il numero dei sottobrani.
    import chip

    if not chip.presente():
        pytest.skip("manca lib/libgme.dll: la mette strumenti/prepara_ambiente.py")
    from test_chip import nsf_di_prova

    cartella = tmp_path / "nes"
    cartella.mkdir()
    nsf_di_prova(cartella / "misto.nsf")
    (cartella / "misto.m3u").write_text("misto.nsf::NSF,1,,1:05,,\nmisto.nsf::NSF,7,,0:42,,\nmisto.nsf::NSF,2,,0:30,,\n", encoding="cp1252")
    nsf_di_prova(cartella / "fuori.nsf")
    (cartella / "fuori.m3u").write_text("fuori.nsf::NSF,7,,1:05,,\nfuori.nsf::NSF,8,,0:42,,\n", encoding="cp1252")
    finestra.albero.Expand(finestra.nodo_pc)
    nodo = finestra.albero.AppendItem(finestra.nodo_pc, "nes", data={"tipo": "cartella", "percorso": str(cartella), "caricato": False})
    finestra.albero.SetItemHasChildren(nodo, True)
    finestra.albero.Expand(nodo)
    finestra.schedario.aspetta()
    finestra._aggiorna_etichette()
    assert _etichette(finestra, nodo) == ["fuori.nsf, 2 sottobrani", "misto.nsf, 3 sottobrani, 1:51 in tutto, 1 senza durata"]
    assert finestra.schedario.scheda(str(cartella / "fuori.nsf"))["durate_sid"] == [None, None]


def test_il_carattere_del_tasto(finestra):
    # Issue 38 (2.0.0): le lettere dal codice del tasto, anche quando con Ctrl
    # arriva il carattere di controllo; i segni del Maiuscolo come il loro tasto.
    def tasto(codice, unicode, ctrl=False, maiuscolo=False):
        evento = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
        evento.SetKeyCode(codice)
        evento.SetUnicodeKey(unicode)
        evento.SetControlDown(ctrl)
        evento.SetShiftDown(maiuscolo)
        return modulo.carattere_del_tasto(evento)

    assert tasto(ord("A"), 1, ctrl=True) == ("a", wx.MOD_CONTROL)
    assert tasto(wx.WXK_RETURN, 13, ctrl=True) is None
    assert tasto(ord("\\"), 0x1C, ctrl=True) == ("\\", wx.MOD_CONTROL)
    assert tasto(ord("?"), ord("?"), maiuscolo=True) == ("'", wx.MOD_SHIFT)
    assert tasto(ord(":"), ord(":")) == (".", wx.MOD_SHIFT)
    assert modulo.nome_del_carattere("a", modulo.CTRL_MAIUSCOLO) == "Ctrl e Maiuscolo con A"
    assert modulo.nome_del_carattere(",", modulo.CTRL_ALT) == "Ctrl e Alt con virgola"


def test_i_tasti_da_soli_riportano_con_i_limiti(finestra, suoni_annotati):
    # Issue 38 (2.0.0): il tasto da solo dice il valore con i limiti, senza
    # suono; Alt va al massimo e Ctrl con Alt al minimo.
    suonati = len(suoni_annotati)
    assert _premi(finestra, "a") == "Velocità 1, la normale, da 0.5 a 2."
    assert _premi(finestra, "f") == "Tono 0 semitoni, il normale, da -12 semitoni a +12 semitoni."
    assert _premi(finestra, "u") == "Banda 1 di 7, 60 Hz: 0 dB."
    assert _premi(finestra, "o") == "Banda 1, 60 Hz: 0 dB, da -12 dB a +12 dB."
    assert _premi(finestra, "p") == "Equalizzatore piatto: tutte le 7 bande a 0 dB."
    assert _premi(finestra, ".") == "Passo del volume 5, da 1 a 50; il predefinito è 5."
    assert _premi(finestra, "e") == "Salto indietro di 10 secondi, avanti di 10 secondi; da 0.1 secondi in su, e il predefinito è di 10 secondi."
    assert _premi(finestra, "s") == f"Adesso non c'è un timer. Il timer va da 1 a {modulo.valori.TIMER_MASSIMO} minuti, o alla fine del brano."
    assert _premi(finestra, "n").startswith("Riproduzione casuale spenta")
    assert len(suoni_annotati) == suonati
    assert _premi(finestra, "a", alt=True) == "Velocità 2."
    assert _premi(finestra, "a", ctrl=True, alt=True) == "Velocità 0.5."
    assert _premi(finestra, "f", alt=True) == "Tono +12 semitoni."
    assert _premi(finestra, "f", ctrl=True, alt=True) == "Tono -12 semitoni."
    assert _premi(finestra, "u", alt=True) == "Banda 7, 12000 Hz: 0 dB."
    assert _premi(finestra, "o", alt=True) == "Banda 7, 12000 Hz: +12 dB."
    assert _premi(finestra, "o", ctrl=True, alt=True) == "Banda 7, 12000 Hz: -12 dB."
    assert _premi(finestra, "p").startswith("Equalizzatore: 60 Hz 0 dB, 150 Hz 0 dB,")
    assert _premi(finestra, "u", ctrl=True, alt=True) == "Banda 1, 60 Hz: 0 dB."
    # Il passo del volume con il punto.
    assert _premi(finestra, ".", maiuscolo=True) == "Passo del volume 6: Ctrl con M e Maiuscolo con M cambiano il volume di 6."
    assert _premi(finestra, ".", alt=True) == "Passo del volume 50: Ctrl con M e Maiuscolo con M cambiano il volume di 50."
    assert _premi(finestra, ".", maiuscolo=True) == "Passo del volume già al massimo, 50."
    assert _premi(finestra, ".", ctrl=True, maiuscolo=True) == "Passo del volume 5: Ctrl con M e Maiuscolo con M cambiano il volume di 5."
    assert _premi(finestra, ".", ctrl=True, alt=True) == "Passo del volume 1: Ctrl con M e Maiuscolo con M cambiano il volume di 1."
    # I passi dei salti tornano ai predefiniti.
    finestra.impostazioni["passo_avanti"] = 3.0
    assert _premi(finestra, "e", ctrl=True, maiuscolo=True) == "I salti indietro e avanti sono di nuovo di 10 secondi."
    assert finestra.impostazioni["passo_avanti"] == 10.0
    # Il timer: Alt alla fine del brano, Ctrl lo toglie.
    assert _premi(finestra, "s", alt=True) == "Timer impostato: la riproduzione si ferma alla fine del brano."
    assert _premi(finestra, "s").startswith("Adesso la ferma alla fine del brano.")
    assert _premi(finestra, "s", ctrl=True) == "Timer tolto." and suoni_annotati[-1] == "timer_tolto"
    assert _premi(finestra, "s", ctrl=True) == "Non c'era un timer da togliere."


def test_y_e_r_dicono_i_marker_e_alt_va_all_ultimo(finestra, tmp_path, suoni_annotati):
    # Issue 38 (2.0.0): Y dice il marker su cui si e' o quello prima, Alt con Y
    # va all'ultimo e Ctrl e Alt con Y al primo; R conta i marker prima e dopo.
    _brano_con_marker(finestra, tmp_path, [1.0, 2.0, 4.0])
    _in_pausa_a(finestra, 0.5)
    assert _premi(finestra, "y") == "Prima di qui non ci sono marker; il brano ne ha 3, il primo è M1, 0:01."
    assert _premi(finestra, "t", alt=True) == "Il brano ha 3 marker: 0 prima di qui e 3 dopo."
    assert _premi(finestra, "y", alt=True) == "M3, 0:04."
    assert suoni_annotati[-1] == "marker_avanti"
    assert _aspetta(lambda: abs((finestra.motore.posizione or -1) - 4.0) < 0.002)
    assert _premi(finestra, "y") == "Marker 3 di 3, M3, 0:04: ci sei sopra."
    assert _premi(finestra, "t", alt=True) == "Il brano ha 3 marker: 2 prima di qui e 0 dopo, e sei su uno."
    assert _premi(finestra, "y", ctrl=True, alt=True) == "M1, 0:01."
    _in_pausa_a(finestra, 3.0)
    assert _premi(finestra, "y") == "Marker 2 di 3, M2, 0:02: il più vicino prima di qui."


def test_q_dice_il_punto_e_va_alla_fine_e_all_inizio(finestra, monkeypatch):
    # Issue 38 (2.0.0): Q dice il punto del brano; Alt con Q gli ultimi
    # secondi, un salto avanti prima della fine; Ctrl e Alt con Q l'inizio.
    salti = []
    stato = {"posizione": 30.0}
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda _self: r"C:\m\a.mp3"))
    monkeypatch.setattr(type(finestra.motore), "posizione", property(lambda _self: stato["posizione"]))
    monkeypatch.setattr(type(finestra.motore), "durata", property(lambda _self: 180.0))
    monkeypatch.setattr(finestra.motore, "salta", lambda secondi: salti.append(secondi) or stato.update(posizione=stato["posizione"] + secondi))
    finestra.coda.imposta(None, Brano(r"C:\m\a.mp3"))
    assert _premi(finestra, "q") == "0:30 di 3:00, mancano 2:30."
    assert _premi(finestra, "q", alt=True) == "Avanti a 2:50 di 3:00."
    assert _premi(finestra, "q", ctrl=True, alt=True) == "Indietro a 0:00 di 3:00."
    assert salti == [140.0, -170.0]


def test_alt_q_dentro_gli_ultimi_secondi_suona_l_indietro(finestra, monkeypatch, suoni_annotati):
    # Rilievo R69: gia' dentro gli ultimi secondi Alt con Q torna indietro, e
    # il suono e' quello dell'indietro, come le parole.
    stato = {"posizione": 175.0}
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda _self: r"C:\m\a.mp3"))
    monkeypatch.setattr(type(finestra.motore), "posizione", property(lambda _self: stato["posizione"]))
    monkeypatch.setattr(type(finestra.motore), "durata", property(lambda _self: 180.0))
    monkeypatch.setattr(finestra.motore, "salta", lambda secondi: stato.update(posizione=stato["posizione"] + secondi))
    finestra.coda.imposta(None, Brano(r"C:\m\a.mp3"))
    assert _premi(finestra, "q", alt=True) == "Indietro a 2:50 di 3:00."
    assert suoni_annotati[-1] == "indietro"


def test_la_voce_lingua(finestra, monkeypatch, suoni_annotati):
    """La voce Lingua della 3.0.0: con il solo italiano la lista con lui, e
    la scelta lo dice; con piu' lingue la lista, e la scelta vale dal riavvio."""
    import lingua

    lista = _ListaFinta()
    monkeypatch.setattr(lingua, "lingue", lambda: ["it"])
    monkeypatch.setattr(lingua, "prossima", None)
    assert finestra._riga_dell_impostazione("lingua") == "Lingua: italiano"
    # Con una lingua sola la lista si apre lo stesso, senza il suono del rifiuto (3.3.1).
    sola = _SceltaFinta(0)
    monkeypatch.setattr(modulo, "FinestraScelta", sola)
    finestra._cambia_impostazione("lingua", lista)
    assert sola.aperture == [("Lingua", ["italiano, codice it"], 0)] and suoni_annotati[-1] == "impostazione_cambiata"
    assert _ultima(finestra) == ("La lingua resta italiano: per ora MeTeOra parla solo questa, e le altre lingue arrivano con le traduzioni, "
        "come spiega il manuale.")
    scelte = []
    monkeypatch.setattr(lingua, "lingue", lambda: ["en", "it"])
    monkeypatch.setattr(lingua, "_polipo", lambda codice=None: scelte.append(codice))
    scelta = _SceltaFinta(0)
    monkeypatch.setattr(modulo, "FinestraScelta", scelta)
    finestra._cambia_impostazione("lingua", lista)
    assert scelta.aperture == [("Lingua", ["English, codice en", "italiano, codice it"], 1)]
    assert scelte == ["en"] and lingua.prossima == "en"
    assert _ultima(finestra) == "La lingua sarà English dal prossimo avvio di MeTeOra."
    assert lista.righe["lingua"] == "Lingua: italiano; dal riavvio English"
    scelta = _SceltaFinta(1)
    monkeypatch.setattr(modulo, "FinestraScelta", scelta)
    finestra._cambia_impostazione("lingua", lista)
    assert scelta.aperture[0][2] == 0
    assert _ultima(finestra) == "La lingua resta italiano." and lingua.prossima is None
    assert lista.righe["lingua"] == "Lingua: italiano"
    monkeypatch.setattr(modulo, "FinestraScelta", _SceltaFinta(None))
    finestra._cambia_impostazione("lingua", lista)
    assert _ultima(finestra) == "Lingua: non cambiata." and scelte == ["en", "it"]


class _KaraokeFinto:
    """La lettura finta del testo del karaoke dal video (3.28.0): annota con
    cosa nasce, e se la si ferma e la si aspetta."""

    tipo = "karaoke"
    create = None

    def __init__(self, motore, dici, lingua, percorso, titolo, avvisa, guasto=None, coperti=(), salvato=None):
        self.lingua, self.percorso, self.titolo, self.dici, self.avvisa, self.salvato = lingua, percorso, titolo, dici, avvisa, salvato
        self.coperti, self.fermata, self.aspettata = list(coperti), False, False
        _KaraokeFinto.create.append(self)

    def avvia(self):
        return self

    def ferma(self):
        self.fermata = True

    def aspetta(self, secondi=10):
        self.aspettata = True


def _karaoke_finto(finestra, monkeypatch, titolo, indirizzo="https://www.youtube.com/watch?v=abcdefghijk"):
    import karaoke_dal_video

    video_letto = _ocr_finto(finestra, monkeypatch)
    _KaraokeFinto.create = []
    monkeypatch.setattr(karaoke_dal_video, "LetturaDelKaraoke", _KaraokeFinto)
    stato, chiamate = _video_finto(finestra, monkeypatch, _tracce())
    stato["in_corso"] = indirizzo
    finestra.coda.corrente = Brano(indirizzo, titolo=titolo)
    finestra.impostazioni["sottotitoli"] = True
    return stato, chiamate, video_letto


def test_il_karaoke_dal_video_parte_da_solo_e_d_lo_spegne(finestra, monkeypatch, suoni_annotati):
    # 3.28.0, Gabriele: sui video karaoke la lettura del testo parte da sola;
    # Ctrl con D fino a spenti la ferma, e con lei il riconoscimento.
    stato, _chiamate, video_letto = _karaoke_finto(finestra, monkeypatch, "Adele - Hello (Karaoke Version)")
    finestra._aggiorna_il_video()
    lettura = finestra._lettura
    assert lettura.tipo == "karaoke" and lettura.percorso == stato["in_corso"] and lettura.titolo == "Adele - Hello (Karaoke Version)"
    assert lettura.lingua == "it-IT" and lettura.coperti == [] and video_letto[-1] is True
    assert finestra._statistiche.dati["conti"]["letture_del_karaoke_dal_video"] == 1
    _tasto(finestra, "d")
    assert _ultima(finestra) == "Testo del karaoke dal video; scelta 2 di 3: spenti, il testo del karaoke dal video e gli impressi."
    # Le righe arrivano ai sottotitoli; una riga uguale all'ultima di prima
    # non si toglie, come con i sottotitoli che scorrono: e' un verso nuovo.
    lettura.dici("Hello\nIt's me")
    lettura.dici("It's me\nI was wondering")
    wx.Yield()
    assert _ultima(finestra) == "It's me I was wondering" and finestra._statistiche.dati["conti"]["righe_del_karaoke_dal_video"] == 4
    lettura.avvisa("Testo del karaoke di Adele: è nell'archivio dei testi.", "archivio")
    wx.Yield()
    conti = finestra._statistiche.dati["conti"]
    assert _ultima(finestra) == "Testo del karaoke di Adele: è nell'archivio dei testi." and conti["karaoke_dall_archivio"] == 1
    # 3.28.1: senza archivio si conta anche il perche'; e i testi salvati, completati, e il piu' lungo.
    lettura.avvisa("L'archivio dei testi non risponde.", "errore")
    lettura.salvato({"righe": 40, "nuovo": True, "completato": False}, "Adele - Hello (Karaoke Version)")
    lettura.salvato({"righe": 64, "nuovo": False, "completato": True}, "Adele - Hello (Karaoke Version)")
    wx.Yield()
    assert conti["karaoke_senza_archivio"] == 1 and conti["karaoke_archivio_errore"] == 1
    assert conti["testi_dei_video_salvati"] == 1 and conti["testi_dei_video_completati"] == 1
    assert finestra._statistiche.dati["record"]["testo_del_video_piu_lungo"]["valore"] == 64
    assert finestra._statistiche.dati["record"]["testo_del_video_piu_lungo"]["cosa"] == "Adele - Hello (Karaoke Version)"
    # Ctrl con D scende a spenti: la lettura si ferma, e il video non si decodifica piu'.
    _tasto(finestra, "d", ctrl=True)
    assert lettura.fermata and _ultima(finestra) == "Sottotitoli letti spenti." and finestra._lettura is None and video_letto[-1] is False
    finestra._aggiorna_il_video()
    assert finestra._lettura is None
    # Maiuscolo con D lo riaccende; ancora, gli impressi, che Alt con D sceglie come prima.
    _tasto(finestra, "d", maiuscolo=True)
    assert finestra._lettura.tipo == "karaoke" and len(_KaraokeFinto.create) == 2
    assert _ultima(finestra) == "Testo del karaoke dal video, letto dal riconoscimento dei caratteri con le parole dell'archivio dei testi."
    _tasto(finestra, "d", maiuscolo=True)
    assert _KaraokeFinto.create[1].fermata and finestra._lettura.tipo == "impressi" and _ultima(finestra) == "Sottotitoli impressi, letti al volo."
    _tasto(finestra, "d", alt=True)
    assert _ultima(finestra).startswith("È già l'ultima scelta.")
    # Gli impressi scelti, su un video karaoke nuovo vince il karaoke.
    stato["in_corso"] = "https://www.youtube.com/watch?v=kkkkkkkkkkk"
    finestra.coda.corrente = Brano(stato["in_corso"], titolo="Torn (Karaoke Version)")
    finestra._aggiorna_il_video()
    assert finestra._lettura.tipo == "karaoke" and finestra._lettura.percorso == stato["in_corso"]


def test_il_karaoke_dal_video_si_sceglie_su_ogni_video(finestra, monkeypatch, suoni_annotati):
    stato, _chiamate, _video_letto = _karaoke_finto(finestra, monkeypatch, "Un film qualunque")
    finestra._aggiorna_il_video()
    assert finestra._lettura is None
    # Un video con altri sottotitoli non parte da solo, anche se e' un karaoke.
    stato["tracce"] = _tracce(sottotitoli=1)
    finestra.coda.corrente = Brano(stato["in_corso"], titolo="Torn (Karaoke)")
    assert not finestra._karaoke_voluto(stato["tracce"])
    stato["tracce"] = _tracce()
    finestra.coda.corrente = Brano(stato["in_corso"], titolo="Un film qualunque")
    _tasto(finestra, "d", maiuscolo=True)
    prima = finestra._lettura
    assert prima.tipo == "karaoke" and prima.titolo == "Un film qualunque"
    # Un video nuovo: la scelta era di quello, e la lettura si ferma.
    stato["in_corso"] = "https://www.youtube.com/watch?v=zzzzzzzzzzz"
    finestra.coda.corrente = Brano(stato["in_corso"], titolo="Altro film")
    finestra._aggiorna_il_video()
    assert prima.fermata and finestra._lettura is None
    # Un file sul disco che il nome dice karaoke: il titolo e' il nome senza l'estensione.
    stato["in_corso"] = r"C:\m\Torn (Karaoke Version).mp4"
    finestra.coda.corrente = Brano(stato["in_corso"])
    finestra._aggiorna_il_video()
    assert finestra._lettura.tipo == "karaoke" and finestra._lettura.titolo == "Torn (Karaoke Version)"


def test_il_testo_salvato_del_video(finestra, monkeypatch, suoni_annotati):
    import testi_dei_video

    # Letto tutto un'altra volta: la sua traccia, e il riconoscimento spento.
    stato, chiamate, _video_letto = _karaoke_finto(finestra, monkeypatch, "Adele - Hello (Karaoke Version)")
    testi_dei_video.salva(stato["in_corso"], "Adele - Hello", 100.0, [(5.0, ["Hello"])], [(0.0, 100.0)])
    stato["tracce"] = _tracce(sottotitoli=1)
    stato["tracce"]["sub"][0]["title"] = "Testo del karaoke, dal video"
    finestra._aggiorna_il_video()
    assert chiamate[-1] == ("sid", "1") and finestra._lettura is None and finestra._statistiche.dati["conti"]["testi_dei_video_ripresi"] == 1
    stato["tracce"]["sub"][0]["selected"] = True
    _tasto(finestra, "d")
    assert _ultima(finestra) == "Testo del karaoke dal video; scelta 2 di 3: spenti, il testo del karaoke dal video e gli impressi."
    # Le righe della traccia del testo salvato si contano a parte (3.28.1).
    finestra._sottotitolo("Hello\nIt's me")
    conti = finestra._statistiche.dati["conti"]
    assert conti["righe_del_testo_salvato"] == 2 and "righe_riconosciute" not in conti
    # Letto a meta': la traccia, e il riconoscimento solo dove manca.
    stato["in_corso"] = "https://www.youtube.com/watch?v=yyyyyyyyyyy"
    finestra.coda.corrente = Brano(stato["in_corso"], titolo="Torn (Karaoke)")
    testi_dei_video.salva(stato["in_corso"], "Torn", 100.0, [(5.0, ["Riga"])], [(0.0, 40.0)])
    stato["tracce"] = _tracce(sottotitoli=1)
    stato["tracce"]["sub"][0]["title"] = "Testo del karaoke, dal video"
    finestra._aggiorna_il_video()
    assert chiamate[-1] == ("sid", "1") and finestra._lettura.tipo == "karaoke" and finestra._lettura.coperti == [(0.0, 40.0)]
    # Spento e riacceso con D, la console dice da dove viene il testo.
    stato["tracce"]["sub"][0]["selected"] = True
    _tasto(finestra, "d", ctrl=True)
    assert finestra._lettura is None and chiamate[-1] == ("sid", "no")
    stato["tracce"]["sub"][0]["selected"] = False
    _tasto(finestra, "d", maiuscolo=True)
    assert chiamate[-1] == ("sid", "1") and finestra._lettura.tipo == "karaoke"
    assert _ultima(finestra) == "Testo del karaoke dal video, dalla cartella Testi; il riconoscimento legge i tratti che mancano."


def test_il_testo_salvato_con_la_durata_di_un_altro_brano_si_ripara(finestra, monkeypatch):
    # Rilievo R5 della revisione 1 (3.31.5): fino alla 3.31.4 nell'indice dei
    # testi poteva finire la durata del brano seguente. Un video da 240
    # secondi letto fino a 175, con la durata 180 del seguente, risultava
    # completo, e il riconoscimento non ripartiva piu'. Ora completo si conta
    # sulla durata vera, che il motore e lo schedario sanno.
    import testi_dei_video

    stato, chiamate, _video_letto = _karaoke_finto(finestra, monkeypatch, "Adele - Hello (Karaoke Version)")
    testi_dei_video.salva(stato["in_corso"], "Adele - Hello", 180.0, [(5.0, ["Hello"])], [(0.0, 175.0)])
    assert testi_dei_video.voce(stato["in_corso"])["completo"]
    monkeypatch.setattr(type(finestra.motore), "durata", property(lambda _self: 240.0))
    stato["tracce"] = _tracce(sottotitoli=1)
    stato["tracce"]["sub"][0]["title"] = "Testo del karaoke, dal video"
    finestra._aggiorna_il_video()
    assert chiamate[-1] == ("sid", "1") and finestra._lettura is not None and finestra._lettura.tipo == "karaoke"
    assert finestra._lettura.coperti == [(0.0, 175.0)]
    # A video spento l'immagine del sito si chiede lo stesso: lo schedario sa la durata vera.
    finestra.impostazioni["video"] = False
    assert not finestra._video_negli_indirizzi(finestra.coda.corrente)
    finestra.schedario.metti_la_scheda(stato["in_corso"], {"durata": 240.0})
    assert finestra._video_negli_indirizzi(finestra.coda.corrente)


def test_i_video_karaoke_dei_siti_si_chiedono_con_l_immagine(finestra, monkeypatch):
    # 3.28.2, dal collaudo di Gabriele: con il video spento i siti davano solo
    # l'audio, e il testo del karaoke dal video non aveva niente da leggere.
    import ocr
    import testi_dei_video

    monkeypatch.setattr(ocr, "disponibile", lambda: True)
    finestra.impostazioni["video"] = False
    finestra.impostazioni["sottotitoli"] = True
    karaoke = Brano("https://www.youtube.com/watch?v=abcdefghijk", titolo="Natalie Imbruglia - Torn (Karaoke Version)")
    altro = Brano("https://www.youtube.com/watch?v=zzzzzzzzzzz", titolo="Un'intervista")
    assert finestra._video_negli_indirizzi(karaoke) and not finestra._video_negli_indirizzi(altro) and not finestra._video_negli_indirizzi()
    # Scelto con D su questo video, anche senza karaoke nel titolo; rifiutato con D, no.
    finestra._karaoke_scelto = altro.percorso
    assert finestra._video_negli_indirizzi(altro)
    finestra._karaoke_scelto, finestra._karaoke_rifiutato = None, karaoke.percorso
    assert not finestra._video_negli_indirizzi(karaoke)
    finestra._karaoke_rifiutato = None
    # Con il testo salvato completo basta l'audio; con i sottotitoli spenti, o senza riconoscimento, anche.
    testi_dei_video.salva(karaoke.percorso, "Torn", 100.0, [(5.0, ["Riga"])], [(0.0, 100.0)])
    assert not finestra._video_negli_indirizzi(karaoke)
    testi_dei_video.salva(karaoke.percorso, "Torn", 300.0, [], [(0.0, 100.0)])
    assert finestra._video_negli_indirizzi(karaoke)
    finestra.impostazioni["sottotitoli"] = False
    assert not finestra._video_negli_indirizzi(karaoke)
    finestra.impostazioni["sottotitoli"] = True
    monkeypatch.setattr(ocr, "disponibile", lambda: False)
    assert not finestra._video_negli_indirizzi(karaoke)
    # Con il video acceso, sempre, come prima.
    finestra.impostazioni["video"] = True
    assert finestra._video_negli_indirizzi(altro) and finestra._video_negli_indirizzi()


def test_il_karaoke_dal_video_chiede_l_immagine_a_youtube(finestra, monkeypatch, suoni_annotati):
    # 3.28.5, Gabriele: col video spento un video di YouTube che il titolo
    # non dice karaoke arriva col solo audio; scegliendo con D il testo del
    # karaoke dal video, l'immagine si chiede e il brano riparte dal punto.
    import indirizzi

    stato, _chiamate, _video_letto = _karaoke_finto(finestra, monkeypatch, "Un video qualunque")
    stato["tracce"] = _tracce(video=False)
    finestra.impostazioni["video"] = False
    chiesti, suonati = [], []
    monkeypatch.setattr(modulo, "indirizzi_in_disparte", lambda lavoro, al_termine: al_termine(lavoro()))
    monkeypatch.setattr(indirizzi, "risolvi", lambda indirizzo, video=False: chiesti.append((indirizzo, video)) or indirizzi.Pagina(indirizzo, None))
    monkeypatch.setattr(finestra.motore, "suona", lambda percorso, sottobrano=None, inizio=None, in_pausa=False, **altri: suonati.append(
        (percorso, inizio, in_pausa)))
    monkeypatch.setattr(type(finestra.motore), "posizione", property(lambda _self: 42.5))
    finestra._aggiorna_il_video()
    assert finestra._lettura is None
    _tasto(finestra, "d")
    assert _ultima(finestra) == "Sottotitoli letti spenti; scelta 1 di 2: spenti, il testo del karaoke dal video."
    _tasto(finestra, "d", maiuscolo=True)
    assert _ultima(finestra) == "Testo del karaoke dal video: chiedo al sito anche l'immagine, che serve a leggerlo, e il brano riparte da qui fra qualche secondo."
    wx.Yield()
    assert chiesti == [(stato["in_corso"], True)] and suonati == [(stato["in_corso"], 42.5, False)]
    assert finestra._statistiche.dati["conti"]["immagini_chieste_per_il_karaoke"] == 1 and finestra._video_negli_indirizzi(finestra.coda.corrente)
    # Il brano ripartito ha l'immagine: la lettura comincia.
    stato["tracce"] = _tracce()
    finestra._aggiorna_il_video()
    assert finestra._lettura.tipo == "karaoke" and finestra._lettura.percorso == stato["in_corso"]
    # Un sito che puo' essere solo audio, come SoundCloud, non la offre.
    stato["tracce"] = _tracce(video=False)
    stato["in_corso"] = "https://soundcloud.com/qualcuno/canzone"
    finestra.coda.corrente = Brano(stato["in_corso"], titolo="Canzone")
    assert finestra._posti_dei_sottotitoli()[4] is False
    # Con lo speaker l'immagine non serve, e il testo salvato resta una scelta di D.
    import testi_dei_video

    stato["in_corso"] = "https://www.youtube.com/watch?v=qqqqqqqqqqq"
    finestra.coda.corrente = Brano(stato["in_corso"], titolo="Altro video")
    monkeypatch.setattr(type(finestra.motore), "lontano", property(lambda _self: object()))
    assert finestra._posti_dei_sottotitoli()[4] is False
    testi_dei_video.salva(stato["in_corso"], "Altro video", 100.0, [(5.0, ["Riga"])], [(0.0, 40.0)])
    stato["tracce"] = _tracce(video=False, sottotitoli=1)
    stato["tracce"]["sub"][0]["title"] = "Testo del karaoke, dal video"
    posti = finestra._posti_dei_sottotitoli()
    assert posti[4] is True and posti[2] == [] and posti[6] == 2


def test_ctrl_x_suona_solo_il_brano_e_si_ferma(finestra, monkeypatch, suoni_annotati):
    # Gabriele, 3.29.0: Ctrl con X suona il brano selezionato, e alla sua
    # fine la musica si ferma, anche con la ripetizione e la casuale accese.
    suonati = _finto_motore(finestra, monkeypatch)
    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"))
    finestra._seleziona(_voce_di(finestra, rock, "b.mp3"))
    _tasto(finestra, "x", ctrl=True)
    assert suonati == [("b.mp3", None)] and suoni_annotati[-1] == "play"
    assert _ultima(finestra).endswith("Suona solo questo: alla sua fine mi fermo.")
    finestra.impostazioni["ripetizione"] = "lista"
    finestra.impostazioni["casuale"] = True
    assert finestra._seguente_automatico() is None
    finestra._brano_finito()
    assert suonati == [("b.mp3", None)] and suoni_annotati[-1] == "fine_playlist" and finestra._solo_questo is None
    assert _ultima(finestra) == "Fine di b.mp3: con Ctrl e X suonava solo lui, e la riproduzione si ferma."
    conti = finestra._statistiche.dati["conti"]
    assert conti["brani_suonati_da_soli"] == 1 and conti["fermate_dopo_il_brano_solo"] == 1
    # Dopo, X suona come sempre: a b segue c.
    finestra.impostazioni["ripetizione"] = "spenta"
    finestra.impostazioni["casuale"] = False
    _tasto(finestra, "x")
    assert suonati[-1] == ("b.mp3", None) and finestra._seguente_automatico()[1].nome_del_file == "c.mp3"


def test_ctrl_x_sul_brano_che_suona_lo_lascia_finire(finestra, monkeypatch, suoni_annotati):
    # Gabriele, 3.29.0: sul brano in corso Ctrl con X non riparte da capo.
    suonati = _finto_motore(finestra, monkeypatch)
    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"))
    finestra._seleziona(_voce_di(finestra, rock, "a.mp3"))
    _tasto(finestra, "x")
    _tasto(finestra, "x", ctrl=True)
    assert suonati == [("a.mp3", None)] and suoni_annotati[-1] == "timer_impostato"
    assert _ultima(finestra) == "Suona solo questo: alla fine di a.mp3 mi fermo."
    assert finestra._seguente_automatico() is None
    # Un altro brano suonato, qui con B, toglie la fermata.
    _tasto(finestra, "b")
    assert suonati[-1] == ("b.mp3", None) and finestra._solo_questo is None
    assert finestra._seguente_automatico()[1].nome_del_file == "c.mp3"
    # Ctrl con X su b e poi X su b: X toglie la fermata, e riparte da capo.
    finestra._seleziona(_voce_di(finestra, rock, "b.mp3"))
    _tasto(finestra, "x", ctrl=True)
    assert finestra._solo_questo is not None
    _tasto(finestra, "x")
    assert finestra._solo_questo is None and suoni_annotati[-1] == "da_capo"


def test_ctrl_x_sulle_voci_che_non_sono_brani(finestra, monkeypatch, suoni_annotati):
    suonati = _finto_motore(finestra, monkeypatch)
    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3"))
    finestra._seleziona(rock)
    _tasto(finestra, "x", ctrl=True)
    assert not suonati and suoni_annotati[-1] == "niente_da_suonare" and finestra._solo_questo is None
    assert _ultima(finestra) == "Ctrl con X suona un brano solo e poi si ferma: porta il fuoco su un brano, un file, un sottobrano, un marker o un capitolo."
    # Il brano fuori dal loop A-B non si suona, come con X.
    pl = finestra.archivio.playlist[0]
    coda = finestra.coda
    coda.loop_playlist, coda.punto_a, coda.punto_b = pl, pl.brani[0], pl.brani[0]
    finestra._seleziona(_voce_di(finestra, rock, "b.mp3"))
    _tasto(finestra, "x", ctrl=True)
    assert not suonati and suoni_annotati[-1] == "fuori_dal_loop" and finestra._solo_questo is None


def test_ctrl_x_e_il_brano_che_non_si_suona(finestra, monkeypatch, suoni_annotati):
    # Il brano in errore lo dice, e la musica non passa a un altro.
    suonati = _finto_motore(finestra, monkeypatch)
    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3"))
    finestra._seleziona(_voce_di(finestra, rock, "a.mp3"))
    _tasto(finestra, "x", ctrl=True)
    monkeypatch.setattr(finestra, "_dopo_il_suono", lambda funzione, *argomenti: funzione(*argomenti))
    finestra.motore._in_corso = None
    finestra._brano_in_errore(os.path.join(r"C:\m", "a.mp3"))
    assert suonati == [("a.mp3", None)] and finestra._solo_questo is None and suoni_annotati[-1] == "errore"


def test_durata_residua_di_ctrl_x(finestra, monkeypatch):
    pl, _chiesti, _lettore = _cinque_brani(finestra, monkeypatch)
    finestra._solo_questo = pl.brani[2]
    finestra.impostazioni["ripetizione"] = "lista"
    assert _durata_residua(finestra) == "Con Ctrl e X suona solo questo brano: mancano 4:10, finisce verso le 15:46, brano 3 di 5, playlist Rock."
    # Dove sono lo dice, dopo la ripetizione.
    assert _dove_sono(finestra).endswith(", suona solo questo, poi si ferma.")
    # Il timer che scade prima resta.
    monkeypatch.setattr(finestra, "_adesso", lambda: 1000.0)
    finestra._timer_scade = 1100.0
    assert _durata_residua(finestra).endswith("brano 3 di 5, playlist Rock, ma il timer ferma la musica alle 15:43.")
    finestra._timer_scade = None
    finestra.impostazioni["ripetizione"] = "spenta"


def test_alt_maiuscolo_m_scrive_il_volume(finestra, monkeypatch, suoni_annotati, equalizzatore_annotato):
    # Gabriele, 3.30.0: il volume scritto in un campo, che propone quello di adesso.
    finestra.motore.volume = 80
    dialogo = _DialogoFinto("120")
    aperture = []
    monkeypatch.setattr(modulo, "DialogoTesto", lambda *argomenti: aperture.append(argomenti[1:]) or dialogo(*argomenti))
    assert _premi(finestra, "m", alt=True, maiuscolo=True) == "Volume 120, amplificato oltre il 100."
    assert aperture == [("Volume, da 0 a 300: oltre il 100 si amplifica, e 0 fa da muto. Adesso è 80.", "Volume", "80")]
    assert finestra.impostazioni["volume"] == 120 and equalizzatore_annotato[-1] == ("volume", 120)
    # Oltre il massimo si porta al massimo, e lo si dice; il massimo vale
    # come Alt con M, e lo zero come Ctrl e Alt con M.
    dialogo.risposte = ["500"]
    assert _premi(finestra, "m", alt=True, maiuscolo=True) == "Volume 300, amplificato oltre il 100. Volume della musica: 500 è oltre il massimo, ho messo 300."
    assert finestra.impostazioni["volume_di_prima"] == 120
    dialogo.risposte = ["0"]
    assert _premi(finestra, "m", alt=True, maiuscolo=True) == "Volume 0."
    assert _premi(finestra, "m", ctrl=True, maiuscolo=True) == "Volume 120, amplificato oltre il 100."
    assert finestra.impostazioni["volume_di_prima"] == -1
    dialogo.risposte = ["0"]
    assert _premi(finestra, "m", alt=True, maiuscolo=True) == "Volume 0." and finestra.impostazioni["volume_di_prima"] == 120
    assert _premi(finestra, "m", ctrl=True, maiuscolo=True) == "Volume 120, amplificato oltre il 100."
    # Lo stesso volume lo dice; un numero sbagliato da' l'errore; Esc lascia com'era.
    dialogo.risposte = ["120"]
    assert _premi(finestra, "m", alt=True, maiuscolo=True) == "Volume già a 120." and suoni_annotati[-1] == "volume_al_limite"
    dialogo.risposte = ["12.5"]
    assert _premi(finestra, "m", alt=True, maiuscolo=True) == ("Volume della musica: 12.5 non è un numero intero; scrivi un numero intero da 0 a 300, "
        "senza decimali. Volume non cambiato.")
    assert suoni_annotati[-1] == "errore" and finestra.impostazioni["volume"] == 120
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoAnnullato())
    assert _premi(finestra, "m", alt=True, maiuscolo=True) == "Volume non cambiato: resta 120."
    assert finestra._statistiche.dati["conti"]["volumi_scritti"] == 5


def test_alt_maiuscolo_m_sullo_speaker(finestra, monkeypatch, suoni_annotati, equalizzatore_annotato):
    # Gabriele, 3.30.0: sullo speaker da 0 a 100, e oltre il 100 si mette 100, con l'avviso.
    speaker = types.SimpleNamespace(nome="Cucina", volume=60)
    monkeypatch.setattr(type(finestra.motore), "lontano", property(lambda _self: speaker))
    dialogo = _DialogoFinto("150")
    aperture = []
    monkeypatch.setattr(modulo, "DialogoTesto", lambda *argomenti: aperture.append(argomenti[1:]) or dialogo(*argomenti))
    assert _premi(finestra, "m", alt=True, maiuscolo=True) == ("Volume di Cucina 100. Volume di Cucina: 150 è oltre il massimo, ho messo 100. "
        "Oltre il 100 si amplifica solo sulle schede del PC.")
    assert aperture == [("Volume di Cucina, da 0 a 100: 0 fa da muto. Adesso è 60.", "Volume di Cucina", "60")]
    assert speaker.volume == 100 and finestra._volume_di_prima() == 60
    # Gia' al 100 la frase dell'amplificazione si dice una volta sola.
    assert _premi(finestra, "m", alt=True, maiuscolo=True) == ("Volume di Cucina già al massimo, 100. Oltre il 100 si amplifica solo sulle schede del PC. "
        "Volume di Cucina: 150 è oltre il massimo, ho messo 100.")
    dialogo.risposte = ["40"]
    assert _premi(finestra, "m", alt=True, maiuscolo=True) == "Volume di Cucina 40." and speaker.volume == 40
    speaker.volume = None
    assert _premi(finestra, "m", alt=True, maiuscolo=True) == "Il volume di Cucina non si legge." and suoni_annotati[-1] == "errore"


def test_ctrl_x_tolta_da_ogni_brano_fatto_partire(finestra, monkeypatch, suoni_annotati):
    # Revisione della 3.29.0: ogni brano fatto partire da chi ascolta toglie
    # la fermata, anche un altro sottobrano dello stesso file o lo stesso
    # brano; la ripresa dalla pausa con X la lascia, come C.
    suonati = _finto_motore(finestra, monkeypatch)
    sid = r"C:\m\a.sid"
    monkeypatch.setattr(modulo.sottobrani, "info", lambda percorso: {"sottobrani": 4, "titoli": []} if percorso == sid else None)
    monkeypatch.setattr(modulo.sottobrani, "durate", lambda percorso: [100.0] * 4 if percorso == sid else None)
    nodo, = _playlist_di_prova(finestra, ("a.sid", "b.mp3"))
    voce_del_sid = _voce_di(finestra, nodo, "a.sid")
    finestra.albero.Expand(voce_del_sid)
    finestra._seleziona(list(finestra._figli(voce_del_sid))[1])
    _tasto(finestra, "x", ctrl=True)
    assert suonati == [("a.sid", 2)] and finestra._solo_in_corso()
    _tasto(finestra, "b")
    assert suonati[-1] == ("a.sid", 3) and finestra._solo_questo is None and "Suona solo questo" not in _ultima(finestra)
    # La cifra 1 suona la prima playlist dalla sua prima voce, qui lo stesso
    # file del brano di Ctrl con X: la fermata si toglie lo stesso.
    finestra.albero.Collapse(voce_del_sid)
    finestra._seleziona(voce_del_sid)
    _tasto(finestra, "x", ctrl=True)
    assert finestra._solo_in_corso()
    _tasto(finestra, "1")
    assert finestra._solo_questo is None and "Suona solo questo" not in _ultima(finestra)
    # La ripresa dalla pausa la lascia.
    finestra._seleziona(_voce_di(finestra, nodo, "b.mp3"))
    _tasto(finestra, "x", ctrl=True)
    assert suonati[-1] == ("b.mp3", None) and finestra._solo_in_corso()
    pause = []
    monkeypatch.setattr(type(finestra.motore), "in_pausa", property(lambda _self: True))
    monkeypatch.setattr(finestra.motore, "pausa", lambda valore=None, sfumando=False: pause.append(valore) or False)
    _tasto(finestra, "x")
    assert _ultima(finestra).startswith("Riprende") and finestra._solo_in_corso() and pause == [False]
    # Ctrl con X sul brano in pausa non lo riprende, e non conta un brano in piu'.
    conti = finestra._statistiche.dati["conti"]["brani_suonati_da_soli"]
    _tasto(finestra, "x", ctrl=True)
    assert suoni_annotati[-1] == "timer_impostato" and finestra._statistiche.dati["conti"]["brani_suonati_da_soli"] == conti
    assert pause == [False] and _ultima(finestra) == "Suona solo questo: alla fine di b.mp3 mi fermo."
    # V la toglie.
    _tasto(finestra, "v")
    assert finestra._solo_questo is None


def test_ctrl_x_mette_la_fermata_solo_a_brano_partito(finestra, monkeypatch, suoni_annotati):
    # Revisione della 3.29.0: un indirizzo aspetta il flusso, e la fermata
    # arriva con lui; un flusso che non arriva non la lascia in sospeso.
    suonati = _finto_motore(finestra, monkeypatch)
    rock, = _playlist_di_prova(finestra, ("a.mp3",))
    pl = finestra.archivio.playlist[0]
    finestra._seleziona(_voce_di(finestra, rock, "a.mp3"))
    _tasto(finestra, "x")
    indirizzo = Brano("https://www.youtube.com/watch?v=abcdefghijk")
    pl.brani.append(indirizzo)
    chiesti = []
    monkeypatch.setattr(finestra, "_trova_il_flusso", lambda *argomenti: chiesti.append(argomenti))
    finestra._suona(pl, indirizzo, solo_questo=True)
    assert chiesti[-1][-1] is True and finestra._solo_questo is None and suonati == [("a.mp3", None)]
    segno = finestra._flusso_atteso = object()
    finestra._flusso_trovato(segno, pl, indirizzo, ValueError("sito giù"), ("play", None, None, False, True))
    assert finestra._solo_questo is None and suoni_annotati[-1] == "errore"
    # Ctrl con X sul brano che suona lascia perdere il flusso che stava arrivando.
    finestra._flusso_atteso = object()
    finestra._seleziona(_voce_di(finestra, rock, "a.mp3"))
    _tasto(finestra, "x", ctrl=True)
    assert finestra._flusso_atteso is None and finestra._solo_in_corso()


def test_ctrl_x_sul_sottobrano_della_selezione_che_suona(finestra, monkeypatch, suoni_annotati):
    # Revisione della 3.29.0: nella selezione i sottobrani suonano come copie,
    # e Ctrl con X sulla voce di quello che suona non lo fa ripartire.
    suonati = _finto_motore(finestra, monkeypatch)
    sid = r"C:\m\a.sid"
    monkeypatch.setattr(modulo.sottobrani, "info", lambda percorso: {"sottobrani": 4, "titoli": []} if percorso == sid else None)
    monkeypatch.setattr(modulo.sottobrani, "durate", lambda percorso: [100.0] * 4 if percorso == sid else None)
    nodo, = _playlist_di_prova(finestra, ("a.sid", "b.mp3"))
    voce_del_sid = _voce_di(finestra, nodo, "a.sid")
    finestra.albero.Expand(voce_del_sid)
    secondo, terzo = list(finestra._figli(voce_del_sid))[1:3]
    finestra._seleziona(secondo)
    finestra._aggiungi_alla_selezione(terzo)
    _tasto(finestra, "x")
    assert suonati == [("a.sid", 2)] and finestra.coda.playlist.selezione
    finestra._seleziona(secondo)
    _tasto(finestra, "x", ctrl=True)
    assert suonati == [("a.sid", 2)] and suoni_annotati[-1] == "timer_impostato"
    assert finestra._solo_questo is finestra.coda.corrente and finestra._solo_in_corso()


class _DialogoCheCambiaUscita(_DialogoFinto):
    """Un campo che, mentre e' aperto, lascia fare qualcosa al resto di
    MeTeOra, come lo speaker che si collega o si perde."""

    def __init__(self, risposta, intanto, esito=wx.ID_OK):
        super().__init__(risposta)
        self.intanto, self.esito = intanto, esito

    def ShowModal(self):
        self.intanto()
        return self.esito


def test_alt_maiuscolo_m_con_l_uscita_che_cambia(finestra, monkeypatch, suoni_annotati, equalizzatore_annotato):
    # Revisione della 3.30.0: il numero era per l'uscita di quando il campo si
    # e' aperto; se intanto la musica cambia uscita, il volume non si tocca.
    speaker = types.SimpleNamespace(nome="Cucina", volume=60)
    uscita = [None]
    monkeypatch.setattr(type(finestra.motore), "lontano", property(lambda _self: uscita[0]))
    finestra.motore.volume = 80
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoCheCambiaUscita("150", lambda: uscita.__setitem__(0, speaker)))
    assert _premi(finestra, "m", alt=True, maiuscolo=True) == "Mentre il campo era aperto la musica è passata su Cucina: volume non cambiato."
    assert suoni_annotati[-1] == "errore" and finestra.motore.volume == 80 and speaker.volume == 60
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoCheCambiaUscita("40", lambda: uscita.__setitem__(0, None)))
    assert _premi(finestra, "m", alt=True, maiuscolo=True) == "Mentre il campo era aperto la musica è passata sul PC: volume non cambiato."
    assert finestra.motore.volume == 80 and speaker.volume == 60 and "volumi_scritti" not in finestra._statistiche.dati["conti"]
    # Esc dice il volume riletto, che il telefono puo' aver cambiato; con
    # l'uscita cambiata, solo che non cambia.
    uscita[0] = speaker
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoCheCambiaUscita("", lambda: setattr(speaker, "volume", 45), wx.ID_CANCEL))
    assert _premi(finestra, "m", alt=True, maiuscolo=True) == "Volume non cambiato: resta 45."
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoCheCambiaUscita("", lambda: uscita.__setitem__(0, None), wx.ID_CANCEL))
    assert _premi(finestra, "m", alt=True, maiuscolo=True) == "Volume non cambiato." and suoni_annotati[-1] == "annullamento"


def test_ctrl_x_e_l_indirizzo_che_arriva_o_no(finestra, monkeypatch, suoni_annotati):
    # Secondo giro di revisione della 3.29.0: la fermata si mette e si toglie
    # quando un brano parte davvero. Un indirizzo chiesto mentre suona il
    # brano di Ctrl con X non gliela toglie, se non arriva; con Ctrl con X,
    # arriva con lui.
    suonati = _finto_motore(finestra, monkeypatch)
    rock, = _playlist_di_prova(finestra, ("a.mp3",))
    pl = finestra.archivio.playlist[0]
    finestra._seleziona(_voce_di(finestra, rock, "a.mp3"))
    _tasto(finestra, "x", ctrl=True)
    assert finestra._solo_in_corso()
    indirizzo = Brano("https://www.youtube.com/watch?v=abcdefghijk")
    pl.brani.append(indirizzo)
    pronto = [None]
    monkeypatch.setattr(modulo.indirizzi, "pronto", lambda *_a: pronto[0])
    monkeypatch.setattr(finestra, "_ytdlp_pronto", lambda dopo: True)
    monkeypatch.setattr(finestra, "_controlla_ytdlp", lambda: None)
    ritorni = []
    monkeypatch.setattr(modulo, "indirizzi_in_disparte", lambda lavoro, al_termine: ritorni.append(al_termine))
    monkeypatch.setattr(modulo.wx, "CallAfter", lambda funzione, *argomenti: funzione(*argomenti))
    finestra._suona(pl, indirizzo)
    assert finestra._solo_in_corso() and finestra._flusso_atteso is not None
    ritorni.pop()(ValueError("sito giù"))
    assert finestra._solo_in_corso() and suoni_annotati[-1] == "errore" and suonati == [("a.mp3", None)]
    # Con Ctrl con X la fermata di a resta finche' l'indirizzo non parte.
    finestra._suona(pl, indirizzo, solo_questo=True)
    assert finestra._solo_in_corso() and finestra.coda.corrente is pl.brani[0]
    pronto[0] = "flusso"
    ritorni.pop()(types.SimpleNamespace(scheda=None, titolo=None))
    assert suonati[-1] == ("watch?v=abcdefghijk", None) and finestra._solo_questo is indirizzo and finestra._solo_in_corso()
    assert any(riga.startswith("In riproduzione") and "Suona solo questo: alla sua fine mi fermo." in riga for riga in finestra._righe[-4:])


def test_ctrl_x_e_x_nella_selezione(finestra, monkeypatch, suoni_annotati):
    # Secondo giro di revisione della 3.29.0: la copia del sottobrano della
    # selezione vale solo finche' suona; X sulla sua voce la riprende dalla
    # pausa dentro la selezione, e la fermata resta.
    suonati = _finto_motore(finestra, monkeypatch)
    sid = r"C:\m\a.sid"
    monkeypatch.setattr(modulo.sottobrani, "info", lambda percorso: {"sottobrani": 4, "titoli": []} if percorso == sid else None)
    monkeypatch.setattr(modulo.sottobrani, "durate", lambda percorso: [100.0] * 4 if percorso == sid else None)
    nodo, = _playlist_di_prova(finestra, ("a.sid", "b.mp3"))
    pl = finestra.archivio.playlist[0]
    voce_del_sid = _voce_di(finestra, nodo, "a.sid")
    finestra.albero.Expand(voce_del_sid)
    secondo, terzo = list(finestra._figli(voce_del_sid))[1:3]
    finestra._seleziona(secondo)
    finestra._aggiungi_alla_selezione(terzo)
    _tasto(finestra, "x")
    finestra._seleziona(secondo)
    _tasto(finestra, "x", ctrl=True)
    copia = finestra.coda.corrente
    assert finestra._solo_questo is copia and copia is not pl.brani[0]
    pause = []
    monkeypatch.setattr(type(finestra.motore), "in_pausa", property(lambda _self: True))
    monkeypatch.setattr(finestra.motore, "pausa", lambda valore=None, sfumando=False: pause.append(valore) or False)
    _tasto(finestra, "x")
    assert _ultima(finestra).startswith("Riprende") and pause == [False] and suonati == [("a.sid", 2)]
    assert finestra.coda.corrente is copia and finestra._solo_in_corso()
    # A selezione finita la copia non vale piu': Ctrl con X suona il sottobrano
    # dalla sua playlist.
    monkeypatch.setattr(type(finestra.motore), "in_pausa", property(lambda _self: False))
    finestra.motore._in_corso = None
    finestra._seleziona(secondo)
    _tasto(finestra, "x", ctrl=True)
    assert suonati == [("a.sid", 2), ("a.sid", 2)] and finestra.coda.playlist is pl and finestra.coda.corrente is pl.brani[0]
    assert finestra._solo_questo is pl.brani[0] and finestra._solo_in_corso()


def test_ctrl_x_e_la_ripresa_dal_punto(finestra, monkeypatch, suoni_annotati):
    # Secondo giro di revisione della 3.29.0: un file lungo riprende dal punto
    # anche con Ctrl con X, e la riga consiglia Ctrl e Alt con Q, che non
    # toglie la fermata, invece di X, che la toglierebbe.
    _finto_motore(finestra, monkeypatch)
    rock, = _playlist_di_prova(finestra, ("libro.m4b",))
    monkeypatch.setattr(finestra.posizioni, "dove", lambda percorso: 720.0)
    finestra._seleziona(_voce_di(finestra, rock, "libro.m4b"))
    _tasto(finestra, "x", ctrl=True)
    assert _ultima(finestra) == "Riprendo da 12:00, dove l'avevi lasciato: Ctrl e Alt con Q lo riportano all'inizio, e la fermata resta."
    assert finestra._solo_in_corso()


def test_ctrl_x_e_x_sullo_stesso_sottobrano_di_un_altra_lista(finestra, monkeypatch, suoni_annotati):
    # Terzo giro di revisione della 3.29.0: la copia della selezione si
    # riconosce dalla sua origine; lo stesso sottobrano in un'altra lista
    # resta un'altra voce, e X e Ctrl con X lo suonano da li'.
    suonati = _finto_motore(finestra, monkeypatch)
    sid = r"C:\m\a.sid"
    monkeypatch.setattr(modulo.sottobrani, "info", lambda percorso: {"sottobrani": 4, "titoli": []} if percorso == sid else None)
    monkeypatch.setattr(modulo.sottobrani, "durate", lambda percorso: [100.0] * 4 if percorso == sid else None)
    rock, jazz = _playlist_di_prova(finestra, ("a.sid", "b.mp3"), ("a.sid", "c.mp3"))
    seconda = finestra.archivio.playlist[1]
    sid_rock, sid_jazz = _voce_di(finestra, rock, "a.sid"), _voce_di(finestra, jazz, "a.sid")
    finestra.albero.Expand(sid_rock)
    finestra.albero.Expand(sid_jazz)
    finestra._seleziona(list(finestra._figli(sid_rock))[1])
    finestra._aggiungi_alla_selezione(list(finestra._figli(sid_rock))[2])
    _tasto(finestra, "x")
    assert suonati == [("a.sid", 2)] and finestra.coda.playlist.selezione
    finestra._seleziona(list(finestra._figli(sid_jazz))[1])
    _tasto(finestra, "x")
    assert suonati == [("a.sid", 2), ("a.sid", 2)] and finestra.coda.playlist is seconda and finestra.coda.corrente is seconda.brani[0]
    assert finestra._solo_questo is None
    # Di nuovo la selezione di rock, poi Ctrl con X sulla voce di jazz.
    finestra._seleziona(list(finestra._figli(sid_rock))[1])
    finestra._aggiungi_alla_selezione(list(finestra._figli(sid_rock))[2])
    _tasto(finestra, "x")
    assert suonati[-1] == ("a.sid", 2) and finestra.coda.playlist.selezione
    finestra._seleziona(list(finestra._figli(sid_jazz))[1])
    _tasto(finestra, "x", ctrl=True)
    assert len(suonati) == 4 and finestra.coda.playlist is seconda and finestra.coda.corrente is seconda.brani[0]
    assert finestra._solo_in_corso()


def test_v_toglie_la_fermata_anche_nell_attesa(finestra, monkeypatch, suoni_annotati):
    # Terzo giro di revisione della 3.29.0: V la toglie anche quando ferma
    # il brano che sta per partire dopo un errore, senza passare dallo stop.
    _finto_motore(finestra, monkeypatch)
    rock, = _playlist_di_prova(finestra, ("a.mp3", "b.mp3"))
    finestra._seleziona(_voce_di(finestra, rock, "a.mp3"))
    _tasto(finestra, "x", ctrl=True)
    attese = []
    monkeypatch.setattr(finestra, "_dopo_il_suono", lambda funzione, *argomenti: attese.append((funzione, argomenti)))
    finestra.motore._in_corso = None
    finestra._brano_in_errore(os.path.join(r"C:\m", "a.mp3"))
    assert finestra._solo_in_corso() and finestra._avanzamento_dopo_errore is not None
    _tasto(finestra, "v")
    assert _ultima(finestra) == "Stop: il brano seguente non parte." and finestra._solo_questo is None
    funzione, argomenti = next((f, a) for f, a in attese if getattr(f, "__name__", "") == "_avanza_dopo_l_errore")
    funzione(*argomenti)
    assert finestra._solo_questo is None and not finestra._solo_in_corso()


def test_ctrl_x_su_un_capitolo(finestra, monkeypatch, suoni_annotati):
    # Quarto giro di revisione della 3.29.0: Ctrl con X su un capitolo suona
    # il file da li' e alla fine si ferma. Dalla 3.30.1, issue 55, fuori dal
    # loop A-B non si suona, come con X.
    chiamate = []
    monkeypatch.setattr(finestra.motore, "suona", lambda percorso, sottobrano=None, inizio=None, **_altro: chiamate.append((percorso, inizio)))
    libro = r"C:\m\libro.m4b"
    finestra.schedario.schede[libro] = {"dim": 1, "mod": 0, "durata": 1800.0, "tag": {}, "capitoli": [[0, "Inizio"], [900, "Meta'"]]}
    finestra._aggiungi(None, [r"C:\m\canzone.mp3", libro])
    pl = finestra.archivio.playlist[0]
    coda = finestra.coda
    coda.loop_playlist, coda.punto_a, coda.punto_b = pl, pl.brani[0], pl.brani[0]
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo)
    file_libro = _voce_di(finestra, nodo, "libro.m4b")
    finestra.albero.Expand(file_libro)
    finestra._seleziona(list(finestra._figli(file_libro))[1])
    _tasto(finestra, "x", ctrl=True)
    assert chiamate == [] and finestra._solo_questo is None and suoni_annotati[-1] == "fuori_dal_loop"
    assert _ultima(finestra) == "libro.m4b è fuori dal loop: si suona solo fra il punto A e il punto B."
    # Con il libro dentro il loop, il capitolo suona.
    coda.punto_b = pl.brani[1]
    _tasto(finestra, "x", ctrl=True)
    assert chiamate == [(libro, 900.0)] and finestra._solo_questo is pl.brani[1] and finestra._solo_in_corso()
    assert finestra._seguente_automatico() is None


def test_capitolo_fuori_dal_loop(finestra, monkeypatch, suoni_annotati):
    # 3.30.1, issue 55, scelta di Gabriele: X, Invio e il menu su un capitolo
    # di un file fuori dal loop A-B della sua lista non lo suonano, come il
    # file; senza loop su quella lista il capitolo suona, e sul file che suona
    # gia' resta un salto.
    chiamate = []
    monkeypatch.setattr(finestra.motore, "suona", lambda percorso, sottobrano=None, inizio=None, **_altro: chiamate.append((percorso, inizio)))
    libro = r"C:\m\libro.m4b"
    finestra.schedario.schede[libro] = {"dim": 1, "mod": 0, "durata": 1800.0, "tag": {}, "capitoli": [[0, "Inizio"], [900, "Meta'"]]}
    finestra._aggiungi(None, [r"C:\m\canzone.mp3", libro])
    pl = finestra.archivio.playlist[0]
    coda = finestra.coda
    coda.loop_playlist, coda.punto_a, coda.punto_b = pl, pl.brani[0], pl.brani[0]
    nodo = next(finestra._figli(finestra.nodo_playlist))
    finestra.albero.Expand(nodo)
    file_libro = _voce_di(finestra, nodo, "libro.m4b")
    finestra.albero.Expand(file_libro)
    capitolo = list(finestra._figli(file_libro))[1]
    finestra._seleziona(capitolo)
    rifiuto = "libro.m4b è fuori dal loop: si suona solo fra il punto A e il punto B."
    _tasto(finestra, "x")
    assert chiamate == [] and suoni_annotati[-1] == "fuori_dal_loop" and _ultima(finestra) == rifiuto
    # Invio fa lo stesso.
    suoni_annotati.clear()
    finestra._invio(wx.TreeEvent(wx.wxEVT_TREE_ITEM_ACTIVATED, finestra.albero, capitolo))
    assert chiamate == [] and suoni_annotati == ["fuori_dal_loop"]
    # La voce del menu fa lo stesso.
    suoni_annotati.clear()
    (nome, azione), = finestra._voci_del_menu(finestra._dati(capitolo))
    assert nome == "Suona da questo capitolo"
    azione()
    assert chiamate == [] and suoni_annotati == ["fuori_dal_loop"]
    # Senza loop su quella lista il capitolo suona.
    coda.loop_playlist = coda.punto_a = coda.punto_b = None
    _tasto(finestra, "x")
    assert chiamate == [(libro, 900.0)] and coda.corrente is pl.brani[1]
    # Sul file che suona gia', anche fuori dal loop, il capitolo resta un salto.
    salti = []
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda _self: libro))
    monkeypatch.setattr(type(finestra.motore), "posizione", property(lambda _self: 100.0))
    monkeypatch.setattr(finestra, "_vai_a", lambda secondi: salti.append(secondi))
    coda.loop_playlist, coda.punto_a, coda.punto_b = pl, pl.brani[0], pl.brani[0]
    _tasto(finestra, "x")
    assert salti == [900.0] and chiamate == [(libro, 900.0)] and suoni_annotati[-1] == "capitolo_successivo"


def test_ogni_voce_delle_impostazioni_ha_riga_campo_e_applicazione(finestra):
    # Rilievo R29 della revisione 1 (3.31.30): ogni voce e' descritta in piu'
    # posti, legati dal nome. Una voce dimenticata in _campo diventava il
    # campo delle righe della console, una dimenticata in
    # _applica_l_impostazione rifaceva aspetto e colori: ora sono errori, e
    # qui si guardano tutte, applicando a ciascuna il valore di adesso.
    azioni = finestra._azioni_delle_impostazioni()
    assert set(azioni) <= set(modulo.VOCI_DELLE_IMPOSTAZIONI)
    for chiave in modulo.VOCI_DELLE_IMPOSTAZIONI:
        assert finestra._riga_dell_impostazione(chiave).startswith(modulo.VOCI_DELLE_IMPOSTAZIONI[chiave][0] + ": ")
        if chiave in azioni:
            continue
        leggi, istruzioni, testo = finestra._campo(chiave)
        assert istruzioni[-1] == modulo.REGOLA_DEL_DOLLARO, chiave
        valore, _correzioni = leggi(testo)
        frase = finestra._applica_l_impostazione(chiave, valore)
        assert isinstance(frase, str) and frase, chiave
    with pytest.raises(KeyError):
        finestra._campo("voce_che_non_c_e")
    with pytest.raises(KeyError):
        finestra._applica_l_impostazione("voce_che_non_c_e", 1)


def test_il_video_acceso_dalle_impostazioni_riapre_la_finestra_nascosta(finestra):
    # Rilievo R29: come Maiuscolo con F1, il campo Video dimentica la finestra
    # chiusa con Esc per il brano in corso.
    finestra._video_nascosto_per = finestra._karaoke_nascosto_per = r"C:\Musica\film.mkv"
    finestra._applica_l_impostazione("video", True)
    assert finestra._video_nascosto_per is None and finestra._karaoke_nascosto_per is None


@pytest.mark.parametrize(("verso", "chiave"), [("avanti", "passo_avanti"), ("indietro", "passo_indietro")])
def test_il_passo_di_salto_dal_comando_come_nelle_impostazioni(finestra, monkeypatch, verso, chiave):
    # Rilievo R29: Ctrl e Maiuscolo con Q ed E rifiutavano sotto 0.1, con una
    # frase loro; il campo delle impostazioni porta a 0.1 e lo dice. Ora il
    # comando legge con valori.leggi_secondi, come il campo.
    nome = modulo.VOCI_DELLE_IMPOSTAZIONI[chiave][0]
    comando = finestra._comando_passo_avanti if verso == "avanti" else finestra._comando_passo_indietro
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("0.05"))
    comando()
    assert finestra.impostazioni[chiave] == 0.1 and _salvate(finestra)[chiave] == 0.1
    assert _ultima(finestra) == f"Il salto {verso} ora è di 0.1 secondi. {nome}: 0.05 è sotto il minimo, ho messo 0.1."
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("tanto"))
    comando()
    assert finestra.impostazioni[chiave] == 0.1
    assert _ultima(finestra) == f"{nome}: tanto non è un numero di secondi; scrivi per esempio 10 o 2.5, oppure minuti e secondi come 1:30."
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("1:30"))
    comando()
    assert finestra.impostazioni[chiave] == 90 and _ultima(finestra) == f"Il salto {verso} ora è di 90 secondi."


def test_le_righe_di_cartella_e_banco_non_chiedono_al_disco(finestra, monkeypatch, tmp_path):
    # Rilievo R30 della revisione 1 (3.31.31): la cartella delle
    # registrazioni e il banco dei suoni sono percorsi scelti, anche su un NAS;
    # la riga delle impostazioni li controllava nel filo della finestra, che
    # con il disco spento si fermava. Ora la riga dice l'ultimo esito noto, e
    # il controllo va in disparte; quando arriva diverso, la riga della
    # finestra delle impostazioni aperta si riscrive.
    rimandati = []
    monkeypatch.setattr(finestra, "_controlli_in_disparte", lambda lavoro, al_termine: rimandati.append((lavoro, al_termine)))
    cartella, banco = str(tmp_path / "NAS" / "Registrazioni"), str(tmp_path / "NAS" / "Banco.sf2")
    finestra.impostazioni["cartella_registrazioni"], finestra.impostazioni["banco_midi"] = cartella, banco
    monkeypatch.setattr(modulo.midi, "fluidsynth_presente", lambda: True)
    lista = _ListaFinta()
    finestra._impostazioni_aperte = lista
    nella_finestra = [True]

    def vietato(vera):
        def controlla(percorso):
            if nella_finestra[0]:
                raise AssertionError("il filo della finestra chiede al disco")
            return vera(percorso)
        return controlla

    monkeypatch.setattr(modulo.os.path, "isdir", vietato(modulo.os.path.isdir))
    monkeypatch.setattr(modulo.midi, "e_un_banco", vietato(modulo.midi.e_un_banco))
    assert finestra._riga_dell_impostazione("cartella_registrazioni") == f"Cartella delle registrazioni: {cartella}"
    assert finestra._riga_dell_impostazione("banco_midi") == "Banco dei suoni MIDI: Banco.sf2"
    # Una seconda domanda, col controllo ancora in corso, non ne avvia un altro.
    finestra._riga_dell_impostazione("banco_midi")
    assert len(rimandati) == 2
    # I controlli, nel loro filo, con il disco vero: i percorsi non ci sono.
    nella_finestra[0] = False
    esiti = [(al_termine, lavoro()) for lavoro, al_termine in rimandati]
    nella_finestra[0] = True
    rimandati.clear()
    for al_termine, esito in esiti:
        al_termine(esito)
    assert lista.righe == {"cartella_registrazioni": f"Cartella delle registrazioni: {cartella}, che non si trova",
        "banco_midi": f"Banco dei suoni MIDI: {banco}, che non si trova più"}
    # La riga riscritta ha chiesto un controllo nuovo: con lo stesso esito non
    # si riscrive di nuovo.
    lista.righe.clear()
    nella_finestra[0] = False
    for lavoro, al_termine in list(rimandati):
        al_termine(lavoro())
    assert lista.righe == {}
    finestra._impostazioni_aperte = None


def test_il_ramo_delle_registrazioni_in_rete_che_non_risponde(finestra, monkeypatch, suoni_annotati):
    # Rilievo R30: il ramo Registrazioni, con la cartella su un disco di rete
    # spento, si legge come i rami di rete della plancia: il lettore di rete,
    # con la sua attesa, e il ramo resta da riaprire.
    cartella = r"\\NAS\Musica\Registrazioni"
    finestra.impostazioni["cartella_registrazioni"] = cartella
    lette = []

    def leggi_in_rete(percorso, fermo=None, attesa=None):
        lette.append((percorso, attesa))
        raise modulo.NonRisponde(percorso)

    def contenuto(_percorso):
        raise AssertionError("la cartella di rete letta dal filo della finestra")

    monkeypatch.setattr(modulo, "leggi_in_rete", leggi_in_rete)
    monkeypatch.setattr(modulo.questo_pc, "contenuto", contenuto)
    dati = finestra._dati(finestra.nodo_registrazioni)
    finestra._carica(finestra.nodo_registrazioni, dati)
    assert lette == [(cartella, modulo.ATTESA_NELLA_PLANCIA)]
    assert not dati["caricato"] and finestra.albero.ItemHasChildren(finestra.nodo_registrazioni)
    assert suoni_annotati[-1] == "errore" and _ultima(finestra).startswith(f"{cartella} non risponde:")
    # Ctrl e Maiuscolo con R conta zero file, senza fermarsi.
    finestra._comando_vai_alle_registrazioni()
    assert _ultima(finestra) == "Registrazioni: ancora nessuna." and len(lette) == 2


def test_il_cammino_non_attraversa_la_plancia(finestra, monkeypatch):
    # Rilievo R33 della revisione 1 (3.31.34): _cammino cercava prima tutto
    # in avanti e poi tutto all'indietro, e con l'ancora sopra la voce col
    # fuoco ogni Maiuscolo con freccia scendeva fino in fondo alla plancia.
    # Ora le due direzioni avanzano alternate, e i passi sono la distanza.
    nomi = tuple(f"{n:03d}.mp3" for n in range(300))
    rock, = _playlist_di_prova(finestra, nomi)
    voci = [_voce_di(finestra, rock, n) for n in nomi[:3]]
    passi = []
    for nome in ("_dopo", "_prima"):
        vera = getattr(finestra, nome)
        monkeypatch.setattr(finestra, nome, lambda voce, vera=vera: (passi.append(voce), vera(voce))[1])
    assert finestra._cammino(voci[2], voci[0]) == [voci[2], voci[1], voci[0]]
    assert len(passi) <= 4
    passi.clear()
    assert finestra._cammino(voci[0], voci[2]) == voci
    assert len(passi) <= 4
    assert finestra._intervallo(voci[2], voci[0]) == voci
    assert finestra._cammino(voci[1], voci[1]) == [voci[1]]
    # Una voce che non c'e' piu': le due direzioni arrivano in fondo, e None.
    tolta = _voce_di(finestra, rock, nomi[-1])
    finestra.albero.Delete(tolta)
    assert finestra._cammino(voci[0], tolta) is None


def test_il_brano_che_suona_e_i_candidati_senza_tutta_la_plancia(finestra, monkeypatch):
    # Rilievo R34 della revisione 1 (3.31.35): a ogni cambio di brano
    # _voce_che_suona passava tutte le voci della plancia, anche nei rami
    # chiusi, e col casuale _candidati_in_plancia risaliva gli antenati di
    # ognuna. Ora la voce viene dall'indice dei file, e i candidati si
    # cercano scendendo fra le sole voci che si vedono.
    rock, grande = _playlist_di_prova(finestra, ("a.mp3", "b.mp3", "c.mp3"), tuple(f"{n:03d}.mp3" for n in range(200)))
    finestra.albero.Collapse(grande)
    a, b, c = (_voce_di(finestra, rock, n) for n in ("a.mp3", "b.mp3", "c.mp3"))
    brano_b = finestra._dati(b)["brano"]

    def vietata(*_argomenti, **_altri):
        raise AssertionError("tutta la plancia")

    monkeypatch.setattr(finestra, "_tutte_le_voci", vietata)
    assert finestra._voce_che_suona(brano=brano_b) == b
    contate = []
    vera = finestra._suonabile_in_plancia
    monkeypatch.setattr(finestra, "_suonabile_in_plancia", lambda voce: (contate.append(voce), vera(voce))[1])
    assert finestra._candidati_in_plancia(b) == [a, c]
    assert len(contate) < 20
    # Lo stesso brano in due voci che si vedono: vince la prima scendendo,
    # anche se nell'indice e' arrivata dopo.
    doppia = finestra._aggiungi_voce(rock, "brano", finestra._dati(b)["playlist"], brano_b, posizione=0)
    assert finestra._voce_che_suona(brano=brano_b) == doppia
    finestra.albero.Delete(doppia)
    assert finestra._voce_che_suona(brano=brano_b) == b
    # Un brano che non si vede: None.
    finestra.albero.Collapse(rock)
    assert finestra._voce_che_suona(brano=brano_b) is None


def test_i_marker_di_piu_file_in_una_passata(finestra, monkeypatch):
    # Rilievo R35 della revisione 1 (3.31.36): _salva_i_marker rinfrescava
    # una chiave per volta, e ognuna scorreva tutta la plancia: cancellando o
    # importando i marker di centinaia di file, chiavi per voci. Ora una
    # passata sola raccoglie le voci di tutte le chiavi.
    nomi = ("a.mp3", "b.mp3", "c.mp3", "d.mp3")
    rock, = _playlist_di_prova(finestra, nomi)
    voci = [_voce_di(finestra, rock, n) for n in nomi]
    chiavi = [finestra._chiave_della_voce(finestra._dati(v)) for v in voci]
    for voce, k in zip(voci[:3], chiavi[:3], strict=True):
        finestra.marcatori.aggiungi(k, 10.0, finestra._dati(voce)["brano"].percorso)
    passate = []
    vera = finestra._tutte_le_voci
    monkeypatch.setattr(finestra, "_tutte_le_voci", lambda *a, **k: (passate.append(1), vera(*a, **k))[1])
    finestra._salva_i_marker(*chiavi[:3])
    assert len(passate) == 1
    assert all(finestra.albero.ItemHasChildren(v) for v in voci[:3]) and not finestra.albero.ItemHasChildren(voci[3])
    # Le voci si rifanno davvero: tolti i marker, i rami spariscono.
    for k in chiavi[:3]:
        for marker in list(finestra.marcatori.elenco(k)):
            finestra.marcatori.togli(k, marker)
    finestra._salva_i_marker(*chiavi)
    assert len(passate) == 2
    assert not any(finestra.albero.ItemHasChildren(v) for v in voci)


def test_il_tasto_esponente_non_ha_un_comando(finestra):
    # Rilievo R40 della revisione 1 (3.31.40): con una tastiera che ha un
    # tasto per ², come la francese, isdigit lo prendeva per una cifra e
    # int dava un problema interno. Ora e' un tasto senza comando.
    _tasto(finestra, "²")
    assert _ultima(finestra) == "Il tasto ² non ha un comando."
    _tasto(finestra, "³", maiuscolo=True)
    assert _ultima(finestra) == "Maiuscolo+³ non ha un comando."


def test_la_riconta_guarda_solo_le_cartelle(finestra, monkeypatch, tmp_path):
    # Rilievo R41 della revisione 1 (3.31.41): dopo un file nel cestino
    # _riconta scorreva tutte le voci di Questo PC e di Questa rete, file
    # compresi, per tenere solo le cartelle. Ora le prende da
    # _cartelle_della_plancia, che nei file non entra.
    sotto = tmp_path / "sotto"
    sotto.mkdir()
    for nome in ("a.mp3", "b.mp3"):
        (sotto / nome).write_bytes(b"")
    (tmp_path / "c.mp3").write_bytes(b"")
    radice = finestra.albero.AppendItem(finestra.nodo_pc, "prova", data={"tipo": "cartella", "percorso": str(tmp_path), "caricato": False})
    finestra.albero.SetItemHasChildren(radice, True)
    finestra.albero.Expand(radice)
    voce_sotto = next(v for v in finestra._figli(radice) if finestra._dati(v)["tipo"] == "cartella")
    finestra.albero.Expand(voce_sotto)

    def vietata(*_argomenti, **_altri):
        raise AssertionError("tutte le voci, file compresi")

    monkeypatch.setattr(finestra, "_tutte_le_voci", vietata)
    finestra._riconta(str(sotto))
    assert finestra._dati(voce_sotto).get("toccata") and finestra._dati(radice).get("toccata")


def test_il_conto_della_selezione_non_la_ordina(finestra, monkeypatch):
    # Rilievo R42 della revisione 1 (3.31.42): per sapere quante voci sono
    # selezionate le si metteva in ordine, elencando i figli di ogni ramo
    # che ne contiene una: a ogni Maiuscolo con freccia, due volte per il
    # cruscotto, fino a tre per Invio o F11. Ora il conto non le ordina, e
    # Ctrl con le frecce neppure.
    nomi = tuple(f"{n:03d}.mp3" for n in range(50))
    rock, = _playlist_di_prova(finestra, nomi)
    voci = [_voce_di(finestra, rock, n) for n in nomi[:5]]
    finestra._seleziona(voci[0])
    finestra._imposta_la_selezione(voci)

    def vietata(*_argomenti, **_altri):
        raise AssertionError("la selezione si e' ordinata")

    monkeypatch.setattr(finestra, "_in_ordine", vietata)
    assert finestra._quante_selezionate() == 5
    finestra._di_la_selezione()
    assert _ultima(finestra) == "Selezionata: 000.mp3. 5 voci selezionate."
    assert finestra.righe_del_cruscotto()[0].startswith("Tasti per 5 voci selezionate")
    finestra._muovi_il_fuoco(wx.WXK_DOWN, allarga=False)
    assert finestra._quante_selezionate() == 5 and finestra._voce_corrente() == voci[1]
    monkeypatch.undo()
    assert finestra._voci_selezionate() == voci


def test_con_un_altro_meteora_aperto_l_aggiornamento_si_rimanda(finestra, monkeypatch):
    # Rilievo R120, scelta di Gabriele: lo script dell'aggiornamento aspetta
    # che non resti nessun MeTeOra.exe, e alla scadenza rinuncia lasciando
    # MeTeOra chiuso. Un lettore di rete appeso o una copia portatile lo fanno
    # fallire: la proposta si rimanda, come con le registrazioni.
    import GBUtils

    import lettore_di_rete

    aperte = []

    class Finta:
        def __init__(self, *argomenti, **_opzioni):
            aperte.append(argomenti)

        def __enter__(self):
            return self

        def __exit__(self, *_argomenti):
            return False

        def ShowModal(self):
            return wx.ID_NO

    monkeypatch.setattr(modulo, "FinestraAggiornamento", Finta)
    monkeypatch.setattr(modulo.sys, "frozen", True, raising=False)
    monkeypatch.setattr(modulo.sys, "executable", r"C:\Programmi\MeTeOra\MeTeOra.exe")
    monkeypatch.setattr(lettore_di_rete.lettori, "propri", lambda: {4000})
    processi = [("meteora.exe", os.getpid()), ("meteora.exe", 4000), ("nvda.exe", 5000)]
    monkeypatch.setattr(GBUtils, "_processi", lambda: processi)
    # Solo questo MeTeOra e un suo lettore libero: la proposta si fa.
    assert finestra.proponi_l_aggiornamento("3.31.0", "3.32.0", "novità", 120) is False and len(aperte) == 1
    # Un lettore abbandonato e ancora appeso: si rimanda.
    processi.append(("meteora.exe", 4001))
    assert finestra.proponi_l_aggiornamento("3.31.0", "3.32.0", "novità", 120) is False and len(aperte) == 1
    assert _ultima(finestra) == ("C'è MeTeOra 3.32.0: te lo propongo al prossimo avvio, perché un altro MeTeOra.exe è ancora aperto, "
        "forse una lettura di rete rimasta appesa, e l'aggiornamento non riuscirebbe.")
    assert finestra._statistiche.dati["conti"]["aggiornamenti_rimandati_per_un_altro_meteora"] == 1


def test_la_scrittura_di_un_tag_su_molti_file_si_annuncia(finestra, monkeypatch):
    # Rilievo R53, scelta di Gabriele: da FILE_PER_L_ANNUNCIO_DEI_TAG file in
    # su, prima di scrivere, la console dice in quanti; sotto, niente.
    scritti = []
    monkeypatch.setattr(modulo.tag, "scrivi", lambda percorso, chiave, valore: scritti.append(percorso))
    monkeypatch.setattr(finestra.schedario, "leggi_subito", lambda _percorso: None)
    monkeypatch.setattr(modulo, "DialogoTesto", _DialogoFinto("Raccolta"))
    album = {"nome": "Album", "chiave": "album", "valore": "", "testo": True}
    pochi = [rf"C:\m\{n}.mp3" for n in range(modulo.FILE_PER_L_ANNUNCIO_DEI_TAG - 1)]
    finestra._cambia_tag(pochi, album)
    righe = [_senza_ora(r) for r in finestra._righe]
    assert not any(r.startswith("Scrivo il tag") for r in righe) and righe[-1] == "Album di 19 file: Raccolta."
    molti = [rf"C:\m\{n}.mp3" for n in range(modulo.FILE_PER_L_ANNUNCIO_DEI_TAG)]
    finestra._cambia_tag(molti, album)
    righe = [_senza_ora(r) for r in finestra._righe]
    assert righe[-2:] == ["Scrivo il tag Album in 20 file: ci vuole qualche secondo.", "Album di 20 file: Raccolta."]
    assert len(scritti) == 39
