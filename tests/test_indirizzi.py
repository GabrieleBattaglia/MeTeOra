# MeTeOra, le prove degli indirizzi in rete: yt-dlp finto, niente rete.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 10/11/2026, 3.5.1: gli appunti con un indirizzo senza https://. Nella 3.9.0 la ricerca dei contenuti, i dieci secondi e i cento Indirizzi. Nella 3.10.0 la ricerca a pagine e Mostra altri risultati. Nella 3.26.9 il pezzo dei formati. Nella 3.26.14 i blocchi del WebVTT, lo scaricamento dei sottotitoli, anche a pezzi, e i capitoli senza segnaposto. Nella 3.30.2 il flusso rifiutato da YouTube, provato e richiesto. Nella 3.30.3 la ripresa di un indirizzo che non si apre, in pausa. Nella 3.31.4 Maiuscolo con H sul segnalibro di un indirizzo. Nella 3.31.32 il salvataggio dello schedario in disparte.
# 05/11/2026: nasce con la 3.2.0, tappa 19 b del piano, issue 40. Nella 3.4.0 le prove dei Preferiti in rete (issue 41).

import datetime
import hashlib
import io
import json
import os
import subprocess
import types
import zipfile

import pytest

import componenti
import filtro
import formati
import impostazioni
import indirizzi
import motore
import pulizia
import statistiche
from playlist import Archivio, Brano, Playlist
from schedario import Schedario

# La chiamata vera di yt-dlp, presa prima che il conftest la sostituisca, e
# la prova vera del flusso (3.30.2).
_ESEGUI_VERO = indirizzi._esegui
_RIFIUTATO_VERO = indirizzi._rifiutato
YOUTUBE = "https://www.youtube.com/watch?v=jNQXAC9IVRw"
GOOGLEVIDEO = "https://rr2.googlevideo.com/videoplayback?expire=9999999999&id=1"
INFO_YOUTUBE = {"title": "Me at the zoo", "duration": 19, "uploader": "jawed", "upload_date": "20050424", "url": GOOGLEVIDEO, "protocol": "https",
    "http_headers": {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64), di prova", "Accept": "text/html,*/*;q=0.8"},
    "chapters": [{"start_time": 0, "title": "Intro", "end_time": 5}, {"start_time": 5.5, "title": "The cool thing", "end_time": 17}]}
VIDEO = {"title": "Un video", "duration": 30, "requested_formats": [
    {"format_id": "395", "url": "https://video.example/v.mp4", "protocol": "https", "http_headers": {"Accept": "*/*"}},
    {"format_id": "251", "url": "https://video.example/a.webm", "protocol": "https"}]}
MIXCLOUD = {"title": "Cryptkeeper", "duration": 3723, "protocol": "http_dash_segments", "url": "https://aod.example/manifest.mpd",
    "manifest_url": "https://aod.example/manifest.mpd", "fragments": [{"url": "https://aod.example/init.mp4"}], "artist": "Vari", "release_year": 2017}
ALBUM = "https://blazo.bandcamp.com/album/jazz-format-mixtape-vol-1"
INFO_ALBUM = {"_type": "playlist", "title": "Jazz Format Mixtape vol.1", "entries": [
    {"_type": "url", "url": "https://blazo.bandcamp.com/track/intro", "title": "Intro"},
    {"_type": "url", "url": "https://blazo.bandcamp.com/track/due", "title": "Due", "duration": 120.5},
    {"_type": "playlist", "url": "https://blazo.bandcamp.com/annidata", "title": "Annidata"},
    {"_type": "url", "url": "senza-schema", "title": "Rotta"}]}
INFO_INTRO = {"title": "Intro", "duration": 60, "url": "https://t4.bcbits.com/stream/intro.mp3", "protocol": "https"}
INFO_DUE = {"title": "Due", "duration": 120.5, "url": "https://t4.bcbits.com/stream/due.mp3", "protocol": "https"}


def _risposte(monkeypatch, tabella, chiamate=None):
    """yt-dlp finto: risponde con l'info della tabella per l'indirizzo, che e'
    l'ultimo argomento, o con l'errore se la voce e' un testo."""
    def esegui(argomenti, attesa=indirizzi.ATTESA):
        if chiamate is not None:
            chiamate.append(list(argomenti))
        risposta = tabella[argomenti[-1]]
        if isinstance(risposta, str):
            raise indirizzi.ErroreIndirizzo(risposta)
        return json.loads(json.dumps(risposta))

    monkeypatch.setattr(indirizzi, "_esegui", esegui)


# Gli indirizzi, senza finestra.


def test_gli_indirizzi_non_hanno_l_estensione_di_un_formato():
    assert formati.e_indirizzo("https://x.it/a.mid") and formati.e_indirizzo("HTTP://x.it") and not formati.e_indirizzo(r"C:\a.mp3")
    assert not formati.e_indirizzo(None) and not formati.e_indirizzo("ftp://x.it/a.mp3")
    assert formati.estensione("https://x.it/a.mid") == "" and not formati.e_midi("https://x.it/a.mid") and not formati.supportato("https://x.it/a.mp3")
    assert formati.estensione(r"C:\a.MID") == ".mid"


def test_l_indirizzo_degli_appunti_e_quello_scritto():
    assert indirizzi.dagli_appunti("guarda qui: <https://www.raiplaysound.it/audio/x.html> bello") == "https://www.raiplaysound.it/audio/x.html"
    assert indirizzi.dagli_appunti("niente di utile") is None and indirizzi.dagli_appunti("") is None and indirizzi.dagli_appunti(None) is None
    assert indirizzi.dagli_appunti("https://") is None
    # Senza https:// (3.5.1, dal collaudo): il sito con www. o con una barra
    # dopo; non il nome di un file, un numero di versione o un percorso.
    assert indirizzi.dagli_appunti("www.raiplaysound.it/radio2") == "https://www.raiplaysound.it/radio2"
    assert indirizzi.dagli_appunti("raiplaysound.it/radio2") == "https://raiplaysound.it/radio2"
    assert indirizzi.dagli_appunti("(www.raiplaysound.it)") == "https://www.raiplaysound.it"
    assert indirizzi.dagli_appunti("www.b.it e poi https://a.it/x") == "https://a.it/x"
    for testo in ("brano.mp3", "raiplaysound.it", "3.5.1", "1.5/2", r"C:\Musica\brano.mp3", "e.g.", "ecc."):
        assert indirizzi.dagli_appunti(testo) is None, testo
    assert indirizzi.indirizzo_scritto("www.youtube.com/watch?v=1") == "https://www.youtube.com/watch?v=1"
    assert indirizzi.indirizzo_scritto("  http://radio.example:8000/flusso ") == "http://radio.example:8000/flusso"
    assert indirizzi.indirizzo_scritto("una frase con spazi") is None and indirizzi.indirizzo_scritto("parola") is None
    assert indirizzi.sito("https://www.youtube.com/watch?v=1") == "youtube.com" and indirizzi.sito("https://blazo.bandcamp.com/album/x") == "blazo.bandcamp.com"


def test_un_indirizzo_diretto_non_chiama_yt_dlp(monkeypatch):
    assert indirizzi.diretto("https://archive.org/download/x/Brano%201.mp3") and indirizzi.diretto("https://x.it/live/index.m3u8")
    assert not indirizzi.diretto(YOUTUBE) and not indirizzi.diretto("https://www.raiplaysound.it/audio/x.html")
    pagina = indirizzi.esplora("https://archive.org/download/x/Brano%201.mp3")
    assert not pagina.playlist and pagina.titolo == "Brano 1.mp3" and pagina.flusso.indirizzo == "https://archive.org/download/x/Brano%201.mp3"
    assert indirizzi.pronto("https://archive.org/download/x/Brano%201.mp3").indirizzo.endswith("Brano%201.mp3")


def test_il_motivo_di_yt_dlp():
    assert indirizzi._motivo("WARNING: qualcosa\nERROR: [IlPost] 1-avis: Unable to extract metadata; please report this issue on  https://github.com/x") == (
        "Unable to extract metadata")
    assert indirizzi._motivo("ERROR: Unsupported URL: https://example.com/") == "yt-dlp non conosce questo sito"
    assert indirizzi._motivo("ERROR: [youtube] abc: Video unavailable. This video is private.") == "Video unavailable. This video is private"
    assert indirizzi._motivo("") == "yt-dlp non ha detto perché"
    # La pagina che non c'e', come quella del collaudo della 3.2.0.
    assert indirizzi._motivo("ERROR: [generic] audio: Unable to download webpage: HTTP Error 404: Not Found (caused by <HTTPError 404: Not Found>)") == (
        "la pagina non c'è: l'indirizzo è sbagliato, o il sito l'ha tolta")
    assert indirizzi._motivo("ERROR: [x] y: HTTP Error 403: Forbidden") == "il sito non lascia aprire la pagina"


def test_il_flusso_e_la_scheda_di_un_brano():
    flusso = indirizzi.flusso_dell_info(INFO_YOUTUBE)
    assert flusso.indirizzo == GOOGLEVIDEO and flusso.audio == ()
    # Le virgole delle intestazioni restano dentro la loro riga.
    assert flusso.intestazioni == ("User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64), di prova", "Accept: text/html,*/*;q=0.8")
    scheda = indirizzi.scheda_dell_info(INFO_YOUTUBE)
    assert scheda["durata"] == 19.0 and scheda["tag"] == {"titolo": "Me at the zoo", "autore": "jawed", "anno": 2005} and scheda["indirizzo"]
    assert scheda["capitoli"] == [[0.0, "Intro"], [5.5, "The cool thing"]] and scheda["dim"] is None
    video = indirizzi.flusso_dell_info(VIDEO)
    assert video.indirizzo == "https://video.example/v.mp4" and video.audio == ("https://video.example/a.webm",) and video.intestazioni == ("Accept: */*",)
    mixcloud = indirizzi.flusso_dell_info(MIXCLOUD)
    assert mixcloud.indirizzo == "https://aod.example/manifest.mpd"
    assert indirizzi.scheda_dell_info(MIXCLOUD)["tag"] == {"titolo": "Cryptkeeper", "autore": "Vari", "anno": 2017} and "capitoli" not in indirizzi.scheda_dell_info(MIXCLOUD)
    with pytest.raises(indirizzi.ErroreIndirizzo):
        indirizzi.flusso_dell_info({"title": "senza flusso"})
    # Una diretta ha il titolo senza la data e l'ora di yt-dlp (3.3.1).
    diretta = {"title": "Rai Radio 2 2026-11-10 15:38", "fulltitle": "Rai Radio 2", "is_live": True, "url": "https://x/live.m3u8"}
    assert indirizzi._pagina("https://www.raiplaysound.it/radio2", diretta).titolo == "Rai Radio 2"
    assert indirizzi.scheda_dell_info(diretta)["tag"]["titolo"] == "Rai Radio 2"
    assert indirizzi._pagina(YOUTUBE, {**INFO_YOUTUBE, "fulltitle": "altro"}).titolo == "Me at the zoo"


def test_il_pezzo_delle_richieste_dei_formati():
    # 15 novembre 2026: yt-dlp dice in http_chunk_size a che pezzi chiedere
    # il flusso di YouTube, che a una richiesta aperta risponde a 26 KB/s; il
    # motore lo passa a libmpv come curl-max-request-size.
    a_pezzi = {**INFO_YOUTUBE, "downloader_options": {"http_chunk_size": 10485760}}
    assert indirizzi.flusso_dell_info(a_pezzi).pezzo == 10485760
    assert indirizzi.flusso_dell_info(INFO_YOUTUBE).pezzo is None and indirizzi.flusso_dell_info(MIXCLOUD).pezzo is None
    # Con il video e l'audio a parte vale il piu' piccolo, come nello script ytdl_hook di mpv.
    video = {**VIDEO, "requested_formats": [{**VIDEO["requested_formats"][0], "downloader_options": {"http_chunk_size": 10485760}},
        {**VIDEO["requested_formats"][1], "downloader_options": {"http_chunk_size": 5242880}}]}
    assert indirizzi.flusso_dell_info(video).pezzo == 5242880
    assert indirizzi.pezzo_dei_formati([{"downloader_options": {"http_chunk_size": True}}, {"downloader_options": None}, {}, {"downloader_options": {"http_chunk_size": -1}}]) is None
    # Gli indirizzi diretti e le radio non ne hanno.
    indirizzi.metti_il_diretto("http://radio.example/flusso", dal_vivo=True)
    assert indirizzi.pronto("https://archive.org/download/x/a.mp3").pezzo is None and indirizzi.pronto("http://radio.example/flusso").pezzo is None


def test_esplora_una_playlist_e_risolve_le_sue_voci(monkeypatch):
    chiamate = []
    _risposte(monkeypatch, {ALBUM: INFO_ALBUM, "https://blazo.bandcamp.com/track/intro": INFO_INTRO}, chiamate)
    pagina = indirizzi.esplora(ALBUM)
    assert pagina.playlist and pagina.titolo == "Jazz Format Mixtape vol.1"
    # Le sottoplaylist e le voci senza indirizzo restano fuori.
    assert pagina.voci == [("https://blazo.bandcamp.com/track/intro", "Intro", None), ("https://blazo.bandcamp.com/track/due", "Due", 120.5)]
    assert chiamate == [["--flat-playlist", "-f", indirizzi.FORMATO_AUDIO, ALBUM]]
    brano = indirizzi.risolvi("https://blazo.bandcamp.com/track/intro")
    assert brano.flusso.indirizzo == "https://t4.bcbits.com/stream/intro.mp3" and brano.scheda["durata"] == 60.0
    assert chiamate[-1] == ["--no-playlist", "-f", indirizzi.FORMATO_AUDIO, "https://blazo.bandcamp.com/track/intro"]
    # Il flusso trovato si tiene: la seconda volta yt-dlp non si chiama.
    di_nuovo = indirizzi.risolvi("https://blazo.bandcamp.com/track/intro")
    assert di_nuovo.flusso is brano.flusso and di_nuovo.scheda is None and len(chiamate) == 2
    with pytest.raises(indirizzi.ErroreIndirizzo, match="playlist"):
        indirizzi.risolvi(ALBUM)


