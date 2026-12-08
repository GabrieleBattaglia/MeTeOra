# MeTeOra, le prove: desktop nascosto, suoni muti, cartelle temporanee.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 30/09/2026: nasce con la tappa 1, sul modello di tests/conftest.py di Tornello. Nella 3.31.29 GuardiaInvio senza grazia. Nella 3.31.31 i controlli dei percorsi fatti subito.
# 10/11/2026, 3.5.0: la cartella delle registrazioni nella cartella della prova.
# 03/10/2026, 1.72.0: os.startfile vietato, perche' F1 apre il manuale nel browser.
# 04/10/2026, 1.75.0: il browser vietato e Donazione muta, per l'invito a offrire un caffe'.
# 20/10/2026, 1.105.0: la sintesi finta annota anche i testi che interrompono la voce, per Dove sono.
# 20/10/2026, 1.112.0: la Sentinella dei dischi non chiede niente ai dischi veri, e il MachineGuid non si legge.
# 22/10/2026, 1.116.0: PortAudio non si rilegge davvero, e le riletture si annotano.
# 27/10/2026, 1.116.2: si annotano anche i suoni del volume, fatti al volo.
# 03/11/2026, 1.119.0: la ricerca degli speaker Cast non parte, come se pychromecast non ci fosse.
# 05/11/2026, 3.2.0: yt-dlp e QuickJS nella cartella della prova, e mai chiamati davvero.
# 06/11/2026, 3.3.0: radio-browser mai interrogato, e gli indirizzi diretti di ogni prova per conto loro.
# 10/11/2026, 3.5.0: le registrazioni nella cartella della prova.
# 19/11/2026, 3.28.0: la cartella Testi nella cartella della prova, e l'archivio dei testi mai interrogato.

"""Le regole comuni delle prove.

Le finestre nascono su un desktop di Windows nascosto, creato prima che wx
ne crei una qualunque: Windows da' il primo piano anche a una finestra mai
mostrata quando riceve il fuoco, e senza questo passaggio le prove
ruberebbero il fuoco allo schermo di chi le lancia, con NVDA che ne legge i
titoli. Se il passaggio non riesce, la suite non parte.
Gli effetti sonori sono sostituiti da una funzione che li annota soltanto,
e il motore suona sull'uscita nulla: le prove non fanno rumore.
"""

import ctypes
import os
import sys
from ctypes import wintypes

import pytest

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RADICE)

NOME_DEL_DESKTOP = f"meteora_prove_{os.getpid()}"
GENERIC_ALL = 0x10000000
_DESKTOP = {}


def _user32():
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.CreateDesktopW.restype = wintypes.HANDLE
    user32.CreateDesktopW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p]
    user32.SetThreadDesktop.restype = wintypes.BOOL
    user32.SetThreadDesktop.argtypes = [wintypes.HANDLE]
    return user32


def pytest_configure(config):
    """Il passaggio al desktop nascosto, prima che le prove creino wx.App."""
    if sys.platform != "win32" or _DESKTOP:
        return
    user32 = _user32()
    desktop = user32.CreateDesktopW(NOME_DEL_DESKTOP, None, None, 0, GENERIC_ALL, None)
    if not desktop:
        raise pytest.UsageError(f"Le prove non partono: il desktop nascosto non si crea (errore {ctypes.get_last_error()}).")
    if not user32.SetThreadDesktop(desktop):
        raise pytest.UsageError(f"Le prove non partono: il passaggio al desktop nascosto non riesce (errore {ctypes.get_last_error()}).")
    _DESKTOP["maniglia"] = desktop


@pytest.fixture(autouse=True)
def suoni_annotati(monkeypatch):
    """Ogni effetto sonoro finisce in una lista invece che negli altoparlanti."""
    import suoni

    suonati = []

    def annota(evento, volume=0.5, sync=False):
        assert evento in suoni.EVENTI, f"evento sconosciuto: {evento}"
        suonati.append(evento)
        return True

    monkeypatch.setattr(suoni, "suona", annota)
    return suonati


@pytest.fixture(autouse=True)
def lettore_di_rete_spento(monkeypatch):
    """Le prove fingono la rete nel loro processo: il lettore di rete in un
    processo a parte (2.7.2) non vedrebbe le loro finte, e le letture si
    fanno in un filo, come fino alla 2.7.1. Le prove del lettore lo riaccendono."""
    import lettore_di_rete

    monkeypatch.setattr(lettore_di_rete, "ATTIVO", False)


@pytest.fixture(autouse=True)
def startfile_vietato(monkeypatch):
    """os.startfile non apre mai niente durante le prove: un browser, come
    quello del manuale di F1, comparirebbe davanti a chi le lancia e NVDA ne
    leggerebbe il titolo. Una prova che lo chiama senza sostituirlo fallisce."""

    def vietato(*argomenti, **opzioni):
        raise AssertionError(f"os.startfile chiamato da una prova senza sostituirlo: {argomenti}")

    monkeypatch.setattr(os, "startfile", vietato, raising=False)


