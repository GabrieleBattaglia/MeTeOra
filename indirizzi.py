# MeTeOra, gli indirizzi in rete: le pagine dei siti, aperte con yt-dlp.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 05/11/2026: nasce con la 3.2.0, tappa 19 b del piano, issue 40. Nella 3.3.0 le dirette, senza durata, e gli indirizzi diretti, che libmpv apre senza yt-dlp. Nella 3.3.1 la pagina che non c'e', il 404, e il 403 detti per chi ascolta. Nella 3.5.1 gli appunti con un indirizzo senza https://. Nella 3.8.0 i sottotitoli dei siti. Nella 3.9.0 la ricerca dei contenuti, issue 47. Nella 3.16.0 YouTube Music di riserva, quando YouTube chiede l'eta' e non da' risultati. Nella 3.16.1 le anteprime di SoundCloud tolte. Nella 3.26.9 il pezzo dei flussi, per chiederli a pezzi come vuole YouTube. Nella 3.26.14 i sottotitoli dei siti con il titolo e la lingua, il loro file WebVTT scaricato, anche a pezzi HLS, e i capitoli senza il segnaposto, da due in su. Nella 3.26.24 video_tenuto, per rinnovare un flusso come quello scaduto. Nella 3.30.2 i flussi di YouTube provati appena trovati, e richiesti se YouTube li rifiuta. Nella 3.31.7 una risposta di yt-dlp che non e' un dizionario e' un errore detto. Nella 3.31.27 le connessioni https con contesto_ssl di GBUtils. Nella 3.31.40 solo le cifre da 0 a 9 nell'anno. Nella 3.31.82 lo stderr di yt-dlp letto da un filo. Nella 3.31.83 le installazioni che falliscono rimettono a posto.

"""Gli indirizzi in rete (3.2.0, issue 40).

Un indirizzo e' la pagina di un brano o di una playlist su un sito, come
RaiPlay Sound, YouTube, SoundCloud o Bandcamp: si incolla con Ctrl e V o si
scrive con Apri un indirizzo. Il flusso vero lo trova yt-dlp, un componente
aggiuntivo, e libmpv lo suona come un file: MeTeOra gli da' l'indirizzo
diretto, le intestazioni HTTP che il sito vuole e, per i video con l'audio a
parte, la traccia audio. La pagina resta il percorso del brano, e playlist,
Preferiti, statistiche, marker e punti da riprendere la conoscono cosi'. Un
indirizzo diretto a un file, come un .mp3, va a libmpv senza yt-dlp.

yt-dlp lo chiama MeTeOra, e non lo script di libmpv, che aprirebbe le
playlist dei siti nella playlist di libmpv: MeTeOra ha la sua. Una sola
chiamata per brano, con -J, da' insieme flusso, titolo, durata e capitoli.
Misure del 5 novembre 2026, con yt-dlp 2026.10.26 a cartella: mezzo secondo
per partire; un secondo per RaiPlay Sound, SoundCloud, Bandcamp e Mixcloud;
cinque per YouTube con QuickJS, il motore JavaScript che YouTube vuole per
le sue firme, e che e' l'altro componente. I flussi trovati si tengono per
FLUSSO_VALIDO secondi, o fino alla scadenza scritta nell'indirizzo se viene
prima: un brano rifatto, o ripreso dopo un cambio di uscita, riparte subito.
Un flusso che non si apre si dimentica, e la prova dopo richiama yt-dlp.
Un flusso di YouTube si prova appena trovato, chiedendone il primo byte: se
YouTube lo rifiuta, si chiede subito a yt-dlp un flusso nuovo (3.30.2).

yt-dlp si aggiorna da se' una volta al giorno, al primo indirizzo (Gabriele,
5 novembre 2026): i siti cambiano spesso, e yt-dlp li rincorre. La versione
nuova si scarica da GitHub, si controlla con le impronte SHA-256 della sua
release e prende il posto della vecchia quando nessuna chiamata e' in corso.
"""

import contextlib
import hashlib
import html
import http.client
import io
import json
import os
import re
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from typing import NamedTuple

import formati
import percorsi
from lingua import _

# Che cosa si chiede a yt-dlp: l'audio migliore o, se il sito non ha l'audio
# da solo, il flusso migliore; con il video acceso, il video fino a 1080
# righe con l'audio migliore, o il flusso migliore che li ha tutti e due.
FORMATO_AUDIO = "ba/b"
FORMATO_VIDEO = "bv*[height<=?1080]+ba/b"
# Quanto si aspetta yt-dlp, al piu', prima di lasciarlo perdere.
ATTESA = 60.0
# Quanto vale un flusso trovato, e lo scarto prima della scadenza scritta
# nell'indirizzo, come l'expire di YouTube, che dura sei ore.
FLUSSO_VALIDO = 20 * 60.0
SCARTO_DELLA_SCADENZA = 60.0
# Le versioni di yt-dlp: la release ultima, il nome dello zip a cartella
# per Windows, piu' svelto a partire del file unico, e quello delle impronte.
YTDLP_ULTIMA = "https://github.com/yt-dlp/yt-dlp/releases/latest"
YTDLP_RELEASE = "https://github.com/yt-dlp/yt-dlp/releases/download/{versione}/"
YTDLP_ZIP = "yt-dlp_win.zip"
YTDLP_IMPRONTE = "SHA2-256SUMS"
YTDLP_PESO = 23_885_596
# QuickJS-NG 0.18.0, fissato con la sua impronta: yt-dlp lo vuole chiamato qjs.
QUICKJS_URL = "https://github.com/quickjs-ng/quickjs/releases/download/v0.18.0/qjs-windows-x86_64.exe"
QUICKJS_SHA256 = "ff03398d74ea6e6bd3a8e58058f7003225abcac229d7d57775b7aaae812a49c7"
QUICKJS_PESO = 1_873_152
_SENZA_FINESTRA = getattr(subprocess, "CREATE_NO_WINDOW", 0)
_SCADENZA = re.compile(r"[?&/]expire[=/](\d{9,11})")


class ErroreIndirizzo(Exception):
    """Un indirizzo che non si apre, con il motivo da dire."""


class SenzaYtDlp(ErroreIndirizzo):
    """yt-dlp non e' installato."""


def e_indirizzo(percorso):
    return formati.e_indirizzo(percorso)


def dagli_appunti(testo):
    """Il primo indirizzo http o https di un testo, come quello degli appunti;
    se non ce n'e', il primo copiato senza https://, come
    www.raiplaysound.it/radio2, con https:// davanti (3.5.1, dal collaudo di
    Gabriele); None se non c'e' nessuno dei due. Le virgolette e le parentesi
    attorno si tolgono."""
    parole = [parola.strip("<>\"'()[]") for parola in (testo or "").split()]
    for parola in parole:
        if formati.e_indirizzo(parola) and formati.parti_dell_indirizzo(parola).hostname:
            return parola
    for parola in parole:
        indirizzo = _senza_https(parola)
        if indirizzo is not None:
            return indirizzo
    return None


