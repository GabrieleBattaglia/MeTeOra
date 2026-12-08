# MeTeOra, le prove dei file dei dati che sono un JSON valido ma di un'altra forma.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Fable 5.2, UltraCode).
# 08/12/2026: nasce con la 3.31.8, rilievo R8 della revisione 1.

"""Un file dei dati rovinato da una modifica a mano puo' restare un JSON
valido e avere un'altra forma: una lista in cima, una playlist che non e'
un dizionario, un valore null dove serve una lista. Fino alla 3.31.7
l'archivio delle playlist e lo schedario sollevavano eccezioni che nessuno
prendeva, dentro il costruttore della finestra: MeTeOra non partiva piu',
senza una parola. Dalla 3.31.9, rilievo R9, c'e' anche la ripresa salvata
nelle impostazioni: bastava che fosse un dizionario, e un percorso o un
punto di un altro tipo facevano cadere MeTeOra a ogni avvio."""

import json
import os
import re

import pytest

import schedario as modulo_schedario
from impostazioni import Impostazioni
from playlist import ERRORI_DEL_FILE, Archivio
from schedario import Schedario

BUONA = {"nome": "Rock", "brani": [{"percorso": "C:\\m\\a.mp3"}]}
PLAYLIST_MALFORMATE = {
    "lista_in_cima": "[]",
    "testo_in_cima": '"ciao"',
    "playlist_dizionario": json.dumps({"playlist": {"Rock": 1}}),
    "playlist_con_un_testo": json.dumps({"playlist": [BUONA, "Jazz"]}),
    "playlist_null": json.dumps({"playlist": None}),
    "brani_null": json.dumps({"playlist": [{"nome": "Rock", "brani": None}]}),
    "brano_che_e_un_testo": json.dumps({"playlist": [{"nome": "Rock", "brani": ["C:\\m\\a.mp3"]}]}),
    "nome_che_e_un_numero": json.dumps({"playlist": [{"nome": 5, "brani": []}]}),
    "percorso_che_e_un_numero": json.dumps({"playlist": [{"nome": "Rock", "brani": [{"percorso": 7}]}]}),
    "senza_nome": json.dumps({"playlist": [{"brani": []}]}),
    "annidato_senza_fine": "[" * 100000 + "]" * 100000,
    # Le playlist sono buone, e l'errore arriva dopo: l'archivio resta vuoto lo stesso.
    "indirizzi_rotti": json.dumps({"playlist": [BUONA], "preferiti": BUONA, "indirizzi": {"brani": ["https://x"]}}),
    "radio_rotte": json.dumps({"playlist": [BUONA], "indirizzi": {"brani": [], "playlist": [BUONA]}, "radio": {"brani": [5]}}),
    "playlist_dei_siti_rotte": json.dumps({"playlist": [BUONA], "indirizzi": {"brani": [], "playlist": None}}),
}


@pytest.mark.parametrize("caso", sorted(PLAYLIST_MALFORMATE))
def test_l_archivio_di_un_altra_forma_e_un_errore_previsto_e_resta_vuoto(caso, tmp_path):
    percorso = tmp_path / "Playlist.json"
    percorso.write_text(PLAYLIST_MALFORMATE[caso], encoding="utf-8")
    archivio = Archivio(str(percorso))
    with pytest.raises(ERRORI_DEL_FILE):
        archivio.carica()
    assert archivio.playlist == [] and archivio.in_rete == []
    assert archivio.preferiti.brani == [] and archivio.preferiti_in_rete.brani == [] and archivio.indirizzi.brani == [] and archivio.radio.brani == []


