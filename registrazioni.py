# MeTeOra, le registrazioni: le radio e gli indirizzi in rete scritti su file.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 10/11/2026: nasce con la 3.5.0, issue 42. Nella 3.11.0 le dirette HTTP lette da diretta.py, senza riconnessioni. Nella 3.13.2 le unioni lunghe senza troncare, e le parti salvate a file se l'unione fallisce. Nella 3.15.0 bit, frequenza e canali scelti, e il WAV con RF64. Nella 3.26.0 l'attesa che segue la sorgente, con la pausa per motivo, i ricollegamenti detti quando arriva l'audio, con il buco dall'ultimo dato, i marker dei titoli e delle riprese, il salvataggio in fretta, ogni pacchetto sul disco e il recupero delle parti, anche di quella aperta al crollo; la diretta riconosciuta da se'. Nella 3.26.4 l'unione senza ricodificare, e secondi e byte senza lucchetto. Nella 3.26.9 i flussi dei siti chiesti a pezzi. Nella 3.26.24 nome_del_capitolo, Capitolo e il numero per i capitoli senza nome. Nella 3.31.1 la parte FLAC aperta al crollo contata dai fotogrammi e chiusa sul posto. Nella 3.31.2 gli indirizzi che sono una playlist. Nella 3.31.62 FORMATI ha i campi con il nome, nella namedtuple Formato. Nella 3.31.87 rimaste tocca solo gli avanzi delle registrazioni. Nella 3.31.88 i contenitori scritti a mano vanno in unione.py.

"""Le registrazioni (3.5.0, issue 42).

Si registra cio' che arriva dalla rete, le radio e gli indirizzi dei siti, e
non i file, che sono gia' sul disco (Gabriele, 10 novembre 2026). La
registrazione la fa un libmpv suo, in modo codifica, che apre lo stesso
flusso del brano che suona, con le sue intestazioni, e lo scrive nella
cartella Registrazioni accanto ai dati: il brano puo' cambiare, e la
registrazione va avanti finche' non la si ferma. Mentre scrive il file ha
in fondo .parziale, cosi' la plancia non lo mostra; fermata, prende il suo
nome, con il titolo e la data, come Rai Radio 3 2026-11-10 16.05.12.mp3.

I formati sono quelli che la libmpv di MeTeOra sa scrivere, provati il 10
novembre 2026: MP3, il predefinito, Opus, AAC, e senza perdita FLAC e WAV,
come ha chiesto Gabriele. La qualita' di partenza e' MP3 a 128 kbps, 44,1
kHz, stereo, e si adatta alla sorgente per risparmiare spazio: mono se la
sorgente e' mono, con meta' dei kbps, mai piu' kbps della sorgente, mai piu'
campioni al secondo della sorgente. Opus vuole i 48 kHz, e i formati senza
perdita tengono la frequenza della sorgente, fino a 96 kHz.
Dalla 3.15.0, per la post-produzione (Gabriele), si scelgono anche i canali,
della sorgente, mono o stereo, per tutti i formati; e per FLAC e WAV i bit,
16, 24 o, solo per il WAV, 32 in virgola mobile, e la frequenza, della
sorgente o fissa a 44.1, 48 o 96 kHz. Il WAV passa a RF64 oltre i 4 GB.

Con l'attesa di Alt con R sempre accesa la registrazione segue la sorgente
(Gabriele, 15 novembre 2026): la finestra la mette in pausa quando la
sorgente tace e la riprende nello stesso file, e qui la pausa ha il suo
motivo, a mano, la sorgente o la rete. Una diretta che perde la connessione
lo dice ad alla_caduta, e la finestra la ricollega. Dalla sua connessione
arrivano i titoli in onda, che con le riprese diventano i marker del file
finale, contati sul suo tempo, senza le pause e senza la riserva tagliata.
L'unione non ricodifica: MP3 e AAC si accodano a fotogrammi, il WAV a
campioni, l'Opus a pacchetti in un Ogg solo; solo il FLAC si riscrive, senza
perdere niente. Un'ora si salva in pochi secondi, e secondi, byte e
avanzamento si leggono senza il lucchetto, che l'unione tiene. Accanto alle
parti il file .parti.json le descrive: le parti rimaste da un crollo si
recuperano all'avvio, con i loro tagli e i loro marker.
Dopo la revisione del 15 novembre 2026 una ripresa, e un ricollegamento, si
dicono quando la parte nuova riceve l'audio, con alla_ripresa, e non quando
libmpv comincia ad aprire la rete; il marker della ripresa nasce allora. Il
buco di un ricollegamento si conta dall'ultimo dato arrivato, non dalla
caduta detta da libmpv. Una diretta che il chiamante non sa riconoscere la
riconosce la registrazione, dal suo libmpv. libmpv scrive ogni pacchetto sul
disco appena fatto, flush_packets: dopo un crollo la parte in corso c'e'
tutta, e il recupero le rifa' l'intestazione.
"""

import collections
import contextlib
import datetime
import functools
import json
import math
import os
import re
import threading
import time

import librerie  # noqa: F401

# isort: split
import mpv

import diretta
import motore
import percorsi
import unione
import valori
from lingua import _

# Un formato delle registrazioni: il nome da dire, il codificatore di FFmpeg,
# il contenitore, l'estensione e se e' con perdita. Dalla 3.31.62 i campi si
# leggono per nome, non per posizione (rilievo R65).
Formato = collections.namedtuple("Formato", "nome codificatore contenitore estensione con_perdita")
FORMATI = {
    "mp3": Formato("MP3", "libmp3lame", "mp3", ".mp3", True),
    "opus": Formato("Opus", "libopus", "ogg", ".opus", True),
    "aac": Formato("AAC", "aac", "adts", ".aac", True),
    "flac": Formato("FLAC", "flac", "flac", ".flac", False),
    "wav": Formato("WAV", "pcm_s16le", "wav", ".wav", False),
}
FORMATO_PREDEFINITO = "mp3"
# I kbps che si possono scegliere, da valori, e quelli di partenza.
QUALITA = valori.QUALITA_DI_REGISTRAZIONE
QUALITA_PREDEFINITA = 128
FREQUENZA = 44100
# Senza perdita, con la frequenza della sorgente, al piu' questa (3.15.0: prima 48).
FREQUENZA_SENZA_PERDITA = 96000
# I parametri scelti nelle impostazioni (Gabriele, 3.15.0): i bit di FLAC e
# WAV, 32 in virgola mobile solo per il WAV; la frequenza senza perdita, 0
# quella della sorgente; i canali, della sorgente, mono o stereo.
BIT = valori.BIT_DI_REGISTRAZIONE
BIT_PREDEFINITI = 16
FREQUENZE = valori.FREQUENZE_DI_REGISTRAZIONE
CANALI = valori.CANALI_DI_REGISTRAZIONE
CANALI_DELLA_SORGENTE = "sorgente"
# Quanto si aspetta, al piu', che libmpv chiuda il file. L'unione che
# riscrive le parti si aspetta finche' il file cresce, perche' su otto ore
# ci mette minuti (141 volte il tempo reale, misura del 14 novembre 2026), e
# si da' per bloccata se non cresce per ATTESA_DELL_UNIONE_FERMA secondi; la
# si guarda ogni PASSO_DELL_UNIONE (3.13.2: prima si troncava dopo dieci minuti).
ATTESA_DELLA_CHIUSURA = 10.0
ATTESA_DELL_UNIONE_FERMA = 60.0
PASSO_DELL_UNIONE = 2.0
# Ogni quanto l'unione dice a che punto e', e guarda se deve fermarsi.
SGUARDO_DELL_UNIONE = 0.25
# Allo spegnimento di Windows la parte in corso si chiude in fretta, e le
# parti diventano subito file: Windows non aspetta (Gabriele, 15 novembre 2026).
ATTESA_IN_FRETTA = 2.0
# I marker automatici (Gabriele, 15 novembre 2026): il nome e' il titolo in
# onda, con gli spazi ridotti e al piu' tanti caratteri, come il nome del
# file; due marker automatici stanno ad almeno DISTANZA_DEI_MARKER secondi
# d'orologio, e un titolo che arriva prima rinomina quello di prima, che
# resta dov'e': certe radio mandano un segnaposto e poi il titolo vero, o
# alternano il loro nome e il brano.
LUNGHEZZA_DEL_MARKER = 80
DISTANZA_DEI_MARKER = 20.0
# Il primo titolo, se arriva entro tanti secondi di registrazione, va
# all'inizio del file: e' il titolo di partenza.
PRIMO_MARKER = 20.0
# Un titolo gia' andato in onda negli ultimi tanti secondi non fa un marker
# nuovo (revisione del 15 novembre 2026): e' il nome della radio fra un brano
# e l'altro, o l'alternanza del nome e del brano, che faceva un marker ogni
# venti secondi e una riga ogni dieci. Il marker si dice quando il suo nome
# e' fermo, a DISTANZA_DEI_MARKER secondi dalla nascita: con il titolo vero,
# e non con il segnaposto che lo precede.
RIPETIZIONE_DEI_TITOLI = 600.0
# Il file che descrive le parti.
FILE_DELLE_PARTI = ".parti.json"
VERSIONE_DELLE_PARTI = 1
# Al recupero una parte piu' pesante di cosi' ha dentro dell'audio, e non si
# cancella nemmeno se non lo si sa contare (3.31.1): le intestazioni di una
# parte appena aperta stanno sotto i 10 KB, col riempimento del FLAC.
PESO_DA_TENERE = 64 << 10
_NON_VALIDI = re.compile(r'[<>:"/\\|?*\x00-\x1f]+')
_PARTE_RIMASTA = re.compile(r"^(?P<base>.+)\.parziale(?P<numero>\d+)$")