def _senza_https(parola):
    """Un indirizzo copiato senza https://, con https:// davanti, o None. Negli
    appunti puo' esserci di tutto, come il nome di un file, brano.mp3: vale
    solo un sito che finisce con un dominio di lettere, come .it o .com, e
    comincia con www. o ha una barra dopo di se', come raiplaysound.it/radio2."""
    sito_scritto, barra, _resto = parola.partition("/")
    if not re.fullmatch(r"[\w-]+(\.[\w-]+)+(:\d+)?", sito_scritto):
        return None
    nome = sito_scritto.split(":", 1)[0]
    dominio = nome.rsplit(".", 1)[-1]
    if not (dominio.isalpha() and len(dominio) >= 2) or not (barra or nome.lower().startswith("www.")):
        return None
    indirizzo = "https://" + parola
    return indirizzo if formati.parti_dell_indirizzo(indirizzo).hostname else None


def indirizzo_scritto(testo):
    """L'indirizzo scritto nel campo di Apri un indirizzo: anche senza
    https://, come www.raiplaysound.it/audio/..., che lo prende davanti.
    None se il testo non e' un indirizzo."""
    testo = (testo or "").strip()
    trovato = dagli_appunti(testo)
    if trovato is not None or not testo or " " in testo:
        return trovato
    sito_scritto = testo.split("/", 1)[0]
    if "." in sito_scritto.strip(".") and re.fullmatch(r"[\w.-]+(:\d+)?", sito_scritto):
        return dagli_appunti("https://" + testo)
    return None


def sito(indirizzo):
    """Il nome del sito di un indirizzo, senza www: youtube.com."""
    nome = formati.parti_dell_indirizzo(indirizzo).hostname or indirizzo
    return nome.removeprefix("www.")


def diretto(indirizzo):
    """Vero per un indirizzo che porta a un file che libmpv sa suonare da se',
    come un .mp3 o un .ogg: non serve yt-dlp."""
    nome = formati.parti_dell_indirizzo(indirizzo).path
    return formati.supportato(nome) or formati.estensione(nome) == ".m3u8"


# I componenti.


def cartella_di_ytdlp():
    """Dove MeTeOra tiene yt-dlp: accanto ai suoi dati."""
    return percorsi.percorso_dati("yt-dlp")


def eseguibile_di_ytdlp():
    return os.path.join(cartella_di_ytdlp(), "yt-dlp.exe")


def ytdlp_presente():
    return os.path.isfile(eseguibile_di_ytdlp())


def versione_di_ytdlp():
    """La versione installata, scritta all'installazione; None se non si sa."""
    try:
        with open(os.path.join(cartella_di_ytdlp(), "versione.txt"), encoding="utf-8") as f:
            return f.read().strip() or None
    except OSError:
        return None


def cartella_di_quickjs():
    return percorsi.percorso_dati("quickjs")


def eseguibile_di_quickjs():
    return os.path.join(cartella_di_quickjs(), "qjs.exe")


def quickjs_presente():
    return os.path.isfile(eseguibile_di_quickjs())


# Le chiamate a yt-dlp: quelle in corso, perche' l'aggiornamento aspetti che
# finiscano e la chiusura di MeTeOra le fermi.
_stato = threading.Condition()
_processi = set()
_aggiornamento_in_corso = False
# Vero dopo chiudi(): nessuna chiamata nuova parte piu', nemmeno quella che
# richiede un flusso rifiutato mentre MeTeOra si chiude (3.30.2).
_chiuso = False


def _comando(argomenti):
    comando = [eseguibile_di_ytdlp(), "--ignore-config", "--no-warnings", "--no-progress", "--encoding", "utf-8", "-J"]
    if quickjs_presente():
        comando += ["--js-runtimes", f"quickjs:{eseguibile_di_quickjs()}"]
    return comando + list(argomenti)


def _motivo(errore):
    """Il motivo detto da yt-dlp, dalla sua ultima riga ERROR, senza il nome
    dell'estrattore e senza l'invito a segnalare il difetto."""
    righe = [r.strip() for r in errore.splitlines() if r.strip()]
    riga = next((r for r in reversed(righe) if r.startswith("ERROR:")), righe[-1] if righe else "")
    riga = riga.removeprefix("ERROR:").strip()
    riga = re.sub(r"^\[[^\]]+\]\s*(\S+:\s*)?", "", riga)
    riga = riga.split("; please report this issue", 1)[0].strip()
    if riga.startswith("Unsupported URL"):
        return _("yt-dlp non conosce questo sito")
    # Una pagina che non c'e', come un indirizzo scritto a meta' o tolto dal
    # sito (collaudo della 3.2.0): il 404 di HTTP, detto per chi ascolta.
    if "HTTP Error 404" in riga:
        return _("la pagina non c'è: l'indirizzo è sbagliato, o il sito l'ha tolta")
    if "HTTP Error 403" in riga:
        return _("il sito non lascia aprire la pagina")
    return riga.rstrip(".") or _("yt-dlp non ha detto perché")


def _esegui(argomenti, attesa=ATTESA):
    """La risposta di yt-dlp, letta dal JSON di -J. SenzaYtDlp se non c'e',
    ErroreIndirizzo se non risponde o dice di no."""
    if not ytdlp_presente():
        raise SenzaYtDlp(_("yt-dlp non è installato"))
    with _stato:
        while _aggiornamento_in_corso:
            _stato.wait()
        if _chiuso:
            raise ErroreIndirizzo(_("MeTeOra si sta chiudendo"))
        try:
            processo = subprocess.Popen(_comando(argomenti), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,  # noqa: S603 - yt-dlp installato da MeTeOra
                creationflags=_SENZA_FINESTRA)
        except OSError as e:
            raise ErroreIndirizzo(_("yt-dlp non parte: {errore}").format(errore=e.strerror or e)) from e
        _processi.add(processo)
    try:
        uscita, errore = processo.communicate(timeout=attesa)
    except subprocess.TimeoutExpired:
        processo.kill()
        processo.communicate()
        raise ErroreIndirizzo(_("il sito non ha risposto in {secondi} secondi").format(secondi=round(attesa))) from None
    finally:
        with _stato:
            _processi.discard(processo)
            _stato.notify_all()
    if processo.returncode:
        raise ErroreIndirizzo(_motivo(errore.decode("utf-8", "replace")))
    try:
        risposta = json.loads(uscita.decode("utf-8", "replace"))
    except ValueError:
        raise ErroreIndirizzo(_("yt-dlp ha risposto in un modo che non capisco")) from None
    if not isinstance(risposta, dict):
        # Un JSON valido ma di un'altra forma, come null o una lista (3.31.7):
        # chi chiama ne legge le chiavi.
        raise ErroreIndirizzo(_("yt-dlp ha risposto in un modo che non capisco"))
    return risposta


# La ricerca dei contenuti (Gabriele, issue 47, 3.9.0): i motori di yt-dlp,
# nell'ordine in cui si cercano, con quanti risultati chiedere a ognuno.
MOTORI_DELLA_RICERCA = (("ytsearch", 20), ("scsearch", 10))
# YouTube Music di riserva (Gabriele, 3.16.0). Per certe ricerche, come
# Rocco Hunt Nu juorno buono, YouTube chiede a chi non ha fatto l'accesso di
# confermare l'eta', e al posto dei risultati manda solo quell'invito: yt-dlp
# trova zero voci e non dice niente, mentre i video si aprono liberi. YouTube
# Music non lo chiede: quando YouTube non da' niente si cercano li' i brani e
# i video, dieci e dieci, al posto dei venti di YouTube. Le sue voci non
# hanno ne' durata ne' autore.
YOUTUBE_MUSIC = "https://music.youtube.com/search?q={testo}#{sezione}"
SEZIONI_DI_YOUTUBE_MUSIC = (("songs", 10), ("videos", 10))
# Le anteprime di SoundCloud (Gabriele, 3.16.1): i brani che il sito fa
# sentire interi solo agli abbonati arrivano lunghi esattamente 30 secondi,
# e non entrano nei risultati.
DURATA_DELLE_ANTEPRIME = 30.0


