# MeTeOra, le prove della chiusura della finestra quando un suo passo si guasta.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Fable 5.2, UltraCode).
# 08/12/2026: nasce con la 3.31.11, rilievo R11 della revisione 1.

"""Fino alla 3.31.10 la sequenza della chiusura era senza protezione:
un'eccezione in una fermata qualunque fermava il gestore, evento.Skip non
arrivava, la finestra restava aperta ma sorda, e un secondo Esc chiudeva
senza salvare e senza chiudere il motore. Qui ogni passo si guasta a turno,
e la chiusura deve arrivare in fondo lo stesso, con tutti i salvataggi."""

import types

import pytest

import indirizzi
import lettore_di_rete
import registro
import suoni

SALVATAGGI = ["playlist", "impostazioni", "schedario", "statistiche"]
# Dove sta ogni passo che si fa guastare: l'oggetto, dalla finestra, e il nome.
PASSI = {
    "la_barra": (lambda f: f.barra, "ferma"),
    "il_braille": (lambda f: f._braille, "svuota"),
    "i_lettori_di_rete": (lambda f: lettore_di_rete.lettori, "chiudi"),
    "gli_indirizzi": (lambda f: indirizzi, "chiudi"),
    "il_contatore": (lambda f: f.contatore, "ferma"),
    "lo_schedario": (lambda f: f.schedario, "ferma"),
    "il_punto_da_riprendere": (lambda f: f, "_stato_da_riprendere"),
    "il_punto_dei_file_lunghi": (lambda f: f, "_ricorda_la_posizione"),
    "un_orologio": (lambda f: f._orologio_delle_posizioni, "Stop"),
    "lo_stato_per_le_statistiche": (lambda f: f, "_stato_per_le_statistiche"),
    "la_chiusura_delle_statistiche": (lambda f: f._statistiche, "chiusura"),
    "il_motore": (lambda f: f.motore, "chiudi"),
}


class Guasto(RuntimeError):
    pass


def _che_si_guasta(vero):
    """Fa il lavoro vero, perche' la prova non lasci fili o motori aperti, e poi si guasta."""
    def guasto(*argomenti, **chiavi):
        vero(*argomenti, **chiavi)
        raise Guasto("guasto di prova")
    return guasto


@pytest.fixture
def chiusura(finestra, monkeypatch, suoni_annotati):
    """La finestra con i salvataggi annotati in ordine, il registro e la
    finestra dei non salvati annotati, e l'evento della chiusura."""
    ordine, nel_registro, messaggi, saltati = [], [], [], []
    for oggetto, etichetta in ((finestra.archivio, "playlist"), (finestra.impostazioni, "impostazioni"), (finestra.schedario, "schedario"),
            (finestra._statistiche, "statistiche")):
        def annotato(vero=oggetto.salva, etichetta=etichetta):
            ordine.append(etichetta)
            vero()
        monkeypatch.setattr(oggetto, "salva", annotato)
    monkeypatch.setattr(registro, "problema", lambda tipo, valore, traccia: nel_registro.append(tipo))
    import finestra as modulo

    monkeypatch.setattr(modulo.wx, "MessageBox", lambda testo, titolo, stile, genitore: messaggi.append(testo))
    evento = types.SimpleNamespace(Skip=lambda: saltati.append(True))
    return types.SimpleNamespace(finestra=finestra, ordine=ordine, nel_registro=nel_registro, messaggi=messaggi, saltati=saltati, evento=evento,
        suoni=suoni_annotati)


def test_la_chiusura_senza_guasti(chiusura):
    f = chiusura.finestra
    f._alla_chiusura(chiusura.evento)
    assert f._chiusa and chiusura.saltati == [True] and chiusura.ordine == SALVATAGGI
    assert chiusura.nel_registro == [] and chiusura.messaggi == [] and chiusura.suoni[-1] == "uscita"
    assert "passi_della_chiusura_non_riusciti" not in f._statistiche.dati["conti"]
    # La seconda chiusura passa e basta.
    f._alla_chiusura(chiusura.evento)
    assert chiusura.saltati == [True, True] and chiusura.ordine == SALVATAGGI


@pytest.mark.parametrize("passo", sorted(PASSI))
def test_un_passo_guasto_non_ferma_la_chiusura(passo, chiusura, monkeypatch):
    f = chiusura.finestra
    dove, nome = PASSI[passo]
    oggetto = dove(f)
    monkeypatch.setattr(oggetto, nome, _che_si_guasta(getattr(oggetto, nome)))
    f._alla_chiusura(chiusura.evento)
    assert f._chiusa and chiusura.saltati == [True]
    assert chiusura.ordine == SALVATAGGI and chiusura.messaggi == []
    assert chiusura.nel_registro == [Guasto] and chiusura.suoni[-1] == "uscita"
    assert f._statistiche.dati["conti"]["passi_della_chiusura_non_riusciti"] == 1