def cartella():
    """Dove MeTeOra mette le registrazioni: la cartella Registrazioni, accanto ai dati."""
    return percorsi.percorso_dati("Registrazioni")


def estensioni():
    """Le estensioni dei file delle registrazioni."""
    return {dati[3] for dati in FORMATI.values()}


def _occupato(percorso):
    """Vero se il percorso e' gia' di una registrazione: il file, la sua
    prima parte o il file delle parti, che nasce con la prima parte. Prima
    del 15 novembre 2026 si guardava .parziale, mentre le parti sono
    .parziale1 e seguenti, e due registrazioni dello stesso titolo nello
    stesso secondo avevano lo stesso file."""
    return any(os.path.exists(percorso + coda) for coda in ("", ".parziale", ".parziale1", FILE_DELLE_PARTI))


def nome_del_file(titolo, quando, estensione, dove=None):
    """Il percorso libero di una registrazione: il titolo senza i caratteri
    che Windows non vuole, la data e l'ora, e un numero se c'e' gia'."""
    pulito = " ".join(_NON_VALIDI.sub(" ", titolo or "").split())[:80].rstrip(". ") or _("Registrazione")
    base = os.path.join(dove or cartella(), f"{pulito} {quando:%Y-%m-%d %H.%M.%S}")
    percorso, n = base + estensione, 2
    while _occupato(percorso):
        percorso, n = f"{base} {n}{estensione}", n + 1
    return percorso


def nome_del_marker(testo):
    """Il nome di un marker automatico: il testo con gli spazi ridotti, al
    piu' LUNGHEZZA_DEL_MARKER caratteri; vuoto se non resta niente, e allora
    il marker si chiama come quelli di T, M e il numero."""
    nome = " ".join(str(testo or "").split())
    return nome[:LUNGHEZZA_DEL_MARKER].rstrip() if len(nome) > LUNGHEZZA_DEL_MARKER else nome


def nome_del_capitolo(titolo, numero):
    """Il nome del marker del capitolo numero di una puntata, da 1: il suo
    titolo, o, per un capitolo senza nome, Capitolo e il numero, come lo
    dicono l'avviso della registrazione e la virgola. Prima il marker si
    chiamava come quelli di T, M e un numero suo, e l'avviso diceva capitolo
    e il numero del capitolo (revisione dell'unione, 15 novembre 2026)."""
    # Traduttori: il marker di un capitolo senza nome di una puntata registrata, come Capitolo 3.
    return nome_del_marker(titolo) or _("Capitolo {numero}").format(numero=numero)


def parametri(formato, kbps, sorgente_kbps=None, canali=None, frequenza=None, scelta_canali=CANALI_DELLA_SORGENTE, scelta_frequenza=0):
    """(kbps o None per i formati senza perdita, canali, frequenza) di una
    registrazione: la qualita' scelta, adattata alla sorgente, quando se ne
    sanno i kbps, i canali e la frequenza. scelta_canali, mono o stereo,
    vince sui canali della sorgente; scelta_frequenza, se non e' 0, e' la
    frequenza dei formati senza perdita (3.15.0)."""
    if scelta_canali in ("mono", "stereo"):
        canali = 1 if scelta_canali == "mono" else 2
    canali = 1 if canali == 1 else 2
    if not FORMATI[formato].con_perdita:
        return None, canali, scelta_frequenza or min(frequenza or FREQUENZA, FREQUENZA_SENZA_PERDITA)
    if canali == 1:
        kbps = kbps // 2
    if sorgente_kbps and sorgente_kbps > 0:
        kbps = min(kbps, sorgente_kbps)
    kbps = max([q for q in QUALITA if q <= kbps] or [QUALITA[0]])
    frequenza = 48000 if formato == "opus" else min(frequenza or FREQUENZA, FREQUENZA)
    return kbps, canali, frequenza


def bit_per(formato, bit):
    """I bit di una registrazione nel formato dato: None per quelli con
    perdita; il FLAC arriva a 24, il WAV anche a 32 in virgola mobile."""
    if FORMATI[formato].con_perdita:
        return None
    if formato == "flac":
        return 24 if bit in (24, 32) else 16
    return bit if bit in BIT else BIT_PREDEFINITI


def nome_dei_bit(bit):
    """I bit come si dicono: 24 bit, o 32 bit in virgola mobile."""
    if bit == 32:
        # Traduttori: la profondita' di una registrazione WAV a 32 bit in virgola mobile.
        return _("32 bit in virgola mobile")
    # Traduttori: la profondita' di una registrazione senza perdita, come 24 bit.
    return _("{n} bit").format(n=bit)


def _codifica(formato, kbps, bit, svuota=True):
    """Le opzioni di libmpv in modo codifica per il formato: il codificatore,
    il formato dei campioni, le opzioni del codificatore e del contenitore.
    Il WAV a 24 bit vuole campioni a 32, di cui tiene i 24 piu' alti, come il
    FLAC a 24 con bits_per_raw_sample; il WAV ha rf64=auto, che resta un WAV
    normale fino ai 4 GB e passa a RF64 oltre, dove la sua intestazione non
    basta piu' (prove del 14 novembre 2026). Con svuota ogni pacchetto va sul
    disco appena fatto, flush_packets: senza, libmpv scriveva a blocchi di
    256 KB, e dopo un crollo una parte MP3 a 128 kbps piu' giovane di sedici
    secondi era vuota (revisione del 15 novembre 2026). L'Ogg dell'Opus tiene
    i pacchetti fino a riempire una pagina, un secondo: con svuota le pagine
    sono di un quinto di secondo, e l'unione le rifa' di un secondo. La
    riscrittura dell'unione non ne ha bisogno."""
    codificatore, contenitore = FORMATI[formato].codificatore, FORMATI[formato].contenitore
    opzioni = {"of": contenitore, "oac": codificatore}
    if svuota:
        opzioni["ofopts"] = "flush_packets=1,page_duration=200000" if formato == "opus" else "flush_packets=1"
    if formato == "wav":
        opzioni["oac"], opzioni["audio_format"] = {16: ("pcm_s16le", "s16"), 24: ("pcm_s24le", "s32"), 32: ("pcm_f32le", "float")}[bit or BIT_PREDEFINITI]
        opzioni["ofopts"] = "rf64=auto,flush_packets=1" if svuota else "rf64=auto"
    elif formato == "flac":
        opzioni["audio_format"] = "s32" if bit == 24 else "s16"
        if bit == 24:
            opzioni["oacopts"] = "bits_per_raw_sample=24"
    elif kbps:
        opzioni["oacopts"] = f"b={kbps}k"
    return opzioni


def descrizione(formato, kbps, canali, frequenza, bit=None):
    """Il formato come si dice: MP3 a 128 kbps, stereo, 44.1 kHz, o WAV a 24
    bit, stereo, 48 kHz."""
    nome = FORMATI[formato].nome
    # Traduttori: i canali di una registrazione.
    voci = _("mono") if canali == 1 else _("stereo")
    khz = f"{frequenza / 1000:g}"
    if kbps:
        # Traduttori: il formato di una registrazione, come MP3 a 128 kbps, stereo, 44.1 kHz; i decimali col punto.
        return _("{nome} a {kbps} kbps, {canali}, {khz} kHz").format(nome=nome, kbps=kbps, canali=voci, khz=khz)
    # Traduttori: il formato di una registrazione senza perdita, come FLAC a 24 bit, stereo, 48 kHz.
    return _("{nome} a {bit}, {canali}, {khz} kHz").format(nome=nome, bit=nome_dei_bit(bit or BIT_PREDEFINITI), canali=voci, khz=khz)


