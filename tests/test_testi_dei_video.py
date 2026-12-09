# MeTeOra, le prove della cartella Testi: i testi del karaoke letti dai video, tenuti per la volta dopo (3.28.0, issue 51).
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).

import datetime
import json
import os

import pytest

import karaoke
import testi_dei_video

URL = "https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=PL123"


def test_la_chiave_del_video():
    for indirizzo in (URL, "https://youtu.be/dQw4w9WgXcQ?t=3", "https://music.youtube.com/watch?v=dQw4w9WgXcQ",
                      "https://www.youtube.com/shorts/dQw4w9WgXcQ", "https://www.youtube.com/watch?feature=share&v=dQw4w9WgXcQ"):
        assert testi_dei_video.chiave(indirizzo) == "youtube-dQw4w9WgXcQ"
    altro = testi_dei_video.chiave("https://vimeo.com/123456")
    assert altro.startswith("sito-") and altro == testi_dei_video.chiave("https://vimeo.com/123456#inizio")
    assert testi_dei_video.chiave("") is None


def test_la_chiave_di_un_file_cambia_col_file(tmp_path):
    video = tmp_path / "Canzone (Karaoke).mp4"
    video.write_bytes(b"x" * 10)
    prima = testi_dei_video.chiave(str(video))
    assert prima.startswith("file-") and prima == testi_dei_video.chiave(str(video))
    video.write_bytes(b"x" * 20)
    assert testi_dei_video.chiave(str(video)) != prima
    assert testi_dei_video.chiave(str(tmp_path / "manca.mp4")) is None


def test_salva_unisce_e_diventa_karaoke():
    assert testi_dei_video.voce(URL) is None and karaoke.cerca(URL) == (None, [])
    esito = testi_dei_video.salva(URL, "Rick - Song (Karaoke)", 200.0, [(12.4, ["Riga uno", "Riga due"]), (20.0, ["Riga tre"])], [(10.0, 60.0)],
                                  "Rick - Song")
    assert esito == {"righe": 3, "nuovo": True, "completato": False}
    voce = testi_dei_video.voce(URL)
    assert voce == {"coperti": [(10.0, 60.0)], "durata": 200.0, "righe": 3, "archivio": "Rick - Song", "completo": False}
    fonte, righe = karaoke.cerca(URL)
    assert fonte == "video" and karaoke.titolo(fonte) == "Testo del karaoke, dal video"
    assert [(r.inizio, r.testo, r.strofa) for r in righe] == [(12.4, "Riga uno", True), (12.4, "Riga due", False), (20.0, "Riga tre", True)]
    # Le due righe comparse insieme sono un blocco solo della traccia.
    assert karaoke.blocchi(righe)[0] == (12.4, 20.0, "Riga uno\nRiga due")
    # Un altro ascolto: i tratti nuovi si uniscono, il gruppo gia' salvato non si ripete.
    assert testi_dei_video.salva(URL, "Rick - Song (Karaoke)", 0, [(12.5, ["Riga uno", "Riga due"]), (150.0, ["Riga quattro"])],
                                 [(0.0, 10.0), (60.0, 200.0)]) == {"righe": 4, "nuovo": False, "completato": True}
    # Gia' completo, un altro salvataggio non lo completa di nuovo.
    assert testi_dei_video.salva(URL, "Rick - Song (Karaoke)", 0, [(180.0, ["Riga cinque"])], [(0.0, 200.0)])["completato"] is False
    voce = testi_dei_video.voce(URL)
    assert voce["coperti"] == [(0.0, 200.0)] and voce["completo"] and voce["durata"] == 200.0 and voce["archivio"] == "Rick - Song"
    assert testi_dei_video.salva(URL, "x", 1, [], []) is None
    # La durata vera, se chi chiama la sa, vale al posto di quella dell'indice
    # (3.31.5, rilievo R5): fino alla 3.31.4 li' poteva finire la durata del
    # brano seguente, e un testo letto a meta' risultava completo.
    lungo = testi_dei_video.voce(URL, 400.0)
    assert lungo["durata"] == 400.0 and not lungo["completo"] and lungo["coperti"] == [(0.0, 200.0)]
    assert testi_dei_video.voce(URL, 205.0)["completo"] and testi_dei_video.voce(URL, None)["durata"] == 200.0 and testi_dei_video.voce(URL, 0)["completo"]


