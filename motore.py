# MeTeOra, il motore di riproduzione: libmpv, e i SID in tempo reale.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 30/09/2026: nasce con la tappa 1, dai prototipi della tappa 0. Nella 1.51.0 la scheda audio della musica, letta e scelta. Nella 1.55.0 due lettori, velocita', tono, equalizzatore e dissolvenza incrociata (tappa 4, issue 15); nella 1.55.1 i comandi ai lettori diventano asincroni, e a fine brano la finestra non aspetta piu' il mezzo secondo in cui mpv svuota l'uscita. Nella 1.58.0 stop, pausa, ripresa, X da capo e marker sfumano con la dissolvenza accesa; nella 1.58.4 le discese arrivano allo zero prima di fermarsi. Nella 1.61.1 i SID partono prima. Nella 1.62.0 attesa_del_sid. Nella 1.62.2 due lettori sullo stesso SID ne condividono la resa. Nella 1.62.4 OPZIONI_DI_BASE, anche per la sonda dello schedario. Nella 1.63.0 il video in una finestra, le tracce e i sottotitoli (tappa 7). Nella 1.65.0 i MIDI resi da FluidSynth (tappa 8). Nella 1.66.0 la musica delle console con libgme. Nella 1.67.0 il file lasciato o rinominato per Rinomina file. Nella 1.82.0 il testo del karaoke come traccia in memoria, senza i .lrc caricati da mpv, e due sottotitoli uguali di fila detti tutti e due. Nella 1.83.0 il tempo che resta al sottotitolo, per la barra braille a blocchi. Nella 1.83.3 la durata vera di Musepack e DSF, da mutagen. Nella 1.93.0 i capitoli che libmpv vede. Nella 1.95.0 l'attenuazione, per la sfumatura del timer di spegnimento. Nella 1.96.0 il volume uniforme con ReplayGain. Nella 1.96.11 suona con a_volume_pieno. Nella 1.102.2 (issue 22) il ricampionamento con soxr, le bande compensate, il preamplificatore nella catena e il volume oltre 100 con il limitatore. Nella 1.102.3 rubberband quando velocita' o tono sono cambiati, con il tono fatto da lui (issue 20). Nella 1.116.0 alle_uscite, quando cambiano le uscite audio di mpv, e all_uscita_persa, quando il brano si ferma perche' l'uscita non si apre piu'. Nella 1.117.0 il lettore lontano, uno speaker Cast al posto delle schede, e converti_in_flac. Nella 2.7.0 sorgente_wav e passaggio_in_pcm, il WAV in RAM al posto del FLAC su disco. Nella 2.7.4 il WAV in RAM sempre a 16 bit, che lo speaker suona bene anche a 96 kHz. Nella 3.0.0 i testi passano da lingua.py, per le traduzioni. Nella 3.2.0 gli indirizzi in rete: il flusso di yt-dlp, con le intestazioni e l'audio a parte, anche per lo speaker. Nella 3.3.0 le dirette senza durata, riconosciute anche da sole, e il titolo in onda dai metadati ICY. Nella 3.5.0 caratteristiche(), per le registrazioni che si adattano alla sorgente. Nella 3.8.0 i sottotitoli dei siti, con sub-files. Nella 3.11.0 le dirette HTTP lette da diretta.py, con il protocollo diretta://, il titolo in onda da li' e il ripiego su libmpv. Nella 3.17.0 il testo del karaoke anche con lo speaker Cast, seguito dalla sua posizione. Nella 3.18.0 i blocchi del karaoke per la vista a tutto schermo. Nella 3.19.0 il lettore ombra dello speaker, per i sottotitoli dei video. Nella 3.26.9 i flussi dei siti chiesti a pezzi, il flusso rinnovato dal convertitore dello speaker, la posizione attesa dello speaker per la finestra e la chiusura che aspetta lo stop allo speaker. Nella 3.26.14 i sottotitoli dei siti con lo speaker letti dal loro file, le tracce dei siti aggiunte una alla volta sul PC, e il sottotitolo che sposta solo la riga vuota non si ridice. Nella 3.26.24 i sottotitoli dei siti con lo speaker dopo il rinnovo del flusso, il rinnovo con il video, e l'uscita che aspetta anche gli speaker lasciati. Nella 3.26.25 la fine anticipata di un file del disco o della rete, ripreso dal punto. Nella 3.28.0 il testo letto dai video karaoke anche per gli indirizzi e per l'ombra dello speaker. Nella 3.30.3 alle_tracce_lontane, l'avviso delle tracce dello speaker e del lettore ombra, che non dice che lo speaker ha aperto il brano. Nella 3.31.22 i flussi resi in RAM che non si aprono arrivano a python-mpv come ValueError. Nella 3.31.76 il sorvegliante con il passo lungo e gli avvisi protetti. Nella 3.31.77 _Ritornelli, _Avanzamento, _opzioni_di_loadfile ed ERRORI_DI_LIBMPV. Nella 3.31.79 l'ombra con il lucchetto dell'uso. Nella 3.31.85 titolo_per_lo_speaker. Nella 3.31.104 i blocchi del karaoke tenuti in memoria. Nella 3.31.126 i protocolli dei flussi con protocolli.registra, in una copia sola. Nella 3.31.127 la conversione per lo speaker in funzioni di modulo, i testi dello speaker in _TestiLontani e gli avvisi in Avvisi.

"""Due lettori libmpv per tutti i formati.

I file normali li apre libmpv. I SID passano dal protocollo sid://, che
libmpv chiede a questo modulo: il brano si emula in un filo che corre in
anticipo e libmpv lo legge come un WAV. Cosi' volume, seek e fine del brano
funzionano allo stesso modo per tutti.

I lettori sono due, per la dissolvenza incrociata: uno e' l'attivo, quello
del brano in corso; l'altro resta fermo, oppure suona il brano che esce
durante una sfumatura, oppure tiene in pausa il brano seguente preparato
in anticipo. Fuori dalla dissolvenza suona solo l'attivo, come quando il
lettore era uno.

Ogni comando arriva ai lettori in modo asincrono, in fila: a fine brano
mpv svuota l'uscita per circa 0,4 secondi, e in quel tempo ogni chiamata
sincrona a quel lettore resta ferma (misurato: da 426 a 495 ms). Le
chiamate asincrone tornano subito e restano nell'ordine in cui sono
partite; per questo volume, muto, pausa e scheda il motore li ricorda da
se', e non li rilegge da mpv. Si leggono da mpv solo posizione e durata,
e mai da un lettore che sta finendo.

Velocita', tono ed equalizzatore valgono per tutti e due i lettori e per
tutti i brani. La catena dei filtri: il preamplificatore, l'equalizzatore
a sette bande, sopra il volume 100 il guadagno in piu' con il limitatore, e
in fondo il filtro del tempo. A velocita' e tono normali e' scaletempo2, che
li' lascia passare l'audio intatto; quando uno dei due cambia e' rubberband,
che tiene fermo il tono quando cambia la velocita' e fa da se' il tono.
Lasciando il normale o tornandoci la catena si riscrive, con un buco di
qualche centesimo di secondo; fra due velocita' o due toni diversi dal
normale niente si riscrive. Con le bande a zero, velocita' e tono normali e
il volume fino a 100 la catena lascia l'audio identico, campione per
campione. Il guadagno di una banda cambiato al
volo (af-command) mpv lo perde a ogni seek, a ogni brano nuovo e al cambio
di scheda: per questo la catena si riscrive, con i guadagni di adesso,
prima di ognuno di questi passi. Lo perde anche quando riapre l'uscita da
se', per esempio quando Windows cambia la scheda predefinita: li' la catena
si riscrive dopo, all'evento AUDIO_RECONFIG del lettore.

Gli eventi di libmpv e il sorvegliante della dissolvenza lavorano in fili
loro: chi riceve gli avvisi (alla_fine, all_errore, chiedi_il_seguente,
al_passaggio) deve riportarli nel filo della finestra, per esempio con
wx.CallAfter.
La scheda audio su cui suona la musica e' quella di dispositivo, da
scegliere fra quelle di dispositivi(); la sceglie schede_audio.applica.
"""

import contextlib
import dataclasses
import functools
import math
import os
import threading
import time
from collections.abc import Callable

import librerie  # noqa: F401

# isort: split
import mpv

import chip
import diretta
import formati
import indirizzi
import karaoke
import midi
import protocolli
import registro
import sid
import sottobrani
import valori
import wav_in_ram
from lingua import _

# La durata di un SID che non sta in nessun database: tre minuti, come fanno
# i lettori di SID.
DURATA_SID_PREDEFINITA = 180.0
# Oltre il 100 il volume amplifica, per gli audio registrati troppo bassi.
# mpv riceve al massimo 100; il di piu' lo da' la catena dei filtri, con il
# limitatore dopo (1.102.2).
VOLUME_MASSIMO = 300
VOLUME_PIENO = 100
# Il limitatore del volume oltre 100: tiene i picchi a -1 dBFS, lasciando
# spazio a quelli fra un campione e l'altro che il ricampionamento fa
# nascere; latency=1 ne toglie il ritardo. Misurato il 6 ottobre 2026: sui
# brani gia' forti, per esempio a -9 LUFS, +12 dB di volume diventano +2,5 dB
# veri senza saturare, dove tosando sarebbero stati il 16% dei campioni.
LIMITATORE = "alimiter@limite=limit=0.891:level=disabled:latency=1"
# Il filtro del tempo quando velocita' o tono sono cambiati (1.102.3, issue
# 20): rubberband con il motore R3, che fa anche il tono, senza il
# ricampionamento di mpv. scaletempo2 e' l'algoritmo WSOLA di Chromium,
# pensato per il parlato: tiene il seguito naturale del suono finche' resta
# entro 20 ms dal punto giusto, poi salta, e con la musica il passo ondeggia
# (a 1,05 suona a velocita' normale per 0,7 secondi, poi salta di 35 ms).
# Negli ascolti alla cieca di Gabriele del 6 ottobre 2026 scaletempo2 non ha
# mai vinto: 0 a 3 contro rubberband e 0 a 2 contro atempo di FFmpeg, che
# pero' sotto il tempo 0,5 (velocita' bassa e tono alto) sbaglia; ridurne
# l'intervallo di ricerca era peggio. A velocita' e tono normali resta
# scaletempo2, che li' non tocca l'audio: rubberband lo rielaborerebbe, e
# costa l'11-15% di un nucleo in stereo, contro lo 0,5%. Con formant=shifted
# il timbro si sposta con il tono, come faceva il ricampionamento: mpv parte
# con le formanti conservate, e un la puro alzato di un'ottava usciva quasi
# muto, come la musica dei SID e dei chip. rubberband aggiunge circa 40 ms di
# attacco morbido all'inizio del brano e 50 di silenzio alla fine.
FILTRO_DEL_TEMPO = "@tempo:rubberband"
# La larghezza delle bande dell'equalizzatore, come Q: circa un'ottava e un
# quarto, la distanza fra una banda e l'altra. Le bande vicine si sommano:
# senza compenso tutte a +6 davano fino a +8,5 dB, tutte a +12 fino a +17,6
# (impulso nella catena vera, 6 ottobre 2026); per questo i guadagni dei
# filtri sono compensati, vedi guadagni_compensati.
Q_DELLE_BANDE = 1.07
# La frequenza su cui si calcolano i guadagni compensati e il
# preamplificatore: a 44,1 kHz la curva differisce di centesimi di dB, e solo
# vicino alla banda dei 12000 Hz.
FREQUENZA_DEL_CALCOLO = 48000
# I giri di correzione dei guadagni compensati: ogni banda pesa sulle vicine
# per meno di un quinto, e una decina di giri bastano al decimillesimo.
GIRI_DEL_COMPENSO = 40
# Dove si cerca il punto piu' alto della curva: 200 frequenze da 20 Hz a
# 20 kHz, a passi uguali sulla scala logaritmica, e i centri delle bande.
_GRIGLIA_DELLA_CURVA = tuple(sorted({20 * 1000 ** (i / 199) for i in range(200)} | set(valori.FREQUENZE_DELLE_BANDE)))
# Quanto prima della fine del brano, oltre alla durata della dissolvenza, si
# chiede alla finestra il brano seguente: un SID impiega fino a mezzo secondo
# per partire. Secondi veri, non del brano: con la velocita' cambiano.
ANTICIPO_DEL_SEGUENTE = 1.5
# Quanto prima della fine si ferma chi esce: l'evento di fine arriva circa
# 0,4 secondi prima della fine che si sente, e da li' il lettore svuota
# l'uscita senza rispondere. Fermato prima, quell'attesa non c'e'.
MARGINE_DI_FINE = 0.5
# Ogni quanti secondi il sorvegliante guarda la dissolvenza.
PASSO_DEL_SORVEGLIANTE = 0.02
# Il passo piu' lungo, quando la fine del brano e' lontana o il brano e' in
# pausa: meta' del tempo che manca alla soglia, fra i due passi (3.31.76,
# rilievo R81). Un salto, una pausa, un brano nuovo o la velocita' cambiata
# lo interrompono.
PASSO_LUNGO_DEL_SORVEGLIANTE = 1.0
# Quanto si aspetta, al piu', che libmpv apra un file per dirne la durata,
# prima del WAV in RAM per uno speaker Cast (2.7.0), e poi la frequenza dei
# campioni, che arriva quando il decodificatore e' pronto.
ATTESA_DELLA_DURATA = 15.0
ATTESA_DEL_FORMATO = 2.0
# Quanto la chiusura del motore, all'uscita di MeTeOra, aspetta al piu' che i
# comandi allo speaker Cast arrivino, lo stop e la chiusura compresi
# (revisione del 15 novembre 2026): sono in fila a un filo demone, dietro un
# salto che lo speaker puo' confermare fino a 10 secondi dopo, e il processo
# finiva prima, con lo speaker che suonava ancora.
ATTESA_DELLO_SPEAKER_ALL_USCITA = 2.0
# Una fine che arriva piu' di tanti secondi prima della durata del file, per
# un file sul disco o in una cartella di rete, e' una lettura interrotta, non
# la fine: un video sull'Iliadbox passava al seguente a 56 minuti su 110,
# senza errori (collaudo di Gabriele, 18 novembre 2026). Si riprende da li'
# una volta; se si ferma di nuovo nello stesso punto, quella e' la sua fine,
# come per un MP3 senza intestazione la cui durata libmpv stima, e si passa
# al seguente, dicendolo. Dopo un salto, per esempio oltre la fine, non vale.
FINE_ANTICIPATA = 15.0
DOPO_UN_SALTO = 3.0
_FINE_NORMALE = mpv.MpvEventEndFile.EOF
_FINE_PER_ERRORE = mpv.MpvEventEndFile.ERROR
# L'errore con cui mpv chiude il brano quando non riesce ad aprire l'uscita
# audio: provato il 22 ottobre 2026 dandogli, mentre suonava, un'uscita che
# non esiste. Il brano finisce con questo errore, e ridargli un'uscita buona
# non lo fa ripartire. E' quello che succede quando si spengono le cuffie
# Bluetooth scelte per nome (1.116.0).
_USCITA_NON_APERTA = mpv.ErrorCode.AO_INIT_FAILED
# Le opzioni di ogni istanza di libmpv di MeTeOra, anche della sonda dello
# schedario. Gli script interni di mpv (interfaccia a schermo, console,
# statistiche...) a MeTeOra non servono, e caricandoli LuaJIT solleva
# all'avvio eccezioni di Windows che gestisce da se', ma che il faulthandler
# di Python stampa come errori fatali.
# Il ricampionamento (1.102.2, issue 22): in WASAPI condiviso Windows accetta
# solo la frequenza del suo mixer, di solito 48 kHz, e mpv ricampiona da se'.
# Il suo predefinito, swresample a 16 punti con il taglio a 0,80, toglieva
# gli acuti (-2,9 dB a 18 kHz, -9 a 20); soxr con questo taglio e' piatto
# fino a 21 kHz in tutte e due le direzioni, con distorsione e rumore a
# -148 dB e i ripiegamenti a -151, e costa un quarto in piu' di un calcolo
# gia' trascurabile. Il taglio va scritto: senza, mpv passa a soxr il suo.
RICAMPIONAMENTO = "resampler=soxr,precision=28,cutoff=0.95"
OPZIONI_DI_BASE = {"vo": "null", "video": "no", "config": False, "ytdl": False, "input_default_bindings": False, "osc": False,
    "load_stats_overlay": False, "load_console": False, "load_auto_profiles": False, "load_select": False, "load_commands": False,
    "load_positioning": False, "load_context_menu": False, "input_vo_keyboard": False, "input_cursor": False,
    "audio_swresample_o": RICAMPIONAMENTO}
# I formati di cui libmpv stima la durata, dai pacchetti o dalla dimensione
# del file: quella vera la sa mutagen. Prova del 4 ottobre 2026 sui campioni
# di FFmpeg: i Musepack SV8 piu' corti fino a un secondo e mezzo, che con la
# dissolvenza perdevano la fine; i DSF piu' lunghi quanto pesano i loro tag.
DURATA_DA_MUTAGEN = frozenset({".mpc", ".dsf"})
# Il filtro che annerisce il fotogramma per leggere le tracce a immagini a
# video spento: una foto con i sottotitoli ha solo le loro lettere (1.80.0).
FILTRO_DEL_NERO = "lavfi=[drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill]"
# Un sottotitolo di testo uguale al precedente si ridice solo se il
# precedente e' cominciato almeno tanti secondi prima: un ritornello o due No
# di un film si', i cartelli ASS animati fotogramma per fotogramma no
# (revisione della 1.82.0: uno di tre secondi si diceva 44 volte).
RIPETIZIONE_MINIMA = 0.5
# Il karaoke dello speaker (3.17.0): ogni quanti secondi si guarda la
# posizione che lo speaker dice, per le righe del testo.
PASSO_DEL_KARAOKE_LONTANO = 0.1
# Il lettore ombra dello speaker (3.19.0): ogni quanti secondi segue la
# posizione dello speaker, e di quanti secondi puo' scostarsene prima di
# saltare al suo punto.
PASSO_DELL_OMBRA = 0.25
SCARTO_DELL_OMBRA = 0.4
# Il volume uniforme (1.96.0): la scelta delle impostazioni e l'opzione di
# mpv, che legge i tag ReplayGain dei file e vale subito, anche per il brano
# in corso.
REPLAYGAIN_DI_MPV = {"spento": "no", "brano": "track", "album": "album"}
_EVENTI_UTILI = frozenset({mpv.MpvEventID.START_FILE, mpv.MpvEventID.FILE_LOADED, mpv.MpvEventID.END_FILE, mpv.MpvEventID.AUDIO_RECONFIG})


def durata_del_sottobrano(percorso, sottobrano):
    """I secondi di un sottobrano: per i SID dal database della collezione,
    per le console da libgme; se non si sa, la durata predefinita."""
    durate = sottobrani.durate(percorso)
    durata = durate[sottobrano - 1] if durate and sottobrano <= len(durate) else None
    return durata if durata is not None else DURATA_SID_PREDEFINITA


def sottobrano_risolto(percorso, sottobrano=None):
    """Il sottobrano che il motore suona per un file e un sottobrano chiesto:
    per un SID o un file delle console quello chiesto, o l'iniziale, o il
    primo, entro i sottobrani; None per gli altri file e per quelli che non
    si leggono."""
    info = sottobrani.info(percorso)
    if not info:
        return None
    return min(sottobrano or info["iniziale"] or 1, max(1, info["sottobrani"]))