class Parte:
    """Una parte di una registrazione: il suo file, i secondi del flusso da
    cui comincia, quelli registrati, e quanti se ne tolgono in testa
    all'unione. Dal 15 novembre 2026 anche i suoi marker, come liste [secondi
    dal suo inizio, nome, di ripresa, nome di base]; quando e' partita e
    finita, sull'orologio; e per una parte nata da un ricollegamento il buco
    d'orologio fra la caduta e lei, che della riserva non si toglie. Dalla
    revisione dello stesso giorno anche l'orologio dell'ultimo dato arrivato,
    che dopo una rete piantata viene prima della fine detta da libmpv; l'ora
    vera della partenza, per il recupero; se ha gia' ricevuto l'audio; e il
    motivo della pausa da cui riprende, o None per la prima."""

    def __init__(self, file, inizio=0.0):
        self.file, self.inizio = file, inizio
        self.secondi = self.taglio = 0.0
        # L'ultima posizione detta da libmpv, che a fine flusso non la dice piu'.
        self.posizione = inizio
        self.marker = []
        self.partita = self.finita = 0.0
        self.buco = 0.0
        self.ultimo_dato = 0.0
        self.partita_ora = 0.0
        self.viva = False
        self.ripresa = None
        # Vero se l'ultimo dato lo annota la lettura della rete di MeTeOra:
        # time-pos cresce anche quando libmpv, alla fine, decodifica i
        # pacchetti che teneva da parte, e dopo una rete piantata sembrava che
        # i dati fossero arrivati fino alla caduta.
        self.dati_contati = False
        # Il marker della ripresa, quando c'e', e il titolo arrivato prima di
        # lui, dalla riserva della connessione nuova, che gli va nel nome.
        self.marker_della_ripresa = None
        self.titolo_della_ripresa = None


