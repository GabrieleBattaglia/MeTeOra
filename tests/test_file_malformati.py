# MeTeOra, le prove dei file dei dati che sono un JSON valido ma di un'altra forma.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Fable 5.2, UltraCode).
# 08/12/2026: nasce con la 3.31.8, rilievo R8 della revisione 1.

"""Un file dei dati rovinato da una modifica a mano puo' restare un JSON
valido e avere un'altra forma: una lista in cima, una playlist che non e'
un dizionario, un valore null dove serve una lista. Fino alla 3.31.7
l'archivio delle playlist e lo schedario sollevavano eccezioni che nessuno
prendeva, dentro il costruttore della finestra: MeTeOra non partiva piu',
senza una parola."""

import json
import os
import re

import pytest

import schedario as modulo_schedario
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
