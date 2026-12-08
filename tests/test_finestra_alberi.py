# MeTeOra, le prove della lettura in disparte degli alberi delle cartelle, sul desktop nascosto.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Fable 5.2, UltraCode).
# 08/12/2026: nasce con la 3.31.6, rilievo R6 della revisione 1.

"""X su una cartella, Crea playlist da qui, Aggiungi alla playlist, le
selezioni con una cartella, cio' che arriva da Windows e la ripresa
all'avvio non leggono piu' l'albero nel filo della finestra (3.31.6).

Nelle altre prove la lettura si fa subito, per la fixture della finestra.
Qui il lavoro in disparte aspetta, in una lista, e la prova lo fa finire
quando vuole: cosi' si vede che cosa succede mentre la lettura e' in corso."""

import os
import re
import time
import wave

import pytest
import wx

import alberi
import finestra as modulo
from playlist import Brano, Playlist

RETE = "\\\\nas\\musica"


def _ultima(f):
    return re.sub(r" \d\d:\d\d$", "", f._righe[-1])


def _righe(f):
    return [re.sub(r" \d\d:\d\d$", "", riga) for riga in f._righe]


class _Orologio:
    def __init__(self, millesimi, funzione):
        self.millesimi = millesimi
        self.funzione = funzione
        self.fermato = False

    def Stop(self):
        self.fermato = True


@pytest.fixture
def in_attesa(finestra, monkeypatch):
    """La finestra con le letture degli alberi che aspettano la prova, i
    timer in una lista e un motore che annota. Torna un oggetto con attese,
    le coppie (lavoro, al_termine); orologi; suonati; e finisci(indice), che
    fa il lavoro e ne consegna l'esito."""

    class Banco:
        def __init__(self):
            self.attese, self.orologi, self.suonati = [], [], []

        def finisci(self, indice=-1):
            lavoro, al_termine = self.attese[indice]
            al_termine(lavoro())

    banco = Banco()
    finestra._alberi_in_disparte = lambda lavoro, al_termine: banco.attese.append((lavoro, al_termine))

    def piu_tardi(millesimi, funzione, *argomenti):
        orologio = _Orologio(millesimi, lambda: funzione(*argomenti))
        banco.orologi.append(orologio)
        return orologio

    def suona(percorso, sottobrano=None, inizio=None, sfuma_lo_stesso=False, **_altro):
        banco.suonati.append(percorso)
        finestra.motore._in_corso = percorso

    monkeypatch.setattr(modulo.wx, "CallLater", piu_tardi)
    monkeypatch.setattr(finestra.motore, "suona", suona)
    # Lo schedario e la sentinella non guardano i file finti.
    monkeypatch.setattr(finestra.schedario, "chiedi", lambda _percorsi: None)
    monkeypatch.setattr(finestra._sentinella, "guarda", lambda *_percorsi: None)
    return banco


def _musica(radice, nome="Musica"):
    """Una cartella con un brano e una sottocartella con un altro."""
    base = radice / nome
    (base / "Dentro").mkdir(parents=True)
    (base / "uno.mp3").write_bytes(b"")
    (base / "Dentro" / "due.mp3").write_bytes(b"")
    return str(base)


def _degli_alberi(banco):
    """Gli orologi della lettura: la riga d'attesa e l'avanzamento."""
    return [o for o in banco.orologi if o.millesimi in (modulo.ATTESA_DEGLI_ALBERI, modulo.AVANZAMENTO_DEGLI_ALBERI)]


