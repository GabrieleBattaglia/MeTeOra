# MeTeOra, le prove del salvataggio dei file dei dati.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 09/12/2026: nasce con la 3.31.92, rilievo R98 della revisione 1.

import json
import os

import pytest

import salvataggio


def test_il_file_arriva_sul_disco_prima_di_sostituire(tmp_path, monkeypatch):
    # Rilievo R98: flush e fsync prima di os.replace, e il provvisorio non resta.
    ordine = []
    vero_fsync, vero_replace = os.fsync, os.replace
    monkeypatch.setattr(salvataggio.os, "fsync", lambda fd: (ordine.append("fsync"), vero_fsync(fd))[1])
    monkeypatch.setattr(salvataggio.os, "replace", lambda a, b: (ordine.append("replace"), vero_replace(a, b))[1])
    percorso = tmp_path / "MeTeOra - Prova.json"
    salvataggio.scrivi_json(percorso, {"città": 1}, indent=1)
    assert ordine == ["fsync", "replace"]
    assert json.loads(percorso.read_text(encoding="utf-8")) == {"città": 1} and "città" in percorso.read_text(encoding="utf-8")
    assert os.listdir(tmp_path) == ["MeTeOra - Prova.json"]


def test_una_scrittura_fallita_non_tocca_il_file_e_non_lascia_il_provvisorio(tmp_path, monkeypatch):
    percorso = tmp_path / "MeTeOra - Prova.json"
    percorso.write_text("vecchio", encoding="utf-8")

    def guasto(_fd):
        raise OSError("disco pieno")

    monkeypatch.setattr(salvataggio.os, "fsync", guasto)
    with pytest.raises(OSError):
        salvataggio.scrivi_testo(percorso, "nuovo")
    assert percorso.read_text(encoding="utf-8") == "vecchio" and os.listdir(tmp_path) == ["MeTeOra - Prova.json"]


def test_i_file_dei_dati_passano_da_salvataggio(tmp_path, monkeypatch):
    # I nove moduli che scrivevano da se' il provvisorio ora chiamano
    # salvataggio, che fa fsync.
    import marcatori
    import playlist
    import posizioni

    chiamate = []
    vero = salvataggio.os.fsync
    monkeypatch.setattr(salvataggio.os, "fsync", lambda fd: (chiamate.append(fd), vero(fd))[1])
    m = marcatori.Marcatori(str(tmp_path / "MeTeOra - Marker.json"))
    m.salva()
    a = playlist.Archivio(str(tmp_path / "MeTeOra - Playlist.json"))
    a.salva()
    p = posizioni.Posizioni(str(tmp_path / "MeTeOra - Posizioni.json"))
    p.salva()
    assert len(chiamate) == 3
    for modulo in ("posizioni", "schedario", "playlist", "marcatori", "pulizia", "statistiche", "impostazioni", "registrazioni", "testi_dei_video"):
        with open(os.path.join(os.path.dirname(salvataggio.__file__), f"{modulo}.py"), encoding="utf-8") as f:
            sorgente = f.read()
        assert "salvataggio.scrivi_" in sorgente and 'provvisorio = self.percorso + ".tmp"' not in sorgente, modulo
