# MeTeOra, le impostazioni: i valori che il programma ricorda fra un avvio e l'altro.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 30/09/2026: nasce con la tappa 1. Nella 1.34.0 le righe della console. Nella 1.51.0 caratteri, colori e scheda audio, e i limiti controllati alla lettura del file. Nella 1.51.2 un file con un JSON che non e' un dizionario non ferma l'avvio. Nella 1.55.0 velocita', tono, bande dell'equalizzatore e dissolvenza (tappa 4, issue 15). Nella 1.59.0 la riproduzione casuale (issue 17). Nella 1.61.0 il modello della riproduzione casuale. Nella 1.63.0 video, sottotitoli letti e sintesi (tappa 7). Nella 1.64.0 i percorsi di rete scritti a mano. Nella 1.65.0 il banco dei suoni MIDI. Nella 1.66.36 un file illeggibile non si sovrascrive: si salva accanto, con .nuovo. Nella 1.82.0 destinazione, karaoke e anticipo del karaoke. Nella 1.83.0 celle della barra braille e tempo minimo di lettura. Nella 1.84.0 la versione dell'ultimo avvio. Nella 1.102.2 il volume di partenza e' 100, il livello originale dei file (issue 22). Nella 1.111.0 lo stato della selezione per lo screen reader, acceso di partenza (issue 21). Nella 3.0.0 i testi passano da lingua.py, per le traduzioni. Nella 3.2.0 il segnalibro sugli Indirizzi e il giorno del controllo di yt-dlp. Nella 3.4.0 il segnalibro sui Preferiti in rete. Nella 3.5.0 il formato e la qualita' delle registrazioni. Nella 3.6.0 la scheda degli effetti. Nella 3.7.0 la console letta. Nella 3.13.0 la cartella delle registrazioni. Nella 3.15.0 bit, frequenza e canali delle registrazioni. Nella 3.20.0 la dimensione e il colore della vista del karaoke. Nella 3.31.4 il segnalibro di una radio porta i suoi dati, e quello di un indirizzo diretto il suo segno. Nella 3.31.9 la ripresa salvata ha il suo controllo. Nella 3.31.13 radici_da_pulire.

"""Le impostazioni, in un file JSON accanto al programma.

Dalla 1.51.0 si cambiano dalla finestra delle impostazioni, la voce
Impostazioni della plancia, che le applica e le salva subito; alcune anche
con i tasti (il volume, il suo passo, i salti di Q ed E, l'inseguimento,
dalla 1.55.0 velocita', tono, bande dell'equalizzatore e dissolvenza, e
dalla 1.59.0 la riproduzione casuale).
Il testo scritto nei campi lo legge valori.py, che tiene anche i limiti.
Un valore mancante o sbagliato nel file prende il predefinito: sbagliato vuol
dire di un altro tipo, o fuori dai limiti che controlla CONTROLLI. Le chiavi
che il programma non conosce si perdono al primo salvataggio.
"""

import copy
import json
import math
import os

from GBsintesi import DESTINAZIONI
from GBsintesi import USCITE as USCITE_DELLA_SINTESI

from karaoke import MODI as MODI_DEL_KARAOKE
from lingua import _
from valori import (
    ALTEZZA_DEL_KARAOKE,
    ALTEZZA_DEL_KARAOKE_MASSIMA,
    ALTEZZA_DEL_KARAOKE_MINIMA,
    ANTICIPO_MASSIMO_DEL_KARAOKE,
    AREE,
    BIT_DI_REGISTRAZIONE,
    CANALI_DI_REGISTRAZIONE,
    CARATTERI_MASSIMI,
    CARATTERI_MINIMI,
    CELLE_MASSIME,
    COMPONENTI,
    DISSOLVENZA_MASSIMA,
    DISSOLVENZA_MINIMA,
    FORMATI_DI_REGISTRAZIONE,
    FREQUENZE_DELLE_BANDE,
    FREQUENZE_DI_REGISTRAZIONE,
    GUADAGNO_MASSIMO,
    LETTURA_MASSIMA,
    LETTURA_MINIMA,
    LETTURE_DELLA_CONSOLE,
    MODELLI_CASUALI,
    PASSO_VOLUME_MASSIMO,
    PASSO_VOLUME_MINIMO,
    PERCENTUALE_MASSIMA,
    QUALITA_DI_REGISTRAZIONE,
    RIGHE_MINIME,
    RIPETIZIONI,
    RIPRESA_MASSIMA,
    SECONDI_MINIMI,
    TONO_MASSIMO,
    VELOCITA_MASSIMA,
    VELOCITA_MINIMA,
    VOLUME_MASSIMO,
    VOLUMI_UNIFORMI,
)