def _fermata(fermo):
    return fermo is not None and fermo()


def cerca(testo, trovato, fermo=None, attesa=ATTESA, pagina=0, conta=None):
    """Cerca testo su YouTube e poi su SoundCloud con yt-dlp, e da' a trovato
    ogni risultato appena arriva, come (indirizzo, titolo, durata, autore):
    yt-dlp con -j ne scrive uno per riga. pagina 0 sono i primi di ogni
    motore, quanti ne dice MOTORI_DELLA_RICERCA, la 1 i seguenti, per Mostra
    altri risultati (3.10.0). Se YouTube non da' niente si cerca su YouTube
    Music (3.16.0). fermo(), vero, la interrompe. conta(nome, quanto), se
    c'e', riceve i conti per le statistiche: ricerche_di_riserva e
    risultati_di_riserva per YouTube Music, anteprime_tolte per SoundCloud.
    Torna quanti ne ha trovati. SenzaYtDlp se yt-dlp non c'e', ErroreIndirizzo
    se non parte, o se dice di no senza trovare niente."""
    if not ytdlp_presente():
        raise SenzaYtDlp(_("yt-dlp non è installato"))
    quanti, errori = 0, []
    for motore, per_pagina in MOTORI_DELLA_RICERCA:
        if _fermata(fermo):
            break
        primo, ultimo = per_pagina * pagina + 1, per_pagina * (pagina + 1)
        trovati, errore = _cerca_con(f"{motore}{ultimo}:{testo}", f"{primo}:{ultimo}", trovato, fermo, attesa, conta)
        if errore:
            errori.append(errore)
        if motore == "ytsearch" and not trovati and not _fermata(fermo):
            trovati = _cerca_su_youtube_music(testo, pagina, trovato, fermo, attesa, conta, errori)
        quanti += trovati
    if errori and not quanti and not _fermata(fermo):
        raise ErroreIndirizzo(_motivo(errori[0]))
    return quanti


def _cerca_su_youtube_music(testo, pagina, trovato, fermo, attesa, conta, errori):
    """La riserva di YouTube (3.16.0): i brani e poi i video di YouTube Music,
    della stessa pagina. Torna quanti ne ha trovati; gli errori vanno in errori."""
    quanti = 0
    for sezione, per_pagina in SEZIONI_DI_YOUTUBE_MUSIC:
        if _fermata(fermo):
            break
        ricerca = YOUTUBE_MUSIC.format(testo=urllib.parse.quote_plus(testo), sezione=sezione)
        trovati, errore = _cerca_con(ricerca, f"{per_pagina * pagina + 1}:{per_pagina * (pagina + 1)}", trovato, fermo, attesa, conta)
        quanti += trovati
        if errore:
            errori.append(errore)
    if conta is not None:
        conta("ricerche_di_riserva", 1)
        if quanti:
            conta("risultati_di_riserva", quanti)
    return quanti


def anteprima(voce):
    """Vero per un'anteprima di SoundCloud, lunga esattamente 30 secondi
    (3.16.1): il brano intero lo sentono solo gli abbonati."""
    return sito(voce.get("url") or "").endswith("soundcloud.com") and voce.get("duration") == DURATA_DELLE_ANTEPRIME


def indirizzo_della_voce(voce):
    """L'indirizzo di un risultato. Quelli di YouTube Music diventano come
    quelli di YouTube, www.youtube.com/watch, che si aprono uguali e contano
    per lo stesso sito (3.16.0)."""
    parti = urllib.parse.urlsplit(voce["url"])
    if parti.hostname == "music.youtube.com" and parti.path == "/watch":
        return urllib.parse.urlunsplit(("https", "www.youtube.com", "/watch", parti.query, ""))
    return voce["url"]


def _cerca_con(ricerca, voci, trovato, fermo, attesa, conta=None):
    """Una ricerca di yt-dlp, come ytsearch40:caruso, con le sole voci date,
    come 21:40: (quanti risultati, il testo dell'errore se yt-dlp dice di no).
    Le anteprime di SoundCloud restano fuori, contate in conta (3.16.1)."""
    comando = _comando(["--flat-playlist", "--ignore-errors", "--playlist-items", voci, ricerca])
    comando[comando.index("-J")] = "-j"
    with _stato:
        while _aggiornamento_in_corso:
            _stato.wait()
        if _chiuso:
            raise ErroreIndirizzo(_("MeTeOra si sta chiudendo"))
        try:
            processo = subprocess.Popen(comando, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,  # noqa: S603 - yt-dlp installato da MeTeOra
                creationflags=_SENZA_FINESTRA)
        except OSError as e:
            raise ErroreIndirizzo(_("yt-dlp non parte: {errore}").format(errore=e.strerror or e)) from e
        _processi.add(processo)
    sveglia = threading.Timer(attesa, processo.kill)
    sveglia.start()
    # Lo stderr si legge mentre arriva, da un filo: letto solo alla fine,
    # yt-dlp che ne scriveva piu' di quanto tiene la pipe si fermava, e con
    # lui la lettura delle righe, fino alla sveglia (3.31.82, rilievo R87).
    errori = []
    lettore_degli_errori = threading.Thread(target=lambda: errori.append(processo.stderr.read()), name="MeTeOra, errori di yt-dlp", daemon=True)
    lettore_degli_errori.start()
    quanti = tolte = 0
    finito = False
    try:
        for riga in processo.stdout:
            if _fermata(fermo):
                processo.kill()
                break
            try:
                voce = json.loads(riga.decode("utf-8", "replace"))
            except ValueError:
                continue
            if not isinstance(voce, dict) or not voce.get("url"):
                continue
            if anteprima(voce):
                tolte += 1
                continue
            quanti += 1
            indirizzo = indirizzo_della_voce(voce)
            trovato((indirizzo, str(voce.get("title") or indirizzo), _durata(voce.get("duration")), voce.get("uploader") or voce.get("channel")))
        processo.wait()
        finito = True
        lettore_degli_errori.join()
        errore = b"".join(errori).decode("utf-8", "replace")
    finally:
        sveglia.cancel()
        if not finito:
            # trovato ha sollevato: yt-dlp non continua da solo (3.31.82, rilievo R87).
            with contextlib.suppress(OSError):
                processo.kill()
        with _stato:
            _processi.discard(processo)
            _stato.notify_all()
    if tolte and conta is not None:
        conta("anteprime_tolte", tolte)
    return quanti, (errore if processo.returncode else "")


def chiudi():
    """Alla chiusura di MeTeOra: le chiamate in corso si fermano, e non ne
    partono altre (3.30.2)."""
    global _chiuso
    with _stato:
        _chiuso = True
        for processo in list(_processi):
            with contextlib.suppress(OSError):
                processo.kill()


# Le risposte.


