# MeTeOra, utilita': prepara l'archivio della release per l'auto updater.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 04/10/2026: nasce con la 1.84.0, dal modello di Dadillo. Nella 3.31.37 si ferma davanti ai dati di una prova.

"""Comprime la cartella prodotta da PyInstaller, dist/MeTeOra, nell'archivio
MeTeOra.zip, con i file alla radice e il manifesto di _internal.

Tutto il mestiere sta in crea_archivio_release di GBUtils, cosi' la regola
sulle esclusioni e' una sola per tutti i progetti (prontuario, fase 7). Qui
restano i nomi di MeTeOra: i file dei dati che nascono accanto
all'eseguibile provandolo, le console salvate, FluidSynth e i banchi di suoni
scaricati al primo MIDI.
"""

import fnmatch
import os
import sys

from GBUtils import crea_archivio_release

FUORI = [
    # Dalla 3.31.37 tutti i file dei dati, non solo i .json: anche i
    # registri, i .log.1 delle loro copie e i Registri per il PUB.
    "MeTeOra - *",
    "MeTeOra-V*.txt",
    "fluidsynth/",
    "banchi/",
    # Le copie dei dati che nascono provando l'eseguibile (1.90.0).
    "copie/",
]
# Tutto cio' che MeTeOra scrive accanto all'eseguibile provandolo (3.31.37,
# rilievo R36 della revisione 1). Con uno di questi in dist l'archivio non
# si crea: escluderli non basta, perche' crea_archivio_release toglie le
# cartelle a qualunque profondita', e "quickjs/" porterebbe via anche
# licenze\quickjs. La stessa lista, cartella per cartella, sta negli
# Excludes di MeTeOra.iss, e una prova le confronta.
DATI_DI_UNA_PROVA = ("MeTeOra - *", "MeTeOra-V*.txt", "selected_language.json", "auto_updater_error.log", "fluidsynth", "banchi",
                     "copie", "yt-dlp", "yt-dlp.nuova", "yt-dlp.vecchia", "quickjs", "Registrazioni")


def dati_di_una_prova(cartella):
    """I nomi accanto all'eseguibile che vengono da una prova, in ordine."""
    return sorted(n for n in os.listdir(cartella) if any(fnmatch.fnmatch(n.casefold(), d.casefold()) for d in DATI_DI_UNA_PROVA))


def main(cartella=None):
    cartella = cartella or os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist", "MeTeOra")
    if os.path.isdir(cartella):
        sporchi = dati_di_una_prova(cartella)
        if sporchi:
            print(f"Archivio non creato: accanto all'eseguibile ci sono dati di una prova: {', '.join(sporchi)}. Ricompila, o toglili da dist.")
            return 1
    try:
        crea_archivio_release("MeTeOra", cartella_dist=cartella, escludi=FUORI)
    except (FileNotFoundError, OSError) as e:
        print(f"Archivio non creato: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