PREDEFINITE = {
    "volume": 100,
    # Il volume a cui Ctrl e Maiuscolo con M riportano, dopo il massimo o lo
    # zero; -1 se non ce n'e' uno (issue 38).
    "volume_di_prima": -1,
    "passo_volume": 5,
    "passo_indietro": 10.0,
    "passo_avanti": 10.0,
    "volume_effetti": 0.5,
    # Maiuscolo con F8 la aggancia, Ctrl con F8 la sgancia: la selezione della
    # plancia segue il brano che suona.
    "insegui": False,
    # I file piu' lunghi di tanti minuti riprendono dal punto lasciato
    # (1.92.0): 0 mai.
    "ripresa_oltre": 10,
    # La barra dei comandi per il mouse, per chi vede (1.87.0): accesa di
    # partenza, perche' a chi usa la tastiera non da' niente.
    "barra_dei_comandi": True,
    # Lo stato della selezione per lo screen reader (issue 21): nella plancia
    # NVDA dice non selezionato sulle voci fuori dalla selezione multipla.
    # Acceso di partenza (Gabriele, 20 ottobre 2026); spento, la plancia
    # risponde a NVDA come un albero di Windows.
    "stato_della_selezione": True,
    # Maiuscolo con N: quando un brano finisce da solo, il seguente si sceglie
    # a caso (issue 17).
    "casuale": False,
    # Il modello della riproduzione casuale, una chiave di
    # valori.MODELLI_CASUALI: di partenza una volta per brano, poi si
    # ricomincia (1.61.0).
    "modello_casuale": "a_giro",
    # La ripetizione, una chiave di valori.RIPETIZIONI: a giro con Maiuscolo
    # con V, spenta di partenza (1.94.0).
    "ripetizione": "spenta",
    # Il volume uniforme con ReplayGain, una chiave di valori.VOLUMI_UNIFORMI:
    # spento di partenza (1.96.0).
    "replaygain": "spento",
    # Il video (tappa 7): Maiuscolo con F1 lo accende e Ctrl con F1 lo spegne;
    # D i sottotitoli letti; la sintesi a cui vanno, una chiave di
    # sintesi.USCITE o l'automatica.
    "video": False,
    "sottotitoli": False,
    "sintesi": "automatica",
    # Dove vanno sottotitoli e karaoke, una chiave di GBsintesi.DESTINAZIONI; il
    # testo del karaoke per riga o per strofa; e quanti millesimi prima del
    # canto arriva (1.82.0).
    "destinazione": "entrambi",
    # La console letta da sola, con F10 (issue 44, 3.7.0): spenta di partenza.
    "console_letta": "spenta",
    "karaoke": "riga",
    "anticipo_karaoke": 0,
    # La vista del karaoke a tutto schermo (3.20.0): l'altezza della riga da
    # cantare, in percentuale dello schermo, e il suo colore come [r, g, b] in
    # percentuali, o la lista vuota per quello automatico.
    "altezza_karaoke": ALTEZZA_DEL_KARAOKE,
    "colore_karaoke": [],
    # La barra braille a blocchi (1.83.0): quante celle ha, 0 per il testo
    # intero, e quanti millesimi resta almeno ogni blocco.
    "celle_braille": 0,
    "lettura_minima": 2000,
    # La versione dell'ultimo avvio: se cambia, MeTeOra si e' aggiornato, e la
    # console lo dice (1.84.0).
    "versione": "",
    # I sottotitoli impressi nel video (1.80.0): al_volo, letti mentre il
    # video suona, o passata, letti prima con una passata che salva un file.
    "impressi": "al_volo",
    # Se Maiuscolo con F2 ha scelto i sottotitoli impressi: si ricorda, come
    # i sottotitoli accesi, anche alla riapertura (revisione della 1.80.0).
    "impressi_scelti": False,
    # I percorsi di rete scritti a mano in Questa rete, come \\server\cartella.
    "percorsi_di_rete": [],
    # Le radici, come E: o \\server\condivisione, di cui la prossima pulizia
    # all'avvio toglie le voci mancanti anche se sono tante: le chiede Togli
    # le voci mancanti, e la pulizia che le ha controllate le toglie da qui
    # (3.31.13, rilievo R13 della revisione 1).
    "radici_da_pulire": [],
    # Il formato e i kbps delle registrazioni (issue 42, 3.5.0): MP3 a 128
    # kbps di partenza, come ha chiesto Gabriele.
    "formato_registrazioni": "mp3",
    "qualita_registrazioni": 128,
    # I parametri delle registrazioni (Gabriele, 3.15.0): i bit di FLAC e
    # WAV, la loro frequenza, 0 quella della sorgente, e i canali di tutti.
    "bit_registrazioni": 16,
    "frequenza_registrazioni": 0,
    "canali_registrazioni": "sorgente",
    # La cartella delle registrazioni scelta (Gabriele, 3.13.0); vuota, quella
    # di sempre, Registrazioni accanto ai dati.
    "cartella_registrazioni": "",
    # Il banco di suoni dei MIDI, il percorso di un file sf2 o sf3; vuoto,
    # al primo MIDI MeTeOra lo cerca (tappa 8).
    "banco_midi": "",
    # Cosa suonava all'uscita, per riprendere da li' in pausa.
    "ripresa": {},
    # Quante righe tiene la console.
    "righe_della_console": 2000,
    # La dimensione dei caratteri in punti, area per area (p plancia, c
    # console, t cruscotto); un'area assente ha il carattere di Windows.
    "caratteri": {},
    # I colori dei caratteri e dello sfondo, area per area, come [r, g, b] in
    # percentuali intere da 0 a 100; un'area assente ha i colori di Windows.
    "colori_testo": {},
    "colori_sfondo": {},
    # La scheda audio di musica ed effetti: {"dispositivo": nome, "interfaccia":
    # nome intero di PortAudio, per esempio "Windows WASAPI"}. Si salvano i
    # nomi e non l'indice, che cambia fra un avvio e l'altro; il dizionario
    # vuoto e' la scelta automatica. Dalla 1.119.0 anche uno speaker Cast:
    # {"cast": uuid, "nome": nome, "pc": la scheda del PC, come sopra}, che
    # vale per gli effetti e per quando lo speaker manca.
    "scheda_audio": {},
    # La scheda degli effetti (issue 43, 3.6.0): vuota, la stessa della musica.
    "scheda_effetti": {},
    # Il segnalibro, su H (issue 37, 2.2.0): il dizionario vuoto se non c'e';
    # altrimenti il file, il punto e la durata in secondi, il sottobrano, e la
    # lista da cui suonava: preferiti, playlist con il suo nome, cartella con
    # le sottocartelle, con la cartella in nome, o disco, cioe' la cartella
    # del file; indice e' il posto del brano nella playlist, -1 fuori. Dalla
    # 3.2.0 anche gli indirizzi in rete: la lista indirizzi, o in_rete con la
    # pagina della playlist del sito in nome e il suo titolo in
    # titolo_della_lista; titolo e' quello del brano, che il sito dice. Dalla
    # 3.4.0 anche la lista preferiti_in_rete, la categoria degli indirizzi e
    # delle radio nei Preferiti. Dalla 3.31.4 una radio porta in radio i suoi
    # dati di radio-browser, con il punto a zero e senza durata, perche' e'
    # una diretta, e un indirizzo che si apre senza yt-dlp porta diretto.
    "segnalibro": {},
    # Il giorno dell'ultimo controllo degli aggiornamenti di yt-dlp, come
    # 2026-11-05: si fa al primo indirizzo di ogni giorno (Gabriele, 3.2.0).
    "ytdlp_controllato": "",
    # La velocita' di riproduzione, 1 la normale, e il tono in semitoni
    # interi, 0 il normale: valgono per tutti i brani (tappa 4).
    "velocita": 1.0,
    "tono": 0,
    # I guadagni dell'equalizzatore in dB interi, uno per banda, nell'ordine
    # di valori.FREQUENZE_DELLE_BANDE.
    "bande": [0] * len(FREQUENZE_DELLE_BANDE),
    # La dissolvenza incrociata fra un brano e l'altro: spenta, la durata in
    # secondi resta per quando si riaccende.
    "dissolvenza": {"accesa": False, "secondi": 4.0},
}