class Registrazione:
    """Una registrazione di un flusso in rete: avvia, pausa, ferma, elimina.
    Va a parti: la pausa chiude la parte in corso e la ripresa ne apre una
    nuova, perche' in pausa libmpv continua a leggere la diretta, e alla
    ripresa registrerebbe anche il pezzo saltato; e un salto in avanti fino
    alla diretta la ferma (prove del 10 novembre 2026). Ogni connessione a una
    radio Icecast riceve subito una riserva di secondi gia' trasmessi, venti
    e piu' per Rai Radio 3: nelle parti dopo la prima e' audio della pausa o
    gia' registrato, e all'unione si toglie. Si misura cosi': dopo la riserva
    libmpv registra al passo dell'orologio, e i secondi registrati in piu'
    dell'orologio sono la riserva. Dopo un ricollegamento si toglie solo il
    doppione: i secondi della caduta, che la riserva riporta, restano
    (Gabriele, 15 novembre 2026). Una puntata, che si salta, riprende invece
    dal punto a cui era arrivata, e finisce da se' quando finisce lei.
    All'unione MP3 e AAC si accodano a fotogrammi, anche con la riserva da
    togliere, il WAV a campioni e l'Opus a pacchetti, in un Ogg solo; il
    FLAC si riscrive, senza perdere niente.
    al_termine(registrazione), se c'e', arriva da un filo a parte quando il
    flusso finisce da se': una puntata registrata tutta, con lo stato
    completa, o una radio che cade, con lo stato interrotta. Con
    alla_caduta(registrazione, secondi della parte) una diretta che cade va
    invece in pausa per la rete, e chi la riceve decide se ricollegarla; i
    secondi sono zero se la parte non aveva ricevuto niente, come un
    tentativo di ricollegarsi che non riesce.
    al_marker(registrazione, numero, nome, secondi) dice ogni marker
    automatico, con i secondi del suo punto sul file finale: quello di un
    titolo quando il suo nome e' fermo, quello di una ripresa subito.
    alla_ripresa(registrazione, motivo) dice che una parte ha ricevuto
    l'audio, con il motivo della pausa che finisce, o None per la prima: per
    la rete e' il ricollegamento riuscito. Arrivano tutti dai fili di libmpv e
    della rete: non devono aspettare niente.
    Con da_riconoscere la registrazione guarda da se', a file aperto, se il
    flusso e' una diretta, come fa il motore: di rete, che non si salta e
    senza una lunghezza in byte (revisione del 15 novembre 2026).
    I comandi che chiudono una parte aspettano libmpv: chi li chiama da una
    finestra li fa in disparte."""

    def __init__(self, sorgente, titolo, flusso, formato=FORMATO_PREDEFINITO, kbps=QUALITA_PREDEFINITA, canali=2, frequenza=FREQUENZA, al_termine=None,
            quando=None, dove=None, bit=BIT_PREDEFINITI, dal_vivo=None, al_marker=None, alla_caduta=None, capitoli=(), percorso=None, alla_ripresa=None,
            da_riconoscere=False):
        self.sorgente, self.titolo, self.flusso = sorgente, titolo, flusso
        self.formato, self.canali, self.frequenza = formato, canali, frequenza
        # I kbps valgono solo per i formati con perdita.
        self.kbps = kbps if FORMATI[formato].con_perdita else None
        # I bit di FLAC e WAV (3.15.0), None per i formati con perdita.
        self.bit = bit_per(formato, bit)
        self.percorso = percorso or nome_del_file(titolo, quando or datetime.datetime.now(), FORMATI[formato].estensione, dove)
        self.stato = "pronta"
        # Una diretta la riconosce anche il motore, da un flusso di rete che
        # non si salta: chi lo sa lo dice con dal_vivo (Gabriele, 15 novembre 2026).
        self.dal_vivo = bool(getattr(flusso, "dal_vivo", False) if dal_vivo is None else dal_vivo)
        # I capitoli di una puntata, [(secondi, titolo)], dalla sua scheda:
        # il file ha il tempo della sorgente, e diventano marker all'unione.
        self.capitoli = [(_numero(c[0]), str(c[1] or "")) for c in capitoli or () if isinstance(c, (list, tuple)) and len(c) >= 2]
        # Il motivo della pausa: mano, sorgente o rete; None fuori dalla pausa.
        self.motivo = None
        # Durante l'unione, da 0 a 1, e se si sta salvando; quanti secondi ha
        # preso l'ultimo salvataggio. in_salvataggio e salvataggio li leggono
        # solo le prove (revisione 1, rilievo R93).
        self.avanzamento = None
        self.in_salvataggio = False
        self.salvataggio = None
        # I file delle parti che non si sono unite, se e' successo (3.13.2).
        self.parti_separate = []
        # I marker per il file finale, (file, secondi, nome), pronti dopo
        # l'unione, e quanti ne sono nati.
        self.marker_finali = []
        self.numero_dei_marker = 0
        # Le parti trovate all'avvio, per una registrazione recuperata; i
        # secondi delle parti rimaste file separati, che non sono piu' parti.
        self.recuperate = 0
        self._secondi_separati = None
        self._al_termine, self._al_marker, self._alla_caduta, self._alla_ripresa = al_termine, al_marker, alla_caduta, alla_ripresa
        self._da_riconoscere = bool(da_riconoscere) and not self.dal_vivo
        self._blocco = threading.RLock()
        # Il lucchetto dei marker, che il filo della rete prende e il blocco
        # no: non aspetta mai niente. Quello del file delle parti, ancora piu' sotto.
        self._blocco_dei_marker = threading.Lock()
        self._blocco_delle_parti = threading.Lock()
        self._annotazione = self.percorso + FILE_DELLE_PARTI
        self._annotazione_tolta = False
        # Le parti chiuse, quella in corso con il suo libmpv e l'evento della
        # sua fine, e quella che si sta chiudendo, che conta nei secondi.
        self._parti = []
        self._parte = self._lettore = self._finita = None
        self._chiudendo = None
        # L'ultimo titolo visto, contro i doppioni delle connessioni nuove;
        # l'ultimo marker automatico, (orologio, voce), per la distanza minima;
        # i titoli visti, con l'orologio dell'ultima volta, contro le
        # ripetizioni; e il marker da dire quando il suo nome e' fermo,
        # (orologio, parte, voce, numero).
        self._ultimo_titolo = None
        self._ultimo_marker = None
        self._titoli_visti = {}
        self._da_avvisare = None
        # In fretta, allo spegnimento di Windows: l'unione si ferma.
        self._in_fretta = False
        # Per una registrazione recuperata senza il file delle parti, o con il
        # file finale gia' scritto: le parti diventano file, senza unirle.
        self._solo_parti = False

    @property
    def descrizione(self):
        return descrizione(self.formato, self.kbps, self.canali, self.frequenza, self.bit)

    @property
    def file_finali(self):
        """I file che la registrazione ha lasciato: il suo, o le parti separate."""
        if self.parti_separate:
            return list(self.parti_separate)
        return [self.percorso] if os.path.exists(self.percorso) else []

    def _registrati(self, parte, lettore):
        """(secondi registrati, taglio) della parte in corso, letti da libmpv."""
        with contextlib.suppress(Exception):
            adesso = lettore.time_pos
            if adesso is not None and float(adesso) > parte.posizione:
                parte.posizione = float(adesso)
                if not parte.dati_contati:
                    parte.ultimo_dato = time.monotonic()
        secondi = max(0.0, parte.posizione - parte.inizio)
        return secondi, self._taglio(parte, secondi)

    def _taglio(self, parte, secondi):
        """I secondi da togliere in testa a una parte di una diretta che non
        e' la prima: la riserva, i secondi registrati in piu' dell'orologio,
        senza il buco d'orologio di un ricollegamento, che la riserva
        riporta e non e' un doppione. L'orologio si ferma all'ultimo dato
        arrivato (revisione del 15 novembre 2026): con la rete piantata libmpv
        dice la fine solo dopo l'attesa della lettura, quindici secondi, che
        non sono stati registrati."""
        if not self.dal_vivo or not self._parti:
            return 0.0
        riserva = secondi - ((parte.ultimo_dato or time.monotonic()) - parte.partita)
        return min(secondi, max(0.0, riserva - parte.buco))

    def _apri_la_parte(self, ricollegamento=False, ripresa=None):
        os.makedirs(os.path.dirname(self.percorso), exist_ok=True)
        # Una puntata riprende dal punto a cui era arrivata.
        inizio = 0.0 if self.dal_vivo else sum(parte.secondi for parte in self._parti)
        parte = Parte(f"{self.percorso}.parziale{len(self._parti) + 1}", inizio)
        parte.ripresa = ripresa
        opzioni_di_libmpv = {**motore.OPZIONI_DI_BASE, "o": parte.file, **_codifica(self.formato, self.kbps, self.bit),
            "audio_channels": "mono" if self.canali == 1 else "stereo", "audio_samplerate": self.frequenza}
        try:
            lettore = mpv.MPV(**opzioni_di_libmpv)
        except Exception as e:
            # libmpv che non parte e' un errore da dire.
            raise OSError(str(e)) from e
        finita = threading.Event()
        parte.partita, parte.partita_ora = time.monotonic(), time.time()
        if ricollegamento and self._parti:
            # Il buco va dall'ultimo dato della parte caduta, non dalla sua fine.
            caduta = self._parti[-1]
            parte.buco = max(0.0, parte.partita - (caduta.ultimo_dato or caduta.finita))
        # La parte e' in corso prima che libmpv apra la rete: il primo titolo
        # puo' arrivare subito.
        self._parte, self._lettore, self._finita = parte, lettore, finita
        prima = self.stato
        try:
            if self.flusso.intestazioni:
                lettore["http-header-fields"] = list(self.flusso.intestazioni)
            lettore.register_event_callback(lambda evento: self._evento(lettore, finita, evento))
            lettore.observe_property("time-pos", lambda _nome, valore: self._posizione(parte, valore))
            # Di un video con l'audio a parte si registra l'audio.
            indirizzo = self.flusso.audio[0] if self.flusso.audio else self.flusso.indirizzo
            # Una diretta HTTP la legge MeTeOra, come nel motore (issue 46,
            # 3.11.0), e i titoli in onda arrivano dai suoi metadati ICY; di
            # una che legge libmpv da' l'icy-title dei metadati (15 novembre
            # 2026), anche di una che si riconosce solo a file aperto.
            if self.dal_vivo and not self.flusso.intestazioni and not self.flusso.audio and diretta.da_leggere(indirizzo):
                al_titolo = functools.partial(self._titolo_nella_parte, parte)
                lettore.register_stream_protocol(diretta.SCHEMA, lambda uri: _lettura_della_diretta(uri, al_titolo, parte))
                indirizzo = diretta.indirizzo_per_mpv(indirizzo)
                parte.dati_contati = True
            elif self.dal_vivo or self._da_riconoscere:
                lettore.observe_property("metadata", lambda _nome, metadati: self._metadati(parte, metadati))
            self._annota()
            # In corso prima di aprire: una connessione rifiutata arriva alla
            # fine in un attimo, e una fine prima di in_corso non contava, e
            # la registrazione restava viva senza flusso (15 novembre 2026).
            self.stato = "in_corso"
            di_loadfile = [f"start={inizio:.3f}"] if inizio else []
            # Il flusso a pezzi, come lo vuole YouTube, che a una richiesta
            # aperta risponde a circa 26 KB/s: nel motore dal 15 novembre 2026,
            # e anche qui, o un video di un'ora si scaricava in mezz'ora.
            pezzo = getattr(self.flusso, "pezzo", None)
            if pezzo:
                di_loadfile.append(f"{motore.OPZIONE_DEL_PEZZO}={int(pezzo)}")
            if di_loadfile:
                lettore.command("loadfile", indirizzo, "replace", "-1", ",".join(di_loadfile))
            else:
                lettore.command("loadfile", indirizzo)
        except Exception as e:
            self._parte = self._lettore = self._finita = None
            self.stato = prima
            lettore.terminate()
            self._annota()
            raise OSError(str(e)) from e

    def _chiudi_la_parte(self, attesa=ATTESA_DELLA_CHIUSURA):
        """libmpv chiude il file della parte in corso e se ne va; la parte va
        fra quelle chiuse, se ha qualcosa."""
        parte, lettore, finita = self._parte, self._lettore, self._finita
        if lettore is None:
            return
        parte.secondi, parte.taglio = self._registrati(parte, lettore)
        parte.finita = time.monotonic()
        # Mentre si chiude conta ancora nei secondi, letti senza il lucchetto.
        self._chiudendo = parte
        self._parte = self._lettore = self._finita = None
        # Il marker che aspettava il suo nome fermo si dice adesso: la parte
        # non riceve piu' titoli. Di una registrazione eliminata, no.
        detto = self._marker_da_dire(forza=True)
        if self.stato != "eliminata":
            self._di_il_marker(detto)
        with contextlib.suppress(Exception):
            lettore.command("stop")
        finita.wait(attesa)
        with contextlib.suppress(Exception):
            lettore.terminate()
        try:
            vuota = not os.path.getsize(parte.file)
        except OSError:
            # libmpv non ha scritto niente, come per una connessione rifiutata.
            self._chiudendo = None
            self._annota()
            return
        if vuota:
            with contextlib.suppress(OSError):
                os.remove(parte.file)
            self._chiudendo = None
            self._annota()
            return
        if not parte.secondi:
            # Un file breve si scrive prima che libmpv dica una posizione.
            parte.secondi = _durata_del_file(parte.file)
        self._parti = [*self._parti, parte]
        self._chiudendo = None
        self._annota()

    def _evento(self, lettore, finita, evento):
        """Il filo degli eventi di libmpv: non prende il lucchetto, perche' chi
        chiude una parte lo tiene mentre terminate aspetta questo filo."""
        identita = evento.event_id.value
        if identita == mpv.MpvEventID.FILE_LOADED:
            if lettore is self._lettore and self._da_riconoscere and not self.dal_vivo:
                self._riconosci_la_diretta(lettore)
            return
        if identita != mpv.MpvEventID.END_FILE:
            return
        if evento.data.reason == mpv.MpvEventEndFile.REDIRECT:
            # L'indirizzo era una playlist, PLS o M3U con dentro il flusso
            # vero, come certe radio: libmpv la toglie e apre cio' che
            # contiene. Non e' la fine del flusso, e il motore non la conta;
            # qui fermava la registrazione prima del primo byte (3.31.2).
            return
        finita.set()
        if lettore is self._lettore and self.stato == "in_corso":
            # Il flusso e' finito da se': il file si chiude in un altro filo,
            # perche' libmpv non si chiude dal filo dei suoi eventi.
            completa = evento.data.reason == mpv.MpvEventEndFile.EOF and not self.dal_vivo
            threading.Thread(target=self._finito_da_se, args=(lettore, completa), name="MeTeOra, registrazione finita da se'", daemon=True).start()

    def _riconosci_la_diretta(self, lettore):
        """A file aperto, dal filo degli eventi: un flusso di rete che non si
        salta e non ha una lunghezza in byte e' una diretta, come per il
        motore (3.3.0). Il motore lo sa solo dopo aver aperto il suo, e mai con
        lo speaker: una radio Icecast aperta con Ctrl con V e registrata subito
        era una puntata, senza pause automatiche, senza taglio della riserva e
        senza ricollegamenti (revisione del 15 novembre 2026). La lunghezza
        tiene fuori una puntata da un server che non si lascia saltare; la
        durata no, perche' libmpv la stima anche di una radio, da quello che ha
        letto."""
        with contextlib.suppress(Exception):
            if lettore.demuxer_via_network and not lettore.seekable and not lettore.file_size:
                self.dal_vivo, self.capitoli = True, []
                self._annota()
                # Il titolo in onda arrivato prima di saperlo vale adesso.
                parte = self._parte
                if parte is not None:
                    self._metadati(parte, lettore.metadata)

    def _finito_da_se(self, lettore, completa):
        """Il flusso e' finito da se'. Una diretta con alla_caduta va in pausa
        per la rete, con la parte chiusa, e chi la riceve decide; le altre
        finiscono, complete o interrotte, come prima. Il richiamo arriva anche
        se la chiusura solleva qualcosa: senza, la registrazione restava aperta
        per sempre, e MeTeOra non si chiudeva piu' (revisione del 15 novembre 2026)."""
        caduta = richiamo = None
        try:
            with self._blocco:
                if lettore is not self._lettore or self.stato != "in_corso":
                    return
                if self.dal_vivo and self._alla_caduta is not None:
                    parte = self._parte
                    richiamo = "caduta"
                    self.stato, self.motivo = "in_pausa", "rete"
                    self._chiudi_la_parte()
                    # Un tentativo che non ha ricevuto niente dura zero.
                    caduta = max(0.0, parte.finita - parte.partita) if parte.viva else 0.0
                else:
                    richiamo = "termine"
                    self.stato = "completa" if completa else "interrotta"
                    self._finisci()
        finally:
            if richiamo == "caduta":
                self._alla_caduta(self, caduta or 0.0)
            elif richiamo == "termine" and self._al_termine is not None:
                self._al_termine(self)

    def avvia(self):
        """Comincia a scrivere. OSError se la cartella non si crea, o libmpv
        non parte."""
        with self._blocco:
            self._apri_la_parte()
            self.stato = "in_corso"

    @property
    def secondi(self):
        """I secondi registrati, che non crescono in pausa, senza la riserva
        delle riprese. Senza il lucchetto (15 novembre 2026): la finestra e gli
        avvisi li leggono mentre una pausa chiude una parte, o un'unione di
        ore tiene il lucchetto, e prima R fermava la finestra finche' l'unione
        non finiva."""
        chiudendo, parti, parte = self._chiudendo, self._parti, self._parte
        if not parti and parte is None and chiudendo is None and self._secondi_separati is not None:
            # Le parti diventate file separati, con la loro riserva.
            return self._secondi_separati
        secondi = sum(p.secondi - p.taglio for p in parti)
        if chiudendo is not None and chiudendo not in parti:
            secondi += chiudendo.secondi - chiudendo.taglio
        if parte is not None and parte is not chiudendo:
            registrati = max(0.0, parte.posizione - parte.inizio)
            secondi += registrati - self._taglio(parte, registrati)
        return max(0.0, secondi)

    @property
    def byte(self):
        """I byte scritti, anche questi senza il lucchetto."""
        parte = self._parte
        file = [p.file for p in self._parti] + ([parte.file] if parte is not None else []) + list(self.parti_separate)
        if self.stato in ("finita", "completa", "interrotta"):
            file.append(self.percorso)
        totale = 0
        for percorso in dict.fromkeys(file):
            with contextlib.suppress(OSError):
                totale += os.path.getsize(percorso)
        return totale

    def capitoli_passati(self):
        """Quanti capitoli di una puntata la registrazione ha gia' passato."""
        if self.dal_vivo or not self.capitoli:
            return 0
        secondi = self.secondi
        return sum(1 for inizio, _titolo in self.capitoli if inizio <= secondi)

    def pausa(self, valore, motivo="mano", flusso=None):
        """La pausa chiude la parte in corso; la ripresa ne apre una nuova.
        La pausa ha un motivo, mano, sorgente o rete; una pausa che c'e' gia'
        prende quello nuovo. La ripresa di una diretta dopo la rete e' un
        ricollegamento; dopo le altre pause ha un marker, come Ripresa alle
        16.05 (Gabriele, 15 novembre 2026), che nasce quando la parte nuova
        riceve l'audio: prima stava in una parte che, senza rete, restava vuota
        e si cancellava con lui. flusso, se c'e', e' quello fresco della
        sorgente, da riaprire. OSError se la ripresa non riesce ad aprire
        libmpv; una rete che non risponde arriva dopo, come una caduta."""
        with self._blocco:
            if valore and self.stato == "in_corso":
                self.stato, self.motivo = "in_pausa", motivo
                self._chiudi_la_parte()
            elif valore and self.stato == "in_pausa":
                self.motivo = motivo
            elif not valore and self.stato == "in_pausa":
                prima = self.motivo
                if flusso is not None:
                    self.flusso = flusso
                self._apri_la_parte(ricollegamento=prima == "rete", ripresa=prima or "mano")
                self.stato, self.motivo = "in_corso", None

    def metti_il_motivo(self, motivo):
        """Il motivo nuovo di una pausa che c'e' gia', senza toccare le parti."""
        if self.stato == "in_pausa":
            self.motivo = motivo

    def _posizione(self, parte, valore):
        """time-pos della libmpv della parte, nel filo dei suoi eventi: la
        posizione, e l'orologio dell'ultimo dato, quando cresce. La prima volta
        che cresce la parte ha l'audio: una ripresa lo dice, e mette il suo
        marker. Poi il marker che aspettava il suo nome fermo, se e' ora."""
        if valore is None:
            return
        try:
            valore = float(valore)
        except (TypeError, ValueError):
            return
        if valore > parte.posizione:
            parte.posizione = valore
            if not parte.dati_contati:
                parte.ultimo_dato = time.monotonic()
            if not parte.viva:
                parte.viva = True
                self._parte_viva(parte)
        if self._da_avvisare is not None:
            self._di_il_marker(self._marker_da_dire())

    def _parte_viva(self, parte):
        """La parte ha ricevuto l'audio: se e' nata da una ripresa, il marker
        della ripresa di una diretta; poi alla_ripresa, con il motivo della
        pausa da cui riprende, o None per la prima parte."""
        if parte is not self._parte:
            return
        if parte.ripresa is not None and self.dal_vivo and parte.ripresa != "rete":
            self._marker_di_ripresa(parte)
        if self._alla_ripresa is not None:
            self._alla_ripresa(self, parte.ripresa)

    def _metadati(self, parte, metadati):
        """metadata della libmpv della parte, nel suo filo: l'icy-title, solo
        di una diretta."""
        if not self.dal_vivo:
            return
        titolo = next((str(v) for k, v in (metadati or {}).items() if str(k).lower() == "icy-title"), "")
        if titolo:
            self._titolo_nella_parte(parte, titolo)

    def _titolo_nella_parte(self, parte, titolo):
        """Un titolo in onda arrivato dalla connessione della parte, dal filo
        che legge la rete o da quello degli eventi di libmpv: un marker nuovo,
        o il nome nuovo dell'ultimo se e' piu' vicino di DISTANZA_DEI_MARKER
        secondi d'orologio. Il primo titolo, nei primi secondi, va
        all'inizio del file. Un titolo gia' andato in onda negli ultimi
        RIPETIZIONE_DEI_TITOLI secondi non conta. Il marker nuovo si dice
        quando il suo nome e' fermo. Non prende il lucchetto della registrazione."""
        nome = nome_del_marker(titolo)
        if not nome:
            return
        detto = None
        with self._blocco_dei_marker:
            if parte is not self._parte or nome == self._ultimo_titolo:
                return
            self._ultimo_titolo = nome
            adesso = time.monotonic()
            visto = self._titoli_visti.get(nome)
            self._titoli_visti = {t: quando for t, quando in self._titoli_visti.items() if adesso - quando < RIPETIZIONE_DEI_TITOLI}
            self._titoli_visti[nome] = adesso
            if visto is not None and adesso - visto < RIPETIZIONE_DEI_TITOLI:
                return
            if self.dal_vivo and parte.ripresa not in (None, "rete") and parte.marker_della_ripresa is None:
                # La ripresa non ha ancora l'audio, e il suo marker: il titolo va nel suo nome.
                parte.titolo_della_ripresa = nome
                return
            if self._ultimo_marker is not None and adesso - self._ultimo_marker[0] < DISTANZA_DEI_MARKER:
                voce = self._ultimo_marker[1]
                if voce[2]:
                    # Su una ripresa il titolo si aggiunge: Ripresa alle 16.05: Caruso.
                    voce[1] = f"{voce[3]}: {nome}"
                else:
                    voce[1] = voce[3] = nome
            else:
                # Il marker di prima, se aspetta ancora, si dice adesso.
                detto = self._togli_il_sospeso()
                secondi = max(0.0, parte.posizione - parte.inizio)
                if not self.numero_dei_marker and not self._parti and secondi < PRIMO_MARKER:
                    secondi = 0.0
                voce = [secondi, nome, False, nome]
                parte.marker.append(voce)
                self.numero_dei_marker += 1
                self._ultimo_marker = (adesso, voce)
                self._da_avvisare = (adesso, parte, voce, self.numero_dei_marker)
        self._annota()
        self._di_il_marker(detto)

    def _marker_di_ripresa(self, parte):
        """Il marker all'inizio della parte di una ripresa, che ha appena
        ricevuto l'audio: si dice subito."""
        # Traduttori: il nome del marker messo dove una registrazione riprende dopo una pausa, come Ripresa alle 16.05.
        base = _("Ripresa alle {ora}").format(ora=f"{datetime.datetime.now():%H.%M}")
        with self._blocco_dei_marker:
            if parte is not self._parte or parte.marker_della_ripresa is not None:
                return
            prima = self._togli_il_sospeso()
            nome = f"{base}: {parte.titolo_della_ripresa}" if parte.titolo_della_ripresa else base
            voce = parte.marker_della_ripresa = [0.0, nome, True, base]
            parte.marker.append(voce)
            self.numero_dei_marker += 1
            self._ultimo_marker = (time.monotonic(), voce)
            numero = self.numero_dei_marker
        self._annota()
        self._di_il_marker(prima)
        self._di_il_marker((numero, nome, self._tempo_sul_file(parte, 0.0)))

    def _togli_il_sospeso(self):
        """Col lucchetto dei marker: il marker che aspettava di essere detto,
        tolto, come (numero, nome, secondi sul file); o None."""
        sospeso, self._da_avvisare = self._da_avvisare, None
        if sospeso is None:
            return None
        _creato, parte, voce, numero = sospeso
        return numero, voce[1], self._tempo_sul_file(parte, voce[0])

    def _marker_da_dire(self, forza=False):
        """Il marker che aspettava il suo nome fermo, se e' ora, o se forza."""
        with self._blocco_dei_marker:
            sospeso = self._da_avvisare
            if sospeso is None or (not forza and time.monotonic() - sospeso[0] < DISTANZA_DEI_MARKER):
                return None
            return self._togli_il_sospeso()

    def _di_il_marker(self, detto):
        if detto is not None and self._al_marker is not None:
            self._al_marker(self, *detto)

    def _tempo_sul_file(self, parte, secondi):
        """Dove cade sul file finale il punto a secondi dall'inizio della
        parte: dopo le parti chiuse prima di lei, senza i secondi tolti in
        testa. Una stima, finche' la registrazione e' aperta."""
        prima = 0.0
        for altra in list(self._parti):
            if altra is parte:
                break
            prima += max(0.0, altra.secondi - altra.taglio)
        taglio = parte.taglio if parte.finita else self._taglio(parte, max(0.0, parte.posizione - parte.inizio))
        return prima + max(0.0, secondi - taglio)

    def _avanza(self, frazione):
        self.avanzamento = frazione

    def _fermata(self):
        return self._in_fretta

    def _unisci(self):
        """Le parti chiuse in un file solo, quello della registrazione, con i
        marker portati sul suo tempo."""
        parti = list(self._parti)
        if not parti:
            return
        tagli = any(parte.taglio > 0 for parte in parti)
        provvisorio = self.percorso + ".unione"
        # Una parte recuperata da un crollo ha l'intestazione di un file non
        # chiuso, come il WAV di 48695 secondi o l'MP3 di zero: si rifa'
        # sempre, anche da sola (revisione del 15 novembre 2026).
        if len(parti) == 1 and not tagli and not self.recuperate:
            os.replace(parti[0].file, self.percorso)
            tratti = [(0.0, 0.0, parti[0].secondi)]
        else:
            try:
                try:
                    tratti = unione.accoda(parti, provvisorio, self.formato, self._avanza, self._fermata)
                except unione.DaRiscrivere:
                    tratti = _riscrivi(parti, provvisorio, self.formato, self.kbps, self.canali, self.frequenza, self.bit, self._avanza, self._fermata)
                os.replace(provvisorio, self.percorso)
            except BaseException:
                with contextlib.suppress(OSError):
                    os.remove(provvisorio)
                raise
        totale = sum(tratto[2] for tratto in tratti)
        self.marker_finali = self._marker_sul_file(parti, tratti, totale)
        for parte in parti:
            if parte.file != self.percorso:
                with contextlib.suppress(OSError):
                    os.remove(parte.file)
        unita = Parte(self.percorso)
        unita.secondi = totale
        self._parti = [unita]
        self._togli_l_annotazione()

    def _marker_sul_file(self, parti, tratti, totale):
        """I marker delle parti sul tempo del file finale, (file, secondi,
        nome), in ordine: ogni parte comincia dove dice il suo tratto, senza
        i secondi tolti in testa, e un marker caduto nella riserva tagliata va
        sulla giunzione. Per una puntata anche i capitoli della sorgente gia'
        registrati, che hanno il tempo del file."""
        voci = []
        for parte, (inizio, taglio, _tenuti) in zip(parti, tratti, strict=True):
            voci.extend((inizio + max(0.0, voce[0] - taglio), voce[1]) for voce in parte.marker)
        if not self.dal_vivo:
            voci.extend((inizio, nome_del_capitolo(titolo, numero)) for numero, (inizio, titolo) in enumerate(self.capitoli, 1) if 0.0 <= inizio < totale)
        voci.sort(key=lambda voce: voce[0])
        finali = []
        for tempo, nome in voci:
            tempo = min(max(0.0, tempo), max(0.0, totale))
            if finali and abs(finali[-1][1] - tempo) < 0.01:
                # Due marker nello stesso punto sono uno, con il nome del secondo.
                finali[-1] = (self.percorso, finali[-1][1], nome or finali[-1][2])
                continue
            finali.append((self.percorso, tempo, nome))
        return finali

    def _finisci(self):
        """Chiude la parte in corso e unisce le parti; se l'unione non
        riesce, per qualunque motivo, o si ferma per la fretta, le parti
        diventano file. Prima solo OSError: un'altra eccezione usciva da
        ferma, e la finestra non sapeva mai che il salvataggio era finito
        (revisione del 15 novembre 2026). Se anche questo non riesce, le parti
        restano con il file delle parti, al recupero dell'avvio."""
        with self._blocco:
            self._chiudi_la_parte()
            if not self._parti:
                # Non e' arrivato niente: nemmeno il file delle parti resta.
                self._togli_l_annotazione()
                return
            if len(self._parti) == 1 and self._parti[0].file == self.percorso:
                return
            self.in_salvataggio, self.avanzamento = True, 0.0
            inizio = time.monotonic()
            try:
                if self._solo_parti:
                    self._salva_le_parti()
                else:
                    self._unisci()
            except Exception:  # noqa: BLE001 - un'unione che non riesce non perde niente
                with contextlib.suppress(Exception):
                    self._salva_le_parti()
            finally:
                self.salvataggio = time.monotonic() - inizio
                self.in_salvataggio, self.avanzamento = False, None

    def _salva_le_parti(self):
        """Le parti che non si sono unite diventano file da ascoltare, uno per
        parte, come Rai Radio 3 2026-11-14 10.00.00 parte 1.mp3: niente di
        registrato si perde (3.13.2). Il percorso della registrazione e'
        quello della prima; parti_separate dice tutti i file. I marker restano
        sulla loro parte, con la riserva, che qui non si taglia."""
        base, estensione = os.path.splitext(self.percorso)
        salvate, voci, tutte = [], [], True
        self._secondi_separati = sum(parte.secondi for parte in self._parti)
        for numero, parte in enumerate(self._parti, 1):
            arrivo = _libero(f"{base} parte {numero}", estensione)
            try:
                if not (self.recuperate and not self._in_fretta and _ripara(parte, arrivo, self.formato)):
                    os.replace(parte.file, arrivo)
            except OSError:
                tutte = False
                continue
            salvate.append(arrivo)
            voci.extend((arrivo, voce[0], voce[1]) for voce in parte.marker)
            if not self.dal_vivo:
                voci.extend((arrivo, inizio - parte.inizio, nome_del_capitolo(titolo, numero)) for numero, (inizio, titolo) in enumerate(self.capitoli, 1)
                    if parte.inizio <= inizio < parte.inizio + max(parte.secondi, 0.0))
        self._parti = []
        self.marker_finali = voci
        if salvate:
            self.parti_separate = salvate
            self.percorso = salvate[0]
        if tutte:
            # Una parte che non si e' spostata resta al recupero dell'avvio.
            self._togli_l_annotazione()

    def ferma(self):
        """Ferma la registrazione e chiude il file. Torna il percorso del
        file, o None se non e' arrivato niente."""
        with self._blocco:
            if self.stato in ("in_corso", "in_pausa"):
                self.stato, self.motivo = "finita", None
            self._finisci()
        return self.percorso if os.path.exists(self.percorso) else None

    def salva_in_fretta(self, attesa=ATTESA_IN_FRETTA):
        """Allo spegnimento di Windows, che non aspetta (Gabriele, 15 novembre
        2026): la parte in corso si chiude in fretta e le parti diventano
        subito file, come quando l'unione non riesce; un'unione in corso in un
        altro filo si ferma e fa lo stesso. Torna i file. Una parte che
        intanto non si chiude resta, con il file delle parti, al recupero
        dell'avvio: non si perde niente."""
        self._in_fretta = True
        if not self._blocco.acquire(timeout=attesa + 1.0):
            return self.file_finali
        try:
            if self.stato == "eliminata":
                return []
            self._chiudi_la_parte(attesa)
            if self.stato in ("in_corso", "in_pausa"):
                self.stato, self.motivo = "finita", None
            if self._parti and not (len(self._parti) == 1 and self._parti[0].file == self.percorso):
                self._salva_le_parti()
            return self.file_finali
        finally:
            self._blocco.release()

    def elimina(self):
        # La chiamano solo le prove (revisione 1, rilievo R93).
        """Ferma la registrazione e ne cancella i file."""
        with self._blocco:
            self.stato = "eliminata"
            self._chiudi_la_parte()
            for percorso in [parte.file for parte in self._parti] + [self.percorso, self.percorso + ".unione"]:
                with contextlib.suppress(OSError):
                    os.remove(percorso)
            self._parti = []
            self.marker_finali = []
            self._togli_l_annotazione()

    # Il file delle parti, per il recupero dopo un crollo (15 novembre 2026).

    def _annota(self):
        """Il file delle parti accanto alla registrazione, riscritto a ogni
        parte aperta o chiusa e a ogni marker: i parametri, e di ogni parte il
        file, l'inizio, i secondi, il taglio e i marker. Senza di lui le parti
        di un crollo si recuperano solo come file separati."""
        parte = self._parte
        dati = {"versione": VERSIONE_DELLE_PARTI, "sorgente": self.sorgente, "titolo": self.titolo, "formato": self.formato, "kbps": self.kbps,
            "canali": self.canali, "frequenza": self.frequenza, "bit": self.bit, "dal_vivo": self.dal_vivo, "capitoli": [list(c) for c in self.capitoli],
            "parti": [_descrizione_della_parte(p) for p in self._parti], "in_corso": _descrizione_della_parte(parte) if parte is not None else None}
        with self._blocco_delle_parti:
            if self._annotazione_tolta or self.stato == "eliminata":
                return
            provvisorio = self._annotazione + ".tmp"
            with contextlib.suppress(OSError):
                with open(provvisorio, "w", encoding="utf-8") as f:
                    json.dump(dati, f, ensure_ascii=False)
                os.replace(provvisorio, self._annotazione)

    def _togli_l_annotazione(self):
        with self._blocco_delle_parti:
            self._annotazione_tolta = True
            for percorso in (self._annotazione, self._annotazione + ".tmp"):
                with contextlib.suppress(OSError):
                    os.remove(percorso)

    @classmethod
    def da_recuperare(cls, percorso):
        """La registrazione rimasta a meta' con il file percorso, dalle parti
        .parzialeN che ha accanto, ferma e pronta per ferma, che la unisce:
        con il file delle parti tornano i parametri, i tagli e i marker; senza,
        o con il file finale gia' scritto, le parti diventano file separati.
        None se non ha parti, o il formato non si riconosce.
        Dalla revisione del 15 novembre 2026 conta la parte che era in corso al
        crollo, che la prova di prima non vedeva: le parti senza audio, come
        quella appena aperta, si tolgono, e i loro marker vanno in fondo alla
        parte prima (prima una parte vuota mandava tutto a file separati, con
        un file vuoto); i secondi della parte in corso sono quelli che il file
        ha davvero, e il suo taglio si stima dall'ora della partenza e da
        quella dell'ultima scrittura. Un file delle parti rotto non ferma
        niente: valgono i numeri che si leggono. None anche se nessuna parte ha
        l'audio, e allora non resta niente.
        Dalla 3.31.1 la parte FLAC rimasta aperta si chiude sul posto e i
        suoi secondi si contano dai fotogrammi: prima libmpv ne diceva zero, e
        la parte si cancellava, o pochi, e l'unione la troncava. E una parte
        che pesa piu' di PESO_DA_TENERE non si cancella mai, nemmeno se il
        suo audio non si sa contare: allora le parti diventano file separati."""
        cartella_della_registrazione = os.path.dirname(percorso)
        file = sorted((int(trovato["numero"]), os.path.join(cartella_della_registrazione, nome)) for nome in _elenco(cartella_della_registrazione)
            if (trovato := _PARTE_RIMASTA.match(nome)) and os.path.join(cartella_della_registrazione, trovato["base"]) == percorso)
        if not file:
            return None
        dati = {}
        with contextlib.suppress(OSError, ValueError), open(percorso + FILE_DELLE_PARTI, encoding="utf-8") as f:
            dati = json.load(f)
        if not isinstance(dati, dict):
            dati = {}
        formato = dati.get("formato") if dati.get("formato") in FORMATI else next((k for k, v in FORMATI.items() if percorso.lower().endswith(v[3])), None)
        if formato is None:
            return None
        titolo = str(dati.get("titolo") or os.path.splitext(os.path.basename(percorso))[0])
        capitoli = dati.get("capitoli") if isinstance(dati.get("capitoli"), list) else ()
        reg = cls(str(dati.get("sorgente") or percorso), titolo, None, formato, int(_numero(dati.get("kbps"), QUALITA_PREDEFINITA)) or QUALITA_PREDEFINITA,
            1 if _numero(dati.get("canali"), 2) == 1 else 2, int(_numero(dati.get("frequenza"), FREQUENZA)) or FREQUENZA, dove=cartella_della_registrazione,
            bit=int(_numero(dati.get("bit"), BIT_PREDEFINITI)) or BIT_PREDEFINITI, dal_vivo=bool(dati.get("dal_vivo")), capitoli=capitoli, percorso=percorso)
        in_corso = dati.get("in_corso") if isinstance(dati.get("in_corso"), dict) else {}
        chiuse = [voce for voce in dati.get("parti") or [] if isinstance(voce, dict)] if isinstance(dati.get("parti"), list) else []
        descritte = {str(voce.get("file")): voce for voce in [*chiuse, in_corso] if voce}
        parti, non_misurate = [], False
        for _numero_della_parte, nome in file:
            voce = descritte.get(os.path.basename(nome)) or {}
            marker = [[_numero(m[0]), str(m[1]), False, str(m[1])] for m in voce.get("marker") or [] if isinstance(m, list) and len(m) >= 2] if isinstance(
                voce.get("marker"), list) else []
            if formato == "flac":
                # La parte FLAC rimasta aperta si chiude sul posto, senza
                # ricodificare: l'unione e i file separati la vogliono chiusa.
                with contextlib.suppress(Exception):
                    unione.chiudi_il_flac(nome)
            presenti = _audio_della_parte(nome, formato)
            if presenti <= 0 and _pesa(nome):
                # Ha dei dati, ma non si sa quanto audio: non si butta e non
                # si unisce, e tutte le parti diventano file separati.
                parte = Parte(nome, max(0.0, _numero(voce.get("inizio"))))
                parte.marker = marker
                parti.append(parte)
                non_misurate = True
                continue
            if presenti <= 0:
                if parti:
                    parti[-1].marker.extend([[parti[-1].secondi, m[1], False, m[3]] for m in marker])
                with contextlib.suppress(OSError):
                    os.remove(nome)
                continue
            parte = Parte(nome, max(0.0, _numero(voce.get("inizio"))))
            # I secondi detti alla chiusura, senza il riempimento in coda di
            # libmpv; della parte in corso, che non li ha, quelli del file.
            detti = _numero(voce.get("secondi"))
            parte.secondi = detti if detti > 0 else presenti
            parte.taglio = min(parte.secondi, max(0.0, _numero(voce.get("taglio"))))
            if voce and voce is in_corso and reg.dal_vivo and parti:
                parte.taglio = _taglio_stimato(nome, parte.secondi, voce)
            parte.marker = marker
            parti.append(parte)
        if not parti:
            reg._togli_l_annotazione()
            return None
        reg._parti = parti
        reg.stato = "finita"
        reg.recuperate = len(parti)
        reg._solo_parti = non_misurate or not dati or os.path.exists(percorso)
        return reg


