# MeTeOra, lo schedario: durata, dimensione e tag dei file, ricordati fra un avvio e l'altro.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 30/09/2026: nasce con la 1.7.0, per le durate delle playlist (issue 4) e poi per il filtro (issue 2). Nella 1.62.4 le durate da libmpv per i formati che mutagen non conosce, e quella esatta dell'AAC grezzo. Nella 1.66.0 le schede della musica delle console, con i sottobrani. Nella 1.67.0 la scheda segue un file rinominato. Nella 1.69.0 i tag letti con tag.py, anche di WAV, AIFF, WMA e TTA. Nella 1.83.1 le variazioni delle schede, per i totali delle cartelle, e il filo che cede il passo alla finestra. Nella 1.103.0 la copia delle schede per le statistiche. Nella 1.103.1 le durate da una settimana in su non si tengono. Nella 1.104.0 le durate troppo lunghe per il peso di un file campionato non si tengono, togli() leva le schede dei file che mancano, e rinomina() trova la scheda anche con le maiuscole diverse. Nella 1.109.0 la traccia e il disco, per Ordina. Nella 1.112.0 letto() dice i file letti, per il controllo dei dischi. Nella 1.113.2 l'APEv2 dei TTA, unito all'ID3 da tag.py, e le loro schede si rileggono. Nella 3.2.0 le schede degli indirizzi in rete, che porta chi li apre e che non si leggono dal disco. Nella 3.31.8 un file di un'altra forma fa ripartire dallo schedario vuoto. Nella 3.31.32 il salvataggio con json.dumps e, a coda vuota, in disparte. Nella 3.31.40 solo le cifre da 0 a 9 nell'anno. Nella 3.31.89 un file strano non ferma il filo. Nella 3.31.92 il salvataggio passa da salvataggio.py, con fsync. Nella 3.31.93 formati.norm al posto di _norm. Nella 3.31.94 durata_della_scheda. Nella 3.31.122 il segno della lettura: le schede senza durata e degli AAC si rileggono una volta.

"""Lo schedario dei file.

Per ogni file suonabile tiene dimensione, data di modifica, durata e tag.
Leggerli costa: un MP3 va aperto con mutagen, un SID va letto per intero per
cercarne la durata nel database di HVSC. Percio' lo schedario li ricorda in
un file JSON e li rilegge solo quando il file cambia.
Il lavoro lo fa un filo a parte: chi chiede una scheda la trova subito se
c'e', altrimenti la chiede e viene avvisato quando arriva. In ogni sessione
ogni file si ricontrolla una volta, confrontando dimensione e data.
"""

import atexit
import contextlib
import json
import mmap
import os
import queue
import re
import threading
import time

import capitoli
import formati
import registro
import salvataggio
import sottobrani
import tag

# La versione della lettura dei tag, e quella che serve a ogni formato:
# prima della 1.69.0 lo schedario non leggeva i tag di WAV, AIFF, WMA, WMV e
# TTA, prima della 1.70.0 il blocco INFO dei WAV, e prima della 1.113.2
# l'APEv2 dei TTA (issue 25). Le schede piu' vecchie si rileggono.
VERSIONE_DEI_TAG = 4
TAG_DA_RILEGGERE = {".wav": 2, ".aif": 1, ".aiff": 1, ".wma": 1, ".wmv": 1, ".asf": 1, ".tta": 4}
# Dalla 1.93.0 la scheda ha anche i capitoli: si rileggono le schede piu'
# vecchie dei formati che li hanno, ma solo dei file lunghi, che sono quelli
# con i capitoli; rileggere ogni canzone costerebbe troppo. Il confronto e'
# con la versione dei tag di allora, non con quella di adesso: le schede
# scritte dalla 1.93.0 in poi i capitoli li hanno gia', e alzare
# VERSIONE_DEI_TAG non le fa rileggere (issue 25).
CON_I_CAPITOLI = frozenset({".mp3", ".m4a", ".m4b", ".mp4", ".m4v"})
DURATA_CON_I_CAPITOLI = 600
VERSIONE_CON_I_CAPITOLI = 3
# Una durata da una settimana in su non e' credibile: i file rovinati ne
# danno di migliaia di anni, come i file di prova trovati nello schedario di
# Gabriele il 17 ottobre 2026. Non si tiene, e il file resta senza durata
# (1.103.1).
DURATA_CREDIBILE = 7 * 86400
# Un file campionato, audio o video, pesa almeno tanti byte per ogni secondo
# che dura: se pesa meno, la durata e' quella di un file rovinato, come il
# WAV di prova di 4052 byte che diceva 37 ore, sotto la soglia della
# settimana. Il file vero piu' leggero dello schedario di Gabriele, un
# secondo di silenzio in WavPack, ne pesa 212 (1.104.0).
BYTE_AL_SECONDO = 100
# Il segno della lettura della durata (3.31.122, rilievo R102, scelta di
# Gabriele): lo portano solo le schede che all'avvio si rileggevano sempre,
# quelle senza una durata credibile e quelle degli AAC, contati per intero.
# Una scheda con il segno di adesso non si rilegge piu' finche' il file non
# cambia; alzarlo fa rileggere una volta quelle di prima.
VERSIONE_DELLA_LETTURA = 1

