# MeTeOra, l'unione delle registrazioni: le parti in un file solo, senza ricodificare.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 09/12/2026: nasce con la 3.31.88, rilievo R93 della revisione 1, dalla parte di registrazioni.py che dalla 3.26.4 scriveva a mano i contenitori.

"""L'unione delle parti di una registrazione senza ricodificare (Gabriele,
15 novembre 2026): MP3 a fotogrammi, con l'intestazione Xing rifatta, AAC
in ADTS, WAV e RF64 a campioni, Opus a pacchetti in un Ogg solo; il FLAC si
riscrive con libmpv in registrazioni.py, e qui si chiude soltanto quello
rimasto aperto da un crollo. Anche la misura dei secondi d'audio di una
parte, dai suoi fotogrammi, campioni o pacchetti.
"""

import contextlib
import mmap
import os
import struct
import zlib

import diretta
from lingua import _

# I blocchi della copia dell'unione.
BLOCCO_DELLA_COPIA = 1 << 20
# La frequenza di un MP3 di cui non si legge nessun fotogramma: quella
# predefinita delle registrazioni.
FREQUENZA_DI_RIPIEGO = 44100


class DaRiscrivere(Exception):
    """Le parti non si accodano senza ricodificare: si riscrivono con libmpv."""


class _Scrittore:
    """Il file dell'unione, scritto a blocchi: dice a che punto e', sul peso
    delle parti, e si ferma con OSError se l'unione va interrotta."""

    def __init__(self, f, totale, avanza, fermata):
        self._f, self._totale, self._avanza, self._fermata = f, max(1, totale), avanza, fermata
        self._scritti = 0

    def scrivi(self, dati, inizio=0, fine=None):
        fine = len(dati) if fine is None else fine
        while inizio < fine:
            if self._fermata():
                raise OSError(_("il salvataggio della registrazione si è fermato"))
            pezzo = min(fine, inizio + BLOCCO_DELLA_COPIA)
            self._f.write(dati[inizio:pezzo])
            self._scritti += pezzo - inizio
            inizio = pezzo
            self._avanza(min(1.0, self._scritti / self._totale))


@contextlib.contextmanager
def _mappa(percorso):
    """Il file in memoria, in sola lettura, senza leggerlo tutto: le parti
    di ore pesano centinaia di MB."""
    with open(percorso, "rb") as f:
        if not os.fstat(f.fileno()).st_size:
            yield b""
            return
        with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as dati:
            yield dati


def accoda(parti, uscita, formato, avanza, fermata):
    """Le parti in un file solo senza ricodificare: MP3 e AAC a fotogrammi,
    anche con la riserva da togliere, il WAV a campioni, l'Opus a pacchetti
    in un Ogg solo, cosi' un salvataggio di ore dura secondi. Torna i tratti
    delle parti: (secondi del file finale in cui comincia la parte, secondi
    tolti in testa, secondi tenuti). DaRiscrivere per il FLAC, o se una parte
    non e' come la scrive libmpv."""
    accoda = {"mp3": _accoda_mp3, "aac": _accoda_aac, "wav": _accoda_wav, "opus": _accoda_opus}.get(formato)
    if accoda is None:
        raise DaRiscrivere(formato)
    totale = sum(os.path.getsize(parte.file) for parte in parti)
    try:
        with open(uscita, "wb") as f, contextlib.ExitStack() as pila:
            mappe = [pila.enter_context(_mappa(parte.file)) for parte in parti]
            return accoda(parti, mappe, _Scrittore(f, totale, avanza, fermata))
    except (ValueError, IndexError, KeyError, ArithmeticError, struct.error) as e:
        with contextlib.suppress(OSError):
            os.remove(uscita)
        raise DaRiscrivere(str(e)) from e


# I fotogrammi di MP3 e AAC, con le intestazioni di diretta._testa.
_FREQUENZE_ADTS = (96000, 88200, 64000, 48000, 44100, 32000, 24000, 22050, 16000, 12000, 11025, 8000, 7350)