@pytest.fixture(autouse=True)
def browser_vietato(monkeypatch):
    """webbrowser.open non apre mai niente durante le prove, come os.startfile:
    il pulsante Dona con PayPal lo chiama."""
    import webbrowser

    def vietato(*argomenti, **opzioni):
        raise AssertionError(f"webbrowser.open chiamato da una prova senza sostituirlo: {argomenti}")

    monkeypatch.setattr(webbrowser, "open", vietato)


@pytest.fixture(autouse=True)
def donazione_muta(monkeypatch):
    """Donazione di GBUtils non da' mai il testo: l'invito aprirebbe una
    finestra modale che fermerebbe la suite. Dalla 1.102.4 lo apre solo la
    voce delle impostazioni; le prove dell'invito la sostituiscono a loro
    volta."""
    import GBUtils

    monkeypatch.setattr(GBUtils, "Donazione", lambda *argomenti, **opzioni: None)


@pytest.fixture(autouse=True)
def speaker_non_cercati(monkeypatch):
    """La finestra, all'avvio, cerca gli speaker Cast con mDNS: nelle prove
    pychromecast fa finta di mancare, e niente va sulla rete di casa. Le
    prove degli speaker mettono la loro ricerca finta (1.119.0)."""
    import trasmissione

    monkeypatch.setattr(trasmissione, "disponibile", lambda: False)


@pytest.fixture(autouse=True)
def indirizzi_senza_rete(monkeypatch, tmp_path):
    """Gli indirizzi in rete (3.2.0): yt-dlp e QuickJS stanno nella cartella
    della prova, cosi' le righe dei componenti non dipendono dalla macchina,
    yt-dlp non si chiama e GitHub non si interroga; i flussi trovati non
    passano da una prova all'altra. Le prove degli indirizzi mettono le loro
    risposte finte."""
    import indirizzi

    def vietato(*argomenti, **opzioni):
        raise indirizzi.ErroreIndirizzo("nelle prove yt-dlp non si chiama")

    def senza_github():
        raise OSError("nelle prove GitHub non si interroga")

    monkeypatch.setattr(indirizzi, "cartella_di_ytdlp", lambda: str(tmp_path / "componenti" / "yt-dlp"))
    monkeypatch.setattr(indirizzi, "cartella_di_quickjs", lambda: str(tmp_path / "componenti" / "quickjs"))
    monkeypatch.setattr(indirizzi, "_esegui", vietato)
    monkeypatch.setattr(indirizzi, "ultima_versione", senza_github)
    monkeypatch.setattr(indirizzi, "_flussi", {})
    monkeypatch.setattr(indirizzi, "_diretti", {})
    # I flussi di YouTube non si provano in rete (3.30.2): nessuno e'
    # rifiutato. Chi conta i rifiuti lo mette la finestra della prova, e a
    # fine prova si toglie.
    monkeypatch.setattr(indirizzi, "_rifiutato", lambda flusso, attesa=None: False)
    monkeypatch.setattr(indirizzi, "al_rifiuto", None)
    # La finestra della prova, chiudendosi, chiude gli indirizzi: la prova
    # dopo li ritrova aperti.
    monkeypatch.setattr(indirizzi, "_chiuso", False)


@pytest.fixture(autouse=True)
def invio_senza_grazia(monkeypatch):
    """GuardiaInvio di GBwx (3.31.29) senza la grazia di Windows: le prove
    mandano gli Invio uno dopo l'altro, subito dopo aver costruito il
    dialogo. Le prove della guardia mettono la loro."""
    import GBwx

    monkeypatch.setattr(GBwx, "_grazia_invio", lambda: 0.0)


@pytest.fixture(autouse=True)
def registrazioni_nella_prova(monkeypatch, tmp_path):
    """Le registrazioni (3.5.0) vanno nella cartella della prova, non accanto ai sorgenti."""
    import registrazioni

    monkeypatch.setattr(registrazioni, "cartella", lambda: str(tmp_path / "Registrazioni"))


@pytest.fixture(autouse=True)
def testi_nella_prova(monkeypatch, tmp_path):
    """La cartella Testi del karaoke dal video (3.28.0) nella cartella della
    prova, e l'archivio dei testi mai interrogato: le prove che lo vogliono
    mettono le loro risposte finte."""
    import karaoke_dal_video
    import testi_dei_video

    monkeypatch.setattr(testi_dei_video, "_base", str(tmp_path / "Registrazioni"))

    def senza_rete(domanda, attesa):
        raise OSError("l'archivio dei testi non si interroga nelle prove")

    monkeypatch.setattr(karaoke_dal_video, "_chiedi", senza_rete)


@pytest.fixture(autouse=True)
def radio_senza_rete(monkeypatch):
    """Le radio (3.3.0): radio-browser non si interroga mai; le prove delle
    radio mettono le loro risposte finte."""
    import radio

    def vietato(*argomenti, **opzioni):
        raise radio.ErroreRadio("nelle prove radio-browser non si interroga")

    monkeypatch.setattr(radio, "_chiedi", vietato)
    monkeypatch.setattr(radio, "_server", [])