def _pesa(percorso):
    """Vero se il file di una parte pesa piu' di PESO_DA_TENERE: ha dentro
    dell'audio, e al recupero non si cancella."""
    try:
        return os.path.getsize(percorso) > PESO_DA_TENERE
    except OSError:
        return False


def _descrizione_della_parte(parte):
    """Una parte nel file delle parti; anche l'ora vera della partenza e il
    buco, per stimare al recupero il taglio della parte in corso."""
    return {"file": os.path.basename(parte.file), "inizio": parte.inizio, "secondi": parte.secondi, "taglio": parte.taglio,
        "marker": [[voce[0], voce[1]] for voce in list(parte.marker)], "partita_ora": parte.partita_ora, "buco": parte.buco}


def _numero(valore, predefinito=0.0):
    """Un numero dal file delle parti, che dopo un crollo puo' essere rotto:
    predefinito se non lo e'."""
    try:
        numero = float(valore)
    except (TypeError, ValueError):
        return predefinito
    return numero if math.isfinite(numero) else predefinito


def _taglio_stimato(percorso, secondi, voce):
    """Il taglio della parte che era in corso al crollo, che il file delle
    parti non sa: la riserva, i secondi del file in piu' di quelli d'orologio
    fra la partenza e l'ultima scrittura, senza il buco di un
    ricollegamento. Senza l'ora della partenza, zero, come prima."""
    partita = _numero(voce.get("partita_ora"))
    if partita <= 0:
        return 0.0
    try:
        ultima = os.path.getmtime(percorso)
    except OSError:
        return 0.0
    riserva = secondi - max(0.0, ultima - partita)
    return min(secondi, max(0.0, riserva - max(0.0, _numero(voce.get("buco")))))


