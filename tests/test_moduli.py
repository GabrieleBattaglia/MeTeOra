# MeTeOra, le prove dei moduli senza finestre: formati, Questo PC, suoni, impostazioni, songlengths.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 10/11/2026, 3.5.0: i segnaposto dei suoni non portano la firma di MeTeOra. Nella 3.31.33 OpenBLAS a un filo.

import ctypes
import json
import os

import pytest

import alberi
import formati
import questo_pc
import songlengths
import suoni
from finestra import durata_lunga, secondi_da_leggere, tempo
from impostazioni import PREDEFINITE, Impostazioni
from valori import leggi_tempo

HVSC = r"E:\C64Music"
# Il suona vero, preso all'import: nelle prove una fixture lo sostituisce.
_SUONA_VERO = suoni.suona
_VOLUME_VERO = suoni.volume_della_musica


def test_formati():
    assert formati.supportato("a.MP3")
    assert formati.e_sid("x.SID")
    assert not formati.supportato("nota.txt")
    assert "*.sid" in formati.filtro_dialogo()


def test_formati_campionati():
    # 1.104.0: i tracker stanno in AUDIO, ma come SID, MIDI e console sono partiture.
    assert all(formati.e_campionato(p) for p in ("a.WAV", "b.wv", "c.opus", "d.mkv", "e.MP4"))
    assert not any(formati.e_campionato(p) for p in ("f.mod", "g.XM", "h.sid", "i.mid", "j.nsf", "nota.txt"))
    assert formati.CAMPIONATI.isdisjoint(formati.TRACKER | formati.SID | formati.MIDI | formati.CHIP)
    assert formati.CAMPIONATI | formati.TRACKER == formati.AUDIO | formati.VIDEO


def test_contenuto_filtra_e_ordina(tmp_path):
    (tmp_path / "b.mp3").write_bytes(b"")
    (tmp_path / "A.flac").write_bytes(b"")
    (tmp_path / "nota.txt").write_bytes(b"")
    (tmp_path / "Sotto").mkdir()
    (tmp_path / "Sotto" / "c.sid").write_bytes(b"")
    nascosto = tmp_path / "nascosto.mp3"
    nascosto.write_bytes(b"")
    ctypes.windll.kernel32.SetFileAttributesW(str(nascosto), 0x2)
    cartelle, files = questo_pc.contenuto(str(tmp_path))
    assert [os.path.basename(c) for c in cartelle] == ["Sotto"]
    assert [os.path.basename(f) for f in files] == ["A.flac", "b.mp3"]
    # L'albero intero lo legge alberi.py (3.31.6), con questa lettura cartella per cartella.
    assert [os.path.basename(f) for f in alberi.Albero(str(tmp_path)).leggi().files] == ["A.flac", "b.mp3", "c.sid"]


def test_unita_hanno_lettera_e_nome():
    elenco = questo_pc.unita()
    assert elenco
    for radice, etichetta in elenco:
        assert radice.endswith(":\\")
        assert etichetta.startswith(radice) and len(etichetta) > len(radice)


def test_ogni_evento_ha_un_preset_suo_che_esiste():
    from GBUtils import Acusticator

    preset = list(suoni.EVENTI.values())
    assert len(preset) == len(set(preset)), "due eventi con lo stesso suono"
    esistenti = set(Acusticator.list())
    mancanti = [p for p in preset if p not in esistenti]
    assert not mancanti, f"preset che non esistono nella collezione: {mancanti}"


def test_ogni_evento_suona_diverso():
    from GBUtils import Acusticator

    # Due nomi diversi non bastano: anche onda, note e inviluppo devono
    # cambiare. I suoni nati per MeTeOra non sono mai a onda quadra.
    contenuti = {}
    for preset in suoni.EVENTI.values():
        score, kind, adsr = Acusticator.preset(preset)
        contenuti.setdefault(repr((kind, score, adsr)), []).append(preset)
        if preset.startswith("meteora_"):
            assert kind != 2, f"{preset} e' a onda quadra"
    uguali = [nomi for nomi in contenuti.values() if len(nomi) > 1]
    assert not uguali, f"preset che suonano uguali: {uguali}"


def test_il_suono_del_volume_a_frequenze(monkeypatch):
    import GBUtils

    # 120 Hz al volume 0, 3000 al 100, in proporzione fino al 300 (Gabriele,
    # 27 ottobre 2026).
    assert suoni.frequenza_del_volume(0) == 120
    assert suoni.frequenza_del_volume(100) == 3000
    assert suoni.frequenza_del_volume(50) == 1560
    assert suoni.frequenza_del_volume(300) == 8760
    suonati = []
    monkeypatch.setattr(GBUtils, "Acusticator", lambda score, kind=1, adsr=None: suonati.append((score, kind, adsr)))
    monkeypatch.setattr(suoni, "_FINE_DELL_ULTIMO", [0.0])
    assert _VOLUME_VERO(80, volume=0.4)
    score, kind, adsr = suonati[0]
    # Prima il riferimento del volume 100, poi una pausa e il volume nuovo.
    assert score == [3000.0, 0.05, 0.0, 0.4, "p", 0.04, 0.0, 0.0, suoni.frequenza_del_volume(80), 0.09, 0.0, 0.4]
    assert kind == 1 and adsr == suoni.ADSR_DEL_GUADAGNO
    assert abs(suoni.attesa() - 0.18) < 0.05
    # A volume degli effetti zero tace.
    assert not _VOLUME_VERO(80, volume=0) and len(suonati) == 1


