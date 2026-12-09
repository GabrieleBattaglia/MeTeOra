# MeTeOra, la cartella Testi: i testi del karaoke letti dai video, tenuti per la volta dopo.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 19/11/2026: nasce con la 3.28.0, con la lettura del testo dei video karaoke (issue 51), dalla proposta di Gabriele del 19 novembre 2026. Nella 3.31.5 voce prende la durata vera del video, se chi chiama la sa. Nella 3.31.92 il salvataggio passa da salvataggio.py, con fsync. Nella 3.31.98 le voci dell'indice riportate ai tipi attesi. Nella 3.31.118 cambia_la_cartella porta i testi nella cartella nuova.

"""I testi del karaoke che karaoke_dal_video legge da un video, salvati.

Stanno nella cartella Testi, dentro quella delle registrazioni: un file .lrc
per testo e l'indice Testi.json, che lega ogni testo al suo video. Quando il
video torna, il testo diventa la traccia del karaoke, dal video, come un .lrc
accanto al brano, e il riconoscimento resta spento; se l'ascolto di prima si
era fermato o aveva saltato, l'indice sa quali tratti sono letti, e il
riconoscimento si accende solo dove manca qualcosa.
Il video si riconosce cosi':
- su YouTube dal suo identificativo, perche' lo stesso video arriva con
  indirizzi diversi, da una playlist o da una ricerca;
- negli altri siti dall'indirizzo intero;
- sul disco da percorso, dimensione e data: un file sostituito non si prende
  il testo vecchio.
Cambiando la cartella delle registrazioni, cambia_la_cartella porta i testi
in quella nuova (3.31.118, rilievo R116).
Un testo non ascoltato da GIORNI giorni si toglie con pulisci, all'avvio,
perche' la cartella non cresca per sempre. Mai un errore verso chi chiama:
una cartella che non si scrive vuol dire un testo che non si salva.
"""

import contextlib
import datetime
import hashlib
import json
import math
import os
import re
import threading

import formati
import percorsi
import salvataggio

# Dove stanno i testi, dentro la cartella delle registrazioni.
CARTELLA = "Testi"
INDICE = "Testi.json"
# Dopo tanti giorni senza ascolti un testo si toglie (Gabriele).
GIORNI = 365
# Un testo e' completo quando i tratti letti coprono il video fino a tanto
# dalla durata: i primi e gli ultimi secondi di un karaoke non hanno testo.
MARGINE = 10.0
# I file dei testi, per riconoscerli fra gli altri della cartella.
_NOME_DEL_FILE = re.compile(r"^(?:youtube|sito|file)-[\w-]+\.lrc$")
_YOUTUBE = re.compile(r"(?:youtube\.com/(?:watch\?(?:[^#]*&)?v=|shorts/|embed/|live/)|youtu\.be/)([\w-]{11})")

_base = None
_blocco = threading.Lock()


def imposta_la_cartella(base):
    """La cartella delle registrazioni scelta nelle impostazioni, o None per
    quella predefinita: i testi stanno nella sua cartella Testi."""
    global _base
    _base = base or None


def cartella():
    return os.path.join(_base or percorsi.percorso_dati("Registrazioni"), CARTELLA)


def cambia_la_cartella(base):
    """La cartella delle registrazioni cambiata nelle impostazioni: da qui i
    testi nuovi vanno nella sua cartella Testi, e quelli della cartella di
    prima ci passano. Prima la nuova partiva vuota, e i video gia' letti si
    rileggevano da capo (3.31.118, rilievo R116, scelta di Gabriele). Se la
    nuova ha gia' i suoi testi, le due si uniscono, e ogni video tiene il
    testo piu' completo. Torna quanti testi sono passati; mai un errore: se
    la scrittura nella nuova non riesce, la vecchia resta intatta."""
    global _base
    with _blocco:
        vecchia = cartella()
        _base = base or None
        nuova = cartella()
        if os.path.normcase(os.path.abspath(vecchia)) == os.path.normcase(os.path.abspath(nuova)):
            return 0
        return _sposta(vecchia, nuova)


def _peso(dati):
    """Quanto e' completo un testo: i secondi letti, poi le righe."""
    return sum(fine - inizio for inizio, fine in unisci(dati["coperti"])), dati["righe"]