def test_i_flussi_tenuti_valgono_con_il_video_giusto_e_scadono(monkeypatch):
    _risposte(monkeypatch, {YOUTUBE: INFO_YOUTUBE})
    pagina = indirizzi.esplora(YOUTUBE)
    assert indirizzi.pronto(YOUTUBE) is pagina.flusso and indirizzi.pronto(YOUTUBE, False) is pagina.flusso
    # Chiesto senza video, non vale per il video acceso.
    assert indirizzi.pronto(YOUTUBE, True) is None
    indirizzi.dimentica(YOUTUBE)
    assert indirizzi.pronto(YOUTUBE) is None
    # La scadenza scritta nell'indirizzo, se viene prima, vince.
    adesso = 1000.0
    scade = indirizzi.Flusso(f"https://x.it/v?expire={int(indirizzi.time.time()) + 600}")
    assert adesso + 500 < indirizzi._scadenza(scade, adesso) < adesso + 600
    assert indirizzi._scadenza(indirizzi.Flusso("https://x.it/v"), adesso) == adesso + indirizzi.FLUSSO_VALIDO
    monkeypatch.setattr(indirizzi.time, "monotonic", lambda: 0.0)
    indirizzi._tieni(YOUTUBE, False, pagina.flusso)
    monkeypatch.setattr(indirizzi.time, "monotonic", lambda: indirizzi.FLUSSO_VALIDO + 1)
    assert indirizzi.pronto(YOUTUBE) is None


def test_il_flusso_rifiutato_da_youtube_si_richiede(monkeypatch):
    # Gabriele, 3 dicembre 2026 (3.30.2): YouTube a volte rifiuta con il 403
    # il flusso che ha dato a yt-dlp; uno nuovo di solito si apre.
    chiamate, provati, rifiuti = [], [], []
    _risposte(monkeypatch, {YOUTUBE: INFO_YOUTUBE, ALBUM: INFO_ALBUM}, chiamate)
    esiti = iter([True, True, False])
    monkeypatch.setattr(indirizzi, "_rifiutato", lambda flusso: provati.append(flusso.indirizzo) or next(esiti))
    monkeypatch.setattr(indirizzi, "al_rifiuto", lambda: rifiuti.append(1))
    pagina = indirizzi.risolvi(YOUTUBE)
    assert pagina.flusso.indirizzo == GOOGLEVIDEO and pagina.titolo == "Me at the zoo" and indirizzi.pronto(YOUTUBE) is pagina.flusso
    assert len(chiamate) == 3 and provati == [GOOGLEVIDEO] * 3 and len(rifiuti) == 2
    # Il flusso tenuto non si riprova.
    indirizzi.risolvi(YOUTUBE)
    assert len(provati) == 3 and len(chiamate) == 3
    # Rifiutato ogni volta: dopo le richieste nuove, l'errore, e niente si tiene.
    indirizzi.dimentica(YOUTUBE)
    monkeypatch.setattr(indirizzi, "_rifiutato", lambda flusso: True)
    with pytest.raises(indirizzi.ErroreIndirizzo, match=r"^YouTube ha rifiutato il flusso 4 volte di fila; riprova fra poco$"):
        indirizzi.esplora(YOUTUBE)
    assert len(chiamate) == 3 + 1 + indirizzi.RICHIESTE_DEL_FLUSSO_RIFIUTATO and indirizzi.pronto(YOUTUBE) is None and len(rifiuti) == 6
    # Una playlist non ha flusso, e non si prova; senza chi conta, i rifiuti non si contano.
    monkeypatch.setattr(indirizzi, "_rifiutato", lambda flusso: pytest.fail("una playlist non si prova"))
    assert indirizzi.esplora(ALBUM).playlist
    monkeypatch.setattr(indirizzi, "_rifiutato", lambda flusso: True)
    monkeypatch.setattr(indirizzi, "al_rifiuto", None)
    with pytest.raises(indirizzi.ErroreIndirizzo):
        indirizzi.risolvi(YOUTUBE)


def test_la_prova_del_flusso_chiede_il_primo_byte_a_youtube(monkeypatch):
    import urllib.error

    audio = "https://rr5.googlevideo.com/videoplayback?itag=251"
    chieste, stati = [], {}

    def apri(richiesta, timeout=None, context=None):
        chieste.append((richiesta.full_url, dict(richiesta.header_items()), timeout))
        stato = stati.get(richiesta.full_url, 206)
        if isinstance(stato, Exception):
            raise stato
        if stato != 206:
            raise urllib.error.HTTPError(richiesta.full_url, stato, "di prova", {}, io.BytesIO(b""))
        return _RispostaFinta(b"x", richiesta.full_url)

    monkeypatch.setattr(indirizzi.urllib.request, "urlopen", apri)
    flusso = indirizzi.Flusso(GOOGLEVIDEO, ["User-Agent: Mozilla/5.0 (di prova)", "Accept: */*"], ["https://video.example/a.webm", audio])
    assert not _RIFIUTATO_VERO(flusso)
    # Solo i server di YouTube, con le intestazioni di yt-dlp, per il primo byte.
    assert [c[0] for c in chieste] == [GOOGLEVIDEO, audio] and chieste[0][2] == indirizzi.ATTESA_DELLA_PROVA_DEL_FLUSSO
    assert chieste[0][1] == {"User-agent": "Mozilla/5.0 (di prova)", "Accept": "*/*", "Range": "bytes=0-0"}
    # Il 403, anche della sola traccia audio, e' un rifiuto; un altro errore, o la rete che manca, no.
    stati[audio] = 403
    assert _RIFIUTATO_VERO(flusso)
    stati[audio] = 404
    stati[GOOGLEVIDEO] = OSError("rete assente")
    assert not _RIFIUTATO_VERO(flusso)
    # Gli altri siti, un nome che finge di essere di YouTube e http non si provano.
    quante = len(chieste)
    for altro in ("https://t4.bcbits.com/stream/intro.mp3", "https://googlevideo.com.example/v", "http://rr2.googlevideo.com/v", "https://xgooglevideo.com/v"):
        assert not _RIFIUTATO_VERO(indirizzi.Flusso(altro))
    assert len(chieste) == quante


def test_la_chiamata_vera_di_yt_dlp(monkeypatch):
    """Il comando, il JSON, gli errori e il tempo scaduto, con un processo finto."""
    monkeypatch.setattr(indirizzi, "_esegui", _ESEGUI_VERO)
    with pytest.raises(indirizzi.SenzaYtDlp):
        indirizzi._esegui(["-x", YOUTUBE])
    os.makedirs(indirizzi.cartella_di_ytdlp())
    open(indirizzi.eseguibile_di_ytdlp(), "wb").close()
    lanciati = []

    class Processo:
        uscita, errore, codice, appeso = json.dumps(INFO_YOUTUBE).encode(), b"", 0, False

        def __init__(self, comando, **opzioni):
            lanciati.append((comando, opzioni))
            self.returncode = None
            self.uccisi = 0

        def communicate(self, timeout=None):
            if Processo.appeso and not self.uccisi:
                raise subprocess.TimeoutExpired("yt-dlp", timeout)
            self.returncode = Processo.codice
            return Processo.uscita, Processo.errore

        def kill(self):
            self.uccisi += 1

    monkeypatch.setattr(indirizzi.subprocess, "Popen", Processo)
    assert indirizzi._esegui(["--no-playlist", YOUTUBE])["title"] == "Me at the zoo"
    comando, opzioni = lanciati[-1]
    assert comando[:7] == [indirizzi.eseguibile_di_ytdlp(), "--ignore-config", "--no-warnings", "--no-progress", "--encoding", "utf-8", "-J"]
    assert comando[-2:] == ["--no-playlist", YOUTUBE] and "--js-runtimes" not in comando and opzioni["stdin"] == subprocess.DEVNULL
    # Con QuickJS installato, yt-dlp lo usa per YouTube.
    os.makedirs(indirizzi.cartella_di_quickjs())
    open(indirizzi.eseguibile_di_quickjs(), "wb").close()
    indirizzi._esegui([YOUTUBE])
    assert f"quickjs:{indirizzi.eseguibile_di_quickjs()}" in lanciati[-1][0]
    Processo.codice, Processo.errore = 1, b"ERROR: [youtube] x: Private video"
    with pytest.raises(indirizzi.ErroreIndirizzo, match="Private video"):
        indirizzi._esegui([YOUTUBE])
    Processo.codice, Processo.uscita = 0, b"non json"
    with pytest.raises(indirizzi.ErroreIndirizzo, match="non capisco"):
        indirizzi._esegui([YOUTUBE])
    # Un JSON valido ma di un'altra forma non arriva a chi ne legge le chiavi (3.31.7, rilievo R7).
    for risposta in (b"null", b"[1, 2]", b'"testo"'):
        Processo.uscita = risposta
        with pytest.raises(indirizzi.ErroreIndirizzo, match="non capisco"):
            indirizzi._esegui([YOUTUBE])
    Processo.appeso = True
    with pytest.raises(indirizzi.ErroreIndirizzo, match="60 secondi"):
        indirizzi._esegui([YOUTUBE])
    assert not indirizzi._processi
    # Dopo la chiusura non parte piu' niente, nemmeno la richiesta di un
    # flusso rifiutato (revisione della 3.30.2).
    Processo.appeso = False
    quanti = len(lanciati)
    indirizzi.chiudi()
    with pytest.raises(indirizzi.ErroreIndirizzo, match="MeTeOra si sta chiudendo"):
        indirizzi._esegui([YOUTUBE])
    assert len(lanciati) == quanti


def _zip_di_ytdlp(versione):
    dati = io.BytesIO()
    with zipfile.ZipFile(dati, "w") as archivio:
        archivio.writestr("yt-dlp.exe", f"yt-dlp {versione}")
        archivio.writestr("_internal/base_library.zip", "librerie")
    return dati.getvalue()


def _github_finto(monkeypatch, versione, guasto=False):
    zip_ = _zip_di_ytdlp(versione)
    impronta = "0" * 64 if guasto else hashlib.sha256(zip_).hexdigest()
    file = {indirizzi.YTDLP_RELEASE.format(versione=versione) + indirizzi.YTDLP_IMPRONTE: f"{impronta}  {indirizzi.YTDLP_ZIP}\nabc  altro.zip\n".encode(),
        indirizzi.YTDLP_RELEASE.format(versione=versione) + indirizzi.YTDLP_ZIP: zip_}
    scaricati = []

    def scarica(url, avanza=None):
        scaricati.append(url)
        return file[url]

    monkeypatch.setattr(indirizzi, "_scarica", scarica)
    monkeypatch.setattr(indirizzi, "ultima_versione", lambda: versione)
    return scaricati


def test_yt_dlp_si_installa_e_si_aggiorna(monkeypatch):
    _github_finto(monkeypatch, "2026.10.26")
    assert indirizzi.installa_ytdlp() == "2026.10.26"
    assert indirizzi.ytdlp_presente() and indirizzi.versione_di_ytdlp() == "2026.10.26"
    assert os.path.isfile(os.path.join(indirizzi.cartella_di_ytdlp(), "_internal", "base_library.zip"))
    assert componenti.YT_DLP.presente() and componenti.YT_DLP.versione() == "2026.10.26"
    # La stessa versione non si riscarica.
    scaricati = _github_finto(monkeypatch, "2026.10.26")
    assert indirizzi.aggiorna_ytdlp() is None and not scaricati
    # Una versione nuova prende il posto della vecchia, senza avanzi.
    _github_finto(monkeypatch, "2026.11.03")
    assert componenti.YT_DLP.aggiorna() == "2026.11.03"
    with open(indirizzi.eseguibile_di_ytdlp(), encoding="utf-8") as f:
        assert f.read() == "yt-dlp 2026.11.03"
    assert not os.path.exists(indirizzi.cartella_di_ytdlp() + ".nuova") and not os.path.exists(indirizzi.cartella_di_ytdlp() + ".vecchia")
    # Uno zip che non e' quello della release non si installa, e il vecchio resta.
    _github_finto(monkeypatch, "2026.11.04", guasto=True)
    with pytest.raises(OSError, match="non è quello atteso"):
        indirizzi.aggiorna_ytdlp()
    assert indirizzi.versione_di_ytdlp() == "2026.11.03"
    componenti.YT_DLP.togli()
    assert not componenti.YT_DLP.presente() and componenti.YT_DLP.versione() is None


def test_quickjs_si_installa_con_la_sua_impronta(monkeypatch):
    monkeypatch.setattr(indirizzi, "_scarica", lambda url, avanza=None: b"qjs finto")
    with pytest.raises(OSError, match="non è quello atteso"):
        componenti.QUICKJS.installa()
    assert not componenti.QUICKJS.presente()
    monkeypatch.setattr(indirizzi, "QUICKJS_SHA256", hashlib.sha256(b"qjs finto").hexdigest())
    componenti.QUICKJS.installa()
    assert componenti.QUICKJS.presente() and os.path.basename(indirizzi.eseguibile_di_quickjs()) == "qjs.exe"
    componenti.QUICKJS.togli()
    assert not componenti.QUICKJS.presente() and not os.path.exists(indirizzi.cartella_di_quickjs())


