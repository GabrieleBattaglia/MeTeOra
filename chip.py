# MeTeOra, la musica delle console: libgme, resa in RAM come i SID.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 03/10/2026: nasce con la tappa 8. Nella 1.113.1 le informazioni di un file di cui libgme non legge nessun brano hanno titolo, autore e copyright vuoti, e lo schedario non cade piu' (issue 24). Nella 3.31.3 il file lo legge Python e libgme riceve i byte, cosi' si aprono anche le cartelle con lettere accentate. Nella 3.31.73 apri_flusso con sid.flusso_condiviso. Nella 3.31.99 la durata resa ha un tetto, e le informazioni seguono il file.

"""La musica delle console con libgme, Game Music Emu (tappa 8).

NES (NSF, NSFE), Super Nintendo (SPC), Game Boy (GBS), Sega (VGM, VGZ,
GYM), ZX Spectrum (AY), PC Engine (HES), MSX (KSS) e Atari (SAP). Come i
SID, un file puo' avere piu' brani, che nella plancia diventano
sottobrani; un filo in disparte rende il brano in RAM e libmpv lo legge
come un WAV virtuale.
La durata: se il file dice che il brano finisce, come un VGM senza
ritornello, il brano finisce li'. Altrimenti il brano gira in tondo, e la
durata scritta nel file (SPC, NSFE, .m3u) e' il punto in cui comincia la
dissolvenza; se il file non la scrive, libgme propone due giri del
ritornello, o due minuti e mezzo. La dissolvenza e' quella scritta nel
file, o di otto secondi, come nel lettore d'esempio di libgme. Un brano
che tace per sei secondi si chiude da se'.
HES e KSS non dicono quanti brani hanno: libgme ne apre sempre 256, e un
file .m3u accanto, con lo stesso nome, li ordina, li nomina e ne dice le
durate; MeTeOra lo carica quando nomina proprio quel file.
"""

import contextlib
import ctypes
import os
import threading
import zlib

import numpy as np

import librerie
import sid

# La dissolvenza finale dei brani che girano in tondo, e la coda di quelli
# che finiscono da soli.
DISSOLVENZA = 8.0
CODA = 1.0
# Il file piu' pesante che si legge per darlo a libgme, anche dopo aver
# tolto gzip: i file delle console pesano da pochi KB a qualche MB.
PESO_MASSIMO = 64 << 20
# La durata piu' lunga che si rende in RAM, circa 690 MB: un file rovinato
# puo' dichiarare centinaia di ore, e il vettore della resa si prende sulla
# durata (3.31.99, rilievo R107).
DURATA_MASSIMA = 3600.0
# libgme apre un file solo per leggerne le informazioni con questa frequenza.
_SOLO_INFORMAZIONI = -1


class _Info(ctypes.Structure):
    _fields_ = ([("length", ctypes.c_int), ("intro_length", ctypes.c_int), ("loop_length", ctypes.c_int), ("play_length", ctypes.c_int),
                 ("fade_length", ctypes.c_int)] + [(f"i{n}", ctypes.c_int) for n in range(5, 16)]
                + [(nome, ctypes.c_char_p) for nome in ("system", "game", "song", "author", "copyright", "comment", "dumper")]
                + [(f"s{n}", ctypes.c_char_p) for n in range(7, 16)])


_LIBRERIA = []
_LIBRERIA_BLOCCO = threading.Lock()


def presente():
    """Vero se libgme e' nella cartella delle librerie: la mette
    strumenti/prepara_ambiente.py."""
    return os.path.isfile(os.path.join(librerie.LIB, "libgme.dll"))


def _gme():
    with _LIBRERIA_BLOCCO:
        if _LIBRERIA:
            return _LIBRERIA[0]
        dll = ctypes.CDLL(os.path.join(librerie.LIB, "libgme.dll"))
        p = ctypes.c_void_p
        firme = {
            "gme_identify_header": (ctypes.c_char_p, [ctypes.c_char_p]),
            "gme_identify_extension": (p, [ctypes.c_char_p]),
            "gme_new_emu": (p, [p, ctypes.c_int]),
            "gme_load_data": (ctypes.c_char_p, [p, ctypes.c_char_p, ctypes.c_long]),
            "gme_load_m3u_data": (ctypes.c_char_p, [p, ctypes.c_char_p, ctypes.c_long]),
            "gme_track_count": (ctypes.c_int, [p]),
            "gme_track_info": (ctypes.c_char_p, [p, ctypes.POINTER(ctypes.POINTER(_Info)), ctypes.c_int]),
            "gme_free_info": (None, [ctypes.POINTER(_Info)]),
            "gme_start_track": (ctypes.c_char_p, [p, ctypes.c_int]),
            "gme_play": (ctypes.c_char_p, [p, ctypes.c_int, p]),
            "gme_track_ended": (ctypes.c_int, [p]),
            "gme_set_fade_msecs": (None, [p, ctypes.c_int, ctypes.c_int]),
            "gme_delete": (None, [p]),
        }
        for nome, (risultato, argomenti) in firme.items():
            funzione = getattr(dll, nome)
            funzione.restype, funzione.argtypes = risultato, argomenti
        _LIBRERIA.append(dll)
        return dll