def _sposta(vecchia, nuova):
    """Porta i testi della cartella vecchia nella nuova, con _blocco preso.
    Prima si scrive tutto nella nuova, indice compreso; solo dopo si toglie
    dalla vecchia."""
    vecchi = _leggi_l_indice(vecchia)
    if not vecchi:
        return 0
    testi = _leggi_l_indice(nuova)
    passati, scritti = [], 0
    try:
        for nome, dati in vecchi.items():
            sorgente = os.path.join(vecchia, nome + ".lrc")
            if not _NOME_DEL_FILE.match(nome + ".lrc") or not os.path.isfile(sorgente):
                continue
            presente = testi.get(nome)
            if presente is not None and os.path.isfile(os.path.join(nuova, nome + ".lrc")) and _peso(presente) >= _peso(dati):
                # Vince il testo della nuova, con l'ascolto piu' recente dei due.
                presente["ascoltato"] = max(presente["ascoltato"], dati["ascoltato"])
            else:
                with open(sorgente, encoding="utf-8") as f:
                    testo = f.read()
                os.makedirs(nuova, exist_ok=True)
                salvataggio.scrivi_testo(os.path.join(nuova, nome + ".lrc"), testo, coda=".nuovo", newline="\n")
                if presente is not None:
                    dati["ascoltato"] = max(presente["ascoltato"], dati["ascoltato"])
                testi[nome] = dati
                scritti += 1
            passati.append(nome)
        if not passati:
            return 0
        _scrivi_l_indice(testi, nuova)
    except OSError:
        # I file gia' scritti nella nuova, senza indice, li toglie pulisci.
        return 0
    for nome in passati:
        with contextlib.suppress(OSError):
            os.remove(os.path.join(vecchia, nome + ".lrc"))
    rimasti = {nome: dati for nome, dati in vecchi.items() if nome not in passati}
    with contextlib.suppress(OSError):
        if rimasti:
            _scrivi_l_indice(rimasti, vecchia)
        else:
            os.remove(os.path.join(vecchia, INDICE))
            # La cartella vecchia si toglie se e' rimasta vuota.
            os.rmdir(vecchia)
    return scritti


def chiave(percorso):
    """Il nome con cui il video sta nella cartella, o None se non si puo' dire,
    come un file che non c'e' piu'."""
    if not percorso:
        return None
    if formati.e_indirizzo(percorso):
        youtube = _YOUTUBE.search(percorso)
        if youtube:
            return f"youtube-{youtube.group(1)}"
        return "sito-" + hashlib.sha1(percorso.split("#")[0].encode("utf-8"), usedforsecurity=False).hexdigest()[:20]
    try:
        stato = os.stat(percorso)
    except OSError:
        return None
    impronta = f"{os.path.normcase(os.path.abspath(percorso))}|{stato.st_size}|{stato.st_mtime_ns}"
    return "file-" + hashlib.sha1(impronta.encode("utf-8"), usedforsecurity=False).hexdigest()[:20]


def _oggi():
    return datetime.date.today().isoformat()


def _indice_grezzo(cartella_dei_testi=None):
    try:
        with open(os.path.join(cartella_dei_testi or cartella(), INDICE), encoding="utf-8") as f:
            dati = json.load(f)
    except (OSError, ValueError, RecursionError):
        return {}
    testi = dati.get("testi") if isinstance(dati, dict) else None
    return testi if isinstance(testi, dict) else {}


def _leggi_l_indice(cartella_dei_testi=None):
    """L'indice, con ogni voce riportata ai tipi attesi da _voce_pulita, e
    senza quelle che non si recuperano."""
    pulite = {}
    for nome, dati in _indice_grezzo(cartella_dei_testi).items():
        pulita = _voce_pulita(dati)
        if isinstance(nome, str) and pulita is not None:
            pulite[nome] = pulita
    return pulite


def _numero(valore):
    """Il valore come float se e' un numero finito, altrimenti None."""
    if isinstance(valore, bool) or not isinstance(valore, (int, float)):
        return None
    try:
        numero = float(valore)
    except OverflowError:
        return None
    return numero if math.isfinite(numero) else None


def _voce_pulita(dati):
    """Una voce dell'indice con i tipi che chi la usa si aspetta: testi per
    origine, titolo, archivio, creato e ascoltato, un numero per durata e
    righe, coppie di numeri per i tratti coperti; None se non e' un
    dizionario. Un indice rovinato a mano o da una versione futura faceva
    sollevare voce a ogni video aperto, e fermava la pulizia: l'intestazione
    promette mai un errore verso chi chiama (3.31.98, rilievo R106)."""
    if not isinstance(dati, dict):
        return None
    coperti = []
    for tratto in dati.get("coperti") if isinstance(dati.get("coperti"), list) else []:
        if isinstance(tratto, (list, tuple)) and len(tratto) == 2:
            inizio, fine = _numero(tratto[0]), _numero(tratto[1])
            if inizio is not None and fine is not None and fine >= inizio:
                coperti.append([inizio, fine])
    durata = _numero(dati.get("durata"))
    righe_del_testo = _numero(dati.get("righe"))
    pulita = {chiave: dati[chiave] if isinstance(dati.get(chiave), str) else "" for chiave in ("origine", "titolo", "archivio", "creato", "ascoltato")}
    pulita.update({"durata": max(0.0, durata or 0.0), "coperti": coperti, "righe": max(0, int(righe_del_testo or 0))})
    return pulita