def test_l_archivio_buono_si_carica_come_prima(tmp_path):
    percorso = tmp_path / "Playlist.json"
    percorso.write_text(json.dumps({"playlist": [BUONA], "preferiti": {"nome": "x", "brani": [{"percorso": "C:\\m\\b.mp3"}, {"percorso": "https://sito/c"}]},
        "indirizzi": {"brani": [{"percorso": "https://sito/d"}, {"percorso": "C:\\no.mp3"}], "playlist": [{"nome": "Album", "brani": [], "indirizzo": "https://sito/album"}]},
        "radio": {"brani": [{"percorso": "https://radio/e", "radio": {"uuid": "u"}}, {"percorso": "https://radio/f"}]}}), encoding="utf-8")
    archivio = Archivio(str(percorso))
    archivio.carica()
    assert [pl.nome for pl in archivio.playlist] == ["Rock"] and [b.percorso for b in archivio.playlist[0].brani] == ["C:\\m\\a.mp3"]
    assert [b.percorso for b in archivio.preferiti.brani] == ["C:\\m\\b.mp3"] and [b.percorso for b in archivio.preferiti_in_rete.brani] == ["https://sito/c"]
    assert [b.percorso for b in archivio.indirizzi.brani] == ["https://sito/d"] and [pl.nome for pl in archivio.in_rete] == ["Album"]
    assert [b.percorso for b in archivio.radio.brani] == ["https://radio/e"]


def test_caricare_di_nuovo_un_archivio_rovinato_lo_svuota(tmp_path):
    percorso = tmp_path / "Playlist.json"
    percorso.write_text(json.dumps({"playlist": [BUONA]}), encoding="utf-8")
    archivio = Archivio(str(percorso))
    archivio.carica()
    assert len(archivio.playlist) == 1
    percorso.write_text("[]", encoding="utf-8")
    with pytest.raises(ERRORI_DEL_FILE):
        archivio.carica()
    assert archivio.playlist == []


SCHEDARI_MALFORMATI = {
    "lista_in_cima": "[]",
    "numero_in_cima": "5",
    "annidato_senza_fine": "[" * 100000 + "]" * 100000,
    "schede_lista": json.dumps({"versione": modulo_schedario.VERSIONE_DEL_FILE, "schede": ["a"]}),
    "durata_a_parole": json.dumps({"versione": modulo_schedario.VERSIONE_DEL_FILE, "schede": {"c:\\m\\a.mp3": {"durata": "lunga", "dim": 5}}}),
    "tag_v_a_parole": json.dumps({"versione": modulo_schedario.VERSIONE_DEL_FILE, "schede": {"c:\\m\\a.mp3": {"durata": 10.0, "dim": 5, "tag_v": "uno"}}}),
}


@pytest.mark.parametrize("caso", sorted(SCHEDARI_MALFORMATI))
def test_lo_schedario_di_un_altra_forma_riparte_vuoto(caso, tmp_path):
    percorso = tmp_path / "Schedario.json"
    percorso.write_text(SCHEDARI_MALFORMATI[caso], encoding="utf-8")
    schedario = Schedario(str(percorso))
    schedario.carica()
    assert schedario.schede == {}


def test_lo_schedario_scarta_le_schede_che_non_sono_dizionari(tmp_path):
    percorso = tmp_path / "Schedario.json"
    sid = "c:\\m\\brano.sid"
    percorso.write_text(json.dumps({"versione": modulo_schedario.VERSIONE_DEL_FILE, "schede": {sid: {"sottobrani": 3}, "c:\\m\\a.mp3": "rotta", "c:\\m\\b.mp3": None,
        "c:\\m\\c.mp3": 7}}), encoding="utf-8")
    schedario = Schedario(str(percorso))
    schedario.carica()
    assert list(schedario.schede) == [sid]


@pytest.mark.parametrize("caso", ["lista_in_cima", "playlist_con_un_testo", "brani_null", "radio_rotte"])
def test_meteora_parte_e_lo_dice_con_le_playlist_di_un_altra_forma(caso, app, tmp_path, suoni_annotati):
    import finestra as modulo

    percorso = tmp_path / modulo.FILE_PLAYLIST
    percorso.write_text(PLAYLIST_MALFORMATE[caso], encoding="utf-8")
    (tmp_path / modulo.FILE_SCHEDARIO).write_text("[]", encoding="utf-8")
    f = modulo.Finestra(ao="null", cartella_dati=str(tmp_path))
    try:
        assert f.archivio.playlist == [] and f.schedario.schede == {}
        avvisi = [re.sub(r" \d\d:\d\d$", "", riga) for riga in f._righe if riga.startswith("Il file delle playlist non si legge, e parto senza playlist: ")]
        assert len(avvisi) == 1 and not avvisi[0].endswith(": ")
        # Il file rovinato resta com'e': le playlist nuove vanno accanto.
        assert f.archivio.percorso == str(percorso) + ".nuovo"
        f._aggiungi(None, ["C:\\m\\a.mp3"], nome="Nuova")
        assert percorso.read_text(encoding="utf-8") == PLAYLIST_MALFORMATE[caso] and os.path.isfile(str(percorso) + ".nuovo")
    finally:
        f.Close(force=True)
        f.Destroy()