def test_suona_fissa_l_attesa_sulla_durata_del_preset(monkeypatch):
    from GBUtils import Acusticator

    # Il beep dei livelli aspetta il suono del comando: attesa() deve dire
    # quanto manca alla fine dell'ultimo preset suonato, letto dallo score.
    monkeypatch.setattr(Acusticator, "play", lambda *_a, **_k: True)
    monkeypatch.setattr(suoni, "_FINE_DELL_ULTIMO", [0.0])
    score, _kind, _adsr = Acusticator.preset(suoni.EVENTI["risali"])
    durata = sum(score[1::4])
    assert durata > 0
    _SUONA_VERO("risali")
    assert abs(suoni.attesa() - durata) < 0.05
    assert not _SUONA_VERO("risali", volume=0)
    assert abs(suoni.attesa() - durata) < 0.1


def test_ogni_preset_porta_la_firma_di_meteora():
    from GBUtils import Acusticator

    # Ogni suono che MeTeOra usa porta la sua firma, cosi' Gabriele lo ritrova
    # in Acu_Maker cercando @meteora. Da GBUtils V265 la firma e' il campo
    # usato_da del preset, e il prefisso del nome non conta piu': con la
    # migrazione i preset meteora_ hanno ricevuto la firma (issue 60 di GBUtils).
    # I segnaposto non si firmano: non sono di MeTeOra, e se ne vanno all'ascolto.
    senza = [p for e, p in suoni.EVENTI.items() if e not in suoni.SEGNAPOSTO and "meteora" not in Acusticator.usato_da(p)]
    assert not senza, f"preset senza la firma di MeTeOra: {senza}"


def test_i_segnaposto_sono_eventi_e_non_suonano_altrove():
    # Un segnaposto e' un evento vero, e il suo preset non e' gia' di MeTeOra.
    assert set(suoni.EVENTI) >= suoni.SEGNAPOSTO
    suoi = {p for e, p in suoni.EVENTI.items() if e not in suoni.SEGNAPOSTO}
    assert not {suoni.EVENTI[e] for e in suoni.SEGNAPOSTO} & suoi
    assert not any(suoni.EVENTI[e].startswith("meteora_") for e in suoni.SEGNAPOSTO)


def test_impostazioni_scartano_i_valori_sbagliati(tmp_path):
    percorso = tmp_path / "imp.json"
    percorso.write_text(json.dumps({"volume": "alto", "passo_avanti": 30, "volume_effetti": 1, "passo_volume": True}), encoding="utf-8")
    imp = Impostazioni(str(percorso))
    imp.carica()
    assert imp["volume"] == PREDEFINITE["volume"]
    assert imp["passo_avanti"] == 30
    assert imp["volume_effetti"] == 1.0
    assert imp["passo_volume"] == PREDEFINITE["passo_volume"]


def test_il_segnalibro_si_controlla(tmp_path):
    # Issue 37 (2.2.0): un segnalibro sbagliato nel file torna vuoto.
    buono = {"percorso": r"E:\libri\uno.mp3", "posizione": 75.5, "durata": None, "sottobrano": None, "lista": "playlist", "nome": "Libri",
        "indice": 0}
    percorso = tmp_path / "imp.json"
    for valore, atteso in ((buono, buono), ({**buono, "lista": "altrove"}, {}), ({**buono, "posizione": -1}, {}),
            ({**buono, "nome": ""}, {}), ({k: v for k, v in buono.items() if k != "indice"}, {}), ({}, {})):
        percorso.write_text(json.dumps({"segnalibro": valore}), encoding="utf-8")
        imp = Impostazioni(str(percorso))
        imp.carica()
        assert imp["segnalibro"] == atteso, valore


def test_impostazioni_illeggibili_non_si_sovrascrivono(tmp_path):
    # Tappa 9: un file che non si legge resta com'e', e le impostazioni nuove
    # vanno accanto, con .nuovo, da cui si riparte la volta dopo.
    percorso = tmp_path / "imp.json"
    for contenuto in ("{rotto", "[1, 2]"):
        percorso.write_text(contenuto, encoding="utf-8")
        for nuovo in tmp_path.glob("*.nuovo"):
            nuovo.unlink()
        imp = Impostazioni(str(percorso))
        imp.carica()
        assert imp.errore and imp.percorso == str(percorso) + ".nuovo" and imp["volume"] == PREDEFINITE["volume"]
        imp["volume"] = 42
        imp.salva()
        assert percorso.read_text(encoding="utf-8") == contenuto
        assert not imp.da_nuovo
        di_nuovo = Impostazioni(str(percorso))
        di_nuovo.carica()
        assert di_nuovo["volume"] == 42 and di_nuovo.da_nuovo
    sano = Impostazioni(str(tmp_path / "sano.json"))
    sano.carica()
    assert sano.errore is None