def test_un_installazione_che_non_va_al_suo_posto_rimette_quella_di_prima(monkeypatch):
    # Rilievo R88: la cartella nuova che non va al suo posto lascia quella di
    # prima, e niente .nuova; QuickJS in uso non lascia il .parziale.
    _github_finto(monkeypatch, "2026.10.26")
    indirizzi.installa_ytdlp()
    _github_finto(monkeypatch, "2026.11.03")
    vero = os.replace

    def antivirus(sorgente, destinazione):
        if str(sorgente).endswith(".nuova"):
            raise PermissionError("file in uso")
        vero(sorgente, destinazione)

    monkeypatch.setattr(indirizzi.os, "replace", antivirus)
    with pytest.raises(PermissionError):
        indirizzi.aggiorna_ytdlp()
    assert indirizzi.versione_di_ytdlp() == "2026.10.26" and not os.path.exists(indirizzi.cartella_di_ytdlp() + ".nuova")
    monkeypatch.setattr(indirizzi, "_scarica", lambda url, avanza=None: b"qjs finto")
    monkeypatch.setattr(indirizzi, "QUICKJS_SHA256", hashlib.sha256(b"qjs finto").hexdigest())

    def in_uso(_sorgente, _destinazione):
        raise PermissionError("qjs.exe in uso")

    monkeypatch.setattr(indirizzi.os, "replace", in_uso)
    with pytest.raises(PermissionError):
        indirizzi.installa_quickjs()
    assert not os.path.exists(indirizzi.eseguibile_di_quickjs() + ".parziale")
    monkeypatch.setattr(indirizzi.os, "replace", vero)
    componenti.YT_DLP.togli()


def test_i_brani_e_l_archivio_degli_indirizzi(tmp_path):
    brano = Brano(YOUTUBE, titolo="Me at the zoo")
    assert brano.nome == brano.nome_del_file == "Me at the zoo" and Brano(YOUTUBE).nome_del_file == YOUTUBE
    assert brano.come_dati() == {"percorso": YOUTUBE, "saltato": False, "titolo": "Me at the zoo"}
    assert Brano.da_dati(brano.come_dati()).titolo == "Me at the zoo" and Brano(r"C:\a.mp3").come_dati() == {"percorso": r"C:\a.mp3", "saltato": False}
    copia = brano.copia()
    assert copia is not brano and copia.titolo == "Me at the zoo" and Brano(r"C:\a.sid", sottobrano=2).copia(3).sottobrano == 3
    archivio = Archivio(str(tmp_path / "Playlist.json"))
    archivio.carica()
    archivio.metti_l_indirizzo(brano)
    archivio.metti_l_indirizzo(Brano("https://x.it/due", titolo="Due"))
    # Lo stesso indirizzo riaperto sale in cima con il titolo nuovo, senza doppioni.
    tornato = archivio.metti_l_indirizzo(Brano(YOUTUBE, titolo="Allo zoo"))
    assert tornato is brano and [b.titolo for b in archivio.indirizzi.brani] == ["Allo zoo", "Due"]
    album = archivio.metti_la_playlist_in_rete(Playlist("Album", [Brano("https://x.it/t1", titolo="Uno")], indirizzo=ALBUM))
    archivio.metti_la_playlist_in_rete(Playlist("Altro", [], indirizzo="https://x.it/altro"))
    riletto = archivio.metti_la_playlist_in_rete(Playlist("Album nuovo", [Brano("https://x.it/t1", titolo="Uno")], indirizzo=ALBUM))
    assert [p.nome for p in archivio.in_rete] == ["Album nuovo", "Altro"] and archivio.in_rete_da(ALBUM) is riletto is not album
    archivio.salva()
    di_nuovo = Archivio(archivio.percorso)
    di_nuovo.carica()
    assert [b.come_dati() for b in di_nuovo.indirizzi.brani] == [b.come_dati() for b in archivio.indirizzi.brani]
    assert [(p.nome, p.indirizzo, [b.titolo for b in p.brani]) for p in di_nuovo.in_rete] == [("Album nuovo", ALBUM, ["Uno"]), ("Altro", "https://x.it/altro", [])]
    di_nuovo.elimina(di_nuovo.in_rete[0])
    assert [p.nome for p in di_nuovo.in_rete] == ["Altro"]
    # Senza indirizzi il file resta com'era prima della 3.2.0.
    vuoto = Archivio(str(tmp_path / "Vuoto.json"))
    vuoto.salva()
    with open(vuoto.percorso, encoding="utf-8") as f:
        assert "indirizzi" not in json.load(f)


def test_schedario_pulizia_filtro_e_statistiche_degli_indirizzi(tmp_path):
    schedario = Schedario(str(tmp_path / "Schedario.json"))
    assert schedario.chiedi([YOUTUBE]) == 0
    schedario.metti_la_scheda(YOUTUBE, indirizzi.scheda_dell_info(INFO_YOUTUBE))
    schedario.metti_la_scheda("https://x.it/senza", indirizzi.scheda_della_voce("Senza durata", None))
    assert schedario.durata(Brano(YOUTUBE)) == 19.0
    schedario.salva()
    di_nuovo = Schedario(schedario.percorso)
    di_nuovo.carica()
    # La scheda con la durata resta; quella senza si rifa' quando il brano si apre.
    assert di_nuovo.scheda(YOUTUBE)["tag"]["titolo"] == "Me at the zoo" and di_nuovo.scheda("https://x.it/senza") is None
    assert pulizia.norm(YOUTUBE) == YOUTUBE and pulizia.norm(r"C:\Musica\A.MP3") == os.path.normcase(r"C:\Musica\A.MP3")
    testo = filtro.dove_cercare(Brano(YOUTUBE, titolo="Me at the zoo"), None)
    assert "me at the zoo" in testo and "youtube" in testo
    dati = statistiche.Statistiche(str(tmp_path / "Statistiche.json"))
    assert dati._formato_di(YOUTUBE) is dati.dati["formati"][statistiche.DAI_SITI] and statistiche.estensione_da_dire(statistiche.DAI_SITI) == "dai siti"


def test_il_segnalibro_e_la_data_del_controllo_nelle_impostazioni(tmp_path):
    segno = {"percorso": YOUTUBE, "posizione": 5.0, "durata": 19.0, "sottobrano": None, "lista": "in_rete", "nome": ALBUM, "indice": 0,
        "titolo": "Me at the zoo", "titolo_della_lista": "Album"}
    assert impostazioni._segnalibro_valido(segno) and impostazioni._segnalibro_valido({**segno, "lista": "indirizzi", "nome": ""})
    assert not impostazioni._segnalibro_valido({**segno, "nome": ""}) and not impostazioni._segnalibro_valido({**segno, "titolo": 3})
    assert not impostazioni._segnalibro_valido({**segno, "altro": 1})
    # La radio e l'indirizzo che si apre senza yt-dlp (3.31.4, rilievo R4).
    assert impostazioni._segnalibro_valido({**segno, "radio": {"uuid": "uuid-rai3", "paese": "IT", "bitrate": 320}, "diretto": True})
    for sbagliata in ({}, "uuid-rai3", {"uuid": True}, {"uuid": ["x"]}, {3: "x"}):
        assert not impostazioni._segnalibro_valido({**segno, "radio": sbagliata}), sbagliata
    assert not impostazioni._segnalibro_valido({**segno, "diretto": False}) and not impostazioni._segnalibro_valido({**segno, "diretto": 1})
    controllo = impostazioni.CONTROLLI["ytdlp_controllato"]
    assert controllo("") and controllo("2026-11-05") and not controllo("5 novembre") and not controllo("2026-1105xx")


def test_il_motore_apre_il_flusso_con_le_sue_liste():
    indirizzi._tieni(YOUTUBE, False, indirizzi.flusso_dell_info(VIDEO))
    brano = motore._Brano(YOUTUBE, inizio=12.5)
    assert brano.indirizzo == "https://video.example/v.mp4" and brano.audio == ("https://video.example/a.webm",) and brano.intestazioni == ("Accept: */*",)
    assert brano.opzioni == {"start": "12.500"} and brano.sottobrano is None
    comandi = []
    finto = types.SimpleNamespace(liste_scritte={}, comando=lambda *argomenti: comandi.append(argomenti))
    motore._Lettore._metti_le_liste(finto, brano)
    assert comandi == [("change-list", "http-header-fields", "clr", ""), ("change-list", "http-header-fields", "append", "Accept: */*"),
        ("change-list", "audio-files", "clr", ""), ("change-list", "audio-files", "append", "https://video.example/a.webm")]
    # Il brano dopo, un file, svuota le liste; quello dopo ancora non tocca niente.
    comandi.clear()
    motore._Lettore._metti_le_liste(finto, motore._Brano(r"C:\a.mp3"))
    assert comandi == [("change-list", "http-header-fields", "clr", ""), ("change-list", "audio-files", "clr", "")]
    comandi.clear()
    motore._Lettore._metti_le_liste(finto, motore._Brano(r"C:\b.mp3"))
    assert comandi == []
    # Un indirizzo senza flusso tenuto va a libmpv com'e'.
    assert motore._Brano("https://x.it/pagina").indirizzo == "https://x.it/pagina"


# L'inizio vero del WebVTT dei sottotitoli automatici di un video di
# Superquark su YouTube, yXWQ_voCgwU, scaricato il 15 novembre 2026 (parole
# accorciate): le righe con un solo spazio, i tempi delle parole, i cue di 10
# millesimi fra quelli che scorrono, anche vuoti.
WEBVTT_DI_YOUTUBE = ("WEBVTT\nKind: captions\nLanguage: it\n\n"
    "00:00:00.000 --> 00:00:01.790 align:start position:0%\n \nLeen<00:00:00.560><c> per</c><00:00:00.719><c> la</c><00:00:00.840><c> canzone</c>\n\n"
    "00:00:01.790 --> 00:00:01.800 align:start position:0%\nLeen per la canzone\n \n\n"
    "00:00:01.800 --> 00:00:04.230 align:start position:0%\nLeen per la canzone\nCaruso<00:00:02.800><c> che</c><00:00:02.919><c> ha</c><00:00:03.120><c> avuto</c>\n\n"
    "00:00:04.230 --> 00:00:04.240 align:start position:0%\nCaruso che ha avuto\n \n\n"
    "00:00:47.750 --> 00:00:47.760 align:start position:0%\n \n \n\n"
    "00:00:47.760 --> 00:00:50.750 align:start position:0%\n \nfeci<00:00:48.760><c> ma</c><00:00:49.199><c> veramente</c>\n\n")


def test_i_blocchi_del_webvtt():
    # Gabriele, 15 novembre 2026: i sottotitoli dei siti con lo speaker si
    # leggono dal loro file, con il testo che libmpv da' sul PC.
    assert indirizzi.blocchi_del_webvtt(WEBVTT_DI_YOUTUBE) == [(0.0, 1.79, "Leen per la canzone"), (1.8, 4.23, "Leen per la canzone\nCaruso che ha avuto"),
        (47.76, 50.75, "feci ma veramente")]
    # Le ore, la virgola, il BOM, gli a capo di Windows, STYLE, NOTE e i nomi
    # dei cue, le voci e le entita'; un cue chiuso dal cue dopo; in ordine.
    altro = ("\ufeffWEBVTT\r\n\r\nSTYLE\r\n::cue { color: yellow }\r\n\r\nNOTE una nota\r\n\r\n"
        "uno\r\n01:00:02,500 --> 01:00:04.000 line:90%\r\n<v Anna>Tom &amp; Jerry</v>\r\n&lt;sottovoce&gt;\r\n\r\n"
        "00:10.000 --> 00:12.000\r\nPrima   riga\r\n00:12.000 --> 00:13.000\r\nSubito dopo\r\n")
    assert indirizzi.blocchi_del_webvtt(altro) == [(10.0, 12.0, "Prima riga"), (12.0, 13.0, "Subito dopo"), (3602.5, 3604.0, "Tom & Jerry\n<sottovoce>")]
    assert indirizzi.blocchi_del_webvtt("") == [] and indirizzi.blocchi_del_webvtt(None) == [] and indirizzi.blocchi_del_webvtt("non e' un WebVTT") == []


class _RispostaFinta(io.BytesIO):
    """La risposta di urlopen, con l'indirizzo vero dopo i rimandi."""

    def __init__(self, dati, indirizzo=""):
        super().__init__(dati)
        self._indirizzo = indirizzo

    def geturl(self):
        return self._indirizzo

    def __enter__(self):
        return self

    def __exit__(self, *_eccezione):
        self.close()


def test_i_sottotitoli_si_scaricano_una_volta_con_le_intestazioni(monkeypatch):
    # Gabriele, 15 novembre 2026: con le intestazioni della traccia o, se
    # yt-dlp non ne da', con quelle date, come quelle del flusso; senza
    # Accept-Encoding, perche' il sito risponda in chiaro.
    import http.client

    chieste = []

    def apri(richiesta, timeout=None, context=None):
        chieste.append((richiesta.full_url, dict(richiesta.header_items()), timeout))
        return _RispostaFinta("\ufeffWEBVTT\n\n00:01.000 --> 00:02.000\nCiao\n".encode(), richiesta.full_url)

    monkeypatch.setattr(indirizzi.urllib.request, "urlopen", apri)
    traccia = indirizzi.Sottotitoli("https://www.youtube.com/api/timedtext?v=1&fmt=vtt", "it")
    testo = indirizzi.scarica_i_sottotitoli(traccia, ("User-Agent: Mozilla/5.0 (di prova)", "Accept-Encoding: gzip", "Accept: */*"))
    assert testo.startswith("WEBVTT") and indirizzi.blocchi_del_webvtt(testo) == [(1.0, 2.0, "Ciao")]
    assert chieste == [("https://www.youtube.com/api/timedtext?v=1&fmt=vtt", {"User-agent": "Mozilla/5.0 (di prova)", "Accept": "*/*"}, indirizzi.ATTESA_DEI_SOTTOTITOLI)]
    indirizzi.scarica_i_sottotitoli(traccia._replace(intestazioni=("Referer: https://s/",)), ("User-Agent: del flusso",))
    assert chieste[-1][1] == {"User-agent": "Mozilla/5.0", "Referer": "https://s/"}
    # Un file troppo grande, un indirizzo che non e' in rete o una risposta rotta sono OSError.
    monkeypatch.setattr(indirizzi, "PESO_DEI_SOTTOTITOLI", 10)
    with pytest.raises(OSError, match="superano"):
        indirizzi.scarica_i_sottotitoli(traccia)
    quante = len(chieste)
    with pytest.raises(OSError, match="in rete"):
        indirizzi.scarica_i_sottotitoli(indirizzi.Sottotitoli("file:///C:/segreto.vtt"))
    assert len(chieste) == quante

    def rotta(_richiesta, timeout=None, context=None):
        raise http.client.IncompleteRead(b"WEB")

    monkeypatch.setattr(indirizzi.urllib.request, "urlopen", rotta)
    with pytest.raises(OSError):
        indirizzi.scarica_i_sottotitoli(traccia)


