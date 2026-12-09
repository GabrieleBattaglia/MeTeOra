# MeTeOra, l'istanza unica: la seconda copia passa i file alla prima e si chiude.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 04/10/2026: nasce con la 1.91.0, tappa 12 d del piano. Nella 1.96.11 la sveglia dell'ascolto senza stretta di mano. Nella 1.97.0 il mutex che l'installatore riconosce. Nella 2.0.3 ferma sblocca il filo prima di chiudere il Listener (issue 36). Nella 3.31.0 l'ascolto subito, con avvia e consegna_a: le copie partite insieme da Esplora risorse diventano una. Nella 3.31.110 la stretta di mano con un tempo massimo e la chiave sbagliata presa.

"""L'istanza unica di MeTeOra (1.91.0).

Aprire un file da Esplora risorse lancia MeTeOra con il percorso del file.
Se MeTeOra e' gia' aperto, la copia nuova non deve aprire una seconda
finestra: con manda() passa i percorsi alla prima, attraverso una pipe con
nome di Windows, le permette di venire in primo piano e si chiude. La prima
copia, con Ascolto, riceve i percorsi in un filo suo e li consegna a chi
ascolta, che li porta nel filo della finestra.
La pipe e' per utente, e chiede una chiave, che pero' si ricava dal nome
della pipe: protegge dagli errori, non da un programma che voglia parlarci.
La protezione vera e' che la pipe, creata senza attributi di sicurezza, si
apre in scrittura solo dallo stesso utente (3.31.110, rilievo R119).
Sul filo passano solo byte JSON, non oggetti di Python: niente pickle, che
eseguirebbe codice di chi scrive. La variabile d'ambiente METEORA_ISTANZA
cambia il nome della pipe, per le prove e i banchi: cosi' non parlano con
il MeTeOra che magari e' aperto.
La prima copia tiene anche un mutex con nome (1.97.0): l'installatore e il
disinstallatore di Inno Setup lo cercano, con AppMutex di MeTeOra.iss, e
chiedono di chiudere MeTeOra prima di toccarne i file.
Dalla 3.31.0 l'ascolto parte subito, con avvia(), prima ancora della
finestra: piu' file aperti insieme da Esplora risorse lanciano una copia
per file, quasi nello stesso istante, e prima ciascuna, non trovando
nessuno in ascolto, diventava un MeTeOra che suonava il suo file
(segnalato da Marco Bernini). Ora la prima che prende la pipe resta; le
altre, che non la possono piu' prendere, le passano i file e si chiudono.
Cio' che arriva prima che la finestra sia pronta aspetta, e consegna_a()
lo restituisce tutto insieme.
"""

import contextlib
import ctypes
import hashlib
import json
import os
import threading
import time
from ctypes import wintypes
from multiprocessing import AuthenticationError
from multiprocessing.connection import Client, Listener

# AllowSetForegroundWindow: qualunque processo, cioe' la prima copia.
_ASFW_ANY = -1
# Quante volte ferma() sblocca il filo dell'ascolto, a 50 ms l'una, prima di
# lasciarlo: due secondi al piu' (issue 36).
LIMITE_DEGLI_SBLOCCHI = 40
# Quanti secondi una copia che non ha preso la pipe riprova a passare i suoi
# file a quella che l'ha presa, e ogni quanto (3.31.0): la pipe c'e' gia',
# quindi di solito basta il primo tentativo.
ATTESA_DELLA_PRIMA = 5.0
PASSO_DELL_ATTESA = 0.05
# Quanti secondi al piu' dura la stretta di mano con la prima copia: Client
# aspetta la sfida senza tempo massimo, e una pipe di un altro programma che
# accetta e tace lasciava la copia nuova appesa, senza finestra (3.31.110,
# rilievo R119).
TEMPO_DELLA_STRETTA = 3.0


def nome():
    """Il nome della pipe, per utente."""
    proprio = os.environ.get("METEORA_ISTANZA")
    if proprio:
        return rf"\\.\pipe\{proprio}"
    utente = os.environ.get("USERNAME", "utente")
    return rf"\\.\pipe\MeTeOra-{utente}"