def test_righe_della_console_dal_file(tmp_path):
    percorso = tmp_path / "imp.json"
    assert PREDEFINITE["righe_della_console"] == 2000
    for scritto, letto in ((5000, 5000), (50, 2000), ("tante", 2000), (True, 2000)):
        percorso.write_text(json.dumps({"righe_della_console": scritto}), encoding="utf-8")
        imp = Impostazioni(str(percorso))
        imp.carica()
        assert imp["righe_della_console"] == letto, scritto


def test_tempi():
    assert tempo(75) == "1:15"
    assert tempo(3725) == "1:02:05"
    assert tempo(None) == "?"
    assert secondi_da_leggere(10.0) == "10"
    assert durata_lunga(3723.456) == "1:02:03.456"
    assert durata_lunga(245) == "4:05"
    assert durata_lunga(7.25) == "0:07.250"
    assert secondi_da_leggere(1.25) == "1.25"
    assert leggi_tempo("1:30") == 90
    assert leggi_tempo("90") == 90
    assert leggi_tempo("1.2") == 1.2
    assert leggi_tempo("2,5") == 2.5
    assert leggi_tempo("1:30,25") == 90.25
    assert leggi_tempo("1:75") is None
    assert leggi_tempo("a") is None
    assert leggi_tempo("-5") is None


@pytest.mark.skipif(not os.path.isdir(HVSC), reason="serve la collezione HVSC")
def test_songlengths_della_collezione():
    sid = os.path.join(HVSC, r"MUSICIANS\T\Tel_Jeroen\Turbo_Outrun.sid")
    assert songlengths.durate_del_file(sid)[:2] == [475.0, 218.0]
    info = songlengths.leggi_intestazione(sid)
    assert info["titolo"] == "Turbo Outrun" and info["sottobrani"] == 12


MP3 = r"E:\Audio\AudioDescritti\Alla ricerca di Nemo.mp3"


@pytest.mark.skipif(not os.path.isfile(MP3), reason="serve un MP3 di prova")
def test_scheda_di_un_mp3():
    from schedario import leggi_scheda

    scheda = leggi_scheda(MP3)
    assert scheda["durata"] and scheda["durata"] > 60
    assert scheda["dim"] == os.path.getsize(MP3)


@pytest.mark.skipif(not os.path.isdir(HVSC), reason="serve la collezione HVSC")
def test_schedario_ricorda_e_rilegge(tmp_path):
    import shutil

    from playlist import Brano
    from schedario import Schedario

    sid = tmp_path / "t.sid"
    shutil.copy(os.path.join(HVSC, r"MUSICIANS\T\Tel_Jeroen\Turbo_Outrun.sid"), sid)
    archivio = str(tmp_path / "schede.json")
    s = Schedario(archivio)
    s.chiedi([str(sid)])
    s.aspetta()
    assert s.scheda(str(sid))["tag"]["autore"] == "Jeroen Tel"
    # Fuori dalla collezione il database delle durate non si trova.
    assert s.durata(Brano(str(sid))) is None
    s.salva()
    di_nuovo = Schedario(archivio)
    di_nuovo.carica()
    assert di_nuovo.scheda(str(sid))["sottobrani"] == 12


def test_schedario_scarta_le_durate_non_credibili(tmp_path):
    # 1.103.1: i file di prova rovinati dicevano migliaia di anni.
    from schedario import VERSIONE_DEL_FILE, Schedario, credibile

    assert credibile(19 * 3600.0) == 19 * 3600.0 and credibile(0) == 0
    assert credibile(1.4e12) is None and credibile(7 * 86400) is None and credibile(-1) is None and credibile(None) is None and credibile(True) is None
    archivio = tmp_path / "schede.json"
    vuota = {"dim": 4_000_000, "mod": 1.0, "tag": {}, "sottobrani": None, "durate_sid": None}
    archivio.write_text(json.dumps({"versione": VERSIONE_DEL_FILE, "schede": {
        r"C:\m\buono.mp3": {**vuota, "durata": 120.0}, r"C:\m\rotto.opus": {**vuota, "durata": 1.4e12}}}), encoding="utf-8")
    s = Schedario(str(archivio))
    s.carica()
    # La scheda rotta non si tiene: il file si rilegge, e resta senza durata.
    assert s.scheda(r"C:\m\buono.mp3")["durata"] == 120.0 and s.scheda(r"C:\m\rotto.opus") is None