# Una playlist HLS di sottotitoli fatta come quella dell'esempio pubblico di
# Apple, img_bipbop_adv_example_fmp4, che yt-dlp da' con il protocollo
# m3u8_native: pezzi di 6 secondi, ognuno un WebVTT con X-TIMESTAMP-MAP e i
# tempi di tutta la playlist. Il cue a cavallo di due pezzi e' in tutti e due;
# l'ultimo pezzo ha un MPEGTS diverso, che libmpv non guarda.
PLAYLIST_DEI_SOTTOTITOLI = ("#EXTM3U\n#EXT-X-TARGETDURATION:6\n#EXT-X-VERSION:3\n#EXT-X-MEDIA-SEQUENCE:0\n#EXT-X-PLAYLIST-TYPE:VOD\n"
    "#EXTINF:6.00000,\t\nfileSequence0.webvtt\n#EXTINF:6.00000,\t\n../altri/fileSequence1.webvtt\n#EXTINF:6.00000,\t\nhttps://cdn.example/fileSequence2.webvtt\n"
    "#EXT-X-ENDLIST\n")
PEZZI_DELLA_PLAYLIST = {
    "https://s.example/sub/it/fileSequence0.webvtt": ("\ufeffWEBVTT\nX-TIMESTAMP-MAP=MPEGTS:900000,LOCAL:00:00:00.000\n\n"
        "1\n00:00:00.008 --> 00:00:00.992\nSubtitles: Bip!\n\n2\n00:00:05.500 --> 00:00:06.500\nA cavallo\n"),
    "https://s.example/sub/altri/fileSequence1.webvtt": ("WEBVTT\nX-TIMESTAMP-MAP=MPEGTS:900000,LOCAL:00:00:00.000\n\n"
        "2\n00:00:05.500 --> 00:00:06.500\nA cavallo\n\n3\n00:00:07.000 --> 00:00:07.992\nSubtitles: Bop!"),
    "https://cdn.example/fileSequence2.webvtt": "WEBVTT\nX-TIMESTAMP-MAP=MPEGTS:1800000,LOCAL:00:00:00.000\n\n00:00:12.000 --> 00:00:12.992\nCol suo MPEGTS\n"}


def test_i_sottotitoli_a_pezzi_di_una_playlist_hls(monkeypatch):
    # Revisione del 15 novembre 2026: alcuni siti, non YouTube, danno i
    # sottotitoli come una playlist HLS di pezzi WebVTT. Con lo speaker la
    # traccia spariva: si scaricava la sola playlist, che non ha cue. Ora si
    # scaricano i pezzi, come fa libmpv sul PC, e un vtt intero, se il sito
    # lo da', vale prima di quello a pezzi.
    info = {"subtitles": {"it": [{"ext": "vtt", "protocol": "m3u8_native", "url": "https://s.example/it.m3u8"}],
        "en": [{"ext": "vtt", "protocol": "m3u8_native", "url": "https://s.example/en.m3u8"}, {"ext": "vtt", "protocol": "https", "url": "https://s.example/en.vtt"}]}}
    assert [t.indirizzo for t in indirizzi.sottotitoli_dell_info(info)] == ["https://s.example/it.m3u8", "https://s.example/en.vtt"]
    pagine = {"https://s.example/it.m3u8": (PLAYLIST_DEI_SOTTOTITOLI, "https://s.example/sub/it/prog_index.m3u8"),
        "https://s.example/manca.m3u8": (PLAYLIST_DEI_SOTTOTITOLI.replace("fileSequence0", "manca"), "https://s.example/sub/it/manca.m3u8"),
        "https://s.example/locale.m3u8": ("#EXTM3U\n#EXTINF:6,\nfile:///C:/segreto.vtt\n#EXT-X-ENDLIST\n", "https://s.example/locale.m3u8"),
        "https://s.example/vuota.m3u8": ("#EXTM3U\n#EXT-X-ENDLIST\n", "https://s.example/vuota.m3u8"),
        **{indirizzo: (testo, indirizzo) for indirizzo, testo in PEZZI_DELLA_PLAYLIST.items()}}
    chieste = []

    def apri(richiesta, timeout=None, context=None):
        chieste.append((richiesta.full_url, dict(richiesta.header_items())))
        if richiesta.full_url not in pagine:
            raise OSError("HTTP Error 404: Not Found")
        testo, vero = pagine[richiesta.full_url]
        return _RispostaFinta(testo.encode("utf-8"), vero)

    monkeypatch.setattr(indirizzi.urllib.request, "urlopen", apri)
    traccia = indirizzi.Sottotitoli("https://s.example/it.m3u8", "it", intestazioni=("Referer: https://s.example/",))
    testo = indirizzi.scarica_i_sottotitoli(traccia)
    # I tempi come sono scritti, come in libmpv, che X-TIMESTAMP-MAP non lo
    # guarda; il cue a cavallo una volta sola, come in libmpv.
    assert indirizzi.blocchi_del_webvtt(testo) == [(0.008, 0.992, "Subtitles: Bip!"), (5.5, 6.5, "A cavallo"), (7.0, 7.992, "Subtitles: Bop!"),
        (12.0, 12.992, "Col suo MPEGTS")]
    # La playlist, poi i pezzi, dall'indirizzo vero della playlist, ognuno
    # una volta e con le intestazioni della traccia.
    assert chieste[0][0] == "https://s.example/it.m3u8" and sorted(indirizzo for indirizzo, _campi in chieste[1:]) == sorted(PEZZI_DELLA_PLAYLIST)
    assert all(campi == {"User-agent": "Mozilla/5.0", "Referer": "https://s.example/"} for _indirizzo, campi in chieste)
    # Un pezzo che ripete lo stesso file, come con EXT-X-BYTERANGE, si scarica una volta.
    pagine["https://s.example/byterange.m3u8"] = ("#EXTM3U\n#EXT-X-BYTERANGE:60@0\n#EXTINF:6,\nhttps://cdn.example/fileSequence2.webvtt\n"
        "#EXT-X-BYTERANGE:40@60\n#EXTINF:6,\nhttps://cdn.example/fileSequence2.webvtt\n#EXT-X-ENDLIST\n", "https://s.example/byterange.m3u8")
    chieste.clear()
    assert indirizzi.blocchi_del_webvtt(indirizzi.scarica_i_sottotitoli(traccia._replace(indirizzo="https://s.example/byterange.m3u8"))) == [
        (12.0, 12.992, "Col suo MPEGTS")]
    assert [indirizzo for indirizzo, _campi in chieste] == ["https://s.example/byterange.m3u8", "https://cdn.example/fileSequence2.webvtt"]
    # Il peso vale per tutti i pezzi insieme.
    peso_vero = indirizzi.PESO_DEI_SOTTOTITOLI
    monkeypatch.setattr(indirizzi, "PESO_DEI_SOTTOTITOLI", max(len(testo.encode("utf-8")) for testo, _vero in pagine.values()))
    with pytest.raises(OSError, match="superano"):
        indirizzi.scarica_i_sottotitoli(traccia)
    monkeypatch.setattr(indirizzi, "PESO_DEI_SOTTOTITOLI", peso_vero)
    # Un pezzo che manca, uno che non e' in rete, una playlist senza pezzi o
    # con troppi: OSError, e la traccia resta fuori.
    with pytest.raises(OSError, match="404"):
        indirizzi.scarica_i_sottotitoli(traccia._replace(indirizzo="https://s.example/manca.m3u8"))
    chieste.clear()
    with pytest.raises(OSError, match="in rete"):
        indirizzi.scarica_i_sottotitoli(traccia._replace(indirizzo="https://s.example/locale.m3u8"))
    assert [indirizzo for indirizzo, _campi in chieste] == ["https://s.example/locale.m3u8"]
    with pytest.raises(OSError, match="pezzi"):
        indirizzi.scarica_i_sottotitoli(traccia._replace(indirizzo="https://s.example/vuota.m3u8"))
    pezzi_veri = indirizzi.PEZZI_MASSIMI_DEI_SOTTOTITOLI
    monkeypatch.setattr(indirizzi, "PEZZI_MASSIMI_DEI_SOTTOTITOLI", 2)
    with pytest.raises(OSError, match="pezzi"):
        indirizzi.scarica_i_sottotitoli(traccia)
    monkeypatch.setattr(indirizzi, "PEZZI_MASSIMI_DEI_SOTTOTITOLI", pezzi_veri)
    # Una traccia che non serve piu', perche' il brano e' cambiato, non scarica i pezzi.
    chieste.clear()
    with pytest.raises(OSError, match="non servono"):
        indirizzi.scarica_i_sottotitoli(traccia, serve=lambda: False)
    assert [indirizzo for indirizzo, _campi in chieste] == ["https://s.example/it.m3u8"]


def test_i_capitoli_dei_siti_senza_segnaposto_e_da_due_in_su():
    # Gabriele, 15 novembre 2026: il titolo che yt-dlp inventa per i capitoli
    # senza nome non si dice, e un capitolo solo non e' una divisione.
    capitoli = [{"start_time": 5.0, "title": "<Untitled Chapter 2>"}, {"start_time": 0, "title": "<Untitled Chapter 1>"}, {"start_time": 61.5, "title": " Il resto "}]
    assert indirizzi.scheda_dell_info({"title": "Corso", "chapters": capitoli})["capitoli"] == [[0.0, ""], [5.0, ""], [61.5, "Il resto"]]
    assert "capitoli" not in indirizzi.scheda_dell_info({"title": "Corso", "chapters": [{"start_time": 0, "title": "Tutto"}]})
    assert "capitoli" not in indirizzi.scheda_dell_info({"title": "Corso", "chapters": None})


# Gli indirizzi nella finestra.


@pytest.fixture
def con_ytdlp(finestra, monkeypatch):
    """yt-dlp installato per finta, il controllo di oggi gia' fatto, il lavoro
    in disparte e wx.CallAfter subito, e il motore che annota cosa suonerebbe."""
    import finestra as modulo

    os.makedirs(indirizzi.cartella_di_ytdlp())
    open(indirizzi.eseguibile_di_ytdlp(), "wb").close()
    finestra.impostazioni["ytdlp_controllato"] = datetime.date.today().isoformat()
    monkeypatch.setattr(modulo, "indirizzi_in_disparte", lambda lavoro, al_termine: al_termine(lavoro()))
    monkeypatch.setattr(modulo, "midi_in_disparte", lambda lavoro, al_termine: al_termine(lavoro()))
    monkeypatch.setattr(modulo.wx, "CallAfter", lambda funzione, *argomenti, **chiavi: funzione(*argomenti, **chiavi))
    monkeypatch.setattr(modulo.wx, "CallLater", lambda _ms, funzione, *argomenti: funzione(*argomenti))
    suonati = []
    monkeypatch.setattr(finestra.motore, "suona", lambda percorso, sottobrano=None, inizio=None, in_pausa=False, sfuma_lo_stesso=False, a_volume_pieno=False:
        suonati.append((percorso, inizio, in_pausa)))
    return suonati


def _appunti(finestra, monkeypatch, testo):
    monkeypatch.setattr(type(finestra), "_testo_degli_appunti", staticmethod(lambda: testo))


def _ultime(finestra, n=3):
    return [r.rsplit(" ", 1)[0] for r in finestra._righe[-n:]]


def test_ctrl_con_v_apre_l_indirizzo_copiato_senza_https(finestra, con_ytdlp, monkeypatch):
    # Dal collaudo della 3.3.1: www.raiplaysound.it/radio2 copiato senza
    # https:// apriva il campo vuoto, invece di suonare (3.5.1).
    from test_finestra import _premi

    _risposte(monkeypatch, {YOUTUBE: INFO_YOUTUBE})
    _appunti(finestra, monkeypatch, YOUTUBE.removeprefix("https://"))
    _premi(finestra, "v", ctrl=True)
    assert con_ytdlp == [(YOUTUBE, None, False)]
    assert finestra.archivio.indirizzi.brani[0].titolo == "Me at the zoo"


def test_ctrl_con_v_apre_l_indirizzo_degli_appunti_e_lo_suona(finestra, con_ytdlp, monkeypatch, suoni_annotati):
    from test_finestra import _premi

    _risposte(monkeypatch, {YOUTUBE: INFO_YOUTUBE})
    _appunti(finestra, monkeypatch, f"guarda {YOUTUBE}")
    _premi(finestra, "v", ctrl=True)
    assert con_ytdlp == [(YOUTUBE, None, False)]
    brano = finestra.archivio.indirizzi.brani[0]
    assert brano.titolo == "Me at the zoo" and finestra.coda.corrente is brano and finestra.coda.playlist is finestra.archivio.indirizzi
    assert any("Apro un indirizzo di youtube.com" in r for r in finestra._righe)
    assert any("In riproduzione: Me at the zoo, da youtube.com" in r for r in finestra._righe)
    assert finestra.schedario.scheda(YOUTUBE)["durata"] == 19.0 and "play" in suoni_annotati
    # Il ramo Indirizzi ha Cerca contenuti (3.9.0) e il brano, con i capitoli del sito da aprire.
    voci = list(finestra._figli(finestra.nodo_indirizzi))
    assert len(voci) == 2 and finestra.albero.GetItemText(voci[0]) == "Cerca contenuti"
    assert finestra.albero.GetItemText(voci[1]).startswith("Me at the zoo") and finestra.albero.ItemHasChildren(voci[1])
    with open(finestra.archivio.percorso, encoding="utf-8") as f:
        assert json.load(f)["indirizzi"]["brani"][0]["titolo"] == "Me at the zoo"
    assert finestra._statistiche.dati["conti"]["indirizzi_aperti"] == 1


