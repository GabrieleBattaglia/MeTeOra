# MeTeOra, prove degli scaricamenti con gli strumenti di GBUtils
# Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode)
# 08/12/2026: nasce con la 3.31.27, rilievo R26: lo scaricamento di midi con scarica di GBUtils, i banchi scritti sul file, e le connessioni di radio e indirizzi con contesto_ssl.
import types
import urllib.request

import GBUtils
import pytest

import indirizzi
import midi
import radio

# Le vere, prese prima che conftest le sostituisca con quelle che non vanno in rete.
ULTIMA_VERSIONE = indirizzi.ultima_versione
RIFIUTATO = indirizzi._rifiutato
TESTA_DEL_BANCO = b"RIFF\x00\x00\x00\x00sfbk"


@pytest.fixture
def senza_rete(monkeypatch):
    """Nessuna connessione vera: urlopen senza contesto_ssl fallisce subito."""
    contesto = object()
    aperte = []

    def urlopen(richiesta, timeout=None, context=None):
        aperte.append((richiesta.full_url, context))
        if context is not contesto:
            raise OSError("connessione senza contesto_ssl")
        raise OSError("fine della prova")

    monkeypatch.setattr(GBUtils, "contesto_ssl", lambda: contesto)
    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    return types.SimpleNamespace(contesto=contesto, aperte=aperte)


def _scarica_finto(chiamate, contenuti):
    """Un finto scarica di GBUtils: scrive sulla destinazione, o torna i byte."""

    def scarica(sorgente, destinazione=None, avanzamento=None, **opzioni):
        chiamate.append((sorgente, destinazione, opzioni))
        dati = contenuti[sorgente]
        if isinstance(dati, Exception):
            return types.SimpleNamespace(dati=None, motivo="rete", errore=dati)
        if avanzamento:
            avanzamento(len(dati), len(dati))
        if destinazione:
            with open(destinazione, "wb") as f:
                f.write(dati)
            return types.SimpleNamespace(dati=None, motivo=None, errore=None)
        return types.SimpleNamespace(dati=dati, motivo=None, errore=None)

    return scarica


def test_lo_scaricamento_di_midi_passa_da_scarica_di_gbutils(monkeypatch, senza_rete):
    # Prima della 3.31.27 midi._scarica apriva da se' la connessione, senza
    # contesto_ssl: ora la fa scarica di GBUtils, con le intestazioni di prima.
    chiamate = []
    errore = ConnectionResetError("caduta")
    monkeypatch.setattr(GBUtils, "scarica", _scarica_finto(chiamate, {"https://x/zip": b"PK", "https://x/rotto": errore}))
    avanzamenti = []
    assert midi._scarica("https://x/zip", lambda a, t: avanzamenti.append((a, t))) == b"PK"
    assert avanzamenti == [(2, 2)]
    sorgente, destinazione, opzioni = chiamate[0]
    assert (sorgente, destinazione) == ("https://x/zip", None)
    assert opzioni["intestazioni"] == {"User-Agent": "MeTeOra"}
    assert opzioni["intervallo"] == midi.AVANZAMENTO_DELLO_SCARICAMENTO
    # Un guasto della rete solleva la sua eccezione, come prima.
    with pytest.raises(ConnectionResetError):
        midi._scarica("https://x/rotto")
    # Un indirizzo che non e' https non parte nemmeno.
    with pytest.raises(ValueError, match="https"):
        midi._scarica("http://x/zip")
    assert len(chiamate) == 2
    assert senza_rete.aperte == []


def test_il_banco_si_scrive_sul_file_parziale(monkeypatch, tmp_path, senza_rete):
    # Il banco va su destinazione.parziale e si controlla sul file: in memoria
    # FluidR3 arrivava a circa 300 MB. Quello sbagliato non resta sul disco.
    monkeypatch.setattr(midi, "cartella_dei_banchi", lambda: str(tmp_path))
    buono = TESTA_DEL_BANCO + bytes(range(256)) * 8
    chiamate = []
    monkeypatch.setattr(GBUtils, "scarica", _scarica_finto(chiamate, {"https://x/cattivo": b"X" * len(buono), "https://x/buono": buono}))
    percorso = midi.scarica_banco("Prova", "prova.sf2", ("https://x/cattivo", "https://x/buono"), len(buono), midi.impronta_git(buono))
    assert percorso == str(tmp_path / "prova.sf2")
    assert [c[1] for c in chiamate] == [str(tmp_path / "prova.sf2.parziale")] * 2
    with open(percorso, "rb") as f:
        assert f.read() == buono
    assert sorted(p.name for p in tmp_path.iterdir()) == ["prova.sf2"]
    assert midi._impronta_git_del_file(percorso) == midi.impronta_git(buono)
    # Con l'impronta sbagliata nessun file resta, nemmeno il parziale.
    with pytest.raises(OSError, match="il file non"):
        midi.scarica_banco("Prova", "altro.sf2", ("https://x/buono",), len(buono), "0" * 40)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["prova.sf2"]


def test_radio_si_collega_con_contesto_ssl(senza_rete):
    with pytest.raises(OSError, match="fine della prova"):
        radio._leggi("https://de1.api.radio-browser.info/json/servers")
    assert senza_rete.aperte == [("https://de1.api.radio-browser.info/json/servers", senza_rete.contesto)]


def test_indirizzi_si_collegano_con_contesto_ssl(senza_rete):
    with pytest.raises(OSError, match="fine della prova"):
        ULTIMA_VERSIONE()
    with pytest.raises(OSError, match="fine della prova"):
        indirizzi._scarica_un_file_di_sottotitoli("https://s.example/sub.vtt", {}, 5)
    # La prova del flusso di YouTube: un errore di rete non e' un rifiuto.
    flusso = types.SimpleNamespace(indirizzo="https://rr1.googlevideo.com/videoplayback", audio=(), intestazioni=())
    assert RIFIUTATO(flusso, 5) is False
    assert [c for _, c in senza_rete.aperte] == [senza_rete.contesto] * 3