def test_un_gruppo_completato_sostituisce_quello_salvato_a_meta():
    # 3.28.3: un salvataggio a meta' lettura puo' avere solo un pezzo della
    # strofa; quello dopo, con la strofa intera, lo sostituisce.
    testi_dei_video.salva(URL, "Torn", 100.0, [(33.0, ["I adored"])], [(0.0, 34.0)])
    testi_dei_video.salva(URL, "Torn", 100.0, [(33.0, ["He showed me", "I adored"]), (42.1, ["Altro"])], [(0.0, 43.0)])
    assert [(r.inizio, r.testo) for r in testi_dei_video.righe(URL)] == [(33.0, "He showed me"), (33.0, "I adored"), (42.1, "Altro")]


def test_la_pulizia_dopo_un_anno(tmp_path):
    testi_dei_video.salva(URL, "Vecchio", 100.0, [(5.0, ["Riga"])], [(0.0, 100.0)])
    nuovo = "https://www.youtube.com/watch?v=abcdefghijk"
    testi_dei_video.salva(nuovo, "Nuovo", 100.0, [(5.0, ["Riga"])], [(0.0, 100.0)])
    cartella = testi_dei_video.cartella()
    indice = os.path.join(cartella, testi_dei_video.INDICE)
    with open(indice, encoding="utf-8") as f:
        dati = json.load(f)
    dati["testi"]["youtube-dQw4w9WgXcQ"]["ascoltato"] = "2025-11-01"
    with open(indice, "w", encoding="utf-8") as f:
        json.dump(dati, f)
    # Un file dei testi che l'indice non conosce si toglie; gli altri file restano.
    with open(os.path.join(cartella, "youtube-zzzzzzzzzzz.lrc"), "w", encoding="utf-8") as f:
        f.write("[00:01.00]x\n")
    with open(os.path.join(cartella, "nota.txt"), "w", encoding="utf-8") as f:
        f.write("mia")
    assert testi_dei_video.pulisci(datetime.date(2026, 11, 19)) == 2
    assert testi_dei_video.voce(URL) is None and testi_dei_video.voce(nuovo) is not None
    assert sorted(os.listdir(cartella)) == ["Testi.json", "nota.txt", "youtube-abcdefghijk.lrc"]


def test_ascoltato_rinfresca_la_data():
    testi_dei_video.salva(URL, "Titolo", 100.0, [(5.0, ["Riga"])], [(0.0, 50.0)])
    indice = os.path.join(testi_dei_video.cartella(), testi_dei_video.INDICE)
    with open(indice, encoding="utf-8") as f:
        dati = json.load(f)
    dati["testi"]["youtube-dQw4w9WgXcQ"]["ascoltato"] = "2020-01-01"
    with open(indice, "w", encoding="utf-8") as f:
        json.dump(dati, f)
    assert [r.testo for r in testi_dei_video.righe(URL)] == ["Riga"]
    with open(indice, encoding="utf-8") as f:
        assert json.load(f)["testi"]["youtube-dQw4w9WgXcQ"]["ascoltato"] == datetime.date.today().isoformat()


def test_una_cartella_che_non_si_scrive_non_solleva(monkeypatch, tmp_path):
    def rifiuta(*_dati, **_nomi):
        raise PermissionError("negato")

    monkeypatch.setattr(testi_dei_video.os, "makedirs", rifiuta)
    assert testi_dei_video.salva(URL, "Titolo", 100.0, [(5.0, ["Riga"])], [(0.0, 50.0)]) is None
    assert testi_dei_video.pulisci() == 0


@pytest.mark.parametrize(("tratti", "unione"), [([(5, 9), (0, 4.8)], [(0, 9)]), ([(0, 2), (3, 4)], [(0, 2), (3, 4)]), ([(1, 1)], [(1, 1)])])
def test_i_tratti_uniti(tratti, unione):
    assert testi_dei_video.unisci(tratti) == [tuple(map(float, t)) for t in unione]
    assert testi_dei_video.coperto(unione, 1) and not testi_dei_video.coperto(unione, 10)