def _risposta_della_banda(frequenza, centro, guadagno):
    """Il guadagno in dB a frequenza di una banda a campana, con le formule
    dell'equalizer di FFmpeg con la larghezza in Q (quelle di RBJ). Il
    modello coincide con la catena vera al centesimo di dB."""
    if not guadagno:
        return 0.0
    a = 10 ** (guadagno / 40)
    w0 = 2 * math.pi * centro / FREQUENZA_DEL_CALCOLO
    alfa = math.sin(w0) / (2 * Q_DELLE_BANDE)
    coseno = math.cos(w0)
    z1 = complex(math.cos(2 * math.pi * frequenza / FREQUENZA_DEL_CALCOLO), -math.sin(2 * math.pi * frequenza / FREQUENZA_DEL_CALCOLO))
    z2 = z1 * z1
    sopra = (1 + alfa * a) - 2 * coseno * z1 + (1 - alfa * a) * z2
    sotto = (1 + alfa / a) - 2 * coseno * z1 + (1 - alfa / a) * z2
    return 20 * math.log10(abs(sopra) / abs(sotto))


def _curva(frequenza, guadagni):
    """Il guadagno in dB a frequenza di tutte le bande insieme."""
    return sum(_risposta_della_banda(frequenza, centro, g) for centro, g in zip(valori.FREQUENZE_DELLE_BANDE, guadagni, strict=True))


def guadagni_compensati(bande):
    """I guadagni da dare ai filtri perche' la curva intera, al centro di ogni
    banda, valga quanto la banda scritta (1.102.2). Le bande si sovrappongono:
    senza compenso tutte a +6 davano fino a +8,5 dB, e una banda sola alzava le
    vicine di 1 dB su 6. A ogni giro ogni filtro si corregge di quanto manca al
    suo centro; ogni banda pesa sulle vicine per meno di un quinto, e il conto
    converge in pochi giri. Con le bande a zero restano zero."""
    guadagni = [float(b) for b in bande]
    for _volta in range(GIRI_DEL_COMPENSO):
        errori = [b - _curva(centro, guadagni) for centro, b in zip(valori.FREQUENZE_DELLE_BANDE, bande, strict=True)]
        if max(abs(e) for e in errori) < 1e-4:
            break
        guadagni = [g + e for g, e in zip(guadagni, errori, strict=True)]
    return [round(g, 3) + 0.0 for g in guadagni]


def preamplificazione(guadagni):
    """Il guadagno in dB, zero o negativo, che porta il punto piu' alto della
    curva dei filtri a 0 dB: con le bande alzate il suono non satura. Misurato
    contro la catena vera al centesimo di dB (1.102.2)."""
    massimo = max(_curva(f, guadagni) for f in _GRIGLIA_DELLA_CURVA)
    return -round(massimo, 3) if massimo > 0 else 0.0


@functools.lru_cache(maxsize=32)
def _filtri_dell_equalizzatore(bande):
    """I guadagni compensati e il preamplificatore delle bande date, in una
    tupla: il conto costa un paio di millisecondi, e la catena si riscrive a
    ogni salto e a ogni brano con le stesse bande."""
    guadagni = guadagni_compensati(bande)
    return tuple(guadagni), preamplificazione(guadagni)


def guadagno_oltre_il_pieno(volume):
    """I dB in piu' di un volume oltre 100, con la legge cubica di mpv; 0 fino
    a 100."""
    return round(60 * math.log10(volume / VOLUME_PIENO), 3) if volume > VOLUME_PIENO else 0.0


def catena_dei_filtri(bande, oltre=0.0, tono=None):
    """La stringa af per mpv: il preamplificatore, le sette bande
    dell'equalizzatore con i guadagni compensati delle bande date, in dB, i dB
    oltre il volume 100 con il limitatore, se ce ne sono, e poi il filtro del
    tempo: scaletempo2 con tono None, a velocita' e tono normali; altrimenti
    rubberband, con il tono dato in semitoni.
    L'equalizzatore viene prima: con scaletempo2 davanti mpv segnala un errore
    al primo cambio di velocita'. Le bande hanno la larghezza in Q (t=q): con
    le ottave (t=o) l'uscita e' tutta NaN sui file a 8000, 16000 e 32000 Hz.
    precision=f64 evita la saturazione dentro il filtro sui file a 16 bit.
    Con le bande a zero e niente oltre 100 l'audio esce identico; il
    limitatore no, e per questo c'e' solo oltre 100."""
    guadagni, preamplificatore = _filtri_dell_equalizzatore(tuple(bande))
    filtri = [f"volume@pre=volume={preamplificatore:g}dB:precision=double"]
    filtri += [f"equalizer@b{i}=f={f}:t=q:w={Q_DELLE_BANDE}:g={g:g}:precision=f64" for i, (f, g) in enumerate(zip(valori.FREQUENZE_DELLE_BANDE, guadagni, strict=True))]
    if oltre > 0:
        filtri += [f"volume@oltre=volume={oltre:g}dB:precision=double", LIMITATORE]
    tempo = "scaletempo2" if tono is None else f"{FILTRO_DEL_TEMPO}=formant=shifted:pitch-scale={2 ** (tono / 12):.12g}"
    return f"@eq:lavfi=[{','.join(filtri)}],{tempo}"


def _durata_da_mutagen(percorso):
    """La durata letta da mutagen, o None se non la sa."""
    try:
        import mutagen

        info = getattr(mutagen.File(percorso), "info", None)
        return float(info.length) if info is not None and info.length else None
    except Exception:  # noqa: BLE001 - un file che mutagen non legge tiene la durata di libmpv
        return None


def _non_si_apre(apri, *argomenti):
    """Apre un flusso reso in RAM. python-mpv fa di ValueError un brano che
    non si apre; ogni altra eccezione, come l'OSError di un SID o di un MIDI
    rovinato, finisce nel suo ramo che chiama warnings.warn senza averlo
    importato, e il NameError si perde dentro la chiamata di ctypes, con un
    esito che non si sa (3.31.22, rilievo R21)."""
    try:
        return apri(*argomenti)
    except OSError as e:
        raise ValueError(str(e)) from e


def _apri_sid(uri):
    # sid://<sottobrano>/<secondi>/<percorso>
    sottobrano, secondi, percorso = uri[len("sid://"):].split("/", 2)
    return _non_si_apre(sid.apri_flusso, percorso, int(sottobrano), float(secondi))


def _apri_chip(uri):
    # chip://<sottobrano>/<secondi>/<percorso>, la musica delle console.
    sottobrano, secondi, percorso = uri[len("chip://"):].split("/", 2)
    return _non_si_apre(chip.apri_flusso, percorso, int(sottobrano), float(secondi))


# Le opzioni di loadfile per i flussi WAV resi in RAM, SID e MIDI. Il formato
# e' gia' detto, e l'intestazione WAV dice tutto il resto: senza probe-info e
# con probesize al minimo lavf non legge in anticipo secondi di flusso, che
# andrebbero prima resi. La partenza scende da circa 230 a circa 80 ms
# (tappa 5, 1.61.1).
_OPZIONI_DEL_FLUSSO = {"demuxer-lavf-format": "wav", "demuxer-lavf-probe-info": "no", "demuxer-lavf-probesize": "32",
    "cache": "no", "demuxer-readahead-secs": "1"}
# La durata di un MIDI di cui la mappa dei tempi non si legge.
DURATA_DI_RISERVA_DEL_MIDI = 180.0
# L'opzione di loadfile che fa chiedere a libmpv il flusso di un sito a pezzi
# di tanti byte, quando yt-dlp lo vuole, come YouTube (Gabriele, 15 novembre
# 2026: vedi indirizzi.Flusso.pezzo). La libmpv di MeTeOra scarica con curl:
# l'opzione di FFmpeg, stream-lavf-o request_size, qui non cambia niente
# (misura dell'esploratore del 15 novembre 2026).
OPZIONE_DEL_PEZZO = "curl-max-request-size"


def _indirizzo_nel_lettore(lettore, brano):
    """Per un libmpv di passaggio, come quelli dello speaker Cast: le liste di
    un indirizzo in rete scritte nel lettore, e l'indirizzo da aprire (3.2.0)."""
    if brano.intestazioni:
        lettore["http-header-fields"] = list(brano.intestazioni)
    if brano.audio:
        lettore["audio-files"] = list(brano.audio)
    # Un lettore di passaggio non ha il protocollo delle dirette: apre
    # l'indirizzo vero (3.11.0).
    if brano.indirizzo.startswith(f"{diretta.SCHEMA}://"):
        return diretta.indirizzo_vero(brano.indirizzo)
    return brano.indirizzo


# Un rinnovo alla volta per indirizzo: due ripartenze ravvicinate dello
# stesso WAV in RAM non chiamano yt-dlp due volte. indirizzo -> [lucchetto,
# quanti lo aspettano], con il suo lucchetto breve; la voce se ne va con
# l'ultimo. Uno solo per tutti faceva aspettare il rinnovo di un video, fino
# a indirizzi.ATTESA, anche agli altri brani, gia' pronti, e alle TV, che
# yt-dlp non lo usano (revisione del 15 novembre 2026).
_rinnovi = {}
_rinnovi_blocco = threading.Lock()


def _flusso_per_il_convertitore(percorso):
    """Per il convertitore dello speaker, nel suo filo, che non e' quello
    della finestra (Gabriele, 15 novembre 2026): il flusso di un indirizzo di
    un sito, rinnovato con yt-dlp se quello tenuto e' scaduto. Un flusso vale
    indirizzi.FLUSSO_VALIDO, venti minuti; una ripartenza del WAV in RAM dopo,
    per un salto fuori dalla finestra di RAM, apriva la pagina, che libmpv con
    ytdl spento non apre, e lo speaker restava nel silenzio fino alla fine del
    brano. Radio e file sono sempre pronti, e un flusso pronto non aspetta
    nessuno. Solleva ErroreIndirizzo se yt-dlp non trova il flusso."""
    if not formati.e_indirizzo(percorso) or indirizzi.pronto(percorso) is not None:
        return
    with _rinnovi_blocco:
        voce = _rinnovi.setdefault(percorso, [threading.Lock(), 0])
        voce[1] += 1
    try:
        with voce[0]:
            # Chi aspettava il rinnovo di un altro filo trova il flusso pronto.
            # Il flusso nuovo si chiede come quello scaduto, con il video se lo
            # aveva: rinnovato solo audio, prendeva il posto di quello con il
            # video, e tornando al PC il video non c'era piu' (revisione
            # dell'unione, 15 novembre 2026).
            if indirizzi.pronto(percorso) is None:
                indirizzi.risolvi(percorso, video=indirizzi.video_tenuto(percorso))
    finally:
        with _rinnovi_blocco:
            voce[1] -= 1
            if not voce[1]:
                _rinnovi.pop(percorso, None)


def _testo(valore):
    """Un valore come lo vuole il comando set di mpv."""
    if isinstance(valore, bool):
        return "yes" if valore else "no"
    return str(valore)


def _fra(valore, minimo, massimo):
    return max(minimo, min(massimo, valore))


def _righe_piene(testo):
    """Le righe di un sottotitolo che si vedono, senza gli spazi attorno e
    senza quelle vuote."""
    return [riga.strip() for riga in (testo or "").splitlines() if riga.strip()]


def _solo_spostato(testo, prima):
    """Vero se il sottotitolo testo ha le stesse righe di quello di prima, e
    cambia solo nelle righe vuote: non e' un sottotitolo nuovo. E' il cue di
    10 millesimi che YouTube mette fra due sottotitoli che scorrono: dopo una
    pausa, " \\nassai Ma tanto" diventa "assai Ma tanto\\n", e la finestra lo
    ridiceva come un ritornello (Gabriele, 15 novembre 2026, misurato sul
    video di Superquark: libmpv lo coglie solo qualche volta)."""
    righe = _righe_piene(testo)
    return bool(righe) and righe == _righe_piene(prima)


def _senza_ripetizioni(blocchi):
    """I blocchi dei sottotitoli di un sito seguiti allo speaker senza le
    ripetizioni che libmpv sul PC non direbbe (Gabriele, 15 novembre 2026):
    un blocco uguale a quello di prima, attaccato a lui e cominciato meno di
    RIPETIZIONE_MINIMA secondi dopo il cue di prima, diventa uno con lui,
    come i cartelli ASS animati della 1.82.0; uno cominciato dopo, come un
    ritornello, resta. Il confronto e' con l'inizio del cue di prima, come
    sul PC, dove sub-start cambia a ogni cue: con quello del blocco gia'
    unito un cartello di tre secondi si ridiceva ogni mezzo secondo
    (revisione del 15 novembre 2026)."""
    uniti = []
    inizio_di_prima = None
    for inizio, fine, testo in blocchi:
        if uniti and testo == uniti[-1][2] and inizio <= uniti[-1][1] + 0.001 and inizio - inizio_di_prima < RIPETIZIONE_MINIMA:
            uniti[-1] = (uniti[-1][0], max(uniti[-1][1], fine), testo)
        else:
            uniti.append((inizio, fine, testo))
        inizio_di_prima = inizio
    return uniti


class _Brano:
    """Dove sta un brano per libmpv: l'indirizzo, le opzioni di loadfile e,
    per i SID, il sottobrano scelto e quanti ce ne sono."""

    def __init__(self, percorso, sottobrano=None, inizio=None, banco_midi=None):
        self.percorso = percorso
        self.indirizzo = percorso
        self.opzioni = {"start": f"{inizio:.3f}"} if inizio else {}
        self.sottobrano = sottobrano_risolto(percorso, sottobrano)
        self.sottobrani = None
        # Un indirizzo in rete (3.2.0): libmpv apre il flusso che yt-dlp ha
        # trovato, con le intestazioni HTTP del sito e l'audio a parte dei
        # video. La finestra lo fa trovare prima di suonare; se non c'e' piu',
        # libmpv prova la pagina, e l'errore fa richiedere il flusso.
        self.intestazioni = self.audio = self.sottotitoli = ()
        # Una diretta, come una radio, non ha durata ne' fine (3.3.0).
        self.dal_vivo = False
        # Un indirizzo il cui flusso tenuto e' scaduto: il brano parte senza,
        # e con lo speaker il convertitore lo rinnova; i suoi sottotitoli
        # arrivano dal flusso rinnovato (revisione dell'unione, 15 novembre 2026).
        self.senza_flusso = False
        if formati.e_indirizzo(percorso):
            flusso = indirizzi.pronto(percorso)
            self.senza_flusso = flusso is None
            if flusso is not None:
                self.indirizzo, self.intestazioni, self.audio, self.dal_vivo = flusso.indirizzo, flusso.intestazioni, flusso.audio, flusso.dal_vivo
                # Una diretta HTTP la legge MeTeOra, con diretta.py: la lettura
                # di rete di libmpv rompeva i fotogrammi (issue 46, 3.11.0).
                if self.dal_vivo and not self.intestazioni and diretta.da_leggere(self.indirizzo):
                    self.indirizzo = diretta.indirizzo_per_mpv(self.indirizzo)
                # I sottotitoli del sito, come quelli di YouTube (3.8.0).
                self.sottotitoli = getattr(flusso, "sottotitoli", ())
                # Il flusso a pezzi, come lo vuole YouTube (15 novembre 2026):
                # le opzioni del brano arrivano ai lettori del PC, con le tracce
                # dei siti, e al convertitore dello speaker; l'ombra, che dalla
                # 3.26.14 apre solo i video sul disco, non le vede. Radio e file
                # non ce l'hanno.
                pezzo = getattr(flusso, "pezzo", None)
                if pezzo:
                    self.opzioni[OPZIONE_DEL_PEZZO] = str(int(pezzo))
        elif self.sottobrano is not None:
            self.sottobrani = max(1, sottobrani.info(percorso)["sottobrani"])
            secondi = durata_del_sottobrano(percorso, self.sottobrano)
            protocollo = "chip" if formati.e_chip(percorso) else "sid"
            self.indirizzo = f"{protocollo}://{self.sottobrano}/{max(1.0, secondi)}/{percorso}"
            self.opzioni.update(_OPZIONI_DEL_FLUSSO)
        elif banco_midi and formati.e_midi(percorso):
            # Un MIDI, con un banco di suoni: lo rende FluidSynth (tappa 8).
            # Senza banco lo legge libmpv da se', come prima della 1.65.0.
            secondi = (midi.durata(percorso) or DURATA_DI_RISERVA_DEL_MIDI) + midi.CODA
            self.indirizzo = f"midi://{secondi}/{percorso}"
            self.opzioni.update(_OPZIONI_DEL_FLUSSO)


