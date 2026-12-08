# MeTeOra, le prove dei lavori in disparte che non devono lasciare chi aspetta nel silenzio.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Fable 5.2, UltraCode).
# 08/12/2026: nasce con la 3.31.7, rilievo R7 della revisione 1.

"""I lavori dei MIDI, delle radio e degli indirizzi girano in un filo a
parte, e la finestra aspetta il loro esito per rimettere a posto il suo
stato. Fino alla 3.31.6 un'eccezione che il lavoro non prendeva faceva
morire il filo senza esito: MeTeOra restava su Sto gia' aprendo un
indirizzo, o su Sto preparando i MIDI, fino al riavvio."""

import http.client
import re
import threading

import pytest

import finestra as modulo
import indirizzi
import midi
import questa_rete
import radio


def _ultima(f):
    return re.sub(r" \d\d:\d\d$", "", f._righe[-1])


def _come_il_vero(lavoro, al_termine):
    """Un lanciatore come lavoro_in_disparte, ma nel filo della prova: l'errore del lavoro e' l'esito."""
    try:
        esito = lavoro()
    except Exception as e:  # noqa: BLE001 - come lavoro_in_disparte
        esito = e
    al_termine(esito)


@pytest.fixture
def subito(monkeypatch):
    """I lavori in disparte fatti subito, con gli errori come esito, e wx.CallAfter che chiama subito."""
    for nome in ("midi_in_disparte", "radio_in_disparte", "indirizzi_in_disparte"):
        monkeypatch.setattr(modulo, nome, _come_il_vero)
    monkeypatch.setattr(modulo.wx, "CallAfter", lambda funzione, *argomenti, **nominati: funzione(*argomenti, **nominati))


@pytest.mark.parametrize("nome", ["midi_in_disparte", "radio_in_disparte", "indirizzi_in_disparte", "registrazioni_in_disparte"])
def test_ogni_lanciatore_porta_l_errore_del_lavoro_a_chi_aspetta(nome, monkeypatch):
    scritte, problemi = [], []
    monkeypatch.setattr(modulo.registro, "scrivi", scritte.append)
    monkeypatch.setattr(modulo.registro, "problema", lambda tipo, valore, traccia: problemi.append((tipo, valore, traccia)))
    esiti, fatto = [], threading.Event()

    def rotto():
        raise RuntimeError("risposta di una forma nuova")

    getattr(modulo, nome)(rotto, lambda esito: esiti.append(esito) or fatto.set())
    assert fatto.wait(5) and isinstance(esiti[0], RuntimeError)
    # Nel registro, col nome del filo e con la pila.
    assert len(scritte) == 1 and "risposta di una forma nuova" in scritte[0] and "MeTeOra, " in scritte[0]
    assert problemi[0][0] is RuntimeError and problemi[0][2] is not None
    # Un lavoro che riesce passa il suo esito, e nel registro non va niente.
    fatto.clear()
    getattr(modulo, nome)(lambda: 7, lambda esito: esiti.append(esito) or fatto.set())
    assert fatto.wait(5) and esiti[-1] == 7 and len(scritte) == 1


def test_la_ricerca_nella_rete_porta_l_errore_a_chi_aspetta():
    esiti, fatto = [], threading.Event()

    def rotto():
        raise RuntimeError("la rete non si lascia cercare")

    questa_rete.in_disparte(rotto, lambda esito: esiti.append(esito) or fatto.set())
    assert fatto.wait(5) and isinstance(esiti[0], RuntimeError)


def test_l_indirizzo_che_si_rompe_non_lascia_sto_gia_aprendo(finestra, subito, monkeypatch, suoni_annotati):
    monkeypatch.setattr(finestra, "_ytdlp_pronto", lambda dopo: True)
    monkeypatch.setattr(finestra, "_controlla_ytdlp", lambda: None)

    def esplora(indirizzo, video=False):
        raise AttributeError("'NoneType' object has no attribute 'get'")

    monkeypatch.setattr(indirizzi, "esplora", esplora)
    finestra._apri_l_indirizzo("https://www.youtube.com/watch?v=abc")
    assert finestra._indirizzo_in_apertura is None and suoni_annotati[-1] == "errore"
    assert _ultima(finestra).startswith("L'indirizzo di ") and "non si apre: 'NoneType' object has no attribute 'get'" in _ultima(finestra)
    # Il secondo tentativo parte, invece di rispondere Sto gia' aprendo un indirizzo.
    finestra._apri_l_indirizzo("https://www.youtube.com/watch?v=abc")
    assert "Sto già aprendo" not in _ultima(finestra)


def test_i_midi_che_si_rompono_non_restano_in_preparazione(finestra, subito, monkeypatch, suoni_annotati):
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo, genitore=None: True)
    monkeypatch.setattr(midi, "fluidsynth_presente", lambda: False)

    # Lo scaricamento interrotto a meta': http.client non solleva un OSError.
    def scarica():
        raise http.client.IncompleteRead(b"meta'")

    monkeypatch.setattr(midi, "scarica_fluidsynth", scarica)
    finestra._prepara_i_midi()
    assert finestra._midi_in_preparazione is False
    assert _ultima(finestra).startswith("FluidSynth non si scarica: ") and suoni_annotati[-1] == "errore"
    # Un guasto che il lavoro non prende: lo stato torna a posto, e la console lo dice come problema interno.
    monkeypatch.setattr(midi, "scarica_fluidsynth", lambda: None)

    def cerca(avvisa=None, fermo=None):
        raise RuntimeError("ricerca rotta")

    monkeypatch.setattr(midi, "cerca_banchi", cerca)
    finestra._prepara_i_midi()
    assert finestra._midi_in_preparazione is False
    assert _ultima(finestra).startswith("Problema interno: RuntimeError, ricerca rotta")
    finestra._prepara_i_midi()
    assert "Sto preparando i MIDI" not in _ultima(finestra)