def test_x_su_una_cartella_legge_in_disparte_e_dice_a_che_punto_e(finestra, in_attesa, tmp_path):
    base = _musica(tmp_path)
    finestra._riproduci_cartella(base)
    # Il comando e' tornato, e non suona ancora niente: la finestra e' viva.
    assert in_attesa.suonati == [] and finestra._alberi_attesi is not None and len(in_attesa.attese) == 1
    prima = len(finestra._righe)
    (orologio,) = _degli_alberi(in_attesa)
    assert orologio.millesimi == 800
    orologio.funzione()
    assert _ultima(finestra) == "Leggo Musica con le sue sottocartelle: ci vuole qualche secondo. V interrompe."
    assert len(finestra._righe) == prima + 1
    # Ogni dieci secondi, sulla stessa riga, i conti fin qui.
    lavoro, al_termine = in_attesa.attese[0]
    esito = lavoro()
    avanzamento = _degli_alberi(in_attesa)[-1]
    assert avanzamento.millesimi == 10000
    avanzamento.funzione()
    assert _ultima(finestra) == "Leggo Musica: 2 cartelle, 2 brani fin qui. V interrompe."
    _degli_alberi(in_attesa)[-1].funzione()
    assert len(finestra._righe) == prima + 1
    # La lettura finita: il primo brano parte, e l'orologio si ferma.
    ultimo = _degli_alberi(in_attesa)[-1]
    al_termine(esito)
    assert in_attesa.suonati == [os.path.join(base, "uno.mp3")]
    assert finestra._alberi_attesi is None and ultimo.fermato
    assert finestra.coda.playlist.ricorsiva and len(finestra.coda.playlist.brani) == 2
    assert _ultima(finestra).endswith(", 1 di 2, cartella Musica.")
    # L'orologio rimasto indietro non scrive piu'.
    righe = len(finestra._righe)
    ultimo.funzione()
    assert len(finestra._righe) == righe


def test_una_cartella_piccola_non_dice_niente(finestra, in_attesa, tmp_path):
    base = _musica(tmp_path)
    prima = len(finestra._righe)
    finestra._riproduci_cartella(base)
    in_attesa.finisci()
    assert _degli_alberi(in_attesa)[0].fermato
    assert not any(riga.startswith("Leggo ") for riga in _righe(finestra)[prima:])


def test_v_interrompe_la_lettura_e_lascia_suonare(finestra, in_attesa, tmp_path, suoni_annotati, monkeypatch):
    base = _musica(tmp_path)
    fermate = []
    monkeypatch.setattr(finestra, "_ferma", lambda sfumando: fermate.append(sfumando))
    solo = Playlist("sola", [Brano(os.path.join(base, "uno.mp3"))], cartella="")
    finestra._suona(solo, solo.brani[0])
    finestra._riproduci_cartella(base)
    finestra._comando_stop()
    assert _ultima(finestra) == "Lettura di Musica interrotta." and suoni_annotati[-1] == "stop"
    # V ha fermato la lettura, non cio' che suona.
    assert fermate == [] and finestra._alberi_attesi is None
    assert _degli_alberi(in_attesa)[0].fermato
    # Il filo se ne accorge alla prima cartella, e il suo esito non conta.
    lavoro, al_termine = in_attesa.attese[0]
    (albero,) = lavoro()
    assert albero.interrotta and albero.contenuti == []
    al_termine([albero])
    assert in_attesa.suonati == [solo.brani[0].percorso]
    # Il V dopo ferma cio' che suona, come sempre.
    finestra._comando_stop()
    assert fermate == [True]


def test_una_lettura_nuova_prende_il_posto_della_prima(finestra, in_attesa, tmp_path):
    prima, seconda = _musica(tmp_path, "Prima"), _musica(tmp_path, "Seconda")
    finestra._riproduci_cartella(prima)
    finestra._riproduci_cartella(seconda)
    assert len(in_attesa.attese) == 2
    # La prima non e' piu' attesa: il suo lavoro si ferma subito, e l'esito non suona.
    in_attesa.finisci(0)
    assert in_attesa.suonati == []
    in_attesa.finisci(1)
    assert in_attesa.suonati == [os.path.join(seconda, "uno.mp3")]


def test_il_brano_scelto_intanto_non_si_fa_rubare_il_posto(finestra, in_attesa, tmp_path):
    base = _musica(tmp_path)
    altro = Playlist("altro", [Brano(os.path.join(base, "Dentro", "due.mp3")), Brano(os.path.join(base, "uno.mp3"))], cartella="")
    finestra._riproduci_cartella(base)
    finestra._suona(altro, altro.brani[0])
    assert finestra._alberi_attesi is None
    in_attesa.finisci()
    assert in_attesa.suonati == [altro.brani[0].percorso]
    # Il brano che arriva da solo, invece, lascia leggere: la cartella suona quando e' pronta.
    finestra._riproduci_cartella(base)
    finestra._suona(altro, altro.brani[1], "brano_seguente_da_solo")
    assert finestra._alberi_attesi is not None
    in_attesa.finisci()
    assert in_attesa.suonati[-1] == os.path.join(base, "uno.mp3") and finestra.coda.playlist.ricorsiva


