# MeTeOra, le associazioni dei formati: Apri con MeTeOra e le app predefinite di Windows.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 04/10/2026: nasce con la 1.91.0, tappa 12 d del piano. Nella 1.113.0 le playlist M3U, M3U8 e PLS, con un ProgID loro. Nella 3.0.0 i testi passano da lingua.py, per le traduzioni. Nella 3.31.0 il verbo Apri con MultiSelectModel Player, anche per chi aveva gia' associato. Nella 3.31.111 _cancella_albero non gira in tondo.

"""Le associazioni dei formati (1.91.0).

Solo per l'utente di Windows, in HKEY_CURRENT_USER: niente diritti di
amministratore. registra() fa comparire MeTeOra in Apri con per tutti i
formati che suona, e dalla 1.113.0 per le playlist che importa, e fra le
app predefinite delle impostazioni di Windows;
renderlo il programma predefinito, pero', Windows non lo lascia fare a un
programma da solo: lo sceglie chi usa il PC, nella pagina che apri_le_app_predefinite()
apre. togli() cancella soltanto le chiavi e i valori che registra() ha scritto.
Il modulo del registro e' un parametro, cosi' le prove non toccano quello vero.
"""

import contextlib
import os
import winreg

import formati
from lingua import _

NOME = "MeTeOra"
PROGID_AUDIO = "MeTeOra.Audio"
PROGID_VIDEO = "MeTeOra.Video"
PROGID_PLAYLIST = "MeTeOra.Playlist"
# I tre ProgID, con la descrizione che Windows mostra.
PROGID = (
    # Traduttori: il tipo dei file audio associati a MeTeOra, come lo mostra Esplora risorse.
    (PROGID_AUDIO, _("Audio per MeTeOra")),
    # Traduttori: come sopra, per i file video.
    (PROGID_VIDEO, _("Video per MeTeOra")),
    # Traduttori: come sopra, per le playlist M3U e PLS.
    (PROGID_PLAYLIST, _("Playlist per MeTeOra")),
)
_CLASSI = r"Software\Classes"
_APPLICAZIONE = rf"{_CLASSI}\Applications\MeTeOra.exe"
_CAPACITA = r"Software\MeTeOra\Capabilities"
_REGISTRATE = r"Software\RegisteredApplications"
_SHCNE_ASSOCCHANGED = 0x08000000
# Il modello della selezione multipla del verbo Apri (3.31.0): senza, con piu'
# di 15 file selezionati Esplora risorse non lo offre, e Invio non fa niente.
# Esplora risorse lancia comunque una copia di MeTeOra per file, e l'istanza
# unica le riunisce.
_SELEZIONE_MULTIPLA = {"MultiSelectModel": "Player"}


def estensioni():
    """Le estensioni di MeTeOra, con il loro ProgID: video, audio, o dalla
    1.113.0 playlist, per gli M3U e i PLS che MeTeOra importa."""
    tipi = {estensione: (PROGID_VIDEO if estensione in formati.VIDEO else PROGID_AUDIO) for estensione in formati.TUTTI}
    tipi.update(dict.fromkeys(formati.PLAYLIST, PROGID_PLAYLIST))
    return dict(sorted(tipi.items()))


def _scrivi(reg, percorso, valori):
    with reg.CreateKeyEx(reg.HKEY_CURRENT_USER, percorso, 0, reg.KEY_WRITE) as chiave:
        for nome, valore in valori.items():
            reg.SetValueEx(chiave, nome, 0, reg.REG_SZ, valore)


def registra(eseguibile, reg=winreg):
    """Scrive le chiavi: l'applicazione con i tipi che apre, i tre ProgID,
    MeTeOra fra i programmi di Apri con di ogni estensione, e le capacita'
    per le app predefinite. Torna quante estensioni ha registrato."""
    comando = f'"{eseguibile}" "%1"'
    icona = f'"{eseguibile}",0'
    tipi = estensioni()
    _scrivi(reg, _APPLICAZIONE, {"FriendlyAppName": NOME})
    _scrivi(reg, rf"{_APPLICAZIONE}\shell\open", _SELEZIONE_MULTIPLA)
    _scrivi(reg, rf"{_APPLICAZIONE}\shell\open\command", {"": comando})
    _scrivi(reg, rf"{_APPLICAZIONE}\SupportedTypes", dict.fromkeys(tipi, ""))
    for progid, descrizione in PROGID:
        _scrivi(reg, rf"{_CLASSI}\{progid}", {"": descrizione})
        _scrivi(reg, rf"{_CLASSI}\{progid}\DefaultIcon", {"": icona})
        _scrivi(reg, rf"{_CLASSI}\{progid}\shell\open", _SELEZIONE_MULTIPLA)
        _scrivi(reg, rf"{_CLASSI}\{progid}\shell\open\command", {"": comando})
    for estensione, progid in tipi.items():
        _scrivi(reg, rf"{_CLASSI}\{estensione}\OpenWithProgids", {progid: ""})
    # Traduttori: la descrizione di MeTeOra fra le app predefinite delle impostazioni di Windows.
    _scrivi(reg, _CAPACITA, {"ApplicationName": NOME, "ApplicationDescription": _("Lettore audio e video accessibile")})
    _scrivi(reg, rf"{_CAPACITA}\FileAssociations", tipi)
    _scrivi(reg, _REGISTRATE, {NOME: _CAPACITA})
    _avvisa_windows()
    return len(tipi)