def test_schedario_scarta_le_durate_troppo_lunghe_per_il_peso(tmp_path, monkeypatch):
    # 1.104.0: un WAV di prova di 4052 byte diceva 37 ore, sotto la soglia della settimana.
    import schedario
    from schedario import BYTE_AL_SECONDO, VERSIONE_DEL_FILE, Schedario, credibile

    assert credibile(134217.7, r"C:\m\e7.wav", 4052) is None
    # Il file vero piu' leggero: un secondo di silenzio in WavPack.
    assert credibile(1.0, r"C:\m\silenzio.wv", 212) == 1.0
    # Le partiture pesano poco e durano quanto vogliono, ma non piu' di una settimana.
    for nome in ("brano.mid", "brano.sid", "brano.mod", "brano.nsf"):
        assert credibile(600.0, rf"C:\m\{nome}", 300) == 600.0, nome
    assert credibile(7 * 86400, r"C:\m\brano.mid", 300) is None
    # La durata zero passa anche con il file vuoto.
    assert credibile(0, r"C:\m\vuoto.wav", 0) == 0
    assert credibile(10.0, r"C:\m\a.flac", 10 * BYTE_AL_SECONDO) == 10.0 and credibile(10.0, r"C:\m\a.flac", 10 * BYTE_AL_SECONDO - 1) is None
    # Senza il percorso o la dimensione conta solo la settimana, come prima.
    assert credibile(134217.7) == 134217.7 and credibile(134217.7, r"C:\m\e7.wav") == 134217.7 and credibile(134217.7, None, 4052) == 134217.7
    # Lo schedario salvato: il WAV sottopeso si rilegge, il MIDI e il modulo sottopeso restano.
    archivio = tmp_path / "schede.json"
    vuota = {"mod": 1.0, "tag": {}, "sottobrani": None, "durate_sid": None, "tag_v": 3}
    archivio.write_text(json.dumps({"versione": VERSIONE_DEL_FILE, "schede": {
        r"C:\m\e7.wav": {**vuota, "dim": 4052, "durata": 134217.7}, r"C:\m\buono.wav": {**vuota, "dim": 4_000_000, "durata": 20.0},
        r"C:\m\brano.mid": {**vuota, "dim": 300, "durata": 600.0}, r"C:\m\brano.mod": {**vuota, "dim": 300, "durata": 600.0}}}), encoding="utf-8")
    s = Schedario(str(archivio))
    s.carica()
    assert sorted(s.schede) == [r"C:\m\brano.mid", r"C:\m\brano.mod", r"C:\m\buono.wav"]
    # La lettura di un file: la durata che libmpv dice di un WAV sottopeso non si tiene.
    monkeypatch.setattr(schedario, "durata_da_mpv", lambda _percorso: 134217.7)
    for nome, durata in (("e7.wav", None), ("brano.xm", 134217.7)):
        percorso = tmp_path / nome
        percorso.write_bytes(b"\x00" * 4052)
        assert schedario.leggi_scheda(str(percorso))["durata"] == durata, nome


def test_schedario_toglie_solo_le_schede_viste(tmp_path):
    # 1.104.0: le schede dei file che mancano si tolgono, ma non quelle che il
    # filo ha rifatto intanto, e i totali delle cartelle non cambiano.
    from schedario import Schedario

    s = Schedario(str(tmp_path / "schede.json"))
    via, rifatto, resta = r"C:\m\via.mp3", r"C:\m\rifatto.mp3", r"C:\m\resta.mp3"
    with s._lucchetto:
        for numero, percorso in enumerate((via, rifatto, resta), 1):
            s._metti(percorso, {"durata": 10.0 * numero})
    s._verificati.update({via, rifatto, resta})
    s.variazioni()
    s._modificato = False
    viste = s.istantanea()
    # Intanto il filo rifa' una scheda: e' un oggetto nuovo, anche se uguale.
    with s._lucchetto:
        s._metti(rifatto, {"durata": 20.0})
    s.variazioni()
    generazione = s.totale_delle_durate([])[2]
    tolti = s.togli({via: viste[via], rifatto: viste[rifatto], r"C:\m\mai.mp3": None, r"C:\m\altro.mp3": {"durata": 1.0}})
    assert tolti == [via]
    assert s.scheda(via) is None and s.scheda(rifatto) == {"durata": 20.0} and s.scheda(resta) == {"durata": 30.0}
    assert via not in s._verificati and {rifatto, resta} <= s._verificati
    assert s.variazioni() == [] and s.totale_delle_durate([])[2] == generazione and s._modificato
    # Una seconda volta non c'e' piu' niente da togliere; e togli non salva.
    s._modificato = False
    assert s.togli({via: viste[via]}) == [] and not s._modificato
    assert not (tmp_path / "schede.json").exists()


def test_schedario_rinomina_con_le_maiuscole_diverse(tmp_path):
    # 1.104.0: la playlist puo' scrivere il percorso con le maiuscole diverse da quelle della scheda.
    from schedario import Schedario

    s = Schedario(str(tmp_path / "schede.json"))
    with s._lucchetto:
        s._metti(r"C:\Musica\Canzone.MP3", {"durata": 10.0})
    s.variazioni()
    s.rinomina(r"c:\musica\canzone.mp3", r"C:\Musica\Ballata.mp3")
    assert s.scheda(r"C:\Musica\Canzone.MP3") is None and s.scheda(r"C:\Musica\Ballata.mp3") == {"durata": 10.0}
    assert s.variazioni() == [(2, r"C:\Musica\Canzone.MP3", 10.0, None), (3, r"C:\Musica\Ballata.mp3", None, 10.0)]