def test_un_indice_rovinato_non_fa_sollevare_nessuno():
    # Rilievo R106: i valori dell'indice si usavano senza guardarne il tipo.
    testi_dei_video.salva(URL, "Caruso", 200.0, [(1.0, ["Qui dove il mare luccica"])], [(0.0, 50.0)])
    nome = testi_dei_video.chiave(URL)
    percorso = os.path.join(testi_dei_video.cartella(), testi_dei_video.INDICE)
    with open(percorso, encoding="utf-8") as f:
        indice = json.load(f)
    indice["testi"][nome].update({"durata": "lunga", "righe": "tante", "coperti": [[1], ["a", "b"], [10, 5], [0, 20]], "ascoltato": 5,
        "archivio": ["x"]})
    indice["testi"]["youtube-AAAAAAAAAAA"] = "non un dizionario"
    with open(percorso, "w", encoding="utf-8") as f:
        json.dump(indice, f)
    voce = testi_dei_video.voce(URL)
    assert voce["coperti"] == [(0.0, 20.0)] and voce["durata"] == 0.0 and voce["righe"] == 0 and voce["archivio"] == ""
    testi_dei_video.ascoltato(URL)
    assert testi_dei_video.salva(URL, "Caruso", 200.0, [(60.0, ["Ti voglio bene assai"])], [(50.0, 70.0)])["righe"] == 2
    assert testi_dei_video.pulisci() == 0
    with open(percorso, encoding="utf-8") as f:
        assert "youtube-AAAAAAAAAAA" not in json.load(f)["testi"]


def test_cambiando_cartella_i_testi_passano_nella_nuova(tmp_path):
    # Rilievo R116: la cartella Testi nuova partiva vuota, e i testi letti
    # restavano nella vecchia. Ora passano; con due testi dello stesso video,
    # resta il piu' completo.
    altro = "https://www.youtube.com/watch?v=aaaaaaaaaaa"
    terzo = "https://www.youtube.com/watch?v=bbbbbbbbbbb"
    testi_dei_video.salva(URL, "Uno", 200.0, [(12.0, ["Vecchia"])], [(10.0, 60.0)])
    testi_dei_video.salva(altro, "Due", 200.0, [(12.0, ["Poca"])], [(10.0, 20.0)])
    testi_dei_video.salva(terzo, "Tre", 200.0, [(12.0, ["Corta"])], [(10.0, 20.0)])
    vecchia = testi_dei_video.cartella()
    nuova_base = tmp_path / "Altrove"
    # La nuova ha gia' i suoi: per altro un testo piu' completo, per terzo
    # uno meno completo.
    testi_dei_video.imposta_la_cartella(str(nuova_base))
    testi_dei_video.salva(altro, "Due", 200.0, [(12.0, ["Tanta"])], [(10.0, 150.0)])
    testi_dei_video.salva(terzo, "Tre", 200.0, [(12.0, ["Cortissima"])], [(10.0, 12.0)])
    testi_dei_video.imposta_la_cartella(os.path.dirname(vecchia))
    assert testi_dei_video.cambia_la_cartella(str(nuova_base)) == 2
    assert testi_dei_video.cartella() == str(nuova_base / "Testi")
    assert [r.testo for r in testi_dei_video.righe(URL)] == ["Vecchia"]
    assert [r.testo for r in testi_dei_video.righe(altro)] == ["Tanta"]
    assert [r.testo for r in testi_dei_video.righe(terzo)] == ["Corta"]
    assert not os.path.exists(vecchia)
    # Tornare alla stessa cartella non fa niente.
    assert testi_dei_video.cambia_la_cartella(str(nuova_base)) == 0


def test_se_la_nuova_non_si_scrive_la_vecchia_resta(tmp_path, monkeypatch):
    testi_dei_video.salva(URL, "Uno", 200.0, [(12.0, ["Riga"])], [(10.0, 60.0)])
    vecchia = testi_dei_video.cartella()

    def rifiuta(*_argomenti, **_opzioni):
        raise PermissionError("negato")

    vera = testi_dei_video.salvataggio.scrivi_testo
    monkeypatch.setattr(testi_dei_video.salvataggio, "scrivi_testo", rifiuta)
    assert testi_dei_video.cambia_la_cartella(str(tmp_path / "Altrove")) == 0
    monkeypatch.setattr(testi_dei_video.salvataggio, "scrivi_testo", vera)
    testi_dei_video.imposta_la_cartella(os.path.dirname(vecchia))
    assert [r.testo for r in testi_dei_video.righe(URL)] == ["Riga"]