class Sottotitoli(NamedTuple):
    """Una traccia di sottotitoli di un brano di un sito, in WebVTT (issue 45,
    3.8.0): l'indirizzo, la lingua senza la regione, come it, il nome che le
    da' yt-dlp, come Italian (Original), se sono automatici, come quelli di
    YouTube, e se sono tradotti dal sito, e le intestazioni HTTP che yt-dlp
    dice di mandare, come righe Nome: valore. Lingua e titolo fanno il nome
    della traccia: con il solo indirizzo libmpv la chiamava con la coda
    dell'indirizzo firmato, timedtext?v=...&fmt=vtt, e D la leggeva tutta
    (Gabriele, 15 novembre 2026)."""

    indirizzo: str
    lingua: str = ""
    nome: str = ""
    automatici: bool = False
    tradotti: bool = False
    intestazioni: tuple = ()

    @property
    def titolo(self):
        """Il titolo della traccia, da leggere con D accanto alla lingua: per
        quelli automatici automatici, o automatici e tradotti, perche' yt-dlp
        li chiama con la sola lingua, in inglese; per gli altri il nome che
        dice il sito, o del sito se non lo dice."""
        if self.automatici:
            # Traduttori: il titolo di una traccia di sottotitoli di un sito fatti dal sito stesso, come quelli di YouTube, e tradotti da lui in un'altra lingua.
            return _("automatici, tradotti") if self.tradotti else _("automatici")
        # Traduttori: il titolo di una traccia di sottotitoli di un sito quando il sito non le da' un nome.
        return self.nome or _("del sito")


class Flusso:
    """Che cosa dare a libmpv: l'indirizzo diretto, le intestazioni HTTP come
    righe Nome: valore, gli indirizzi delle tracce audio a parte, e se e' una
    diretta, che non ha durata ne' fine (3.3.0)."""

    def __init__(self, indirizzo, intestazioni=(), audio=(), dal_vivo=False, sottotitoli=(), pezzo=None):
        self.indirizzo, self.intestazioni, self.audio, self.dal_vivo = indirizzo, tuple(intestazioni), tuple(audio), dal_vivo
        # Le tracce dei sottotitoli in WebVTT (issue 45, 3.8.0), come
        # Sottotitoli, con la lingua e il nome (Gabriele, 15 novembre 2026).
        self.sottotitoli = tuple(sottotitoli)
        # I byte di ogni richiesta HTTP, quando il sito vuole il flusso a
        # pezzi, o None (Gabriele, 15 novembre 2026: i salti con YouTube erano
        # diventati lenti). Misurato dall'esploratore del 15 novembre 2026: a
        # una richiesta aperta, Range: bytes=0-, come la fa libmpv, YouTube da'
        # circa 26 KB/s, appena il doppio del tempo reale per l'audio di un
        # video, e ogni salto aspetta; a pezzi da 10 MB da' da 4 a 11 MB/s,
        # e il primo byte arriva in 30 ms invece di 2,3 s. yt-dlp lo dice
        # nel formato scelto, http_chunk_size, e il motore lo passa a libmpv
        # come curl-max-request-size, come lo script ytdl_hook di mpv.
        self.pezzo = pezzo

    def __repr__(self):
        return f"Flusso({self.indirizzo!r})"


class Pagina:
    """Che cosa c'e' a un indirizzo: titolo, durata e scheda per lo schedario
    di un brano, con il suo flusso; per una playlist, le sue voci, ognuna
    (indirizzo, titolo, durata)."""

    def __init__(self, indirizzo, titolo, durata=None, scheda=None, flusso=None, voci=None):
        self.indirizzo, self.titolo, self.durata, self.scheda, self.flusso, self.voci = indirizzo, titolo, durata, scheda, flusso, voci

    @property
    def playlist(self):
        return self.voci is not None


def _durata(valore):
    return float(valore) if isinstance(valore, (int, float)) and not isinstance(valore, bool) and valore > 0 else None


def _diretto_del_formato(formato):
    """L'indirizzo che libmpv apre per un formato: il manifesto per il DASH a
    pezzi, che libmpv legge da se', come quello di Mixcloud."""
    if str(formato.get("protocol", "")).startswith("http_dash_segments") and formato.get("manifest_url"):
        return formato["manifest_url"]
    return formato.get("url")


# Quante tracce di sottotitoli, al piu', per un brano di un sito (3.8.0).
SOTTOTITOLI_MASSIMI = 6


def flusso_dell_info(info):
    """Il Flusso della risposta di yt-dlp per un brano."""
    formati_scelti = info.get("requested_formats") or [info]
    principale = _diretto_del_formato(formati_scelti[0])
    if not principale:
        raise ErroreIndirizzo(_("il sito non dà un flusso da suonare"))
    intestazioni = formati_scelti[0].get("http_headers") or info.get("http_headers") or {}
    audio = [a for a in (_diretto_del_formato(f) for f in formati_scelti[1:]) if a]
    return Flusso(principale, [f"{nome}: {valore}" for nome, valore in intestazioni.items()], audio, dal_vivo=bool(info.get("is_live")),
        sottotitoli=sottotitoli_dell_info(info), pezzo=pezzo_dei_formati(formati_scelti))


def pezzo_dei_formati(formati_scelti):
    """I byte di ogni richiesta HTTP per i formati scelti da yt-dlp, dal loro
    http_chunk_size, o None se nessuno lo dice (15 novembre 2026). Con il
    video e l'audio a parte vale il piu' piccolo, come nello script ytdl_hook
    di mpv: l'opzione di libmpv e' una per brano, e vale per tutti e due."""
    pezzi = []
    for formato in formati_scelti:
        pezzo = (formato.get("downloader_options") or {}).get("http_chunk_size")
        if isinstance(pezzo, (int, float)) and not isinstance(pezzo, bool) and pezzo > 0:
            pezzi.append(int(pezzo))
    return min(pezzi) if pezzi else None


def sottotitoli_dell_info(info):
    """Le tracce dei sottotitoli di un brano di un sito, in WebVTT, che
    libmpv legge (Gabriele, issue 45, 3.8.0): quelli scritti, in tutte le
    lingue, e quelli automatici, come quelli di YouTube, solo nella lingua del
    brano e in quella di MeTeOra, che altrimenti sarebbero cento traduzioni.
    Prima la lingua di MeTeOra, quella che si sceglie per prima: sul PC la
    sceglie libmpv, con sub-add, come faceva con sub-files; con lo speaker
    Cast la finestra, con i sottotitoli accesi. Ognuna e' un Sottotitoli,
    con la lingua, il nome e le intestazioni che dice yt-dlp (Gabriele, 15
    novembre 2026); una traduzione automatica di YouTube ha tlang
    nell'indirizzo, la lingua in cui il sito la traduce. Di una lingua vale
    prima il vtt intero, e poi quello a pezzi, una playlist HLS, che yt-dlp
    da' con il protocollo m3u8_native per alcuni siti, non per YouTube: si
    leggono tutti e due, ma quello intero si scarica in una volta
    (revisione del 15 novembre 2026)."""
    import lingua

    originale = str(info.get("language") or "").split("-")[0].lower()
    tracce = []
    for gruppo, automatici in ((info.get("subtitles"), False), (info.get("automatic_captions"), True)):
        for codice, formati_della_lingua in (gruppo or {}).items():
            base = str(codice).split("-")[0].lower()
            if automatici and base not in (originale, lingua.CODICE):
                continue
            utili = [f for f in formati_della_lingua or [] if f.get("ext") == "vtt" and f.get("url")]
            formato = next((f for f in utili if not str(f.get("protocol") or "").startswith("m3u8")), utili[0] if utili else None)
            if formato is None or formato["url"] in (t[1].indirizzo for t in tracce):
                continue
            intestazioni = tuple(f"{nome}: {valore}" for nome, valore in (formato.get("http_headers") or {}).items())
            tradotti = automatici and "tlang" in urllib.parse.parse_qs(urllib.parse.urlsplit(formato["url"]).query)
            tracce.append((base != lingua.CODICE, Sottotitoli(formato["url"], base, str(formato.get("name") or "").strip(), automatici, tradotti, intestazioni)))
    return [traccia for _altra, traccia in sorted(tracce, key=lambda t: t[0])][:SOTTOTITOLI_MASSIMI]