def _audio_della_parte(percorso, formato):
    """I secondi d'audio che il file di una parte ha davvero, da
    unione.secondi_dell_audio; un file che cosi' non si legge li chiede a
    libmpv."""
    secondi = unione.secondi_dell_audio(percorso, formato)
    return _durata_del_file(percorso) if secondi is None else secondi


def _ripara(parte, arrivo, formato):
    """Una parte recuperata in un file suo, arrivo, con l'intestazione rifatta
    dall'accodamento di lei sola, senza tagli: un WAV o un MP3 non chiusi
    dicevano 48695 secondi o zero. Vero se e' riuscito, e allora la parte non
    c'e' piu'; il FLAC, che si riscriverebbe, resta com'e'."""
    sola = Parte(parte.file)
    sola.secondi = parte.secondi
    try:
        unione.accoda([sola], arrivo, formato, lambda _frazione: None, lambda: False)
    except Exception:  # noqa: BLE001 - una parte che non si ripara si salva com'e'
        with contextlib.suppress(OSError):
            os.remove(arrivo)
        return False
    with contextlib.suppress(OSError):
        os.remove(parte.file)
    return True


def _elenco(cartella_da_guardare):
    try:
        return os.listdir(cartella_da_guardare)
    except OSError:
        return []


def _libero(base, estensione):
    """Il primo percorso libero: base con l'estensione, o con un numero."""
    percorso, n = base + estensione, 2
    while os.path.exists(percorso):
        percorso, n = f"{base} {n}{estensione}", n + 1
    return percorso


