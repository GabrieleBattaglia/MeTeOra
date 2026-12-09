# MeTeOra, le prove di un MIDI che FluidSynth non sa leggere.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 08/12/2026: nasce con la 3.31.22, rilievo R21 della revisione 1.

"""FluidSynth legge il file al primo blocco reso: un MIDI rovinato passava
fluid_player_add e fluid_player_play, e BranoMidi lo suonava per tutta la
durata in silenzio. Le prove usano il FluidSynth che MeTeOra ha scaricato,
se c'e', in sola lettura, con la copia di un piccolo banco vero del
repository CSound: un banco senza campioni FluidSynth non lo carica."""

import os
import shutil

import pytest

import midi
import motore
from tests.test_midi import midi_di_prova

BANCO_PICCOLO = r"E:\git\mine\CSound\risorse\01hpschd.sf2"
pytestmark = pytest.mark.skipif(not (midi.fluidsynth_presente() and os.path.isfile(BANCO_PICCOLO)),
    reason="servono il FluidSynth scaricato da MeTeOra e il banco piccolo di CSound")


@pytest.fixture
def banco(tmp_path):
    percorso = tmp_path / "banchi" / "piccolo.sf2"
    percorso.parent.mkdir()
    shutil.copyfile(BANCO_PICCOLO, percorso)
    yield str(percorso)
    midi.svuota_la_scorta()


@pytest.mark.parametrize("contenuto", [b"MThd rotto", b"", b"solo testo, niente MIDI", b"MThd\x00\x00\x00\x06\x00\x00\x00\x01\x01\xe0MTrk\x00\x00\x01\x00"])
def test_un_midi_rovinato_non_si_apre(tmp_path, banco, contenuto):
    percorso = tmp_path / "rovinato.mid"
    percorso.write_bytes(contenuto)
    with pytest.raises(OSError, match="FluidSynth non apre"):
        midi.BranoMidi(str(percorso), banco, motore.DURATA_DI_RISERVA_DEL_MIDI + midi.CODA)


def test_un_midi_che_manca_non_si_apre(tmp_path, banco):
    with pytest.raises(OSError, match="FluidSynth non apre"):
        midi.BranoMidi(str(tmp_path / "manca.mid"), banco, 2.0)


def test_un_midi_buono_si_apre_come_prima(tmp_path, banco):
    brano = midi.BranoMidi(midi_di_prova(tmp_path / "buono.mid"), banco, 4.0 + midi.CODA)
    try:
        assert brano.aspetta(brano.totale, 20) and brano.pronti == brano.totale
    finally:
        brano.ferma()


def test_il_synth_torna_alla_scorta(tmp_path, banco):
    (tmp_path / "rotto.mid").write_bytes(b"MThd rotto")
    for _volta in range(3):
        with pytest.raises(OSError):
            midi.BranoMidi(str(tmp_path / "rotto.mid"), banco, 2.0)
    assert len(midi._SYNTH.get(banco, [])) == 1


@pytest.mark.filterwarnings("error::pytest.PytestUnraisableExceptionWarning")
def test_il_motore_dice_l_errore_invece_del_silenzio(tmp_path, banco):
    # Senza eccezioni perse nella chiamata di ctypes: python-mpv riceve ValueError.
    import threading

    (tmp_path / "rotto.mid").write_bytes(b"MThd rotto")
    errori, finiti = [], threading.Event()
    m = motore.Motore(motore.Avvisi(alla_fine=lambda *_a: finiti.set(), all_errore=lambda *a: errori.append(a) or finiti.set()), ao="null")
    try:
        m.banco_midi = banco
        m.suona(str(tmp_path / "rotto.mid"))
        assert finiti.wait(10)
        assert errori == [(str(tmp_path / "rotto.mid"),)] and m.in_corso is None
    finally:
        m.chiudi()