@pytest.fixture(autouse=True)
def riletture_annotate(monkeypatch):
    """rileggi_dispositivi_audio di GBUtils chiude il mixer e riapre
    PortAudio: nelle prove si annota soltanto, e risponde che niente e'
    cambiato (1.116.0). La lista delle riletture e' il valore della fixture."""
    import GBUtils

    riletture = []

    def rileggi():
        riletture.append(True)
        return {"prima": 0, "dopo": 0, "arrivate": [], "sparite": [], "mixer": None}

    monkeypatch.setattr(GBUtils, "rileggi_dispositivi_audio", rileggi)
    return riletture


@pytest.fixture(autouse=True)
def dischi_non_guardati(monkeypatch):
    """Chi risponde a una lettera non si sa, come per una condivisione
    scritta per esteso: la Sentinella, che guarda il disco di ogni file che
    la finestra suona, aggiunge o legge, non chiede niente ai dischi veri, e
    il file dei dischi non cambia da solo (1.112.0). Le prove della
    protezione dei dischi la sostituiscono a loro volta. Anche il MachineGuid
    non si legge: il file dei dischi e' lo stesso su ogni computer."""
    import pulizia

    monkeypatch.setattr(pulizia, "_identita", lambda _radice: None)
    monkeypatch.setattr(pulizia, "guid_del_computer", lambda: "")


@pytest.fixture(autouse=True)
def livelli_annotati(monkeypatch):
    """I beep dei livelli della plancia, che Acusticator crea al momento,
    finiscono in una lista loro: le profondita' suonate."""
    import suoni

    livelli = []
    monkeypatch.setattr(suoni, "livello", lambda profondita, volume=0.5: livelli.append(profondita) or True)
    return livelli


@pytest.fixture(autouse=True)
def equalizzatore_annotato(monkeypatch):
    """I suoni dell'equalizzatore fatti al volo, U e I per la banda e O e P
    per il guadagno, finiscono in una lista: ("banda", indice) o
    ("guadagno", dB); dalla 1.116.2 anche quelli di piu' e meno, come
    ("volume", volume nuovo)."""
    import suoni

    suonati = []
    monkeypatch.setattr(suoni, "banda", lambda indice, volume=0.5: suonati.append(("banda", indice)) or True)
    monkeypatch.setattr(suoni, "guadagno", lambda db, volume=0.5: suonati.append(("guadagno", db)) or True)
    monkeypatch.setattr(suoni, "volume_della_musica", lambda valore, volume=0.5: suonati.append(("volume", valore)) or True)
    return suonati


@pytest.fixture(autouse=True)
def sintesi_finta(monkeypatch):
    """La sintesi dei sottotitoli non parla mai: le uscite sono finte. Si
    aprono quelle in presenti, sono attive quelle vere in attive (la voce di
    Windows, aperta, lo e' sempre), e i testi detti finiscono in detti, come
    (chiave, testo), e anche in interrotti se interrompono la voce, quelli
    mandati al braille in braille. Le prove cambiano presenti e attive a
    piacere."""
    import types

    import GBsintesi

    stato = types.SimpleNamespace(detti=[], interrotti=[], braille=[], presenti={"nvda", "jaws", "sapi5"}, attive={"nvda": True, "jaws": False})

    class Finta:
        def __init__(self, chiave):
            self.chiave = chiave

        def is_active(self):
            return stato.attive.get(self.chiave, False)

        def speak(self, testo, interrupt=False):
            stato.detti.append((self.chiave, testo))
            if interrupt:
                stato.interrotti.append((self.chiave, testo))

        def braille(self, testo):
            # Come in accessible_output2: la voce di Windows il braille non ce l'ha.
            if self.chiave != "sapi5":
                stato.braille.append((self.chiave, testo))

    monkeypatch.setattr(GBsintesi, "_crea", lambda chiave: Finta(chiave) if chiave in stato.presenti else None)
    return stato


@pytest.fixture(scope="session")
def app():
    import wx

    applicazione = wx.App(False)
    yield applicazione


@pytest.fixture
def finestra(app, tmp_path):
    """Una finestra vera, mai mostrata, con i dati in una cartella temporanea
    e il motore sull'uscita nulla."""
    from finestra import Finestra

    f = Finestra(ao="null", cartella_dati=str(tmp_path))
    # Senza la precedenza ai tasti (2.7.1): le prove premono tasti in fila e
    # aspettano subito il lavoro in disparte. La prova sua la rimette.
    f._precedenza_ai_tasti = 0.0
    # Gli alberi delle cartelle si leggono subito, nel filo della prova
    # (3.31.6): X su una cartella suona prima che il comando torni, come
    # quando la lettura stava nel filo della finestra. Le prove della lettura
    # in disparte rimettono un lavoro che aspetta.
    f._alberi_in_disparte = lambda lavoro, al_termine: al_termine(lavoro())
    # Anche i controlli dei percorsi scelti nelle impostazioni (3.31.31): la
    # riga dice subito se la cartella o il banco ci sono.
    f._controlli_in_disparte = lambda lavoro, al_termine: al_termine(lavoro())
    yield f
    if not f._chiusa:
        f.Close(force=True)
    f.Destroy()
