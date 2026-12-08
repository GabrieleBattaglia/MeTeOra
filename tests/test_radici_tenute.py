# MeTeOra, le prove delle radici che la pulizia all'avvio tiene perche' mancano troppe voci.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 08/12/2026: nasce con la 3.31.13, rilievo R13 della revisione 1.

"""Se di una radice, una lettera o una cartella di rete, manca piu' della
meta' delle voci controllate, e almeno trenta, la pulizia la tiene: le voci
restano tutte, e la riga lo dice. Togli le voci mancanti, nel menu della
radice, chiede alla pulizia del prossimo avvio di toglierle lo stesso."""

import pytest
from test_finestra import _esito_della_pulizia, _fine_della_pulizia, _PuliziaFinta, _ultima, modulo

import statistiche

RETE = "\\\\Server\\Musica"
UNITA_E = {"tipo": "unita", "percorso": "E:\\", "etichetta": "E:\\Dati", "caricato": False}
CARTELLA_DI_RETE = {"tipo": "cartella", "percorso": RETE, "nome": "Musica", "a_mano": True, "caricato": False}


@pytest.fixture
def lavori(monkeypatch):
    """La pulizia finta di test_finestra: annota i lavori, e la fine la chiama la prova."""
    fatte = []
    monkeypatch.setattr(_PuliziaFinta, "fatte", fatte)
    monkeypatch.setattr(modulo.pulizia, "Pulizia", _PuliziaFinta)
    monkeypatch.setattr(modulo.suoni, "attesa", lambda: 0.0)
    return fatte


def _voci(f, dati):
    return [etichetta for etichetta, _azione in f._voci_del_menu(dati)]


def _azione(f, dati, nome):
    return dict(f._voci_del_menu(dati))[nome]


def _con_tenute(esito, tenute=None, liberate=()):
    esito["tenute"], esito["liberate"] = tenute or {}, list(liberate)
    return esito


def _pulizia(finestra, lavori, esito):
    finestra.archivio.preferiti.brani.append(modulo.Brano("E:\\Musica\\a.mp3"))
    finestra._comincia_la_pulizia()
    lavoro = lavori[-1]
    _fine_della_pulizia(lavoro, esito)
    return lavoro


def test_la_frase_della_pulizia_dice_le_radici_tenute():
    frase = modulo.Finestra._frase_della_pulizia(0, 0, 0, 0, 0, 0, 0, 0, {}, tenute={"E:": (40, 50), RETE: (120, 120)})
    assert frase == ("Pulizia finita: c'è ancora tutto. "
        "Tenuta E:: mancano 40 delle sue 50 voci, troppe per toglierle da sola, e restano tutte. "
        "Per toglierle davvero, Togli le voci mancanti nel menu di E: nella plancia. "
        f"Tenuta {RETE}: mancano 120 delle sue 120 voci, troppe per toglierle da sola, e restano tutte. "
        f"Per toglierle davvero, Togli le voci mancanti nel menu di {RETE} nella plancia.")


def test_la_pulizia_tiene_e_il_menu_offre_togli_le_voci_mancanti(finestra, lavori, suoni_annotati, monkeypatch):
    assert "Togli le voci mancanti" not in _voci(finestra, UNITA_E)
    _pulizia(finestra, lavori, _con_tenute(_esito_della_pulizia(), {"E:": (40, 50), RETE: (35, 60)}))
    assert _ultima(finestra).startswith("Pulizia finita: c'è ancora tutto. Tenuta E:: mancano 40 delle sue 50 voci")
    assert finestra._statistiche.dati["conti"]["pulizia_radici_tenute"] == 2
    # Le voci restano: niente e' stato tolto.
    assert [b.percorso for b in finestra.archivio.preferiti.brani] == ["E:\\Musica\\a.mp3"]
    # Solo sulle cime delle radici tenute, con le maiuscole che si vogliono.
    assert "Togli le voci mancanti" in _voci(finestra, UNITA_E)
    assert "Togli le voci mancanti" in _voci(finestra, {**CARTELLA_DI_RETE, "percorso": RETE.lower() + "\\"})
    assert "Togli le voci mancanti" not in _voci(finestra, {"tipo": "unita", "percorso": "F:\\", "etichetta": "F:\\", "caricato": False})
    assert "Togli le voci mancanti" not in _voci(finestra, {**CARTELLA_DI_RETE, "percorso": RETE + "\\Rock", "a_mano": False})
    # No, o Esc: le voci restano, e la voce resta nel menu.
    domande = []
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo, genitore=None: domande.append((domanda, titolo)) or False)
    _azione(finestra, UNITA_E, "Togli le voci mancanti")()
    assert domande == [("Di E: mancano 40 voci su 50. La prossima pulizia all'avvio le toglierà da playlist, Preferiti, marker, punti da riprendere "
        "e statistiche. Le tolgo?", "Togli le voci mancanti")]
    assert _ultima(finestra) == "Le voci di E: restano." and finestra.impostazioni["radici_da_pulire"] == []
    # Si': la prossima pulizia la toglie, e il menu non la offre piu'.
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo, genitore=None: True)
    _azione(finestra, UNITA_E, "Togli le voci mancanti")()
    assert _ultima(finestra) == "Al prossimo avvio la pulizia toglie le voci mancanti di E:, anche se sono tante."
    assert suoni_annotati[-1] == "impostazione_cambiata" and finestra.impostazioni["radici_da_pulire"] == ["E:"]
    assert finestra._statistiche.dati["conti"]["pulizia_radici_liberate"] == 1
    assert "Togli le voci mancanti" not in _voci(finestra, UNITA_E)
    # Salvata subito, nel file delle impostazioni.
    di_nuovo = modulo.Impostazioni(finestra.impostazioni.percorso)
    di_nuovo.carica()
    assert di_nuovo["radici_da_pulire"] == ["E:"]


def test_la_pulizia_dopo_riceve_le_radici_e_le_toglie_dalle_chieste(finestra, lavori):
    finestra.impostazioni["radici_da_pulire"] = ["E:", RETE]
    lavoro = _pulizia(finestra, lavori, _con_tenute(_esito_della_pulizia(["E:\\Musica\\a.mp3"]), liberate=["e:"]))
    assert lavoro.da_togliere == ["E:", RETE]
    # E: si e' controllata, e le sue voci sono tolte; la rete non ha risposto, e resta chiesta.
    assert finestra.archivio.preferiti.brani == [] and finestra.impostazioni["radici_da_pulire"] == [RETE]
    di_nuovo = modulo.Impostazioni(finestra.impostazioni.percorso)
    di_nuovo.carica()
    assert di_nuovo["radici_da_pulire"] == [RETE]


def test_le_righe_delle_statistiche(finestra):
    pagina = statistiche.Pagina(finestra._statistiche, "", None, None, {}, {}, {})
    assert not any(riga.startswith("Radici ") for riga in pagina.la_salute())
    finestra._statistiche.conta("pulizia_radici_tenute", 3)
    finestra._statistiche.conta("pulizia_radici_liberate")
    righe = statistiche.Pagina(finestra._statistiche, "", None, None, {}, {}, {}).la_salute()
    assert "Radici tenute dalla pulizia perché mancava più della metà delle voci: 3." in righe
    assert "Radici liberate a mano con Togli le voci mancanti: 1." in righe