def _intero_fra(minimo, massimo=None):
    """Il controllo di un intero, non booleano, da minimo a massimo; massimo
    None vuol dire senza limite in alto."""
    return lambda valore: isinstance(valore, int) and not isinstance(valore, bool) and minimo <= valore and (massimo is None or valore <= massimo)


def _numero_fra(minimo, massimo=None):
    """Il controllo di un numero finito, intero o con i decimali, da minimo a
    massimo; massimo None vuol dire senza limite in alto."""
    return lambda valore: (isinstance(valore, int | float) and not isinstance(valore, bool) and math.isfinite(valore)
        and minimo <= valore and (massimo is None or valore <= massimo))


def _caratteri_validi(valore):
    """Un dizionario dalle lettere delle aree ai punti, da 6 a 72."""
    punti_validi = _intero_fra(CARATTERI_MINIMI, CARATTERI_MASSIMI)
    return isinstance(valore, dict) and all(area in AREE and punti_validi(punti) for area, punti in valore.items())


def _colori_validi(valore):
    """Un dizionario dalle lettere delle aree a liste di tre percentuali intere."""
    percentuale_valida = _intero_fra(0, PERCENTUALE_MASSIMA)
    return isinstance(valore, dict) and all(
        area in AREE and isinstance(rgb, list) and len(rgb) == len(COMPONENTI) and all(map(percentuale_valida, rgb))
        for area, rgb in valore.items())