VERSIONE_DEL_FILE = 1
# Le chiavi dei tag, come le usa il filtro.
TAG = ("titolo", "autore", "album", "genere", "anno")
# Si avvisa chi aspetta al massimo una volta ogni tanti secondi, e alla fine.
INTERVALLO_DEGLI_AVVISI = 1.0
# Quanto aspetta il filo, a ogni giro, mentre deve cedere il passo.
PAUSA_PER_CEDERE = 0.005


def _numero_del_tag(testo):
    """Il numero di una traccia o di un disco, come 3 da 3/12 o da 03; None
    se il testo non comincia con un numero (tappa 14 c)."""
    cifre = re.match(r"\s*(\d+)", str(testo or ""))
    return int(cifre.group(1)) if cifre else None


def _traccia_e_disco(scheda, traccia, disco):
    """Traccia e disco nella scheda, fuori dai tag, solo se ci sono: dentro
    un album Ordina va per disco e traccia (Gabriele, 20 ottobre 2026). Non
    stanno fra i tag perche' il filtro e la ricerca cercano in tutti i tag,
    e un termine come 3 troverebbe ogni terza traccia. Le schede lette prima
    non li hanno, e non si rileggono per questo."""
    for chiave, testo in (("traccia", traccia), ("disco", disco)):
        numero = _numero_del_tag(testo)
        if numero is not None:
            scheda[chiave] = numero


def _anno(testo):
    """Il primo anno di quattro cifre in un testo, come numero; None se non c'e'."""
    for i in range(len(testo) - 3):
        pezzo = testo[i:i + 4]
        if pezzo.isascii() and pezzo.isdigit() and 1900 <= int(pezzo) <= 2100:
            return int(pezzo)
    return None


# Le frequenze dell'AAC grezzo (ADTS), per indice.
_FREQUENZE_ADTS = (96000, 88200, 64000, 48000, 44100, 32000, 24000, 22050, 16000, 12000, 11025, 8000, 7350)
# Quanto si aspetta libmpv per un file, al massimo.
ATTESA_DELLA_SONDA = 5.0


def durata_adts(percorso):
    """La durata vera di un AAC grezzo (ADTS), contando i fotogrammi: il
    formato non la scrive, e mutagen e FFmpeg la stimano dal bitrate,
    sbagliando di molto (tappa 6, 1.62.4). None se non e' un ADTS."""
    with open(percorso, "rb") as f:
        if os.fstat(f.fileno()).st_size < 7:
            return None
        with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as dati:
            posizione = 0
            if dati[:3] == b"ID3" and len(dati) >= 10:
                posizione = 10 + ((dati[6] & 0x7F) << 21 | (dati[7] & 0x7F) << 14 | (dati[8] & 0x7F) << 7 | (dati[9] & 0x7F))
            campioni, frequenza = 0, None
            while posizione + 7 <= len(dati):
                testa = dati[posizione:posizione + 7]
                indice = (testa[2] >> 2) & 0x0F
                lunghezza = ((testa[3] & 0x03) << 11) | (testa[4] << 3) | (testa[5] >> 5)
                if testa[0] != 0xFF or (testa[1] & 0xF6) != 0xF0 or lunghezza < 7 or indice >= len(_FREQUENZE_ADTS):
                    break
                frequenza = frequenza or _FREQUENZE_ADTS[indice]
                campioni += 1024 * ((testa[6] & 0x03) + 1)
                posizione += lunghezza
    return campioni / frequenza if frequenza else None


