# MeTeOra, le prove dell'istanza unica e delle associazioni dei formati: pipe di prova e registro finto.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 04/10/2026: nasce con la 1.91.0. Nella 1.113.0 le associazioni delle playlist M3U e PLS. Nella 2.0.3 ferma che libera la pipe (issue 36). Nella 2.0.4 InstallDelete dell'installatore (issue 35). Nella 3.31.0 le copie partite insieme e MultiSelectModel.

"""La pipe ha un nome solo per la prova, mai quello del MeTeOra che magari e'
aperto; il registro di Windows e' finto, in memoria: niente di vero si tocca."""

import contextlib
import ctypes
import os
import threading
import time
import uuid
from ctypes import wintypes

import associazioni
import formati
import installazione
import istanza


def _nome_di_prova():
    return rf"\\.\pipe\MeTeOra-prova-{uuid.uuid4().hex}"


def test_la_seconda_copia_passa_i_file_alla_prima(tmp_path):
    nome = _nome_di_prova()
    ricevuti, arrivati = [], threading.Event()

    def ricevi(percorsi):
        ricevuti.append(percorsi)
        arrivati.set()

    # Nessuna prima copia: manda dice di no.
    assert istanza.manda(["a.mp3"], nome) is False
    prima = istanza.Ascolto(ricevi, nome)
    try:
        assert prima.attiva
        # Una seconda copia che parte nello stesso istante non ascolta.
        assert istanza.Ascolto(ricevi, nome).attiva is False
        brano = tmp_path / "brano.mp3"
        assert istanza.manda([str(brano), "relativo.flac"], nome) is True
        assert arrivati.wait(10)
        assert ricevuti == [[str(brano), os.path.abspath("relativo.flac")]]
        # Anche senza file, per portare MeTeOra in primo piano.
        arrivati.clear()
        assert istanza.manda([], nome) is True
        assert arrivati.wait(10) and ricevuti[-1] == []
    finally:
        prima.ferma()
    assert istanza.manda(["dopo.mp3"], nome) is False


def test_le_copie_partite_insieme_diventano_una(monkeypatch):
    # 3.31.0, segnalato da Marco Bernini: la prima copia ascolta subito, e
    # cio' che arriva prima della finestra aspetta consegna_a.
    nome = _nome_di_prova()
    prima = istanza.avvia(["uno.mp3"], nome)
    try:
        assert prima is not None and prima.attiva
        # Una seconda copia passa i suoi file, e torna None: si chiude.
        assert istanza.avvia(["due.mp3"], nome) is None
        # La terza ha perso l'attimo: la sua prima manda non trova nessuno,
        # la pipe non la prende, e riprova finche' la prima non risponde.
        vera, tentativi = istanza.manda, []

        def manda(percorsi, nome_della_pipe=None):
            tentativi.append(percorsi)
            return len(tentativi) > 2 and vera(percorsi, nome_della_pipe)

        monkeypatch.setattr(istanza, "manda", manda)
        monkeypatch.setattr(istanza, "PASSO_DELL_ATTESA", 0.01)
        assert istanza.avvia(["tre.mp3"], nome) is None and len(tentativi) == 3
        monkeypatch.setattr(istanza, "manda", vera)
        # manda torna appena ha scritto: il filo dell'ascolto legge subito dopo.
        fine = time.monotonic() + 10
        while len(prima._in_attesa) < 2 and time.monotonic() < fine:
            time.sleep(0.01)
        arrivati = threading.Event()
        dopo = []
        assert prima.consegna_a(lambda percorsi: dopo.append(percorsi) or arrivati.set()) == [[os.path.abspath("due.mp3")], [os.path.abspath("tre.mp3")]]
        assert istanza.manda(["quattro.mp3"], nome) is True
        assert arrivati.wait(10) and dopo == [[os.path.abspath("quattro.mp3")]]
        assert prima.consegna_a(dopo.append) == []
    finally:
        prima.ferma()