def test_senza_indirizzo_negli_appunti_si_chiede(finestra, con_ytdlp, monkeypatch):
    import finestra as modulo

    _risposte(monkeypatch, {"https://www.raiplaysound.it/audio/x.html": {"title": "Il Ruggito", "duration": 5685, "url": "https://x.it/r.mp3",
        "protocol": "https"}})
    _appunti(finestra, monkeypatch, "niente")
    scritti = iter(["www.raiplaysound.it/audio/x.html", "parola", ""])

    class Campo:
        def __init__(self, *argomenti):
            self.valore = next(scritti)

        def __enter__(self):
            return self

        def __exit__(self, *argomenti):
            return False

        def ShowModal(self):
            return modulo.wx.ID_OK

        def GetValue(self):
            return self.valore

    monkeypatch.setattr(modulo, "DialogoTesto", Campo)
    finestra._comando_apri_un_indirizzo()
    assert con_ytdlp == [("https://www.raiplaysound.it/audio/x.html", None, False)]
    finestra._comando_apri_un_indirizzo()
    assert "parola non è un indirizzo" in finestra._righe[-1]
    finestra._comando_apri_un_indirizzo()
    assert "Nessun indirizzo aperto." in finestra._righe[-1]


def test_una_playlist_di_un_sito_diventa_un_ramo_degli_indirizzi(finestra, con_ytdlp, monkeypatch):
    chiamate = []
    _risposte(monkeypatch, {ALBUM: INFO_ALBUM, "https://blazo.bandcamp.com/track/intro": INFO_INTRO, "https://blazo.bandcamp.com/track/due": INFO_DUE},
        chiamate)
    finestra._apri_l_indirizzo(ALBUM)
    pl = finestra.archivio.in_rete_da(ALBUM)
    assert [b.titolo for b in pl.brani] == ["Intro", "Due"] and pl.nome == "Jazz Format Mixtape vol.1"
    # Suona dal primo, il cui flusso si chiede prima; e intanto si chiede quello del seguente.
    assert con_ytdlp == [("https://blazo.bandcamp.com/track/intro", None, False)]
    assert [c[-1] for c in chiamate] == [ALBUM, "https://blazo.bandcamp.com/track/intro", "https://blazo.bandcamp.com/track/due"]
    assert indirizzi.pronto("https://blazo.bandcamp.com/track/due") is not None
    assert any("Negli Indirizzi la playlist Jazz Format Mixtape vol.1, da blazo.bandcamp.com: 2 brani." in r for r in finestra._righe)
    # La durata della playlist del sito si sa prima di aprire il brano.
    assert finestra.schedario.durata(pl.brani[1]) == 120.5
    nodo = finestra._nodo_della_playlist(pl)
    assert nodo is not None and finestra.albero.GetItemParent(nodo) == finestra.nodo_indirizzi
    assert finestra.albero.GetItemText(finestra.nodo_indirizzi).startswith("Indirizzi, 1 playlist")
    # Il seguente parte senza chiedere niente a yt-dlp.
    finestra._suona(pl, pl.brani[1], "brano_seguente_da_solo")
    assert con_ytdlp[-1][0] == "https://blazo.bandcamp.com/track/due" and len(chiamate) == 3
    # Rileggi dal sito: la playlist prende il posto di quella di prima, e non suona.
    finestra._apri_l_indirizzo(ALBUM, suona=False)
    assert finestra.archivio.in_rete_da(ALBUM) is not pl and len(con_ytdlp) == 2 and "Riletta dal sito" in finestra._righe[-1]
    # Canc la toglie, dopo la conferma.
    monkeypatch.setattr(finestra, "_conferma", lambda *argomenti: True)
    finestra._cancella(finestra._nodo_della_playlist(finestra.archivio.in_rete_da(ALBUM)))
    assert finestra.archivio.in_rete == [] and "Tolta dagli Indirizzi" in finestra._righe[-1]


def test_un_indirizzo_che_non_si_apre(finestra, con_ytdlp, monkeypatch, suoni_annotati):
    _risposte(monkeypatch, {YOUTUBE: "Video unavailable"})
    finestra._apri_l_indirizzo(YOUTUBE)
    assert finestra._righe[-1].startswith("L'indirizzo di youtube.com non si apre: Video unavailable.") and suoni_annotati[-1] == "errore"
    assert con_ytdlp == [] and finestra.archivio.indirizzi.brani == []
    # Un brano gia' negli Indirizzi che non si apre piu' lo dice, e non suona.
    brano = finestra.archivio.metti_l_indirizzo(Brano(YOUTUBE, titolo="Me at the zoo"))
    finestra._suona(finestra.archivio.indirizzi, brano)
    assert finestra._righe[-1].startswith("Me at the zoo non si apre: Video unavailable.") and con_ytdlp == []


def test_l_errore_del_motore_richiede_il_flusso_una_volta(finestra, con_ytdlp, monkeypatch):
    chiamate = []
    _risposte(monkeypatch, {YOUTUBE: INFO_YOUTUBE}, chiamate)
    brano = finestra.archivio.metti_l_indirizzo(Brano(YOUTUBE, titolo="Me at the zoo"))
    finestra._suona(finestra.archivio.indirizzi, brano)
    assert len(chiamate) == 1 and len(con_ytdlp) == 1
    # Il flusso tenuto non si apre: si richiede al sito e si riprova.
    finestra._brano_in_errore(YOUTUBE)
    assert len(chiamate) == 2 and len(con_ytdlp) == 2
    # La seconda volta e' un errore vero.
    finestra._brano_in_errore(YOUTUBE)
    assert "Non riesco a suonare Me at the zoo." in "".join(finestra._righe[-3:]) and len(con_ytdlp) == 2


def test_i_flussi_rifiutati_si_contano(finestra, con_ytdlp, monkeypatch):
    # 3.30.2: la finestra conta i flussi che YouTube rifiuta, e le statistiche li dicono.
    chiamate = []
    _risposte(monkeypatch, {YOUTUBE: INFO_YOUTUBE}, chiamate)
    esiti = iter([True, False])
    monkeypatch.setattr(indirizzi, "_rifiutato", lambda flusso: next(esiti))
    brano = finestra.archivio.metti_l_indirizzo(Brano(YOUTUBE, titolo="Me at the zoo"))
    finestra._suona(finestra.archivio.indirizzi, brano)
    assert len(chiamate) == 2 and len(con_ytdlp) == 1 and finestra._statistiche.dati["conti"]["flussi_rifiutati"] == 1
    assert any("rifiuti di YouTube ai flussi appena dati: 1;" in riga for riga in finestra._statistiche.righe("3.30.2"))


def test_lo_stop_ferma_l_attesa_del_flusso(finestra, con_ytdlp, monkeypatch):
    import finestra as modulo

    _risposte(monkeypatch, {YOUTUBE: INFO_YOUTUBE})
    in_attesa = []
    monkeypatch.setattr(modulo, "indirizzi_in_disparte", lambda lavoro, al_termine: in_attesa.append((lavoro, al_termine)))
    brano = finestra.archivio.metti_l_indirizzo(Brano(YOUTUBE, titolo="Me at the zoo"))
    finestra._suona(finestra.archivio.indirizzi, brano)
    finestra._comando_stop()
    assert "Stop: l'indirizzo non suona." in finestra._righe[-1]
    lavoro, al_termine = in_attesa[0]
    al_termine(lavoro())
    assert con_ytdlp == []


def test_senza_yt_dlp_si_propone_di_scaricarlo(finestra, monkeypatch):
    import finestra as modulo

    monkeypatch.setattr(modulo, "indirizzi_in_disparte", lambda lavoro, al_termine: al_termine(lavoro()))
    monkeypatch.setattr(modulo, "midi_in_disparte", lambda lavoro, al_termine: al_termine(lavoro()))
    monkeypatch.setattr(modulo.wx, "CallAfter", lambda funzione, *argomenti, **chiavi: funzione(*argomenti, **chiavi))
    monkeypatch.setattr(modulo.wx, "CallLater", lambda _ms, funzione, *argomenti: funzione(*argomenti))
    domande = []
    risposta = [False]
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, *argomenti: domande.append(domanda) or risposta[0])
    finestra._apri_l_indirizzo(YOUTUBE)
    assert "serve yt-dlp, e per YouTube anche QuickJS" in domande[-1] and "Senza yt-dlp gli indirizzi" in finestra._righe[-1]
    # Con il si' si scaricano tutti e due, e poi l'indirizzo si apre.
    installati = []
    monkeypatch.setattr(componenti.YT_DLP, "installa", lambda avanza=None: installati.append("yt-dlp") or os.makedirs(indirizzi.cartella_di_ytdlp())
        or open(indirizzi.eseguibile_di_ytdlp(), "wb").close())
    monkeypatch.setattr(componenti.QUICKJS, "installa", lambda avanza=None: installati.append("quickjs"))
    _risposte(monkeypatch, {YOUTUBE: INFO_YOUTUBE})
    suonati = []
    monkeypatch.setattr(finestra.motore, "suona", lambda percorso, *argomenti, **chiavi: suonati.append(percorso))
    risposta[0] = True
    finestra.impostazioni["ytdlp_controllato"] = datetime.date.today().isoformat()
    finestra._apri_l_indirizzo(YOUTUBE)
    assert installati == ["yt-dlp", "quickjs"] and suonati == [YOUTUBE]


def test_il_controllo_di_yt_dlp_una_volta_al_giorno(finestra, con_ytdlp, monkeypatch, suoni_annotati):
    controlli = []
    monkeypatch.setattr(indirizzi, "aggiorna_ytdlp", lambda avanza=None: controlli.append(True) or "2026.11.03")
    finestra.impostazioni["ytdlp_controllato"] = "2026-11-04"
    finestra._controlla_ytdlp()
    assert controlli == [True] and finestra._righe[-1].startswith("yt-dlp aggiornato alla versione 2026.11.03.")
    assert finestra.impostazioni["ytdlp_controllato"] == datetime.date.today().isoformat() and suoni_annotati[-1] == "scaricamento_finito"
    finestra._controlla_ytdlp()
    assert controlli == [True]
    # Un errore si dice nella console, senza fermare niente.
    finestra.impostazioni["ytdlp_controllato"] = ""
    monkeypatch.setattr(indirizzi, "aggiorna_ytdlp", lambda avanza=None: (_ for _ in ()).throw(OSError("rete assente")))
    finestra._controlla_ytdlp()
    assert finestra._righe[-1].startswith("yt-dlp non si aggiorna: rete assente")
    # Senza novita' lo dice lo stesso, con la versione che c'e' (3.11.2).
    finestra.impostazioni["ytdlp_controllato"] = ""
    monkeypatch.setattr(indirizzi, "aggiorna_ytdlp", lambda avanza=None: None)
    monkeypatch.setattr(indirizzi, "versione_di_ytdlp", lambda: "2026.10.26")
    finestra._controlla_ytdlp()
    assert finestra._righe[-1].startswith("yt-dlp è già all'ultima versione, 2026.10.26: lo ricontrollo domani")


def test_i_menu_e_le_copie_degli_indirizzi(finestra, con_ytdlp, monkeypatch):
    _risposte(monkeypatch, {YOUTUBE: INFO_YOUTUBE})
    finestra._apri_l_indirizzo(YOUTUBE)
    brano = finestra.archivio.indirizzi.brani[0]
    voci = [etichetta for etichetta, _azione in finestra._voci_del_menu({"tipo": "brano", "playlist": finestra.archivio.indirizzi, "brano": brano})]
    assert voci == ["Riproduci", "Sposta su", "Sposta giù", "Sposta in cima", "Sposta in fondo", "Saltato", "Togli dalla playlist", "Aggiungi alla playlist",
        "Aggiungi ai preferiti", "Copia l'indirizzo", "Apri un indirizzo"]
    voci = [etichetta for etichetta, _azione in finestra._voci_del_menu({"tipo": "playlist", "playlist": finestra.archivio.indirizzi})]
    assert voci[:2] == ["Riproduci", "Apri un indirizzo"] and "Rinomina" not in voci and "Elimina" not in voci
    finestra.archivio.in_rete.append(Playlist("Album", indirizzo=ALBUM))
    voci = [etichetta for etichetta, _azione in finestra._voci_del_menu({"tipo": "playlist", "playlist": finestra.archivio.in_rete[0]})]
    assert voci[:3] == ["Riproduci", "Rileggi dal sito", "Copia l'indirizzo"] and "Elimina" in voci
    # F4 e Aggiungi alla playlist tengono il titolo.
    finestra._ai_preferiti(brano)
    preferito = finestra.archivio.preferiti_in_rete.brani[0]
    assert preferito.titolo == "Me at the zoo" and preferito is not brano and finestra.archivio.preferiti.brani == []
    finestra._aggiungi(None, [brano.copia()], nome="Dal sito")
    assert finestra.archivio.playlist[-1].brani[0].titolo == "Me at the zoo"
    # La ricerca trova il titolo negli Indirizzi.
    assert (brano, "Indirizzi") in finestra._brani_degli_indirizzi()