# I sottotitoli dei siti che MeTeOra scarica da se', per lo speaker Cast
# (Gabriele, 15 novembre 2026): quanto si aspetta il sito, e quanto puo'
# pesare un file, al piu'. Misure del 15 novembre 2026: il WebVTT dei
# sottotitoli automatici di un video di YouTube di due minuti e mezzo pesa 17
# KB e arriva in un decimo di secondo; il suo audio pesa 126 volte tanto.
ATTESA_DEI_SOTTOTITOLI = 15.0
PESO_DEI_SOTTOTITOLI = 8 << 20
# I sottotitoli a pezzi, una playlist HLS di pezzi WebVTT, come quelli che
# yt-dlp da' per alcuni siti con il protocollo m3u8_native (revisione del 15
# novembre 2026): quanti pezzi al piu', e quanti se ne scaricano insieme.
# L'esempio pubblico di Apple, img_bipbop_adv_example_fmp4, ha 100 pezzi di 6
# secondi per 10 minuti: 3000 sono 5 ore.
PEZZI_MASSIMI_DEI_SOTTOTITOLI = 3000
PEZZI_INSIEME = 4
# Il WebVTT: la riga dei tempi di un cue, con le ore o senza, e i tag fra
# minore e maggiore, come <c>, <i> e i tempi delle parole, <00:00:01.560>.
_TEMPI_DEL_CUE = re.compile(r"\s*((?:\d+:)?\d{1,2}:\d{2}[.,]\d{1,3})\s+-->\s+((?:\d+:)?\d{1,2}:\d{2}[.,]\d{1,3})")
_TAG_DEL_CUE = re.compile(r"<[^>]*>")
# I cue piu' corti non sono sottotitoli da leggere: YouTube ne mette uno di 10
# millesimi a ogni passaggio dei sottotitoli che scorrono, con la sola riga
# che resta, o vuoto (54 su 109 nel video di Superquark della 3.19.1).
DURATA_MINIMA_DEL_CUE = 0.05


def scarica_i_sottotitoli(traccia, intestazioni=(), attesa=ATTESA_DEI_SOTTOTITOLI, serve=None):
    """Il testo del WebVTT di una traccia di Sottotitoli, scaricato una volta,
    con le intestazioni HTTP che yt-dlp le da' o, se non ne da', con quelle
    date, come quelle del flusso, che libmpv manda anche per i sottotitoli
    (Gabriele, 15 novembre 2026). Senza Accept-Encoding: il sito risponde in
    chiaro. Una playlist HLS di pezzi WebVTT si scarica tutta, pezzo per
    pezzo, come fa libmpv sul PC, e il testo e' quello dei pezzi, uno dopo
    l'altro: prima la traccia spariva, perche' la playlist non ha cue
    (revisione del 15 novembre 2026). serve(), se c'e', dice se la traccia
    serve ancora: quando il brano e' cambiato, i pezzi che mancano non si
    scaricano. OSError se un indirizzo non e' http o https, se il sito non
    risponde o dice di no, se il file, o i pezzi tutti insieme, superano
    PESO_DEI_SOTTOTITOLI, o se la traccia non serve piu'. Da chiamare fuori
    dal filo della finestra."""
    campi = {"User-Agent": "Mozilla/5.0"}
    for riga in traccia.intestazioni or intestazioni:
        nome, _due_punti, valore = str(riga).partition(":")
        if nome.strip() and nome.strip().lower() != "accept-encoding":
            campi[nome.strip()] = valore.strip()
    dati, indirizzo = _scarica_un_file_di_sottotitoli(traccia.indirizzo, campi, attesa)
    testo = dati.decode("utf-8-sig", "replace")
    if not testo.lstrip().startswith("#EXTM3U"):
        return testo
    return _pezzi_dei_sottotitoli(testo, indirizzo, campi, attesa, serve)


def _scarica_un_file_di_sottotitoli(indirizzo, campi, attesa):
    """I byte di un file di sottotitoli, o di un suo pezzo, al piu'
    PESO_DEI_SOTTOTITOLI, e il suo indirizzo vero, dopo i rimandi del sito:
    gli indirizzi dei pezzi di una playlist sono relativi a quello."""
    if urllib.parse.urlsplit(indirizzo).scheme.lower() not in ("http", "https"):
        raise OSError(f"i sottotitoli non sono in rete: {indirizzo}")
    from GBUtils import contesto_ssl

    richiesta = urllib.request.Request(indirizzo, headers=campi)  # noqa: S310 - http o https, controllato sopra
    try:
        with urllib.request.urlopen(richiesta, timeout=attesa, context=contesto_ssl()) as risposta:  # noqa: S310 - http o https, dato da yt-dlp o dalla sua playlist
            dati = risposta.read(PESO_DEI_SOTTOTITOLI + 1)
            vero = risposta.geturl() or indirizzo
    except (http.client.HTTPException, ValueError) as e:
        raise OSError(str(e)) from e
    if len(dati) > PESO_DEI_SOTTOTITOLI:
        raise OSError(f"i sottotitoli superano {PESO_DEI_SOTTOTITOLI} byte")
    return dati, vero


