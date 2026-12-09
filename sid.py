# MeTeOra, i SID: emulazione in tempo reale su sidshim.dll, resa in RAM, senza disco.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 30/09/2026: passa dai prototipi al programma con la tappa 1. Nella 1.61.1 il riscaldamento, per il primo SID. Nella 1.62.0 l'attesa di un punto non ancora reso. Nella 1.62.2 apri_flusso, con la resa condivisa. Nella 3.31.3 il file lo legge Python e sidshim riceve i byte; con una sidshim.dll di prima, il percorso nella pagina ANSI. Nella 3.31.21 il cancel del flusso, per i SID, i MIDI e le console. Nella 3.31.73 flusso_condiviso e le risorse chiuse negli errori. Nella 3.31.77 _avvia_la_resa.

"""Motore SID in tempo reale su sidshim.dll: rendering a blocchi in RAM, senza disco."""
import ctypes
import os
import struct
import threading
import time

import numpy as np

import librerie

_dll = ctypes.CDLL(os.path.join(librerie.LIB, "sidshim.dll"))
_dll.sid_apri.restype = ctypes.c_void_p
_dll.sid_apri.argtypes = [ctypes.c_char_p, ctypes.c_uint, ctypes.c_int]
_dll.sid_errore.restype = ctypes.c_char_p
_dll.sid_errore.argtypes = [ctypes.c_void_p]
_dll.sid_info.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int)]
_dll.sid_scegli.argtypes = [ctypes.c_void_p, ctypes.c_int]
_dll.sid_rendi.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_short), ctypes.c_int]
_dll.sid_chiudi.argtypes = [ctypes.c_void_p]
# Dalla 3.31.3 sidshim.dll apre il brano anche dai byte del file; una
# sidshim.dll compilata prima non lo sa fare, e allora resta il percorso.
_DA_MEMORIA = hasattr(_dll, "sid_apri_da_memoria")
if _DA_MEMORIA:
    _dll.sid_apri_da_memoria.restype = ctypes.c_void_p
    _dll.sid_apri_da_memoria.argtypes = [ctypes.c_char_p, ctypes.c_uint, ctypes.c_uint, ctypes.c_int]
# Il SID piu' pesante che si legge: la memoria del Commodore 64 sono 64 KB.
PESO_MASSIMO = 1 << 20
FREQUENZA = 48000
CANALI = 2
BLOCCO = FREQUENZA // 50 * CANALI  # 20 ms di campioni interlacciati
# Quante volte il tempo reale corre la resa, finche' non la si misura: le
# misure del 2 ottobre 2026 stanno fra 16 e 25 volte.
VELOCITA_STIMATA = 15.0
# Quanto deve aver lavorato la resa perche' la sua velocita' si misuri.
MISURA_MINIMA = 0.3
# La stima dell'attesa resta prudente: l'inizio di un brano si rende spesso
# piu' in fretta del resto, e la velocita' misurata si prende al massimo
# cosi'; al salto stesso, a mpv, servono ancora circa mezzo secondo.
VELOCITA_MASSIMA_STIMATA = 20.0
RITARDO_DEL_SALTO = 0.5
_RISCALDATA = threading.Event()
_RISCALDAMENTO = threading.Lock()


def riscalda():
    """La prima apertura di un SID nel processo costa circa 150 ms in piu':
    libsidplayfp prepara le tabelle dei filtri. Qui la si fa una volta sola,
    in un filo in disparte, cosi' il primo SID suonato parte come gli altri
    (tappa 5, 1.61.1). Un percorso vuoto basta: i chip si creano prima di
    leggere il brano."""
    with _RISCALDAMENTO:
        if _RISCALDATA.is_set():
            return
        _RISCALDATA.set()

    def lavora():
        h = _dll.sid_apri(b"", FREQUENZA, 1)
        if h:
            _dll.sid_chiudi(h)

    threading.Thread(target=lavora, name="MeTeOra, riscaldamento dei SID", daemon=True).start()


