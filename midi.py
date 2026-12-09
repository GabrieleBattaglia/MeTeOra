# MeTeOra, i MIDI: FluidSynth con un banco di suoni General MIDI, resa in RAM come i SID.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 03/10/2026: nasce con la tappa 8 (issue 16). Nella 1.67.4 solo i banchi General MIDI, e la cartella dei temporanei saltata. Nella 3.0.0 i testi passano da lingua.py, per le traduzioni. Nella 3.1.0 lo scaricamento di un banco qualunque, con l'impronta git, per i componenti aggiuntivi. Nella 3.31.22 un MIDI che FluidSynth non sa leggere da' errore invece del silenzio. Nella 3.31.27 lo scaricamento con scarica di GBUtils, e i banchi scaricati sul file. Nella 3.31.60 la ricerca dei banchi avvisa a tempo, ogni INTERVALLO_DELLA_RICERCA_DEI_BANCHI secondi. Nella 3.31.73 apri_flusso con sid.flusso_condiviso. Nella 3.31.74 il synth del banco lasciato si chiude. Nella 3.31.75 FluidSynth passa da .parziale.

"""I MIDI di MeTeOra (tappa 8, issue 16).

Fino alla 1.64.0 i MIDI li leggeva libmodplug dentro libmpv, che senza i
patch di TiMidity suona ogni voce con lo stesso suono di ripiego. Adesso li
rende FluidSynth con un banco di suoni General MIDI, nello stesso modo dei
SID: un filo in disparte rende il brano in RAM, piu' in fretta del tempo
reale, e libmpv lo legge come un WAV virtuale.
Il banco lo sceglie chi ascolta: al primo MIDI MeTeOra cerca nei dischi i
banchi validi e li propone; se non ce ne sono, scarica FluidR3, il banco
storico di FluidSynth. FluidSynth stesso si scarica al primo MIDI.
"""

import contextlib
import ctypes
import hashlib
import io
import os
import string
import struct
import tempfile
import threading
import time
import zipfile
from ctypes import wintypes

import numpy as np

import percorsi
import sid
from lingua import _

# I file dei banchi di suoni, e le cartelle che la ricerca non visita.
ESTENSIONI_DEI_BANCHI = (".sf2", ".sf3")
CARTELLE_DA_SALTARE = frozenset({"windows", "$recycle.bin", "system volume information", "recovery", "config.msi", "$windows.~bt", "$windows.~ws",
    "$winreagent", "node_modules", ".git", "__pycache__"})
_DISCO_FISSO = 3


def e_un_banco(percorso):
    """Vero se il file e' un banco di suoni SoundFont, sf2 o sf3:
    un RIFF di tipo sfbk."""
    try:
        with open(percorso, "rb") as f:
            testa = f.read(12)
    except OSError:
        return False
    return len(testa) == 12 and testa[:4] == b"RIFF" and testa[8:12] == b"sfbk"


def general_midi(percorso):
    """Vero se il banco ha tutti gli strumenti del General MIDI: i 128
    programmi nel banco 0 e una batteria nel banco 128. Lo dice l'elenco dei
    preset, il chunk phdr dentro la lista pdta; i campioni, che possono
    pesare un gigabyte, si saltano senza leggerli (1.67.4)."""
    try:
        with open(percorso, "rb") as f:
            testa = f.read(12)
            if len(testa) < 12 or testa[:4] != b"RIFF" or testa[8:12] != b"sfbk":
                return False
            fine = 8 + struct.unpack("<I", testa[4:8])[0]
            while f.tell() + 8 <= fine:
                intestazione = f.read(8)
                if len(intestazione) < 8:
                    return False
                nome, dimensione = intestazione[:4], struct.unpack("<I", intestazione[4:])[0]
                if nome == b"LIST" and f.read(4) == b"pdta":
                    fine_della_lista = f.tell() + dimensione - 4
                    while f.tell() + 8 <= fine_della_lista:
                        sotto = f.read(8)
                        if len(sotto) < 8:
                            return False
                        nome_sotto, dimensione_sotto = sotto[:4], struct.unpack("<I", sotto[4:])[0]
                        if nome_sotto == b"phdr":
                            return _preset_general_midi(f.read(dimensione_sotto))
                        f.seek(dimensione_sotto + (dimensione_sotto & 1), 1)
                    return False
                if nome == b"LIST":
                    f.seek(dimensione - 4 + (dimensione & 1), 1)
                else:
                    f.seek(dimensione + (dimensione & 1), 1)
    except (OSError, struct.error):
        return False
    return False