def test_il_segnalibro_e_la_ripresa_di_un_indirizzo(finestra, con_ytdlp, monkeypatch):
    _risposte(monkeypatch, {YOUTUBE: INFO_YOUTUBE})
    finestra._apri_l_indirizzo(YOUTUBE)
    brano = finestra.archivio.indirizzi.brani[0]
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda self: YOUTUBE))
    monkeypatch.setattr(type(finestra.motore), "posizione", property(lambda self: 7.0))
    finestra._comando_metti_il_segnalibro()
    segno = finestra.impostazioni["segnalibro"]
    assert segno["lista"] == "indirizzi" and segno["titolo"] == "Me at the zoo" and "Me at the zoo, a 0:07" in finestra._righe[-1]
    assert finestra._dove_sta_il_segnalibro(segno)[:2] == (finestra.archivio.indirizzi, brano)
    stato = finestra._stato_da_riprendere()
    assert stato["tipo"] == "indirizzi" and stato["percorso"] == YOUTUBE
    # Alla riapertura il flusso si richiede, e il brano va in pausa al suo punto.
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda self: None))
    indirizzi.dimentica(YOUTUBE)
    finestra.impostazioni["ripresa"] = {**stato, "posizione": 7.0}
    finestra.riprendi()
    assert con_ytdlp[-1] == (YOUTUBE, 7.0, True) and finestra.coda.corrente is brano


def test_maiuscolo_h_torna_al_segnalibro_di_un_indirizzo(finestra, con_ytdlp, monkeypatch, suoni_annotati):
    # Rilievo R4 della revisione 1 (3.31.4): Maiuscolo con H chiedeva al disco
    # se l'indirizzo era un file, e rispondeva sempre che il file non c'era piu'.
    _risposte(monkeypatch, {YOUTUBE: INFO_YOUTUBE})
    finestra._apri_l_indirizzo(YOUTUBE)
    brano = finestra.archivio.indirizzi.brani[0]
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda self: YOUTUBE))
    monkeypatch.setattr(type(finestra.motore), "posizione", property(lambda self: 7.0))
    finestra._comando_metti_il_segnalibro()
    assert "radio" not in finestra.impostazioni["segnalibro"] and "diretto" not in finestra.impostazioni["segnalibro"]
    del con_ytdlp[:]
    finestra._comando_vai_al_segnalibro()
    assert con_ytdlp == [(YOUTUBE, 7.0, False)] and finestra.coda.corrente is brano and finestra.coda.playlist is finestra.archivio.indirizzi
    assert "al_segnalibro" in suoni_annotati and finestra._righe[-1].rsplit(" ", 1)[0] == "Dal segnalibro, a 0:07."
    # Tolto dagli Indirizzi, suona da solo, col titolo che il segnalibro tiene.
    finestra.archivio.indirizzi.brani.clear()
    finestra._comando_vai_al_segnalibro()
    assert con_ytdlp[-1] == (YOUTUBE, 7.0, False) and finestra.coda.corrente is not brano
    assert (finestra.coda.corrente.percorso, finestra.coda.corrente.titolo, finestra.coda.playlist.nome) == (YOUTUBE, "Me at the zoo", "Me at the zoo")
    # Fuori dalle sue liste non ha una cartella da dire.
    finestra.impostazioni["segnalibro"].update(lista="disco", nome="", indice=-1)
    finestra._comando_segnalibro()
    assert finestra._righe[-1].rsplit(" ", 1)[0].startswith("Segnalibro su Me at the zoo, a 0:07") and "cartella" not in finestra._righe[-1]
    # Un indirizzo che si apre senza yt-dlp, come quelli di un M3U, resta tale.
    diretto = Brano("https://podcast.example/puntata", titolo="Puntata 12", diretto=True)
    finestra._suona(Playlist("file aperto", [diretto], cartella=""), diretto)
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda self: diretto.percorso))
    finestra._comando_metti_il_segnalibro()
    assert finestra.impostazioni["segnalibro"]["diretto"] is True and impostazioni._segnalibro_valido(finestra.impostazioni["segnalibro"])
    monkeypatch.setattr(indirizzi, "_diretti", {})
    finestra._comando_vai_al_segnalibro()
    assert con_ytdlp[-1] == (diretto.percorso, 7.0, False) and finestra.coda.corrente.diretto and finestra.coda.corrente.titolo == "Puntata 12"


def test_la_ripresa_di_un_indirizzo_che_non_si_apre_resta_in_pausa(finestra, con_ytdlp, monkeypatch):
    # Gabriele, 3 dicembre 2026 (3.30.3): prima la riprova dell'errore faceva
    # suonare dall'inizio il brano ripreso, e se non si apriva partiva il
    # seguente. Ora si richiede il flusso, in pausa al suo punto, poi ci si ferma.
    chiamate = []
    _risposte(monkeypatch, {YOUTUBE: INFO_YOUTUBE}, chiamate)
    brano = finestra.archivio.metti_l_indirizzo(Brano(YOUTUBE, titolo="Me at the zoo"))
    finestra.archivio.metti_l_indirizzo(Brano(GOOGLEVIDEO, titolo="Il seguente"))
    finestra.coda.imposta(finestra.archivio.indirizzi, brano)
    finestra._riprendi_l_indirizzo(brano, 30.0)
    assert con_ytdlp == [(YOUTUBE, 30.0, True)] and len(chiamate) == 1
    finestra._brano_in_errore(YOUTUBE)
    assert con_ytdlp[-1] == (YOUTUBE, 30.0, True) and len(con_ytdlp) == 2 and len(chiamate) == 2
    assert any("Me at the zoo non si è aperto: lo richiedo a youtube.com, e resta in pausa." in riga for riga in finestra._righe[-3:])
    # Non si apre nemmeno cosi': la console lo dice, e niente parte.
    finestra._brano_in_errore(YOUTUBE)
    assert len(con_ytdlp) == 2 and len(chiamate) == 2 and finestra._avanzamento_dopo_errore is None and finestra.coda.corrente is brano
    assert finestra._righe[-1].startswith("Me at the zoo, che suonava l'ultima volta, non si apre: X riprova.")
    dati = finestra._statistiche.dati
    assert dati["conti"]["riprese_all_avvio_riprovate"] == 1 and dati["conti"]["riprese_all_avvio_fallite"] == 1
    # L'avvio e il suono della ripresa contano una volta sola.
    assert dati["modi"]["ripresa_all_avvio"] == 1 and dati["eventi"]["ripresa_all_avvio"] == 1 and dati["conti"]["errori_di_riproduzione"] == 1
    assert any("richiesti al sito perché non si aprivano 1, e rimasti chiusi anche così 1." in riga for riga in finestra._statistiche.righe("3.30.3"))
    # Aperta dal motore, la ripresa e' finita: un errore dopo e' quello di
    # sempre, che richiede il flusso e fa suonare il brano.
    finestra._riprendi_l_indirizzo(brano, 30.0)
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda self: YOUTUBE))
    finestra._brano_caricato()
    assert finestra._ripresa_da_rifare is None
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda self: None))
    finestra._brano_in_errore(YOUTUBE)
    assert con_ytdlp[-1] == (YOUTUBE, None, False)
    # V, o un altro brano, chiudono la ripresa che aspetta il motore.
    finestra._riprendi_l_indirizzo(brano, 30.0)
    assert finestra._ripresa_da_rifare == (brano, 30.0, False)
    finestra._comando_stop()
    assert finestra._ripresa_da_rifare is None
    # Anche X o C dalla pausa la chiudono: il brano e' aperto, e un errore
    # dopo e' quello di sempre (revisione della 3.30.3, per lo speaker Cast,
    # che apre il brano con il suo avviso).
    finestra._riprendi_l_indirizzo(brano, 30.0)
    finestra._conta_la_ripartenza()
    assert finestra._ripresa_da_rifare is None


def test_la_ripresa_riprovata_si_ferma_con_v_e_con_l_errore_di_yt_dlp(finestra, con_ytdlp, monkeypatch):
    # Revisione della 3.30.3: V mentre il flusso si richiede lo lascia
    # perdere, come per X; e se la richiesta fallisce gia' in yt-dlp, la
    # ripresa e' fallita, con il motivo, e niente parte.
    import finestra as modulo

    tabella = {YOUTUBE: INFO_YOUTUBE}
    _risposte(monkeypatch, tabella)
    brano = finestra.archivio.metti_l_indirizzo(Brano(YOUTUBE, titolo="Me at the zoo"))
    finestra.coda.imposta(finestra.archivio.indirizzi, brano)
    finestra._riprendi_l_indirizzo(brano, 30.0)
    in_attesa = []
    monkeypatch.setattr(modulo, "indirizzi_in_disparte", lambda lavoro, al_termine: in_attesa.append((lavoro, al_termine)))
    finestra._brano_in_errore(YOUTUBE)
    finestra._comando_stop()
    assert "Stop: l'indirizzo non suona." in finestra._righe[-1]
    lavoro, al_termine = in_attesa.pop()
    al_termine(lavoro())
    assert len(con_ytdlp) == 1 and finestra._ripresa_da_rifare is None and "Riprendo" not in finestra._righe[-1]
    # Di nuovo, con yt-dlp che dice di no alla richiesta.
    monkeypatch.setattr(modulo, "indirizzi_in_disparte", lambda lavoro, al_termine: al_termine(lavoro()))
    finestra._riprendi_l_indirizzo(brano, 30.0)
    tabella[YOUTUBE] = "Video unavailable"
    indirizzi.dimentica(YOUTUBE)
    finestra._brano_in_errore(YOUTUBE)
    assert finestra._righe[-1].startswith("Me at the zoo, che suonava l'ultima volta, non si apre: Video unavailable. X riprova.")
    assert len(con_ytdlp) == 2 and finestra._avanzamento_dopo_errore is None and finestra.coda.corrente is brano
    conti = finestra._statistiche.dati["conti"]
    assert conti["riprese_all_avvio_riprovate"] == 2 and conti["riprese_all_avvio_fallite"] == 1 and conti["errori_di_riproduzione"] == 1


def test_lo_speaker_che_apre_il_brano_chiude_la_ripresa(finestra, monkeypatch):
    # Revisione della 3.30.3: l'avviso del caricamento del lettore lontano va
    # a _brano_caricato, come quello del motore.
    import finestra as modulo

    class Filo:
        """Il filo del collegamento, eseguito subito."""

        def __init__(self, target, **_opzioni):
            self.target = target

        def start(self):
            self.target()

    avvisi, rimandati = {}, []

    def lettore(*_argomenti, **chiavi):
        avvisi.update(chiavi)
        raise OSError("bastano gli avvisi")

    with monkeypatch.context() as m:
        m.setattr(finestra, "_ricerca_cast", types.SimpleNamespace(connetti=lambda *_a, **_c: None, ferma=lambda: None))
        m.setattr(modulo.threading, "Thread", Filo)
        m.setattr(modulo.trasmissione, "Server", lambda *_argomenti: types.SimpleNamespace(ferma=lambda: None))
        m.setattr(modulo.trasmissione, "indirizzo_verso", lambda _indirizzo: "127.0.0.1")
        m.setattr(modulo.lontano, "LettoreLontano", lettore)
        m.setattr(modulo.wx, "CallAfter", lambda funzione, *argomenti, **_chiavi: rimandati.append((funzione, argomenti)))
        finestra._collega_lo_speaker({"uuid": "u", "nome": "Cucina", "indirizzo": "192.168.1.9"})
        avvisi["al_caricamento"]()
    assert rimandati[-1] == (finestra._brano_caricato, (True,))
    finestra._speaker_in_collegamento = None


def test_le_tracce_dello_speaker_non_chiudono_la_ripresa(finestra, con_ytdlp, monkeypatch):
    # Seconda revisione della 3.30.3: con lo speaker collegato, le tracce
    # del karaoke e dei sottotitoli, e il lettore ombra, arrivano prima che
    # lo speaker abbia aperto il flusso, con l'avviso alle_tracce_lontane
    # del motore. Quell'avviso non chiude la ripresa: l'errore del flusso
    # che arriva dopo la richiede ancora, in pausa. Lo decide chi avvisa,
    # non lo stato dello speaker, che puo' cambiare in mezzo (terza
    # revisione). L'avviso del lettore del PC, che ha aperto il brano, la chiude.
    import finestra as modulo

    _risposte(monkeypatch, {YOUTUBE: INFO_YOUTUBE})
    brano = finestra.archivio.metti_l_indirizzo(Brano(YOUTUBE, titolo="Me at the zoo"))
    finestra.coda.imposta(finestra.archivio.indirizzi, brano)
    finestra._riprendi_l_indirizzo(brano, 30.0)
    rimandati = []
    monkeypatch.setattr(finestra, "_aggiorna_il_video", lambda: None)
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda self: YOUTUBE))
    with monkeypatch.context() as m:
        m.setattr(modulo.wx, "CallAfter", lambda funzione, *argomenti: rimandati.append((funzione, argomenti)))
        finestra.motore._testi_lontani.avvisa_le_tracce()
    funzione, argomenti = rimandati.pop()
    assert (funzione, argomenti) == (finestra._brano_caricato, (False,))
    funzione(*argomenti)
    assert finestra._ripresa_da_rifare == (brano, 30.0, False)
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda self: None))
    finestra._brano_in_errore(YOUTUBE)
    assert con_ytdlp[-1] == (YOUTUBE, 30.0, True) and finestra._ripresa_da_rifare == (brano, 30.0, True)
    # L'avviso del lettore del PC dice che il brano e' aperto.
    monkeypatch.setattr(type(finestra.motore), "in_corso", property(lambda self: YOUTUBE))
    with monkeypatch.context() as m:
        m.setattr(modulo.wx, "CallAfter", lambda funzione, *argomenti: rimandati.append((funzione, argomenti)))
        finestra.motore._avvisi.al_caricamento()
    funzione, argomenti = rimandati.pop()
    assert (funzione, argomenti) == (finestra._brano_caricato, ())
    funzione(*argomenti)
    assert finestra._ripresa_da_rifare is None


# I Preferiti in rete, issue 41 (3.4.0).