def _apri(percorso):
    """La maniglia di sidshim per il file. Il file lo legge MeTeOra, e a
    sidshim vanno i byte (3.31.3, rilievo R3 della revisione 1): SidTune apre
    i file con le funzioni a caratteri stretti, che su Windows vogliono il
    nome nella pagina di codici ANSI, e con il percorso in UTF-8, come prima,
    un SID in una cartella con una lettera accentata non si apriva. Con una
    sidshim.dll di prima, che i byte non li prende, il percorso va nella
    pagina ANSI: passano le lettere accentate dell'italiano, non quelle che
    la pagina non ha. OSError se il file non si legge."""
    if _DA_MEMORIA:
        with open(percorso, "rb") as f:
            dati = f.read(PESO_MASSIMO)
        return _dll.sid_apri_da_memoria(dati, len(dati), FREQUENZA, 1)
    return _dll.sid_apri(os.fspath(percorso).encode("mbcs", "replace"), FREQUENZA, 1)


class BranoSid:
    """Un sottobrano reso in memoria da un filo di esecuzione che corre in anticipo."""

    # Le velocita' della stima dell'attesa: i MIDI ne hanno di loro.
    VELOCITA_STIMATA = VELOCITA_STIMATA
    VELOCITA_MASSIMA_STIMATA = VELOCITA_MASSIMA_STIMATA

    def __init__(self, percorso, sottobrano, secondi):
        # Il vettore prima del lettore: un MemoryError per una durata enorme
        # non lascia niente di aperto (3.31.73, rilievo R76).
        self.totale = int(secondi * FREQUENZA) * CANALI
        self.dati = np.zeros(self.totale, dtype=np.int16)
        self._h = _apri(percorso)
        if not self._h:
            # sidshim non ha nemmeno un lettore: sid_errore lo leggerebbe.
            raise OSError(f"sidshim non apre {percorso}")
        errore = _dll.sid_errore(self._h)
        if not errore and _dll.sid_scegli(self._h, sottobrano):
            # Un errore di libsidplayfp puo' essere vuoto: allora si dice
            # almeno il sottobrano (3.31.73, rilievo R76).
            errore = _dll.sid_errore(self._h) or f"sottobrano {sottobrano}".encode()
        if errore:
            # Il lettore, con i suoi chip, si chiude anche quando il
            # sottobrano non si sceglie (3.31.73, rilievo R76).
            _dll.sid_chiudi(self._h)
            self._h = None
            raise OSError(errore.decode("latin-1"))
        self._avvia_la_resa("MeTeOra, resa del SID")

    def _avvia_la_resa(self, nome_del_filo, pronti=0):
        """La coda dei costruttori, per i SID, i MIDI e le console: lo stato
        della resa e il filo che la fa (3.31.77, rilievo R78)."""
        self.pronti = pronti
        self._fermo = False
        self._condizione = threading.Condition()
        self._partenza = time.perf_counter()
        self._filo = threading.Thread(target=self._lavora, name=nome_del_filo, daemon=True)
        self._filo.start()

    def secondi_pronti(self):
        return self.pronti / (FREQUENZA * CANALI)

    def attesa(self, secondi):
        """Quanti secondi mancano, circa, perche' il punto dato sia reso: zero
        se lo e' gia', o se la resa e' finita (tappa 5, 1.62.0)."""
        pronti = self.secondi_pronti()
        if secondi <= pronti or self.pronti >= self.totale:
            return 0.0
        trascorso = time.perf_counter() - self._partenza
        velocita = min(pronti / trascorso, self.VELOCITA_MASSIMA_STIMATA) if trascorso >= MISURA_MINIMA and pronti > 0 else self.VELOCITA_STIMATA
        return (min(secondi, self.totale / (FREQUENZA * CANALI)) - pronti) / velocita + RITARDO_DEL_SALTO

    def _lavora(self):
        try:
            while self.pronti < self.totale and not self._fermo:
                n = min(BLOCCO, self.totale - self.pronti)
                vista = self.dati[self.pronti:self.pronti + n]
                fatti = _dll.sid_rendi(self._h, vista.ctypes.data_as(ctypes.POINTER(ctypes.c_short)), n)
                with self._condizione:
                    self.pronti += fatti if fatti > 0 else n
                    self._condizione.notify_all()
        finally:
            # Come i MIDI e le console: se la resa si rompe, il resto e'
            # silenzio e chi legge non aspetta per sempre (3.31.73, rilievo R76).
            with self._condizione:
                self.pronti = self.totale
                self._condizione.notify_all()
            _dll.sid_chiudi(self._h)
            self._h = None

    def aspetta(self, fino_a, attesa=None, annullato=None):
        """Blocca finche i campioni fino a 'fino_a' sono pronti, o finche'
        annullato(), se c'e', non torna vero (3.31.21)."""
        with self._condizione:
            return self._condizione.wait_for(lambda: self.pronti >= min(fino_a, self.totale) or self._fermo or (annullato is not None and annullato()), attesa)

    def sveglia(self):
        """Sveglia chi aspetta, perche' riguardi le sue condizioni (3.31.21)."""
        with self._condizione:
            self._condizione.notify_all()

    def ferma(self):
        self._fermo = True
        self._filo.join()