def test_senza_risposta_si_parte_lo_stesso(monkeypatch):
    # La pipe e' di un altro, che non risponde: dopo l'attesa si parte, con
    # un ascolto non attivo, come prima della 3.31.0.
    nome = _nome_di_prova()
    altro = istanza.Ascolto(None, nome)
    monkeypatch.setattr(istanza, "manda", lambda percorsi, nome_della_pipe=None: False)
    try:
        ascolto = istanza.avvia(["a.mp3"], nome, attesa=0.2)
        assert ascolto is not None and ascolto.attiva is False
        ascolto.ferma()
    finally:
        altro.ferma()


def test_la_pipe_lasciata_libera_si_prende(monkeypatch):
    # Revisione della 3.31.0: se la copia che ha la pipe si chiude mentre
    # un'altra aspetta, quella che aspetta la prende, senza aspettare tutto.
    nome = _nome_di_prova()
    altro = istanza.Ascolto(None, nome)
    monkeypatch.setattr(istanza, "manda", lambda percorsi, nome_della_pipe=None: False)
    monkeypatch.setattr(istanza, "PASSO_DELL_ATTESA", 0.01)
    threading.Timer(0.2, altro.ferma).start()
    inizio = time.monotonic()
    ascolto = istanza.avvia(["a.mp3"], nome, attesa=10)
    try:
        assert ascolto is not None and ascolto.attiva and time.monotonic() - inizio < 5
    finally:
        ascolto.ferma()


def test_il_nome_della_pipe(monkeypatch):
    monkeypatch.setenv("METEORA_ISTANZA", "banco")
    assert istanza.nome() == r"\\.\pipe\banco"
    monkeypatch.delenv("METEORA_ISTANZA")
    monkeypatch.setenv("USERNAME", "gabriele")
    assert istanza.nome() == r"\\.\pipe\MeTeOra-gabriele"


class _RegistroFinto:
    """Il poco di winreg che serve, con le chiavi in un dizionario."""

    HKEY_CURRENT_USER = "HKCU"
    KEY_WRITE, KEY_READ, REG_SZ = 1, 2, 1

    def __init__(self):
        self.chiavi = {}

    class _Chiave:
        def __init__(self, registro, percorso):
            self.registro, self.percorso = registro, percorso

        def __enter__(self):
            return self

        def __exit__(self, *_argomenti):
            return False

    def CreateKeyEx(self, _radice, percorso, _riservato=0, _accesso=0):
        parti = percorso.split("\\")
        for i in range(1, len(parti) + 1):
            self.chiavi.setdefault("\\".join(parti[:i]).lower(), {})
        return self._Chiave(self, percorso.lower())

    def OpenKey(self, _radice, percorso, _riservato=0, _accesso=0):
        if percorso.lower() not in self.chiavi:
            raise FileNotFoundError(percorso)
        return self._Chiave(self, percorso.lower())

    def SetValueEx(self, chiave, nome, _riservato, _tipo, valore):
        self.chiavi[chiave.percorso][nome] = valore

    def QueryValueEx(self, chiave, nome):
        if nome not in self.chiavi[chiave.percorso]:
            raise FileNotFoundError(nome)
        return self.chiavi[chiave.percorso][nome], self.REG_SZ

    def DeleteValue(self, chiave, nome):
        if nome not in self.chiavi[chiave.percorso]:
            raise FileNotFoundError(nome)
        del self.chiavi[chiave.percorso][nome]

    def EnumKey(self, chiave, indice):
        figlie = sorted({k[len(chiave.percorso) + 1:].split("\\")[0] for k in self.chiavi if k.startswith(chiave.percorso + "\\")})
        if indice >= len(figlie):
            raise OSError("niente altro")
        return figlie[indice]

    def DeleteKey(self, _radice, percorso):
        percorso = percorso.lower()
        if any(k.startswith(percorso + "\\") for k in self.chiavi):
            raise OSError("ha delle sottochiavi")
        self.chiavi.pop(percorso, None)