def test_schedario_dice_i_file_che_legge(tmp_path):
    # 1.112.0: la finestra guarda il disco di ogni file che lo schedario
    # legge davvero; quelli che non ci sono non contano.
    from schedario import Schedario

    letti = []
    presente = tmp_path / "presente.mid"
    presente.write_bytes(b"MThd\x00\x00\x00\x06\x00\x00\x00\x01\x00\x60MTrk\x00\x00\x00\x04\x00\xff\x2f\x00")
    s = Schedario(str(tmp_path / "schede.json"), letto=letti.append)
    s.chiedi([str(presente), str(tmp_path / "manca.mid")])
    s.aspetta()
    assert letti == [str(presente)]
    s.leggi_subito(str(presente))
    s.leggi_subito(str(tmp_path / "manca.mid"))
    assert letti == [str(presente), str(presente)]
    # Fra due grafie dello stesso file passa quella ricontrollata in sessione;
    # l'altra resta, e la togliera' togli().
    with s._lucchetto:
        s._metti(r"C:\m\A.mp3", {"durata": 1.0})
        s._metti(r"C:\M\a.MP3", {"durata": 2.0})
    s._verificati.add(r"C:\M\a.MP3")
    s.rinomina("c:/m/a.mp3", r"C:\m\b.mp3")
    assert s.scheda(r"C:\m\b.mp3") == {"durata": 2.0} and s.scheda(r"C:\m\A.mp3") == {"durata": 1.0} and s.scheda(r"C:\M\a.MP3") is None
    # Un file senza scheda non cambia niente.
    s._modificato = False
    s.rinomina(r"C:\m\nessuno.mp3", r"C:\m\altro.mp3")
    assert not s._modificato and s.scheda(r"C:\m\altro.mp3") is None


def test_schedario_rinomina_annota_la_cartella_della_scheda(tmp_path):
    # 1.104.0: la finestra fa il nome nuovo dalla cartella del vecchio, scritta
    # come nella playlist; la variazione del nome nuovo va nella cartella
    # scritta come la chiave, la stessa dei totali della plancia.
    from schedario import Schedario

    s = Schedario(str(tmp_path / "schede.json"))
    with s._lucchetto:
        s._metti(r"C:\Musica\Canzone.MP3", {"durata": 10.0})
    s.variazioni()
    vecchio = r"c:\musica\canzone.mp3"
    nuovo = os.path.join(os.path.dirname(vecchio), "Ballata.mp3")
    s.rinomina(vecchio, nuovo)
    # La scheda va sotto il nome nuovo com'e' scritto.
    assert list(s.schede) == [nuovo] and s.scheda(nuovo) == {"durata": 10.0}
    variazioni = s.variazioni()
    assert variazioni == [(2, r"C:\Musica\Canzone.MP3", 10.0, None), (3, r"C:\Musica\Ballata.mp3", None, 10.0)]
    # Come li conta la plancia, per cartella con la chiave esatta: la durata esce e rientra.
    netto = {}
    for _numero, percorso, prima, dopo in variazioni:
        netto[os.path.dirname(percorso)] = netto.get(os.path.dirname(percorso), 0) + (dopo or 0) - (prima or 0)
    assert netto == {r"C:\Musica": 0}
    # Un nome nuovo in un'altra cartella resta com'e', anche nella variazione.
    s.rinomina(nuovo, r"D:\Altrove\Ballata.mp3")
    assert s.variazioni() == [(4, nuovo, 10.0, None), (5, r"D:\Altrove\Ballata.mp3", None, 10.0)]


def test_schedario_togli_mentre_il_file_e_in_coda(tmp_path, monkeypatch):
    # 1.104.0: un file tolto mentre e' in coda, che il filo poi non trova, non
    # conta come ricontrollato: se torna nella sessione, chiedi() lo rilegge.
    import schedario
    from schedario import Schedario

    monkeypatch.setattr(schedario, "leggi_scheda", lambda percorso: {"dim": os.stat(percorso).st_size, "durata": 5.0})
    s = Schedario(str(tmp_path / "schede.json"))
    via, torna = str(tmp_path / "via.mp3"), str(tmp_path / "torna.mp3")
    open(torna, "wb").close()
    with s._lucchetto:
        s._metti(via, {"durata": 10.0})
        s._metti(torna, {"durata": 20.0})
    viste = s.istantanea()
    # Il filo cede il passo: togli() arriva prima che legga i file.
    s.cedi.set()
    assert s.chiedi([via, torna]) == 2
    assert s.togli(viste) == [via, torna] and s.in_attesa() == 2
    s.cedi.clear()
    s.aspetta()
    # Il file che c'e' si legge e conta; quello che manca no.
    assert s.scheda(via) is None and via not in s._verificati
    assert s.scheda(torna) == {"dim": 0, "durata": 5.0} and torna in s._verificati
    assert not s._tolti_in_coda and s.in_attesa() == 0
    # Il file torna: chiedi() lo rimette in coda e il filo lo legge.
    open(via, "wb").close()
    assert s.chiedi([via, torna]) == 1
    s.aspetta()
    assert s.scheda(via) == {"dim": 0, "durata": 5.0} and via in s._verificati
    # togli() fra il controllo del filo, che con il file sparito tiene la
    # scheda com'e', e la fine del suo giro.
    altro = str(tmp_path / "altro.mp3")
    with s._lucchetto:
        s._metti(altro, {"durata": 3.0})
    viste = s.istantanea()
    controlla = s._aggiornata

    def e_intanto_togli(percorso):
        aggiornata = controlla(percorso)
        s.togli({altro: viste[altro]})
        return aggiornata

    s._aggiornata = e_intanto_togli
    assert s.chiedi([altro]) == 1
    s.aspetta()
    assert s.scheda(altro) is None and altro not in s._verificati and not s._tolti_in_coda
    # Un file tolto fuori dalla coda non si annota.
    with s._lucchetto:
        s._metti(altro, {"durata": 3.0})
    assert sorted(s.togli(s.istantanea())) == sorted([via, torna, altro]) and not s._tolti_in_coda