def _preset_general_midi(dati):
    """Dai record del phdr, 38 byte l'uno con l'ultimo che chiude l'elenco:
    vero se ci sono i 128 programmi del banco 0 e una batteria nel 128."""
    programmi, batteria = set(), False
    for indice in range(len(dati) // 38 - 1):
        programma, banco = struct.unpack_from("<HH", dati, indice * 38 + 20)
        if banco == 0 and programma < 128:
            programmi.add(programma)
        elif banco == 128:
            batteria = True
    return len(programmi) == 128 and batteria


def dimensione_da_leggere(byte):
    """La dimensione di un banco in MB: con un decimale sotto i 10 MB, il punto
    come separatore, perche' sotto il mezzo MB l'arrotondamento dava 0 MB."""
    mega = byte / 1_000_000
    if mega < 10:
        # Traduttori: la dimensione di un banco di suoni in megabyte, con un decimale dopo il punto.
        return _("{mega:.1f} MB").format(mega=mega)
    # Traduttori: la dimensione di un banco di suoni in megabyte, senza decimali.
    return _("{mega} MB").format(mega=round(mega))


# Ogni quanti secondi, al piu', la ricerca dei banchi dice a che punto e':
# come la lettura delle cartelle, ogni dieci. Fino alla 3.31.59 lo diceva
# ogni 2000 cartelle, e su un disco veloce la console letta da sola
# balbettava numeri piu' volte al secondo (3.31.60, rilievo R62).
INTERVALLO_DELLA_RICERCA_DEI_BANCHI = 10.0


def dischi_fissi():
    """Le radici dei dischi fissi del computer, per esempio C:\\ ed E:\\."""
    kernel32 = ctypes.windll.kernel32
    maschera = kernel32.GetLogicalDrives()
    radici = []
    for indice, lettera in enumerate(string.ascii_uppercase):
        radice = f"{lettera}:\\"
        if maschera & (1 << indice) and kernel32.GetDriveTypeW(wintypes.LPCWSTR(radice)) == _DISCO_FISSO:
            radici.append(radice)
    return radici


def cerca_banchi(radici=None, avvisa=None, fermo=None):
    """I banchi General MIDI nelle radici, di partenza tutti i dischi fissi:
    lista di (percorso, dimensione in byte), in ordine di nome. I banchi di
    pochi strumenti, che suonerebbero un MIDI con strumenti sbagliati o
    mancanti, restano fuori (Gabriele, 3 ottobre 2026).
    avvisa(cartelle) arriva al piu' ogni INTERVALLO_DELLA_RICERCA_DEI_BANCHI
    secondi con le cartelle visitate fin li'; fermo(), se c'e' e torna vero,
    interrompe la ricerca. Le cartelle di sistema, nascoste o illeggibili si
    saltano, e anche quella dei file temporanei, dove i banchi sono di
    passaggio."""
    trovati = []
    visitate = 0
    avvisato = time.monotonic()
    temporanei = os.path.normcase(tempfile.gettempdir())
    for radice in radici if radici is not None else dischi_fissi():
        for cartella, sottocartelle, files in os.walk(radice, onerror=lambda _errore: None):
            if fermo is not None and fermo():
                return sorted(trovati, key=lambda t: os.path.basename(t[0]).casefold())
            visitate += 1
            if avvisa is not None and time.monotonic() - avvisato >= INTERVALLO_DELLA_RICERCA_DEI_BANCHI:
                avvisato = time.monotonic()
                avvisa(visitate)
            sottocartelle[:] = [s for s in sottocartelle if s.casefold() not in CARTELLE_DA_SALTARE and not s.startswith("$")
                and os.path.normcase(os.path.join(cartella, s)) != temporanei]
            for nome in files:
                if nome.lower().endswith(ESTENSIONI_DEI_BANCHI):
                    percorso = os.path.join(cartella, nome)
                    if general_midi(percorso):
                        with contextlib.suppress(OSError):
                            trovati.append((percorso, os.path.getsize(percorso)))
    return sorted(trovati, key=lambda t: os.path.basename(t[0]).casefold())


def durata(percorso):
    """I secondi di un file MIDI secondo la sua mappa dei tempi, o None se
    non si legge: mutagen.File non riconosce i MIDI, la sua classe SMF si'."""
    try:
        from mutagen.smf import SMF

        secondi = SMF(percorso).info.length
    except Exception:  # noqa: BLE001 - un MIDI rovinato non deve fermare chi chiede
        return None
    return float(secondi) if secondi else None


# FluidSynth, la versione provata il 3 ottobre 2026: lo zip ufficiale per
# Windows a 64 bit, la sua impronta, e le due DLL che servono.
FLUIDSYNTH_URL = "https://github.com/FluidSynth/fluidsynth/releases/download/v2.6.1/fluidsynth-v2.6.1-win10-x64-cpp11.zip"
FLUIDSYNTH_SHA256 = "fab7a2e4b85675b66970f97a39bbc239729c5e0f237198b5922a6a73cbc8677c"
FLUIDSYNTH_DLL = ("libfluidsynth-3.dll", "sndfile.dll")
# FluidR3 GM, il banco che MeTeOra scarica quando nei dischi non ne trova:
# licenza MIT, le fonti in ordine di preferenza e la dimensione giusta.
FLUIDR3_NOME = "FluidR3_GM.sf2"
FLUIDR3_URL = (
    "https://github.com/pianobooster/fluid-soundfont/releases/download/v3.1/FluidR3_GM.sf2",
    "https://github.com/fhunleth/midi_synth/releases/download/v0.1.0/FluidR3_GM.sf2",
)
FLUIDR3_DIMENSIONE = 148398306
# FluidSynth aspetta due secondi dopo l'ultimo evento prima di dire finito:
# la coda delle note che si spengono.
CODA = 2.0
_SUONA = 1
# La stima dell'attesa dopo un salto: FluidSynth rende un MIDI piu' di cento
# volte piu' in fretta del tempo reale (misura del 3 ottobre 2026).
VELOCITA_STIMATA = 50.0
VELOCITA_MASSIMA_STIMATA = 100.0
# I livelli dei messaggi di FluidSynth che si tacciono: avvisi, informazioni
# e messaggi di debug, che finirebbero sulla console.
_LIVELLI_TACIUTI = (2, 3, 4)
# Ogni quanto lo scaricamento dice a che punto e', in secondi: anche quando
# il server non dice quanto e' lungo il file (3.31.27).
AVANZAMENTO_DELLO_SCARICAMENTO = 0.25
# I pezzi con cui si legge un banco scaricato, per controllarne l'impronta.
_PEZZO_DELL_IMPRONTA = 1 << 20


def cartella_fluidsynth():
    """Dove MeTeOra tiene FluidSynth scaricato: accanto ai suoi dati."""
    return percorsi.percorso_dati("fluidsynth")


def cartella_dei_banchi():
    """Dove MeTeOra mette i banchi che scarica."""
    return percorsi.percorso_dati("banchi")


def fluidsynth_presente():
    return all(os.path.isfile(os.path.join(cartella_fluidsynth(), dll)) for dll in FLUIDSYNTH_DLL)


def _scarica(url, avanza=None, destinazione=None):
    """I byte di un URL, o con destinazione il file, che si scrive a mano a
    mano: avanza(scaricati, totale) ogni AVANZAMENTO_DELLO_SCARICAMENTO, con
    totale None se il server non lo dice. Lo fa scarica di GBUtils, con il suo
    contesto_ssl, e un guasto della rete o del file solleva la sua eccezione,
    come prima. Un file arrivato a meta' torna com'e': lo scartano i controlli
    di chi chiama, sulla dimensione o sull'impronta. Fino alla 3.31.26 era una
    copia ridotta di scarica, senza contesto_ssl, che teneva in memoria anche
    i 148 MB di FluidR3 (3.31.27, rilievo R26)."""
    from GBUtils import scarica

    if not url.startswith("https://"):
        raise ValueError(_("solo indirizzi https: {url}").format(url=url))
    esito = scarica(url, destinazione, avanzamento=avanza, timeout=60, intestazioni={"User-Agent": "MeTeOra"}, intervallo=AVANZAMENTO_DELLO_SCARICAMENTO)
    if esito.motivo in ("rete", "file"):
        raise esito.errore
    return esito.dati


def _impronta_git_del_file(percorso):
    """impronta_git del file, letto a pezzi, senza tenerlo tutto in memoria."""
    impronta = hashlib.sha1(b"blob %d\0" % os.path.getsize(percorso))  # noqa: S324 - e' l'impronta di git, non una protezione
    with open(percorso, "rb") as f:
        while pezzo := f.read(_PEZZO_DELL_IMPRONTA):
            impronta.update(pezzo)
    return impronta.hexdigest()


def _e_il_banco(percorso, dimensione, impronta):
    """Vero se il file scaricato ha la dimensione, l'intestazione di un banco
    e, se c'e', l'impronta git attese."""
    if os.path.getsize(percorso) != dimensione:
        return False
    with open(percorso, "rb") as f:
        testa = f.read(12)
    return testa[:4] == b"RIFF" and testa[8:12] == b"sfbk" and (not impronta or _impronta_git_del_file(percorso) == impronta)


def scarica_fluidsynth(avanza=None):
    """Scarica FluidSynth, ne controlla l'impronta e ne mette le DLL nella
    sua cartella. Solleva OSError se qualcosa non va."""
    dati = _scarica(FLUIDSYNTH_URL, avanza)
    if hashlib.sha256(dati).hexdigest() != FLUIDSYNTH_SHA256:
        raise OSError(_("lo zip di FluidSynth scaricato non è quello atteso"))
    cartella = cartella_fluidsynth()
    os.makedirs(cartella, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(dati)) as archivio:
        for nome in archivio.namelist():
            if os.path.basename(nome) in FLUIDSYNTH_DLL and "/bin/" in nome:
                # Prima su .parziale, poi al suo posto, come i banchi: una
                # scrittura interrotta non lascia una DLL a meta' che
                # fluidsynth_presente prenderebbe per buona (3.31.75, rilievo R80).
                destinazione = os.path.join(cartella, os.path.basename(nome))
                with open(destinazione + ".parziale", "wb") as f:
                    f.write(archivio.read(nome))
                os.replace(destinazione + ".parziale", destinazione)
    if not fluidsynth_presente():
        raise OSError(_("nello zip di FluidSynth mancano le DLL attese"))


def fluidsynth_caricato():
    """Vero se FluidSynth e' gia' caricato in questa sessione: allora le sue
    DLL non si cancellano."""
    return bool(_LIBRERIA)


def impronta_git(dati):
    """L'impronta che git da' a un file, quella che le API di GitHub dicono
    senza scaricarlo: lo sha1 della parola blob, della dimensione e dei byte."""
    return hashlib.sha1(b"blob %d\0" % len(dati) + dati).hexdigest()  # noqa: S324 - e' l'impronta di git, non una protezione


def scarica_banco(titolo, nome_file, fonti, dimensione, impronta=None, avanza=None):
    """Scarica un banco di suoni dalla prima fonte che risponde, controlla
    dimensione, intestazione e, se c'e', l'impronta git, lo mette nella
    cartella dei banchi e ne restituisce il percorso. titolo e' il nome da
    dire; OSError se nessuna fonte va (3.1.0: prima valeva solo per FluidR3)."""
    cartella = cartella_dei_banchi()
    os.makedirs(cartella, exist_ok=True)
    destinazione = os.path.join(cartella, nome_file)
    errori = []
    # Il banco va direttamente sul disco, e i controlli si fanno sul file:
    # in memoria FluidR3 arrivava a circa 300 MB (3.31.27, rilievo R26).
    parziale = destinazione + ".parziale"
    for url in fonti:
        try:
            _scarica(url, avanza, parziale)
            buono = _e_il_banco(parziale, dimensione, impronta)
        except OSError as e:
            errori.append(str(e))
            buono = None
        if not buono:
            if buono is False:
                errori.append(_("{url}: il file non è {banco}").format(url=url, banco=titolo))
            with contextlib.suppress(OSError):
                os.remove(parziale)
            continue
        os.replace(parziale, destinazione)
        return destinazione
    raise OSError("; ".join(errori) or _("nessuna fonte di {banco} risponde").format(banco=titolo))


def scarica_fluidr3(avanza=None):
    """Scarica FluidR3 GM dalla prima fonte che risponde, controlla dimensione
    e intestazione, e restituisce il percorso del banco. OSError se nessuna
    fonte va."""
    return scarica_banco("FluidR3 GM", FLUIDR3_NOME, FLUIDR3_URL, FLUIDR3_DIMENSIONE, avanza=avanza)


# La libreria di FluidSynth, caricata alla prima resa.
_LIBRERIA = []
_LIBRERIA_BLOCCO = threading.Lock()


def _fluid():
    with _LIBRERIA_BLOCCO:
        if _LIBRERIA:
            return _LIBRERIA[0]
        try:
            dll = ctypes.CDLL(os.path.join(cartella_fluidsynth(), FLUIDSYNTH_DLL[0]))
        except OSError:
            # Le DLL ci sono ma non si caricano: si cancellano, cosi'
            # fluidsynth_presente torna falso e lo scaricamento si ripropone;
            # prima ogni MIDI falliva senza uscita (3.31.75, rilievo R80).
            for nome in FLUIDSYNTH_DLL:
                with contextlib.suppress(OSError):
                    os.remove(os.path.join(cartella_fluidsynth(), nome))
            raise
        p = ctypes.c_void_p
        firme = {
            "new_fluid_settings": (p, []),
            "fluid_settings_setnum": (ctypes.c_int, [p, ctypes.c_char_p, ctypes.c_double]),
            "fluid_settings_setint": (ctypes.c_int, [p, ctypes.c_char_p, ctypes.c_int]),
            "fluid_settings_setstr": (ctypes.c_int, [p, ctypes.c_char_p, ctypes.c_char_p]),
            "new_fluid_synth": (p, [p]),
            "fluid_synth_sfload": (ctypes.c_int, [p, ctypes.c_char_p, ctypes.c_int]),
            "fluid_synth_system_reset": (ctypes.c_int, [p]),
            "new_fluid_player": (p, [p]),
            "fluid_player_add": (ctypes.c_int, [p, ctypes.c_char_p]),
            "fluid_player_play": (ctypes.c_int, [p]),
            "fluid_player_get_status": (ctypes.c_int, [p]),
            "fluid_player_get_total_ticks": (ctypes.c_int, [p]),
            "fluid_player_stop": (ctypes.c_int, [p]),
            "fluid_synth_write_s16": (ctypes.c_int, [p, ctypes.c_int, p, ctypes.c_int, ctypes.c_int, p, ctypes.c_int, ctypes.c_int]),
            "delete_fluid_player": (None, [p]),
            "delete_fluid_synth": (None, [p]),
            "delete_fluid_settings": (None, [p]),
            "fluid_set_log_function": (p, [ctypes.c_int, p, p]),
        }
        for nome, (risultato, argomenti) in firme.items():
            funzione = getattr(dll, nome)
            funzione.restype, funzione.argtypes = risultato, argomenti
        for livello in _LIVELLI_TACIUTI:
            dll.fluid_set_log_function(livello, None, None)
        _LIBRERIA.append(dll)
        return dll


# I synth con il banco gia' caricato, pronti per il brano dopo: caricare
# FluidR3, 148 MB, a ogni MIDI ritarderebbe ogni partenza.
_SYNTH = {}
_SYNTH_BLOCCO = threading.Lock()
_SYNTH_TENUTI = 2
# I banchi dei synth in uso, quanti per banco, e i banchi lasciati da
# svuota_la_scorta e non piu' presi: un synth in uso di un banco lasciato,
# alla fine del suo brano, si chiude invece di tornare in scorta, dove
# restava fino al prossimo cambio di banco (3.31.74, rilievo R79).
_IN_USO = {}
_LASCIATI = set()


def _prendi_il_synth(banco):
    """(settings, synth) con il banco caricato, dalla scorta o nuovo.
    OSError se il banco non si carica."""
    with _SYNTH_BLOCCO:
        _LASCIATI.discard(banco)
        _IN_USO[banco] = _IN_USO.get(banco, 0) + 1
        scorta = _SYNTH.get(banco)
        if scorta:
            return scorta.pop()
    try:
        return _nuovo_synth(banco)
    except BaseException:
        with _SYNTH_BLOCCO:
            _non_piu_in_uso(banco)
        raise


def _non_piu_in_uso(banco):
    """Un synth del banco non e' piu' in uso: da chiamare con il lucchetto."""
    rimasti = _IN_USO.get(banco, 0) - 1
    if rimasti > 0:
        _IN_USO[banco] = rimasti
    else:
        _IN_USO.pop(banco, None)


def _nuovo_synth(banco):
    """(settings, synth) nuovi con il banco caricato; OSError se non si carica."""
    fs = _fluid()
    settings = fs.new_fluid_settings()
    fs.fluid_settings_setnum(settings, b"synth.sample-rate", float(sid.FREQUENZA))
    fs.fluid_settings_setstr(settings, b"player.timing-source", b"sample")
    fs.fluid_settings_setint(settings, b"synth.lock-memory", 0)
    synth = fs.new_fluid_synth(settings)
    if not synth or fs.fluid_synth_sfload(synth, banco.encode("utf-8"), 1) < 0:
        if synth:
            fs.delete_fluid_synth(synth)
        fs.delete_fluid_settings(settings)
        raise OSError(f"il banco di suoni {banco} non si carica")
    return settings, synth


def _rendi_il_synth(banco, coppia):
    """Rimette il synth nella scorta del suo banco, azzerato, o lo chiude."""
    _fluid().fluid_synth_system_reset(coppia[1])
    with _SYNTH_BLOCCO:
        _non_piu_in_uso(banco)
        if banco not in _LASCIATI:
            scorta = _SYNTH.setdefault(banco, [])
            if len(scorta) < _SYNTH_TENUTI:
                scorta.append(coppia)
                return
    _chiudi_il_synth(coppia)


def _chiudi_il_synth(coppia):
    fs = _fluid()
    fs.delete_fluid_synth(coppia[1])
    fs.delete_fluid_settings(coppia[0])


def svuota_la_scorta(tranne=None):
    """Chiude i synth tenuti da parte, tranne quelli del banco dato: per
    quando il banco cambia."""
    with _SYNTH_BLOCCO:
        da_chiudere = [coppia for banco, scorta in _SYNTH.items() if banco != tranne for coppia in scorta]
        for banco in [b for b in _SYNTH if b != tranne]:
            del _SYNTH[banco]
        _LASCIATI.update(b for b in _IN_USO if b != tranne)
    for coppia in da_chiudere:
        _chiudi_il_synth(coppia)


class BranoMidi(sid.BranoSid):
    """Un MIDI reso in memoria con FluidSynth, da un filo che corre in
    anticipo: come un sottobrano dei SID, di cui riprende l'attesa e la
    lettura. secondi e' la durata dalla mappa dei tempi, piu' la coda."""

    VELOCITA_STIMATA = VELOCITA_STIMATA
    VELOCITA_MASSIMA_STIMATA = VELOCITA_MASSIMA_STIMATA

    def __init__(self, percorso, banco, secondi):
        # Il vettore prima del synth e del lettore: un MemoryError per una
        # durata enorme non li perde, e il synth con il banco caricato torna
        # in scorta (3.31.73, rilievo R76).
        self.totale = int(secondi * sid.FREQUENZA) * sid.CANALI
        self.dati = np.zeros(self.totale, dtype=np.int16)
        self._banco = banco
        self._coppia = _prendi_il_synth(banco)
        fs = _fluid()
        self._player = fs.new_fluid_player(self._coppia[1])
        if not self._player or fs.fluid_player_add(self._player, percorso.encode("utf-8")) != 0 or fs.fluid_player_play(self._player) != 0:
            self._lascia_il_player(percorso)
        # FluidSynth legge il file solo al primo blocco reso: un MIDI rovinato,
        # troncato o vuoto passa add e play, e qui risulta gia' finito senza un
        # tick. Prima della 3.31.22 suonava tutta la durata in silenzio.
        primo = min(sid.BLOCCO, self.totale)
        if primo:
            indirizzo = self.dati.ctypes.data
            fs.fluid_synth_write_s16(self._coppia[1], primo // sid.CANALI, indirizzo, 0, 2, indirizzo, 1, 2)
        if fs.fluid_player_get_status(self._player) != _SUONA and fs.fluid_player_get_total_ticks(self._player) <= 0:
            fs.fluid_player_stop(self._player)
            self._lascia_il_player(percorso)
        self.pronti = primo
        self._fermo = False
        self._condizione = threading.Condition()
        self._partenza = time.perf_counter()
        self._filo = threading.Thread(target=self._lavora, name="MeTeOra, resa del MIDI", daemon=True)
        self._filo.start()

    def _lascia_il_player(self, percorso):
        """Il MIDI non si apre: il player si chiude, il synth torna alla
        scorta, e OSError, che python-mpv fa diventare un brano non aperto."""
        if self._player:
            _fluid().delete_fluid_player(self._player)
        _rendi_il_synth(self._banco, self._coppia)
        raise OSError(f"FluidSynth non apre {percorso}")

    def _lavora(self):
        fs = _fluid()
        synth = self._coppia[1]
        try:
            while self.pronti < self.totale and not self._fermo and fs.fluid_player_get_status(self._player) == _SUONA:
                n = min(sid.BLOCCO, self.totale - self.pronti)
                indirizzo = self.dati[self.pronti:].ctypes.data
                fs.fluid_synth_write_s16(synth, n // sid.CANALI, indirizzo, 0, 2, indirizzo, 1, 2)
                with self._condizione:
                    self.pronti += n
                    self._condizione.notify_all()
        finally:
            # Finito prima della durata attesa: il resto e' silenzio, gia'
            # zero, e chi legge non deve aspettarlo.
            with self._condizione:
                self.pronti = self.totale
                self._condizione.notify_all()
            fs.fluid_player_stop(self._player)
            fs.delete_fluid_player(self._player)
            _rendi_il_synth(self._banco, self._coppia)


# I MIDI aperti, per chiave (percorso, banco, secondi), come i SID.
_CONDIVISI = {}
_CONDIVISI_BLOCCO = threading.Lock()


def apri_flusso(percorso, banco, secondi):
    """Un flusso WAV sul MIDI reso con il banco dato; i flussi aperti insieme
    sullo stesso MIDI condividono la resa, come i SID."""
    chiave = (os.path.normcase(os.path.abspath(percorso)), banco, secondi)
    return sid.flusso_condiviso(_CONDIVISI, _CONDIVISI_BLOCCO, chiave, lambda: BranoMidi(percorso, banco, secondi))