def _testo(byte):
    return byte.decode("cp1252", "replace").strip() if byte else ""


def _leggi(percorso):
    """I byte di un file delle console, senza la compressione di gzip, come
    quella dei VGZ, che libgme toglieva da se' leggendo il file. OSError se
    non si legge, o pesa piu' di PESO_MASSIMO."""
    with open(percorso, "rb") as f:
        dati = f.read(PESO_MASSIMO + 1)
    if dati[:2] == b"\x1f\x8b":
        try:
            sciolto = zlib.decompressobj(wbits=31)
            dati = sciolto.decompress(dati, PESO_MASSIMO + 1)
        except zlib.error as e:
            raise OSError(str(e)) from e
    if len(dati) > PESO_MASSIMO:
        raise OSError("il file è troppo grande")
    return dati


def _apri(percorso, frequenza):
    """L'emulatore di libgme per il file, con il suo .m3u se c'e', e i byte
    che gli sono stati dati, da tenere finche' l'emulatore vive. OSError se
    il file non si legge o libgme non lo apre.
    Dalla 3.31.3 il file lo legge MeTeOra, e a libgme vanno i byte: libgme
    apre i file con le funzioni a caratteri stretti, che su Windows vogliono
    il nome nella pagina di codici ANSI, e un percorso con una lettera
    accentata, passato in UTF-8, non si apriva (rilievo R3 della revisione
    1). Il tipo si riconosce dai primi byte e, se non basta, dall'estensione,
    come fa gme_open_file."""
    gme = _gme()
    dati = _leggi(percorso)
    estensione = os.path.splitext(percorso)[1][1:].encode("ascii", "replace")
    tipo = gme.gme_identify_extension(gme.gme_identify_header(dati.ljust(4, b"\0"))) or gme.gme_identify_extension(estensione)
    if not tipo:
        raise OSError(f"libgme non apre {percorso}: tipo di file sconosciuto")
    emu = ctypes.c_void_p(gme.gme_new_emu(tipo, frequenza))
    if not emu:
        raise OSError(f"libgme non apre {percorso}: manca la memoria")
    errore = gme.gme_load_data(emu, dati, len(dati))
    if errore:
        gme.gme_delete(emu)
        raise OSError(f"libgme non apre {percorso}: {_testo(errore)}")
    lista = b""
    m3u = _m3u_del_file(percorso)
    if m3u:
        # Un .m3u sbagliato, o che non si legge, non ferma niente: restano i brani del file.
        with contextlib.suppress(OSError):
            with open(m3u, "rb") as f:
                lista = f.read(PESO_MASSIMO)
            gme.gme_load_m3u_data(emu, lista, len(lista))
    return emu, (dati, lista)


def _m3u_del_file(percorso):
    """Il .m3u accanto al file, con lo stesso nome, se le sue righe nominano
    quel file o il suo tipo: un gioco con un file per sistema, come
    gioco.nsf e gioco.spc, non deve prendere la lista dell'altro. None se
    non c'e'."""
    m3u = os.path.splitext(percorso)[0] + ".m3u"
    try:
        with open(m3u, encoding="cp1252", errors="replace") as f:
            righe = [riga.split("::", 1) for riga in f.read().splitlines() if "::" in riga]
    except OSError:
        return None
    nome = os.path.basename(percorso).casefold()
    tipo = os.path.splitext(percorso)[1][1:].casefold()
    for file, resto in righe:
        if file.strip().casefold() == nome or resto.split(",", 1)[0].strip().casefold() == tipo:
            return m3u
    return None


def _durata_di(info):
    """(secondi totali, millisecondi a cui comincia la dissolvenza, o -1 se
    il brano finisce da se', millisecondi della dissolvenza). I secondi
    totali al piu' DURATA_MASSIMA, e la dissolvenza dentro di loro."""
    if info.length > 0 and info.loop_length == 0:
        # Il file dice che il brano finisce, senza ritornello.
        return min(info.length / 1000 + CODA, DURATA_MASSIMA), -1, 0
    dissolvenza = min(info.fade_length if info.fade_length > 0 else round(DISSOLVENZA * 1000), round(DURATA_MASSIMA * 1000))
    inizio = min(info.play_length, round(DURATA_MASSIMA * 1000) - dissolvenza)
    return (inizio + dissolvenza) / 1000, inizio, dissolvenza


# Le informazioni lette, per (percorso, dimensione, data): un file
# sostituito sul disco si rilegge (3.31.99, rilievo R107).
_INFORMAZIONI = {}
_INFORMAZIONI_BLOCCO = threading.Lock()