# La ripresa salvata nelle impostazioni (3.31.9, rilievo R9).

RIPRESA_BUONA = {"percorso": "C:\\m\\a.mp3", "sottobrano": None, "numero": 2, "posizione": 75.5, "tipo": "playlist", "indice": 0}
RIPRESE_ROVINATE = {
    "lista": [],
    "testo": "C:\\m\\a.mp3",
    "percorso_lista": {**RIPRESA_BUONA, "percorso": ["C:\\m\\a.mp3"]},
    "percorso_numero": {**RIPRESA_BUONA, "percorso": 7},
    "percorso_null": {**RIPRESA_BUONA, "percorso": None},
    "posizione_testo": {**RIPRESA_BUONA, "posizione": "75.5"},
    "posizione_null": {**RIPRESA_BUONA, "posizione": None},
    "posizione_lista": {**RIPRESA_BUONA, "posizione": [75.5]},
    "posizione_vera": {**RIPRESA_BUONA, "posizione": True},
    "posizione_nan": {**RIPRESA_BUONA, "posizione": float("nan")},
    "posizione_infinita": {**RIPRESA_BUONA, "posizione": float("inf")},
    "posizione_enorme": {**RIPRESA_BUONA, "posizione": 10 ** 400},
    "numero_testo": {**RIPRESA_BUONA, "numero": "2"},
    "numero_negativo": {**RIPRESA_BUONA, "numero": -1},
    "numero_vero": {**RIPRESA_BUONA, "numero": True},
    "sottobrano_con_i_decimali": {**RIPRESA_BUONA, "sottobrano": 1.5},
    "sottobrano_lista": {**RIPRESA_BUONA, "sottobrano": [1]},
    "tipo_numero": {**RIPRESA_BUONA, "tipo": 3},
    "indice_testo": {**RIPRESA_BUONA, "indice": "0"},
    "cartella_lista": {"percorso": "C:\\m\\a.mp3", "posizione": 1.0, "tipo": "cartella", "cartella": ["C:\\m"]},
    "cartella_null": {"percorso": "C:\\m\\a.mp3", "posizione": 1.0, "tipo": "ricorsiva", "cartella": None},
    "indirizzo_numero": {"percorso": "https://x/y", "posizione": 1.0, "tipo": "in_rete", "indirizzo": 5},
}
RIPRESE_BUONE = {
    "vuota": {},
    "intera": RIPRESA_BUONA,
    "solo_il_percorso": {"percorso": "x"},
    "delle_versioni_di_prima": {"percorso": "C:\\m\\a.mp3", "posizione": 12},
    "da_una_cartella": {"percorso": "C:\\m\\a.mp3", "sottobrano": 3, "numero": None, "posizione": 0, "tipo": "ricorsiva", "cartella": "C:\\m"},
    "da_un_sito": {"percorso": "https://x/y", "sottobrano": None, "numero": 0, "posizione": 4.25, "tipo": "in_rete", "indirizzo": "https://x"},
    "preferiti_in_rete": {"percorso": "https://x/y", "posizione": 4.25, "tipo": "in_rete", "indirizzo": None},
    "sotto_zero": {**RIPRESA_BUONA, "posizione": -0.02},
    "con_una_chiave_che_non_conosco": {**RIPRESA_BUONA, "di_domani": [1, 2]},
}