class _Lettore:
    """Un'istanza di libmpv, con il suo protocollo sid, e il brano che vi e'
    caricato. I comandi partono tutti in modo asincrono, e restano in fila
    nell'ordine in cui sono partiti.

    Lo stato del brano lo tiene il Motore, sotto il suo lucchetto:
      percorso    il file caricato, None se non c'e' niente o e' finito;
      sottobrano  e sottobrani, per i SID;
      voce        il numero che mpv ha dato al brano caricato (la risposta
                  di loadfile), None finche' non arriva;
      pronto      vero quando il brano e' aperto (FILE_LOADED): solo allora
                  posizione e durata si leggono;
      finito      vero dopo la fine o l'errore del brano: il lettore sta
                  svuotando l'uscita, e non va interrogato.
    Ricorda anche l'ultima catena dei filtri scritta (af_scritto): se e'
    diversa da quella dei guadagni di adesso, il lettore ha avuto bande
    cambiate al volo, che mpv perde quando ricostruisce i filtri."""

    def __init__(self, motore, ao, volume, af, opzioni):
        self._motore = motore
        self.percorso = None
        self.sottobrano = self.sottobrani = None
        self.voce = None
        self.pronto = False
        self.finito = False
        self.volume_scritto = volume
        self.af_scritto = af
        # Le liste di un indirizzo in rete scritte nel lettore (3.2.0), e le
        # tracce dei sottotitoli del sito del brano caricato, che si
        # aggiungono quando e' aperto (Gabriele, 15 novembre 2026).
        self.liste_scritte = {}
        self.sottotitoli_del_sito = ()
        # Se il brano caricato e' una diretta, e il titolo in onda che la
        # radio manda nei metadati ICY (3.3.0).
        self.dal_vivo = False
        self.titolo_in_onda = None
        # Una diretta letta da diretta.py (3.11.0): il suo indirizzo vero, per
        # riaprirlo con libmpv se diretta.py non la apre, e le opzioni.
        self.diretta = False
        self.indirizzo_vero = None
        self.opzioni_caricate = ""
        self._avviata = None
        self._richieste = 0
        self.mpv = mpv.MPV(**{**OPZIONI_DI_BASE, "ao": ao, "keep_open": "no", "volume": volume, "volume_max": VOLUME_MASSIMO, "af": af, **opzioni})
        # Il flusso del SID caricato, per sapere quanto e' gia' reso: None
        # finche' mpv non lo apre, e a ogni brano nuovo.
        self.flusso = None
        # Con protocolli.registra i dati passano a libmpv in una copia sola,
        # non un byte alla volta come in python-mpv (3.31.126, rilievo R77).
        protocolli.registra(self.mpv, "sid", self._apri_sid)
        protocolli.registra(self.mpv, "midi", self._apri_midi)
        protocolli.registra(self.mpv, "chip", self._apri_chip)
        protocolli.registra(self.mpv, diretta.SCHEMA, self._apri_la_diretta)
        self.mpv.register_event_callback(functools.partial(motore._evento, self))
        # L'ultima posizione e l'ultima durata viste del brano aperto, per
        # riconoscere una fine anticipata (collaudo del 18 novembre 2026).
        self.ultima_posizione = self.ultima_durata = None
        self.mpv.observe_property("time-pos", self._posizione_vista)
        self.mpv.observe_property("duration", self._durata_vista)
        # I .lrc accanto ai brani li legge karaoke.py, con le strofe e senza i
        # tempi per parola: mpv non li carica da se' (1.82.0). Una libmpv
        # senza l'opzione li carica lei, e la traccia c'e' due volte.
        with contextlib.suppress(Exception):
            self.mpv["sub-auto-exts"] = [estensione for estensione in self.mpv["sub-auto-exts"] if estensione != "lrc"]
        # Il testo del karaoke del brano aperto, (fonte, righe), o None; il
        # formato imposto a libmpv per il brano, "wav" per quelli resi in RAM;
        # e se un'aggiunta della sua traccia e' in volo, e se va rifatta
        # quando torna: le aggiunte vanno una alla volta.
        self.karaoke = None
        self.formato_imposto = None
        # La durata vera, quando libmpv la stima male (DURATA_DA_MUTAGEN).
        self.durata_vera = None
        self.karaoke_in_volo = False
        self.karaoke_da_rifare = False
        # L'ultimo sottotitolo di testo visto e l'ultimo inizio: servono a
        # ridire due sottotitoli uguali di fila (1.82.0).
        self.ritornelli = _Ritornelli()

    def _apri_la_diretta(self, uri):
        """Una diretta letta da MeTeOra (3.11.0); il titolo in onda arriva dai
        suoi metadati ICY, che libmpv non vede piu'."""
        try:
            return diretta.Lettura(diretta.indirizzo_vero(uri), al_titolo=functools.partial(self._motore._titolo_nuovo, self))
        except Exception as e:
            # La rete fallisce in molti modi: per libmpv la diretta non si apre.
            raise ValueError(str(e)) from e

    def _apri_sid(self, uri):
        flusso = _apri_sid(uri)
        self.flusso = flusso
        return flusso

    def _apri_chip(self, uri):
        flusso = _apri_chip(uri)
        self.flusso = flusso
        return flusso

    def _apri_midi(self, uri):
        # midi://<secondi>/<percorso>: il banco e' quello del motore.
        secondi, percorso = uri[len("midi://"):].split("/", 1)
        flusso = _non_si_apre(midi.apri_flusso, percorso, self._motore.banco_midi, float(secondi))
        self.flusso = flusso
        return flusso

    def comando(self, *argomenti, risposta=None):
        """Un comando di mpv, asincrono. risposta(errore, esito) arriva nel
        filo degli eventi di questo lettore; senza, gli errori si ignorano."""
        if self._motore._chiuso:
            return
        self.mpv.command_async(*argomenti, callback=risposta or (lambda _errore, _esito: None))

    def imposta(self, nome, valore):
        """Una proprieta' di mpv, scritta in modo asincrono."""
        if nome == "volume":
            self.volume_scritto = valore
        elif nome == "af":
            self.af_scritto = valore
        self.comando("set", nome, _testo(valore))

    def carica(self, brano, in_pausa, volume, af):
        """Carica il brano al posto di quello che c'era. Pausa, volume e catena
        dei filtri si scrivono prima: il brano non deve suonare nemmeno un
        istante senza. Di quello che c'era non arrivera' piu' niente."""
        self.percorso = brano.percorso
        self.karaoke = None
        self.durata_vera = None
        self.sottotitoli_del_sito = brano.sottotitoli
        self.dal_vivo, self.titolo_in_onda = brano.dal_vivo, None
        self.formato_imposto = brano.opzioni.get("demuxer-lavf-format")
        self.karaoke_in_volo = self.karaoke_da_rifare = False
        self.ritornelli = _Ritornelli()
        self.sottobrano, self.sottobrani = brano.sottobrano, brano.sottobrani
        self.voce = None
        self.pronto = self.finito = False
        self.flusso = None
        self.ultima_posizione = self.ultima_durata = None
        self._richieste += 1
        numero = self._richieste
        self.imposta("pause", in_pausa)
        self.imposta("volume", volume)
        self.imposta("af", af)
        self._metti_le_liste(brano)
        opzioni = _opzioni_di_loadfile(brano.opzioni)
        self.diretta = brano.indirizzo.startswith(f"{diretta.SCHEMA}://")
        self.indirizzo_vero = diretta.indirizzo_vero(brano.indirizzo) if self.diretta else None
        self.opzioni_caricate = opzioni
        self.comando("loadfile", brano.indirizzo, "replace", "-1", opzioni, risposta=functools.partial(self._motore._caricato, self, numero))

    def _posizione_vista(self, _nome, valore):
        """time-pos, nel filo degli eventi: quella del brano aperto, non di
        quello di prima che si chiude."""
        if valore is not None and self.pronto and not self.finito:
            self.ultima_posizione = valore

    def _durata_vista(self, _nome, valore):
        if valore:
            self.ultima_durata = valore

    def ripiega_su_libmpv(self):
        """La diretta che diretta.py non ha aperto, per esempio perche'
        l'indirizzo porta a una lista: la riapre libmpv con l'indirizzo vero,
        che da qui resta a lui (3.11.0). Nel blocco del motore."""
        indirizzo, self.indirizzo_vero, self.diretta = self.indirizzo_vero, None, False
        diretta.a_libmpv(indirizzo)
        self.voce = None
        self._richieste += 1
        numero = self._richieste
        self.comando("loadfile", indirizzo, "replace", "-1", self.opzioni_caricate, risposta=functools.partial(self._motore._caricato, self, numero))

    def _metti_le_liste(self, brano):
        """Le intestazioni HTTP e l'audio a parte di un indirizzo in rete
        (3.2.0), o le liste vuote dopo un indirizzo: sono opzioni di tutto il
        lettore, e valgono per il brano dopo. Si scrivono una voce alla volta
        con change-list append, che non spezza le virgole di un'intestazione.
        I sottotitoli del sito non passano piu' da sub-files, che non da' il
        titolo: li aggiunge _aggiungi_i_sottotitoli_del_sito (Gabriele, 15
        novembre 2026)."""
        for nome, voci in (("http-header-fields", brano.intestazioni), ("audio-files", brano.audio)):
            if not voci and not self.liste_scritte.get(nome):
                continue
            self.comando("change-list", nome, "clr", "")
            for voce in voci:
                self.comando("change-list", nome, "append", voce)
            self.liste_scritte[nome] = bool(voci)

    def aggiungi_testo(self, srt, scelta, titolo, risposta=None):
        """Una traccia di sottotitoli SubRip in memoria, con scelta "auto" o
        "select" (1.82.0); da chiamare con il lucchetto del motore. Un brano
        reso in RAM, SID, MIDI o console, si apre con il formato WAV imposto,
        che vale anche per le tracce aggiunte: libmpv leggerebbe il testo come
        un WAV, e lo rifiuterebbe (banco del 4 ottobre 2026, sui .kar di
        Gabriele). Il formato imposto diventa quello dei sottotitoli, e resta
        cosi' fino al brano dopo, che ha le sue opzioni: questo e' gia' aperto,
        e libmpv non lo riapre. Rimetterlo subito non si puo': sub-add apre il
        file in disparte, e il comando dopo arriverebbe prima. Il lucchetto
        tiene questi comandi prima di un loadfile chiesto intanto, cosi' il
        formato vale per il brano che finisce, non per quello nuovo."""
        if self.formato_imposto:
            self.comando("set", "file-local-options/demuxer-lavf-format", "srt")
        self.comando("sub-add", "memory://" + srt, scelta, titolo, risposta=risposta)

    def ferma(self):
        """Ferma il brano. Di quello che c'era non arrivera' piu' niente."""
        self.percorso = None
        self.sottobrano = self.sottobrani = None
        self.voce = None
        self.pronto = False
        # La musica gia' resa di un SID puo' pesare decine di megabyte: il
        # riferimento si lascia anche qui, non solo al brano dopo (1.62.1).
        self.flusso = None
        self._richieste += 1
        self.comando("stop")

    def leggi(self):
        """Posizione e durata, lette da mpv in modo sincrono: da chiamare
        senza il lucchetto del motore. Una diretta non ha durata: quella che
        libmpv dice cresce con lei, pochi secondi avanti (3.3.0)."""
        if self.dal_vivo:
            return self.mpv.time_pos, None
        return self.mpv.time_pos, self.durata_vera or self.mpv.duration

    def chiudi(self):
        self.mpv.terminate()


class _Ombra:
    """Il lettore ombra dello speaker Cast (Gabriele, 3.19.0). Con lo speaker
    il video suona solo lassu', e libmpv non legge i suoi sottotitoli: questa
    libmpv muta, sull'uscita nulla e senza immagine, apre lo stesso brano e lo
    tiene al punto dello speaker, e i suoi sottotitoli, dentro il file o
    accanto, arrivano come sul PC. Solo per i video sul disco: quelli dei
    siti li legge dal loro file _sottotitoli_allo_speaker, senza scaricare
    l'audio una seconda volta (Gabriele, 15 novembre 2026). numero e' il
    brano dello speaker che ha aperto, pronto vale dal FILE_LOADED.
    al_testo(numero, testo) riceve ogni sottotitolo, al_caricamento() avvisa
    che le tracce ci sono. Le tracce a immagini non si danno: senza il video
    non si leggono."""

    def __init__(self, al_testo, al_caricamento):
        self.numero = None
        self.pronto = False
        self._al_testo, self._al_caricamento = al_testo, al_caricamento
        self._karaoke = None
        self.ritornelli = _Ritornelli()
        # Le chiamate a libmpv degli altri fili passano dal lucchetto: chiudi
        # aspetta quella in corso, e dopo nessuna parte piu'. Prima il filo
        # dell'ombra poteva leggere una proprieta' mentre l'uscita distruggeva
        # la maniglia (3.31.79, rilievo R84). terminate sta fuori dal
        # lucchetto: aspetta il filo degli eventi, che puo' chiedere le tracce.
        self._uso = threading.Lock()
        self._chiusa = False
        self.mpv = mpv.MPV(**{**OPZIONI_DI_BASE, "ao": "null", "keep_open": "yes", "mute": True})
        # I .lrc li legge karaoke.py, come per i lettori.
        with contextlib.suppress(Exception):
            self.mpv["sub-auto-exts"] = [estensione for estensione in self.mpv["sub-auto-exts"] if estensione != "lrc"]
        self.mpv.observe_property("sub-text", self._sottotitolo)
        self.mpv.observe_property("sub-start", self._inizio_del_sottotitolo)
        self.mpv.register_event_callback(self._evento)

    def carica(self, numero, brano, posizione, karaoke_del_brano=None):
        """Apre brano, un _Brano, dai secondi posizione, per il brano numero
        dello speaker; karaoke_del_brano, (testo SubRip, titolo), diventa la
        sua traccia del karaoke, come per i lettori."""
        with self._uso:
            if self._chiusa:
                return
            self.numero, self.pronto = numero, False
            self.ritornelli = _Ritornelli()
            self._karaoke = karaoke_del_brano
            # I sottotitoli dei siti non passano piu' dall'ombra, che riscaricava
            # tutto l'audio: li legge dal loro file _sottotitoli_allo_speaker
            # (Gabriele, 15 novembre 2026).
            for nome, voci in (("http-header-fields", brano.intestazioni), ("audio-files", brano.audio)):
                self.mpv.command("change-list", nome, "clr", "")
                for voce in voci:
                    self.mpv.command("change-list", nome, "append", voce)
            opzioni = dict(brano.opzioni)
            if posizione:
                opzioni["start"] = f"{posizione:.3f}"
            self.mpv.command("loadfile", brano.indirizzo, "replace", "-1", _opzioni_di_loadfile(opzioni))

    def _evento(self, evento):
        if evento.event_id.value != mpv.MpvEventID.FILE_LOADED or self.numero is None:
            return
        self.pronto = True
        if self._karaoke is not None:
            srt, titolo = self._karaoke
            with contextlib.suppress(Exception):
                self.mpv.command_async("sub-add", "memory://" + srt, "auto", titolo)
        self._al_caricamento()

    def segui(self, posizione, in_pausa):
        """Allo stesso punto dello speaker, in pausa con lui; un salto solo se
        si scosta piu' di SCARTO_DELL_OMBRA, e non mentre ne fa gia' uno."""
        if not self.pronto or posizione is None:
            return
        with self._uso:
            if self._chiusa:
                return
            try:
                if bool(self.mpv.pause) != bool(in_pausa):
                    self.mpv.pause = bool(in_pausa)
                if self.mpv.seeking:
                    return
                mia = self.mpv.time_pos
                if mia is None or abs(mia - posizione) > SCARTO_DELL_OMBRA:
                    # Come nei lettori: dopo un salto il sottotitolo si dice sempre.
                    self.ritornelli.testo = None
                    self.mpv.command_async("seek", f"{posizione:.3f}", "absolute+exact")
            except Exception:  # noqa: BLE001 - una libmpv che cambia brano intanto
                return

    def _sottotitolo(self, _nome, testo):
        """Come nei lettori: non quello che sposta solo le righe vuote
        (Gabriele, 15 novembre 2026)."""
        if self.ritornelli.testo_arrivato(testo) and self.numero is not None:
            self._al_testo(self.numero, testo)

    def _inizio_del_sottotitolo(self, _nome, inizio):
        """Un sottotitolo uguale al precedente si ridice, come nei lettori."""
        ripeti = self.ritornelli.inizio_arrivato(inizio)
        if ripeti and self.numero is not None:
            self._al_testo(self.numero, ripeti)

    def tracce(self):
        """Le tracce dei sottotitoli di testo, come le da' track-list."""
        from sottotitoli_ocr import CODEC_A_IMMAGINI

        with self._uso:
            if self._chiusa:
                return []
            try:
                elenco = self.mpv.track_list or []
            except Exception:  # noqa: BLE001 - una libmpv che cambia brano intanto
                return []
        return [traccia for traccia in elenco if traccia.get("type") == "sub" and traccia.get("codec") not in CODEC_A_IMMAGINI]

    def scegli(self, numero):
        with self._uso, contextlib.suppress(Exception):
            if not self._chiusa:
                self.mpv["sid"] = str(numero)

    def resto(self):
        """I secondi che restano al sottotitolo di adesso, o None."""
        with self._uso:
            if self._chiusa:
                return None
            try:
                fine, ora = self.mpv.sub_end, self.mpv.time_pos
            except Exception:  # noqa: BLE001 - niente sottotitolo
                return None
        return fine - ora if fine is not None and ora is not None and fine > ora else None

    def ferma(self, numero):
        """Ferma il brano numero, se e' ancora il suo."""
        with self._uso:
            if self._chiusa or self.numero != numero:
                return
            self.numero, self.pronto = None, False
            with contextlib.suppress(Exception):
                self.mpv.command("stop")

    def chiudi(self):
        with self._uso:
            if self._chiusa:
                return
            self._chiusa = True
            self.numero = None
        self.mpv.terminate()


def _opzioni_di_loadfile(opzioni):
    """Le opzioni di un brano come le vuole loadfile: chiave=valore, divise
    da virgole (3.31.77, rilievo R78)."""
    return ",".join(f"{chiave}={valore}" for chiave, valore in opzioni.items())


# Le eccezioni di una libmpv che si chiude, o che cambia brano, mentre la si
# legge (3.31.77, rilievo R78).
ERRORI_DI_LIBMPV = (mpv.ShutdownError, SystemError, RuntimeError, ValueError, TypeError, AttributeError)


class _Ritornelli:
    """Il sottotitolo di testo visto e il suo inizio, per i lettori e per
    l'ombra dello speaker: il testo che sposta solo le righe vuote non si
    dice, e un testo uguale al precedente, cominciato almeno
    RIPETIZIONE_MINIMA secondi dopo, si ridice (1.82.0; in una classe sola
    dalla 3.31.77, rilievo R78). nuovo e' vero se il testo e' arrivato dopo
    l'ultimo inizio."""

    def __init__(self):
        self.testo, self.nuovo, self.inizio = None, False, None

    def testo_arrivato(self, testo):
        """sub-text: vero se il testo va detto."""
        spostato = _solo_spostato(testo, self.testo)
        self.testo, self.nuovo = testo, True
        return bool(testo) and not spostato

    def inizio_arrivato(self, inizio):
        """sub-start: il testo da ridire, o None."""
        ripeti = None
        if inizio is not None:
            if not self.nuovo and self.inizio is not None and inizio - self.inizio >= RIPETIZIONE_MINIMA:
                ripeti = self.testo
            self.inizio = inizio
        self.nuovo = False
        return ripeti


class _Avanzamento:
    """Cio' che la sfumatura e il calo hanno in comune: la durata, decisa alla
    prima lettura, il tempo trascorso e l'ultima posizione letta (3.31.77,
    rilievo R78)."""

    def __init__(self, ampiezza):
        self.ampiezza = ampiezza
        self.durata = None
        self.trascorso = 0.0
        self.ultima = None

    def avanzamento(self):
        if self.durata is None:
            return 0.0
        return 1.0 if self.durata <= 0 else min(1.0, self.trascorso / self.durata)


class _Sfumatura(_Avanzamento):
    """Una dissolvenza in corso fra chi esce e chi entra. L'avanzamento si
    misura sulla posizione di chi entra, divisa per la velocita': la pausa
    la ferma, e un brano che tarda a partire non la fa cominciare. La durata
    si decide quando chi entra comincia a suonare."""

    def __init__(self, uscente, entrante, ampiezza=1.0):
        # L'ampiezza di chi esce quando la sfumatura comincia: 1, oppure meno
        # se usciva gia' da un'altra sfumatura.
        super().__init__(ampiezza)
        self.uscente = uscente
        self.entrante = entrante
        # Vero quando un passo ha gia' scritto la voce a zero per chi esce:
        # vedi _passo.
        self.zittita = False

    def ampiezze(self):
        """Le ampiezze di chi esce e di chi entra, a potenza costante."""
        angolo = self.avanzamento() * math.pi / 2
        return self.ampiezza * math.cos(angolo), math.sin(angolo)


class _Calo(_Avanzamento):
    """La voce di un lettore solo che scende fino al silenzio, o sale dal
    silenzio, con la dissolvenza accesa: per lo stop, la pausa e la ripresa
    (Gabriele, 2 ottobre 2026). Come la sfumatura, l'avanzamento si misura
    sulla posizione del brano divisa per la velocita', e la durata si decide
    alla prima lettura: la dissolvenza, ma non oltre cio' che resta al brano."""

    def __init__(self, lettore, sale, ampiezza):
        # L'ampiezza da cui parte: 1 a piena voce, 0 dalla pausa, o quella a
        # cui era arrivato un altro calo interrotto.
        super().__init__(ampiezza)
        self.lettore = lettore
        self.sale = sale
        # Vero quando un passo ha gia' scritto la voce a zero: vedi
        # _passo_dei_cali.
        self.zittito = False

    def ampiezza_ora(self):
        angolo = self.avanzamento() * math.pi / 2
        if self.sale:
            return self.ampiezza + (1.0 - self.ampiezza) * math.sin(angolo)
        return self.ampiezza * math.cos(angolo)


# La conversione per lo speaker Cast (2.7.0): il WAV in RAM di un brano che
# lo speaker non suona da se'. Fino alla 3.31.126 erano metodi del Motore;
# dello stato dei lettori non usano niente, e il banco dei MIDI lo riceve
# chi chiama (3.31.127, rilievo R82).


def sorgente_wav(percorso, sottobrano=None, banco_midi=None):
    """Il WAV in RAM del brano, per uno speaker Cast che non lo legge da
    se' (2.7.0): una wav_in_ram.SorgenteWav, con la frequenza e i bit della
    sorgente, che il convertitore comincia a riempire subito. Solleva
    ValueError se la durata del brano non si sa, OSError se la pipe non
    si crea."""
    durata, frequenza, bit = formato_da_convertire(percorso, sottobrano, banco_midi)
    if not durata:
        raise ValueError(f"la durata di {percorso} non si sa")
    emulato = sottobrano_risolto(percorso, sottobrano) is not None or bool(banco_midi and formati.e_midi(percorso))
    return wav_in_ram.SorgenteWav(lambda secondi, uscita, alla_fine, frequenza, bit: passaggio_in_pcm(
        percorso, sottobrano, secondi, uscita, alla_fine, frequenza, bit, banco_midi), durata, emulato, frequenza=frequenza, bit=bit)