def test_le_associazioni_si_scrivono_e_si_tolgono(monkeypatch):
    monkeypatch.setattr(associazioni, "_avvisa_windows", lambda: None)
    reg = _RegistroFinto()
    # Un altro programma ha gia' i suoi valori per .mp3.
    reg.CreateKeyEx("HKCU", r"Software\Classes\.mp3\OpenWithProgids")
    reg.chiavi[r"software\classes\.mp3\openwithprogids"]["VLC.mp3"] = ""
    eseguibile = r"C:\Programmi\MeTeOra\MeTeOra.exe"
    quante = associazioni.registra(eseguibile, reg)
    # Dalla 1.113.0 anche le playlist, con il loro ProgID.
    assert quante == len(formati.TUTTI) + len(formati.PLAYLIST)
    for estensione in (".m3u", ".m3u8", ".pls"):
        assert reg.chiavi[rf"software\classes\{estensione}\openwithprogids"] == {"MeTeOra.Playlist": ""}
    assert reg.chiavi[r"software\classes\meteora.playlist"][""] == "Playlist per MeTeOra"
    comando = reg.chiavi[r"software\classes\applications\meteora.exe\shell\open\command"][""]
    assert comando == f'"{eseguibile}" "%1"'
    assert ".mp3" in reg.chiavi[r"software\classes\applications\meteora.exe\supportedtypes"]
    assert reg.chiavi[r"software\classes\.mp3\openwithprogids"] == {"VLC.mp3": "", "MeTeOra.Audio": ""}
    assert "MeTeOra.Video" in reg.chiavi[r"software\classes\.mkv\openwithprogids"]
    assert reg.chiavi[r"software\meteora\capabilities\fileassociations"][".flac"] == "MeTeOra.Audio"
    assert reg.chiavi[r"software\registeredapplications"]["MeTeOra"] == r"Software\MeTeOra\Capabilities"
    # Dalla 3.31.0 il verbo Apri vale per qualunque numero di file selezionati.
    for verbo in (r"applications\meteora.exe", "meteora.audio", "meteora.video", "meteora.playlist"):
        assert reg.chiavi[rf"software\classes\{verbo}\shell\open"]["MultiSelectModel"] == "Player"
    associazioni.togli(reg)
    # Resta solo cio' che non e' di MeTeOra.
    assert reg.chiavi[r"software\classes\.mp3\openwithprogids"] == {"VLC.mp3": ""}
    assert not any("meteora" in k for k in reg.chiavi)
    assert "MeTeOra" not in reg.chiavi.get(r"software\registeredapplications", {})
    # Togliere di nuovo non rompe niente.
    associazioni.togli(reg)


def test_la_selezione_multipla_a_chi_aveva_gia_associato(monkeypatch):
    # 3.31.0: all'avvio, chi aveva associato i formati con una versione di
    # prima prende MultiSelectModel, senza associare niente di nuovo.
    avvisi = []
    monkeypatch.setattr(associazioni, "_avvisa_windows", lambda: avvisi.append(True))
    reg = _RegistroFinto()
    eseguibile = r"C:\Programmi\MeTeOra\MeTeOra.exe"
    assert associazioni.aggiorna(eseguibile, reg) is False and reg.chiavi == {} and avvisi == []
    associazioni.registra(eseguibile, reg)
    avvisi.clear()
    verbi = [k for k in reg.chiavi if k.endswith(r"\shell\open")]
    assert len(verbi) == 4
    for verbo in verbi:
        del reg.chiavi[verbo]["MultiSelectModel"]
    # Un altro eseguibile, come una copia di prova, non tocca niente.
    assert associazioni.aggiorna(r"D:\prova\MeTeOra.exe", reg) is False
    assert all("MultiSelectModel" not in reg.chiavi[v] for v in verbi)
    assert associazioni.aggiorna(eseguibile, reg) is True and avvisi == [True]
    assert all(reg.chiavi[v]["MultiSelectModel"] == "Player" for v in verbi)
    # Gia' a posto: niente da scrivere.
    assert associazioni.aggiorna(eseguibile, reg) is False and avvisi == [True]


