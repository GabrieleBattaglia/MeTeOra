# MeTeOra, le prove del loop A-B quando la lista o i brani dei suoi punti cambiano.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 08/12/2026: nasce con la 3.31.14, rilievo R14 della revisione 1.

"""Il punto A messo da solo restava nella coda anche quando la sua lista non
si raggiungeva piu': Maiuscolo con X diceva su ogni brano che il punto B
andava nella lista di A, e il loop non si toglieva fino al riavvio."""

import os
import re

from playlist import Brano, Playlist

SCELTA = object()


def _scelto(finestra, monkeypatch, pl, brano):
    """Maiuscolo con X lavora su questo brano, come se la sua voce fosse
    selezionata; le voci vere della plancia restano com'erano."""
    dati_veri = finestra._dati
    monkeypatch.setattr(finestra, "_voce_di_lavoro", lambda: SCELTA)
    monkeypatch.setattr(finestra, "_dati", lambda voce: {"tipo": "brano", "playlist": pl, "brano": brano} if voce is SCELTA else dati_veri(voce))


def _loop(finestra):
    finestra._comando_loop()
    return re.sub(r" \d\d:\d\d$", "", finestra._righe[-1])


def _playlist(finestra, nome, *file):
    finestra._aggiungi(None, [os.path.join("C:\\m", f) for f in file], nome=nome)
    return next(pl for pl in finestra.archivio.playlist if pl.nome == nome)


def test_la_playlist_eliminata_si_porta_via_il_loop(finestra, monkeypatch):
    rock = _playlist(finestra, "Rock", "a.mp3", "b.mp3")
    _scelto(finestra, monkeypatch, rock, rock.brani[0])
    assert _loop(finestra).startswith("Punto A del loop su a.mp3.")
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo, genitore=None: True)
    finestra._elimina_playlist(rock)
    assert finestra.coda.loop_playlist is None and finestra.coda.punto_a is None


def test_la_playlist_eliminata_con_la_selezione_si_porta_via_il_loop(finestra, monkeypatch):
    rock = _playlist(finestra, "Rock", "a.mp3", "b.mp3")
    _scelto(finestra, monkeypatch, rock, rock.brani[0])
    _loop(finestra)
    monkeypatch.undo()
    voce = next(v for v in finestra._figli(finestra.nodo_playlist) if (finestra._dati(v) or {}).get("playlist") is rock)
    monkeypatch.setattr(finestra, "_voci_selezionate", lambda: [voce])
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo, genitore=None: True)
    finestra._cancella_selezione()
    assert rock not in finestra.archivio.playlist and finestra.coda.loop_playlist is None


def test_il_punto_a_di_una_cartella_rifatta_si_rimette(finestra, monkeypatch, tmp_path):
    for nome in ("a.mp3", "b.mp3"):
        (tmp_path / nome).write_bytes(b"")
    prima = finestra._temporanea(str(tmp_path))
    _scelto(finestra, monkeypatch, prima, prima.brani[0])
    assert _loop(finestra).startswith("Punto A del loop su a.mp3.")
    # Un file nuovo nella cartella: la sua lista si rifa', con brani nuovi.
    (tmp_path / "c.mp3").write_bytes(b"")
    dopo = finestra._temporanea(str(tmp_path), [str(tmp_path / n) for n in ("a.mp3", "b.mp3", "c.mp3")])
    assert dopo is not prima
    _scelto(finestra, monkeypatch, dopo, dopo.brani[2])
    # Prima: «Il punto A sta in ...: il punto B va su un brano della stessa lista», per sempre.
    assert _loop(finestra).startswith("Punto A del loop su c.mp3.")
    assert finestra.coda.loop_playlist is dopo and finestra.coda.punto_a is dopo.brani[2]
    _scelto(finestra, monkeypatch, dopo, dopo.brani[0])
    assert _loop(finestra) == "Loop fra c.mp3 e a.mp3: 3 brani. Maiuscolo+X lo toglie."


def test_il_punto_a_di_risultati_sostituiti_si_rimette(finestra, monkeypatch):
    vecchi = Playlist("Risultati", [Brano("C:\\m\\a.mp3"), Brano("C:\\m\\b.mp3")], cartella="")
    finestra.risultati = vecchi
    _scelto(finestra, monkeypatch, vecchi, vecchi.brani[1])
    _loop(finestra)
    finestra.risultati = nuovi = Playlist("Risultati", [Brano("C:\\m\\c.mp3")], cartella="")
    _scelto(finestra, monkeypatch, nuovi, nuovi.brani[0])
    assert _loop(finestra).startswith("Punto A del loop su c.mp3.")


def test_il_punto_a_raggiungibile_resta_e_lo_dice(finestra, monkeypatch):
    # Come prima: la lista di A c'e', e il punto B va li'.
    rock = _playlist(finestra, "Rock", "a.mp3", "b.mp3")
    jazz = _playlist(finestra, "Jazz", "c.mp3")
    _scelto(finestra, monkeypatch, rock, rock.brani[1])
    _loop(finestra)
    _scelto(finestra, monkeypatch, jazz, jazz.brani[0])
    assert _loop(finestra) == "Il punto A sta in Rock: il punto B va su un brano della stessa lista."
    assert finestra.coda.loop_playlist is rock and finestra.coda.punto_a is rock.brani[1]