def info(percorso):
    """Le informazioni di un file, lette una volta sola, nella forma di
    songlengths.info_del_sid: sottobrani, iniziale, titolo, autore,
    copyright, piu' sistema e durate, una per brano. None se libgme manca o
    non legge il file. Titolo, autore, copyright e sistema vengono dal primo
    brano che libgme legge, e restano vuoti se non ne legge nessuno, come con
    un .m3u che nomina solo brani che il file non ha (issue 24)."""
    try:
        stato = os.stat(percorso)
    except OSError:
        return None
    chiave = (percorso, stato.st_size, stato.st_mtime_ns)
    with _INFORMAZIONI_BLOCCO:
        if chiave in _INFORMAZIONI:
            return _INFORMAZIONI[chiave]
    risultato = None
    if presente():
        gme = _gme()
        try:
            emu, _byte = _apri(percorso, _SOLO_INFORMAZIONI)
        except OSError:
            emu = None
        if emu is not None:
            try:
                durate, titoli, generali = [], [], {}
                for traccia in range(gme.gme_track_count(emu)):
                    puntatore = ctypes.POINTER(_Info)()
                    if gme.gme_track_info(emu, ctypes.byref(puntatore), traccia):
                        durate.append(None)
                        titoli.append("")
                        continue
                    dati = puntatore.contents
                    durate.append(_durata_di(dati)[0])
                    titoli.append(_testo(dati.song))
                    if not generali:
                        generali = {"titolo": _testo(dati.game), "autore": _testo(dati.author), "copyright": _testo(dati.copyright), "sistema": _testo(dati.system)}
                    gme.gme_free_info(puntatore)
                if durate:
                    # Lo schedario chiede titolo, autore e copyright anche
                    # quando nessun brano si legge.
                    risultato = {"sottobrani": len(durate), "iniziale": 1, "durate": durate, "titoli": titoli,
                        "titolo": "", "autore": "", "copyright": "", "sistema": "", **generali}
            finally:
                gme.gme_delete(emu)
    with _INFORMAZIONI_BLOCCO:
        _INFORMAZIONI[chiave] = risultato
    return risultato


class BranoChip(sid.BranoSid):
    """Un brano di un file delle console, reso in memoria con libgme da un
    filo che corre in anticipo: come un sottobrano dei SID. traccia conta
    da 1; secondi e' la durata, dissolvenza compresa."""

    VELOCITA_STIMATA = 30.0
    VELOCITA_MASSIMA_STIMATA = 100.0

    def __init__(self, percorso, traccia, secondi):
        gme = _gme()
        # Il vettore prima dell'emulatore, come i SID e i MIDI (3.31.73, rilievo R76).
        self.totale = int(min(secondi, DURATA_MASSIMA) * sid.FREQUENZA) * sid.CANALI
        try:
            self.dati = np.zeros(self.totale, dtype=np.int16)
        except MemoryError as e:
            # Non e' OSError: diventava un errore interno al posto della frase
            # che dice che il brano non suona (3.31.99, rilievo R107).
            raise OSError(f"libgme non suona il brano {traccia} di {percorso}: {e or type(e).__name__}") from e
        self._emu, self._byte = _apri(percorso, sid.FREQUENZA)
        errore = gme.gme_start_track(self._emu, traccia - 1)
        puntatore = ctypes.POINTER(_Info)()
        if errore or gme.gme_track_info(self._emu, ctypes.byref(puntatore), traccia - 1):
            gme.gme_delete(self._emu)
            raise OSError(f"libgme non suona il brano {traccia} di {percorso}: {_testo(errore)}")
        _secondi, inizio_della_dissolvenza, dissolvenza = _durata_di(puntatore.contents)
        gme.gme_free_info(puntatore)
        if inizio_della_dissolvenza >= 0:
            # Senza questa chiamata libgme non sfuma: un -1 farebbe sfumare
            # il brano dal primo istante.
            gme.gme_set_fade_msecs(self._emu, inizio_della_dissolvenza, dissolvenza)
        self._avvia_la_resa("MeTeOra, resa della console")

    def _lavora(self):
        gme = _gme()
        try:
            while self.pronti < self.totale and not self._fermo and not gme.gme_track_ended(self._emu):
                n = min(sid.BLOCCO, self.totale - self.pronti)
                if gme.gme_play(self._emu, n, self.dati[self.pronti:].ctypes.data):
                    break
                with self._condizione:
                    self.pronti += n
                    self._condizione.notify_all()
        finally:
            # Finito prima: il resto e' silenzio, gia' zero.
            with self._condizione:
                self.pronti = self.totale
                self._condizione.notify_all()
            gme.gme_delete(self._emu)


_CONDIVISI = {}
_CONDIVISI_BLOCCO = threading.Lock()


def apri_flusso(percorso, traccia, secondi):
    """Un flusso WAV sul brano; i flussi aperti insieme sullo stesso brano
    condividono la resa, come i SID."""
    chiave = (os.path.normcase(os.path.abspath(percorso)), traccia, secondi)
    return sid.flusso_condiviso(_CONDIVISI, _CONDIVISI_BLOCCO, chiave, lambda: BranoChip(percorso, traccia, secondi))