def test_crea_playlist_da_qui_in_disparte(finestra, in_attesa, tmp_path):
    base = _musica(tmp_path)
    finestra._crea_da_qui(base, "Musica")
    assert finestra.archivio.playlist == []
    # Non serve a suonare: un brano scelto intanto non la ferma.
    solo = Playlist("sola", [Brano(os.path.join(base, "uno.mp3"))], cartella="")
    finestra._suona(solo, solo.brani[0])
    assert finestra._alberi_attesi is not None
    in_attesa.finisci()
    (pl,) = finestra.archivio.playlist
    assert [b.percorso for b in pl.brani] == [os.path.join(base, "uno.mp3"), os.path.join(base, "Dentro", "due.mp3")]
    assert _ultima(finestra) == "Creata la playlist Musica con 2 brani."


def test_aggiungi_alla_playlist_di_una_cartella_in_disparte(finestra, in_attesa, tmp_path):
    base = _musica(tmp_path)
    finestra._aggiungi(None, [os.path.join(base, "uno.mp3")], nome="Rock")
    rock = finestra.archivio.playlist[0]
    voci = dict(finestra._voci_del_menu({"tipo": "cartella", "percorso": base, "nome": "Musica"}))
    sottomenu = dict(voci["Aggiungi alla playlist"])
    sottomenu["Rock"]()
    assert len(rock.brani) == 1 and len(in_attesa.attese) == 1
    in_attesa.finisci()
    assert len(rock.brani) == 3
    assert _ultima(finestra) == "Aggiunti alla playlist Rock: 2 brani, ora 3 brani."
    # Una playlist eliminata mentre si leggeva non torna in vita.
    sottomenu["Rock"]()
    finestra.archivio.playlist.remove(rock)
    in_attesa.finisci()
    assert len(rock.brani) == 3 and finestra.archivio.playlist == []


def test_la_selezione_con_le_cartelle_legge_i_loro_alberi_insieme(finestra, in_attesa, tmp_path):
    prima, seconda = _musica(tmp_path, "Prima"), _musica(tmp_path, "Seconda")
    # Questo PC si carica prima: aprendosi dopo, cancellerebbe le cartelle finte.
    finestra.albero.Expand(finestra.nodo_pc)
    voci = [finestra.albero.AppendItem(finestra.nodo_pc, nome, data={"tipo": "cartella", "percorso": percorso, "caricato": False})
        for nome, percorso in (("Prima", prima), ("Seconda", seconda))]
    finestra._seleziona(voci[0])
    finestra._aggiungi_alla_selezione(voci[1])
    finestra._selezione_ai_preferiti()
    assert len(in_attesa.attese) == 1 and finestra.archivio.preferiti.brani == []
    # La selezione, intanto, cambia: contano le voci di quando si e' chiesto.
    finestra._seleziona(finestra.nodo_pc)
    in_attesa.finisci()
    assert [b.percorso for b in finestra.archivio.preferiti.brani] == [os.path.join(prima, "uno.mp3"), os.path.join(prima, "Dentro", "due.mp3"),
        os.path.join(seconda, "uno.mp3"), os.path.join(seconda, "Dentro", "due.mp3")]
    assert _ultima(finestra) == "Aggiunti ai Preferiti 4 brani."


def test_la_selezione_senza_cartelle_non_legge_niente(finestra, in_attesa, tmp_path):
    base = _musica(tmp_path)
    finestra._aggiungi(None, [os.path.join(base, "uno.mp3"), os.path.join(base, "Dentro", "due.mp3")], nome="Rock")
    finestra.albero.Expand(finestra.nodo_playlist)
    nodo = finestra._nodo_della_playlist(finestra.archivio.playlist[0])
    finestra.albero.Expand(nodo)
    primo, secondo = finestra._figli(nodo)
    finestra._seleziona(primo)
    finestra._aggiungi_alla_selezione(secondo)
    # Una lettura attesa per altro resta dov'e'.
    finestra._crea_da_qui(base, "Altra")
    finestra._suona_selezione()
    assert len(in_attesa.attese) == 1 and finestra._alberi_attesi is not None
    assert in_attesa.suonati == [os.path.join(base, "uno.mp3")] and finestra.coda.playlist.selezione