def _pezzi_dei_sottotitoli(playlist, indirizzo, campi, attesa, serve=None):
    """Il testo dei pezzi WebVTT della playlist HLS di sottotitoli scaricata
    da indirizzo, uno dopo l'altro, staccati da una riga vuota: libmpv li
    legge cosi', di fila, e blocchi_del_webvtt li legge come un file solo.
    Gli indirizzi dei pezzi sono relativi a quello della playlist; un pezzo
    che torna, come con EXT-X-BYTERANGE, si scarica una volta, tutto. Ne
    vanno PEZZI_INSIEME alla volta, e il peso conta tutti i pezzi insieme;
    al primo che manca, o se la traccia non serve piu', gli altri non
    partono. Misure del 15 novembre 2026 sui 100 pezzi dell'esempio di
    Apple: uno dopo l'altro 7.4 secondi, quattro alla volta 1.8, libmpv sul
    PC 2.5. I fili sono demoni, come chi li chiama: un sito che non risponde
    non trattiene MeTeOra che si chiude."""
    pezzi = list(dict.fromkeys(urllib.parse.urljoin(indirizzo, riga.strip()) for riga in playlist.splitlines() if riga.strip() and not riga.lstrip().startswith("#")))
    if not pezzi:
        raise OSError("la playlist dei sottotitoli non ha pezzi")
    if len(pezzi) > PEZZI_MASSIMI_DEI_SOTTOTITOLI:
        raise OSError(f"i sottotitoli hanno piu' di {PEZZI_MASSIMI_DEI_SOTTOTITOLI} pezzi")
    testi = [None] * len(pezzi)
    prossimi = iter(enumerate(pezzi))
    errori, peso = [], [0]
    blocco = threading.Lock()

    def lavora():
        while True:
            with blocco:
                posto, pezzo = (None, None) if errori else next(prossimi, (None, None))
            if pezzo is None:
                return
            try:
                if serve is not None and not serve():
                    raise OSError("i sottotitoli non servono piu'")
                dati = _scarica_un_file_di_sottotitoli(pezzo, campi, attesa)[0]
                with blocco:
                    peso[0] += len(dati)
                    if peso[0] > PESO_DEI_SOTTOTITOLI:
                        raise OSError(f"i sottotitoli superano {PESO_DEI_SOTTOTITOLI} byte")
                testi[posto] = dati.decode("utf-8-sig", "replace")
            except Exception as e:  # noqa: BLE001 - va a chi aspetta i pezzi, che la rilancia
                with blocco:
                    errori.append(e)
                return

    fili = [threading.Thread(target=lavora, name="MeTeOra, pezzi dei sottotitoli", daemon=True) for _volta in range(min(PEZZI_INSIEME, len(pezzi)))]
    for filo in fili:
        filo.start()
    for filo in fili:
        filo.join()
    if errori:
        raise errori[0]
    return "\n\n".join(testi)


def _secondi_del_cue(tempo):
    """I secondi di un tempo del WebVTT, come 01:02:03.450 o 02:03.450."""
    *sopra, secondi = tempo.replace(",", ".").split(":")
    ore, minuti = ([0] + [int(parte) for parte in sopra])[-2:]
    return ore * 3600 + minuti * 60 + float(secondi)


def blocchi_del_webvtt(testo):
    """I blocchi di un WebVTT, [(inizio, fine, testo)] in ordine di inizio,
    con la loro fine vera, come quelli del karaoke: sono i sottotitoli dei
    siti che MeTeOra legge seguendo la posizione dello speaker Cast (Gabriele,
    15 novembre 2026). Il testo e' quello che libmpv da' sul PC: senza i tag
    fra minore e maggiore, compresi i tempi delle parole, e con le entita'
    come &amp; scritte per esteso; le righe restano, senza quelle vuote, con
    gli spazi in fila ridotti a uno. Un cue finisce alla prima riga vuota, o
    alla riga dei tempi di quello dopo; YouTube scrive righe con un solo
    spazio dentro il cue, che non lo chiudono. I cue senza testo, e quelli
    piu' corti di DURATA_MINIMA_DEL_CUE, restano fuori. Come in libmpv, un
    cue uguale in tutto a un altro, inizio, fine e testo, conta una volta: e'
    quello a cavallo di due pezzi di una playlist HLS, che li ha tutti e due;
    e X-TIMESTAMP-MAP, l'intestazione dei pezzi, non sposta i tempi (misura
    del 15 novembre 2026: libmpv dice un pezzo con MPEGTS di 20 secondi ai
    tempi scritti)."""
    blocchi = []
    tempi, righe = None, []

    def chiudi():
        if tempi is None:
            return
        scritte = [" ".join(html.unescape(_TAG_DEL_CUE.sub("", riga)).split()) for riga in righe]
        scritto = "\n".join(riga for riga in scritte if riga)
        if scritto and tempi[1] - tempi[0] >= DURATA_MINIMA_DEL_CUE:
            blocchi.append((tempi[0], tempi[1], scritto))

    for riga in (testo or "").lstrip("\ufeff").splitlines():
        trovati = _TEMPI_DEL_CUE.match(riga)
        if trovati:
            chiudi()
            tempi, righe = (_secondi_del_cue(trovati.group(1)), _secondi_del_cue(trovati.group(2))), []
        elif not riga:
            chiudi()
            tempi, righe = None, []
        elif tempi is not None:
            righe.append(riga)
    chiudi()
    return sorted(dict.fromkeys(blocchi), key=lambda blocco: blocco[0])


def _titolo(info):
    """Il titolo di un brano; di una diretta senza la data e l'ora che yt-dlp
    gli aggiunge, come Rai Radio 2 invece di Rai Radio 2 2026-11-10 15:38 (3.3.1)."""
    if info.get("is_live") and info.get("fulltitle"):
        return info["fulltitle"]
    return info.get("title")


# Il titolo che yt-dlp da' ai capitoli che il sito non chiama, come <Untitled
# Chapter 1>: non e' del sito, e il capitolo si dice con il solo numero e il
# tempo (Gabriele, 15 novembre 2026).
_CAPITOLO_SENZA_TITOLO = re.compile(r"<Untitled Chapter \d+>")


def _titolo_del_capitolo(titolo):
    titolo = str(titolo or "").strip()
    return "" if _CAPITOLO_SENZA_TITOLO.fullmatch(titolo) else titolo


def scheda_dell_info(info):
    """La scheda di un brano di un sito per lo schedario, come quelle dei
    file: durata, tag e capitoli, senza dimensione e data. I capitoli sono
    quelli che yt-dlp legge dal sito (3.2.0), come quelli dei video di
    YouTube: si tengono da due in su, come quelli dei tag, perche' un capitolo
    solo non e' una divisione, e senza il titolo segnaposto di yt-dlp
    (Gabriele, 15 novembre 2026)."""
    anno = info.get("release_year") or str(info.get("upload_date") or "")[:4]
    tag = {"titolo": info.get("track") or _titolo(info), "autore": info.get("artist") or info.get("creator") or info.get("uploader") or info.get("channel"),
        "album": info.get("album"), "genere": info.get("genre"), "anno": int(anno) if str(anno).isascii() and str(anno).isdigit() else None}
    scheda = {"dim": None, "mod": None, "durata": _durata(info.get("duration")), "tag": {k: str(v) if k != "anno" else v for k, v in tag.items() if v},
        "sottobrani": None, "durate_sid": None, "indirizzo": True}
    capitoli = sorted([float(c["start_time"]), _titolo_del_capitolo(c.get("title"))] for c in info.get("chapters") or []
        if isinstance(c, dict) and isinstance(c.get("start_time"), (int, float)))
    if len(capitoli) > 1:
        scheda["capitoli"] = capitoli
    return scheda


def scheda_della_voce(titolo, durata):
    """La scheda di un brano di una playlist di un sito prima di aprirlo:
    il titolo e la durata che la playlist dice, quando li dice."""
    return {"dim": None, "mod": None, "durata": _durata(durata), "tag": {"titolo": titolo} if titolo else {}, "sottobrani": None, "durate_sid": None,
        "indirizzo": True}


def _voci(info):
    """Le voci di una playlist: (indirizzo, titolo, durata), senza le
    sottoplaylist, come le schede di un canale."""
    voci = []
    for voce in info.get("entries") or []:
        if not isinstance(voce, dict) or voce.get("_type") == "playlist":
            continue
        indirizzo = voce.get("webpage_url") or voce.get("url")
        if not formati.e_indirizzo(indirizzo or ""):
            continue
        voci.append((indirizzo, voce.get("title") or indirizzo, _durata(voce.get("duration"))))
    return voci