def durata_da_convertire(percorso, sottobrano=None, banco_midi=None):
    """I secondi del brano da dichiarare nel WAV in RAM, o None."""
    return formato_da_convertire(percorso, sottobrano, banco_midi)[0]

def formato_da_convertire(percorso, sottobrano=None, banco_midi=None):
    """(durata, frequenza, bit) del WAV in RAM del brano. I sottobrani e i
    MIDI resi con il banco escono da MeTeOra a 48 kHz e 16 bit, con la
    durata dal database o dalla mappa dei tempi con la coda. Gli altri
    file si aprono in pausa con libmpv: la frequenza della sorgente,
    portata a quelle che lo speaker suona, sempre a 16 bit, perche' i WAV
    a 24 bit lo speaker li suona gracchianti (prova di Gabriele su
    GabryBar del 5 novembre 2026, prototipi/prova_formati_wav.py); la
    durata dei Musepack e dei DSF da mutagen. La durata e' None se non si
    sa. Un indirizzo di un sito si apre con le opzioni del brano, come il
    flusso a pezzi di YouTube, e con il flusso rinnovato se e' scaduto (15
    novembre 2026): la sonda apriva YouTube a richiesta aperta, e
    aspettava da 0,6 a 1,2 secondi invece di 0,1."""
    risolto = sottobrano_risolto(percorso, sottobrano)
    if risolto is not None:
        return max(1.0, durata_del_sottobrano(percorso, risolto)), wav_in_ram.FREQUENZA, 16
    if banco_midi and formati.e_midi(percorso):
        return (midi.durata(percorso) or DURATA_DI_RISERVA_DEL_MIDI) + midi.CODA, wav_in_ram.FREQUENZA, 16
    _flusso_per_il_convertitore(percorso)
    brano = _Brano(percorso)
    lettore = mpv.MPV(**{**OPZIONI_DI_BASE, "ao": "null", "pause": True})
    try:
        pronto = threading.Event()
        lettore.register_event_callback(lambda evento: pronto.set() if evento.event_id.value in (
            mpv.MpvEventID.FILE_LOADED, mpv.MpvEventID.END_FILE) else None)
        lettore.command("loadfile", _indirizzo_nel_lettore(lettore, brano), "replace", "-1", _opzioni_di_loadfile(brano.opzioni))
        pronto.wait(ATTESA_DELLA_DURATA)
        durata = float(lettore.duration) if lettore.duration else None
        # Una diretta, un flusso di rete che non si salta, come un MP3 di
        # Icecast aperto con Ctrl con V: libmpv da' come durata il pezzo
        # gia' letto, e lo speaker ne suonava qualche secondo (revisione
        # delle correzioni, 15 novembre 2026).
        if durata and lettore.demuxer_via_network and not lettore.seekable:
            durata = None
        parametri = None
        scadenza = time.monotonic() + ATTESA_DEL_FORMATO
        while durata and parametri is None and time.monotonic() < scadenza:
            parametri = lettore.audio_params
            if parametri is None:
                time.sleep(0.02)
        traccia = next((t for t in (lettore.track_list or []) if t.get("type") == "audio" and t.get("selected")), {})
    except Exception:  # noqa: BLE001 - un file che libmpv non apre non ha durata
        return None, wav_in_ram.FREQUENZA, 16
    finally:
        lettore.terminate()
    if formati.estensione(percorso) in DURATA_DA_MUTAGEN:
        durata = _durata_da_mutagen(percorso) or durata
    parametri = parametri or {}
    frequenza = wav_in_ram.frequenza_della_sorgente(parametri.get("samplerate") or traccia.get("demux-samplerate"))
    return durata, frequenza, 16

def passaggio_in_pcm(percorso, sottobrano, inizio, uscita, alla_fine, frequenza=wav_in_ram.FREQUENZA, bit=16, banco_midi=None):
    """Comincia a scrivere in uscita, di solito una pipe con nome, il brano
    dai secondi inizio come PCM intero a 16 o 24 bit, stereo, alla
    frequenza data, con libmpv in modo codifica: anche i SID, i MIDI e la musica delle
    console, con i protocolli dei lettori, e di un video solo l'audio.
    Senza filtri: con lo speaker equalizzatore, velocita' e tono non
    valgono. Non blocca: alla_fine() arriva dal filo di libmpv quando ha
    finito, anche per un errore. Torna il lettore, che si ferma con
    terminate() (2.7.0). Un indirizzo di un sito il cui flusso e' scaduto
    si rinnova prima con yt-dlp, qui, nel filo del convertitore (15
    novembre 2026): ErroreIndirizzo se yt-dlp non lo trova."""
    _flusso_per_il_convertitore(percorso)
    brano = _Brano(percorso, sottobrano, inizio or None, banco_midi)

    def apri_midi(uri):
        secondi, percorso_del_midi = uri[len("midi://"):].split("/", 1)
        return _non_si_apre(midi.apri_flusso, percorso_del_midi, banco_midi, float(secondi))

    # A 24 bit il codificatore di FFmpeg vuole i campioni a 32 e ne tiene i 24 piu' alti.
    a_24 = bit == 24
    lettore = mpv.MPV(**{**OPZIONI_DI_BASE, "o": uscita, "of": "s24le" if a_24 else "s16le", "oac": "pcm_s24le" if a_24 else "pcm_s16le",
        "audio_channels": "stereo", "audio_samplerate": frequenza, "audio_format": "s32" if a_24 else "s16"})
    try:
        protocolli.registra(lettore, "sid", _apri_sid)
        protocolli.registra(lettore, "chip", _apri_chip)
        protocolli.registra(lettore, "midi", apri_midi)
        lettore.register_event_callback(lambda evento: alla_fine() if evento.event_id.value == mpv.MpvEventID.END_FILE else None)
        lettore.command("loadfile", _indirizzo_nel_lettore(lettore, brano), "replace", "-1", _opzioni_di_loadfile(brano.opzioni))
    except Exception:
        lettore.terminate()
        raise
    return lettore


class _TestiLontani:
    """I testi del brano che suona allo speaker Cast: il karaoke (3.17.0), i
    sottotitoli dei video dal lettore ombra (3.19.0) e quelli dei siti letti
    dal loro file (Gabriele, 15 novembre 2026), ciascuno seguito da un filo
    finche' il suo brano suona. Fino alla 3.31.126 erano parte del Motore;
    ne usano il lucchetto, gli avvisi, lo speaker in uso e il modo del
    karaoke, e lo stato dei lettori non lo toccano (3.31.127, rilievo R82).
    Gli attributi si leggono e si scrivono con il lucchetto del motore."""

    def __init__(self, motore):
        self._motore = motore
        self._blocco = motore._blocco
        # Il karaoke.Seguito del brano che suona allo speaker, e il numero del
        # brano, che cresce a ogni brano nuovo e allo stop e ferma il filo che
        # lo segue.
        self.karaoke = None
        self.numero = 0
        # I sottotitoli del brano di un sito, letti dal loro file:
        # [(indirizzi.Sottotitoli, karaoke.Seguito)], una coppia per traccia,
        # o None.
        self.sottotitoli = None
        # Il lettore ombra, per i sottotitoli dei video: nasce al primo video
        # che suona allo speaker.
        self.ombra = None

    def _serve(self, numero):
        """Con il lucchetto: vero se il brano numero suona ancora allo speaker."""
        return not self._motore._chiuso and numero == self.numero and self._motore._lontano is not None

    def segui(self, percorso, brano=None, inizio=None):
        """Un brano nuovo allo speaker (3.17.0): il suo testo del karaoke si
        cerca in disparte, come per i lettori, perche' la ricerca puo'
        aspettare una cartella di rete, e poi un filo lo segue. Un video sul
        disco va invece al lettore ombra, che legge anche il testo del karaoke
        accanto (3.19.0). Un brano di un sito con i sottotitoli, come un video
        di YouTube, va a un filo che li scarica una volta e li segue come il
        karaoke: l'ombra apriva il flusso una terza volta, e ne scaricava
        tutto l'audio a raffica (Gabriele, 15 novembre 2026). Un brano di un
        sito senza sottotitoli ha il suo testo salvato, se e' un video
        karaoke gia' letto (3.28.3)."""
        with self._blocco:
            self.numero += 1
            numero, self.karaoke, self.sottotitoli = self.numero, None, None
        if not percorso:
            return
        if formati.e_indirizzo(percorso):
            if brano is not None and brano.sottotitoli:
                threading.Thread(target=self._sottotitoli_allo_speaker, args=(numero, percorso, brano.sottotitoli, brano.intestazioni),
                    name="MeTeOra, sottotitoli dello speaker", daemon=True).start()
            elif brano is not None and brano.senza_flusso:
                threading.Thread(target=self._sottotitoli_dopo_il_rinnovo, args=(numero, percorso), name="MeTeOra, sottotitoli dello speaker",
                    daemon=True).start()
            else:
                # Senza sottotitoli del sito, il testo letto da un video
                # karaoke e salvato nella cartella Testi, se c'e' (3.28.3, dal
                # collaudo di Gabriele: allo speaker non arrivava).
                threading.Thread(target=self._karaoke_allo_speaker, args=(numero, percorso), name="MeTeOra, karaoke dello speaker", daemon=True).start()
        elif brano is not None and formati.e_video(percorso):
            threading.Thread(target=self._ombra_allo_speaker, args=(numero, brano, inizio), name="MeTeOra, ombra dello speaker", daemon=True).start()
        else:
            threading.Thread(target=self._karaoke_allo_speaker, args=(numero, percorso), name="MeTeOra, karaoke dello speaker", daemon=True).start()

    def _ombra_allo_speaker(self, numero, brano, inizio):
        """Nel suo filo: il lettore ombra apre il brano numero dello speaker e,
        finche' quel brano suona, ne segue il punto ogni PASSO_DELL_OMBRA; poi
        si ferma (Gabriele, 3.19.0)."""
        with self._blocco:
            if not self._serve(numero):
                return
            ombra = self.ombra
            modo, anticipo = self._motore._karaoke
        if ombra is None:
            try:
                ombra = _Ombra(self._testo_dell_ombra, self._ombra_caricata)
            except Exception:  # noqa: BLE001 - senza l'ombra niente sottotitoli, il brano suona lo stesso
                return
            with self._blocco:
                if self.ombra is None and not self._motore._chiuso:
                    self.ombra = ombra
                else:
                    ombra.chiudi()
                    ombra = self.ombra
            if ombra is None:
                return
        # Un indirizzo ha il testo letto dal video, se c'e' (3.28.0).
        fonte, righe = karaoke.cerca(brano.percorso)
        testo = (karaoke.traccia(righe, modo, anticipo), karaoke.titolo(fonte)) if fonte is not None else None
        try:
            ombra.carica(numero, brano, inizio, testo)
        except Exception:  # noqa: BLE001 - un brano che l'ombra non apre resta senza sottotitoli
            return
        try:
            while True:
                time.sleep(PASSO_DELL_OMBRA)
                with self._blocco:
                    lontano = self._motore._lontano
                    if self._motore._chiuso or numero != self.numero or lontano is None:
                        return
                try:
                    posizione = lontano.posizione if lontano.percorso == brano.percorso else None
                    in_pausa = lontano.in_pausa
                except Exception:  # noqa: BLE001 - uno speaker che sparisce non sa la posizione
                    posizione, in_pausa = None, True
                ombra.segui(posizione, in_pausa)
        finally:
            if not self._motore._chiuso:
                ombra.ferma(numero)

    def _testo_dell_ombra(self, numero, testo):
        """Un sottotitolo del lettore ombra, nel suo filo: va ai sottotitoli
        se e' del brano che suona allo speaker."""
        with self._blocco:
            vivo = self._serve(numero)
        if vivo and self._motore._avvisi.ai_sottotitoli is not None:
            self._motore._avvisi.ai_sottotitoli(testo)

    def _ombra_caricata(self):
        """Il lettore ombra ha aperto il brano: la finestra rilegge le tracce."""
        self.avvisa_le_tracce()

    def avvisa_le_tracce(self):
        """Le tracce del brano dello speaker sono pronte, o il lettore ombra
        l'ha aperto: l'avviso alle_tracce_lontane, o al_caricamento senza di
        lui (3.30.3). Lo decide chi avvisa, non lo stato dello speaker, che
        puo' cambiare fra il controllo e l'avviso (revisione della 3.30.3)."""
        avviso = self._motore._avvisi.alle_tracce_lontane or self._motore._avvisi.al_caricamento
        if avviso is not None:
            avviso()

    def ombra_attiva(self):
        """Il lettore ombra, se ha aperto il brano che suona allo speaker; con il lucchetto."""
        ombra = self.ombra
        return ombra if ombra is not None and ombra.pronto and ombra.numero == self.numero and self._motore._lontano is not None else None

    def lascia(self):
        with self._blocco:
            self.numero += 1
            self.karaoke = self.sottotitoli = None

    def _karaoke_allo_speaker(self, numero, percorso):
        """Nel suo filo: il testo del karaoke del brano numero diventa la
        traccia dello speaker, e la finestra rilegge le tracce, che la sceglie
        con i sottotitoli accesi; poi, finche' quel brano suona allo speaker,
        le sue righe vanno ai sottotitoli, dalla posizione che lo speaker dice
        (Gabriele, 3.17.0)."""
        fonte, righe = karaoke.cerca(percorso)
        if fonte is None:
            return
        with self._blocco:
            if not self._serve(numero):
                return
            seguito = karaoke.Seguito(fonte, righe, *self._motore._karaoke)
            self.karaoke = seguito
        self.avvisa_le_tracce()
        self._segui_lo_speaker(numero, percorso, lambda: (seguito,))

    def _sottotitoli_allo_speaker(self, numero, percorso, sottotitoli, intestazioni=()):
        """Nel suo filo: le tracce dei sottotitoli del brano numero, di un
        sito come YouTube, si scaricano una volta, pochi KB l'una, con le
        intestazioni del sito, e diventano le tracce dello speaker, come la
        traccia del karaoke; la finestra le rilegge, e con i sottotitoli
        accesi sceglie la prima. Poi, finche' quel brano suona allo speaker,
        i blocchi della traccia scelta vanno ai sottotitoli, dalla posizione
        che lo speaker dice (Gabriele, 15 novembre 2026). Le tracce si danno
        una alla volta, appena scaricate, e un filo a parte segue lo speaker
        dalla prima: la prima, nella lingua di MeTeOra, quella che la finestra
        sceglie, non aspetta le altre, che possono metterci fino a
        indirizzi.ATTESA_DEI_SOTTOTITOLI l'una. La finestra le rilegge dopo la
        prima e di nuovo dopo l'ultima, come sul PC (revisione del 15
        novembre 2026). Una traccia che non si scarica, o non ha testo, resta
        fuori; senza tracce non si segue niente."""

        def serve():
            with self._blocco:
                return self._serve(numero)

        date = 0
        for traccia in sottotitoli:
            if not serve():
                return
            try:
                blocchi = _senza_ripetizioni(indirizzi.blocchi_del_webvtt(indirizzi.scarica_i_sottotitoli(traccia, intestazioni, serve=serve)))
            except Exception:  # noqa: BLE001 - la rete fallisce in molti modi: la traccia resta fuori, il brano suona lo stesso
                blocchi = []
            if not blocchi:
                continue
            with self._blocco:
                if not serve():
                    return
                # Una lista nuova a ogni traccia: chi ha letto quella di
                # prima, come tracce(), la scorre fuori dal lucchetto.
                self.sottotitoli = [*(self.sottotitoli or ()), (traccia, karaoke.Seguito(traccia, [], pronti=blocchi))]
            date += 1
            if date == 1:
                threading.Thread(target=self._segui_lo_speaker, args=(numero, percorso, self._seguiti_dei_sottotitoli),
                    name="MeTeOra, sottotitoli seguiti allo speaker", daemon=True).start()
                self.avvisa_le_tracce()
        if date > 1 and serve():
            self.avvisa_le_tracce()

    def _sottotitoli_dopo_il_rinnovo(self, numero, percorso):
        """Nel suo filo: un brano di un sito partito allo speaker con il flusso
        tenuto scaduto, come passando allo speaker dopo venti minuti, o con Y e
        la dissolvenza accesa, che rifanno il brano. Il convertitore lo
        rinnova da se', e i sottotitoli non partivano: il brano era senza
        tracce finche' non si rifaceva con X. Qui si aspetta il flusso nuovo
        che chiede il convertitore, senza chiamare yt-dlp: se yt-dlp non
        riusciva, una seconda chiamata faceva aspettare il doppio lo speaker
        prima dell'errore. Poi i sottotitoli si seguono come sempre (revisione
        dell'unione, 15 novembre 2026)."""
        fine = time.monotonic() + indirizzi.ATTESA + 10.0
        while True:
            with self._blocco:
                if not self._serve(numero):
                    return
            flusso = indirizzi.pronto(percorso)
            if flusso is not None:
                break
            if time.monotonic() >= fine:
                return
            time.sleep(0.25)
        sottotitoli = getattr(flusso, "sottotitoli", ()) if flusso is not None else ()
        if sottotitoli:
            self._sottotitoli_allo_speaker(numero, percorso, sottotitoli, flusso.intestazioni)
        else:
            # Senza sottotitoli del sito, il testo salvato del video karaoke (3.28.3).
            self._karaoke_allo_speaker(numero, percorso)

    def _seguiti_dei_sottotitoli(self):
        """Con il lucchetto: i karaoke.Seguito delle tracce dei sottotitoli
        del sito arrivate fin qui."""
        return [seguito for _traccia, seguito in self.sottotitoli or ()]

    def _segui_lo_speaker(self, numero, percorso, seguiti):
        """Nel filo di chi segue lo speaker: finche' il brano numero suona
        allo speaker, ogni PASSO_DEL_KARAOKE_LONTANO i testi dei seguiti,
        karaoke.Seguito, vanno ai sottotitoli, dalla posizione che lo speaker
        dice; ne parla solo quello scelto. Per il karaoke (3.17.0) e per i
        sottotitoli dei siti (Gabriele, 15 novembre 2026). seguiti(), con il
        lucchetto, da' quelli di adesso: le tracce dei siti arrivano una
        alla volta (revisione del 15 novembre 2026)."""
        while True:
            time.sleep(PASSO_DEL_KARAOKE_LONTANO)
            with self._blocco:
                lontano = self._motore._lontano
                if self._motore._chiuso or numero != self.numero or lontano is None:
                    return
            try:
                posizione = lontano.posizione if lontano.percorso == percorso else None
            except Exception:  # noqa: BLE001 - uno speaker che sparisce non sa la posizione
                posizione = None
            with self._blocco:
                if numero != self.numero:
                    return
                testi = [testo for seguito in seguiti() for testo in seguito.avanza(posizione)]
            if self._motore._avvisi.ai_sottotitoli is not None:
                for testo in testi:
                    self._motore._avvisi.ai_sottotitoli(testo)

    def resto(self, lontano):
        """I secondi che restano al blocco scelto, del karaoke o della traccia
        dei sottotitoli del sito, o al sottotitolo dell'ombra; None se non si
        sa."""
        with self._blocco:
            seguito, ombra = self.karaoke, self.ombra_attiva()
            seguito = next((s for _traccia, s in self.sottotitoli or () if s.scelto), seguito)
        if ombra is not None:
            return ombra.resto()
        return seguito.resto(lontano.posizione) if seguito is not None and seguito.scelto else None

    def tracce(self):
        """Le tracce dei sottotitoli del brano dello speaker, come tracce() del
        motore: dal lettore ombra, del sito con id da 1 in su, o il testo del
        karaoke come una traccia."""
        with self._blocco:
            seguito, ombra, del_sito = self.karaoke, self.ombra_attiva(), self.sottotitoli
        if ombra is not None:
            # I sottotitoli del video, dal lettore ombra (3.19.0).
            return {"video": False, "audio": [], "sub": ombra.tracce()}
        if del_sito is not None:
            return {"video": False, "audio": [], "sub": [{"id": numero, "type": "sub", "title": traccia.titolo, "lang": traccia.lingua or None,
                "selected": scelta.scelto, "external": True, "image": False, "codec": "webvtt"} for numero, (traccia, scelta) in enumerate(del_sito, 1)]}
        sub = [] if seguito is None else [{"id": 1, "type": "sub", "title": karaoke.titolo(seguito.fonte), "selected": seguito.scelto, "external": True,
            "image": False, "codec": "subrip"}]
        return {"video": False, "audio": [], "sub": sub}

    def scegli(self, tipo, numero):
        """Con il lucchetto: la traccia dei sottotitoli dell'ombra, del sito per
        il suo id, o il testo del karaoke, scelto o no."""
        ombra = self.ombra_attiva()
        if tipo == "sid" and ombra is not None:
            ombra.scegli(numero)
        elif tipo == "sid" and self.sottotitoli is not None:
            for posto, (_traccia, seguito) in enumerate(self.sottotitoli, 1):
                seguito.scegli(str(numero) == str(posto))
        elif tipo == "sid" and self.karaoke is not None:
            self.karaoke.scegli(str(numero) != "no")