def test_ferma_non_si_appende():
    # 1.96.11: se fermando l'ascolto resta una pipe che nessuno serve, come
    # quando il filo dell'ascolto ne ha appena preparata una nuova, la sveglia
    # non ci resta appesa: Client vi aspettava la sfida per sempre.
    import _winapi
    from multiprocessing.connection import BUFSIZE, Listener

    nome = _nome_di_prova()
    ascolto = istanza.Ascolto.__new__(istanza.Ascolto)
    ascolto._nome = nome
    ascolto._fermo = False
    ascolto._mutex = None
    ascolto._ricevi = lambda percorsi: None
    ascolto._in_attesa = []
    ascolto._serratura = threading.Lock()
    ascolto._ascoltatore = Listener(nome, family="AF_PIPE", authkey=istanza._chiave(nome))
    ascolto._filo = threading.Thread(target=ascolto._ascolta, daemon=True)
    ascolto._filo.start()
    in_piu = _winapi.CreateNamedPipe(nome, _winapi.PIPE_ACCESS_DUPLEX | _winapi.FILE_FLAG_OVERLAPPED,
        _winapi.PIPE_TYPE_MESSAGE | _winapi.PIPE_READMODE_MESSAGE | _winapi.PIPE_WAIT, _winapi.PIPE_UNLIMITED_INSTANCES,
        BUFSIZE, BUFSIZE, _winapi.NMPWAIT_WAIT_FOREVER, _winapi.NULL)
    try:
        filo = threading.Thread(target=ascolto.ferma, daemon=True)
        filo.start()
        filo.join(5)
        assert not filo.is_alive()
    finally:
        _winapi.CloseHandle(in_piu)


def test_ferma_libera_la_pipe():
    # Issue 36 (2.0.3): ferma sblocca il filo prima di chiudere il Listener,
    # e la pipe torna libera subito, ciclo dopo ciclo; con l'ordine di prima
    # una volta ogni cento o trecento cicli un'istanza restava aperta, e
    # nello stesso processo nessuno poteva piu' ascoltare con quel nome.
    nome = _nome_di_prova()
    for giro in range(20):
        ascolto = istanza.Ascolto(lambda percorsi: None, nome)
        assert ascolto.attiva, giro
        ascolto.ferma()
        assert not ascolto._filo.is_alive(), giro


def _mutex_aperto(nome_del_mutex):
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.OpenMutexW.restype = wintypes.HANDLE
    kernel32.OpenMutexW.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
    maniglia = kernel32.OpenMutexW(0x00100000, False, nome_del_mutex)  # SYNCHRONIZE
    if maniglia:
        kernel32.CloseHandle(wintypes.HANDLE(maniglia))
    return bool(maniglia)


def test_il_mutex_per_l_installatore(monkeypatch):
    # 1.97.0: la prima copia tiene il mutex che AppMutex di MeTeOra.iss
    # cerca; con METEORA_ISTANZA, uno di prova, e mai quello vero.
    monkeypatch.setenv("METEORA_ISTANZA", f"prova-mutex-{uuid.uuid4().hex}")
    mutex = istanza.nome_del_mutex()
    assert mutex.startswith("MeTeOra-prova-mutex-")
    ascolto = istanza.Ascolto(lambda _percorsi: None)
    try:
        assert ascolto.attiva and _mutex_aperto(mutex)
    finally:
        ascolto.ferma()
    assert not _mutex_aperto(mutex)
    # Le prove che danno il nome della pipe non lo tengono.
    ascolto = istanza.Ascolto(lambda _percorsi: None, _nome_di_prova())
    try:
        assert ascolto._mutex is None
    finally:
        ascolto.ferma()
    monkeypatch.delenv("METEORA_ISTANZA")
    assert istanza.nome_del_mutex() == "MeTeOra"
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "MeTeOra.iss"), encoding="utf-8") as f:
        assert "AppMutex=MeTeOra\n" in f.read()