def test_contatore_rinfresca_le_letture_vecchie(tmp_path):
    from contatore import Contatore

    (tmp_path / "Dentro").mkdir()
    contatore = Contatore()
    contatore.chiedi([str(tmp_path)])
    contatore.aspetta()
    assert contatore.files(str(tmp_path)) == []
    nuovo = str(tmp_path / "Dentro" / "nuovo.mp3")
    open(nuovo, "wb").close()
    # La lettura fresca di Dentro cambia: il conto di chi la contiene si rifa'.
    assert contatore.rinfresca(str(tmp_path / "Dentro"), questo_pc.contenuto(str(tmp_path / "Dentro"))) == [str(tmp_path)]
    contatore.chiedi([str(tmp_path)])
    contatore.aspetta()
    assert contatore.files(str(tmp_path)) == [nuovo]
    contatore.dimentica_tutto()
    assert contatore.files(str(tmp_path)) is None


def test_marcatori_nomi_tolleranza_e_salvataggio(tmp_path):
    import marcatori
    from marcatori import Marcatori

    archivio = Marcatori(str(tmp_path / "marcatori.json"))
    k = marcatori.chiave(r"C:\musica\Canzone.MP3", 200.1234)
    # Due copie identiche hanno la stessa chiave; senza durata conta il percorso.
    assert k == marcatori.chiave(r"D:\altrove\canzone.mp3", 200.1234) == "canzone.mp3|200.123"
    assert marcatori.chiave(r"C:\a\x.mod", None).startswith("percorso|")
    assert marcatori.chiave(r"C:\sid\Commando.sid", 250.0, 3).endswith("|3")
    primo = archivio.aggiungi(k, 10.0, r"C:\musica\Canzone.MP3", 200.1234)
    secondo = archivio.aggiungi(k, 5.0, r"C:\musica\Canzone.MP3", 200.1234)
    assert (primo["nome"], secondo["nome"]) == ("M1", "M2")
    assert [m["nome"] for m in archivio.elenco(k)] == ["M2", "M1"]
    assert archivio.trova(k, 10.004) is primo and archivio.trova(k, 10.006) is None
    assert archivio.precedente(k, 10.0)["nome"] == "M2" and archivio.precedente(k, 5.0) is None
    assert archivio.successivo(k, 5.0)["nome"] == "M1" and archivio.successivo(k, 10.0) is None
    archivio.rinomina(k, primo, "Ritornello")
    archivio.aggiungi(k, 20.0, r"D:\altrove\canzone.mp3", 200.1234)
    # Il nome automatico segue il numero piu' alto.
    assert archivio.elenco(k)[-1]["nome"] == "M3"
    archivio.salva()
    di_nuovo = Marcatori(archivio.percorso)
    di_nuovo.carica()
    assert [m["nome"] for m in di_nuovo.elenco(k)] == ["M2", "Ritornello", "M3"]
    assert di_nuovo.forse(r"E:\ovunque\CANZONE.mp3")
    assert di_nuovo.voci[k]["percorsi"] == [r"C:\musica\Canzone.MP3", r"D:\altrove\canzone.mp3"]
    assert di_nuovo.togli_prima(k, 10.0) == 1 and [m["nome"] for m in di_nuovo.elenco(k)] == ["Ritornello", "M3"]
    assert di_nuovo.togli_dopo(k, 10.0) == 1 and [m["nome"] for m in di_nuovo.elenco(k)] == ["Ritornello"]
    assert di_nuovo.togli_tutti(k) == 1 and k not in di_nuovo.voci
    assert di_nuovo.togli_tutti(k) == 0