class _Sonda:
    """Un'istanza di libmpv muta e in pausa, che apre un file solo per
    leggerne la durata: per i formati che mutagen non conosce, come Matroska,
    AU, CAF e i tracker (tappa 6, 1.62.4)."""

    def __init__(self):
        import motore

        self._mpv_modulo = motore.mpv
        # Muta per l'uscita nulla e la pausa: con audio=no mpv chiuderebbe il
        # file senza dire la durata.
        self._mpv = motore.mpv.MPV(**{**motore.OPZIONI_DI_BASE, "ao": "null", "pause": True})
        self._caricato = threading.Event()
        self._mpv.register_event_callback(self._evento)

    def _evento(self, evento):
        # Il file e' aperto, o non si apre: la fine per lo stop del file di
        # prima non conta.
        identita = evento.event_id.value
        errore = identita == self._mpv_modulo.MpvEventID.END_FILE and evento.data.reason == self._mpv_modulo.MpvEventEndFile.ERROR
        if identita == self._mpv_modulo.MpvEventID.FILE_LOADED or errore:
            self._caricato.set()

    def durata(self, percorso):
        self._caricato.clear()
        try:
            self._mpv.loadfile(percorso)
            if not self._caricato.wait(ATTESA_DELLA_SONDA):
                return None
            durata = self._mpv.duration
        except Exception:  # noqa: BLE001 - un file rovinato non deve fermare lo schedario
            return None
        finally:
            with contextlib.suppress(Exception):
                self._mpv.stop()
        return float(durata) if durata else None

    def chiudi(self):
        self._mpv.terminate()


_SONDA = []
_SONDA_BLOCCO = threading.Lock()


def durata_da_mpv(percorso):
    """La durata letta da libmpv, con la sonda aperta alla prima richiesta e
    chiusa all'uscita; None se libmpv non la sa."""
    with _SONDA_BLOCCO:
        if not _SONDA:
            _SONDA.append(_Sonda())
            atexit.register(_SONDA[0].chiudi)
        return _SONDA[0].durata(percorso)


def _numero(valore):
    return isinstance(valore, int | float) and not isinstance(valore, bool)


def credibile(durata, percorso=None, dim=None):
    """La durata, se e' un numero fra zero e una settimana; altrimenti None.
    Con il percorso e la dimensione in byte, quella di un file campionato
    non e' credibile nemmeno se il file pesa meno di BYTE_AL_SECONDO byte
    per ogni secondo; SID, MIDI, tracker e console sono partiture, e non si
    controllano (1.104.0)."""
    if not (_numero(durata) and 0 <= durata < DURATA_CREDIBILE):
        return None
    # La moltiplicazione, e non la divisione, lascia passare la durata zero.
    if percorso is not None and _numero(dim) and formati.e_campionato(percorso) and dim < BYTE_AL_SECONDO * durata:
        return None
    return durata


def _senza_capitoli(percorso, scheda):
    """Vero per la scheda di un file lungo, di un formato con i capitoli,
    letta prima che lo schedario li leggesse (1.93.0)."""
    return (formati.estensione(percorso) in CON_I_CAPITOLI and scheda.get("tag_v", 0) < VERSIONE_CON_I_CAPITOLI
        and (scheda.get("durata") or 0) >= DURATA_CON_I_CAPITOLI)


def _durata_gia_letta(percorso, scheda):
    """Vero se la durata della scheda non va riletta all'avvio: credibile e
    non di un AAC, o letta con il segno di adesso, anche se non c'e'
    (3.31.122, rilievo R102)."""
    letta_v = scheda.get("letta_v", 0)
    if isinstance(letta_v, int) and not isinstance(letta_v, bool) and letta_v >= VERSIONE_DELLA_LETTURA:
        return scheda.get("durata") is None or credibile(scheda.get("durata"), percorso, scheda.get("dim")) is not None
    return credibile(scheda.get("durata"), percorso, scheda.get("dim")) is not None and formati.estensione(percorso) != ".aac"