def rimaste(cartella_da_guardare):
    """Le registrazioni rimaste a meta' nella cartella, dopo un crollo o uno
    spegnimento a forza: i percorsi finali di quelle che hanno parti
    .parzialeN, da recuperare con Registrazione.da_recuperare. I file
    .unione rimasti a meta' si tolgono, e cosi' il file delle parti di una
    registrazione senza piu' parti. Da chiamare solo all'avvio, quando
    nessuna registrazione scrive."""
    nomi = _elenco(cartella_da_guardare)
    basi = {os.path.join(cartella_da_guardare, trovato["base"]) for nome in nomi if (trovato := _PARTE_RIMASTA.match(nome))}
    # Solo gli avanzi delle registrazioni di MeTeOra, il cui nome senza la
    # coda finisce con l'estensione di un formato: la cartella la sceglie
    # l'utente, e puo' avere altro dentro (3.31.87, rilievo R92).
    estensioni = tuple(formato.estensione for formato in FORMATI.values())
    for nome in nomi:
        percorso = os.path.join(cartella_da_guardare, nome)
        for coda in (".unione", FILE_DELLE_PARTI):
            if not nome.endswith(coda) or not nome[:-len(coda)].lower().endswith(estensioni):
                continue
            if coda == ".unione" or percorso[:-len(coda)] not in basi:
                with contextlib.suppress(OSError):
                    os.remove(percorso)
    return sorted(basi)


