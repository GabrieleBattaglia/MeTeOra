"""La lettura di un albero di cartelle fuori dal filo della finestra (3.31.6, rilievo R6)."""

import os

import alberi
import questo_pc
from alberi import Albero

RETE = "\\\\nas\\musica"


def _albero_sul_disco(radice):
    (radice / "b.mp3").write_bytes(b"")
    (radice / "A.flac").write_bytes(b"")
    (radice / "nota.txt").write_bytes(b"")
    (radice / "Zeta").mkdir()
    (radice / "Zeta" / "z.mp3").write_bytes(b"")
    (radice / "Alfa").mkdir()
    (radice / "Alfa" / "c.sid").write_bytes(b"")
    (radice / "Alfa" / "Dentro").mkdir()
    (radice / "Alfa" / "Dentro" / "d.ogg").write_bytes(b"")
    (radice / "Vuota").mkdir()


def test_l_albero_si_legge_in_ordine_con_i_file_prima_delle_sottocartelle(tmp_path):
    _albero_sul_disco(tmp_path)
    albero = Albero(str(tmp_path)).leggi()
    assert albero.letta and not albero.muta and not albero.interrotta and albero.mute == []
    # Come la passata ricorsiva di questo_pc fino alla 3.31.5: ogni cartella
    # con i suoi file, che vengono prima di quelli delle sue sottocartelle.
    radice = str(tmp_path)
    alfa = os.path.join(radice, "Alfa")
    assert albero.contenuti == [(radice, [os.path.join(radice, "A.flac"), os.path.join(radice, "b.mp3")]), (alfa, [os.path.join(alfa, "c.sid")]),
        (os.path.join(alfa, "Dentro"), [os.path.join(alfa, "Dentro", "d.ogg")]), (os.path.join(radice, "Vuota"), []),
        (os.path.join(radice, "Zeta"), [os.path.join(radice, "Zeta", "z.mp3")])]
    assert albero.contenuti[0] == (radice, questo_pc.contenuto(radice)[1])
    assert [os.path.basename(f) for f in albero.files] == ["A.flac", "b.mp3", "c.sid", "d.ogg", "z.mp3"]
    assert (albero.cartelle, albero.brani) == (5, 5)
    assert albero.nome == tmp_path.name


def test_il_nome_di_un_unita_e_la_sua_radice():
    assert Albero("C:\\").nome == "C:\\"
    assert Albero("E:\\Musica\\Rock\\").nome == "Rock"


def test_una_cartella_che_non_c_e_non_si_legge(tmp_path):
    albero = Albero(str(tmp_path / "manca")).leggi()
    assert not albero.letta and not albero.muta and albero.contenuti == []


def test_una_cartella_vuota_si_legge_ed_e_vuota(tmp_path):
    albero = Albero(str(tmp_path)).leggi()
    assert albero.letta and albero.contenuti == [(str(tmp_path), [])] and albero.files == []


def test_la_lettura_si_ferma_fra_una_cartella_e_l_altra(tmp_path):
    _albero_sul_disco(tmp_path)
    albero = Albero(str(tmp_path))
    # Due domande per cartella, prima e dopo la lettura: fermo dalla quinta,
    # la radice e Alfa si leggono, poi basta.
    domande = []

    def fermo():
        domande.append(1)
        return len(domande) > 4

    albero.leggi(fermo)
    assert albero.interrotta
    assert [os.path.basename(c) for c, _files in albero.contenuti] == [tmp_path.name, "Alfa"]


def _rete_finta(monkeypatch, cartelle, mute=(), guaste=(), raggiungibile=True):
    """Una rete di sole cartelle: cartelle e' {percorso: (sottocartelle, file)}."""
    from ricerca import NonRisponde

    lette = []

    def leggi(cartella, fermo=None, attesa=None):
        lette.append(cartella)
        if cartella in mute:
            raise NonRisponde(cartella)
        if cartella in guaste:
            raise OSError("guasta")
        return cartelle[cartella]

    monkeypatch.setattr(alberi, "in_rete", lambda percorso: percorso.startswith(RETE))
    monkeypatch.setattr(alberi, "leggi_in_rete", leggi)
    monkeypatch.setattr(alberi.questa_rete, "raggiungibile", lambda percorso, attesa=None: raggiungibile)
    return lette


def _quattro_cartelle():
    return {RETE: ([RETE + "\\a", RETE + "\\b", RETE + "\\c", RETE + "\\d"], [RETE + "\\r.mp3"]),
        RETE + "\\a": ([], [RETE + "\\a\\1.mp3"]), RETE + "\\b": ([], [RETE + "\\b\\2.mp3"]),
        RETE + "\\c": ([], [RETE + "\\c\\3.mp3"]), RETE + "\\d": ([], [RETE + "\\d\\4.mp3"])}


