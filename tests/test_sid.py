# MeTeOra, le prove dei SID resi in RAM, senza la DLL vera.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 09/12/2026: nasce con il rilievo R76 della revisione 1, le risorse chiuse anche negli errori.

import threading

import pytest

import sid


class _DllFinta:
    """sidshim.dll per finta: tiene conto dei lettori aperti e chiusi."""

    def __init__(self, scegli=0, errore_della_scelta=None, rendi=None):
        self.chiusi, self._scegli, self._errore_della_scelta, self._rendi = [], scegli, errore_della_scelta, rendi
        self._scelto = False

    def sid_errore(self, _h):
        return self._errore_della_scelta if self._scelto else None

    def sid_scegli(self, _h, _sottobrano):
        self._scelto = True
        return self._scegli

    def sid_rendi(self, _h, _vista, n):
        if self._rendi is not None:
            return self._rendi(n)
        return n

    def sid_chiudi(self, h):
        self.chiusi.append(h)


def _con_la_dll(monkeypatch, dll, maniglia=7):
    monkeypatch.setattr(sid, "_dll", dll)
    monkeypatch.setattr(sid, "_apri", lambda _percorso: maniglia)


def test_il_sottobrano_che_non_si_sceglie_chiude_il_lettore(monkeypatch):
    dll = _DllFinta(scegli=1, errore_della_scelta=b"sottobrano fuori misura")
    _con_la_dll(monkeypatch, dll)
    with pytest.raises(OSError, match="fuori misura"):
        sid.BranoSid("a.sid", 9, 1.0)
    assert dll.chiusi == [7]


def test_l_errore_vuoto_di_libsidplayfp_e_un_oserror(monkeypatch):
    dll = _DllFinta(scegli=1, errore_della_scelta=None)
    _con_la_dll(monkeypatch, dll)
    with pytest.raises(OSError, match="sottobrano 9"):
        sid.BranoSid("a.sid", 9, 1.0)
    assert dll.chiusi == [7]


def test_senza_lettore_non_si_chiede_l_errore(monkeypatch):
    dll = _DllFinta()
    monkeypatch.setattr(dll, "sid_errore", lambda _h: pytest.fail("sid_errore senza lettore"))
    _con_la_dll(monkeypatch, dll, maniglia=None)
    with pytest.raises(OSError):
        sid.BranoSid("a.sid", 1, 1.0)


def test_la_resa_che_si_rompe_non_lascia_aspettare(monkeypatch):
    def rotta(_n):
        raise OSError("violazione d'accesso")

    dll = _DllFinta(rendi=rotta)
    _con_la_dll(monkeypatch, dll)
    monkeypatch.setattr(threading, "excepthook", lambda _argomenti: None)
    brano = sid.BranoSid("a.sid", 1, 1.0)
    brano._filo.join(5)
    assert brano.pronti == brano.totale and dll.chiusi == [7]
    assert brano.aspetta(brano.totale, attesa=1)


def test_il_flusso_che_non_si_costruisce_lascia_la_resa(monkeypatch):
    fermate, condivisi = [], {}

    class _Resa:
        def ferma(self):
            fermate.append(self)

    def rotto(_brano, _alla_chiusura):
        raise ValueError("intestazione WAV oltre 4 GiB")

    monkeypatch.setattr(sid, "FlussoSid", rotto)
    with pytest.raises(ValueError):
        sid.flusso_condiviso(condivisi, threading.Lock(), "chiave", _Resa)
    assert condivisi == {} and len(fermate) == 1


def test_il_sorgente_di_sidshim_ha_l_intestazione_e_la_docstring_dei_banchi_dice_il_vero():
    # Rilievo R83: l'intestazione degli autori anche nel C++, e cerca_banchi
    # che non promette di saltare le cartelle nascoste, che visita.
    import os

    import midi

    with open(os.path.join(os.path.dirname(sid.__file__), "sidshim", "sidshim.cpp"), encoding="utf-8") as f:
        righe = f.read().splitlines()
    assert righe[0].startswith("// MeTeOra, sidshim:") and righe[1].startswith("// Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (")
    assert "nascoste" in midi.cerca_banchi.__doc__ and "si visitano" in midi.cerca_banchi.__doc__