@dataclasses.dataclass
class Avvisi:
    """Gli avvisi del motore, tutti facoltativi, dai suoi fili. Fino alla
    3.31.126 erano tredici parametri del costruttore; ora si danno insieme
    (3.31.127, rilievo R82).
    alla_fine() quando un brano finisce da solo e non c'e' un seguente
    preparato, o quando arriva in fondo in pausa, con un salto oltre la
    fine, e allora il preparato si scarta; all_errore(percorso) quando un brano non si puo' aprire o
    si interrompe per un errore; con la dissolvenza accesa,
    chiedi_il_seguente() quando mancano la durata della dissolvenza piu'
    ANTICIPO_DEL_SEGUENTE secondi alla fine del brano (chi lo riceve
    risponde con prepara, o non risponde se non c'e' altro da suonare),
    e al_passaggio(percorso, sottobrano) quando il brano preparato entra,
    con la sfumatura o, se e' stato pronto troppo tardi, alla fine di
    quello di prima. Gli avvisi arrivano dai fili del motore.
    Dalla tappa 7: al_caricamento() quando un lettore ha aperto il suo
    brano, e se ne possono leggere le tracce; ai_sottotitoli(testo) a
    ogni sottotitolo nuovo del brano in corso. Dalla 1.80.0
    ai_sottotitoli_a_immagini() quando comincia un sottotitolo del brano in
    corso, anche di una traccia a immagini, che testo non ne ha. Dalla
    1.83.0 al_salto() a ogni suona, stop e salto, nel filo di chi li
    chiede: i testi in fila per il braille non valgono piu'. Dalla
    1.116.0 alle_uscite() quando cambia l'elenco delle uscite audio di
    mpv, per esempio con delle cuffie Bluetooth connesse o spente: mpv lo
    tiene aggiornato da se', e l'avviso arriva dal suo filo; e
    all_uscita_persa(percorso, sottobrano) quando il brano in corso si
    ferma perche' mpv non riesce piu' ad aprire l'uscita audio: il file e'
    sano, e chi riceve l'avviso puo' farlo ripartire su un'altra uscita.
    Senza all_uscita_persa arriva all_errore, come prima. Dalla 3.3.0
    al_titolo_in_onda(titolo) quando la radio in corso manda un titolo
    nuovo nei suoi metadati, dal filo di mpv. Dalla 3.26.25
    alla_fine_anticipata(percorso, sottobrano, secondi, riprende) quando
    un file sul disco o in rete finisce piu' di FINE_ANTICIPATA secondi
    prima della sua durata: con riprende la lettura si e' interrotta, e chi
    riceve l'avviso lo fa ripartire da li'; senza, si e' fermato di nuovo
    nello stesso punto, e arriva anche la fine del brano, come sempre.
    Senza alla_fine_anticipata quella fine vale come le altre. Dalla
    3.30.3 alle_tracce_lontane() quando, con lo speaker, il lettore ombra
    ha aperto il brano o le tracce del karaoke e dei sottotitoli sono
    pronte: se ne possono leggere le tracce, ma lo speaker puo' non avere
    ancora aperto il brano, e lo dice solo il suo avviso. Senza
    alle_tracce_lontane arriva al_caricamento, come prima."""

    alla_fine: Callable | None = None
    all_errore: Callable | None = None
    chiedi_il_seguente: Callable | None = None
    al_passaggio: Callable | None = None
    al_caricamento: Callable | None = None
    ai_sottotitoli: Callable | None = None
    ai_sottotitoli_a_immagini: Callable | None = None
    al_salto: Callable | None = None
    alle_uscite: Callable | None = None
    all_uscita_persa: Callable | None = None
    al_titolo_in_onda: Callable | None = None
    alla_fine_anticipata: Callable | None = None
    alle_tracce_lontane: Callable | None = None


