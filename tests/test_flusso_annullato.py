# MeTeOra, le prove del cancel dei flussi dei SID, dei MIDI e delle console.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 08/12/2026: nasce con la 3.31.21, rilievo R20 della revisione 1.

"""FlussoSid non aveva cancel: una read che aspettava un punto non ancora
reso bloccava il lettore di libmpv, che non eseguiva ne' stop ne'
loadfile finche' la resa non arrivava, fino a mezzo minuto."""

import threading

import numpy as np

import sid


def _brano_fermo(secondi=10):
    """Un BranoSid senza resa: niente e' pronto finche' la prova non lo dice."""
    brano = object.__new__(sid.BranoSid)
    brano.totale = int(secondi * sid.FREQUENZA) * sid.CANALI
    brano.dati = np.ones(brano.totale, dtype=np.int16)
    brano.pronti = 0
    brano._fermo = False
    brano._condizione = threading.Condition()
    return brano


def _leggi_in_disparte(flusso):
    letto = []
    filo = threading.Thread(target=lambda: letto.append(flusso.read(4096)), daemon=True)
    filo.start()
    return filo, letto


def _a_meta(flusso):
    flusso.seek(len(flusso.testa) + flusso.brano.totale)
    return flusso


def _libera(brano):
    """Se la prova fallisce, il filo che aspetta non resta appeso."""
    brano._fermo = True
    with brano._condizione:
        brano._condizione.notify_all()


def test_cancel_sveglia_la_read_che_aspetta():
    brano = _brano_fermo()
    flusso = _a_meta(sid.FlussoSid(brano))
    filo, letto = _leggi_in_disparte(flusso)
    try:
        filo.join(0.3)
        assert filo.is_alive()
        flusso.cancel()
        filo.join(2)
        assert not filo.is_alive() and letto == [b""]
    finally:
        _libera(brano)


def test_dopo_cancel_la_read_torna_subito_vuota():
    brano = _brano_fermo()
    flusso = _a_meta(sid.FlussoSid(brano))
    try:
        flusso.cancel()
        assert flusso.read(4096) == b""
    finally:
        _libera(brano)


def test_gli_altri_flussi_sulla_stessa_resa_aspettano_ancora():
    brano = _brano_fermo()
    primo, secondo = _a_meta(sid.FlussoSid(brano)), _a_meta(sid.FlussoSid(brano))
    filo, letto = _leggi_in_disparte(secondo)
    try:
        primo.cancel()
        filo.join(0.3)
        assert filo.is_alive()
        with brano._condizione:
            brano.pronti = brano.totale
            brano._condizione.notify_all()
        filo.join(2)
        assert not filo.is_alive() and len(letto[0]) == 4096 and set(letto[0]) != {0}
    finally:
        _libera(brano)


def test_la_testa_si_legge_come_prima():
    brano = _brano_fermo()
    flusso = sid.FlussoSid(brano)
    assert flusso.read(len(flusso.testa)) == flusso.testa and flusso.pos == len(flusso.testa)
