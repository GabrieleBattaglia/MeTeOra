# MeTeOra, le prove di protocolli.py: i flussi passano a libmpv interi, con una copia sola.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 09/12/2026: nasce con la 3.31.126, rilievo R77 della revisione 1.
import io
import threading
import wave

import numpy as np
import pytest

import motore  # per primo, perche' carica libmpv

# isort: split
import mpv

import protocolli


def _wav(secondi=2.0, frequenza=48000):
    """Un WAV stereo a 16 bit, un rumore che non si ripete."""
    campioni = np.random.default_rng(77).integers(-20000, 20000, size=(int(secondi * frequenza), 2), dtype="<i2")
    dati = io.BytesIO()
    with wave.open(dati, "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(frequenza)
        f.writeframes(campioni.tobytes())
    return dati.getvalue(), campioni


class _Flusso:
    """Un flusso come quelli di MeTeOra, che annota le letture e la chiusura."""

    def __init__(self, dati):
        self.dati, self.pos, self.letture, self.chiuso = dati, 0, [], False

    @property
    def size(self):
        return len(self.dati)

    def read(self, quanti):
        self.letture.append(quanti)
        # Un memoryview, come potrebbe darlo un flusso: si copia lo stesso.
        pezzo = memoryview(self.dati)[self.pos:self.pos + quanti]
        self.pos += len(pezzo)
        return pezzo

    def seek(self, pos):
        self.pos = pos
        return pos

    def close(self):
        self.chiuso = True


def _codifica(uscita, apri, indirizzo):
    """Fa leggere a libmpv l'indirizzo dal protocollo prova, e scrive il WAV
    che ne esce; vero se il file si e' aperto."""
    finita, aperto = threading.Event(), []
    lettore = mpv.MPV(**{**motore.OPZIONI_DI_BASE, "o": str(uscita), "of": "wav", "oac": "pcm_s16le"})
    try:
        protocolli.registra(lettore, "prova", apri)

        def evento(e):
            if e.event_id.value == mpv.MpvEventID.FILE_LOADED:
                aperto.append(True)
            elif e.event_id.value == mpv.MpvEventID.END_FILE:
                finita.set()

        lettore.register_event_callback(evento)
        lettore.command("loadfile", indirizzo)
        assert finita.wait(30)
    finally:
        lettore.terminate()
    return bool(aperto)


def test_i_campioni_passano_interi(tmp_path):
    # Rilievo R77: la copia con memmove deve dare a libmpv gli stessi byte
    # che dava il ciclo di python-mpv, fino all'ultimo campione.
    dati, campioni = _wav()
    aperti = []

    def apri(indirizzo):
        aperti.append(indirizzo)
        aperti.append(_Flusso(dati))
        return aperti[-1]

    assert _codifica(tmp_path / "uscita.wav", apri, "prova://brano")
    with wave.open(str(tmp_path / "uscita.wav"), "rb") as f:
        assert (f.getnchannels(), f.getframerate()) == (2, 48000)
        usciti = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").reshape(-1, 2)
    # Il codificatore di libmpv chiude l'ultimo blocco con del silenzio.
    assert np.array_equal(usciti[:len(campioni)], campioni) and not usciti[len(campioni):].any()
    indirizzo, flusso = aperti
    assert indirizzo == "prova://brano" and flusso.chiuso and flusso.letture


def test_un_indirizzo_che_non_si_apre(tmp_path):
    def apri(_indirizzo):
        raise ValueError("no")

    assert not _codifica(tmp_path / "uscita.wav", apri, "prova://niente")


def test_due_volte_lo_stesso_protocollo():
    lettore = mpv.MPV(**{**motore.OPZIONI_DI_BASE, "ao": "null"})
    try:
        protocolli.registra(lettore, "prova", lambda _indirizzo: None)
        with pytest.raises(KeyError):
            protocolli.registra(lettore, "prova", lambda _indirizzo: None)
    finally:
        lettore.terminate()


def test_le_parti_interne_di_python_mpv_ci_sono():
    # Se un aggiornamento di python-mpv le toglie, protocolli.py va rivisto.
    assert callable(mpv._mpv_stream_cb_add_ro)
    for nome in ("StreamOpenFn", "StreamReadFn", "StreamCloseFn", "StreamSeekFn", "StreamSizeFn", "StreamCancelFn"):
        assert hasattr(mpv, nome), nome
    lettore = mpv.MPV(**{**motore.OPZIONI_DI_BASE, "ao": "null"})
    try:
        assert isinstance(lettore._stream_protocol_cbs, dict) and callable(lettore._enqueue_exceptions)
        assert isinstance(lettore._stream_protocol_frontends["prova"], dict)
    finally:
        lettore.terminate()