class Motore:
    def __init__(self, avvisi=None, ao="wasapi", volume=80, opzioni_mpv=None):
        """avvisi: un Avvisi, o None per nessun avviso. opzioni_mpv: altre
        opzioni di mpv, uguali per i due lettori; servono alle prove
        (ao_pcm_file e simili)."""
        self._avvisi = avvisi or Avvisi()
        # L'ultima fine anticipata ripresa, (percorso, sottobrano, secondi),
        # per non riprendere senza fine un punto dove il file finisce; e l'ora
        # dell'ultimo salto, dopo il quale una fine e' una fine.
        self._ripresa_anticipata = None
        self._ultimo_salto = 0.0
        # Le uscite di mpv viste l'ultima volta, come coppie (name,
        # description): None finche' mpv non ha mandato la prima lettura.
        self._uscite_viste = None
        # Le finestre del video, o None a video spento; e se il video va
        # decodificato anche spento, perche' si leggono i suoi sottotitoli
        # fatti di immagini (1.80.0).
        self._finestre = None
        self._video_da_leggere = False
        self._oscura = False
        self._blocco = threading.RLock()
        self._sveglia = threading.Condition(self._blocco)
        self._riposo = threading.Event()
        self._chiuso = False
        self._volume = _fra(volume, 0, VOLUME_MASSIMO)
        self._muto = False
        self._pausa = False
        self._dispositivo = "auto"
        # Il lettore lontano, uno speaker Cast scelto al posto delle schede
        # del PC (1.117.0): finche' c'e', i comandi del brano vanno a lui.
        self._lontano = None
        # Gli speaker lasciati da poco, che finiscono i loro comandi, lo stop
        # e la chiusura, nel loro filo: l'uscita li aspetta come quello in uso
        # (revisione dell'unione, 15 novembre 2026).
        self._lasciati = []
        self._velocita = 1.0
        self._tono = 0
        self._bande = [0] * len(valori.FREQUENZE_DELLE_BANDE)
        self._dissolvenza = 0.0
        # L'attenuazione (1.95.0), un'ampiezza da 1 a 0 sopra il volume e le
        # sfumature, per tutti i lettori: la usa il timer di spegnimento.
        self._attenuazione = 1.0
        self._replaygain = "spento"
        # Il banco di suoni dei MIDI, None finche' la finestra non lo sceglie.
        self._banco_midi = None
        # Il testo del karaoke: per riga o per strofa, e l'anticipo in secondi.
        self._karaoke = ("riga", 0.0)
        # Gli ultimi blocchi del karaoke calcolati, (righe, modo, anticipo,
        # blocchi): la vista li chiede ogni 100 ms (3.31.104, rilievo R112).
        self._blocchi_tenuti = None
        # I testi del brano che suona allo speaker: karaoke, sottotitoli dei
        # siti e lettore ombra (3.31.127, rilievo R82).
        self._testi_lontani = _TestiLontani(self)
        # Chi suona da' il titolo di un percorso, per lo speaker: una funzione
        # che torna il titolo o None (3.31.85, rilievo R90).
        self.titolo_per_lo_speaker = None
        self._uscente = None
        self._preparato = None
        self._sfumatura = None
        # Il calo dell'attivo verso la pausa, o la sua salita dopo la ripresa;
        # e la coda di un brano fermato con lo stop, che si spegne sull'altro
        # lettore mentre l'attivo e' gia' libero.
        self._calo = None
        self._coda = None
        self._chiesto = False
        # Cresce a ogni cambio di stato: il sorvegliante, che legge mpv senza
        # il lucchetto, scarta le letture fatte nel frattempo.
        self._generazione = 0
        lettori = []
        try:
            for _volta in range(2):
                lettori.append(_Lettore(self, ao, self._volume_attenuato(), self._catena(), opzioni_mpv or {}))
        except Exception:
            # Un lettore con il protocollo registrato e mai chiuso manda
            # Python in crash all'uscita.
            for lettore in lettori:
                lettore.chiudi()
            raise
        self._lettori = tuple(lettori)
        self._attivo = self._lettori[0]
        for lettore in self._lettori:
            lettore.mpv.observe_property("sub-text", functools.partial(self._sottotitolo, lettore))
            lettore.mpv.observe_property("sub-start", functools.partial(self._sottotitolo_a_immagini, lettore))
            lettore.mpv.observe_property("metadata", functools.partial(self._metadati, lettore))
        if self._avvisi.alle_uscite is not None:
            # L'elenco e' lo stesso per i due lettori: basta guardarne uno.
            self._lettori[0].mpv.observe_property("audio-device-list", self._uscite_cambiate)
        self._sorvegliante = threading.Thread(target=self._sorveglia, name="MeTeOra, dissolvenza", daemon=True)
        self._sorvegliante.start()
        sid.riscalda()

    # Gli eventi dei lettori, nei loro fili.

    def _caricato(self, lettore, numero, errore, esito):
        """La risposta di loadfile: il numero del brano per mpv."""
        avviso = None
        with self._blocco:
            if self._chiuso or numero != lettore._richieste:
                return
            if errore is None and isinstance(esito, dict):
                lettore.voce = esito.get("playlist_entry_id")
                return
            avviso = self._fine_del_brano(lettore, _FINE_PER_ERRORE)
        if avviso:
            avviso()

    def _evento(self, lettore, evento):
        identita = evento.event_id.value
        if identita not in _EVENTI_UTILI:
            return
        avviso = None
        with self._blocco:
            if self._chiuso:
                return
            if identita == mpv.MpvEventID.START_FILE:
                lettore._avviata = evento.data.playlist_entry_id
            elif identita == mpv.MpvEventID.FILE_LOADED:
                if lettore.voce is not None and lettore._avviata == lettore.voce:
                    lettore.pronto = True
                    self._cambiato()
                    # Le tracce aggiunte da MeTeOra, i file delle passate dei
                    # video e il testo del karaoke, prima dell'avviso, che
                    # legge le tracce; e fuori dal blocco, perche' leggere in
                    # una cartella di rete puo' far aspettare.
                    avviso = functools.partial(self._aggiungi_le_tracce, lettore, lettore.percorso, lettore._richieste, self._avvisi.al_caricamento)
            elif identita == mpv.MpvEventID.END_FILE:
                # Un brano sostituito o fermato finisce con il motivo STOP; e la
                # fine di un brano gia' sostituito da un altro non conta.
                motivo = evento.data.reason
                if motivo in (_FINE_NORMALE, _FINE_PER_ERRORE) and lettore.voce is not None and evento.data.playlist_entry_id == lettore.voce:
                    if motivo == _FINE_PER_ERRORE and not lettore.pronto and lettore.indirizzo_vero:
                        # diretta.py non l'ha aperta: ci prova libmpv (3.11.0).
                        lettore.ripiega_su_libmpv()
                    elif motivo == _FINE_NORMALE and self._fine_anticipata(lettore):
                        avviso = self._riprendi_dopo_la_fine_anticipata(lettore)
                    else:
                        avviso = self._fine_del_brano(lettore, motivo, uscita=evento.data.error == _USCITA_NON_APERTA)
            elif identita == mpv.MpvEventID.AUDIO_RECONFIG:
                # mpv ha riaperto l'uscita o rifatto i filtri, anche da se':
                # quando Windows cambia la scheda predefinita, o la scheda
                # cambia formato o sparisce. I filtri ripartono dalla catena
                # scritta, e le bande cambiate al volo dopo l'ultima scrittura
                # si perdono: se ce ne sono, la catena si riscrive con i
                # guadagni di adesso, sempre in modo asincrono. La
                # riscrittura manda un altro AUDIO_RECONFIG, che trova la
                # catena gia' uguale: nessun giro senza fine.
                catena = self._catena()
                if lettore.percorso is not None and lettore.af_scritto != catena:
                    lettore.imposta("af", catena)
        if avviso:
            avviso()

    def _fine_anticipata(self, lettore):
        """Con il lucchetto: vero se la fine del brano attivo arriva piu' di
        FINE_ANTICIPATA secondi prima della sua durata, per un file sul disco o
        in rete, che suona senza sfumature, fuori dalla pausa e non subito
        dopo un salto. Gli indirizzi dei siti, le dirette, i sottobrani e i
        brani resi in RAM hanno le loro strade."""
        if self._avvisi.alla_fine_anticipata is None or lettore is not self._attivo or self._sfumatura is not None or self._pausa:
            return False
        if time.monotonic() - self._ultimo_salto < DOPO_UN_SALTO:
            return False
        percorso = lettore.percorso
        if (not percorso or formati.e_indirizzo(percorso) or lettore.sottobrano is not None or lettore.formato_imposto or lettore.dal_vivo
                or lettore.diretta):
            return False
        durata, posizione = lettore.durata_vera or lettore.ultima_durata, lettore.ultima_posizione
        return bool(durata) and posizione is not None and durata - posizione > FINE_ANTICIPATA

    def _riprendi_dopo_la_fine_anticipata(self, lettore):
        """Con il lucchetto: il brano attivo si e' interrotto prima della
        fine. Il seguente preparato si scarta, e l'avviso fa ripartire il brano
        dal punto in cui era. Se si ferma di nuovo nello stesso punto, quella
        e' la sua fine: l'avviso lo dice, e il brano finisce come gli altri."""
        percorso, sottobrano, posizione = lettore.percorso, lettore.sottobrano, lettore.ultima_posizione
        prima = self._ripresa_anticipata
        if prima is not None and prima[:2] == (percorso, sottobrano) and abs(posizione - prima[2]) < FINE_ANTICIPATA:
            self._ripresa_anticipata = None
            fine = self._fine_del_brano(lettore, _FINE_NORMALE)
            detto = functools.partial(self._avvisi.alla_fine_anticipata, percorso, sottobrano, posizione, False)
            return (lambda: (detto(), fine())) if fine is not None else detto
        self._ripresa_anticipata = (percorso, sottobrano, posizione)
        lettore.percorso = None
        lettore.voce = None
        lettore.pronto = False
        lettore.finito = True
        self._cambiato()
        if self._calo is not None and lettore is self._calo.lettore:
            self._calo = None
        self._scarta_il_preparato()
        return functools.partial(self._avvisi.alla_fine_anticipata, percorso, sottobrano, posizione, True)

    def _fine_del_brano(self, lettore, motivo, uscita=False):
        """Un brano finito da solo o per un errore: restituisce l'avviso da dare
        fuori dal lucchetto, o None. uscita vero se l'errore e' l'uscita audio
        che non si apre."""
        percorso = lettore.percorso
        lettore.percorso = None
        lettore.voce = None
        lettore.pronto = False
        lettore.finito = True
        self._cambiato()
        if self._coda is not None and lettore is self._coda.lettore:
            # La coda di uno stop, arrivata in fondo prima di spegnersi.
            self._coda = None
            return None
        if self._calo is not None and lettore is self._calo.lettore:
            self._calo = None
        if lettore is self._preparato:
            # Il preparato in errore si scarta: il passaggio avverra' senza
            # dissolvenza, e il brano dara' l'errore quando la finestra lo
            # chiedera' di nuovo.
            self._preparato = None
            return None
        if lettore is not self._attivo:
            # Chi esce, finito prima del previsto: la sfumatura continua.
            return None
        if self._sfumatura is not None:
            # Chi entra non c'e' piu': si ferma anche chi usciva.
            self._chiudi_la_sfumatura()
        if motivo == _FINE_PER_ERRORE:
            if uscita and self._avvisi.all_uscita_persa is not None:
                return functools.partial(self._avvisi.all_uscita_persa, percorso, lettore.sottobrano)
            return functools.partial(self._avvisi.all_errore, percorso) if self._avvisi.all_errore else None
        if self._preparato is not None and self._pausa:
            # In pausa il brano arriva in fondo solo con un salto oltre la
            # fine: come senza la dissolvenza, il preparato si scarta e si
            # dice la fine, e il seguente lo sceglie chi riceve alla_fine.
            self._scarta_il_preparato()
        if self._preparato is not None:
            return self._passa_al_preparato(sfumando=False)
        return self._avvisi.alla_fine

    # Il brano in corso.

    # Il lettore lontano (1.117.0).

    @property
    def lontano(self):
        """Il lettore lontano in uso, un lontano.LettoreLontano, o None
        quando si suona sulle schede del PC."""
        return self._lontano

    def usa_il_lontano(self, lettore):
        """Passa al lettore lontano dato, o con None alle schede del PC. Il
        brano in corso si ferma, e quello lontano di prima si chiude: chi
        cambia lo fa ripartire dove serve, con suona."""
        self.stop()
        with self._blocco:
            prima, self._lontano = self._lontano, lettore
            if lettore in self._lasciati:
                self._lasciati.remove(lettore)
            if prima is not None and prima is not lettore:
                # Ne bastano gli ultimi: i piu' vecchi hanno finito da tempo.
                self._lasciati = [*self._lasciati[-3:], prima]
        if prima is not None and prima is not lettore:
            prima.chiudi(attendi=False)

    @property
    def in_corso(self):
        """Il file caricato, anche se in pausa; None dopo stop, a fine brano
        o dopo un errore. Con uno speaker Cast, quello del lettore lontano."""
        if self._lontano is not None:
            return self._lontano.percorso
        return self._attivo.percorso

    @property
    def _in_corso(self):
        # Le prove della finestra, con il loro motore finto, scrivono qui il
        # file in corso.
        return self._attivo.percorso

    @_in_corso.setter
    def _in_corso(self, valore):
        self._attivo.percorso = valore

    @property
    def sottobrano(self):
        """Il sottobrano che suona, per i SID e le console; None per gli altri file."""
        if self._lontano is not None:
            return self._lontano.sottobrano
        return self._attivo.sottobrano

    @sottobrano.setter
    def sottobrano(self, valore):
        self._attivo.sottobrano = valore

    @property
    def sottobrani(self):
        """Quanti sottobrani ha il SID che suona; None per gli altri file."""
        if self._lontano is not None:
            return self._lontano.sottobrani
        return self._attivo.sottobrani

    @sottobrani.setter
    def sottobrani(self, valore):
        self._attivo.sottobrani = valore

    def suona(self, percorso, sottobrano=None, inizio=None, in_pausa=False, sfuma_lo_stesso=False, a_volume_pieno=False):
        """Avvia un file, dall'inizio o dai secondi inizio, e in pausa se
        chiesto. Per i SID suona il sottobrano chiesto, o quello iniziale,
        con la durata dal database della collezione.
        Con la dissolvenza accesa, se qualcosa si sente, il brano nuovo parte
        sull'altro lettore a volume zero e sale mentre il vecchio scende. Se
        due brani si sentono gia', perche' una sfumatura e' in corso, il piu'
        debole si ferma subito e il piu' forte esce dal punto in cui e'.
        Ripartire con il brano in corso, stesso file e stesso sottobrano, non
        sfuma, a meno di sfuma_lo_stesso: senza, e' un salto dentro il
        brano. Vale anche durante una sfumatura, per il brano che entra,
        appena entrato o quasi alla fine: chi esce si ferma, come a un salto,
        e il brano riparte a piena voce, su un lettore solo. Con
        sfuma_lo_stesso, per X da capo e per i marker con la dissolvenza
        accesa (Gabriele, 2 ottobre 2026), lo stesso brano riparte dal punto
        chiesto sull'altro lettore e i due punti si incrociano.
        Con a_volume_pieno l'attenuazione torna a 1 per il brano nuovo, e chi
        esce sfumando parte dal punto in cui lei lo aveva portato: un brano
        scelto mentre il timer sfumava (1.96.11)."""
        if self._avvisi.al_salto is not None:
            self._avvisi.al_salto()
        brano = _Brano(percorso, sottobrano, inizio, self._banco_midi)
        if self._lontano is not None:
            titolo = None
            if self.titolo_per_lo_speaker is not None:
                with contextlib.suppress(Exception):
                    titolo = self.titolo_per_lo_speaker(percorso)
            self._lontano.suona(percorso, brano.sottobrano, brano.sottobrani, inizio, in_pausa, midi_reso=brano.indirizzo.startswith("midi://"), titolo=titolo)
            self._testi_lontani.segui(percorso, brano, inizio)
            return
        with self._blocco:
            if self._chiuso:
                return
            attivo = self._attivo
            stesso = attivo.percorso == percorso and attivo.sottobrano == brano.sottobrano and not sfuma_lo_stesso
            si_sente = self._sfumatura is not None or (attivo.percorso is not None and attivo.pronto and not attivo.finito)
            sfuma = self._dissolvenza > 0 and not in_pausa and not self._pausa and si_sente and not stesso
            self._pausa = bool(in_pausa)
            self._chiesto = False
            self._scarta_il_preparato()
            attenuazione = 1.0
            if a_volume_pieno:
                attenuazione, self._attenuazione = self._attenuazione, 1.0
            if not sfuma:
                self._calo = None
                self._chiudi_la_sfumatura()
                attivo.carica(brano, self._pausa, self._volume_attenuato(), self._catena())
            else:
                uscente, ampiezza = self._chi_esce()
                ampiezza *= attenuazione
                entrante = self._altro(uscente)
                self._lascia_la_coda(entrante)
                if entrante.percorso is not None:
                    entrante.ferma()
                entrante.carica(brano, False, 0, self._catena())
                self._attivo = entrante
                self._uscente = uscente
                self._sfumatura = _Sfumatura(uscente, entrante, ampiezza)
            self._cambiato()

    def _chi_esce(self):
        """Chi esce dalla sfumatura che comincia, e con quale ampiezza: l'attivo
        a piena voce, o, se una sfumatura e' gia' in corso, quello dei due che
        si sente di piu', dal punto in cui e'."""
        s = self._sfumatura
        if s is None:
            # Un calo in corso, verso la pausa o in salita dalla ripresa: chi
            # esce parte dal punto in cui era arrivato.
            ampiezza = self._calo.ampiezza_ora() if self._calo is not None else 1.0
            self._calo = None
            return self._attivo, ampiezza
        self._sfumatura = None
        self._uscente = None
        ampiezza_uscente, ampiezza_entrante = s.ampiezze()
        if ampiezza_entrante > ampiezza_uscente or s.uscente.finito or s.uscente.percorso is None:
            s.uscente.ferma()
            return s.entrante, ampiezza_entrante
        s.entrante.ferma()
        return s.uscente, ampiezza_uscente

    def prepara(self, percorso, sottobrano=None):
        """Il brano seguente, per il passaggio con la dissolvenza: si carica
        sull'altro lettore, in pausa e a volume zero, ed entrera' da solo
        quando manca la durata della dissolvenza alla fine di quello in
        corso. Vale solo con la dissolvenza accesa, un brano in corso e
        nessuna sfumatura in corso; torna vero se il brano e' stato preso.
        Con uno speaker Cast la dissolvenza non vale: niente seguente."""
        if self._lontano is not None:
            return False
        brano = _Brano(percorso, sottobrano, banco_midi=self._banco_midi)
        with self._blocco:
            attivo = self._attivo
            if self._chiuso or not self._dissolvenza or self._sfumatura is not None or attivo.percorso is None or attivo.finito:
                return False
            if self._preparato is not None:
                if self._preparato.percorso == percorso and self._preparato.sottobrano == brano.sottobrano:
                    return True
                self._scarta_il_preparato()
            self._preparato = self._altro(attivo)
            self._lascia_la_coda(self._preparato)
            self._preparato.carica(brano, True, 0, self._catena())
            self._chiesto = True
            self._cambiato()
            return True

    @property
    def in_pausa(self):
        if self._lontano is not None:
            return self._lontano.in_pausa
        return self._pausa

    def pausa(self, valore=None, sfumando=False):
        """Mette o toglie la pausa; senza valore la inverte. Torna il nuovo
        stato. Durante una sfumatura vale per tutti e due i brani.
        Con sfumando e la dissolvenza accesa, fuori da una sfumatura e con un
        brano che si sente, la pausa arriva dopo che la voce e' scesa fino al
        silenzio, e la ripresa riparte dal silenzio e risale; in_pausa dice
        subito il nuovo stato. Una ripresa durante la discesa risale dal
        punto in cui era arrivata."""
        if self._lontano is not None:
            return self._lontano.pausa(valore)
        with self._blocco:
            nuova = (not self._pausa) if valore is None else bool(valore)
            attivo = self._attivo
            si_sente = attivo.percorso is not None and attivo.pronto and not attivo.finito
            if sfumando and self._dissolvenza > 0 and self._sfumatura is None and si_sente and nuova != self._pausa:
                self._pausa = nuova
                if nuova:
                    self._calo = _Calo(attivo, False, self._calo.ampiezza_ora() if self._calo is not None else 1.0)
                else:
                    if self._calo is not None:
                        partenza = self._calo.ampiezza_ora()
                    else:
                        # Dalla pausa vera: si riparte muti.
                        partenza = 0.0
                        self._scrivi_il_volume(attivo, 0)
                        attivo.imposta("pause", False)
                    self._calo = _Calo(attivo, True, partenza)
                self._applica_i_volumi()
                self._cambiato()
                return self._pausa
            self._pausa = nuova
            self._calo = None
            self._applica_i_volumi()
            for lettore in self._suonanti():
                lettore.imposta("pause", self._pausa)
            self._cambiato()
            return self._pausa

    def stop(self, sfumando=False):
        """Ferma tutto: il brano, chi esce e il preparato.
        Con sfumando e la dissolvenza accesa, fuori da una sfumatura e con un
        brano che si sente, il brano si spegne piano sull'altro lettore,
        come coda, e il motore e' subito libero: in_corso vale None, e un
        brano avviato intanto parte senza aspettare la coda. Con uno speaker
        Cast si ferma lui, senza sfumare."""
        if self._avvisi.al_salto is not None:
            self._avvisi.al_salto()
        if self._lontano is not None:
            self._lontano.stop()
            self._testi_lontani.lascia()
            return
        with self._blocco:
            attivo = self._attivo
            si_sente = attivo.percorso is not None and attivo.pronto and not attivo.finito and not self._pausa
            if sfumando and self._dissolvenza > 0 and self._sfumatura is None and si_sente:
                ampiezza = self._calo.ampiezza_ora() if self._calo is not None else 1.0
                self._calo = None
                self._scarta_il_preparato()
                altro = self._altro(attivo)
                self._lascia_la_coda(altro)
                if altro.percorso is not None:
                    altro.ferma()
                self._coda = _Calo(attivo, False, ampiezza)
                self._attivo = altro
                self._chiesto = False
                self._cambiato()
                return
            self._calo = None
            self._chiudi_la_coda()
            self._chiudi_la_sfumatura()
            self._scarta_il_preparato()
            self._attivo.ferma()
            self._chiesto = False
            self._applica_i_volumi()
            self._cambiato()

    def lascia_il_file(self, percorso):
        """Lascia il file, che sta per cambiare nome: un seguente preparato
        con quel file si scarta, e si richiedera'; se lo tengono il brano in
        corso, chi esce o la coda di uno stop, si ferma tutto. mpv chiude il
        file poco dopo, nel suo filo (Rinomina file, 1.67.0)."""
        def suo(lettore):
            return lettore is not None and lettore.percorso and os.path.normcase(lettore.percorso) == os.path.normcase(percorso)

        with self._blocco:
            if self._preparato is not None and suo(self._preparato):
                self._scarta_il_preparato()
                self._chiesto = False
            fermare = suo(self._attivo)
            if not fermare:
                # Chi esce da una dissolvenza, o la coda di uno stop sfumato,
                # si chiude da solo: il brano che entra continua.
                if self._sfumatura is not None and suo(self._uscente):
                    self._chiudi_la_sfumatura()
                if self._coda is not None and suo(self._coda.lettore):
                    self._chiudi_la_coda()
        if fermare:
            self.stop()

    def rinomina_il_file(self, vecchio, nuovo):
        """Un file che suona dalla memoria, come un SID, un MIDI o un brano
        delle console, ha cambiato nome mentre suonava: i lettori che lo
        hanno lo chiamano con il nome nuovo."""
        with self._blocco:
            for lettore in self._lettori:
                if lettore.percorso and os.path.normcase(lettore.percorso) == os.path.normcase(vecchio):
                    lettore.percorso = nuovo

    def annulla_il_passaggio(self):
        """Rinuncia al passaggio appena cominciato, per chi al ricontrollo non
        trova piu' un seguente: chi entra si ferma, e chi esce torna il brano
        in corso, a piena voce, e finisce da solo, con il suo alla_fine. Il
        seguente non si chiede di nuovo. Se chi esce e' gia' finito, o fermo,
        o il passaggio e' avvenuto senza sfumatura, si ferma tutto come con
        stop. Torna vero se chi esce continua."""
        with self._blocco:
            if self._chiuso:
                return False
            s = self._sfumatura
            if s is None or s.entrante is not self._attivo or s.uscente.finito or s.uscente.percorso is None:
                self.stop()
                return False
            s.entrante.ferma()
            self._attivo = s.uscente
            self._uscente = self._sfumatura = None
            self._applica_i_volumi()
            self._attivo.imposta("pause", self._pausa)
            self._chiesto = True
            self._cambiato()
            return True

    def salta(self, secondi):
        """Avanti (positivo) o indietro (negativo) nel brano."""
        self._seek(secondi, "relative")

    def vai_a(self, secondi):
        self._seek(secondi, "absolute")

    def _seek(self, secondi, riferimento):
        self._ultimo_salto = time.monotonic()
        if self._avvisi.al_salto is not None:
            self._avvisi.al_salto()
        if self._lontano is not None:
            if riferimento == "relative":
                self._lontano.salta(secondi)
            else:
                self._lontano.vai_a(secondi)
            return
        # Un salto chiude la sfumatura: chi esce si ferma, chi entra torna a
        # piena voce. La catena si riscrive prima: il seek perde i guadagni
        # dati al volo.
        with self._blocco:
            self._chiudi_la_sfumatura()
            self._chiudi_il_calo()
            if self._preparato is None:
                self._chiesto = False
            self._attivo.imposta("af", self._catena())
            # Dopo un salto il sottotitolo di adesso si dice sempre, anche se
            # ha le righe di quello visto prima (_solo_spostato).
            self._attivo.ritornelli.testo = None
            self._attivo.comando("seek", str(secondi), riferimento, "exact")
            self._cambiato()

    # Il video e i sottotitoli, tappa 7.

    def _uscite_cambiate(self, _nome, elenco):
        """audio-device-list, nel filo di mpv: la prima lettura arriva appena
        ci si iscrive, e si annota soltanto; dalle seguenti, alle_uscite se
        l'elenco e' davvero cambiato."""
        uscite = tuple((voce.get("name"), voce.get("description")) for voce in elenco or [])
        with self._blocco:
            if self._chiuso:
                return
            prima, self._uscite_viste = self._uscite_viste, uscite
        if prima is not None and uscite != prima:
            self._avvisi.alle_uscite()

    def _metadati(self, lettore, _nome, metadati):
        """metadata di un lettore, nel suo filo: il titolo in onda di una
        radio, l'icy-title, quando cambia; conta solo quello del brano in
        corso, e non vuoto (3.3.0)."""
        # Di una diretta letta da diretta.py il titolo arriva da li': i
        # metadati di libmpv, senza icy-title, lo cancellerebbero (3.11.0).
        if getattr(lettore, "diretta", False):
            return
        titolo = next((str(v).strip() for k, v in (metadati or {}).items() if str(k).lower() == "icy-title"), "") or None
        self._titolo_nuovo(lettore, titolo)

    def _titolo_nuovo(self, lettore, titolo):
        """Il titolo in onda di un lettore, dai metadati di libmpv o, dalla
        3.11.0, da quelli ICY che legge diretta.py."""
        with self._blocco:
            if self._chiuso or lettore is not self._attivo or not lettore.percorso or titolo == lettore.titolo_in_onda:
                return
            lettore.titolo_in_onda = titolo
        if titolo and self._avvisi.al_titolo_in_onda is not None:
            self._avvisi.al_titolo_in_onda(titolo)

    def _sottotitolo(self, lettore, _nome, testo):
        """sub-text di un lettore, nel suo filo: conta solo quello del brano
        in corso, e non vuoto, e non quello che sposta solo le righe vuote
        del sottotitolo di prima (_solo_spostato), che non si ridice neppure
        come un ritornello (Gabriele, 15 novembre 2026)."""
        with self._blocco:
            if self._chiuso or lettore is not self._attivo:
                return
            da_dire = lettore.ritornelli.testo_arrivato(testo)
        if da_dire and self._avvisi.ai_sottotitoli is not None:
            self._avvisi.ai_sottotitoli(testo)

    def _sottotitolo_a_immagini(self, lettore, _nome, inizio):
        """sub-start di un lettore: un sottotitolo comincia. Conta solo per il
        brano in corso; serve alle tracce a immagini, che sub-text non hanno.
        E ridice un sottotitolo di testo uguale a quello di prima, come un
        ritornello ripetuto, perche' sub-text, che non cambia, non lo dice
        (1.82.0), se quello di prima e' cominciato almeno RIPETIZIONE_MINIMA
        secondi prima. sub-text si osserva prima di sub-start, e mpv avvisa
        dei cambi nell'ordine delle osservazioni: un testo nuovo arriva sempre
        prima del suo inizio (banco del 4 ottobre 2026)."""
        with self._blocco:
            if self._chiuso or lettore is not self._attivo:
                return
            ripeti = lettore.ritornelli.inizio_arrivato(inizio)
        if inizio is not None and self._avvisi.ai_sottotitoli_a_immagini is not None:
            self._avvisi.ai_sottotitoli_a_immagini()
        if ripeti and self._avvisi.ai_sottotitoli is not None:
            self._avvisi.ai_sottotitoli(ripeti)

    def resto_del_sottotitolo(self):
        """I secondi d'orologio che restano al sottotitolo mostrato adesso dal
        brano in corso, contando la velocita', o None se non si sa: servono
        alla barra braille a blocchi, per dividerli fra i blocchi (1.83.0).
        Con uno speaker Cast, quelli del blocco del karaoke (3.17.0), o della
        traccia scelta dei sottotitoli del sito (Gabriele, 15 novembre 2026)."""
        lontano = self._lontano
        if lontano is not None:
            return self._testi_lontani.resto(lontano)
        with self._blocco:
            lettore = self._attivo
            if self._chiuso or lettore.percorso is None or not lettore.pronto:
                return None
            velocita = self._velocita
        # Le proprieta' si leggono come attributi: le parentesi quadre di
        # python-mpv leggono le opzioni.
        try:
            fine, ora = lettore.mpv.sub_end, lettore.mpv.time_pos
        except Exception:  # noqa: BLE001 - un lettore che si chiude, o niente sottotitolo
            return None
        if fine is None or ora is None or fine <= ora:
            return None
        return (fine - ora) / max(velocita, 0.01)

    def _aggiungi_le_passate(self, lettore, video, numero, poi=None):
        """Un video appena aperto, il caricamento numero del lettore: i file
        .srt delle passate dei sottotitoli impressi fatte prima, accanto a
        lui, diventano tracce, senza sceglierle; poi(), se c'e', arriva quando
        mpv le ha aggiunte, cosi' chi legge le tracce le trova. Nel filo degli
        eventi del lettore, fuori dal blocco; un video ricaricato intanto non
        prende le passate di questo caricamento (revisione della 1.83.0)."""
        import sottotitoli_ocr

        passate = sottotitoli_ocr.passate_esistenti(video) if formati.e_video(video or "") else []
        with self._blocco:
            if passate and lettore._richieste == numero and not self._chiuso:
                for posto, percorso in enumerate(passate, 1):
                    lingua = os.path.splitext(percorso)[0].rsplit(".", 1)[-1]
                    risposta = (lambda _errore, _esito: poi()) if poi is not None and posto == len(passate) else None
                    # Traduttori: il titolo della traccia di sottotitoli scritta dalla passata dei sottotitoli impressi nel video.
                    lettore.comando("sub-add", percorso, "auto", _("Sottotitoli impressi"), lingua, risposta=risposta)
                return
        if poi is not None:
            poi()

    def _aggiungi_le_tracce(self, lettore, percorso, numero, poi=None):
        """Un brano appena aperto, il caricamento numero del lettore: ai video
        i file delle passate, e poi a tutti il testo del karaoke, anche a un
        video musicale o a un audio .webm con il suo .lrc accanto, che mpv non
        carica piu' da se'; poi(), se c'e', quando mpv li ha aggiunti. Prima
        la durata vera dei formati che libmpv stima male, cosi' chi legge la
        durata dopo l'avviso la trova gia' giusta."""
        if formati.e_indirizzo(percorso or "") and not lettore.dal_vivo:
            # Un indirizzo che libmpv legge dalla rete e non sa saltare e' una
            # diretta, come una radio Icecast aperta con Ctrl con V (3.3.0).
            with contextlib.suppress(Exception):
                if lettore.mpv.demuxer_via_network and not lettore.mpv.seekable:
                    with self._blocco:
                        if lettore._richieste == numero:
                            lettore.dal_vivo = True
        if formati.estensione(percorso or "") in DURATA_DA_MUTAGEN:
            durata = _durata_da_mutagen(percorso)
            with self._blocco:
                if lettore._richieste == numero:
                    lettore.durata_vera = durata
        if formati.e_video(percorso or ""):
            self._aggiungi_le_passate(lettore, percorso, numero, functools.partial(self._aggiungi_il_karaoke, lettore, percorso, numero, poi))
        elif formati.e_indirizzo(percorso or ""):
            # Un indirizzo non ha il karaoke accanto, ma i sottotitoli del
            # sito, e poi il testo letto dal video, se c'e' (3.28.0). Il seguito
            # dei sottotitoli del sito arriva due volte, dopo la prima traccia e
            # dopo l'ultima: il testo si aggiunge alla prima, una volta sola.
            aggiunto = []

            def dopo_i_sottotitoli():
                if aggiunto:
                    if poi is not None:
                        poi()
                    return
                aggiunto.append(True)
                self._aggiungi_il_karaoke(lettore, percorso, numero, poi)

            self._aggiungi_i_sottotitoli_del_sito(lettore, numero, dopo_i_sottotitoli)
        else:
            self._aggiungi_il_karaoke(lettore, percorso, numero, poi)

    def _aggiungi_i_sottotitoli_del_sito(self, lettore, numero, poi=None, posto=0):
        """Un brano di un sito appena aperto, il caricamento numero del
        lettore: le sue tracce di sottotitoli, come quelle di YouTube,
        diventano tracce di libmpv con sub-add, che da' il titolo e la lingua
        di indirizzi.Sottotitoli. Con sub-files (3.8.0) libmpv chiamava ogni
        traccia con la coda del suo indirizzo firmato, timedtext?v=...&fmt=vtt,
        e D la leggeva tutta (Gabriele, 15 novembre 2026). sub-add scarica la
        traccia in disparte, e le aggiunte vanno una alla volta, dalla
        risposta di quella prima: insieme finirebbero in un ordine qualunque.
        La prima, nella lingua di MeTeOra, si aggiunge scelta, con select,
        come la sceglieva libmpv da se' con sub-files: con i sottotitoli
        spenti la toglie la finestra, come prima, e con gli impressi scelti su
        un film resta questa, e non parte la lettura degli impressi sui
        fotogrammi del video del sito (revisione del 15 novembre 2026). Le
        altre si aggiungono senza sceglierle. poi(), se c'e', arriva quando la
        prima e' aggiunta, e di nuovo dopo l'ultima, cosi' chi legge le
        tracce le trova. Nel filo degli eventi del lettore, fuori dal blocco."""
        with self._blocco:
            tracce = lettore.sottotitoli_del_sito if lettore._richieste == numero and not self._chiuso else ()
            traccia = tracce[posto] if posto < len(tracce) else None
            if traccia is not None:
                lettore.comando("sub-add", traccia.indirizzo, "select" if posto == 0 else "auto", traccia.titolo, traccia.lingua,
                    risposta=lambda _errore, _esito: self._aggiungi_i_sottotitoli_del_sito(lettore, numero, poi, posto + 1))
        if poi is not None and (posto == 1 or traccia is None):
            poi()

    def _aggiungi_il_karaoke(self, lettore, percorso, numero, poi=None):
        """Il testo a tempo di un brano appena aperto, se c'e', diventa la
        traccia del karaoke, senza sceglierla: la sceglie la finestra, come
        i sottotitoli (1.82.0). poi(), se c'e', arriva quando mpv l'ha
        aggiunta. Nel filo degli eventi del lettore, fuori dal blocco: la
        ricerca puo' aspettare una cartella di rete."""
        # Un indirizzo in rete non ha file accanto (3.2.0), ma puo' avere il
        # testo letto dal video, che karaoke.cerca trova (3.28.0).
        fonte, righe = karaoke.cerca(percorso) if percorso else (None, [])
        with self._blocco:
            # Un brano ricaricato intanto, anche lo stesso, non prende il
            # testo di questo caricamento: lo mette il suo.
            if fonte is not None and lettore._richieste == numero and not self._chiuso:
                lettore.karaoke = (fonte, righe)
                self._manda_il_karaoke(lettore, numero, poi)
                return
        if poi is not None:
            poi()

    def _manda_il_karaoke(self, lettore, numero, poi=None):
        """Con il lucchetto: aggiunge la traccia del karaoke del lettore, con
        il modo e l'anticipo di adesso, senza sceglierla. Le aggiunte vanno
        una alla volta: sub-add apre il testo in disparte, e due aggiunte
        insieme lascerebbero due tracce, una con l'anticipo vecchio."""
        fonte, righe = lettore.karaoke
        lettore.karaoke_in_volo = True
        lettore.aggiungi_testo(karaoke.traccia(righe, *self._karaoke), "auto", karaoke.titolo(fonte),
            risposta=functools.partial(self._karaoke_aggiunto, lettore, numero, poi))

    def _karaoke_aggiunto(self, lettore, numero, poi, _errore, _esito):
        """La risposta di sub-add della traccia del karaoke, nel filo degli
        eventi del lettore. Resta solo l'ultima traccia del karaoke, quella
        appena aggiunta, perche' le aggiunte vanno una alla volta e mpv da'
        numeri crescenti; se una vecchia era scelta, la scelta passa alla
        nuova. Se intanto un'impostazione e' cambiata, la traccia si rifa'."""
        with self._blocco:
            stesso = lettore._richieste == numero and not self._chiuso
            if stesso:
                lettore.karaoke_in_volo = False
        if stesso:
            try:
                tracce = lettore.mpv.track_list or []
            except ERRORI_DI_LIBMPV:
                tracce = []
            mie = [t for t in tracce if t.get("type") == "sub" and (t.get("title") or "").startswith(karaoke.TITOLO)]
            with self._blocco:
                if lettore._richieste == numero and not self._chiuso:
                    if len(mie) > 1:
                        ultima = max(mie, key=lambda traccia: traccia["id"])
                        vecchie = [t for t in mie if t is not ultima]
                        for vecchia in vecchie:
                            lettore.comando("sub-remove", str(vecchia["id"]))
                        if any(t.get("selected") for t in vecchie):
                            lettore.comando("set", "sid", str(ultima["id"]))
                    if lettore.karaoke_da_rifare and lettore.karaoke is not None:
                        lettore.karaoke_da_rifare = False
                        self._manda_il_karaoke(lettore, numero)
        if poi is not None:
            poi()

    def imposta_il_karaoke(self, modo, anticipo):
        """Il testo del karaoke per riga o per strofa, una chiave di
        karaoke.MODI, e quanti millesimi prima del canto (1.82.0). Le tracce
        del karaoke dei brani aperti si rifanno, e quella scelta resta
        scelta: la riga dopo arriva gia' con il modo e l'anticipo nuovi. Una
        traccia ancora in arrivo si rifa' quando arriva."""
        with self._blocco:
            nuovo = (modo, anticipo / 1000)
            if nuovo == self._karaoke:
                return
            self._karaoke = nuovo
            if self._testi_lontani.karaoke is not None:
                self._testi_lontani.karaoke.imposta(*nuovo)
            for lettore in self._lettori:
                if lettore.karaoke is None or not lettore.pronto:
                    continue
                if lettore.karaoke_in_volo:
                    lettore.karaoke_da_rifare = True
                else:
                    self._manda_il_karaoke(lettore, lettore._richieste)

    def aggiungi_sottotitoli(self, percorso, titolo, lingua, scegli=True):
        """Un file di sottotitoli aggiunto al brano in corso come traccia, e
        scelto se scegli: e' il file appena scritto dalla passata."""
        with self._blocco:
            self._attivo.comando("sub-add", percorso, "select" if scegli else "auto", titolo, lingua)

    def imposta_il_video(self, finestre):
        """finestre: le maniglie delle due finestre, una per lettore, in cui
        libmpv disegna; None spegne il video, e dei brani si sente solo
        l'audio. Le uscite si scelgono qui, a brano anche gia' partito:
        finche' il video resta spento libmpv non apre niente."""
        with self._blocco:
            self._finestre = finestre
            self._applica_il_video()

    def leggi_il_video(self, serve, oscura=False):
        """Vero quando si leggono i sottotitoli fatti di immagini: allora il
        video si decodifica anche spento, senza finestra, per le foto
        (1.80.0). Con oscura, per le tracce a immagini, il fotogramma a video
        spento diventa nero, e una foto con i sottotitoli ha solo le loro
        lettere: due foto, con e senza, non erano mai dello stesso fotogramma."""
        with self._blocco:
            self._video_da_leggere = serve
            self._oscura = serve and oscura
            self._applica_il_video()

    @property
    def video_oscurato(self):
        with self._blocco:
            return self._finestre is None and self._video_da_leggere and self._oscura

    def _applica_il_video(self):
        for indice, lettore in enumerate(self._lettori):
            if self._finestre is not None:
                # La finestra prima dell'uscita: con l'uscita prima, mpv ne
                # aprirebbe una sua.
                lettore.imposta("vf", "")
                lettore.imposta("wid", str(self._finestre[indice]))
                lettore.imposta("vo", "gpu")
                lettore.imposta("vid", "auto")
            elif self._video_da_leggere:
                lettore.imposta("vf", FILTRO_DEL_NERO if self._oscura else "")
                lettore.imposta("vo", "null")
                lettore.imposta("vid", "auto")
            else:
                lettore.imposta("vf", "")
                lettore.imposta("vid", "no")

    def foto(self, con_i_sottotitoli):
        """Il fotogramma del brano in corso come immagine di Pillow, con i
        sottotitoli disegnati o senza; None se non c'e'. Da un filo a parte."""
        with self._blocco:
            lettore = self._attivo
            if self._chiuso or lettore.percorso is None or not lettore.pronto:
                return None
        try:
            return lettore.mpv.screenshot_raw(includes="subtitles" if con_i_sottotitoli else "video")
        except Exception:  # noqa: BLE001 - un video che non ha ancora un fotogramma, o un lettore che si chiude
            return None

    def indice_attivo(self):
        """0 o 1: il lettore del brano in corso, quello da mostrare."""
        with self._blocco:
            return self._lettori.index(self._attivo)

    def tracce(self):
        """Le tracce del brano in corso: {"video": vero se ne ha una,
        "audio": [...], "sub": [...]}, ciascuna come la da' track-list di
        mpv (id, selected, title, lang, codec...). None se non c'e' un brano
        aperto. Con uno speaker Cast va solo l'audio: ci sono i sottotitoli
        del video dal lettore ombra (3.19.0), quelli del sito letti dal loro
        file, con id da 1 in su, il titolo e la lingua di
        indirizzi.Sottotitoli (Gabriele, 15 novembre 2026), o il testo del
        karaoke, se il brano ne ha uno, come una traccia (3.17.0)."""
        if self._lontano is not None:
            if not self._lontano.percorso:
                return None
            return self._testi_lontani.tracce()
        with self._blocco:
            lettore = self._attivo
            if lettore.percorso is None or not lettore.pronto:
                return None
        try:
            elenco = lettore.mpv.track_list or []
        except ERRORI_DI_LIBMPV:
            return None
        tracce = {"video": False, "audio": [], "sub": []}
        for traccia in elenco:
            tipo = traccia.get("type")
            if tipo == "video" and not traccia.get("albumart"):
                tracce["video"] = True
            elif tipo in ("audio", "sub"):
                tracce[tipo].append(traccia)
        return tracce

    def blocchi_del_karaoke(self):
        """I blocchi del testo del karaoke del brano in corso, [(inizio, fine,
        testo)], con il modo e l'anticipo di adesso, anche con lo speaker; None
        se non ne ha, o non e' ancora arrivato: servono alla vista del karaoke
        (Gabriele, 3.18.0)."""
        with self._blocco:
            if self._lontano is not None:
                seguito = self._testi_lontani.karaoke
                return seguito.blocchi if seguito is not None and self._lontano.percorso else None
            lettore = self._attivo
            if lettore.percorso is None or lettore.karaoke is None:
                return None
            _fonte, righe = lettore.karaoke
            modo, anticipo = self._karaoke
        # Si ricalcolano solo con un testo, un modo o un anticipo nuovi: il
        # testo di un brano e' una lista che non cambia, e uno nuovo e' un
        # altro oggetto.
        tenuti = self._blocchi_tenuti
        if tenuti is not None and tenuti[0] is righe and tenuti[1] == modo and tenuti[2] == anticipo:
            return tenuti[3]
        blocchi = karaoke.blocchi(righe, modo, anticipo)
        self._blocchi_tenuti = (righe, modo, anticipo, blocchi)
        return blocchi

    def scegli_traccia(self, tipo, numero):
        """tipo "aid" o "sid": la traccia audio o dei sottotitoli del brano in
        corso, per numero, o "no" per nessuna. Con uno speaker Cast, il testo
        del karaoke del brano, scelto o no (3.17.0), o una delle tracce dei
        sottotitoli del sito, per il suo id, senza toccare libmpv (Gabriele,
        15 novembre 2026)."""
        if self._lontano is not None:
            with self._blocco:
                self._testi_lontani.scegli(tipo, numero)
            return
        with self._blocco:
            self._attivo.imposta(tipo, numero)

    def rapporto(self, valore):
        """Il rapporto dell'immagine, per i due lettori: "-1" quello del file,
        altrimenti per esempio "16:9"."""
        with self._blocco:
            for lettore in self._lettori:
                lettore.imposta("video-aspect-override", valore)

    def attesa_del_sid(self, secondi):
        """Se il brano in corso e' un SID, quanti secondi mancano, circa,
        perche' il punto dato sia reso; zero per gli altri brani. Un SID
        appena caricato, che mpv non ha ancora aperto, si stima dall'inizio
        (tappa 5, 1.62.0)."""
        if self._lontano is not None:
            return 0.0
        with self._blocco:
            lettore = self._attivo
            reso = lettore.sottobrano is not None or (self._banco_midi and formati.e_midi(lettore.percorso or ""))
            if lettore.percorso is None or not reso:
                return 0.0
            flusso = lettore.flusso
        if flusso is None:
            stimata = sid.VELOCITA_STIMATA if lettore.sottobrano is not None else midi.VELOCITA_STIMATA
            return secondi / stimata
        return flusso.brano.attesa(secondi)

    @property
    def banco_midi(self):
        """Il banco di suoni con cui FluidSynth rende i MIDI; None, e i MIDI
        li legge libmpv da se'. Vale dal brano dopo."""
        return self._banco_midi

    @banco_midi.setter
    def banco_midi(self, banco):
        with self._blocco:
            self._banco_midi = banco or None
        if midi.fluidsynth_presente():
            midi.svuota_la_scorta(tranne=banco)

    @property
    def posizione(self):
        """I secondi del brano in corso, o None se non c'e' o non e' ancora
        aperto. Con uno speaker Cast, quelli che valgono per i salti: dopo un
        salto il punto chiesto, finche' lo speaker non ci arriva, e prima che
        abbia il brano quello da cui partira' (15 novembre 2026, vedi
        lontano.LettoreLontano.posizione_attesa)."""
        if self._lontano is not None:
            return self._lontano.posizione_attesa
        lettore = self._attivo
        if not lettore.pronto or lettore.finito:
            return None
        return lettore.mpv.time_pos

    @property
    def durata(self):
        """La durata del brano in corso, o None se non c'e' o non si sa ancora."""
        if self._lontano is not None:
            return self._lontano.durata
        lettore = self._attivo
        if not lettore.pronto or lettore.finito or lettore.dal_vivo:
            return None
        return lettore.durata_vera or lettore.mpv.duration

    def caratteristiche(self):
        """(kbps, canali, frequenza) della sorgente del brano in corso, quando
        libmpv li sa, altrimenti None: le registrazioni ci si adattano (3.5.0)."""
        lettore = self._attivo
        if self._lontano is not None or not lettore.percorso or not lettore.pronto:
            return None, None, None
        try:
            parametri, bitrate = lettore.mpv.audio_params or {}, lettore.mpv.audio_bitrate
        except Exception:  # noqa: BLE001 - un lettore che si chiude non sa niente
            return None, None, None
        return (round(bitrate / 1000) if bitrate else None), parametri.get("channel-count"), parametri.get("samplerate")

    @property
    def dal_vivo(self):
        """Vero se suona una diretta, come una radio: non ha durata, e non si salta (3.3.0)."""
        if self._lontano is not None:
            return False
        lettore = self._attivo
        return bool(lettore.percorso) and lettore.dal_vivo

    @property
    def titolo_in_onda(self):
        """Il titolo che la radio in corso manda, o None (3.3.0); con lo
        speaker, quello della radio ripetuta (3.11.1)."""
        if self._lontano is not None:
            return getattr(self._lontano, "titolo_in_onda", None)
        return self._attivo.titolo_in_onda if self._attivo.percorso else None

    def capitoli(self):
        """I capitoli del brano in corso come li vede libmpv: [(secondi,
        titolo)], vuota se non ne ha (1.93.0)."""
        if self._lontano is not None:
            return []
        lettore = self._attivo
        if not lettore.pronto or lettore.finito:
            return []
        try:
            elenco = lettore.mpv.chapter_list or []
        except Exception:  # noqa: BLE001 - un lettore che si chiude intanto non ha capitoli
            return []
        return [(float(c.get("time") or 0.0), str(c.get("title") or "").strip()) for c in elenco if isinstance(c, dict)]

    # Volume, muto e scheda: li ricorda il motore.

    @property
    def volume(self):
        return round(self._volume)

    @volume.setter
    def volume(self, valore):
        with self._blocco:
            prima = guadagno_oltre_il_pieno(self._volume)
            self._volume = _fra(valore, 0, VOLUME_MASSIMO)
            dopo = guadagno_oltre_il_pieno(self._volume)
            if dopo != prima:
                # Oltre 100 al volo; passando il 100, in su o in giu', il
                # limitatore entra o esce, e la catena si riscrive.
                self._ritocca([("eq", "volume", f"{dopo:g}dB", "volume@oltre")] if prima and dopo else None)
            self._applica_i_volumi()

    @property
    def attenuazione(self):
        """L'ampiezza da 1, piena, a 0, il silenzio, che abbassa tutto senza
        toccare il volume: la sfumatura del timer di spegnimento (1.95.0)."""
        return self._attenuazione

    @attenuazione.setter
    def attenuazione(self, valore):
        with self._blocco:
            self._attenuazione = _fra(float(valore), 0.0, 1.0)
            self._applica_i_volumi()

    def _volume_attenuato(self):
        # La legge del volume di mpv e' cubica: vedi _applica_i_volumi. A mpv
        # va al massimo 100: il di piu' lo da' la catena, con il limitatore.
        return min(self._volume, VOLUME_PIENO) * self._attenuazione ** (1 / 3)

    @property
    def replaygain(self):
        """Il volume uniforme, una chiave di REPLAYGAIN_DI_MPV: spento, per
        brano o per album, dai tag ReplayGain; i file senza restano come sono."""
        return self._replaygain

    @replaygain.setter
    def replaygain(self, valore):
        with self._blocco:
            self._replaygain = valore if valore in REPLAYGAIN_DI_MPV else "spento"
            for lettore in self._lettori:
                lettore.imposta("replaygain", REPLAYGAIN_DI_MPV[self._replaygain])

    @property
    def muto(self):
        return self._muto

    @muto.setter
    def muto(self, valore):
        with self._blocco:
            self._muto = bool(valore)
            for lettore in self._lettori:
                lettore.imposta("mute", self._muto)

    @property
    def dispositivo(self):
        """L'uscita audio della musica, col nome che le da' mpv: "auto",
        il valore di partenza, segue la scheda predefinita di Windows;
        "wasapi/{...}" e' una scheda precisa, presa da dispositivi().
        mpv accetta in scrittura anche un nome che non esiste, e se ne
        accorge solo quando apre il suono: chi scrive lo prende dall'elenco.
        Scritta durante la riproduzione, mpv riapre l'uscita sulla scheda
        nuova, su tutti e due i lettori. Dice la scheda chiesta, non quella
        che suona davvero."""
        return self._dispositivo

    @dispositivo.setter
    def dispositivo(self, nome):
        with self._blocco:
            self._dispositivo = nome or "auto"
            for lettore in self._lettori:
                # Riaprendo l'uscita mpv riparte dalla catena scritta: i
                # guadagni dati al volo si perderebbero.
                lettore.imposta("af", self._catena())
                lettore.imposta("audio-device", self._dispositivo)

    def dispositivi(self):
        """Le uscite audio che mpv conosce: una lista di dizionari con name,
        il nome da scrivere in dispositivo, e description, quello leggibile.
        Ci sono anche le uscite degli altri driver di mpv, per esempio
        openal, e la voce "auto".
        Attenzione, fatto verificato: se la si legge prima che sounddevice
        sia importato per la prima volta, PortAudio perde le uscite ASIO.
        Chi la legge chiede prima l'elenco di GBUtils, come fa
        schede_audio.applica."""
        # L'elenco e' lo stesso per i due lettori: lo si chiede a uno che non
        # stia svuotando l'uscita.
        lettore = next((lettore for lettore in self._lettori if not lettore.finito), self._attivo)
        return [dict(voce) for voce in lettore.mpv.audio_device_list or []]

    # Velocita', tono, equalizzatore e dissolvenza: per tutti i brani.

    @property
    def velocita(self):
        """La velocita' di riproduzione, da 0,5 a 2 (i limiti di valori.py);
        1 e' la normale. Il tono non cambia."""
        return self._velocita

    @velocita.setter
    def velocita(self, valore):
        with self._blocco:
            prima = self._al_normale()
            self._velocita = float(_fra(valore, valori.VELOCITA_MINIMA, valori.VELOCITA_MASSIMA))
            for lettore in self._lettori:
                lettore.imposta("speed", self._velocita)
            # Con la velocita' cambia il tempo che manca alla fine: il
            # sorvegliante lo riguarda subito (3.31.76, rilievo R81).
            self._riposo.set()
            if self._al_normale() != prima:
                # Il filtro del tempo cambia: la catena si riscrive.
                self._ritocca(None)

    @property
    def tono(self):
        """Il tono in semitoni, intero, da -12 a +12 (valori.TONO_MASSIMO); 0 e'
        il normale. La velocita' non cambia, e le bande dell'equalizzatore
        seguono il tono."""
        return self._tono

    @tono.setter
    def tono(self, valore):
        with self._blocco:
            prima = self._al_normale()
            self._tono = int(_fra(round(valore), -valori.TONO_MASSIMO, valori.TONO_MASSIMO))
            if self._al_normale() != prima:
                # Il filtro del tempo cambia: la catena si riscrive.
                self._ritocca(None)
            elif not prima:
                # rubberband c'e' gia': il tono gli arriva al volo. La
                # proprieta' pitch di mpv resta 1: il tono non passa piu' dal
                # ricampionamento (1.102.3).
                self._ritocca([("tempo", "set-pitch", f"{2 ** (self._tono / 12):.12g}", None)])

    @property
    def bande(self):
        """I guadagni delle sette bande dell'equalizzatore, in dB, da -12 a +12
        (valori.GUADAGNO_MASSIMO), nell'ordine di valori.FREQUENZE_DELLE_BANDE.
        Si legge una copia; si scrive tutta la lista."""
        return list(self._bande)

    @bande.setter
    def bande(self, guadagni):
        guadagni = list(guadagni)
        if len(guadagni) != len(valori.FREQUENZE_DELLE_BANDE):
            raise ValueError(f"servono {len(valori.FREQUENZE_DELLE_BANDE)} bande, non {len(guadagni)}")
        with self._blocco:
            cambiate = [self._metti_la_banda(indice, valore) for indice, valore in enumerate(guadagni)]
            if any(cambiate):
                self._ritocca_le_bande()

    def imposta_banda(self, indice, db):
        """Il guadagno di una banda, da 0 (60 Hz) a 6 (12000 Hz), in dB."""
        if not 0 <= indice < len(valori.FREQUENZE_DELLE_BANDE):
            raise IndexError(f"la banda {indice} non c'e'")
        with self._blocco:
            if self._metti_la_banda(indice, db):
                self._ritocca_le_bande()

    def _metti_la_banda(self, indice, db):
        """Vero se la banda cambia."""
        db = _fra(db, -valori.GUADAGNO_MASSIMO, valori.GUADAGNO_MASSIMO)
        if db == self._bande[indice]:
            return False
        self._bande[indice] = db
        return True

    def _ritocca_le_bande(self):
        # Con le bande compensate una banda cambiata sposta anche le altre, e
        # il preamplificatore: si riscrivono tutti i filtri.
        guadagni, preamplificatore = _filtri_dell_equalizzatore(tuple(self._bande))
        comandi = [("eq", "g", f"{g:g}", f"equalizer@b{indice}") for indice, g in enumerate(guadagni)]
        comandi.append(("eq", "volume", f"{preamplificatore:g}dB", "volume@pre"))
        self._ritocca(comandi)

    def _ritocca(self, comandi):
        """Porta ai lettori i filtri cambiati: al volo con af-command, una
        quaterna (etichetta, comando, valore, filtro) per volta, con il filtro
        None per i filtri di mpv come rubberband, che non stanno dentro un
        grafo lavfi; oppure, con comandi None, riscrivendo la catena."""
        for lettore in self._lettori:
            if lettore.percorso is None:
                # Nessun brano: la catena si scrive prima del prossimo.
                continue
            if comandi is not None and lettore.pronto and lettore is not self._preparato:
                # Al volo, senza scatti. Se il filtro non c'e' ancora, mpv
                # risponde con un errore, e allora si riscrive la catena.
                for etichetta, comando, valore, filtro in comandi:
                    argomenti = ("af-command", etichetta, comando, valore) + ((filtro,) if filtro else ())
                    lettore.comando(*argomenti, risposta=functools.partial(self._comando_fallito, lettore))
            else:
                # Un brano che si sta aprendo, o il preparato in pausa con il
                # suono gia' filtrato in anticipo: la catena intera.
                lettore.imposta("af", self._catena())

    def _comando_fallito(self, lettore, errore, _esito):
        if errore is None:
            return
        with self._blocco:
            if not self._chiuso and lettore.percorso is not None:
                lettore.imposta("af", self._catena())

    @property
    def dissolvenza(self):
        """La durata della dissolvenza incrociata in secondi, da 0,5 a 15 (i
        limiti di valori.py); 0 la spegne."""
        return self._dissolvenza

    @dissolvenza.setter
    def dissolvenza(self, secondi):
        with self._blocco:
            prima = self._dissolvenza
            self._dissolvenza = float(_fra(secondi, valori.DISSOLVENZA_MINIMA, valori.DISSOLVENZA_MASSIMA)) if secondi and secondi > 0 else 0.0
            if not self._dissolvenza:
                self._scarta_il_preparato()
                self._chiudi_il_calo()
                self._chiudi_la_coda()
            if not prima:
                self._chiesto = False
            self._cambiato()

    def chiudi(self):
        """Ferma il sorvegliante e chiude tutti e due i lettori, sempre, e il
        lettore lontano, se c'e', aspettando per poco i suoi comandi."""
        with self._blocco:
            if self._chiuso:
                return
            self._chiuso = True
            lontano, self._lontano = self._lontano, None
            lasciati, self._lasciati = self._lasciati, []
            ombra, self._testi_lontani.ombra = self._testi_lontani.ombra, None
        if lontano is not None:
            with contextlib.suppress(Exception):
                lontano.chiudi(attendi=False)
        # Lo speaker in uso e quelli lasciati da poco, come passando a un altro
        # speaker o al PC subito prima di uscire, ricevono il loro stop: in
        # tutto, al piu' ATTESA_DELLO_SPEAKER_ALL_USCITA secondi. Prima uno
        # lasciato con un salto confermato tardi in fila continuava a suonare
        # (revisione dell'unione, 15 novembre 2026).
        fine = time.monotonic() + ATTESA_DELLO_SPEAKER_ALL_USCITA
        for speaker in [*lasciati, *([lontano] if lontano is not None else [])]:
            with contextlib.suppress(Exception):
                speaker.aspetta_i_comandi(max(0.0, fine - time.monotonic()))
        if ombra is not None:
            with contextlib.suppress(Exception):
                ombra.chiudi()
        with self._blocco:
            self._riposo.set()
            self._sveglia.notify_all()
        try:
            if threading.current_thread() is not self._sorvegliante:
                self._sorvegliante.join()
        finally:
            try:
                self._lettori[0].chiudi()
            finally:
                self._lettori[1].chiudi()

    # Le parti interne, da chiamare con il lucchetto.

    def _al_normale(self):
        """Vero con velocita' e tono normali: li' il filtro del tempo e'
        scaletempo2, altrimenti rubberband."""
        return self._velocita == 1.0 and self._tono == 0

    def _catena(self):
        return catena_dei_filtri(self._bande, guadagno_oltre_il_pieno(self._volume), None if self._al_normale() else self._tono)

    def _altro(self, lettore):
        return self._lettori[1] if lettore is self._lettori[0] else self._lettori[0]

    def _suonanti(self):
        return [self._attivo] + ([self._uscente] if self._uscente is not None else [])

    def _cambiato(self):
        self._generazione += 1
        # Anche il sorvegliante che riposa con il passo lungo si sveglia.
        self._riposo.set()
        self._sveglia.notify_all()

    def _scarta_il_preparato(self):
        if self._preparato is not None:
            self._preparato.ferma()
            self._preparato = None

    def _chiudi_la_sfumatura(self):
        """Chi esce si ferma subito, chi entra va a piena voce."""
        if self._sfumatura is None:
            return
        self._uscente.ferma()
        self._uscente = None
        self._sfumatura = None
        self._applica_i_volumi()

    def _chiudi_il_calo(self):
        """Il calo dell'attivo finisce subito: se scendeva verso la pausa, la
        pausa arriva adesso; in ogni caso la voce torna piena."""
        c = self._calo
        if c is None:
            return
        self._calo = None
        if not c.sale:
            c.lettore.imposta("pause", True)
        self._applica_i_volumi()

    def _chiudi_la_coda(self):
        """La coda di uno stop si ferma subito."""
        if self._coda is None:
            return
        lettore = self._coda.lettore
        self._coda = None
        lettore.ferma()

    def _lascia_la_coda(self, lettore):
        """Il lettore serve a un altro brano: se teneva la coda di uno stop,
        la coda si lascia, e chi lo usa lo ferma o lo ricarica."""
        if self._coda is not None and self._coda.lettore is lettore:
            self._coda = None

    def _scrivi_il_volume(self, lettore, volume):
        if volume != lettore.volume_scritto:
            lettore.imposta("volume", volume)

    def _applica_i_volumi(self):
        # La legge del volume di mpv e' cubica: l'ampiezza e' (volume/100)
        # al cubo, quindi al volume va la radice cubica dell'ampiezza.
        s = self._sfumatura
        if s is None:
            ampiezza = self._calo.ampiezza_ora() if self._calo is not None else 1.0
            self._scrivi_il_volume(self._attivo, self._volume_attenuato() * max(0.0, ampiezza) ** (1 / 3))
        else:
            uscente, entrante = s.ampiezze()
            self._scrivi_il_volume(s.uscente, self._volume_attenuato() * max(0.0, uscente) ** (1 / 3))
            self._scrivi_il_volume(s.entrante, self._volume_attenuato() * max(0.0, entrante) ** (1 / 3))
        if self._coda is not None:
            self._scrivi_il_volume(self._coda.lettore, self._volume_attenuato() * max(0.0, self._coda.ampiezza_ora()) ** (1 / 3))

    def _passa_al_preparato(self, sfumando):
        """Il preparato diventa l'attivo: con la sfumatura, o a piena voce se
        quello di prima e' gia' finito. Restituisce l'avviso al_passaggio."""
        entrante = self._preparato
        self._preparato = None
        self._chiesto = False
        # Un calo in corso, per esempio la salita dopo una ripresa: chi esce
        # parte dal punto in cui era arrivato.
        ampiezza = self._calo.ampiezza_ora() if self._calo is not None else 1.0
        self._calo = None
        if sfumando:
            self._uscente = self._attivo
            self._sfumatura = _Sfumatura(self._uscente, entrante, ampiezza)
        else:
            self._scrivi_il_volume(entrante, self._volume_attenuato())
        self._attivo = entrante
        entrante.imposta("pause", self._pausa)
        self._cambiato()
        if self._avvisi.al_passaggio is None:
            return None
        return functools.partial(self._avvisi.al_passaggio, entrante.percorso, entrante.sottobrano)

    # Il sorvegliante della dissolvenza.

    def _da_sorvegliare(self):
        attivo = self._attivo
        if self._sfumatura is not None or self._calo is not None or self._coda is not None:
            return True
        return self._dissolvenza > 0 and attivo.percorso is not None and not attivo.finito

    def _da_leggere(self):
        """I lettori da interrogare in questo passo."""
        s = self._sfumatura
        if s is not None:
            lettori = [s.entrante] if s.entrante.pronto and not s.entrante.finito else []
            if s.durata is None and s.uscente.pronto and not s.uscente.finito:
                lettori.append(s.uscente)
        else:
            lettori = [self._attivo] if self._attivo.pronto and not self._attivo.finito else []
            if self._preparato is not None and self._preparato.pronto:
                lettori.append(self._preparato)
        coda = self._coda.lettore if self._coda is not None else None
        if coda is not None and coda.pronto and not coda.finito and coda not in lettori:
            lettori.append(coda)
        return lettori

    def _sorveglia(self):
        while True:
            with self._blocco:
                while not self._chiuso and not self._da_sorvegliare():
                    self._sveglia.wait()
                if self._chiuso:
                    return
                # Cio' che cambia da qui in poi sveglia il riposo che viene.
                self._riposo.clear()
                da_leggere = self._da_leggere()
                generazione = self._generazione
            # Le letture sono sincrone: fuori dal lucchetto, cosi' la finestra
            # non aspetta mai il sorvegliante.
            letture = {}
            for lettore in da_leggere:
                try:
                    letture[lettore] = lettore.leggi()
                except ERRORI_DI_LIBMPV:
                    letture[lettore] = (None, None)
            avvisi = []
            with self._blocco:
                if self._chiuso:
                    return
                self._passo_che_viene = PASSO_DEL_SORVEGLIANTE
                if generazione == self._generazione:
                    avvisi = self._passo(letture)
                passo = self._passo_che_viene
            for avviso in avvisi:
                # Un avviso che solleva non ferma il sorvegliante: prima il
                # filo moriva, e per il resto della sessione niente piu'
                # sfumature (3.31.76, rilievo R81).
                try:
                    avviso()
                except Exception as e:  # noqa: BLE001 - un avviso qualsiasi, che non deve fermare il filo
                    registro.scrivi(f"Un avviso del sorvegliante non e' riuscito: {e!r}")
                    registro.problema(type(e), e, e.__traceback__)
            self._riposo.wait(passo)

    def _passo_dei_cali(self, letture):
        """Fa avanzare il calo dell'attivo e la coda dello stop. Alla fine il
        calo verso la pausa mette la pausa e riporta la voce piena (la
        ripresa ripartira' dal silenzio), quello in salita si toglie, e la
        coda si ferma."""
        cambiati = False
        for c in (self._calo, self._coda):
            if c is None or c.lettore not in letture:
                continue
            posizione, durata = letture[c.lettore]
            if posizione is None:
                continue
            if c.durata is None:
                resto = (durata - posizione) / self._velocita - MARGINE_DI_FINE if durata else self._dissolvenza
                c.durata = max(0.0, min(self._dissolvenza, resto))
            else:
                c.trascorso += max(0.0, posizione - c.ultima) / self._velocita
            c.ultima = posizione
            cambiati = True
            if c.avanzamento() < 1:
                continue
            # Chi scende si ferma al passo dopo quello che ha scritto lo zero.
            # Fino alla 1.58.1 si fermava subito, e l'ultimo volume scritto
            # era quello del gradino di prima: con passi di una trentina di
            # millesimi, a una dissolvenza di mezzo secondo, circa un
            # settimo della voce, che la pausa o lo stop troncavano di
            # colpo. Il passo in piu' da' al dispositivo il tempo di
            # suonare il silenzio.
            if not c.sale and not c.zittito:
                c.zittito = True
                continue
            if c is self._coda:
                self._chiudi_la_coda()
            else:
                self._chiudi_il_calo()
        if cambiati:
            self._applica_i_volumi()

    def _lunghezza(self, posizione, durata):
        """I secondi veri della sfumatura per chi entra, alla sua posizione: la
        dissolvenza, ma non oltre meta' del brano, e non oltre il punto in cui
        arriverebbe la sua fine (conta solo per i brani sotto il secondo)."""
        lunghezza = self._dissolvenza
        if durata:
            lunghezza = min(lunghezza, durata / 2 / self._velocita, (durata - (posizione or 0.0)) / self._velocita - MARGINE_DI_FINE)
        return lunghezza

    def _allunga_il_passo(self, mancano):
        """Lontano dalla soglia, senza sfumature, cali ne' code, il passo dopo
        arriva a meta' del tempo che manca, fra PASSO_DEL_SORVEGLIANTE e
        PASSO_LUNGO_DEL_SORVEGLIANTE; in pausa, il passo lungo. Prima erano 50
        risvegli al secondo per tutto il brano, anche in pausa tutta la notte
        (3.31.76, rilievo R81)."""
        if self._calo is not None or self._coda is not None:
            return
        attesa = PASSO_LUNGO_DEL_SORVEGLIANTE if self._pausa else mancano / 2
        self._passo_che_viene = min(PASSO_LUNGO_DEL_SORVEGLIANTE, max(PASSO_DEL_SORVEGLIANTE, attesa))

    def _passo(self, letture):
        """Un passo del sorvegliante, con il lucchetto: restituisce gli avvisi
        da dare fuori."""
        velocita = self._velocita
        self._passo_dei_cali(letture)
        s = self._sfumatura
        if s is not None:
            posizione, durata = letture.get(s.entrante, (None, None))
            if posizione is None:
                return []
            if s.durata is None:
                # Chi entra comincia ora: la sfumatura dura quanto la
                # dissolvenza, ma non oltre meta' di chi entra ne' oltre cio'
                # che resta a chi esce.
                lunghezza = self._lunghezza(posizione, durata)
                if s.uscente.finito or s.uscente.percorso is None:
                    lunghezza = 0.0
                elif s.uscente in letture:
                    posizione_uscente, durata_uscente = letture[s.uscente]
                    if posizione_uscente is not None and durata_uscente:
                        lunghezza = min(lunghezza, (durata_uscente - posizione_uscente) / velocita - MARGINE_DI_FINE)
                s.durata = max(0.0, lunghezza)
            else:
                s.trascorso += max(0.0, posizione - s.ultima) / velocita
            s.ultima = posizione
            if s.avanzamento() >= 1 and s.zittita:
                self._chiudi_la_sfumatura()
            else:
                # All'ultimo gradino chi esce va a zero, e si ferma al passo
                # dopo, come i cali.
                s.zittita = s.avanzamento() >= 1
                self._applica_i_volumi()
            return []
        if not self._dissolvenza or self._attivo not in letture:
            return []
        posizione, durata = letture[self._attivo]
        if posizione is None or not durata:
            return []
        resto = (durata - posizione) / velocita
        if self._preparato is None:
            soglia = self._dissolvenza + ANTICIPO_DEL_SEGUENTE
            if not self._chiesto and resto <= soglia:
                self._chiesto = True
                if self._avvisi.chiedi_il_seguente is not None:
                    return [self._avvisi.chiedi_il_seguente]
            if not self._chiesto:
                self._allunga_il_passo(resto - soglia)
            return []
        if self._preparato not in letture:
            return []
        soglia = self._lunghezza(*letture[self._preparato]) + MARGINE_DI_FINE
        if resto > soglia:
            self._allunga_il_passo(resto - soglia)
            return []
        if self._pausa:
            # In pausa non suona niente, e il passaggio aspetta la ripresa:
            # una ripresa all'avvio o un salto in pausa vicino alla fine non
            # cambiano brano, e un salto indietro resta nello stesso brano.
            # Alla ripresa la sfumatura dura al massimo quanto resta a chi
            # esce.
            return []
        avviso = self._passa_al_preparato(sfumando=True)
        return [avviso] if avviso else []