def _pagina(indirizzo, info):
    if info.get("_type") == "playlist":
        return Pagina(indirizzo, info.get("title") or sito(indirizzo), voci=_voci(info))
    return Pagina(indirizzo, _titolo(info) or sito(indirizzo), _durata(info.get("duration")), scheda_dell_info(info), flusso_dell_info(info))


# I flussi trovati: indirizzo -> (Flusso, scadenza in monotonic, con il video).
_flussi = {}
_flussi_blocco = threading.Lock()


def _scadenza(flusso, adesso):
    scadenza = adesso + FLUSSO_VALIDO
    trovata = _SCADENZA.search(flusso.indirizzo)
    if trovata:
        scadenza = min(scadenza, adesso + int(trovata.group(1)) - time.time() - SCARTO_DELLA_SCADENZA)
    return scadenza


def _tieni(indirizzo, video, flusso):
    adesso = time.monotonic()
    with _flussi_blocco:
        _flussi[indirizzo] = (flusso, _scadenza(flusso, adesso), video)


def video_tenuto(indirizzo):
    """Vero se il flusso tenuto per l'indirizzo, anche scaduto, era stato
    chiesto con il video: chi lo rinnova lo chiede allo stesso modo
    (revisione dell'unione, 15 novembre 2026)."""
    with _flussi_blocco:
        tenuto = _flussi.get(indirizzo)
    return bool(tenuto is not None and tenuto[2])


# Gli indirizzi che libmpv apre da se', senza yt-dlp, anche senza l'estensione
# di un formato: le radio di radio-browser, che sono dirette, e gli indirizzi
# dei file M3U e PLS importati (3.3.0). indirizzo -> dal vivo. Li mette chi
# li suona, prima di chiederne il flusso.
_diretti = {}


def metti_il_diretto(indirizzo, dal_vivo=False):
    _diretti[indirizzo] = dal_vivo


def e_una_radio(indirizzo):
    """Vero per un indirizzo messo come diretta, cioe' per una radio."""
    return _diretti.get(indirizzo, False)


def pronto(indirizzo, video=None):
    """Il Flusso dell'indirizzo se c'e' e vale ancora, chiesto con il video o
    senza come dice video, o in un modo qualunque con None, come lo chiede il
    motore; None se va chiesto a yt-dlp. Un indirizzo diretto e' sempre pronto."""
    if indirizzo in _diretti:
        return Flusso(indirizzo, dal_vivo=_diretti[indirizzo])
    if diretto(indirizzo):
        return Flusso(indirizzo)
    with _flussi_blocco:
        tenuto = _flussi.get(indirizzo)
    if tenuto is None or tenuto[1] <= time.monotonic() or (video is not None and tenuto[2] != video):
        return None
    return tenuto[0]


def dimentica(indirizzo):
    """Il flusso dell'indirizzo non si apre: la prossima volta si richiede."""
    with _flussi_blocco:
        _flussi.pop(indirizzo, None)


# Il flusso rifiutato (Gabriele, 3 dicembre 2026, 3.30.2). A volte YouTube da'
# a yt-dlp un flusso che poi rifiuta con il 403 di HTTP, e lo rifiuta ogni
# volta che lo si chiede; un flusso nuovo, chiesto di nuovo a yt-dlp, di
# solito si apre. Misure del 3 dicembre 2026, con yt-dlp 2026.11.23, l'ultimo,
# e il client TVHTML5: 9 flussi rifiutati su 15 alle 18:58, nessuno su 9 alle
# 19:05. Libmpv, con un flusso rifiutato, dava errore, e la ripresa all'avvio
# del brano dell'ultima volta falliva. Cosi' un flusso dei server di YouTube,
# googlevideo.com, si prova appena yt-dlp lo da', chiedendone il primo byte;
# se arriva il 403, si chiede a yt-dlp un flusso nuovo, fino a
# RICHIESTE_DEL_FLUSSO_RIFIUTATO volte. Gli altri siti non si provano: non
# l'hanno mai fatto, e la prova costa una connessione.
RICHIESTE_DEL_FLUSSO_RIFIUTATO = 3
ATTESA_DELLA_PROVA_DEL_FLUSSO = 5.0
# Chiamata senza argomenti a ogni flusso rifiutato, se c'e', dal filo che
# chiede il flusso: la finestra conta i rifiuti per le statistiche, anche
# l'ultimo, dopo il quale non si richiede piu' niente, e anche nelle richieste
# del brano seguente, della ripresa e dello speaker.
al_rifiuto = None


def _da_provare(indirizzo):
    """Vero per un flusso dei server di YouTube, che si prova prima di darlo."""
    parti = urllib.parse.urlsplit(indirizzo)
    nome = (parti.hostname or "").lower()
    return parti.scheme.lower() == "https" and (nome == "googlevideo.com" or nome.endswith(".googlevideo.com"))


def _rifiutato(flusso, attesa=ATTESA_DELLA_PROVA_DEL_FLUSSO):
    """Vero se YouTube rifiuta il flusso con il 403: se ne chiede il primo
    byte, con le intestazioni HTTP date da yt-dlp, per l'indirizzo e per le
    tracce audio a parte. Un errore di rete, o un'altra risposta, non e' un
    rifiuto: il flusso va a libmpv, come prima della 3.30.2."""
    campi = {}
    for riga in flusso.intestazioni:
        nome, _due_punti, valore = str(riga).partition(":")
        if nome.strip():
            campi[nome.strip()] = valore.strip()
    from GBUtils import contesto_ssl

    campi["Range"] = "bytes=0-0"
    for indirizzo in (flusso.indirizzo, *flusso.audio):
        if not _da_provare(indirizzo):
            continue
        richiesta = urllib.request.Request(indirizzo, headers=campi)  # noqa: S310 - https, controllato da _da_provare
        try:
            with urllib.request.urlopen(richiesta, timeout=attesa, context=contesto_ssl()) as risposta:  # noqa: S310 - https dei server di YouTube
                risposta.read(1)
        except urllib.error.HTTPError as e:
            e.close()
            if e.code == 403:
                return True
        except (OSError, http.client.HTTPException, ValueError):
            pass
    return False


def _pagina_provata(indirizzo, argomenti):
    """La Pagina che yt-dlp da' per gli argomenti, con un flusso che YouTube
    non rifiuta: se lo rifiuta, si richiede, fino a
    RICHIESTE_DEL_FLUSSO_RIFIUTATO volte. ErroreIndirizzo se li rifiuta tutti."""
    volte = 1 + RICHIESTE_DEL_FLUSSO_RIFIUTATO
    for _volta in range(volte):
        pagina = _pagina(indirizzo, _esegui(argomenti))
        if pagina.flusso is None or not _rifiutato(pagina.flusso):
            return pagina
        if al_rifiuto is not None:
            al_rifiuto()
    raise ErroreIndirizzo(_("YouTube ha rifiutato il flusso {volte} volte di fila; riprova fra poco").format(volte=volte))