def intestazione_wav(byte_dati):
    f, c = FREQUENZA, CANALI
    return b"RIFF" + struct.pack("<I", 36 + byte_dati) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, c, f, f * c * 2, c * 2, 16) + b"data" + struct.pack("<I", byte_dati)


# I SID aperti, per chiave (percorso, sottobrano, secondi): il brano reso e
# quanti flussi lo leggono.
_CONDIVISI = {}
_CONDIVISI_BLOCCO = threading.Lock()


def apri_flusso(percorso, sottobrano, secondi):
    """Un flusso sul sottobrano dato. I flussi aperti insieme sullo stesso
    sottobrano, con la stessa durata, leggono la stessa resa: con la
    dissolvenza, X da capo e i marker caricano lo stesso SID sull'altro
    lettore, e senza condividere lo rigenererebbero dall'inizio, con secondi
    di silenzio prima del punto d'arrivo (tappa 5, 1.62.2). La resa si ferma
    quando si chiude l'ultimo flusso."""
    chiave = (os.path.normcase(os.path.abspath(percorso)), sottobrano, secondi)
    return flusso_condiviso(_CONDIVISI, _CONDIVISI_BLOCCO, chiave, lambda: BranoSid(percorso, sottobrano, secondi))


def flusso_condiviso(condivisi, blocco, chiave, crea):
    """Un flusso sulla resa della chiave, creata con crea() se nessuno la
    legge gia': i SID, i MIDI e le console, ognuno con i suoi condivisi e il
    suo lucchetto. Se il flusso non si costruisce, per esempio per una durata
    che l'intestazione WAV non sa scrivere, la resa si lascia subito: prima
    restava fra i condivisi con tutta la sua memoria (3.31.73, rilievo R76)."""
    with blocco:
        voce = condivisi.get(chiave)
        if voce is None:
            voce = condivisi[chiave] = [crea(), 0]
        voce[1] += 1

    def lascia():
        with blocco:
            voce = condivisi[chiave]
            voce[1] -= 1
            if voce[1]:
                return
            del condivisi[chiave]
        voce[0].ferma()

    try:
        return FlussoSid(voce[0], lascia)
    except BaseException:
        lascia()
        raise


class FlussoSid:
    """Flusso WAV virtuale per register_stream_protocol di python-mpv, servito
    dalla RAM. alla_chiusura, se c'e', prende il posto della fermata del
    brano: e' apri_flusso a decidere quando fermarlo."""

    def __init__(self, brano, alla_chiusura=None):
        self.brano = brano
        self._alla_chiusura = alla_chiusura
        self._chiuso = False
        self._annullato = False
        self.testa = intestazione_wav(brano.totale * 2)
        self.size = len(self.testa) + brano.totale * 2
        self.pos = 0

    def read(self, quanti):
        if self.pos >= self.size or self._annullato:
            return b""
        if self.pos < len(self.testa):
            pezzo = self.testa[self.pos:self.pos + quanti]
        else:
            inizio = (self.pos - len(self.testa)) // 2
            fine = min(inizio + max(1, quanti // 2), self.brano.totale)
            self.brano.aspetta(fine, annullato=lambda: self._annullato)
            if self._annullato:
                return b""
            pezzo = self.brano.dati[inizio:fine].tobytes()
        self.pos += len(pezzo)
        return pezzo

    def seek(self, pos):
        self.pos = pos
        return pos

    def cancel(self):
        """libmpv lascia il flusso, per uno stop o un brano nuovo: una read
        che aspetta un punto non ancora reso torna subito, vuota. Senza,
        dopo un salto lontano il lettore restava fermo finche' la resa non
        arrivava al punto, fino a mezzo minuto (3.31.21, rilievo R20). Gli
        altri flussi sulla stessa resa continuano ad aspettare."""
        self._annullato = True
        self.brano.sveglia()

    def close(self):
        if self._chiuso:
            return
        self._chiuso = True
        if self._alla_chiusura is not None:
            self._alla_chiusura()
        else:
            self.brano.ferma()