def test_marcatori_file_illeggibile_e_tempi_vicini(tmp_path):
    from marcatori import Marcatori

    percorso = tmp_path / "marcatori.json"
    # Forme sbagliate: nessuna fa cadere il programma.
    for contenuto in ("[]", '{"marcatori": {"a|1.000": {"marker": [{"tempo": "1:30", "nome": "M1"}]}}}', "{troncato"):
        percorso.write_text(contenuto, encoding="utf-8")
        archivio = Marcatori(str(percorso))
        archivio.carica()
        assert archivio.errore and archivio.percorso.endswith(".nuovo") and not archivio.voci
    # I marker nuovi vanno nel .nuovo, e la volta dopo si ritrovano.
    archivio.aggiungi("a|1.000", 1.0, r"C:\a.mp3", 1.0)
    assert archivio.modificato
    archivio.salva()
    assert not archivio.modificato
    di_nuovo = Marcatori(str(percorso))
    di_nuovo.carica()
    assert di_nuovo.errore and [m["nome"] for m in di_nuovo.elenco("a|1.000")] == ["M1"]
    # Una voce senza percorsi, scritta a mano, si completa da sola.
    percorso.write_text('{"marcatori": {"b|2.000": {"marker": [{"tempo": 1, "nome": "X"}]}}}', encoding="utf-8")
    sano = Marcatori(str(percorso))
    sano.carica()
    assert not sano.errore
    sano.aggiungi("b|2.000", 1.5, r"C:\b.mp3", 2.0)
    # Due marker a 5,4 millesimi l'uno dall'altro restano due, e si raggiungono.
    sano.aggiungi("c|9.000", 1.0, r"C:\c.mp3", 9.0)
    secondo = sano.aggiungi("c|9.000", 1.0054, r"C:\c.mp3", 9.0)
    assert sano.successivo("c|9.000", 1.0) is secondo and sano.trova("c|9.000", 1.0054) is secondo


def test_nomi_dei_file_e_file_compagni(tmp_path):
    # Rinomina file, 1.67.0.
    assert questo_pc.nome_non_valido("Ballata d'autunno, 1999") is None
    assert questo_pc.nome_non_valido("a/b*c") == "Nel nome di un file non possono stare: barra, asterisco."
    assert questo_pc.nome_non_valido("con") == "con è un nome riservato di Windows."
    assert questo_pc.nome_non_valido("LPT1.bis") == "LPT1.bis è un nome riservato di Windows."
    for nome in ("film.mkv", "film.srt", "film.it.srt", "film.ass", "film.flac", "film.m3u", "filmato.srt", "altro.srt"):
        (tmp_path / nome).write_bytes(b"")
    compagni = questo_pc.file_compagni(str(tmp_path / "film.mkv"))
    assert [os.path.basename(p) for p, _coda in compagni] == ["film.ass", "film.it.srt", "film.srt"]
    assert [coda for _p, coda in compagni] == [".ass", ".it.srt", ".srt"]
    assert "film.m3u" in [os.path.basename(p) for p, _c in questo_pc.file_compagni(str(tmp_path / "film.mkv"), m3u=True)]


def test_schedario_variazioni_e_totali(tmp_path):
    from schedario import Schedario

    s = Schedario(str(tmp_path / "schede.json"))
    with s._lucchetto:
        s._metti("a", {"durata": 10.0})
        s._metti("b", {"durata": None})
        s._metti("a", {"durata": 12.5})
    assert s.totale_delle_durate(["a", "b", "c"]) == (1, 12.5, 3)
    assert s.variazioni() == [(1, "a", None, 10.0), (2, "b", None, None), (3, "a", 10.0, 12.5)]
    assert s.variazioni() == []
    s.rinomina("a", "z")
    assert s.variazioni() == [(4, "a", 12.5, None), (5, "z", None, 12.5)] and s.scheda("z") == {"durata": 12.5}


def test_contatore_e_schedario_cedono_il_passo(tmp_path):
    import time

    from contatore import Contatore

    (tmp_path / "a.mp3").write_bytes(b"")
    contatore = Contatore()
    contatore.cedi.set()
    contatore.chiedi([str(tmp_path)])
    time.sleep(0.3)
    assert contatore.files(str(tmp_path)) is None
    contatore.cedi.clear()
    contatore.aspetta()
    assert contatore.files(str(tmp_path)) == [str(tmp_path / "a.mp3")]


def test_openblas_a_un_filo_prima_di_numpy(monkeypatch):
    # Rilievo R32 della revisione 1 (3.31.33): OpenBLAS, in numpy e in
    # scipy, impegnava un buffer per filo del processore, 1,5 GB sul Gigante
    # con 32 fili, per prodotti fra matrici che MeTeOra non fa. meteora.py lo
    # limita a un filo prima di ogni import, ma chi lo ha gia' deciso
    # nell'ambiente tiene il suo.
    import importlib
    import re
    import sys

    monkeypatch.delenv("OPENBLAS_NUM_THREADS", raising=False)
    sys.modules.pop("meteora", None)
    import meteora

    assert os.environ["OPENBLAS_NUM_THREADS"] == "1"
    monkeypatch.setenv("OPENBLAS_NUM_THREADS", "4")
    importlib.reload(meteora)
    assert os.environ["OPENBLAS_NUM_THREADS"] == "4"
    with open(meteora.__file__, encoding="utf-8") as f:
        sorgente = f.read()
    prima = sorgente[:sorgente.index('os.environ.setdefault("OPENBLAS_NUM_THREADS"')]
    assert set(re.findall(r"^\s*(?:import|from)\s+(\w+)", prima, re.MULTILINE)) <= {"os", "sys"}


