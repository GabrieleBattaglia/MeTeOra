# MeTeOra, le prove delle voci della plancia dopo Rinomina file.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 08/12/2026: nasce con la 3.31.19, rilievo R18 della revisione 1.

"""L'indice delle voci dei file teneva sotto il nome vecchio le voci che la
rinomina non rifa', come quelle di Questo PC: le etichette rinfrescate per
il solo file, come In riproduzione, non le trovavano piu'."""


def _cartella(finestra, tmp_path):
    for nome in ("a.mp3", "b.mp3"):
        (tmp_path / nome).write_bytes(b"")
    pl = finestra._temporanea(str(tmp_path))
    voci = [finestra._aggiungi_voce(finestra.nodo_pc, "file", pl, brano) for brano in pl.brani]
    return pl, voci


def _rinomina(finestra, tmp_path, brano):
    vecchio, nuovo = brano.percorso, str(tmp_path / "nuovo.mp3")
    (tmp_path / "a.mp3").rename(nuovo)
    finestra._segui_la_rinomina(vecchio, nuovo, {})
    return vecchio, nuovo


def test_le_voci_passano_al_nome_nuovo(finestra, tmp_path):
    pl, voci = _cartella(finestra, tmp_path)
    vecchio, nuovo = _rinomina(finestra, tmp_path, pl.brani[0])
    assert pl.brani[0].percorso == nuovo
    assert vecchio not in finestra._voci_dei_file
    assert list(finestra._voci_dei_file[nuovo].values()) == [voci[0]]
    assert finestra._dati(voci[0])["chiave_dell_indice"] == nuovo


def test_l_etichetta_del_solo_file_si_rinfresca(finestra, tmp_path):
    pl, voci = _cartella(finestra, tmp_path)
    _vecchio, nuovo = _rinomina(finestra, tmp_path, pl.brani[0])
    prima = finestra.albero.GetItemText(voci[0])
    pl.brani[0].saltato = True
    finestra._aggiorna_etichette(solo={nuovo})
    assert finestra.albero.GetItemText(voci[0]) != prima


def test_il_brano_annunciato_passa_al_nome_nuovo(finestra, tmp_path):
    pl, _voci = _cartella(finestra, tmp_path)
    finestra._annunciato = pl.brani[0].percorso
    _vecchio, nuovo = _rinomina(finestra, tmp_path, pl.brani[0])
    assert finestra._annunciato == nuovo


def test_la_voce_tolta_lascia_l_indice(finestra, tmp_path):
    pl, voci = _cartella(finestra, tmp_path)
    _vecchio, nuovo = _rinomina(finestra, tmp_path, pl.brani[0])
    finestra.albero.Delete(voci[0])
    assert nuovo not in finestra._voci_dei_file