def _impostazioni_con(tmp_path, ripresa):
    percorso = tmp_path / "imp.json"
    percorso.write_text(json.dumps({"volume": 80, "ripresa": ripresa}), encoding="utf-8")
    imp = Impostazioni(str(percorso))
    imp.carica()
    return imp


@pytest.mark.parametrize("caso", sorted(RIPRESE_ROVINATE))
def test_la_ripresa_rovinata_si_scarta_e_il_resto_resta(caso, tmp_path):
    imp = _impostazioni_con(tmp_path, RIPRESE_ROVINATE[caso])
    assert imp["ripresa"] == {} and imp["volume"] == 80


@pytest.mark.parametrize("caso", sorted(RIPRESE_BUONE))
def test_la_ripresa_buona_resta(caso, tmp_path):
    assert _impostazioni_con(tmp_path, RIPRESE_BUONE[caso])["ripresa"] == RIPRESE_BUONE[caso]


@pytest.mark.parametrize("caso", ["percorso_lista", "posizione_testo", "posizione_nan", "cartella_lista"])
def test_meteora_parte_con_la_ripresa_rovinata(caso, app, tmp_path):
    import finestra as modulo

    (tmp_path / modulo.FILE_IMPOSTAZIONI).write_text(json.dumps({"ripresa": RIPRESE_ROVINATE[caso]}), encoding="utf-8")
    f = modulo.Finestra(ao="null", cartella_dati=str(tmp_path))
    try:
        assert f.impostazioni["ripresa"] == {}
        f.riprendi()
        assert f.coda.corrente is None and not any(riga.startswith("Problema interno") for riga in f._righe)
    finally:
        f.Close(force=True)
        f.Destroy()


@pytest.mark.parametrize("caso", ["percorso_lista", "posizione_testo", "cartella_lista", "numero_testo"])
def test_un_guasto_della_ripresa_non_ferma_l_avvio(caso, finestra, monkeypatch, tmp_path, suoni_annotati):
    # La ripresa rovinata dopo il caricamento, che e' cio' che il controllo
    # non vede: riprendi lo dice, lo scrive nel registro e torna.
    import registro

    brano = tmp_path / "a.mp3"
    brano.write_bytes(b"")
    nel_registro = []
    monkeypatch.setattr(registro, "problema", lambda tipo, valore, traccia: nel_registro.append(tipo))
    stato = dict(RIPRESE_ROVINATE[caso])
    if isinstance(stato.get("percorso"), str):
        stato["percorso"] = str(brano)
    finestra.impostazioni["ripresa"] = stato
    finestra.riprendi()
    if caso == "numero_testo":
        # Un numero che non e' un intero la ripresa lo reggeva gia': cerca il brano per percorso.
        assert not nel_registro and finestra.coda.corrente.percorso == str(brano)
        return
    assert len(nel_registro) == 1 and suoni_annotati[-1] == "problema"
    assert finestra._righe[-1].startswith("Problema interno: ")


def test_la_ripresa_sotto_zero_parte_da_zero(finestra, monkeypatch, tmp_path):
    brano = tmp_path / "a.mp3"
    brano.write_bytes(b"")
    suonati = []
    monkeypatch.setattr(finestra.motore, "suona", lambda percorso, sottobrano=None, **altro: suonati.append((percorso, altro)))
    finestra.impostazioni["ripresa"] = {"percorso": str(brano), "posizione": -0.02}
    finestra.riprendi()
    assert suonati == [(str(brano), {"inizio": 0, "in_pausa": True})]


# Il .nuovo delle playlist si rilegge finche' il file vero resta illeggibile
# (3.31.12, rilievo R12 della revisione 1).

ROVINATO = '{"playlist": [{"nome": "Rock", "brani": ['


def test_al_primo_guasto_le_playlist_nuove_vanno_nel_nuovo(tmp_path):
    percorso = tmp_path / "Playlist.json"
    percorso.write_text(ROVINATO, encoding="utf-8")
    archivio = Archivio(str(percorso))
    archivio.apri()
    assert archivio.errore and not archivio.da_nuovo and archivio.playlist == []
    assert archivio.percorso == str(percorso) + ".nuovo"