def _lunghezza_id3(dati):
    """I byte del tag ID3v2 in testa, che il contenitore MP3 di libmpv scrive; 0 se non c'e'."""
    if len(dati) < 10 or dati[:3] != b"ID3":
        return 0
    lunghezza = 10 + ((dati[6] & 0x7F) << 21 | (dati[7] & 0x7F) << 14 | (dati[8] & 0x7F) << 7 | (dati[9] & 0x7F))
    return lunghezza + (10 if dati[5] & 0x10 else 0)


def _xing(dati, i):
    """Dove sta Xing o Info nel fotogramma MP3 che comincia a i, l'intestazione
    che libmpv scrive in testa, con i conti di tutta la parte; None se il
    fotogramma e' audio."""
    versione, mono = (dati[i + 1] >> 3) & 3, (dati[i + 3] >> 6) == 3
    lato = (17 if mono else 32) if versione == 3 else (9 if mono else 17)
    j = i + 4 + lato
    return j if bytes(dati[j:j + 4]) in (b"Xing", b"Info") else None


def _scorri(dati, i, taglio=0.0):
    """I fotogrammi MP3 o AAC ADTS di dati da i, fino al primo che non lo e'
    o non e' intero. Con il taglio si saltano quelli dei primi taglio
    secondi. Nell'MP3 il primo fotogramma tenuto prende parte dei suoi bit da
    quelli prima, il serbatoio di bit, che nel file unito sono la coda della
    parte di prima: alla giunzione si sbagliano un paio di granuli, circa 26
    millisecondi. Il fotogramma in piu' saltato fino alla revisione del 15
    novembre 2026 non serviva: anche il seguente prende dal serbatoio, e
    decodificato sbagliava tre granuli, con un picco sopra l'ampiezza. Torna
    (primo byte tenuto, fine, fotogrammi tenuti, campioni tolti, campioni
    tenuti, frequenza)."""
    n = len(dati)
    misure = {}
    primo, fotogrammi, tolti, tenuti, frequenza, da_togliere = None, 0, 0, 0, None, 0
    while i + 7 <= n and dati[i] == 0xFF:
        if dati[i + 1] & 0xF6 == 0xF0:
            # AAC ADTS: la lunghezza e i blocchi sono in ogni intestazione.
            lunghezza = ((dati[i + 3] & 3) << 11) | (dati[i + 4] << 3) | (dati[i + 5] >> 5)
            indice = (dati[i + 2] >> 2) & 0x0F
            if lunghezza < 7 or indice >= len(_FREQUENZE_ADTS):
                break
            campioni, hz = 1024 * ((dati[i + 6] & 3) + 1), _FREQUENZE_ADTS[indice]
        else:
            chiave = (dati[i + 1] << 8) | dati[i + 2]
            misura = misure.get(chiave)
            if misura is None:
                testa = diretta._testa(dati, i)
                if testa is None or testa is diretta._POCO or testa[1][0] != "mp3":
                    break
                _genere, versione, strato, indice = testa[1]
                misura = misure[chiave] = (testa[0], 384 if strato == 3 else (576 if strato == 1 and versione != 3 else 1152),
                    diretta._FREQUENZE_MP3[versione][indice])
            lunghezza, campioni, hz = misura
        if i + lunghezza > n:
            break
        if frequenza is None:
            frequenza = hz
            da_togliere = round(taglio * hz) if taglio > 0 else 0
        if primo is None:
            if tolti < da_togliere:
                tolti += campioni
                i += lunghezza
                continue
            primo = i
        fotogrammi += 1
        tenuti += campioni
        i += lunghezza
    return (i if primo is None else primo), i, fotogrammi, tolti, tenuti, frequenza or FREQUENZA_DI_RIPIEGO


def _crc16(dati):
    """La CRC-16 del tag LAME, quella di FFmpeg: polinomio 0x8005 rovesciato, da zero."""
    crc = 0
    for b in dati:
        crc ^= b
        for _bit in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc


def _xing_aggiornato(fotogramma, j, fotogrammi, byte, riempimento):
    """Il fotogramma Info o Xing della prima parte con i conti del file
    intero: i fotogrammi, i byte, l'indice lineare di un file a bitrate
    costante, e nel tag LAME il riempimento in coda dell'ultima parte, la
    lunghezza e la CRC. Senza, mutagen e lo schedario leggevano la durata
    della sola prima parte (misura del 15 novembre 2026)."""
    f = bytearray(fotogramma)
    bandiere = struct.unpack(">I", f[j + 4:j + 8])[0]
    k = j + 8
    if bandiere & 1:
        f[k:k + 4] = struct.pack(">I", fotogrammi)
        k += 4
    if bandiere & 2:
        f[k:k + 4] = struct.pack(">I", byte)
        k += 4
    if bandiere & 4:
        f[k:k + 100] = bytes(256 * n // 100 for n in range(100))
        k += 100
    if bandiere & 8:
        k += 4
    if bytes(f[k:k + 4]) in (b"LAME", b"Lavf", b"Lavc") and len(f) >= k + 36:
        if riempimento is not None:
            ritardo = int.from_bytes(f[k + 21:k + 24], "big") >> 12
            f[k + 21:k + 24] = ((ritardo << 12) | (riempimento & 0xFFF)).to_bytes(3, "big")
        f[k + 28:k + 32] = struct.pack(">I", byte)
        f[k + 34:k + 36] = b"\0\0"
        f[k + 34:k + 36] = struct.pack(">H", _crc16(bytes(f[:190])))
    return bytes(f)


def _riempimento_xing(dati, j):
    """Il riempimento in coda scritto nel tag LAME del fotogramma Info, o None."""
    bandiere = struct.unpack(">I", bytes(dati[j + 4:j + 8]))[0]
    k = j + 8 + (4 if bandiere & 1 else 0) + (4 if bandiere & 2 else 0) + (100 if bandiere & 4 else 0) + (4 if bandiere & 8 else 0)
    if bytes(dati[k:k + 4]) in (b"LAME", b"Lavf", b"Lavc"):
        return int.from_bytes(dati[k + 21:k + 24], "big") & 0xFFF
    return None


def _accoda_mp3(parti, mappe, scrittore):
    """Gli MP3: il tag ID3 e il fotogramma Info della prima parte, rifatto con
    i conti di tutto il file, poi i fotogrammi audio di ogni parte, senza i
    suoi Info e senza la riserva."""
    misure, testa, info, riempimento = [], b"", None, None
    for numero, (parte, dati) in enumerate(zip(parti, mappe, strict=True)):
        i = _lunghezza_id3(dati)
        if i + 7 > len(dati) or dati[i] != 0xFF:
            raise ValueError("una parte non comincia con un fotogramma MP3")
        primo = diretta._testa(dati, i)
        if primo is None or primo is diretta._POCO or primo[1][0] != "mp3":
            raise ValueError("una parte non comincia con un fotogramma MP3")
        j = _xing(dati, i)
        if j is not None:
            if numero == 0:
                testa, info = bytes(dati[:i]), (bytes(dati[i:i + primo[0]]), j - i)
            riempimento = _riempimento_xing(dati, j)
            i += primo[0]
        elif numero == 0:
            testa = bytes(dati[:i])
        misure.append(_scorri(dati, i, parte.taglio))
    fotogrammi = sum(misura[2] for misura in misure)
    audio = sum(misura[1] - misura[0] for misura in misure)
    scrittore.scrivi(testa)
    if info is not None:
        scrittore.scrivi(_xing_aggiornato(info[0], info[1], fotogrammi, len(info[0]) + audio, riempimento))
    return _scrivi_i_fotogrammi(mappe, misure, scrittore)


def _scrivi_i_fotogrammi(mappe, misure, scrittore):
    tratti, inizio = [], 0.0
    for dati, (primo, fine, _fotogrammi, tolti, tenuti, hz) in zip(mappe, misure, strict=True):
        scrittore.scrivi(dati, primo, fine)
        tratti.append((inizio, tolti / hz, tenuti / hz))
        inizio += tenuti / hz
    return tratti


def _accoda_aac(parti, mappe, scrittore):
    """Gli AAC ADTS: ogni fotogramma sta da se', e si accodano quelli dopo la riserva."""
    misure = []
    for parte, dati in zip(parti, mappe, strict=True):
        i = _lunghezza_id3(dati)
        if i + 7 > len(dati) or dati[i] != 0xFF or dati[i + 1] & 0xF6 != 0xF0:
            raise ValueError("una parte non comincia con un fotogramma ADTS")
        misure.append(_scorri(dati, i, parte.taglio))
    return _scrivi_i_fotogrammi(mappe, misure, scrittore)


def _wav(dati):
    """(il blocco fmt, inizio dei campioni, loro byte, frequenza, byte per campione) di un WAV o di un RF64."""
    if bytes(dati[:4]) not in (b"RIFF", b"RF64") or bytes(dati[8:12]) != b"WAVE":
        raise ValueError("una parte non e' un WAV")
    i, fmt, ds64 = 12, None, None
    while i + 8 <= len(dati):
        nome, lunghezza = bytes(dati[i:i + 4]), struct.unpack("<I", dati[i + 4:i + 8])[0]
        if nome == b"ds64":
            ds64 = struct.unpack("<Q", dati[i + 16:i + 24])[0]
        elif nome == b"fmt ":
            fmt = bytes(dati[i + 8:i + 8 + lunghezza])
        elif nome == b"data":
            if fmt is None or len(fmt) < 16:
                raise ValueError("un WAV senza il blocco fmt")
            inizio = i + 8
            if lunghezza == 0xFFFFFFFF and ds64 is not None:
                lunghezza = ds64
            # Un WAV non chiuso, da un crollo, ha la lunghezza a zero o sbagliata.
            if not lunghezza or inizio + lunghezza > len(dati):
                lunghezza = len(dati) - inizio
            blocco = struct.unpack("<H", fmt[12:14])[0] or 1
            frequenza = struct.unpack("<I", fmt[4:8])[0]
            if not frequenza:
                raise ValueError("un WAV senza frequenza")
            return fmt, inizio, lunghezza - lunghezza % blocco, frequenza, blocco
        i += 8 + lunghezza + (lunghezza & 1)
    raise ValueError("un WAV senza campioni")


def _accoda_wav(parti, mappe, scrittore):
    """I WAV: l'intestazione nuova, RIFF o RF64 oltre i 4 GB, e i campioni di
    ogni parte, senza la riserva, tagliata al campione, e senza il silenzio
    che libmpv aggiunge in coda a ogni parte, fino a un terzo di secondo:
    con una parte per ogni pausa le giunzioni si allungherebbero."""
    misure, fmt = [], None
    for parte, dati in zip(parti, mappe, strict=True):
        formato_della_parte, inizio, lunghezza, frequenza, blocco = _wav(dati)
        if fmt is None:
            fmt = formato_della_parte
        elif formato_della_parte != fmt:
            raise ValueError("parti WAV con formati diversi")
        tolti = min(lunghezza, round(parte.taglio * frequenza) * blocco) if parte.taglio > 0 else 0
        fine = inizio + lunghezza
        if parte.secondi > 0:
            # Si toglie solo lo zero oltre i secondi registrati: e' il
            # riempimento, mai l'audio; e si guardano al piu' gli ultimi due secondi.
            minimo = max(inizio + tolti, min(fine, inizio + round(parte.secondi * frequenza) * blocco), fine - 2 * frequenza * blocco)
            coda = bytes(dati[minimo:fine]).rstrip(b"\0")
            fine = min(inizio + lunghezza, minimo + -(-len(coda) // blocco) * blocco)
        misure.append((inizio + tolti, fine, tolti // blocco, (fine - inizio - tolti) // blocco, frequenza))
    campioni = sum(fine - primo for primo, fine, _tolti, _tenuti, _hz in misure)
    if 20 + len(fmt) + campioni + 1 > 0xFFFFFFFF:
        blocco = struct.unpack("<H", fmt[12:14])[0] or 1
        ds64 = b"ds64" + struct.pack("<IQQQI", 28, 56 + len(fmt) + campioni + (campioni & 1), campioni, campioni // blocco, 0)
        testa = b"RF64" + struct.pack("<I", 0xFFFFFFFF) + b"WAVE" + ds64 + b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", 0xFFFFFFFF)
    else:
        testa = b"RIFF" + struct.pack("<I", 4 + 8 + len(fmt) + 8 + campioni + (campioni & 1)) + b"WAVE" + b"fmt " + struct.pack("<I", len(fmt)) + fmt
        testa += b"data" + struct.pack("<I", campioni)
    scrittore.scrivi(testa)
    tratti, inizio = [], 0.0
    for dati, (primo, fine, tolti, tenuti, frequenza) in zip(mappe, misure, strict=True):
        scrittore.scrivi(dati, primo, fine)
        tratti.append((inizio, tolti / frequenza, tenuti / frequenza))
        inizio += tenuti / frequenza
    if campioni & 1:
        scrittore.scrivi(b"\0")
    return tratti


# L'Ogg Opus: le pagine, la CRC e i campioni dei pacchetti.
_ROVESCIATI = bytes(int(f"{n:08b}"[::-1], 2) for n in range(256))
OPUS_HZ = 48000
# Una pagina d'uscita tiene al piu' un secondo, come quelle di libmpv.
_PAGINA_OGG = OPUS_HZ


def _crc_ogg(dati):
    """La CRC delle pagine Ogg, polinomio 0x04C11DB7 senza rovesciamenti,
    fatta con quella di zlib sui byte rovesciati: in C, anche per centinaia
    di MB (verificata sulle pagine di libmpv il 15 novembre 2026)."""
    grezza = zlib.crc32(dati.translate(_ROVESCIATI), 0xFFFFFFFF) ^ 0xFFFFFFFF
    return int(f"{grezza:032b}"[::-1], 2)


def _pacchetti_ogg(dati):
    """I pacchetti di un Ogg, in ordine, anche a cavallo delle pagine, con il
    granulo dell'ultima pagina, e il seriale: (pacchetti, granulo, seriale);
    i pacchetti sono un generatore, da consumare prima di chiedere il resto."""
    stato = {"granulo": 0, "seriale": None}

    def genera():
        i, n, resto = 0, len(dati), b""
        while i + 27 <= n:
            if bytes(dati[i:i + 4]) != b"OggS":
                raise ValueError("una pagina Ogg rotta")
            granulo, seriale = struct.unpack("<qI", dati[i + 6:i + 18])
            quanti = dati[i + 26]
            segmenti = dati[i + 27:i + 27 + quanti]
            j = i + 27 + quanti
            if j + sum(segmenti) > n:
                # L'ultima pagina di una parte non chiusa, da un crollo.
                break
            if stato["seriale"] is None:
                stato["seriale"] = seriale
            elif seriale != stato["seriale"]:
                raise ValueError("un Ogg con piu' flussi")
            inizio = j
            for lunghezza in segmenti:
                j += lunghezza
                if lunghezza < 255:
                    yield resto + bytes(dati[inizio:j])
                    resto, inizio = b"", j
            resto += bytes(dati[inizio:j])
            if granulo >= 0:
                stato["granulo"] = granulo
            i = j

    return genera(), stato


def _campioni_opus(pacchetto):
    """I campioni a 48 kHz di un pacchetto Opus, dal suo primo byte."""
    toc = pacchetto[0]
    configurazione = toc >> 3
    if configurazione < 12:
        durata = (480, 960, 1920, 2880)[configurazione % 4]
    elif configurazione < 16:
        durata = (480, 960)[configurazione % 2]
    else:
        durata = (120, 240, 480, 960)[configurazione % 4]
    codice = toc & 3
    if codice == 0:
        return durata
    if codice in (1, 2):
        return 2 * durata
    return durata * (pacchetto[1] & 0x3F) if len(pacchetto) > 1 else durata


class _PagineOgg:
    """Le pagine dell'Ogg d'uscita, di un flusso solo: la testata a parte, poi
    i pacchetti audio, un secondo o 255 segmenti per pagina, con il
    granulo, il numero e la CRC. L'ultima pagina aspetta la fine, che le da'
    il segno e il granulo con il taglio in coda."""

    def __init__(self, scrittore, seriale):
        self._scrittore, self._seriale = scrittore, seriale
        self._numero = 0
        self._pacchetti, self._segmenti, self._campioni = [], 0, 0
        self.granulo = 0

    def pagina(self, tipo, granulo, pacchetti):
        segmenti = []
        for pacchetto in pacchetti:
            segmenti += [255] * (len(pacchetto) // 255) + [len(pacchetto) % 255]
        dati = bytearray(b"OggS" + bytes([0, tipo]) + struct.pack("<qII", granulo, self._seriale, self._numero) + b"\0\0\0\0" + bytes([len(segmenti)])
            + bytes(segmenti) + b"".join(pacchetti))
        dati[22:26] = struct.pack("<I", _crc_ogg(bytes(dati)))
        self._numero += 1
        self._scrittore.scrivi(bytes(dati))

    def aggiungi(self, pacchetto, campioni):
        segmenti = len(pacchetto) // 255 + 1
        if self._pacchetti and (self._segmenti + segmenti > 255 or self._campioni >= _PAGINA_OGG):
            self.pagina(0, self.granulo, self._pacchetti)
            self._pacchetti, self._segmenti, self._campioni = [], 0, 0
        self._pacchetti.append(pacchetto)
        self._segmenti += segmenti
        self._campioni += campioni
        self.granulo += campioni

    def fine(self, taglio_in_coda):
        self.pagina(4, max(0, self.granulo - taglio_in_coda), self._pacchetti)


def _accoda_opus(parti, mappe, scrittore):
    """Gli Opus, in un Ogg solo e non piu' in un Ogg concatenato, dove libmpv
    non salta oltre la prima parte e mutagen ne legge solo la durata: le
    intestazioni OpusHead e OpusTags della prima parte, poi i pacchetti
    audio di tutte, senza la riserva, con i granuli rifatti. In coda il
    taglio dell'ultima parte, che toglie il riempimento del codificatore."""
    pagine, preskip_iniziale, canali, tratti, taglio_in_coda = None, 0, None, [], 0
    for numero, (parte, dati) in enumerate(zip(parti, mappe, strict=True)):
        pacchetti, stato = _pacchetti_ogg(dati)
        testa = next(pacchetti, b"")
        etichette = next(pacchetti, b"")
        if testa[:8] != b"OpusHead" or len(testa) < 19 or etichette[:8] != b"OpusTags":
            raise ValueError("una parte non e' un Ogg Opus")
        preskip = struct.unpack("<H", testa[10:12])[0]
        if pagine is None:
            pagine, preskip_iniziale, canali = _PagineOgg(scrittore, stato["seriale"]), preskip, testa[9]
            pagine.pagina(2, 0, [testa])
            pagine.pagina(0, 0, [etichette])
        elif testa[9] != canali:
            raise ValueError("parti Opus con canali diversi")
        da_togliere = preskip + round(parte.taglio * OPUS_HZ) if parte.taglio > 0 else 0
        posizione, tolti, tutti = pagine.granulo, 0, 0
        for pacchetto in pacchetti:
            if not pacchetto:
                continue
            campioni = _campioni_opus(pacchetto)
            tutti += campioni
            if tolti < da_togliere:
                tolti += campioni
                continue
            pagine.aggiungi(pacchetto, campioni)
        taglio_in_coda = max(0, tutti - stato["granulo"])
        tenuti = pagine.granulo - posizione
        inizio = (posizione - preskip_iniziale + max(0, preskip - tolti)) / OPUS_HZ
        tagliati = max(0, tolti - preskip) / OPUS_HZ
        tratti.append([inizio, tagliati, (tenuti - (preskip_iniziale if numero == 0 else 0)) / OPUS_HZ])
    if pagine is None:
        raise ValueError("nessuna parte Opus")
    pagine.fine(taglio_in_coda)
    tratti[-1][2] = max(0.0, tratti[-1][2] - taglio_in_coda / OPUS_HZ)
    return [tuple(tratto) for tratto in tratti]


# Il FLAC: i fotogrammi contati, e la parte rimasta aperta chiusa sul posto
# (3.31.1, rilievo R1 della revisione 1 del codice).
def _tabella_crc(polinomio, bit):
    """La tabella di una CRC che entra dal bit alto, come quelle del FLAC."""
    alto, maschera, tabella = 1 << (bit - 1), (1 << bit) - 1, []
    for n in range(256):
        crc = n << (bit - 8)
        for _giro in range(8):
            crc = ((crc << 1) ^ polinomio if crc & alto else crc << 1) & maschera
        tabella.append(crc)
    return tuple(tabella)


_CRC8_FLAC = _tabella_crc(0x07, 8)
_CRC16_FLAC = _tabella_crc(0x8005, 16)
# I campioni di un fotogramma, dal codice della sua intestazione; il 6 e il 7
# li scrivono in coda all'intestazione.
_BLOCCHI_FLAC = (0, 192, 576, 1152, 2304, 4608, 0, 0, 256, 512, 1024, 2048, 4096, 8192, 16384, 32768)
# La coda piu' lunga in cui si cerca l'ultimo fotogramma: un fotogramma di
# 65535 campioni a otto canali e 32 bit sta sotto i 3 MB.
_CODA_DEL_FLAC = 4 << 20


def _testa_flac(dati, i):
    """L'intestazione del fotogramma FLAC che comincia a i: (a blocchi
    variabili, numero, campioni), dove numero e' quello del fotogramma, o del
    suo primo campione se i blocchi sono variabili. None se li' non c'e'
    un'intestazione con la sua CRC giusta."""
    try:
        if dati[i] != 0xFF or dati[i + 1] & 0xFE != 0xF8:
            return None
        blocco, frequenza = dati[i + 2] >> 4, dati[i + 2] & 0x0F
        if not blocco or frequenza == 15 or dati[i + 3] >> 4 > 10 or (dati[i + 3] >> 1) & 7 == 3 or dati[i + 3] & 1:
            return None
        # Il numero, scritto come un carattere UTF-8 lungo fino a sette byte.
        primo = dati[i + 4]
        in_piu = 0 if primo < 0x80 else next((n for n, maschera in enumerate((0xE0, 0xF0, 0xF8, 0xFC, 0xFE, 0xFF), 1) if primo & maschera == (maschera << 1) & 0xFF),
            None)
        if in_piu is None:
            return None
        numero = primo if not in_piu else primo & (0x3F >> in_piu)
        j = i + 5
        for _byte in range(in_piu):
            if dati[j] & 0xC0 != 0x80:
                return None
            numero, j = (numero << 6) | (dati[j] & 0x3F), j + 1
        campioni = _BLOCCHI_FLAC[blocco]
        if blocco == 6:
            campioni, j = dati[j] + 1, j + 1
        elif blocco == 7:
            campioni, j = ((dati[j] << 8) | dati[j + 1]) + 1, j + 2
        j += {12: 1, 13: 2, 14: 2}.get(frequenza, 0)
        crc = 0
        for b in dati[i:j]:
            crc = _CRC8_FLAC[crc ^ b]
        return (bool(dati[i + 1] & 1), numero, campioni) if crc == dati[j] else None
    except IndexError:
        return None


def _flac(dati):
    """Di un file FLAC: (frequenza, campioni, dichiarati, fine, posto).
    dichiarati sono i campioni che dice l'intestazione, zero se libmpv non ha
    chiuso il file; campioni quelli veri: i dichiarati, o, per il file non
    chiuso, quelli dei fotogrammi interi, contati uno per uno. fine e' dove
    finisce l'ultimo fotogramma intero, e posto dove stanno, nell'intestazione,
    gli otto byte con i campioni dichiarati. ValueError se non e' un FLAC.
    Di un FLAC non chiuso libmpv dice la durata dei pochi fotogrammi che ha
    sondato, o zero: da qui la parte in corso al crollo persa o troncata."""
    if bytes(dati[:4]) != b"fLaC":
        raise ValueError("non e' un FLAC")
    i, posto = 4, None
    while True:
        if i + 4 > len(dati):
            raise ValueError("un FLAC senza fotogrammi")
        tipo, lunghezza = dati[i], int.from_bytes(dati[i + 1:i + 4], "big")
        if tipo & 0x7F == 0 and lunghezza >= 18 and posto is None:
            posto = i + 14
        i += 4 + lunghezza
        if tipo & 0x80:
            break
    if posto is None or posto + 8 > len(dati):
        raise ValueError("un FLAC senza la sua intestazione")
    campo = int.from_bytes(dati[posto:posto + 8], "big")
    frequenza, dichiarati = campo >> 44, campo & 0xFFFFFFFFF
    if not frequenza:
        raise ValueError("un FLAC senza frequenza")
    if dichiarati:
        return frequenza, dichiarati, dichiarati, len(dati), posto
    campioni, fine, testa = 0, i, _testa_flac(dati, i)
    marca = bytes(dati[i:i + 2])
    while testa is not None:
        variabile, numero, blocco = testa
        atteso, j, seguente = (numero + blocco if variabile else numero + 1), i + 5, None
        while (j := dati.find(marca, j)) >= 0:
            seguente = _testa_flac(dati, j)
            # Il fotogramma dopo ha il numero che segue: due byte uguali alla
            # marca dentro l'audio non lo hanno.
            if seguente is not None and seguente[0] == variabile and seguente[1] == atteso:
                break
            seguente, j = None, j + 1
        if seguente is None:
            # L'ultimo: e' intero se la sua CRC-16, in coda al file, torna.
            if 8 <= len(dati) - i <= _CODA_DEL_FLAC:
                crc = 0
                for b in dati[i:len(dati) - 2]:
                    crc = ((crc << 8) & 0xFFFF) ^ _CRC16_FLAC[(crc >> 8) ^ b]
                if crc == int.from_bytes(dati[len(dati) - 2:], "big"):
                    campioni, fine = campioni + blocco, len(dati)
            break
        campioni, fine, i, testa = campioni + blocco, j, j, seguente
    return frequenza, campioni, 0, fine, posto


def chiudi_il_flac(percorso):
    """Chiude sul posto un FLAC che libmpv non ha chiuso, come la parte in
    corso a un crollo: toglie il fotogramma monco in coda, se c'e', e scrive
    nell'intestazione i campioni contati, cosi' mutagen e libmpv ne sanno la
    durata vera e l'unione lo legge fino in fondo. Niente si ricodifica.
    Vero se il file e' chiuso, o lo era gia'; falso se non ha un fotogramma
    intero. ValueError se non e' un FLAC, OSError se non si scrive."""
    with _mappa(percorso) as dati:
        _frequenza, campioni, dichiarati, fine, posto = _flac(dati)
        peso = len(dati)
    if dichiarati:
        return True
    if not campioni or campioni > 0xFFFFFFFFF:
        return False
    with open(percorso, "r+b") as f:
        if fine < peso:
            f.truncate(fine)
        f.seek(posto)
        campo = int.from_bytes(f.read(8), "big")
        f.seek(posto)
        f.write(((campo & ~0xFFFFFFFFF) | campioni).to_bytes(8, "big"))
    return True


def secondi_dell_audio(percorso, formato):
    """I secondi d'audio che il file di una parte ha davvero, dai suoi
    fotogrammi, dai campioni o dai pacchetti, anche se libmpv non l'ha chiuso;
    zero se non ne ha, come la parte appena aperta al crollo. Anche il FLAC,
    dalla 3.31.1: di una parte non chiusa libmpv diceva zero, o la durata dei
    pochi fotogrammi sondati. None se cosi' non si legge."""
    with contextlib.suppress(Exception):
        if not os.path.getsize(percorso):
            return 0.0
        with _mappa(percorso) as dati:
            if formato == "flac":
                frequenza, campioni, _dichiarati, _fine, _posto = _flac(dati)
                return campioni / frequenza
            if formato in ("mp3", "aac"):
                i = _lunghezza_id3(dati)
                if formato == "mp3" and i + 7 <= len(dati) and dati[i] == 0xFF:
                    testa = diretta._testa(dati, i)
                    if testa is not None and testa is not diretta._POCO and testa[1][0] == "mp3" and _xing(dati, i) is not None:
                        i += testa[0]
                _primo, _fine, _fotogrammi, _tolti, tenuti, hz = _scorri(dati, i)
                return tenuti / hz
            if formato == "wav":
                _fmt, _inizio, lunghezza, frequenza, blocco = _wav(dati)
                return lunghezza / blocco / frequenza
            if formato == "opus":
                pacchetti, _stato = _pacchetti_ogg(dati)
                testa = next(pacchetti, b"")
                next(pacchetti, b"")
                if testa[:8] != b"OpusHead" or len(testa) < 19:
                    return 0.0
                campioni = sum(_campioni_opus(pacchetto) for pacchetto in pacchetti if pacchetto)
                return max(0, campioni - struct.unpack("<H", testa[10:12])[0]) / OPUS_HZ
    return None