def _scheda_valida(valore):
    """Il dizionario vuoto, oppure i due nomi, non vuoti, del dispositivo e
    dell'interfaccia; o uno speaker Cast, con il suo uuid, il nome e la
    scheda del PC, valida a sua volta e non uno speaker (1.119.0)."""
    if not isinstance(valore, dict):
        return False
    if set(valore) == {"cast", "nome", "pc"}:
        return (all(isinstance(valore[k], str) and valore[k] for k in ("cast", "nome")) and isinstance(valore["pc"], dict)
                and "cast" not in valore["pc"] and _scheda_valida(valore["pc"]))
    return not valore or (set(valore) == {"dispositivo", "interfaccia"} and all(isinstance(nome, str) and nome for nome in valore.values()))


def _segnalibro_valido(valore):
    """Il dizionario vuoto, oppure il segnalibro con tutte e sole le sue
    chiavi, ciascuna del suo tipo (issue 37)."""
    if not isinstance(valore, dict):
        return False
    if not valore:
        return True
    chiavi = {"percorso", "posizione", "durata", "sottobrano", "lista", "nome", "indice"}
    # I titoli di un indirizzo in rete, che possono mancare (3.2.0).
    testi = {"titolo", "titolo_della_lista"}
    # Dalla 3.31.4 la radio, con i dati di radio-browser come li tiene il suo
    # brano, e il segno di un indirizzo che si apre senza yt-dlp.
    facoltative = testi | {"radio", "diretto"}
    numero = _numero_fra(0)
    radio = valore.get("radio")
    if "radio" in valore and not (isinstance(radio, dict) and radio
            and all(isinstance(k, str) and isinstance(v, (str, int)) and not isinstance(v, bool) for k, v in radio.items())):
        return False
    if valore.get("diretto", True) is not True:
        return False
    return (chiavi <= set(valore) <= chiavi | facoltative and isinstance(valore["percorso"], str) and bool(valore["percorso"]) and numero(valore["posizione"])
        and (valore["durata"] is None or numero(valore["durata"])) and (valore["sottobrano"] is None or _intero_fra(1)(valore["sottobrano"]))
        and valore["lista"] in ("preferiti", "playlist", "cartella", "disco", "indirizzi", "in_rete", "preferiti_in_rete") and isinstance(valore["nome"], str)
        and (valore["lista"] not in ("playlist", "cartella", "in_rete") or bool(valore["nome"])) and _intero_fra(-1)(valore["indice"])
        and all(isinstance(valore[chiave], str) for chiave in testi & set(valore)))


# Il punto di una ripresa, in secondi: oltre, non e' un punto di un brano.
# Il confronto, a differenza di math.isfinite, regge anche un intero enorme.
PUNTO_MASSIMO_DELLA_RIPRESA = 1e9