def _scrivi(nome, testo, cartella_dei_testi=None):
    """Un file della cartella scritto per intero o per niente."""
    cartella_dei_testi = cartella_dei_testi or cartella()
    os.makedirs(cartella_dei_testi, exist_ok=True)
    salvataggio.scrivi_testo(os.path.join(cartella_dei_testi, nome), testo, coda=".nuovo", newline="\n")


def _scrivi_l_indice(testi, cartella_dei_testi=None):
    _scrivi(INDICE, json.dumps({"versione": 1, "testi": testi}, ensure_ascii=False, indent=1), cartella_dei_testi)


def unisci(tratti):
    """I tratti (inizio, fine) uniti dove si toccano, in ordine."""
    uniti = []
    for inizio, fine in sorted((float(a), float(b)) for a, b in tratti if b >= a):
        if uniti and inizio <= uniti[-1][1] + 0.5:
            uniti[-1][1] = max(uniti[-1][1], fine)
        else:
            uniti.append([inizio, fine])
    return [tuple(t) for t in uniti]


def coperto(tratti, istante):
    """Vero se l'istante sta in uno dei tratti gia' letti."""
    return any(inizio <= istante <= fine for inizio, fine in tratti)


def voce(percorso, durata=None):
    """Quello che l'indice sa del video: un dizionario con coperti, durata,
    righe, archivio e completo; None se il video non ha un testo salvato.
    durata e' quella vera del video, se chi chiama la sa: vale al posto di
    quella dell'indice, e completo si conta su di lei (3.31.5). Fino alla
    3.31.4 nell'indice poteva finire la durata del brano seguente, e un
    testo letto a meta' risultava completo: cosi' si ripara da solo."""
    nome = chiave(percorso)
    if nome is None:
        return None
    with _blocco:
        dati = _leggi_l_indice().get(nome)
    if not isinstance(dati, dict) or not os.path.isfile(os.path.join(cartella(), nome + ".lrc")):
        return None
    tratti = unisci(dati.get("coperti") or [])
    durata = float(durata or dati.get("durata") or 0)
    return {"coperti": tratti, "durata": durata, "righe": int(dati.get("righe") or 0), "archivio": dati.get("archivio") or "",
            "completo": _completo(tratti, durata)}


def _completo(tratti, durata):
    """Vero se i tratti letti coprono il video fino a MARGINE dalla durata."""
    return durata > 0 and sum(fine - inizio for inizio, fine in unisci(tratti)) >= durata - MARGINE


def righe(percorso):
    """Le righe del testo salvato del video, come karaoke.dal_lrc, o []; e il
    video conta come ascoltato oggi, per la pulizia."""
    import karaoke

    nome = chiave(percorso)
    if nome is None:
        return []
    file_del_testo = os.path.join(cartella(), nome + ".lrc")
    try:
        with open(file_del_testo, encoding="utf-8") as f:
            testo = f.read()
    except OSError:
        return []
    ascoltato(percorso)
    return karaoke.dal_lrc(testo)


def ascoltato(percorso):
    """Il video conta come ascoltato oggi: la pulizia lo lascia stare."""
    nome = chiave(percorso)
    if nome is None:
        return
    with _blocco:
        testi = _leggi_l_indice()
        if nome in testi and testi[nome].get("ascoltato") != _oggi():
            testi[nome]["ascoltato"] = _oggi()
            with contextlib.suppress(OSError):
                _scrivi_l_indice(testi)


def _gruppi_del_file(testo):
    """I gruppi (istante, [righe]) di un .lrc scritto da qui: le righe con lo
    stesso istante, comparse insieme sullo schermo, stanno insieme."""
    gruppi = {}
    for riga in testo.splitlines():
        trovato = re.match(r"\[(\d{1,3}):(\d{2})\.(\d{2})\](.*)", riga)
        if trovato and trovato.group(4).strip():
            istante = int(trovato.group(1)) * 60 + int(trovato.group(2)) + int(trovato.group(3)) / 100
            gruppi.setdefault(round(istante, 2), []).append(trovato.group(4).strip())
    return sorted(gruppi.items())