def aggiorna(eseguibile, reg=winreg):
    """All'avvio del programma compilato (3.31.0): se MeTeOra e' gia'
    associato, con questo eseguibile, al verbo Apri dell'applicazione e dei
    ProgID manca la selezione multipla delle versioni di prima, e la si
    scrive. Non associa niente di nuovo. Torna vero se ha scritto."""
    comando = f'"{eseguibile}" "%1"'
    verbi = [rf"{_APPLICAZIONE}\shell\open", *(rf"{_CLASSI}\{progid}\shell\open" for progid, _descrizione in PROGID)]
    scritti = False
    for verbo in verbi:
        try:
            with reg.OpenKey(reg.HKEY_CURRENT_USER, rf"{verbo}\command", 0, reg.KEY_READ) as chiave:
                gia = reg.QueryValueEx(chiave, "")[0]
        except OSError:
            continue
        if os.path.normcase(gia) != os.path.normcase(comando):
            continue
        try:
            with reg.OpenKey(reg.HKEY_CURRENT_USER, verbo, 0, reg.KEY_READ) as chiave:
                if reg.QueryValueEx(chiave, "MultiSelectModel")[0] == _SELEZIONE_MULTIPLA["MultiSelectModel"]:
                    continue
        except OSError:
            pass
        _scrivi(reg, verbo, _SELEZIONE_MULTIPLA)
        scritti = True
    if scritti:
        _avvisa_windows()
    return scritti


def _cancella_albero(reg, percorso):
    """Cancella una chiave con tutte le sue sottochiavi, se c'e'."""
    try:
        chiave = reg.OpenKey(reg.HKEY_CURRENT_USER, percorso, 0, reg.KEY_READ | reg.KEY_WRITE)
    except OSError:
        return
    # Prima l'elenco delle sottochiavi, poi una cancellazione ciascuna: con
    # EnumKey(chiave, 0) a ogni giro, una sottochiave che non si lascia
    # cancellare tornava sempre, e il ciclo non finiva piu', nel filo della
    # finestra (3.31.111, rilievo R121).
    figlie = []
    with chiave:
        while True:
            try:
                figlie.append(reg.EnumKey(chiave, len(figlie)))
            except OSError:
                break
    for figlia in figlie:
        _cancella_albero(reg, rf"{percorso}\{figlia}")
    with contextlib.suppress(OSError):
        reg.DeleteKey(reg.HKEY_CURRENT_USER, percorso)


def _cancella_valore(reg, percorso, nome):
    with contextlib.suppress(OSError), reg.OpenKey(reg.HKEY_CURRENT_USER, percorso, 0, reg.KEY_WRITE) as chiave:
        reg.DeleteValue(chiave, nome)


def togli(reg=winreg):
    """Cancella cio' che registra() ha scritto, e solo quello: le chiavi delle
    estensioni restano, perche' sono anche di altri programmi."""
    _cancella_albero(reg, _APPLICAZIONE)
    for progid, _descrizione in PROGID:
        _cancella_albero(reg, rf"{_CLASSI}\{progid}")
    for estensione, progid in estensioni().items():
        _cancella_valore(reg, rf"{_CLASSI}\{estensione}\OpenWithProgids", progid)
    _cancella_albero(reg, r"Software\MeTeOra")
    _cancella_valore(reg, _REGISTRATE, NOME)
    _avvisa_windows()


def _avvisa_windows():
    """Esplora risorse rilegge le associazioni."""
    with contextlib.suppress(Exception):
        import ctypes

        ctypes.windll.shell32.SHChangeNotify(_SHCNE_ASSOCCHANGED, 0, None, None)


def apri_le_app_predefinite():
    """La pagina delle app predefinite di Windows, su MeTeOra se Windows la sa
    aprire, altrimenti l'elenco intero."""
    try:
        os.startfile(f"ms-settings:defaultapps?registeredAppUser={NOME}")  # noqa: S606 - una pagina delle impostazioni di Windows
    except OSError:
        os.startfile("ms-settings:defaultapps")  # noqa: S606, S607 - una pagina delle impostazioni di Windows