def _ripresa_valida(valore):
    """Il dizionario vuoto, oppure cio' che suonava alla chiusura, con ogni
    chiave che c'e' del suo tipo (3.31.9, rilievo R9 della revisione 1).
    Fino alla 3.31.8 bastava che fosse un dizionario: un percorso che non
    era un testo, o un punto che non era un numero, facevano cadere MeTeOra
    a ogni avvio, prima ancora di entrare nel suo ciclo. Le chiavi possono
    mancare, come nei file delle versioni di prima, e quelle che MeTeOra
    non conosce si lasciano passare; il punto e' un numero sotto
    PUNTO_MASSIMO_DELLA_RIPRESA, e cosi' ne' infinito ne' NaN, che la ripresa
    porta a zero se e' negativo."""
    if not isinstance(valore, dict):
        return False
    intero = _intero_fra(0)
    testi = ("percorso", "tipo", "cartella")
    interi = ("numero", "sottobrano", "indice")
    posizione = valore.get("posizione", 0)
    return (all(isinstance(valore[chiave], str) for chiave in testi if chiave in valore)
        and all(valore[chiave] is None or intero(valore[chiave]) for chiave in interi if chiave in valore)
        and (valore.get("indirizzo") is None or isinstance(valore["indirizzo"], str))
        and isinstance(posizione, int | float) and not isinstance(posizione, bool) and abs(posizione) < PUNTO_MASSIMO_DELLA_RIPRESA)


def _bande_valide(valore):
    """Una lista di sette guadagni interi in dB, da -12 a +12, uno per banda."""
    guadagno_valido = _intero_fra(-GUADAGNO_MASSIMO, GUADAGNO_MASSIMO)
    return isinstance(valore, list) and len(valore) == len(FREQUENZE_DELLE_BANDE) and all(map(guadagno_valido, valore))


def _dissolvenza_valida(valore):
    """Il dizionario con accesa, vero o falso, e i secondi, da 0,5 a 15,
    senza altre chiavi."""
    return (isinstance(valore, dict) and set(valore) == {"accesa", "secondi"} and isinstance(valore["accesa"], bool)
        and _numero_fra(DISSOLVENZA_MINIMA, DISSOLVENZA_MASSIMA)(valore["secondi"]))


# Per ogni chiave, la funzione che dice se un valore letto dal file, gia' del
# tipo giusto, e' accettabile; un valore che non passa prende il predefinito.
# I limiti sono quelli di valori.py, gli stessi dei campi della finestra.
CONTROLLI = {
    "volume": _intero_fra(0, VOLUME_MASSIMO),
    "volume_di_prima": _intero_fra(-1, VOLUME_MASSIMO),
    "passo_volume": _intero_fra(PASSO_VOLUME_MINIMO, PASSO_VOLUME_MASSIMO),
    "passo_indietro": _numero_fra(SECONDI_MINIMI),
    "passo_avanti": _numero_fra(SECONDI_MINIMI),
    "volume_effetti": _numero_fra(0, 1),
    "righe_della_console": _intero_fra(RIGHE_MINIME),
    "caratteri": _caratteri_validi,
    "colori_testo": _colori_validi,
    "colori_sfondo": _colori_validi,
    "scheda_audio": _scheda_valida,
    "scheda_effetti": _scheda_valida,
    "segnalibro": _segnalibro_valido,
    "ripresa": _ripresa_valida,
    "velocita": _numero_fra(VELOCITA_MINIMA, VELOCITA_MASSIMA),
    "tono": _intero_fra(-TONO_MASSIMO, TONO_MASSIMO),
    "bande": _bande_valide,
    "dissolvenza": _dissolvenza_valida,
    "modello_casuale": lambda valore: valore in MODELLI_CASUALI,
    "ripetizione": lambda valore: valore in RIPETIZIONI,
    "replaygain": lambda valore: valore in VOLUMI_UNIFORMI,
    "impressi": lambda valore: valore in ("al_volo", "passata"),
    "sintesi": lambda valore: valore == "automatica" or valore in USCITE_DELLA_SINTESI,
    "destinazione": lambda valore: valore in DESTINAZIONI,
    "console_letta": lambda valore: valore in LETTURE_DELLA_CONSOLE,
    "karaoke": lambda valore: valore in MODI_DEL_KARAOKE,
    "anticipo_karaoke": _intero_fra(0, ANTICIPO_MASSIMO_DEL_KARAOKE),
    "altezza_karaoke": _intero_fra(ALTEZZA_DEL_KARAOKE_MINIMA, ALTEZZA_DEL_KARAOKE_MASSIMA),
    "colore_karaoke": lambda valore: isinstance(valore, list) and (not valore or (len(valore) == len(COMPONENTI)
        and all(_intero_fra(0, PERCENTUALE_MASSIMA)(p) for p in valore))),
    "celle_braille": _intero_fra(0, CELLE_MASSIME),
    "ripresa_oltre": _intero_fra(0, RIPRESA_MASSIMA),
    "lettura_minima": _intero_fra(LETTURA_MINIMA, LETTURA_MASSIMA),
    "versione": lambda valore: all(parte.isdigit() and parte.isascii() for parte in valore.split(".")) if valore else True,
    "percorsi_di_rete": lambda valore: all(isinstance(p, str) and p.startswith("\\\\") and len(p) > 2 for p in valore),
    "radici_da_pulire": lambda valore: all(isinstance(r, str) and r for r in valore),
    "formato_registrazioni": lambda valore: valore in FORMATI_DI_REGISTRAZIONE,
    "qualita_registrazioni": lambda valore: valore in QUALITA_DI_REGISTRAZIONE,
    "bit_registrazioni": lambda valore: valore in BIT_DI_REGISTRAZIONE,
    "frequenza_registrazioni": lambda valore: valore in FREQUENZE_DI_REGISTRAZIONE,
    "canali_registrazioni": lambda valore: valore in CANALI_DI_REGISTRAZIONE,
    "cartella_registrazioni": lambda valore: isinstance(valore, str),
    "ytdlp_controllato": lambda valore: not valore or (len(valore) == 10 and valore[4] == valore[7] == "-" and valore.replace("-", "").isdigit()),
}