def durata_della_scheda(scheda, sottobrano=None):
    """La durata di un brano dalla sua scheda: per un sottobrano quella in
    durate_sid, se c'e'; altrimenti la durata del file. None se non si sa, o
    se la scheda non e' un dizionario. La regola era scritta in quattro
    moduli (3.31.94, rilievo R101)."""
    if not isinstance(scheda, dict):
        return None
    if sottobrano:
        durate = scheda.get("durate_sid")
        return durate[sottobrano - 1] if isinstance(durate, list) and 0 < sottobrano <= len(durate) else None
    return scheda.get("durata")


def _scheda_o_niente(percorso):
    """La scheda del file, o None se non si legge. Un errore che non e'
    OSError, da una libreria o da un file strano, va nel registro con il
    percorso: prima faceva morire il filo dello schedario, e i file dopo
    restavano in coda senza scheda (3.31.89, rilievo R94)."""
    try:
        return leggi_scheda(percorso)
    except OSError:
        return None
    except Exception as e:  # noqa: BLE001 - un file strano non ferma lo schedario
        registro.scrivi(f"La scheda di {percorso} non si legge: {e!r}")
        registro.problema(type(e), e, e.__traceback__)
        return None


def leggi_scheda(percorso):
    """La scheda di un file: dimensione, data di modifica, durata in secondi
    (None se non si sa), tag, e per i SID e le console il numero dei
    sottobrani; dalla tappa 14 c anche traccia e disco, quando il file li ha."""
    stato = os.stat(percorso)
    scheda = {"dim": stato.st_size, "mod": stato.st_mtime, "durata": None, "tag": {}, "sottobrani": None, "durate_sid": None}
    if formati.ha_sottobrani(percorso):
        # SID e console. La chiave durate_sid tiene il suo nome anche per le
        # console: e' quello degli schedari gia' salvati.
        info = sottobrani.info(percorso)
        if info:
            scheda["tag"] = {"titolo": info["titolo"], "autore": info["autore"], "anno": _anno(info["copyright"])}
            scheda["tag"] = {chiave: valore for chiave, valore in scheda["tag"].items() if valore}
            scheda["sottobrani"] = info["sottobrani"]
            durate = sottobrani.durate(percorso)
            scheda["durate_sid"] = durate
            iniziale = info["iniziale"] or 1
            if durate and iniziale <= len(durate):
                scheda["durata"] = durate[iniziale - 1]
        return scheda
    try:
        import mutagen

        # I formati di cui MeTeOra scrive i tag si leggono come li legge tag.py,
        # senza la modalita' easy, che per WAV, AIFF, WMA e TTA non ha i nomi
        # comuni (1.69.0).
        audio = mutagen.File(percorso, easy=not tag.modificabile(percorso))
    except Exception:  # noqa: BLE001 - un file rovinato non deve fermare lo schedario
        audio = None
    if formati.estensione(percorso) == ".aac":
        with contextlib.suppress(OSError, ValueError):
            scheda["durata"] = durata_adts(percorso)
    elif formati.estensione(percorso) in formati.MIDI:
        # mutagen.File non riconosce i MIDI: la durata la da' la sua classe
        # SMF, dalla mappa dei tempi (1.65.0).
        import midi

        scheda["durata"] = midi.durata(percorso)
    if audio is not None and scheda["durata"] is None and getattr(audio, "info", None) is not None and getattr(audio.info, "length", None):
        scheda["durata"] = float(audio.info.length)
    if scheda["durata"] is None:
        scheda["durata"] = durata_da_mpv(percorso)
    scheda["durata"] = credibile(scheda["durata"], percorso, scheda["dim"])
    if scheda["durata"] is None or formati.estensione(percorso) == ".aac":
        scheda["letta_v"] = VERSIONE_DELLA_LETTURA
    if audio is not None and tag.modificabile(percorso):
        # Dei TTA tag.py legge anche l'APEv2, che il TrueAudio non vede, e
        # lo unisce all'ID3 (issue 25).
        comuni = tag.comuni_del_file(audio)
        anno = comuni.get("anno")
        scheda["tag"] = {"titolo": comuni.get("titolo"), "autore": comuni.get("artista"), "album": comuni.get("album"),
            "genere": comuni.get("genere"), "anno": _anno(anno) if anno else None}
        scheda["tag"] = {k: v for k, v in scheda["tag"].items() if v}
        _traccia_e_disco(scheda, comuni.get("traccia"), comuni.get("disco"))
        # Il segno della lettura dei tag con tag.py: le schede di prima della
        # 1.69.0 dei formati che la modalita' easy non leggeva si rifanno.
        scheda["tag_v"] = VERSIONE_DEI_TAG
        # I capitoli, solo se ci sono: la chiave vuota peserebbe su ogni scheda.
        elenco = capitoli.dai_tag(audio)
        if elenco:
            scheda["capitoli"] = [list(capitolo) for capitolo in elenco]
    elif audio is not None:
        tags = audio.tags or {}

        def primo(chiave):
            with contextlib.suppress(Exception):
                valore = tags.get(chiave)
                if valore:
                    return str(valore[0] if isinstance(valore, list) else valore)
            return None

        anno = primo("date") or primo("year")
        scheda["tag"] = {"titolo": primo("title"), "autore": primo("artist"), "album": primo("album"), "genere": primo("genre"),
            "anno": _anno(anno) if anno else None}
        scheda["tag"] = {k: v for k, v in scheda["tag"].items() if v}
        _traccia_e_disco(scheda, primo("tracknumber"), primo("discnumber"))
    return scheda