def test_piu_passi_guasti_insieme(chiusura, monkeypatch):
    f = chiusura.finestra
    for passo in ("la_barra", "il_contatore", "il_punto_da_riprendere", "il_motore"):
        dove, nome = PASSI[passo]
        monkeypatch.setattr(dove(f), nome, _che_si_guasta(getattr(dove(f), nome)))
    f._alla_chiusura(chiusura.evento)
    assert f._chiusa and chiusura.saltati == [True] and chiusura.ordine == SALVATAGGI
    assert chiusura.nel_registro == [Guasto] * 4 and f._statistiche.dati["conti"]["passi_della_chiusura_non_riusciti"] == 4


def test_i_dati_si_salvano_prima_delle_finestre_da_distruggere(chiusura):
    # Una caduta di wx mentre distrugge la finestra del video, o la vista
    # del karaoke, trova le playlist e le impostazioni, con la ripresa, gia'
    # sul disco; lo schedario e le statistiche vengono dopo i loro fili.
    f = chiusura.finestra
    ordine = chiusura.ordine
    f._video = types.SimpleNamespace(barra=types.SimpleNamespace(ferma=lambda: ordine.append("barra del video")), Destroy=lambda: ordine.append("video"))
    f._vista_del_karaoke = types.SimpleNamespace(Destroy=lambda: ordine.append("karaoke"))
    f._alla_chiusura(chiusura.evento)
    assert ordine == ["playlist", "impostazioni", "barra del video", "video", "karaoke", "schedario", "statistiche"]
    assert f._video is None and f._vista_del_karaoke is None


def test_le_finestre_che_non_si_distruggono_non_fermano_la_chiusura(chiusura):
    f = chiusura.finestra
    ordine = chiusura.ordine

    def guasto():
        raise Guasto("guasto di prova")

    f._video = types.SimpleNamespace(barra=types.SimpleNamespace(ferma=guasto), Destroy=guasto)
    f._vista_del_karaoke = types.SimpleNamespace(Destroy=guasto)
    f._alla_chiusura(chiusura.evento)
    assert ordine == SALVATAGGI and chiusura.saltati == [True] and chiusura.nel_registro == [Guasto] * 3
    assert f._video is None and f._vista_del_karaoke is None


@pytest.mark.parametrize("non_salvato", ["playlist", "impostazioni", "schedario", "statistiche"])
def test_un_salvataggio_con_un_errore_imprevisto_lo_dice_e_gli_altri_si_fanno(non_salvato, chiusura, monkeypatch):
    f = chiusura.finestra
    oggetto = {"playlist": f.archivio, "impostazioni": f.impostazioni, "schedario": f.schedario, "statistiche": f._statistiche}[non_salvato]
    cosa = {"playlist": "le playlist", "impostazioni": "le impostazioni", "schedario": "lo schedario delle durate e dei tag", "statistiche": "le statistiche"}[non_salvato]

    def guasto():
        chiusura.ordine.append(non_salvato)
        raise TypeError("Object of type set is not JSON serializable")

    monkeypatch.setattr(oggetto, "salva", guasto)
    f._alla_chiusura(chiusura.evento)
    assert f._chiusa and chiusura.saltati == [True] and chiusura.ordine == SALVATAGGI
    assert chiusura.messaggi == [f"MeTeOra non è riuscito a salvare {cosa}: Object of type set is not JSON serializable."]
    assert chiusura.nel_registro == [TypeError] and chiusura.suoni[-2:] == ["errore", "uscita"]
    # E' un salvataggio non riuscito, non un passo guasto: i due conti restano distinti.
    conti = f._statistiche.dati["conti"]
    assert "passi_della_chiusura_non_riusciti" not in conti
    if non_salvato != "statistiche":
        assert conti["salvataggi_non_riusciti"] == 1


def test_il_suono_dell_uscita_guasto_non_ferma_la_chiusura(chiusura, monkeypatch):
    f = chiusura.finestra

    def muto(evento, volume=0.5, sync=False):
        raise Guasto("la scheda audio non risponde")

    monkeypatch.setattr(suoni, "suona", muto)
    f._alla_chiusura(chiusura.evento)
    assert f._chiusa and chiusura.saltati == [True] and chiusura.ordine == SALVATAGGI and chiusura.nel_registro == [Guasto]


def test_la_finestra_passa_l_evento_anche_se_la_sequenza_cade(chiusura, monkeypatch):
    # L'ultima difesa: qualunque cosa esca dalla sequenza, l'evento prosegue e la finestra si chiude.
    f = chiusura.finestra

    def cade():
        raise Guasto("guasto di prova")

    monkeypatch.setattr(f, "_sequenza_della_chiusura", cade)
    with pytest.raises(Guasto):
        f._alla_chiusura(chiusura.evento)
    assert f._chiusa and chiusura.saltati == [True]