class Impostazioni(dict):
    def __init__(self, percorso):
        # Una copia profonda: i dizionari dei predefiniti non devono cambiare
        # quando la finestra cambia quelli di un'istanza.
        super().__init__(copy.deepcopy(PREDEFINITE))
        self.percorso = percorso
        # Perche' il file non si e' letto, se non si e' letto, e se le
        # impostazioni vengono dal .nuovo salvato la volta prima.
        self.errore = None
        self.da_nuovo = False

    def carica(self):
        """Legge il file. Un file che non si legge non si sovrascrive, come
        quelli delle playlist e dei marker: errore dice perche', le
        impostazioni restano predefinite e si salvano accanto, con .nuovo; alla
        volta dopo, se il file e' ancora illeggibile, si riparte da quello
        (tappa 9, 1.66.36)."""
        if not os.path.isfile(self.percorso):
            return
        try:
            dati = self._leggi(self.percorso)
        except (OSError, ValueError, RecursionError) as e:
            self.errore = str(e) or type(e).__name__
            self.percorso += ".nuovo"
            try:
                dati = self._leggi(self.percorso) if os.path.isfile(self.percorso) else {}
                self.da_nuovo = bool(dati)
            except (OSError, ValueError, RecursionError):
                dati = {}
        self._applica(dati)

    @staticmethod
    def _leggi(percorso):
        with open(percorso, encoding="utf-8") as f:
            dati = json.load(f)
        # Un file che non contiene un dizionario, per esempio una lista, vale
        # come un file illeggibile.
        if not isinstance(dati, dict):
            # Traduttori: il motivo per cui il file delle impostazioni non si legge.
            raise ValueError(_("il file non contiene le impostazioni"))
        return dati

    def _applica(self, dati):
        for chiave, predefinito in PREDEFINITE.items():
            if chiave not in dati:
                continue
            valore = dati[chiave]
            if isinstance(valore, bool) != isinstance(predefinito, bool):
                continue
            if isinstance(predefinito, float) and isinstance(valore, int | float):
                try:
                    valore = float(valore)
                except OverflowError:
                    # Un intero di centinaia di cifre non diventa float.
                    continue
            if not isinstance(valore, type(predefinito)):
                continue
            if chiave in CONTROLLI and not CONTROLLI[chiave](valore):
                continue
            self[chiave] = valore

    def salva(self):
        provvisorio = self.percorso + ".tmp"
        with open(provvisorio, "w", encoding="utf-8") as f:
            json.dump(dict(self), f, ensure_ascii=False, indent=1)
        os.replace(provvisorio, self.percorso)