def nome_del_mutex():
    """Il mutex di MeTeOra aperto: lo stesso nome di AppMutex in
    MeTeOra.iss; con METEORA_ISTANZA, uno di prova."""
    proprio = os.environ.get("METEORA_ISTANZA")
    return f"MeTeOra-{proprio}" if proprio else "MeTeOra"


def _crea_il_mutex(nome_del_mutex):
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateMutexW.restype = wintypes.HANDLE
    kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
    return kernel32.CreateMutexW(None, False, nome_del_mutex) or None


def _chiudi_il_mutex(maniglia):
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle(maniglia)


def _chiave(nome_della_pipe):
    return hashlib.sha256(f"MeTeOra {nome_della_pipe}".encode()).digest()


def _connetti(nome_della_pipe, limite):
    """La connessione con chi tiene la pipe, stretta di mano compresa, o None
    se non riesce: anche con una chiave che non va, che solleva
    AuthenticationError, o se la stretta dura piu' di limite secondi. Allora
    il filo che aspetta resta indietro, e chiude da se' la connessione se mai
    arriva (3.31.110, rilievo R119)."""
    esito = {}
    serratura = threading.Lock()

    def prova():
        try:
            connessione = Client(nome_della_pipe, family="AF_PIPE", authkey=_chiave(nome_della_pipe))
        except (OSError, EOFError, AuthenticationError):
            return
        with serratura:
            if esito.get("lasciata"):
                with contextlib.suppress(Exception):
                    connessione.close()
                return
            esito["connessione"] = connessione

    filo = threading.Thread(target=prova, name="MeTeOra, istanza unica, stretta di mano", daemon=True)
    filo.start()
    filo.join(limite)
    with serratura:
        esito["lasciata"] = True
        return esito.get("connessione")


def manda(percorsi, nome_della_pipe=None, limite=TEMPO_DELLA_STRETTA):
    """Se un MeTeOra e' gia' aperto, gli passa i percorsi, anche nessuno, che
    lo porta solo in primo piano, e torna vero; falso se non ce n'e' uno, o
    se chi tiene la pipe non risponde come MeTeOra entro limite secondi."""
    nome_della_pipe = nome_della_pipe or nome()
    connessione = _connetti(nome_della_pipe, limite)
    if connessione is None:
        return False
    with contextlib.suppress(Exception):
        ctypes.windll.user32.AllowSetForegroundWindow(_ASFW_ANY)
    try:
        with connessione:
            connessione.send_bytes(json.dumps({"apri": [os.path.abspath(p) for p in percorsi]}).encode("utf-8"))
    except (OSError, EOFError):
        return False
    return True


def avvia(percorsi, nome_della_pipe=None, attesa=ATTESA_DELLA_PRIMA):
    """All'avvio, prima di tutto (3.31.0): se un MeTeOra e' gia' aperto, o
    se un'altra copia partita nello stesso istante ha preso la pipe, gli
    passa i percorsi e torna None, e questa copia si chiude. Altrimenti
    torna l'Ascolto di questa copia, gia' in ascolto, che tiene da parte cio'
    che arriva finche' consegna_a() non dice a chi darlo. Se la pipe non si
    prende e nessuno risponde per tutta l'attesa, torna un Ascolto non
    attivo, e MeTeOra parte lo stesso, come prima."""
    if manda(percorsi, nome_della_pipe):
        return None
    ascolto = Ascolto(None, nome_della_pipe)
    if ascolto.attiva:
        return ascolto
    # La pipe e' gia' di un'altra copia: le si passano i file. Il primo
    # tentativo, di solito, riesce; i seguenti coprono l'attimo fra la pipe
    # creata e il suo filo dell'ascolto. Se intanto la copia che l'aveva si
    # chiude, o cade, la pipe torna libera: allora la prende questa.
    fine = time.monotonic() + attesa
    while True:
        if manda(percorsi, nome_della_pipe):
            return None
        ascolto = Ascolto(None, nome_della_pipe)
        if ascolto.attiva or time.monotonic() >= fine:
            return ascolto
        time.sleep(PASSO_DELL_ATTESA)