def test_una_lista_che_c_e_solo_nella_plancia_e_raggiungibile(finestra, monkeypatch):
    # Come un gruppo delle radio: non sta nell'archivio, ma una voce della plancia lo mostra.
    gruppo = Playlist("Radio, rock", [Brano("https://radio/a"), Brano("https://radio/b")], cartella="")
    voce = finestra._aggiungi_voce(finestra.nodo_playlist, "brano", gruppo, gruppo.brani[0])
    assert voce.IsOk()
    _scelto(finestra, monkeypatch, gruppo, gruppo.brani[0])
    _loop(finestra)
    altra = Playlist("Altra", [Brano("https://radio/c")], cartella="")
    _scelto(finestra, monkeypatch, altra, altra.brani[0])
    assert _loop(finestra) == "Il punto A sta in Radio, rock: il punto B va su un brano della stessa lista."


# I punti del loop che escono dalla loro lista per ogni strada (3.31.15,
# rilievo R15 della revisione 1).

def _cartella_con_loop(finestra, monkeypatch, tmp_path, a, b=None):
    """Una cartella con tre file, il loop sui suoi brani a e b (indici), e il
    cestino finto, che toglie il file senza toccare il cestino vero."""
    import questo_pc

    for nome in ("a.mp3", "b.mp3", "c.mp3"):
        (tmp_path / nome).write_bytes(b"")
    pl = finestra._temporanea(str(tmp_path))
    coda = finestra.coda
    coda.loop_playlist, coda.punto_a, coda.punto_b = pl, pl.brani[a], (pl.brani[b] if b is not None else None)
    monkeypatch.setattr(questo_pc, "ha_il_cestino", lambda _percorso: True)
    monkeypatch.setattr(questo_pc, "nel_cestino", lambda percorso: os.remove(percorso) or True)
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo, genitore=None: True)
    voci = [finestra._aggiungi_voce(finestra.nodo_pc, "file", pl, brano) for brano in pl.brani]
    return pl, voci


def test_il_punto_a_nel_cestino_toglie_il_loop(finestra, monkeypatch, tmp_path):
    pl, voci = _cartella_con_loop(finestra, monkeypatch, tmp_path, 0)
    finestra._al_cestino(voci[0])
    assert finestra.coda.loop_playlist is None
    # Prima il Maiuscolo con X seguente, su un altro brano della lista, cadeva con un TypeError.
    _scelto(finestra, monkeypatch, pl, pl.brani[1])
    assert _loop(finestra).startswith("Punto A del loop su c.mp3.")


def test_il_punto_b_nel_cestino_lascia_il_punto_a(finestra, monkeypatch, tmp_path):
    pl, voci = _cartella_con_loop(finestra, monkeypatch, tmp_path, 0, 2)
    finestra._al_cestino(voci[2])
    assert finestra.coda.loop_playlist is pl and finestra.coda.punto_a is pl.brani[0] and finestra.coda.punto_b is None
    # Il punto B si rimette, e il loop torna vero.
    _scelto(finestra, monkeypatch, pl, pl.brani[1])
    assert _loop(finestra) == "Loop fra a.mp3 e b.mp3: 2 brani. Maiuscolo+X lo toglie."


def test_la_selezione_nel_cestino_guarda_il_loop(finestra, monkeypatch, tmp_path):
    pl, voci = _cartella_con_loop(finestra, monkeypatch, tmp_path, 0, 2)
    monkeypatch.setattr(finestra, "_voci_selezionate", lambda: [voci[1], voci[2]])
    finestra._cestina_selezione()
    assert finestra.coda.punto_a is pl.brani[0] and finestra.coda.punto_b is None and finestra.coda.intervallo(pl) is None


def test_canc_sulla_selezione_come_canc_su_un_brano(finestra, monkeypatch):
    # Il solo punto B tolto lascia il punto A, come Canc su un brano; prima
    # la selezione toglieva tutto il loop.
    rock = _playlist(finestra, "Rock", "a.mp3", "b.mp3", "c.mp3")
    coda = finestra.coda
    coda.loop_playlist, coda.punto_a, coda.punto_b = rock, rock.brani[0], rock.brani[2]
    finestra.albero.Expand(next(v for v in finestra._figli(finestra.nodo_playlist) if (finestra._dati(v) or {}).get("playlist") is rock))
    voce = next(v for v in finestra._tutte_le_voci(finestra.nodo_playlist) if (finestra._dati(v) or {}).get("brano") is rock.brani[2])
    monkeypatch.setattr(finestra, "_voci_selezionate", lambda: [voce])
    finestra._cancella_selezione()
    assert coda.loop_playlist is rock and coda.punto_a is rock.brani[0] and coda.punto_b is None


def test_il_loop_senza_il_punto_a_si_rifa(finestra, monkeypatch):
    # L'ultima difesa: se il punto A non e' nella lista quando arriva il B, il loop si rifa' da qui.
    rock = _playlist(finestra, "Rock", "a.mp3", "b.mp3")
    coda = finestra.coda
    coda.loop_playlist, coda.punto_a, coda.punto_b = rock, Brano("C:\\m\\via.mp3"), None
    monkeypatch.setattr(finestra, "_punto_a_raggiungibile", lambda: True)
    _scelto(finestra, monkeypatch, rock, rock.brani[1])
    assert _loop(finestra).startswith("Punto A del loop su b.mp3.")
    assert coda.punto_a is rock.brani[1] and coda.punto_b is None
