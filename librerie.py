# MeTeOra, le librerie native: rende visibili libmpv e la DLL dei SID.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 30/09/2026: nasce con la tappa 1, da prototipi/ambiente.py. Nella 1.85.1 libmpv caricata qui, per dire perche' non si carica. Nella 1.97.9 python-mpv importato con il PATH ridotto a lib. Nella 1.99.0 vulkan-1.dll di scorta. Nella 3.0.0 i testi passano da lingua.py, per le traduzioni.

"""Da importare prima di mpv e di sid.

Le DLL non stanno nel repository: le mette in lib lo script
strumenti/prepara_ambiente.py. Il percorso lo aggiunge sia a PATH, dove
python-mpv cerca libmpv-2.dll, sia alle cartelle delle DLL di Windows, dove
sidshim.dll trova le sue dipendenze.
Dalla 1.85.1 libmpv si carica qui, per la prima volta: se non si carica,
l'avvio lo dice con il motivo, invece di fermarsi su un errore di Python.
Il motivo tipico e' vulkan-1.dll, la libreria di Vulkan che libmpv chiede
per il video: la installano i driver della scheda video, e puo' mancare su
macchine virtuali o con driver vecchi. Il 4 ottobre 2026 Gabriele aveva
scelto un messaggio chiaro; dopo che due dei primi tre utenti ci sono
inciampati, dalla 1.99.0 il caricatore ufficiale di Vulkan viaggia di scorta
in lib/vulkan, e si usa solo se Windows non ne ha uno suo: chi ha i driver
giusti continua a usare il suo. Il messaggio resta per quando manca anche
la scorta, per esempio dai sorgenti senza prepara_ambiente.py.
"""

import ctypes
import os
import sys

import percorsi
from lingua import _

VULKAN = "vulkan-1.dll"
# Le cartelle aggiunte alla ricerca delle DLL, da tenere vive.
_CARTELLE = []


class LibrerieMancanti(RuntimeError):
    """La cartella lib non c'e', e' incompleta, o libmpv non si carica."""


def _carica(percorso):
    ctypes.CDLL(percorso)


def _vulkan_presente():
    """Vero se Windows trova vulkan-1.dll: caricarla non fa niente di suo.
    Si chiede a ogni avvio, prima di libmpv, per decidere se serve la scorta
    (1.99.0), e di nuovo se libmpv non si carica (3.31.114, rilievo R126)."""
    try:
        ctypes.WinDLL(VULKAN)
    except OSError:
        return False
    return True


def prepara():
    """Rende visibile la cartella lib e la restituisce."""
    cartella = percorsi.cartella_librerie()
    mancanti = [f for f in ("libmpv-2.dll", "sidshim.dll") if not os.path.isfile(os.path.join(cartella, f))]
    if mancanti:
        if getattr(sys, "frozen", False):
            # Traduttori: librerie sono i nomi dei file delle librerie, separati da virgole.
            raise LibrerieMancanti(_("Nella cartella {cartella} mancano {librerie}: reinstalla MeTeOra. Se le ha tolte "
                "l'antivirus, rimettile dalla sua quarantena.").format(cartella=cartella, librerie=", ".join(mancanti)))
        # Traduttori: come sopra, ma da chi lancia MeTeOra dai sorgenti, per sviluppare.
        raise LibrerieMancanti(_("Nella cartella {cartella} mancano {librerie}: eseguire strumenti/prepara_ambiente.py").format(cartella=cartella,
            librerie=", ".join(mancanti)))
    if cartella not in os.environ["PATH"].split(os.pathsep):
        os.environ["PATH"] = cartella + os.pathsep + os.environ["PATH"]
        _CARTELLE.append(os.add_dll_directory(cartella))
    scorta = os.path.join(cartella, "vulkan")
    if not _vulkan_presente() and os.path.isfile(os.path.join(scorta, VULKAN)):
        # Windows non ha Vulkan: libmpv trova la scorta (1.99.0).
        _CARTELLE.append(os.add_dll_directory(scorta))
    try:
        _carica(os.path.join(cartella, "libmpv-2.dll"))
    except OSError as errore:
        if not _vulkan_presente():
            # Traduttori: libreria e' vulkan-1.dll.
            raise LibrerieMancanti(_("Manca {libreria}, la libreria di Vulkan che libmpv usa per il video, e senza di lei MeTeOra non suona. "
                "Di solito la installano i driver della scheda video: aggiornali dal sito di chi ha fatto la scheda, oppure installa "
                "il Vulkan Runtime da https://vulkan.lunarg.com.").format(libreria=VULKAN)) from errore
        # Traduttori: errore e' la descrizione dell'errore data da Windows.
        raise LibrerieMancanti(_("libmpv-2.dll, nella cartella {cartella}, non si carica: {errore}").format(cartella=cartella, errore=errore)) from errore
    _importa_mpv(cartella)
    return cartella


def _importa_mpv(cartella):
    """python-mpv cerca prima mpv-2.dll in tutto il PATH, e solo dopo
    libmpv-2.dll: un mpv-2.dll di un altro programma vincerebbe sulla nostra.
    Lo si importa con il PATH ridotto alla cartella lib (1.97.9)."""
    path = os.environ["PATH"]
    os.environ["PATH"] = cartella
    try:
        import mpv  # noqa: F401
    except OSError as errore:
        raise LibrerieMancanti(_("python-mpv non trova libmpv-2.dll nella cartella {cartella}: {errore}").format(cartella=cartella, errore=errore)) from errore
    finally:
        os.environ["PATH"] = path


LIB = prepara()