def _orario(istante):
    centesimi = round(istante * 100)
    return f"[{centesimi // 6000:02d}:{centesimi // 100 % 60:02d}.{centesimi % 100:02d}]"


def testo_lrc(titolo, gruppi):
    """Il .lrc dei gruppi (istante, [righe]): una riga vuota fra un gruppo e
    l'altro, che karaoke.dal_lrc legge come l'inizio di una strofa."""
    pezzi = [f"[ti:{' '.join(titolo.split())}]", "[re:MeTeOra]"]
    for istante, testi in gruppi:
        pezzi.append("")
        pezzi.extend(_orario(istante) + " ".join(t.split()) for t in testi if t.strip())
    return "\n".join(pezzi) + "\n"


def salva(percorso, titolo, durata, gruppi, tratti, archivio=""):
    """Aggiunge al testo del video i gruppi (istante, [righe]) letti e i tratti
    (inizio, fine) coperti, a quello che c'era. archivio e' il testo
    dell'archivio usato, come Adele - Hello, o vuoto. Torna, per le
    statistiche, {"righe": quante ne ha ora il testo, "nuovo": vero se prima
    non c'era, "completato": vero se e' diventato completo adesso}; None se
    non si e' potuto salvare."""
    nome = chiave(percorso)
    if nome is None or not (gruppi or tratti):
        return None
    file_del_testo = os.path.join(cartella(), nome + ".lrc")
    with _blocco:
        testi = _leggi_l_indice()
        prima = testi.get(nome) if isinstance(testi.get(nome), dict) else {}
        try:
            with open(file_del_testo, encoding="utf-8") as f:
                vecchi = _gruppi_del_file(f.read())
        except OSError:
            vecchi, prima = [], {}
        tutti = {istante: list(righe_del_gruppo) for istante, righe_del_gruppo in vecchi}
        for istante, righe_del_gruppo in gruppi:
            istante = round(float(istante), 2)
            # Lo stesso gruppo gia' salvato, a un passo di distanza, si
            # sostituisce: un salvataggio di prima puo' averne avuto solo una
            # parte, che la lettura poi ha completato (3.28.3).
            vicino = next((altro for altro in tutti if abs(istante - altro) < 0.5), None)
            if vicino is not None:
                del tutti[vicino]
            tutti[istante] = list(righe_del_gruppo)
        ordinati = sorted(tutti.items())
        quante = sum(len(r) for _istante, r in ordinati)
        durata_vera = round(float(durata or prima.get("durata") or 0), 1)
        coperti_prima = prima.get("coperti") or []
        coperti = unisci([*coperti_prima, *tratti])
        testi[nome] = {"origine": percorso, "titolo": titolo, "durata": durata_vera, "coperti": [[round(a, 1), round(b, 1)] for a, b in coperti],
            "archivio": archivio or prima.get("archivio") or "", "creato": prima.get("creato") or _oggi(), "ascoltato": _oggi(), "righe": quante}
        try:
            _scrivi(nome + ".lrc", testo_lrc(titolo, ordinati))
            _scrivi_l_indice(testi)
        except OSError:
            return None
    return {"righe": quante, "nuovo": not prima, "completato": _completo(coperti, durata_vera) and not _completo(coperti_prima, durata_vera)}


def pulisci(oggi=None):
    """Toglie i testi non ascoltati da GIORNI giorni, e i file della cartella
    che l'indice non conosce piu'. Torna quanti testi ha tolto."""
    oggi = oggi or datetime.date.today()
    limite = (oggi - datetime.timedelta(days=GIORNI)).isoformat()
    tolti = 0
    with _blocco:
        grezzi = _indice_grezzo()
        testi = _leggi_l_indice()
        # Le voci che non si recuperano sono gia' fuori da testi, e l'indice
        # si riscrive senza di loro.
        vecchi = [nome for nome, dati in testi.items() if dati["ascoltato"] < limite]
        for nome in vecchi:
            del testi[nome]
        try:
            presenti = os.listdir(cartella())
        except OSError:
            return 0
        for file_del_testo in presenti:
            if _NOME_DEL_FILE.match(file_del_testo) and file_del_testo[:-4] not in testi:
                try:
                    os.remove(os.path.join(cartella(), file_del_testo))
                    tolti += 1
                except OSError:
                    pass
        if vecchi or len(testi) + len(vecchi) != len(grezzi):
            with contextlib.suppress(OSError):
                _scrivi_l_indice(testi)
    return tolti