def test_alla_volta_dopo_si_riparte_dal_nuovo(tmp_path):
    percorso = tmp_path / "Playlist.json"
    percorso.write_text(ROVINATO, encoding="utf-8")
    (tmp_path / "Playlist.json.nuovo").write_text(json.dumps({"playlist": [BUONA], "preferiti": {"nome": "x", "brani": [{"percorso": "C:\\m\\b.mp3"}]}}),
        encoding="utf-8")
    archivio = Archivio(str(percorso))
    archivio.apri()
    assert archivio.errore and archivio.da_nuovo and archivio.percorso == str(percorso) + ".nuovo"
    assert [pl.nome for pl in archivio.playlist] == ["Rock"] and [b.percorso for b in archivio.preferiti.brani] == ["C:\\m\\b.mp3"]
    # Il file vero resta com'e'.
    assert percorso.read_text(encoding="utf-8") == ROVINATO


def test_un_nuovo_rovinato_fa_partire_senza_playlist(tmp_path):
    percorso = tmp_path / "Playlist.json"
    percorso.write_text(ROVINATO, encoding="utf-8")
    (tmp_path / "Playlist.json.nuovo").write_text("[]", encoding="utf-8")
    archivio = Archivio(str(percorso))
    archivio.apri()
    assert archivio.errore and not archivio.da_nuovo and archivio.playlist == [] and archivio.percorso == str(percorso) + ".nuovo"


def test_riparato_il_file_vero_vale_quello(tmp_path):
    percorso = tmp_path / "Playlist.json"
    percorso.write_text(json.dumps({"playlist": [BUONA]}), encoding="utf-8")
    (tmp_path / "Playlist.json.nuovo").write_text(json.dumps({"playlist": []}), encoding="utf-8")
    archivio = Archivio(str(percorso))
    archivio.apri()
    assert archivio.errore is None and not archivio.da_nuovo and archivio.percorso == str(percorso)
    assert [pl.nome for pl in archivio.playlist] == ["Rock"]


def test_le_playlist_fatte_dopo_il_guasto_restano_ai_riavvii(app, tmp_path):
    # Fino alla 3.31.11 il secondo avvio ripartiva da vuoti, e il primo
    # salvataggio riscriveva il .nuovo: la playlist fatta dopo il guasto spariva.
    import finestra as modulo

    percorso = tmp_path / modulo.FILE_PLAYLIST
    percorso.write_text(ROVINATO, encoding="utf-8")

    def avvisi(f):
        return [re.sub(r" \d\d:\d\d$", "", riga) for riga in f._righe if riga.startswith("Il file delle playlist non si legge")]

    prima = modulo.Finestra(ao="null", cartella_dati=str(tmp_path))
    try:
        righe = avvisi(prima)
        assert len(righe) == 1 and righe[0].endswith(". Le playlist nuove vanno in MeTeOra - Playlist.json.nuovo.")
        assert righe[0].startswith("Il file delle playlist non si legge, e parto senza playlist: ")
        prima._aggiungi(None, ["C:\\m\\a.mp3"], nome="Dopo il guasto")
    finally:
        prima.Close(force=True)
        prima.Destroy()
    for _volta in range(2):
        dopo = modulo.Finestra(ao="null", cartella_dati=str(tmp_path))
        try:
            righe = avvisi(dopo)
            assert len(righe) == 1 and righe[0].endswith(". Riparto da quelle salvate in MeTeOra - Playlist.json.nuovo.")
            assert [pl.nome for pl in dopo.archivio.playlist] == ["Dopo il guasto"]
            # Una radio, o un indirizzo, salvano l'archivio: il .nuovo tiene la playlist.
            dopo.archivio.salva()
        finally:
            dopo.Close(force=True)
            dopo.Destroy()
    assert percorso.read_text(encoding="utf-8") == ROVINATO
    nuovo = json.loads((tmp_path / (modulo.FILE_PLAYLIST + ".nuovo")).read_text(encoding="utf-8"))
    assert [pl["nome"] for pl in nuovo["playlist"]] == ["Dopo il guasto"]