def test_la_ricerca_dei_banchi_si_ferma_alla_chiusura(finestra, subito, monkeypatch):
    # Rilievo R62: la ricerca riceve fermo, che diventa vero alla chiusura, e
    # i suoi avvisi non arrivano a una finestra chiusa.
    monkeypatch.setattr(finestra, "_conferma", lambda domanda, titolo, genitore=None: True)
    monkeypatch.setattr(midi, "fluidsynth_presente", lambda: True)
    fermi, scritte = [], []

    def cerca(radici=None, avvisa=None, fermo=None):
        fermi.append(fermo)
        finestra._chiusa = True
        avvisa(5000)
        return []

    monkeypatch.setattr(midi, "cerca_banchi", cerca)
    monkeypatch.setattr(finestra, "scrivi", lambda testo, *_a, **_k: scritte.append(testo))
    monkeypatch.setattr(finestra, "_banchi_cercati", lambda *_a, **_k: None)
    try:
        finestra._prepara_i_midi()
        assert fermi[0] is not None and fermi[0]()
        assert not any("5000" in s for s in scritte), scritte
    finally:
        finestra._chiusa = False


def test_gli_arrivi_che_spacchettano_reggono_un_guasto(finestra):
    guasto = RuntimeError("di forma nuova")
    finestra._componente_in_arrivo = object()
    finestra._ytdlp_controllato(guasto)
    assert _ultima(finestra).startswith("Problema interno: RuntimeError, di forma nuova")
    finestra._componente_aggiornato(types_componente(), guasto, None)
    assert finestra._componente_in_arrivo is None
    finestra._componente_in_arrivo, finestra._midi_in_preparazione = object(), True
    finestra._componente_installato(types_componente(midi=True), guasto, None, None)
    assert finestra._componente_in_arrivo is None and finestra._midi_in_preparazione is False
    finestra._midi_in_preparazione = True
    finestra._banchi_cercati(guasto, None)
    assert finestra._midi_in_preparazione is False


def types_componente(midi=False):
    import types

    return types.SimpleNamespace(nome="prova", midi=midi, banco=False, versione=lambda: "1")


def test_la_ricerca_nella_rete_rotta_non_lascia_la_voce_d_attesa(finestra, monkeypatch):
    ricerche = []
    monkeypatch.setattr(questa_rete, "in_disparte", lambda lavoro, al_termine: ricerche.append((lavoro, al_termine)))
    monkeypatch.setattr(questa_rete, "unita_di_rete", list, raising=False)
    problemi = []
    monkeypatch.setattr(modulo.registro, "problema", lambda tipo, valore, traccia: problemi.append(tipo))
    finestra.albero.Expand(finestra.nodo_rete)
    computer = next(v for v in finestra._figli(finestra.nodo_rete) if (finestra._dati(v) or {}).get("tipo") == "computer_della_rete")
    finestra.albero.Expand(computer)
    assert [finestra.albero.GetItemText(v) for v in finestra._figli(computer)] == ["Cerco i computer della rete..."]
    finestra._trovati_nella_rete(finestra._dati(computer), RuntimeError("rete rotta"))
    assert list(finestra._figli(computer)) == [] and problemi == [RuntimeError]
    assert any(riga.startswith("Problema interno: RuntimeError, rete rotta") for riga in finestra._righe)


def test_radio_browser_con_risposte_di_forma_sbagliata(monkeypatch):
    monkeypatch.setattr(radio, "nome_del_paese", {"IT": "Italia"}.get)
    monkeypatch.setattr(radio, "paese_di_casa", lambda: "IT")
    risposte = {"/json/countries": [1, "rotta", None, {"name": "Italy", "iso_3166_1": "IT", "stationcount": 1803}]}
    monkeypatch.setattr(radio, "_chiedi", lambda percorso, **parametri: risposte[percorso])
    assert radio.paesi() == [("IT", "Italia", 1803)]
    for rotta in ({"errore": "x"}, None, 5):
        risposte["/json/countries"] = risposte["/json/stations/search"] = rotta
        assert radio.paesi() == []
        pagina = radio.stazioni()
        assert list(pagina) == [] and pagina.piena is False


@pytest.mark.parametrize("guasto", [http.client.IncompleteRead(b""), http.client.RemoteDisconnected("chiuso"), None, 5])
def test_i_server_delle_radio_di_riserva_se_l_elenco_non_arriva(guasto, monkeypatch):
    monkeypatch.setattr(radio, "_server", [])

    def leggi(url):
        if isinstance(guasto, Exception):
            raise guasto
        return guasto

    monkeypatch.setattr(radio, "_leggi", leggi)
    assert radio.server() == list(radio.SERVER_DI_RISERVA)