def test_in_rete_si_legge_con_la_lettura_protetta(monkeypatch):
    lette = _rete_finta(monkeypatch, _quattro_cartelle())
    albero = Albero(RETE).leggi()
    assert lette == [RETE, RETE + "\\a", RETE + "\\b", RETE + "\\c", RETE + "\\d"]
    assert albero.letta and albero.mute == [] and len(albero.files) == 5


def test_in_rete_una_cartella_che_tace_si_salta(monkeypatch):
    _rete_finta(monkeypatch, _quattro_cartelle(), mute={RETE + "\\b"})
    albero = Albero(RETE).leggi()
    assert albero.letta and not albero.muta
    assert albero.mute == [RETE + "\\b"]
    assert [os.path.basename(f) for f in albero.files] == ["r.mp3", "1.mp3", "3.mp3", "4.mp3"]


def test_in_rete_alla_terza_cartella_che_tace_si_abbandona(monkeypatch):
    lette = _rete_finta(monkeypatch, _quattro_cartelle(), mute={RETE + "\\a", RETE + "\\b", RETE + "\\c"})
    albero = Albero(RETE).leggi()
    assert albero.muta and not albero.letta and albero.contenuti == [] and albero.mute == []
    assert RETE + "\\d" not in lette


def test_in_rete_la_radice_che_tace_si_abbandona_subito(monkeypatch):
    lette = _rete_finta(monkeypatch, _quattro_cartelle(), mute={RETE})
    albero = Albero(RETE).leggi()
    assert albero.muta and lette == [RETE]


def test_in_rete_la_radice_spenta_non_si_legge_nemmeno(monkeypatch):
    lette = _rete_finta(monkeypatch, _quattro_cartelle(), raggiungibile=False)
    albero = Albero(RETE).leggi()
    assert albero.muta and not albero.letta and lette == []


def test_in_rete_la_radice_con_un_errore_vale_come_muta(monkeypatch):
    _rete_finta(monkeypatch, _quattro_cartelle(), guaste={RETE})
    assert Albero(RETE).leggi().muta


def test_in_rete_una_cartella_con_un_errore_si_salta_senza_contarla(monkeypatch):
    _rete_finta(monkeypatch, _quattro_cartelle(), guaste={RETE + "\\a"})
    albero = Albero(RETE).leggi()
    assert albero.letta and albero.mute == [] and len(albero.files) == 4


def test_in_rete_la_lettura_fermata_non_lascia_un_contenuto_finto(monkeypatch):
    stato = {"fermo": False}

    def leggi(cartella, fermo=None, attesa=None):
        # Come leggi_in_rete: fermata mentre aspetta, torna vuota.
        stato["fermo"] = True
        return [], []

    monkeypatch.setattr(alberi, "in_rete", lambda percorso: True)
    monkeypatch.setattr(alberi, "leggi_in_rete", leggi)
    monkeypatch.setattr(alberi.questa_rete, "raggiungibile", lambda percorso, attesa=None: True)
    albero = Albero(RETE).leggi(lambda: stato["fermo"])
    assert albero.interrotta and albero.contenuti == [] and not albero.letta


def test_la_lettura_di_piu_alberi_li_legge_di_fila_e_ne_somma_i_conti(tmp_path):
    from alberi import Lettura

    for nome in ("Prima", "Seconda"):
        (tmp_path / nome / "Dentro").mkdir(parents=True)
        (tmp_path / nome / "uno.mp3").write_bytes(b"")
        (tmp_path / nome / "Dentro" / "due.mp3").write_bytes(b"")
    lettura = Lettura([str(tmp_path / "Prima"), str(tmp_path / "Seconda")], per_suonare=True)
    assert lettura.attuale is lettura.alberi[0] and lettura.per_suonare and not lettura.in_silenzio
    assert lettura.leggi() == lettura.alberi
    assert lettura.attuale is lettura.alberi[1]
    assert (lettura.cartelle, lettura.brani) == (4, 4)
    assert all(albero.letta for albero in lettura.alberi)


def test_la_lettura_fermata_lascia_interrotti_gli_alberi_non_cominciati(tmp_path):
    from alberi import Lettura

    (tmp_path / "Prima").mkdir()
    (tmp_path / "Seconda").mkdir()
    lettura = Lettura([str(tmp_path / "Prima"), str(tmp_path / "Seconda")])
    lettura.leggi(lambda: True)
    assert all(albero.interrotta and not albero.letta and albero.contenuti == [] for albero in lettura.alberi)