class Ascolto:
    """La prima copia ascolta le altre: ricevi(percorsi) e' chiamata nel filo
    dell'ascolto, per ogni copia che si apre. Se la pipe c'e' gia', perche'
    un'altra copia e' partita nello stesso istante, attiva e' falso.
    ricevi puo' essere None (3.31.0): i percorsi aspettano, e consegna_a()
    li restituisce quando la finestra e' pronta."""

    def __init__(self, ricevi, nome_della_pipe=None):
        self._ricevi = ricevi
        # I percorsi arrivati prima di sapere a chi darli, copia per copia.
        self._in_attesa = []
        self._serratura = threading.Lock()
        self._nome = nome_della_pipe or nome()
        self._fermo = False
        self._mutex = None
        self._filo = None
        try:
            self._ascoltatore = Listener(self._nome, family="AF_PIPE", authkey=_chiave(self._nome))
        except OSError:
            self._ascoltatore = None
        self.attiva = self._ascoltatore is not None
        if self.attiva:
            if nome_della_pipe is None:
                # Il MeTeOra vero, o quello di un banco con METEORA_ISTANZA;
                # le prove che danno il nome della pipe non lo tengono.
                self._mutex = _crea_il_mutex(nome_del_mutex())
            self._filo = threading.Thread(target=self._ascolta, name="MeTeOra, istanza unica", daemon=True)
            self._filo.start()

    def _ascolta(self):
        while not self._fermo:
            try:
                connessione = self._ascoltatore.accept()
            except Exception:  # noqa: BLE001 - una copia che si presenta male, o la chiave sbagliata
                if self._fermo:
                    return
                # Un guasto che si ripete non fa girare il filo a vuoto
                # (3.31.110, rilievo R119).
                time.sleep(PASSO_DELL_ATTESA)
                continue
            with connessione, contextlib.suppress(Exception):
                messaggio = json.loads(connessione.recv_bytes(1 << 20).decode("utf-8"))
                percorsi = messaggio.get("apri", [])
                if isinstance(percorsi, list) and all(isinstance(p, str) for p in percorsi):
                    self._consegna(percorsi)

    def _consegna(self, percorsi):
        with self._serratura:
            ricevi = self._ricevi
            if ricevi is None:
                self._in_attesa.append(percorsi)
                return
        ricevi(percorsi)

    def consegna_a(self, ricevi):
        """Da qui in poi i percorsi vanno a ricevi, nel filo dell'ascolto;
        torna quelli arrivati prima, una lista per copia, nell'ordine in cui
        sono arrivati (3.31.0)."""
        with self._serratura:
            self._ricevi = ricevi
            arrivati, self._in_attesa = self._in_attesa, []
        return arrivati

    def ferma(self):
        """All'uscita: l'ascolto finisce, e il mutex si lascia."""
        self._fermo = True
        if self._mutex is not None:
            _chiudi_il_mutex(self._mutex)
            self._mutex = None
        if self._ascoltatore is not None:
            # Prima il filo, poi il Listener (issue 36). Il filo si sblocca
            # aprendo e chiudendo la pipe, senza la stretta di mano di Client:
            # se intanto l'ascolto aveva gia' preparato una pipe nuova che
            # nessuno serve piu', Client ci aspetterebbe la sfida per sempre, e
            # MeTeOra non si chiuderebbe (1.96.11). Lo si sblocca piu' volte,
            # finche' non e' finito: se arriva in accept dopo un'apertura,
            # aspetterebbe la seguente. Solo dopo si chiude il Listener: chiuso
            # prima, i suoi handle restavano in coda chiusi mentre il filo li
            # usava, Windows ne riusava i numeri, e un'istanza della pipe
            # poteva restare aperta fino alla fine del processo, cosi' che
            # nessuno, nello stesso processo, poteva piu' ascoltare con quel nome.
            for _volta in range(LIMITE_DEGLI_SBLOCCHI):
                if self._filo is None or not self._filo.is_alive():
                    break
                with contextlib.suppress(OSError), open(self._nome, "rb", buffering=0):
                    pass
                self._filo.join(0.05)
            with contextlib.suppress(Exception):
                self._ascoltatore.close()
