# MeTeOra, il salvataggio dei file dei dati: per intero o per niente, anche se manca la corrente.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 09/12/2026: nasce con la 3.31.92, rilievo R98 della revisione 1: lo stesso salvataggio era riscritto in nove moduli, senza fsync.

"""Il salvataggio dei file dei dati di MeTeOra: playlist, marker,
impostazioni, statistiche, schedario, posizioni, dischi, l'annotazione delle
parti di una registrazione e l'indice dei testi dei video.

Il file si scrive accanto, con una coda come .tmp, si porta sul disco con
flush e fsync, e solo allora prende il posto di quello vero con os.replace.
Senza fsync, su NTFS la sostituzione del nome sta nel giornale e i dati no:
una caduta di corrente subito dopo poteva lasciare il file nuovo vuoto o
pieno di zeri. Se la scrittura non riesce, il provvisorio si toglie e
l'OSError sale a chi ha chiamato, come prima.
"""

import contextlib
import json
import os


def scrivi_testo(percorso, testo, coda=".tmp", newline=None):
    """Scrive testo nel file percorso, per intero o per niente: prima in
    percorso piu' coda, con flush e fsync, poi al suo posto. newline come
    in open."""
    percorso = os.fspath(percorso)
    provvisorio = percorso + coda
    try:
        with open(provvisorio, "w", encoding="utf-8", newline=newline) as f:
            f.write(testo)
            f.flush()
            os.fsync(f.fileno())
        os.replace(provvisorio, percorso)
    except BaseException:
        with contextlib.suppress(OSError):
            os.remove(provvisorio)
        raise


def scrivi_json(percorso, dati, **opzioni):
    """Scrive dati come JSON con gli accenti in chiaro, come scrivi_testo;
    opzioni va a json.dumps, come indent o sort_keys."""
    scrivi_testo(percorso, json.dumps(dati, ensure_ascii=False, **opzioni))