def test_i_preferiti_in_rete_nell_archivio(tmp_path):
    """Indirizzi e radio hanno la loro categoria; quelli messi nei Preferiti
    prima della 3.4.0 ci passano da soli, e il file li ricorda."""
    archivio = Archivio(str(tmp_path / "Playlist.json"))
    with open(archivio.percorso, "w", encoding="utf-8") as f:
        json.dump({"versione": 1, "playlist": [], "preferiti": {"nome": "Preferiti", "brani": [{"percorso": r"C:\a.mp3", "saltato": False},
            {"percorso": YOUTUBE, "saltato": False, "titolo": "Me at the zoo"}, {"percorso": r"C:\b.mp3", "saltato": False}]}}, f)
    archivio.carica()
    assert [b.percorso for b in archivio.preferiti.brani] == [r"C:\a.mp3", r"C:\b.mp3"]
    assert [b.titolo for b in archivio.preferiti_in_rete.brani] == ["Me at the zoo"] and archivio.preferiti_in_rete.nome == "Preferiti in rete"
    assert archivio.preferiti_per(Brano(ALBUM)) is archivio.preferiti_in_rete and archivio.preferiti_per(Brano(r"C:\c.mp3")) is archivio.preferiti
    assert archivio.nei_preferiti(Brano(YOUTUBE)) is archivio.preferiti_in_rete.brani[0] and archivio.nei_preferiti(Brano(r"C:\a.mp3")) is not None
    archivio.salva()
    di_nuovo = Archivio(archivio.percorso)
    di_nuovo.carica()
    assert [b.titolo for b in di_nuovo.preferiti_in_rete.brani] == ["Me at the zoo"] and len(di_nuovo.preferiti.brani) == 2
    assert YOUTUBE in di_nuovo.percorsi()


def test_i_preferiti_in_rete_nella_plancia(finestra, con_ytdlp, monkeypatch, suoni_annotati):
    _risposte(monkeypatch, {YOUTUBE: INFO_YOUTUBE})
    finestra.archivio.preferiti.brani.append(Brano(r"C:\musica\a.mp3"))
    finestra._apri_l_indirizzo(YOUTUBE)
    brano = finestra.archivio.indirizzi.brani[0]
    finestra._ai_preferiti(brano)
    assert finestra._righe[-1].startswith("Me at the zoo è nei Preferiti in rete, che ora hanno 1 brano.") and suoni_annotati[-1] == "preferito_aggiunto"
    assert [b.percorso for b in finestra.archivio.preferiti.brani] == [r"C:\musica\a.mp3"]
    finestra._ai_preferiti(brano)
    assert "è già nei Preferiti" in finestra._righe[-1] and len(finestra.archivio.preferiti_in_rete.brani) == 1
    # Nei Preferiti, in cima, il ramo dei Preferiti in rete; l'etichetta dice quanti sono.
    assert finestra.albero.GetItemText(finestra.nodo_preferiti).endswith(", e 1 in rete")
    finestra.albero.Expand(finestra.nodo_preferiti)
    figli = list(finestra._figli(finestra.nodo_preferiti))
    assert finestra.albero.GetItemText(figli[0]).startswith("Preferiti in rete, brani: 1") and finestra.albero.GetItemText(figli[1]) == "a.mp3"
    in_rete = finestra._dati(figli[0])
    assert in_rete["playlist"] is finestra.archivio.preferiti_in_rete and finestra._nodo_della_playlist(in_rete["playlist"]) == figli[0]
    voci = [etichetta for etichetta, _azione in finestra._voci_del_menu(in_rete)]
    assert "Rinomina" not in voci and "Elimina" not in voci
    finestra._cancella(figli[0])
    assert finestra._righe[-1].startswith("I Preferiti non si eliminano") and finestra.archivio.preferiti_in_rete.brani
    # X sui Preferiti suona i brani dei file; quelli in rete li suona il loro ramo.
    assert [b.percorso for _pl, b, _n in finestra._brani_della_voce(finestra._dati(finestra.nodo_preferiti), {})] ==[r"C:\musica\a.mp3"]
    finestra._riproduci_playlist(finestra.archivio.preferiti_in_rete)
    assert con_ytdlp[-1][0] == YOUTUBE and finestra.coda.playlist is finestra.archivio.preferiti_in_rete
    assert finestra._nome_della_lista(finestra.archivio.preferiti_in_rete) == "Preferiti in rete"
    assert finestra._stato_da_riprendere()["tipo"] == "preferiti_in_rete"
    assert finestra._lista_da_riprendere({"tipo": "preferiti_in_rete"}) is finestra.archivio.preferiti_in_rete
    # La ricerca nei Preferiti in rete trova i loro brani.
    finestra._seleziona(finestra._nodo_della_playlist(finestra.archivio.preferiti_in_rete))
    dove, brani, _cartelle = finestra._ramo_della_ricerca()
    assert dove == "nei Preferiti in rete" and [b.percorso for b, _nome in brani] == [YOUTUBE]


# La ricerca dei contenuti (issue 47, 3.9.0).


def test_la_ricerca_legge_yt_dlp_una_riga_alla_volta(tmp_path, monkeypatch):
    righe = [json.dumps({"url": "https://www.youtube.com/watch?v=a", "title": "Caruso", "duration": 340, "uploader": "Lucio Dalla"}).encode() + b"\n",
        b"non json\n", json.dumps({"title": "senza indirizzo"}).encode() + b"\n",
        json.dumps({"url": "https://api.soundcloud.com/tracks/1", "title": "Caruso live", "duration": 297.8}).encode() + b"\n"]
    lanciati = []

    class Processo:
        def __init__(self, comando, **_chiavi):
            lanciati.append(comando)
            # YouTube risponde con le righe, SoundCloud con niente.
            self.stdout, self.returncode = iter(righe if len(lanciati) == 1 else []), 0
            self.stderr = io.BytesIO(b"")

        def wait(self):
            return 0

        def kill(self):
            pass

    monkeypatch.setattr(indirizzi, "ytdlp_presente", lambda: True)
    monkeypatch.setattr(indirizzi.subprocess, "Popen", Processo)
    trovati = []
    assert indirizzi.cerca("lucio dalla caruso", trovati.append) == 2
    assert trovati == [("https://www.youtube.com/watch?v=a", "Caruso", 340.0, "Lucio Dalla"), ("https://api.soundcloud.com/tracks/1", "Caruso live", 297.8, None)]
    assert "-j" in lanciati[0] and "-J" not in lanciati[0]
    # Un motore alla volta, con le voci della pagina (3.10.0).
    assert lanciati[0][-3:] == ["--playlist-items", "1:20", "ytsearch20:lucio dalla caruso"]
    assert lanciati[1][-3:] == ["--playlist-items", "1:10", "scsearch10:lucio dalla caruso"]
    lanciati.clear()
    assert indirizzi.cerca("caruso", lambda _r: None, pagina=1) == 2
    assert lanciati[0][-3:] == ["--playlist-items", "21:40", "ytsearch40:caruso"] and lanciati[1][-3:] == ["--playlist-items", "11:20", "scsearch20:caruso"]


def _ricerca_finta(monkeypatch, risposte):
    """Popen finto per la ricerca: risposte da' le voci per l'ultimo argomento
    di yt-dlp, la ricerca; quelle che mancano non trovano niente."""
    lanciati = []

    class Processo:
        def __init__(self, comando, **_chiavi):
            lanciati.append(comando)
            voci = next((v for chiave, v in risposte.items() if comando[-1].startswith(chiave)), [])
            self.stdout, self.returncode = iter(json.dumps(v).encode() + b"\n" for v in voci), 0
            self.stderr = io.BytesIO(b"")

        def wait(self):
            return 0

        def kill(self):
            pass

    monkeypatch.setattr(indirizzi, "ytdlp_presente", lambda: True)
    monkeypatch.setattr(indirizzi.subprocess, "Popen", Processo)
    return lanciati


def test_youtube_music_di_riserva_e_anteprime_tolte(monkeypatch):
    # Rocco Hunt (Gabriele, 3.16.0 e 3.16.1): YouTube chiede l'eta' e non da'
    # niente, YouTube Music si', e SoundCloud ha l'anteprima da 30 secondi.
    musica = "https://music.youtube.com/search?q=Rocco+Hunt+-+Nu+juorno+buono#"
    lanciati = _ricerca_finta(monkeypatch, {
        musica + "songs": [{"url": "https://music.youtube.com/watch?v=_2WK_z8QMnA", "title": "Nu juorno buono"}],
        musica + "videos": [{"url": "https://music.youtube.com/watch?v=mt2QuQcb2oU", "title": "Nu juorno buono"}],
        "scsearch": [{"url": "https://api.soundcloud.com/tracks/254230696", "title": "Nu juorno buono", "duration": 30.0, "uploader": "Rocco Hunt"},
            {"url": "https://api.soundcloud.com/tracks/136205738", "title": "Nu juorno buono (Cover)", "duration": 173.086, "uploader": "Salvo G36"},
            {"url": "https://soundcloud.com/qualcuno/breve", "title": "Breve", "duration": 30.5}]})
    trovati, conti = [], []
    assert indirizzi.cerca("Rocco Hunt - Nu juorno buono", trovati.append, conta=lambda nome, quanto: conti.append((nome, quanto))) == 4
    assert [c[-1] for c in lanciati] == ["ytsearch20:Rocco Hunt - Nu juorno buono", musica + "songs", musica + "videos", "scsearch10:Rocco Hunt - Nu juorno buono"]
    assert [c[-3:-1] for c in lanciati[1:3]] == [["--playlist-items", "1:10"]] * 2
    # Gli indirizzi di YouTube Music diventano quelli di YouTube.
    assert trovati == [("https://www.youtube.com/watch?v=_2WK_z8QMnA", "Nu juorno buono", None, None),
        ("https://www.youtube.com/watch?v=mt2QuQcb2oU", "Nu juorno buono", None, None),
        ("https://api.soundcloud.com/tracks/136205738", "Nu juorno buono (Cover)", 173.086, "Salvo G36"),
        ("https://soundcloud.com/qualcuno/breve", "Breve", 30.5, None)]
    assert sorted(conti) == [("anteprime_tolte", 1), ("ricerche_di_riserva", 1), ("risultati_di_riserva", 2)]
    # La pagina seguente chiede a YouTube Music le voci seguenti.
    lanciati.clear()
    indirizzi.cerca("Rocco Hunt - Nu juorno buono", lambda _r: None, pagina=1)
    assert [c[-3:-1] for c in lanciati[1:3]] == [["--playlist-items", "11:20"]] * 2


def test_youtube_music_solo_quando_youtube_non_da_niente(monkeypatch):
    lanciati = _ricerca_finta(monkeypatch, {"ytsearch": [{"url": "https://www.youtube.com/watch?v=a", "title": "Caruso", "duration": 30.0}]})
    conti = []
    # Un video di YouTube di 30 secondi resta: le anteprime sono solo di SoundCloud.
    assert indirizzi.cerca("caruso", lambda _r: None, conta=lambda nome, quanto: conti.append(nome)) == 1
    assert [c[-1] for c in lanciati] == ["ytsearch20:caruso", "scsearch10:caruso"] and conti == []
    # Fermata dopo YouTube, YouTube Music non parte.
    lanciati_prima = _ricerca_finta(monkeypatch, {})
    assert indirizzi.cerca("caruso", lambda _r: None, fermo=lambda: bool(lanciati_prima)) == 0
    assert [c[-1] for c in lanciati_prima] == ["ytsearch20:caruso"]


def test_la_ricerca_legge_gli_errori_mentre_arrivano(monkeypatch):
    # Rilievo R87: yt-dlp con lo stderr pieno da' le sue righe solo se lo
    # stderr si legge intanto; e se trovato solleva, il processo si ferma.
    import threading

    letti, fermati = threading.Event(), []

    class Errori:
        def read(self):
            letti.set()
            return b"WARNING: lento\n"

    class Processo:
        def __init__(self, _comando, **_chiavi):
            self.returncode, self.stderr, self.stdout = 0, Errori(), self._righe()

        def _righe(self):
            # Con la pipe dello stderr piena, yt-dlp non scrive altro.
            if letti.wait(2):
                yield json.dumps({"url": "https://www.youtube.com/watch?v=a", "title": "A"}).encode() + b"\n"
                yield json.dumps({"url": "https://www.youtube.com/watch?v=b", "title": "B"}).encode() + b"\n"

        def wait(self):
            return 0

        def kill(self):
            fermati.append(self)

    monkeypatch.setattr(indirizzi.subprocess, "Popen", Processo)
    trovati = []
    assert indirizzi._cerca_con("ytsearch20:x", "1:20", trovati.append, None, 30) == (2, "")
    assert [t[1] for t in trovati] == ["A", "B"] and fermati == []

    def rotto(_trovato):
        raise RuntimeError("la finestra si chiude")

    with pytest.raises(RuntimeError):
        indirizzi._cerca_con("ytsearch20:x", "1:20", rotto, None, 30)
    assert len(fermati) == 1


def test_youtube_music_quando_youtube_sbaglia(monkeypatch):
    # YouTube dice di no, YouTube Music trova: nessun errore.
    lanciati = []

    class Processo:
        def __init__(self, comando, **_chiavi):
            lanciati.append(comando)
            sbaglia = comando[-1].startswith("ytsearch")
            voci = [{"url": "https://music.youtube.com/watch?v=x", "title": "X"}] if "#songs" in comando[-1] else []
            self.stdout = iter(json.dumps(v).encode() + b"\n" for v in voci)
            self.returncode = 1 if sbaglia else 0
            self.stderr = io.BytesIO(b"ERROR: [youtube:search] HTTP Error 429: Too Many Requests" if sbaglia else b"")

        def wait(self):
            return self.returncode

        def kill(self):
            pass

    monkeypatch.setattr(indirizzi, "ytdlp_presente", lambda: True)
    monkeypatch.setattr(indirizzi.subprocess, "Popen", Processo)
    assert indirizzi.cerca("x", lambda _r: None) == 1
    assert len(lanciati) == 4