def esplora(indirizzo, video=False):
    """Che cosa c'e' a un indirizzo, la prima volta che si apre: un brano, con
    il flusso pronto, o una playlist con le sue voci. ErroreIndirizzo se non
    si apre. Da chiamare fuori dal filo della finestra."""
    if diretto(indirizzo):
        nome = os.path.basename(urllib.parse.unquote(urllib.parse.urlsplit(indirizzo).path)) or sito(indirizzo)
        return Pagina(indirizzo, nome, flusso=Flusso(indirizzo))
    pagina = _pagina_provata(indirizzo, ["--flat-playlist", "-f", FORMATO_VIDEO if video else FORMATO_AUDIO, indirizzo])
    if pagina.flusso is not None:
        _tieni(indirizzo, video, pagina.flusso)
    return pagina


def risolvi(indirizzo, video=False):
    """La Pagina di un brano, con il flusso: quello tenuto, se vale ancora,
    altrimenti chiesto a yt-dlp. Senza la scheda se il flusso era tenuto.
    ErroreIndirizzo se non si apre o se e' una playlist."""
    flusso = pronto(indirizzo, video)
    if flusso is not None:
        return Pagina(indirizzo, None, flusso=flusso)
    pagina = _pagina_provata(indirizzo, ["--no-playlist", "-f", FORMATO_VIDEO if video else FORMATO_AUDIO, indirizzo])
    if pagina.flusso is None:
        raise ErroreIndirizzo(_("è una playlist, non un brano"))
    _tieni(indirizzo, video, pagina.flusso)
    return pagina


# L'installazione e l'aggiornamento.


def _scarica(url, avanza=None):
    import midi

    return midi._scarica(url, avanza)


def ultima_versione():
    """Il nome dell'ultima versione di yt-dlp, dall'indirizzo a cui porta la
    sua release ultima: senza le API di GitHub, che hanno un limite."""
    from GBUtils import contesto_ssl

    richiesta = urllib.request.Request(YTDLP_ULTIMA, method="HEAD", headers={"User-Agent": "MeTeOra"})
    with urllib.request.urlopen(richiesta, timeout=30, context=contesto_ssl()) as risposta:  # noqa: S310 - indirizzo https fisso
        versione = risposta.geturl().rstrip("/").rsplit("/", 1)[-1]
    if not re.fullmatch(r"[0-9][0-9.]*", versione):
        raise OSError(_("GitHub non dice l'ultima versione di yt-dlp"))
    return versione


def _impronte(testo):
    """nome -> impronta, dal file SHA2-256SUMS."""
    impronte = {}
    for riga in testo.splitlines():
        parti = riga.split()
        if len(parti) == 2:
            impronte[parti[1].lstrip("*")] = parti[0].lower()
    return impronte


# Un'installazione di yt-dlp alla volta: l'aggiornamento di ogni giorno e
# quella chiesta a mano lavorano sulla stessa cartella .nuova (3.31.83,
# rilievo R88).
_INSTALLAZIONE = threading.Lock()


def installa_ytdlp(versione=None, avanza=None):
    """Scarica yt-dlp, l'ultima versione o quella data, ne controlla
    l'impronta e lo mette nella sua cartella al posto di quello di prima,
    quando nessuna chiamata e' in corso. Torna la versione; OSError se non
    riesce."""
    global _aggiornamento_in_corso
    versione = versione or ultima_versione()
    base = YTDLP_RELEASE.format(versione=versione)
    attesa = _impronte(_scarica(base + YTDLP_IMPRONTE).decode("utf-8", "replace")).get(YTDLP_ZIP)
    if not attesa:
        raise OSError(_("la release {versione} di yt-dlp non ha l'impronta di {nome}").format(versione=versione, nome=YTDLP_ZIP))
    dati = _scarica(base + YTDLP_ZIP, avanza)
    if hashlib.sha256(dati).hexdigest() != attesa:
        raise OSError(_("lo zip di yt-dlp scaricato non è quello atteso"))
    with _INSTALLAZIONE:
        _metti_ytdlp(dati, versione)
    return versione


def _metti_ytdlp(dati, versione):
    """Lo zip di yt-dlp nella sua cartella, al posto di quello di prima,
    quando nessuna chiamata e' in corso. Se la cartella nuova non va al suo
    posto, per esempio perche' l'antivirus tiene aperto un file appena
    estratto, torna quella di prima e la nuova si toglie: prima yt-dlp
    spariva, e andava reinstallato a mano (3.31.83, rilievo R88)."""
    global _aggiornamento_in_corso
    cartella = cartella_di_ytdlp()
    nuova, vecchia = cartella + ".nuova", cartella + ".vecchia"
    shutil.rmtree(nuova, ignore_errors=True)
    with zipfile.ZipFile(io.BytesIO(dati)) as archivio:
        archivio.extractall(nuova)
    if not os.path.isfile(os.path.join(nuova, "yt-dlp.exe")):
        shutil.rmtree(nuova, ignore_errors=True)
        raise OSError(_("nello zip di yt-dlp manca yt-dlp.exe"))
    with open(os.path.join(nuova, "versione.txt"), "w", encoding="utf-8") as f:
        f.write(versione)
    with _stato:
        _aggiornamento_in_corso = True
        try:
            fine = time.monotonic() + ATTESA
            while _processi and time.monotonic() < fine:
                _stato.wait(fine - time.monotonic())
            shutil.rmtree(vecchia, ignore_errors=True)
            spostata = os.path.isdir(cartella)
            if spostata:
                os.replace(cartella, vecchia)
            try:
                os.replace(nuova, cartella)
            except OSError:
                if spostata:
                    with contextlib.suppress(OSError):
                        os.replace(vecchia, cartella)
                shutil.rmtree(nuova, ignore_errors=True)
                raise
        finally:
            _aggiornamento_in_corso = False
            _stato.notify_all()
    shutil.rmtree(vecchia, ignore_errors=True)


def togli_ytdlp():
    with _stato:
        if _processi or _aggiornamento_in_corso:
            raise OSError(_("yt-dlp è al lavoro: si toglie fra poco"))
        shutil.rmtree(cartella_di_ytdlp())


def aggiorna_ytdlp(avanza=None):
    """L'aggiornamento di ogni giorno: la versione nuova installata, o None
    se quella che c'e' e' gia' l'ultima. OSError se non riesce."""
    versione = ultima_versione()
    if versione == versione_di_ytdlp():
        return None
    return installa_ytdlp(versione, avanza)


def installa_quickjs(avanza=None):
    dati = _scarica(QUICKJS_URL, avanza)
    if hashlib.sha256(dati).hexdigest() != QUICKJS_SHA256:
        raise OSError(_("QuickJS scaricato non è quello atteso"))
    os.makedirs(cartella_di_quickjs(), exist_ok=True)
    parziale = eseguibile_di_quickjs() + ".parziale"
    try:
        with open(parziale, "wb") as f:
            f.write(dati)
        os.replace(parziale, eseguibile_di_quickjs())
    except OSError:
        # qjs.exe in uso, o il disco pieno: il .parziale non resta sul disco
        # (3.31.83, rilievo R88).
        with contextlib.suppress(OSError):
            os.remove(parziale)
        raise


def togli_quickjs():
    with _stato:
        if _processi:
            raise OSError(_("yt-dlp lo sta usando: si toglie fra poco"))
        os.remove(eseguibile_di_quickjs())
    with contextlib.suppress(OSError):
        os.rmdir(cartella_di_quickjs())