def test_la_versione_in_app_installate():
    # 1.97.0: dopo un aggiornamento automatico la voce del setup dice la
    # versione vera, ma solo se e' quella di questa cartella.
    reg = _RegistroFinto()
    cartella = r"C:\Users\prova\AppData\Local\Programs\MeTeOra"
    assert installazione.aggiorna_la_versione("1.97.0", cartella, reg) is False
    with reg.CreateKeyEx(reg.HKEY_CURRENT_USER, installazione.CHIAVE) as chiave:
        reg.SetValueEx(chiave, "InstallLocation", 0, reg.REG_SZ, cartella + "\\")
        reg.SetValueEx(chiave, "DisplayVersion", 0, reg.REG_SZ, "1.96.0")
    assert installazione.aggiorna_la_versione("1.97.0", r"D:\MeTeOra portatile", reg) is False
    assert installazione.aggiorna_la_versione("1.97.0", cartella.upper(), reg) is True
    assert reg.chiavi[installazione.CHIAVE.lower()]["DisplayVersion"] == "1.97.0"
    assert installazione.aggiorna_la_versione("1.97.0", cartella, reg) is False
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "MeTeOra.iss"), encoding="utf-8") as f:
        app_id = next(r for r in f.read().splitlines() if r.startswith("AppId="))
    assert installazione.CHIAVE.endswith("\\" + app_id[len("AppId={"):] + "_is1")


def test_l_installatore_toglie_prima_la_cartella_interna():
    # Issue 35 (2.0.4): installando sopra un MeTeOra aggiornato da solo, il
    # manifesto vecchio in _internal farebbe cancellare a pulisci_residui i
    # file nuovi; l'installatore toglie prima _internal, come la
    # disinstallazione, e mai i dati, che stanno accanto all'eseguibile.
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "MeTeOra.iss"), encoding="utf-8") as f:
        righe = [r.strip() for r in f.read().splitlines()]
    inizio = righe.index("[InstallDelete]")
    sezione = [r for r in righe[inizio + 1:righe.index("[Files]")] if r and not r.startswith(";")]
    assert sezione == ['Type: filesandordirs; Name: "{app}\\_internal"', 'Type: filesandordirs; Name: "{app}\\_internal_vecchio"']


def test_una_pipe_d_altri_non_blocca_la_copia_nuova():
    # Rilievo R119: una pipe con un'altra chiave dava AuthenticationError,
    # che manda non prendeva, e una pipe che accetta e tace lasciava Client
    # ad aspettare la sfida per sempre.
    from multiprocessing.connection import Listener

    for chiave in (b"un'altra chiave", None):
        nome = _nome_di_prova()
        altro = Listener(nome, family="AF_PIPE", authkey=chiave)
        accettate = []

        def accetta(altro=altro, accettate=accettate):
            # Con la chiave sbagliata accept solleva, di proposito.
            with contextlib.suppress(Exception):
                accettate.append(altro.accept())

        filo = threading.Thread(target=accetta, daemon=True)
        filo.start()
        try:
            partenza = time.monotonic()
            assert istanza.manda(["a.mp3"], nome, limite=1.0) is False
            assert time.monotonic() - partenza < 5
        finally:
            filo.join(5)
            for connessione in accettate:
                connessione.close()
            altro.close()


def test_una_sottochiave_che_non_si_cancella_non_blocca_il_togli():
    # Rilievo R121: EnumKey(chiave, 0) a ogni giro rendeva sempre la
    # sottochiave rimasta, e il ciclo non finiva piu'.
    reg = _RegistroFinto()
    reg.CreateKeyEx("HKCU", r"Software\MeTeOra\Ferma")
    reg.CreateKeyEx("HKCU", r"Software\MeTeOra\Libera")
    vera = reg.DeleteKey

    def cancella(radice, percorso):
        if percorso.lower().endswith("ferma"):
            raise PermissionError(percorso)
        vera(radice, percorso)

    reg.DeleteKey = cancella
    finito = threading.Event()
    filo = threading.Thread(target=lambda: (associazioni._cancella_albero(reg, r"Software\MeTeOra"), finito.set()), daemon=True)
    filo.start()
    assert finito.wait(5)
    assert r"software\meteora\libera" not in reg.chiavi and r"software\meteora\ferma" in reg.chiavi