def _lettura_della_diretta(uri, al_titolo=None, parte=None):
    """La diretta letta da MeTeOra, per il protocollo del lettore della
    registrazione, con i titoli in onda ad al_titolo, e con parte l'orologio
    dell'ultimo dato arrivato; ValueError, per libmpv, se non si apre."""
    try:
        # Senza riconnessioni: una ricollegata infilerebbe nel file la riserva
        # dei secondi gia' mandati. Dal 15 novembre 2026 la ricollega la
        # finestra, con una parte nuova, e la riserva doppia si toglie.
        lettura = diretta.Lettura(diretta.indirizzo_vero(uri), al_titolo=al_titolo, riconnetti=False)
    except Exception as e:
        # La rete fallisce in molti modi.
        raise ValueError(str(e)) from e
    return lettura if parte is None else _LetturaDellaParte(lettura, parte)


class _LetturaDellaParte:
    """La lettura della diretta di una parte, che annota l'orologio di ogni
    dato arrivato dalla rete (revisione del 15 novembre 2026). Per python-mpv
    ha solo read, close e cancel, come Lettura: niente seek ne' size."""

    def __init__(self, lettura, parte):
        self._lettura, self._parte = lettura, parte

    def read(self, quanti):
        dati = self._lettura.read(quanti)
        if dati:
            self._parte.ultimo_dato = time.monotonic()
        return dati

    def close(self):
        self._lettura.close()

    def cancel(self):
        self._lettura.cancel()


def _durata_del_file(percorso):
    """I secondi di un file scritto, letti da libmpv; zero se non si sa,
    anche se libmpv non parte (revisione del 15 novembre 2026: prima la sua
    creazione stava fuori dal try, e l'errore usciva da chi chiudeva)."""
    lettore = None
    try:
        pronto = threading.Event()
        lettore = mpv.MPV(**{**motore.OPZIONI_DI_BASE, "ao": "null", "pause": True})
        lettore.register_event_callback(lambda evento: pronto.set() if evento.event_id.value in (mpv.MpvEventID.FILE_LOADED, mpv.MpvEventID.END_FILE)
            else None)
        lettore.command("loadfile", percorso)
        pronto.wait(ATTESA_DELLA_CHIUSURA)
        return float(lettore.duration or 0.0)
    except Exception:  # noqa: BLE001 - un file che non si legge non ha durata
        return 0.0
    finally:
        if lettore is not None:
            with contextlib.suppress(Exception):
                lettore.terminate()


def _durata_vera(parte, formato):
    """La durata di una parte da riscrivere, dal suo file: mutagen la sa
    giusta per FLAC e Opus, se il file e' chiuso; per gli altri, e per una
    parte rimasta aperta da un crollo, che mutagen dice di zero secondi,
    valgono i secondi registrati."""
    with contextlib.suppress(Exception):
        durata = 0.0
        if formato == "flac":
            import mutagen.flac

            durata = float(mutagen.flac.FLAC(parte.file).info.length)
        elif formato == "opus":
            import mutagen.oggopus

            durata = float(mutagen.oggopus.OggOpus(parte.file).info.length)
        if durata > 0:
            return durata
    return parte.secondi


def _riscrivi(parti, uscita, formato, kbps, canali, frequenza, bit=BIT_PREDEFINITI, avanza=None, fermata=None):
    """Le parti di una registrazione in un file solo, ognuna senza i secondi
    da togliere in testa, con un libmpv in modo codifica che le legge di
    seguito, come una lista EDL. Torna i tratti, come unione.accoda; avanza riceve
    a che punto e', e con fermata vera ci si ferma, con OSError.
    Un FLAC rimasto aperto prima si chiude, e se non si chiude non si unisce
    (3.31.1): libmpv ne leggerebbe solo l'inizio, l'unione riuscirebbe lo
    stesso, e la parte, cancellata dopo l'unione, sarebbe persa."""
    if formato == "flac":
        for parte in parti:
            try:
                chiuso = unione.chiudi_il_flac(parte.file)
            except ValueError:
                # Non e' un FLAC come lo scrive libmpv: lo legge lui, come prima.
                chiuso = True
            if not chiuso:
                raise OSError(_("le parti della registrazione non si uniscono"))
    durate = [_durata_vera(parte, formato) for parte in parti]
    voci = []
    for parte in parti:
        voce = f"%{len(parte.file.encode('utf-8'))}%{parte.file}"
        if parte.taglio > 0:
            voce += f",start={parte.taglio:.3f}"
        voci.append(voce)
    tratti, inizio = [], 0.0
    for durata, parte in zip(durate, parti, strict=True):
        tenuti = max(0.0, durata - parte.taglio)
        tratti.append((inizio, parte.taglio, tenuti))
        inizio += tenuti
    totale = max(inizio, 0.001)
    finita = threading.Event()
    motivi = []
    opzioni = {**motore.OPZIONI_DI_BASE, "o": uscita, **_codifica(formato, kbps, bit_per(formato, bit), svuota=False),
        "audio_channels": "mono" if canali == 1 else "stereo", "audio_samplerate": frequenza}
    try:
        lettore = mpv.MPV(**opzioni)
    except Exception as e:
        # libmpv che non parte e' un'unione che non riesce: le parti restano file.
        raise OSError(str(e)) from e

    def evento(e):
        if e.event_id.value == mpv.MpvEventID.END_FILE:
            motivi.append(e.data.reason)
            finita.set()

    fermato = False
    try:
        lettore.register_event_callback(evento)
        if avanza is not None:
            lettore.observe_property("time-pos", lambda _nome, valore: avanza(min(1.0, max(0.0, float(valore) / totale))) if valore is not None else None)
        lettore.command("loadfile", "edl://" + ";".join(voci))
        # Si aspetta finche' il file cresce: un'unione lunga non si tronca.
        peso, fermo_da, guardato = -1, time.monotonic(), 0.0
        while not finita.wait(SGUARDO_DELL_UNIONE):
            if fermata is not None and fermata():
                fermato = True
                break
            if time.monotonic() - guardato < PASSO_DELL_UNIONE:
                continue
            guardato = time.monotonic()
            with contextlib.suppress(OSError):
                adesso = os.path.getsize(uscita)
                if adesso != peso:
                    peso, fermo_da = adesso, time.monotonic()
            if time.monotonic() - fermo_da > ATTESA_DELL_UNIONE_FERMA:
                break
    finally:
        lettore.terminate()
    if fermato or not finita.is_set() or motivi[:1] != [mpv.MpvEventEndFile.EOF] or not os.path.exists(uscita):
        with contextlib.suppress(OSError):
            os.remove(uscita)
        raise OSError(_("le parti della registrazione non si uniscono"))
    return tratti