class Schedario:
    def __init__(self, percorso, avvisa=None, letto=None):
        """avvisa() viene chiamata dal filo dello schedario quando arrivano
        schede nuove: chi la passa deve riportarla nel suo filo. letto(percorso),
        se c'e', si chiama per ogni file che lo schedario legge davvero, nel
        filo di chi legge, e deve tornare subito: la finestra ci guarda il
        disco della sua lettera (1.112.0)."""
        self.percorso = percorso
        self.avvisa = avvisa
        self.letto = letto
        self.schede = {}
        self._verificati = set()
        self._coda = queue.Queue()
        self._in_coda = set()
        # I file che togli() ha tolto mentre erano in coda: se il filo non li
        # legge, non contano come ricontrollati (1.104.0).
        self._tolti_in_coda = set()
        self._lucchetto = threading.Lock()
        self._modificato = False
        # La scrittura in disparte, e il lucchetto del file (3.31.32).
        self._scrittura = None
        self._lucchetto_della_scrittura = threading.Lock()
        self._fermo = False
        self._filo = None
        # Le durate cambiate, (numero, percorso, vecchia, nuova), per chi tiene
        # dei totali: la finestra, per le etichette delle cartelle (1.83.1).
        self._variazioni = []
        self._generazione = 0
        # Quando e' alzato, il filo aspetta prima del file seguente: la
        # finestra lo alza mentre rinfresca la plancia, che altrimenti, con
        # il lucchetto di Python conteso, andava venti volte piu' piano (1.83.1).
        self.cedi = threading.Event()

    def _metti(self, percorso, scheda, annota=None):
        """Con il lucchetto: la scheda nuova del file, o None per toglierla;
        la variazione si annota, con la durata di prima e quella nuova, anche
        se e' la stessa: la scheda puo' avere tag nuovi. annota, se c'e', e'
        il percorso scritto nella variazione al posto di quello della chiave
        (1.104.0, per rinomina)."""
        vecchia = (self.schede.get(percorso) or {}).get("durata")
        if scheda is None:
            self.schede.pop(percorso, None)
        else:
            self.schede[percorso] = scheda
        self._generazione += 1
        self._variazioni.append((self._generazione, annota or percorso, vecchia, (scheda or {}).get("durata")))

    def variazioni(self):
        """Le schede cambiate dall'ultima volta, (numero, percorso, durata di
        prima, durata nuova), in ordine; chi le prende le toglie."""
        with self._lucchetto:
            variazioni, self._variazioni = self._variazioni, []
        return variazioni

    def totale_delle_durate(self, percorsi):
        """(quanti file hanno la durata, la loro somma, il numero dell'ultima
        variazione), letti insieme sotto il lucchetto: le variazioni con un
        numero piu' alto non sono comprese."""
        with self._lucchetto:
            note = [d for d in ((self.schede.get(p) or {}).get("durata") for p in percorsi) if d is not None]
            return len(note), sum(note), self._generazione

    def carica(self):
        if not os.path.isfile(self.percorso):
            return
        try:
            with open(self.percorso, encoding="utf-8") as f:
                dati = json.load(f)
        except (OSError, ValueError, RecursionError):
            return
        # Un JSON valido ma di un'altra forma, come una lista in cima (3.31.8):
        # lo schedario si rifa' da solo, e MeTeOra parte.
        if not isinstance(dati, dict):
            return
        if dati.get("versione") == VERSIONE_DEL_FILE and isinstance(dati.get("schede"), dict):
            # Dalla 1.62.4 le durate che mutagen non sapeva le legge libmpv, e
            # quella dell'AAC grezzo si conta: le schede senza durata, e quelle
            # degli AAC, si rileggono.
            # Dalla 1.69.0 i tag di WAV, AIFF, WMA, WMV e TTA si leggono: le
            # loro schede di prima si rileggono. Dalla 1.113.2 anche
            # l'APEv2 dei TTA: si rileggono le schede dei TTA, e solo quelle.
            # Dalla 1.93.0 i capitoli: si rileggono le schede vecchie dei file
            # lunghi dei formati che li hanno.
            # Dalla 1.103.1 si rileggono anche le schede con una durata non
            # credibile, e il file resta senza durata; dalla 1.104.0 anche
            # quelle troppo lunghe per il peso di un file campionato.
            # Dalla 3.31.122 queste riletture, senza durata e degli AAC, si
            # fanno una volta: le schede lette con VERSIONE_DELLA_LETTURA
            # restano, e prima si ripetevano a ogni avvio (rilievo R102).
            # Le schede che non sono dizionari si scartano; una scheda con un
            # dato del tipo sbagliato, come una durata scritta a parole, fa
            # ripartire dallo schedario vuoto (3.31.8).
            try:
                self.schede = {chiave: scheda for chiave, scheda in dati["schede"].items()
                    if isinstance(scheda, dict) and (formati.ha_sottobrani(chiave) or (_durata_gia_letta(chiave, scheda)
                        and scheda.get("tag_v", 0) >= TAG_DA_RILEGGERE.get(formati.estensione(chiave), 0)
                        and not _senza_capitoli(chiave, scheda)))}
            except (TypeError, AttributeError, ValueError):
                self.schede = {}

    # Il salvataggio (3.31.32, rilievo R31 della revisione 1): lo schedario di
    # Gabriele pesa 30 MB, con 125 mila schede. json.dump, che scrive a pezzi
    # con il codificatore in Python, ci metteva 0,72 secondi nel filo della
    # finestra, a ogni coda vuota; json.dumps, con quello in C, 0,21, e la
    # scrittura in disparte toglie anche quelli alla finestra. Le schede non
    # si cambiano mai sul posto, si sostituiscono: la copia del dizionario,
    # presa sotto il lucchetto, basta al filo che scrive.

    def _da_scrivere(self):
        """Con il lucchetto: i dati da scrivere; lo schedario risulta salvato."""
        with self._lucchetto:
            dati = {"versione": VERSIONE_DEL_FILE, "schede": dict(self.schede)}
            self._modificato = False
        return dati

    def _scrivi(self, dati):
        """Scrive i dati nel file, attraverso il provvisorio; se non riesce,
        lo schedario torna da salvare, e l'errore sale."""
        try:
            testo = json.dumps(dati, ensure_ascii=False, separators=(",", ":"))
            with self._lucchetto_della_scrittura:
                salvataggio.scrivi_testo(self.percorso, testo)
        except OSError:
            with self._lucchetto:
                self._modificato = True
            raise

    def salva(self):
        """Scrive adesso, nel filo di chi chiama, dopo la scrittura in
        disparte, se c'e': e' quella dell'uscita."""
        scrittura = self._scrittura
        if scrittura is not None:
            scrittura.join()
        if self._modificato:
            self._scrivi(self._da_scrivere())

    def salva_in_disparte(self, al_guasto=None):
        """La copia si prende qui, la scrittura la fa un filo a parte. Se
        quella di prima non ha finito, questa si salta: lo schedario resta da
        salvare, per la volta dopo o per l'uscita. al_guasto(errore) arriva
        dal filo, con l'errore del disco."""
        if not self._modificato or (self._scrittura is not None and self._scrittura.is_alive()):
            return
        dati = self._da_scrivere()

        def scrivi():
            try:
                self._scrivi(dati)
            except OSError as e:
                if al_guasto is not None:
                    al_guasto(e)

        self._scrittura = threading.Thread(target=scrivi, name="MeTeOra, salvataggio dello schedario", daemon=True)
        self._scrittura.start()

    def durata(self, brano):
        """La durata di un brano in secondi, dalla scheda; None se non si sa.
        Per un sottobrano di un SID e' la durata di quel sottobrano."""
        return durata_della_scheda(self.schede.get(brano.percorso), brano.sottobrano)

    def istantanea(self):
        """Una copia delle schede, presa sotto il lucchetto: le statistiche
        la contano in disparte mentre il filo dello schedario lavora (1.103.0)."""
        with self._lucchetto:
            return dict(self.schede)

    def togli(self, viste):
        """Toglie le schede dei file che non ci sono piu'. viste e' un
        dizionario percorso -> scheda preso prima con istantanea(): si toglie
        solo la scheda che e' ancora quella vista, perche' se intanto il filo
        l'ha rifatta il file e' stato letto dal disco, e resta. Non si annota
        nessuna variazione: i totali delle cartelle contano solo i file letti
        dal disco in questa sessione, e un file che manca non c'e' mai stato.
        Non salva: lo fa chi chiama. Torna i percorsi tolti (1.104.0)."""
        tolti = []
        with self._lucchetto:
            for percorso, scheda in viste.items():
                if scheda is not None and self.schede.get(percorso) is scheda:
                    del self.schede[percorso]
                    # Se il file torna, nella sessione si rilegge. Chi e' in
                    # coda resta in _in_coda: il filo lo legge comunque, e
                    # in_attesa() deve contarlo; ma se non lo trova, non lo
                    # deve dare per ricontrollato, o chiedi() lo salterebbe.
                    self._verificati.discard(percorso)
                    if percorso in self._in_coda:
                        self._tolti_in_coda.add(percorso)
                    tolti.append(percorso)
            if tolti:
                self._modificato = True
        return tolti

    def scheda(self, percorso):
        """La scheda del file se lo schedario ce l'ha, anche se non e' ancora
        stata ricontrollata; None se non c'e'."""
        return self.schede.get(percorso)

    def rinomina(self, vecchio, nuovo):
        """Un file rinominato sul disco: la sua scheda passa al nome nuovo.
        Dalla 1.104.0 la chiave si trova anche con le maiuscole diverse, come
        la confrontano gli altri moduli: la playlist puo' scrivere il percorso
        in un modo e lo schedario averlo da una cartella in un altro. La
        scheda va sotto nuovo, com'e' scritto; la variazione del nome nuovo,
        se la cartella e' la stessa, la scrive come quella della chiave
        trovata, come fa la variazione del nome vecchio: i totali delle
        cartelle della plancia hanno le chiavi esatte, e altrimenti la durata
        uscirebbe da una cartella senza rientrarvi."""
        with self._lucchetto:
            chiave = vecchio if vecchio in self.schede else None
            if chiave is None:
                # Il giro su tutte le schede si fa solo quando serve: con le
                # 140 mila di Gabriele costa due decimi di secondo. Fra piu'
                # grafie dello stesso file passa quella ricontrollata in
                # questa sessione; le altre restano, e se il file manca le
                # toglie togli(), senza variazioni per i totali.
                stesso = formati.norm(vecchio)
                simili = [k for k in self.schede if formati.norm(k) == stesso]
                chiave = next((k for k in simili if k in self._verificati), simili[0] if simili else None)
            if chiave is not None:
                scheda = self.schede[chiave]
                cartella = os.path.dirname(chiave)
                annota = os.path.join(cartella, os.path.basename(nuovo)) if formati.norm(os.path.dirname(nuovo)) == formati.norm(cartella) else nuovo
                self._metti(chiave, None)
                self._metti(nuovo, scheda, annota)
                self._modificato = True

    def leggi_subito(self, percorso):
        """Legge adesso la scheda di un file, per chi ne ha bisogno subito,
        come i marker, e la tiene come le altre. None se il file non si legge."""
        scheda = _scheda_o_niente(percorso)
        if scheda is None:
            return None
        if self.letto:
            self.letto(percorso)
        with self._lucchetto:
            self._metti(percorso, scheda)
            self._modificato = True
        return scheda

    def in_attesa(self):
        """Quanti file aspettano di essere letti o ricontrollati."""
        return len(self._in_coda)

    def metti_la_scheda(self, percorso, scheda):
        """La scheda di un indirizzo in rete, come la dice il sito (3.2.0):
        non si legge dal disco, la porta chi apre l'indirizzo."""
        with self._lucchetto:
            self._metti(percorso, scheda)
            self._verificati.add(percorso)
            self._modificato = True

    def chiedi(self, percorsi):
        """Mette in coda i file che in questa sessione non sono ancora stati
        ricontrollati. Torna subito; il lavoro lo fa il filo. Gli indirizzi in
        rete no: le loro schede le porta chi li apre (3.2.0)."""
        nuovi = 0
        with self._lucchetto:
            for p in percorsi:
                if p not in self._verificati and p not in self._in_coda and not formati.e_indirizzo(p):
                    self._in_coda.add(p)
                    self._coda.put(p)
                    nuovi += 1
        if nuovi and (self._filo is None or not self._filo.is_alive()):
            self._filo = threading.Thread(target=self._lavora, name="schedario", daemon=True)
            self._filo.start()
        return nuovi

    def _aggiornata(self, percorso):
        """Vero se la scheda che c'e' corrisponde al file com'e' adesso."""
        scheda = self.schede.get(percorso)
        if scheda is None:
            return False
        try:
            stato = os.stat(percorso)
        except OSError:
            return True
        return scheda.get("dim") == stato.st_size and scheda.get("mod") == stato.st_mtime

    def _lavora(self):
        fatti = 0
        ultimo_avviso = time.monotonic()
        while not self._fermo:
            while self.cedi.is_set() and not self._fermo:
                time.sleep(PAUSA_PER_CEDERE)
            try:
                percorso = self._coda.get(timeout=0.5)
            except queue.Empty:
                break
            if not self._aggiornata(percorso):
                scheda = _scheda_o_niente(percorso)
                if scheda is not None and self.letto:
                    self.letto(percorso)
                with self._lucchetto:
                    self._metti(percorso, scheda)
                    self._modificato = True
                fatti += 1
            with self._lucchetto:
                # Un file tolto da togli() mentre era in coda, che qui resta
                # senza scheda, non e' ricontrollato: se torna nella sessione,
                # chiedi() lo rimette in coda (1.104.0).
                if percorso not in self._tolti_in_coda or self.schede.get(percorso) is not None:
                    self._verificati.add(percorso)
                self._tolti_in_coda.discard(percorso)
                self._in_coda.discard(percorso)
            if fatti and time.monotonic() - ultimo_avviso >= INTERVALLO_DEGLI_AVVISI:
                fatti = 0
                ultimo_avviso = time.monotonic()
                if self.avvisa:
                    self.avvisa()
        if self.avvisa and not self._fermo:
            self.avvisa()

    def ferma(self):
        self._fermo = True
        if self._filo is not None:
            self._filo.join(timeout=2)

    def aspetta(self, secondi=30):
        """Aspetta che la coda si svuoti; per le prove."""
        if self._filo is not None:
            self._filo.join(timeout=secondi)