def test_songlengths_regge_le_righe_rovinate_e_gli_errori_passeggeri(tmp_path, monkeypatch):
    # Rilievo R75: una riga che non si legge si salta, un errore di lettura
    # non si ricorda, e durate_del_file torna None invece di sollevare.
    documenti = tmp_path / "DOCUMENTS"
    documenti.mkdir()
    sid = tmp_path / "a.sid"
    sid.write_bytes(b"PSID" + bytes(200))
    impronta = songlengths.md5_file(str(sid))
    (documenti / "Songlengths.md5").write_text("[Database]\nffff=3:57(G)\n" + impronta + "=1:02 0:30.5\n", encoding="latin-1")
    assert songlengths.durate_del_file(str(sid)) == [62.0, 30.5]
    rotto = tmp_path / "rotto"
    rotto.mkdir()
    (rotto / "DOCUMENTS").mkdir()
    (rotto / "DOCUMENTS" / "Songlengths.md5").write_text("x=1:00\n", encoding="latin-1")
    altro = rotto / "b.sid"
    altro.write_bytes(b"PSID" + bytes(200))
    vera = songlengths.md5_file
    monkeypatch.setattr(songlengths, "md5_file", lambda _p: (_ for _ in ()).throw(OSError("rete addormentata")))
    assert songlengths.durate_del_file(str(altro)) is None
    monkeypatch.setattr(songlengths, "md5_file", vera)
    assert songlengths.durate_del_file(str(altro)) is None and str(altro) in songlengths._durate_per_file
    lettura = songlengths.leggi_intestazione
    monkeypatch.setattr(songlengths, "leggi_intestazione", lambda _p: (_ for _ in ()).throw(OSError("rete addormentata")))
    assert songlengths.info_del_sid(str(altro)) is None
    monkeypatch.setattr(songlengths, "leggi_intestazione", lettura)
    assert str(altro) not in songlengths._intestazioni


def test_un_file_strano_non_ferma_lo_schedario(tmp_path, monkeypatch):
    # Rilievo R94: un errore che non e' OSError faceva morire il filo, e i
    # file dopo restavano in coda; ora va nel registro e il filo prosegue.
    import time

    import schedario

    vera = schedario.leggi_scheda
    strano, buono = str(tmp_path / "strano.mp3"), str(tmp_path / "buono.mp3")
    for p in (strano, buono):
        with open(p, "wb") as f:
            f.write(b"\0" * 64)

    def leggi(percorso):
        if percorso == strano:
            raise ValueError("invalid literal")
        return vera(percorso)

    monkeypatch.setattr(schedario, "leggi_scheda", leggi)
    s = schedario.Schedario(str(tmp_path / "MeTeOra - Schedario.json"))
    s.chiedi([strano, buono])
    limite = time.monotonic() + 10
    while s.in_attesa() and time.monotonic() < limite:
        time.sleep(0.05)
    assert s.in_attesa() == 0 and s.scheda(buono) is not None and s.scheda(strano) is None
    assert s.leggi_subito(strano) is None


def test_schedario_rilegge_le_schede_senza_durata_una_volta_sola(tmp_path):
    # Rilievo R102, scelta di Gabriele: le schede senza durata e quelle degli
    # AAC si rileggevano a ogni avvio. Con il segno della lettura restano;
    # quelle di prima, senza segno, si rileggono un'ultima volta.
    from schedario import VERSIONE_DEL_FILE, VERSIONE_DELLA_LETTURA, Schedario, leggi_scheda

    vuota = {"dim": 4_000_000, "mod": 1.0, "tag": {}, "sottobrani": None, "durate_sid": None}
    segnata = {**vuota, "letta_v": VERSIONE_DELLA_LETTURA}
    archivio = tmp_path / "schede.json"
    archivio.write_text(json.dumps({"versione": VERSIONE_DEL_FILE, "schede": {
        r"C:\m\muto.opus": {**segnata, "durata": None}, r"C:\m\conto.aac": {**segnata, "durata": 200.0},
        r"C:\m\vecchio.opus": {**vuota, "durata": None}, r"C:\m\vecchio.aac": {**vuota, "durata": 200.0},
        r"C:\m\rotto.opus": {**segnata, "durata": 1.4e12}}}), encoding="utf-8")
    s = Schedario(str(archivio))
    s.carica()
    assert s.scheda(r"C:\m\muto.opus")["durata"] is None and s.scheda(r"C:\m\conto.aac")["durata"] == 200.0
    assert s.scheda(r"C:\m\vecchio.opus") is None and s.scheda(r"C:\m\vecchio.aac") is None and s.scheda(r"C:\m\rotto.opus") is None
    # Una lettura che non trova la durata mette il segno; una che la trova no.
    rotto = tmp_path / "rotto.opus"
    rotto.write_bytes(b"niente di buono")
    assert leggi_scheda(str(rotto)).get("letta_v") == VERSIONE_DELLA_LETTURA