def test_cerca_contenuti_negli_indirizzi_e_i_dieci_secondi(finestra, con_ytdlp, monkeypatch):
    import types

    import finestra as modulo

    finestra.albero.Expand(finestra.nodo_indirizzi)
    primo = next(iter(finestra._figli(finestra.nodo_indirizzi)))
    assert finestra.albero.GetItemText(primo) == "Cerca contenuti"

    class Campo:
        def __init__(self, *argomenti):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *argomenti):
            return False

        def ShowModal(self):
            return modulo.wx.ID_OK

        def GetValue(self):
            return "  lucio   dalla "

    def cerca(testo, trovato, fermo=None, pagina=0, conta=None):
        assert testo == "lucio dalla" and not fermo()
        if pagina == 0:
            # I conti per le statistiche (3.16.0 e 3.16.1).
            conta("anteprime_tolte", 2)
            trovato(("https://www.youtube.com/watch?v=a", "Caruso", 340.0, "Lucio Dalla"))
            trovato(("https://www.youtube.com/watch?v=b", "Attenti al lupo", None, None))
            return 2
        if pagina == 1:
            trovato(("https://www.youtube.com/watch?v=c", "Piazza grande", 260.0, "Lucio Dalla"))
            return 1
        return 0

    monkeypatch.setattr(modulo, "DialogoTesto", Campo)
    monkeypatch.setattr(modulo.indirizzi, "cerca", cerca)
    finestra._comando_cerca_contenuti()
    voce = finestra._voce_dei_contenuti()
    assert finestra.albero.GetItemText(voce) == "Ricerca di lucio dalla, 2 risultati"
    assert finestra.albero.GetItemParent(voce) == finestra.nodo_indirizzi and list(finestra._figli(finestra.nodo_indirizzi))[1] == voce
    figli = list(finestra._figli(voce))
    assert len(figli) == 3 and finestra.albero.GetItemText(figli[0]).startswith("Caruso, Lucio Dalla")
    assert "Ricerca di lucio dalla finita: 2 risultati." in finestra._righe[-1]
    # In fondo Mostra altri risultati (3.10.0): la pagina seguente arriva in fondo.
    assert finestra.albero.GetItemText(figli[2]) == "Mostra altri risultati"
    finestra._seleziona(figli[2])
    finestra._invio(types.SimpleNamespace(GetItem=finestra._voce_corrente))
    figli = list(finestra._figli(voce))
    assert [finestra.albero.GetItemText(v).split(",")[0] for v in figli] == ["Caruso", "Attenti al lupo", "Piazza grande", "Mostra altri risultati"]
    assert "Un altro risultato per lucio dalla: ora sono 3." in finestra._righe[-1] and finestra._voce_corrente() == figli[1]
    finestra._altri_contenuti()
    assert "Non ci sono altri risultati per lucio dalla." in finestra._righe[-1]
    assert [finestra.albero.GetItemText(v).split(",")[0] for v in finestra._figli(voce)] == ["Caruso", "Attenti al lupo", "Piazza grande"]
    figli = list(finestra._figli(voce))[:2]
    assert [e for e, _a in finestra._voci_del_menu(finestra._dati(figli[0]))] == ["Riproduci", "Aggiungi alla playlist", "Aggiungi ai preferiti", "Copia l'indirizzo", "Cerca contenuti"]
    assert finestra._statistiche.dati["conti"]["contenuti_trovati"] == 3 and finestra._statistiche.dati["conti"]["contenuti_altri"] == 2
    assert finestra._statistiche.dati["conti"]["anteprime_tolte"] == 2
    # Il ramo si rifa' con gli Indirizzi: Cerca contenuti e i risultati restano in cima.
    finestra._popola_playlist()
    finestra.albero.Expand(finestra.nodo_indirizzi)
    assert [finestra.albero.GetItemText(v) for v in finestra._figli(finestra.nodo_indirizzi)][:2] == ["Cerca contenuti", "Ricerca di lucio dalla, 3 risultati"]
    # Suonato per un minuto di fila (3.10.1) entra negli Indirizzi; una pausa fa ricominciare il conto.
    pl = finestra._contenuti_trovati["playlist"]
    brano = pl.brani[0]
    finto = types.SimpleNamespace(in_corso=brano.percorso, posizione=0.0, in_pausa=False, volume=100)
    orologio = [100.0]
    monkeypatch.setattr(finestra, "motore", finto)
    # Lo scatto delle statistiche leggerebbe il motore vero.
    monkeypatch.setattr(finestra, "_scatto_delle_statistiche", lambda: None)
    monkeypatch.setattr(finestra, "coda", types.SimpleNamespace(playlist=pl, corrente=brano))
    monkeypatch.setattr(modulo.time, "monotonic", lambda: orologio[0])

    def secondi(n, pausa_a=None):
        for i in range(n):
            orologio[0] += 1.0
            finto.in_pausa = i == pausa_a
            if not finto.in_pausa:
                finto.posizione += 1.0
            finestra._guarda_l_indirizzo()

    # La pausa al sesto secondo: il conto riparte dal settimo.
    secondi(8, pausa_a=5)
    assert not finestra.archivio.indirizzi.brani
    secondi(58)
    assert not finestra.archivio.indirizzi.brani
    secondi(1)
    assert [b.percorso for b in finestra.archivio.indirizzi.brani] == [brano.percorso]
    assert finestra._statistiche.dati["conti"]["indirizzi_tenuti"] == 1
    # L'avviso nella console (3.9.1).
    assert finestra._righe[-1].startswith("Caruso, Lucio Dalla: un minuto di ascolto di fila, ora è negli Indirizzi.")
    secondi(20)
    assert len(finestra.archivio.indirizzi.brani) == 1
    # L'etichetta degli Indirizzi (Gabriele, 3.16.2): con il ramo aperto
    # cambia quando si riapre, insieme ai brani; prima restava al conto vecchio.
    nodo = finestra.nodo_indirizzi
    # Le etichette dei brani chiedono alla coda il loop A-B.
    monkeypatch.setattr(finestra, "coda", types.SimpleNamespace(playlist=pl, corrente=brano, loop_playlist=None, punto_a=None, punto_b=None))
    assert finestra.albero.IsExpanded(nodo) and "brani: 0" in finestra.albero.GetItemText(nodo)
    finestra.albero.Collapse(nodo)
    finestra.albero.Expand(nodo)
    assert "brani: 1 " in finestra.albero.GetItemText(nodo)
    assert [finestra.albero.GetItemText(v).split(",")[0] for v in finestra._figli(nodo)][2:] == ["Caruso"]
    # Con il ramo chiuso il conto nuovo arriva subito.
    finestra.albero.Collapse(nodo)
    secondo = pl.brani[1]
    finto.in_corso, finto.posizione = secondo.percorso, 0.0
    monkeypatch.setattr(finestra, "coda", types.SimpleNamespace(playlist=pl, corrente=secondo, loop_playlist=None, punto_a=None, punto_b=None))
    secondi(62)
    assert len(finestra.archivio.indirizzi.brani) == 2 and "brani: 2 " in finestra.albero.GetItemText(nodo)
    finestra.albero.Expand(nodo)
    assert [finestra.albero.GetItemText(v).split(",")[0] for v in finestra._figli(nodo)][2:] == ["Attenti al lupo", "Caruso"]
    monkeypatch.undo()


def test_gli_indirizzi_sono_al_piu_cento():
    from playlist import INDIRIZZI_MASSIMI, Archivio, Brano

    archivio = Archivio("x.json")
    for n in range(INDIRIZZI_MASSIMI + 3):
        archivio.metti_l_indirizzo(Brano(f"https://x.it/{n}", titolo=str(n)))
    archivio.metti_l_indirizzo(Brano("https://x.it/50", titolo="di nuovo"))
    assert len(archivio.indirizzi.brani) == INDIRIZZI_MASSIMI and archivio.indirizzi.brani[0].titolo == "di nuovo"
    assert archivio.indirizzi.brani[1].titolo == str(INDIRIZZI_MASSIMI + 2)


def test_lo_schedario_si_salva_in_disparte(tmp_path, monkeypatch):
    # Rilievo R31 della revisione 1 (3.31.32): lo schedario si salvava con
    # json.dump nel filo della finestra, a ogni coda vuota; con 125 mila
    # schede, 0,72 secondi fermi. Ora json.dumps, e la scrittura in un filo a
    # parte; il file resta quello di prima.
    import threading

    schedario = Schedario(str(tmp_path / "Schedario.json"))
    schedario.metti_la_scheda(YOUTUBE, indirizzi.scheda_dell_info(INFO_YOUTUBE))
    fili = []
    vera = schedario._scrivi

    def annota(dati):
        fili.append(threading.current_thread())
        vera(dati)

    monkeypatch.setattr(schedario, "_scrivi", annota)
    schedario.salva_in_disparte()
    schedario._scrittura.join()
    assert fili and fili[0] is not threading.main_thread()
    with open(schedario.percorso, encoding="utf-8") as f:
        letto = json.load(f)
    assert letto["schede"][YOUTUBE] == schedario.scheda(YOUTUBE)
    di_nuovo = Schedario(schedario.percorso)
    di_nuovo.carica()
    assert di_nuovo.scheda(YOUTUBE) == schedario.scheda(YOUTUBE)


def test_lo_schedario_in_disparte_non_si_accavalla(tmp_path, monkeypatch):
    # Con la scrittura di prima ancora in corso, quella nuova si salta: lo
    # schedario resta da salvare, e salva(), all'uscita, aspetta e scrive.
    import threading

    schedario = Schedario(str(tmp_path / "Schedario.json"))
    schedario.metti_la_scheda(YOUTUBE, indirizzi.scheda_dell_info(INFO_YOUTUBE))
    via = threading.Event()
    vera = schedario._scrivi
    scritture = []

    def lenta(dati):
        via.wait(10)
        scritture.append(sorted(dati["schede"]))
        vera(dati)

    monkeypatch.setattr(schedario, "_scrivi", lenta)
    schedario.salva_in_disparte()
    prima = schedario._scrittura
    schedario.metti_la_scheda("https://x.it/altro", indirizzi.scheda_dell_info(INFO_YOUTUBE))
    schedario.salva_in_disparte()
    assert schedario._scrittura is prima and schedario._modificato
    via.set()
    schedario.salva()
    assert not prima.is_alive() and not schedario._modificato
    assert scritture == [[YOUTUBE], sorted([YOUTUBE, "https://x.it/altro"])]
    di_nuovo = Schedario(schedario.percorso)
    di_nuovo.carica()
    assert di_nuovo.scheda("https://x.it/altro") is not None


def test_lo_schedario_in_disparte_dice_il_guasto(tmp_path):
    # Il disco che rifiuta: l'errore arriva a chi l'ha chiesto, e lo
    # schedario resta da salvare.
    cartella = tmp_path / "non_c_e"
    schedario = Schedario(str(cartella / "Schedario.json"))
    schedario.metti_la_scheda(YOUTUBE, indirizzi.scheda_dell_info(INFO_YOUTUBE))
    guasti = []
    schedario.salva_in_disparte(guasti.append)
    schedario._scrittura.join()
    assert len(guasti) == 1 and isinstance(guasti[0], OSError) and schedario._modificato
    with pytest.raises(OSError):
        schedario.salva()
    assert schedario._modificato
    os.makedirs(cartella)
    schedario.salva()
    assert os.path.isfile(schedario.percorso) and not schedario._modificato


def test_solo_le_cifre_da_0_a_9(tmp_path):
    # Rilievo R40 della revisione 1 (3.31.40): isdigit vale anche per ² e ³
    # e per le altre cifre in apice, che int rifiuta con ValueError. Dove il
    # controllo precedeva int, un tag, un filtro o una risposta strana davano
    # un problema interno invece del ramo previsto.
    import http.client
    import io

    import diretta
    import marcatori
    import schedario
    import trasmissione

    assert schedario._anno("rifatto ²⁰²⁶, uscito nel 1999") == 1999
    with pytest.raises(filtro.ErroreFiltro):
        filtro.Filtro("y>²")
    assert trasmissione._intervallo("bytes=²-", 100) is None
    assert trasmissione._intervallo("bytes=-²", 100) is None

    class Presa:
        def makefile(self, _modo):
            return io.BytesIO(b"ICY \xc2\xb200 OK\r\n")

    with pytest.raises(http.client.BadStatusLine):
        diretta._RispostaIcy(Presa())._read_status()
    m = marcatori.Marcatori(str(tmp_path / "Marcatori.json"))
    k = marcatori.chiave(r"C:\m\a.mp3", 100.0)
    m.aggiungi(k, 1.0, r"C:\m\a.mp3")["nome"] = "M²"
    assert m.aggiungi(k, 5.0, r"C:\m\a.mp3")["nome"] == "M1"
    assert "anno" not in indirizzi.scheda_dell_info(dict(INFO_YOUTUBE, release_year="²⁰²⁶"))["tag"]
    s = statistiche.Statistiche(str(tmp_path / "Statistiche.json"))
    pagina = statistiche.Pagina(s, "", None, None, {}, {}, {})
    assert pagina.descrizione_del_tasto("²") == "" and pagina.descrizione_del_tasto("Maiuscolo con ³") == ""
    assert pagina.descrizione_del_tasto("3") == "una delle prime dieci playlist"


def test_un_indirizzo_con_la_parentesi_quadra_spaiata_non_e_un_indirizzo():
    # Rilievo R86: urlsplit solleva ValueError; ora l'indirizzo non vale, e
    # Ctrl con V dice che negli appunti non c'e' un indirizzo.
    import diretta

    assert indirizzi.dagli_appunti("guarda http://[abc/x") is None
    assert indirizzi.dagli_appunti("http://[abc/x e poi https://www.rai.it/radio") == "https://www.rai.it/radio"
    assert indirizzi.indirizzo_scritto("http://[abc/x") is None and indirizzi.dagli_appunti("http://rai.it:porta/x") is None
    assert indirizzi.sito("http://[abc/x") == "http://[abc/x" and not indirizzi.diretto("http://[abc/x.mp3")
    assert not diretta.da_leggere("http://[abc/x")