def _rete_finta(monkeypatch, mute=()):
    from ricerca import NonRisponde

    cartelle = {RETE: ([RETE + "\\a", RETE + "\\b"], [RETE + "\\r.mp3"]), RETE + "\\a": ([], [RETE + "\\a\\1.mp3"]), RETE + "\\b": ([], [RETE + "\\b\\2.mp3"])}

    def leggi(cartella, fermo=None, attesa=None):
        if cartella in mute:
            raise NonRisponde(cartella)
        return cartelle[cartella]

    monkeypatch.setattr(alberi, "in_rete", lambda percorso: percorso.startswith(RETE))
    monkeypatch.setattr(alberi, "leggi_in_rete", leggi)
    monkeypatch.setattr(alberi.questa_rete, "raggiungibile", lambda percorso, attesa=None: True)


def test_in_rete_la_cartella_che_tace_si_dice_e_si_va_avanti(finestra, in_attesa, monkeypatch):
    _rete_finta(monkeypatch, mute={RETE + "\\a"})
    finestra._crea_da_qui(RETE, "musica")
    in_attesa.finisci()
    assert _righe(finestra)[-2:] == ["In rete una cartella non ha risposto, e la lettura è andata avanti senza.", "Creata la playlist musica con 2 brani."]
    assert [b.percorso for b in finestra.archivio.playlist[0].brani] == [RETE + "\\r.mp3", RETE + "\\b\\2.mp3"]


def test_in_rete_la_radice_che_tace_si_dice_una_volta_sola(finestra, in_attesa, monkeypatch, suoni_annotati):
    _rete_finta(monkeypatch, mute={RETE})
    prima = len(finestra._righe)
    finestra._riproduci_cartella(RETE)
    in_attesa.finisci()
    assert _righe(finestra)[prima:] == [f"{RETE} non risponde: la rete o il disco sono spenti, o lontani."]
    assert suoni_annotati[-1] == "errore" and in_attesa.suonati == []
    # Lo stesso per Crea playlist da qui: non aggiunge che non c'e' niente da suonare.
    finestra._crea_da_qui(RETE, "musica")
    in_attesa.finisci()
    assert _righe(finestra)[prima:] == [f"{RETE} non risponde: la rete o il disco sono spenti, o lontani."] * 2
    assert finestra.archivio.playlist == []


def test_la_cartella_che_non_si_legge_si_dice_come_prima(finestra, in_attesa, tmp_path, suoni_annotati):
    manca = str(tmp_path / "manca")
    finestra._riproduci_cartella(manca)
    in_attesa.finisci()
    assert _ultima(finestra) == f"Non riesco a leggere {manca}." and suoni_annotati[-1] == "errore"


def test_il_guasto_della_lettura_non_lascia_nel_silenzio(finestra, in_attesa, tmp_path, suoni_annotati):
    base = _musica(tmp_path)
    finestra._riproduci_cartella(base)
    _lavoro, al_termine = in_attesa.attese[0]
    al_termine(RuntimeError("guasto"))
    assert _ultima(finestra) == f"Non riesco a leggere {base}." and finestra._alberi_attesi is None


def test_da_windows_le_cartelle_si_leggono_in_disparte_e_il_resto_le_aspetta(finestra, in_attesa, tmp_path):
    base = _musica(tmp_path)
    sciolto, tardivo = tmp_path / "sciolto.mp3", tmp_path / "tardivo.mp3"
    sciolto.write_bytes(b"")
    tardivo.write_bytes(b"")
    finestra._da_aprire = [base, str(sciolto)]
    finestra._apri_i_percorsi()
    assert in_attesa.suonati == [] and finestra.file_aperti is None and len(in_attesa.attese) == 1
    # Il resto della selezione arriva mentre la cartella si legge: si apre tutto insieme.
    finestra._da_aprire = [str(tardivo)]
    finestra._apri_i_percorsi()
    assert len(in_attesa.attese) == 2
    in_attesa.finisci(0)
    assert finestra.file_aperti is None
    in_attesa.finisci(1)
    assert sorted(b.percorso for b in finestra.file_aperti.brani) == sorted([os.path.join(base, "uno.mp3"), os.path.join(base, "Dentro", "due.mp3"),
        str(sciolto), str(tardivo)])
    assert len(in_attesa.suonati) == 1


