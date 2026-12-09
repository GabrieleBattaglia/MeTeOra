# MeTeOra, le prove di cio' che resta fuori dal pacchetto: zip_maker.py e MeTeOra.iss.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 08/12/2026: nasce con la 3.31.37, rilievo R36 della revisione 1.

"""Le liste di cio' che MeTeOra scrive accanto all'eseguibile erano scritte a
mano in tre posti, e non si somigliavano piu': nello zip sarebbero entrati
yt-dlp, QuickJS, le Registrazioni e la lingua scelta di chi compilava."""

import glob
import os
import re

import zip_maker

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Quelli che non passano da percorso_dati con un nome scritto: le cartelle di
# passaggio dell'aggiornamento di yt-dlp, le copie dei dati e la lingua di polipo.
ALTRI = {"yt-dlp.nuova", "yt-dlp.vecchia", "copie", "selected_language.json"}


def _scritti_accanto():
    nomi = set()
    for percorso in glob.glob(os.path.join(RADICE, "*.py")):
        with open(percorso, encoding="utf-8") as f:
            nomi.update(re.findall(r'percorso_dati\(\s*"([^"]+)"\s*\)', f.read()))
    return nomi


def _excludes():
    with open(os.path.join(RADICE, "MeTeOra.iss"), encoding="utf-8") as f:
        riga = next(r for r in f.read().splitlines() if r.startswith('Source: "dist\\MeTeOra\\*"'))
    return re.search(r'Excludes: "([^"]*)"', riga).group(1).split(",")


def test_le_liste_seguono_cio_che_meteora_scrive(tmp_path):
    scritti = _scritti_accanto()
    assert scritti >= {"yt-dlp", "quickjs", "fluidsynth", "banchi", "Registrazioni"}
    excludes = _excludes()
    for nome in scritti | ALTRI:
        (tmp_path / nome).mkdir()
        assert zip_maker.dati_di_una_prova(tmp_path) == [nome], nome
        (tmp_path / nome).rmdir()
        # Nell'installatore solo accanto all'eseguibile, con la barra davanti.
        assert f"\\{nome}" in excludes or f"\\{nome}\\*" in excludes, nome


def test_zip_maker_si_ferma_davanti_ai_dati_di_una_prova(tmp_path, monkeypatch, capsys):
    compressi = []
    monkeypatch.setattr(zip_maker, "crea_archivio_release", lambda *a, **k: compressi.append(k["cartella_dist"]))
    (tmp_path / "MeTeOra.exe").write_bytes(b"")
    (tmp_path / "_internal").mkdir()
    # La licenza di QuickJS sta in licenze\quickjs, e deve restare.
    (tmp_path / "licenze" / "quickjs").mkdir(parents=True)
    assert zip_maker.dati_di_una_prova(tmp_path) == []
    assert zip_maker.main(str(tmp_path)) == 0 and compressi == [str(tmp_path)]
    (tmp_path / "quickjs").mkdir()
    (tmp_path / "MeTeOra - Errori.log.1").write_bytes(b"")
    assert zip_maker.main(str(tmp_path)) == 1 and len(compressi) == 1
    assert capsys.readouterr().out.strip().endswith(
        "Archivio non creato: accanto all'eseguibile ci sono dati di una prova: MeTeOra - Errori.log.1, quickjs. Ricompila, o toglili da dist.")


def test_la_disinstallazione_cancella_tutti_i_dati_tranne_le_registrazioni():
    # Rilievo R118: con Si' alla domanda restavano yt-dlp, QuickJS, la lingua
    # scelta e il registro dell'aggiornamento, e con loro la cartella.
    with open(os.path.join(RADICE, "MeTeOra.iss"), encoding="utf-8") as f:
        testo = f.read()
    procedura = re.search(r"procedure CancellaIDati\(.*?\nend;", testo, re.DOTALL).group(0)
    tolti = set(re.findall(r"CancellaIFile\(Cartella, '([^']+)'\)", procedura))
    tolti |= set(re.findall(r"(?:DelTree|DeleteFile)\(Cartella \+ '\\([^']+)'", procedura))
    assert tolti == set(zip_maker.DATI_DI_UNA_PROVA) - {"Registrazioni"}