def _wav(percorso, secondi=5):
    with wave.open(str(percorso), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(8000)
        f.writeframes(b"\0\0" * 8000 * secondi)


def _aspetta(condizione, secondi=5):
    fine = time.time() + secondi
    while time.time() < fine:
        wx.Yield()
        if condizione():
            return True
        time.sleep(0.05)
    return False


def test_la_ripresa_all_avvio_non_aspetta_l_albero(app, tmp_path):
    from finestra import Finestra

    base = tmp_path / "Musica"
    (base / "Dentro").mkdir(parents=True)
    _wav(base / "uno.wav")
    _wav(base / "Dentro" / "due.wav")
    _wav(base / "Dentro" / "tre.wav")
    due = str(base / "Dentro" / "due.wav")
    dati = tmp_path / "dati"
    dati.mkdir()
    prima = Finestra(ao="null", cartella_dati=str(dati))
    try:
        prima._alberi_in_disparte = lambda lavoro, al_termine: al_termine(lavoro())
        prima._riproduci_cartella(str(base))
        pl = prima.coda.playlist
        assert [os.path.basename(b.percorso) for b in pl.brani] == ["uno.wav", "due.wav", "tre.wav"]
        prima._suona(pl, pl.brani[1])
        assert _aspetta(lambda: (prima.motore.posizione or 0) > 0.5)
        prima.Close(force=True)
    finally:
        prima.Destroy()
    stato = prima.impostazioni["ripresa"]
    assert stato["tipo"] == "ricorsiva" and stato["cartella"] == str(base) and stato["percorso"] == due
    dopo = Finestra(ao="null", cartella_dati=str(dati))
    try:
        attese = []
        dopo._alberi_in_disparte = lambda lavoro, al_termine: attese.append((lavoro, al_termine))
        dopo.riprendi()
        # Ripreso subito, con la lista della cartella del file; l'albero e' atteso, in silenzio.
        corrente = dopo.coda.corrente
        assert corrente.percorso == due and dopo.motore.in_pausa
        assert dopo.coda.playlist.cartella == str(base / "Dentro") and not getattr(dopo.coda.playlist, "ricorsiva", False)
        assert len(attese) == 1 and dopo._alberi_attesi.in_silenzio
        assert not any("Leggo " in riga for riga in dopo._righe)
        # Chiudendo adesso, la lista resta quella con le sottocartelle.
        stato = dopo._stato_da_riprendere()
        assert stato["tipo"] == "ricorsiva" and stato["cartella"] == str(base)
        # L'albero arriva: la coda passa alla lista intera, con lo stesso brano.
        lavoro, al_termine = attese[0]
        al_termine(lavoro())
        assert dopo.coda.playlist.ricorsiva and dopo.coda.playlist.cartella == str(base)
        assert dopo.coda.corrente is corrente and dopo.coda.playlist.indice(corrente) == 1
        assert dopo._ricorsiva_attesa is None and dopo._alberi_attesi is None
        assert not any("Leggo " in riga for riga in dopo._righe)
    finally:
        dopo.Close(force=True)
        dopo.Destroy()


def test_la_ripresa_lascia_la_lista_a_chi_ha_scelto_altro(finestra, in_attesa, tmp_path):
    base = _musica(tmp_path)
    dentro = os.path.join(base, "Dentro")
    provvisoria = finestra._temporanea(dentro)
    finestra.coda.imposta(provvisoria, provvisoria.brani[0])
    finestra._aspetta_la_ricorsiva(provvisoria, base)
    # V non dice niente di una lettura che la console non ha annunciato.
    assert finestra._alberi_attesi.in_silenzio
    altra = Playlist("altra", [Brano(os.path.join(base, "uno.mp3"))], cartella="")
    finestra._suona(altra, altra.brani[0])
    in_attesa.finisci()
    assert finestra.coda.playlist is altra and finestra._ricorsiva_attesa is None


def test_la_lettura_vera_passa_da_un_filo_a_parte(finestra, in_attesa, tmp_path):
    import threading

    base = _musica(tmp_path)
    # Il lavoro in disparte vero, quello della classe, al posto di quello delle prove.
    del finestra._alberi_in_disparte
    fili = []
    vera = alberi.Lettura.leggi

    def leggi(lettura, fermo=None):
        fili.append(threading.current_thread().name)
        return vera(lettura, fermo)

    alberi.Lettura.leggi = leggi
    try:
        finestra._riproduci_cartella(base)
        assert _aspetta(lambda: in_attesa.suonati)
    finally:
        alberi.Lettura.leggi = vera
    assert fili == ["MeTeOra, lettura delle cartelle"]
    assert in_attesa.suonati == [os.path.join(base, "uno.mp3")] and finestra._alberi_attesi is None
