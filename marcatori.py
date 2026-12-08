# MeTeOra, i marker: punti con un nome dentro un brano, salvati in un file JSON.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 01/10/2026: nasce con la 1.39.0, tappa 3, issue 12 e 14. Nella 1.51.0 l'elenco di tutti i marker, Cancella tutto, l'esportazione e l'importazione. Nella 1.67.0 i marker seguono un file rinominato. Nella 1.104.0 si tolgono i percorsi dei file spariti, e le voci che restano senza, se lo schedario non conosce una copia del file altrove. Nella 3.0.0 i testi passano da lingua.py, per le traduzioni. Nella 3.31.40 solo le cifre da 0 a 9 nei nomi automatici.

"""I marker dei brani.

Un marker sta con il file, non con il percorso: due copie identiche dello
stesso file, in posti diversi, hanno gli stessi marker (decisione di Gabriele
del 1 ottobre 2026). Il file si riconosce dal nome e dalla durata al
millesimo, che per due copie identiche e' la stessa; per i SID conta anche il
sottobrano. Per i file di cui la durata non si conosce vale il percorso.
I nomi automatici sono M1, M2, M3 e cosi' via, per file. Due marker non stanno
mai piu' vicini della tolleranza: in quel caso sono lo stesso marker.

Dalla 1.51.0 la finestra dei marcatori li elenca tutti insieme, raggruppati
per provenienza (tutti), e li cancella tutti (cancella_tutto). I marker
scelti si esportano in un file JSON con il nome, la durata e il sottobrano
dei file ma senza percorsi; chi lo importa, anche su un altro computer, li
ritrova sulle sue copie degli stessi file, perche' la chiave e' fatta solo
di quelle tre cose. I marker dei file senza durata non si esportano: la
loro chiave e' il percorso, che altrove non vale.
"""

import json
import math
import os

from lingua import _

# Entro questa distanza la posizione e' quella di un marker: il motore, in
# pausa, torna sul tempo chiesto entro pochi centomillesimi di secondo.
TOLLERANZA = 0.005
# Il file di esportazione si riconosce da questi due valori, in testa.
FORMATO_DELL_ESPORTAZIONE = "MeTeOra - Marcatori"
VERSIONE_DELL_ESPORTAZIONE = 1
# Dieci miliardi di secondi, oltre trecento anni: una durata o un tempo piu'
# lunghi non sono di nessun file, ma di un file di esportazione rovinato o
# ritoccato male. Un tempo come 1e306 passerebbe come numero finito, ma poi la
# finestra dei marcatori e la plancia non riuscirebbero piu' a scriverlo. Il
# tetto e' cosi' alto perche' i file veri dichiarano durate enormi: un WAV
# non chiuso, a 8000 Hz e 8 bit, ne dichiara 149 ore, e T ci mette i marker.
# Vale all'andata e al ritorno, perche' MeTeOra non rifiuti i file che scrive.
TETTO_DEI_SECONDI = 10_000_000_000
# Entro questa differenza due durate sono quelle dello stesso file: mezzo
# millesimo, come l'arrotondamento della chiave. Vale per Rinomina file e per
# le copie che salvano una voce nella pulizia all'avvio (1.104.0).
TOLLERANZA_DELLA_DURATA = 0.0005


def chiave(percorso, durata, sottobrano=None):
    """La chiave dei marker di un file, o di un suo sottobrano."""
    base = f"{os.path.basename(percorso).casefold()}|{durata:.3f}" if durata else f"percorso|{os.path.normcase(os.path.abspath(percorso))}"
    return f"{base}|{sottobrano}" if sottobrano else base


def _numero(valore):
    """Il valore come float se e' un numero finito, altrimenti None: un
    booleano, un testo o un infinito non sono numeri."""
    if isinstance(valore, bool) or not isinstance(valore, (int, float)):
        return None
    try:
        numero = float(valore)
    except OverflowError:
        return None
    return numero if math.isfinite(numero) else None


def _durata_valida(durata):
    """La durata come float se puo' fare da chiave, cioe' se e' un numero
    maggiore di zero, altrimenti None."""
    numero = _numero(durata)
    return numero if numero is not None and numero > 0 else None


def _norm(percorso):
    """Il percorso come si confronta, come nella chiave: assoluto e, su
    Windows, con le maiuscole e le barre di sistema (1.104.0)."""
    return os.path.normcase(os.path.abspath(percorso))


def _percorso_della_chiave(k):
    """Il percorso scritto in una chiave 'percorso|', o None per le chiavi
    fatte di nome e durata (1.104.0)."""
    parti = k.split("|")
    return parti[1] if parti[0] == "percorso" and len(parti) > 1 and parti[1] else None


def _nome_del_file(k, voce):
    """Il nome del file di una voce. Una voce scritta a mano senza nome lo
    prende dal primo percorso o, senza percorsi, dalla chiave."""
    if voce.get("file"):
        return str(voce["file"])
    percorsi = voce.get("percorsi") or []
    if percorsi:
        return os.path.basename(str(percorsi[0]))
    parti = k.split("|")
    return os.path.basename(parti[1]) if parti[0] == "percorso" and len(parti) > 1 else parti[0]


def _ordine(k, voce):
    """Dove sta una voce nell'elenco di tutti i marker: prima quelle con un
    percorso conosciuto, per cartella del primo percorso (confrontata pezzo
    per pezzo, cosi' le sottocartelle vengono subito dopo la loro), poi per
    nome del file e per sottobrano. La chiave, in fondo, tiene separati i
    marker di due voci che resterebbero pari, come lo stesso file con due
    durate diverse."""
    percorsi = voce.get("percorsi") or []
    cartella = tuple(os.path.normcase(os.path.dirname(str(percorsi[0]))).casefold().split(os.sep)) if percorsi else ()
    sottobrano = voce.get("sottobrano")
    return (not percorsi, cartella, _nome_del_file(k, voce).casefold(), sottobrano if isinstance(sottobrano, int) else 0, k)


def indice_delle_copie(schede, mancanti, norm=_norm):
    """La funzione altre_copie di Marcatori.togli_i_mancanti (1.104.0).
    schede e' il dizionario percorso -> scheda dello schedario, una copia
    come quella di Schedario.istantanea(), e mancanti l'insieme dei file
    spariti, gia' normalizzati con norm. altre_copie(nome, durata,
    sottobrano) da' i percorsi delle schede di quel nome, confrontato in
    casefold, che non mancano e hanno la stessa durata entro
    TOLLERANZA_DELLA_DURATA: per un sottobrano quella in durate_sid. L'indice
    per nome si fa subito, cosi' il giro sulle centomila schede lo paga il
    filo che chiama, come quello della pulizia; norm si calcola dopo, solo
    per le schede con il nome e la durata giusti."""
    indice = {}
    for percorso, scheda in schede.items():
        indice.setdefault(os.path.basename(percorso).casefold(), []).append((percorso, scheda))

    def altre_copie(nome, durata, sottobrano=None):
        copie = []
        for percorso, scheda in indice.get(str(nome).casefold(), ()):
            if not isinstance(scheda, dict):
                continue
            if sottobrano:
                durate = scheda.get("durate_sid")
                sua = durate[sottobrano - 1] if isinstance(durate, list) and 0 < sottobrano <= len(durate) else None
            else:
                sua = scheda.get("durata")
            sua = _durata_valida(sua)
            if sua is not None and abs(sua - durata) < TOLLERANZA_DELLA_DURATA and norm(percorso) not in mancanti:
                copie.append(percorso)
        return copie

    return altre_copie


def _copie_vive(k, voce, mancanti, altre_copie):
    """I percorsi delle copie vive del file di una voce 'nome|durata', come
    li da' altre_copie, senza i mancanti e senza doppioni. Nome e sottobrano
    vengono dalla chiave, che e' l'identita' del file; la durata dalla voce,
    piu' precisa della chiave, o dalla chiave se la voce non l'ha (1.104.0)."""
    parti = k.split("|")
    durata = _durata_valida(voce.get("durata"))
    if durata is None and len(parti) > 1:
        try:
            durata = _durata_valida(float(parti[1]))
        except ValueError:
            durata = None
    if durata is None:
        return []
    sottobrano = int(parti[2]) if len(parti) > 2 and parti[2].isdecimal() else None
    copie, viste = [], set()
    for percorso in altre_copie(parti[0], durata, sottobrano) or []:
        percorso = str(percorso)
        forma = _norm(percorso)
        if forma not in mancanti and forma not in viste:
            viste.add(forma)
            copie.append(percorso)
    return copie


class Marcatori:
    def __init__(self, percorso):
        self.percorso = percorso
        # chiave -> {"file", "durata", "sottobrano", "percorsi", "marker": [{"tempo", "nome"}]}
        self.voci = {}
        self._nomi = set()
        # Vero se ci sono cambiamenti non ancora scritti nel file.
        self.modificato = False
        # Perche' il file non si e' letto, se non si e' letto.
        self.errore = None
        # Quante voci l'ultima togli_i_mancanti ha salvato con le altre copie
        # del file (1.104.0).
        self.voci_salvate = 0

    def carica(self):
        """Legge il file. Un file che non si legge non si sovrascrive: i
        marker nuovi vanno accanto, con .nuovo, e alla volta dopo, se il file
        e' ancora illeggibile, si riparte da quello."""
        try:
            self._leggi(self.percorso)
        except (OSError, ValueError, TypeError, AttributeError, KeyError) as e:
            self.errore = str(e) or type(e).__name__
            self.voci, self._nomi = {}, set()
            self.percorso += ".nuovo"
            try:
                self._leggi(self.percorso)
            except (OSError, ValueError, TypeError, AttributeError, KeyError):
                self.voci, self._nomi = {}, set()

    def _leggi(self, percorso):
        if not os.path.isfile(percorso):
            return
        with open(percorso, encoding="utf-8") as f:
            dati = json.load(f)
        for k, voce in dict(dati.get("marcatori") or {}).items():
            elenco = sorted(({"tempo": float(m["tempo"]), "nome": str(m["nome"])} for m in voce.get("marker", [])), key=lambda m: m["tempo"])
            if not elenco:
                continue
            voce["marker"] = elenco
            voce.setdefault("file", "")
            voce.setdefault("percorsi", [])
            self.voci[str(k)] = voce
            self._nomi.add(str(voce["file"]).casefold())

    def salva(self):
        provvisorio = self.percorso + ".tmp"
        with open(provvisorio, "w", encoding="utf-8") as f:
            json.dump({"versione": 1, "marcatori": self.voci}, f, ensure_ascii=False, indent=1)
        os.replace(provvisorio, self.percorso)
        self.modificato = False

    def forse(self, percorso):
        """Vero se qualche file con questo nome ha dei marker: un controllo
        veloce, prima di calcolare la chiave."""
        return os.path.basename(percorso).casefold() in self._nomi

    def elenco(self, k):
        """I marker della chiave, in ordine di tempo."""
        voce = self.voci.get(k)
        return list(voce["marker"]) if voce else []

    def trova(self, k, tempo):
        """Il marker che sta sul tempo, entro la tolleranza, o None."""
        return next((m for m in self.elenco(k) if abs(m["tempo"] - tempo) <= TOLLERANZA), None)

    def aggiungi(self, k, tempo, percorso, durata=None, sottobrano=None):
        """Un marker nuovo sul tempo, con il primo nome automatico libero dopo
        il piu' alto, e lo restituisce. Il tempo resta quello vero, senza
        arrotondarlo: arrotondato potrebbe finire dentro la tolleranza di
        un marker vicino."""
        voce = self.voci.setdefault(k, {"file": os.path.basename(percorso), "durata": durata, "sottobrano": sottobrano, "percorsi": [], "marker": []})
        if percorso not in voce["percorsi"]:
            voce["percorsi"].append(percorso)
        numeri = [int(m["nome"][1:]) for m in voce["marker"] if m["nome"][:1] == "M" and m["nome"][1:].isascii() and m["nome"][1:].isdigit()]
        marker = {"tempo": float(tempo), "nome": f"M{max(numeri, default=0) + 1}"}
        voce["marker"].append(marker)
        voce["marker"].sort(key=lambda m: m["tempo"])
        self._nomi.add(voce["file"].casefold())
        self.modificato = True
        return marker

    def rinomina_file(self, vecchio, nuovo, durate=()):
        """Un file rinominato sul disco: i suoi marker passano al nome nuovo.
        Sono suoi le voci che hanno il suo percorso, e quelle importate,
        senza percorsi, con il suo nome e una delle sue durate. Se la voce
        ha anche altri percorsi, copie con il nome vecchio che restano, i
        marker si copiano invece di spostarsi; se il nome nuovo ha gia' dei
        marker, si uniscono. Torna le chiavi nuove (1.67.0)."""
        stesso = os.path.normcase(os.path.abspath(vecchio))
        nome = os.path.basename(vecchio).casefold()
        nuove = []
        for k, voce in list(self.voci.items()):
            percorsi = [str(p) for p in voce.get("percorsi") or []]
            suoi = [p for p in percorsi if os.path.normcase(os.path.abspath(p)) == stesso]
            durata = _durata_valida(voce.get("durata"))
            importata = (not percorsi and _nome_del_file(k, voce).casefold() == nome and durata is not None
                and any(d and abs(durata - d) < TOLLERANZA_DELLA_DURATA for d in durate))
            if not suoi and not importata:
                continue
            altri = [p for p in percorsi if p not in suoi]
            sottobrano = voce.get("sottobrano")
            nuova = chiave(nuovo, None if k.startswith("percorso|") else durata, sottobrano if isinstance(sottobrano, int) else None)
            marker = [dict(m) for m in voce["marker"]]
            if altri:
                voce["percorsi"] = altri
            else:
                del self.voci[k]
            gia = self.voci.get(nuova)
            if gia is None:
                self.voci[nuova] = {**voce, "file": os.path.basename(nuovo), "percorsi": [nuovo], "marker": marker}
            else:
                for m in marker:
                    if not any(abs(e["tempo"] - m["tempo"]) <= TOLLERANZA for e in gia["marker"]):
                        gia["marker"].append(m)
                gia["marker"].sort(key=lambda m: m["tempo"])
                if nuovo not in gia["percorsi"]:
                    gia["percorsi"].append(nuovo)
            nuove.append(nuova)
        if nuove:
            self._nomi = {_nome_del_file(k, v).casefold() for k, v in self.voci.items()}
            self.modificato = True
        return nuove

    def percorsi_noti(self):
        """I percorsi da controllare per la pulizia all'avvio: tutti quelli
        delle voci, cosi' come sono scritti, e per le voci 'percorso|' senza
        percorsi quello della chiave. Le voci importate, senza percorsi,
        non ne danno nessuno (1.104.0)."""
        noti = set()
        for k, voce in self.voci.items():
            percorsi = [str(p) for p in voce.get("percorsi") or []]
            dalla_chiave = _percorso_della_chiave(k)
            if percorsi:
                noti.update(percorsi)
            elif dalla_chiave:
                noti.add(dalla_chiave)
        return noti

    def togli_i_mancanti(self, mancanti, altre_copie=None):
        """La pulizia all'avvio: i file mancanti, un insieme di percorsi gia'
        normalizzati con normcase e abspath, escono dalle voci. Una voce che
        resta senza percorsi si cancella con i suoi marker, e cosi' una voce
        'percorso|' il cui file manca; le voci importate, senza percorsi da
        controllare, restano (Gabriele, 19 ottobre 2026: togli tutto).
        Un percorso entra nella voce solo con T e con Rinomina file: una
        cartella spostata con Esplora risorse lascia la voce con i percorsi
        vecchi, anche se le copie del file sono altrove. Per questo una voce
        'nome|durata' rimasta senza percorsi, prima di cancellarsi, chiede ad
        altre_copie, se c'e', le copie vive conosciute: altre_copie(nome del
        file in casefold, durata, sottobrano) da' i loro percorsi, come la
        funzione di indice_delle_copie. Se ne trova, i loro percorsi prendono
        il posto di quelli spariti e la voce resta con i suoi marker; quante
        voci si salvano cosi' lo dice voci_salvate.
        Restituisce (voci tolte, marker tolti, chiavi toccate); le chiavi
        toccate, in ordine e senza doppioni, sono quelle delle voci
        cancellate, salvate o a cui si e' tolto un percorso. Non salva: salva
        chi chiama (1.104.0)."""
        self.voci_salvate = 0
        if not mancanti:
            return 0, 0, []
        voci_tolte, marker_tolti, toccate = 0, 0, []
        for k, voce in list(self.voci.items()):
            percorsi = [str(p) for p in voce.get("percorsi") or []]
            restano = [p for p in percorsi if _norm(p) not in mancanti]
            dalla_chiave = _percorso_della_chiave(k)
            if percorsi and not restano and not dalla_chiave and altre_copie is not None:
                copie = _copie_vive(k, voce, mancanti, altre_copie)
                if copie:
                    voce["percorsi"] = copie
                    self.voci_salvate += 1
                    toccate.append(k)
                    continue
            if (percorsi and not restano) or (dalla_chiave and _norm(dalla_chiave) in mancanti):
                del self.voci[k]
                voci_tolte += 1
                marker_tolti += len(voce.get("marker") or [])
                toccate.append(k)
            elif len(restano) < len(percorsi):
                voce["percorsi"] = restano
                toccate.append(k)
        if toccate:
            self._nomi = {_nome_del_file(k, v).casefold() for k, v in self.voci.items()}
            self.modificato = True
        return voci_tolte, marker_tolti, toccate

    def rinomina(self, k, marker, nome):
        for m in self.voci.get(k, {}).get("marker", []):
            if m is marker or (m["tempo"] == marker["tempo"] and m["nome"] == marker["nome"]):
                m["nome"] = nome
                self.modificato = True
                return True
        return False

    def _tieni(self, k, condizione):
        """Tiene i marker per cui condizione e' vera e torna quanti ne ha tolti."""
        voce = self.voci.get(k)
        if not voce:
            return 0
        prima = len(voce["marker"])
        voce["marker"] = [m for m in voce["marker"] if condizione(m)]
        if not voce["marker"]:
            del self.voci[k]
        tolti = prima - len(voce["marker"])
        if tolti:
            self.modificato = True
        return tolti

    def togli(self, k, marker):
        return self._tieni(k, lambda m: not (m["tempo"] == marker["tempo"] and m["nome"] == marker["nome"]))

    def togli_prima(self, k, tempo):
        """Toglie i marker prima del tempo; quello che sta sul tempo resta
        (Gabriele, collaudo della 1.39.1)."""
        return self._tieni(k, lambda m: m["tempo"] >= tempo - TOLLERANZA)

    def togli_dopo(self, k, tempo):
        """Toglie i marker dopo il tempo; quello che sta sul tempo resta."""
        return self._tieni(k, lambda m: m["tempo"] <= tempo + TOLLERANZA)

    def togli_tutti(self, k):
        return self._tieni(k, lambda _m: False)

    def precedente(self, k, tempo, margine=TOLLERANZA):
        """L'ultimo marker prima del tempo meno il margine, o None. Mentre il
        brano suona il margine e' piu' largo: appena saltati su un marker si
        e' gia' un po' oltre, e il precedente e' quello prima."""
        prima = [m for m in self.elenco(k) if m["tempo"] < tempo - margine]
        return prima[-1] if prima else None

    def successivo(self, k, tempo):
        """Il primo marker dopo il tempo, o None."""
        return next((m for m in self.elenco(k) if m["tempo"] > tempo + TOLLERANZA), None)

    # La finestra dei marcatori.

    def tutti(self):
        """Tutti i marker, come (chiave, voce, marker), raggruppati per
        provenienza: per cartella del primo percorso conosciuto (le voci
        senza percorso in fondo), poi per nome del file, sottobrano e tempo.
        Voci e marker sono quelli dell'archivio, non copie, cosi' rinomina e
        togli li ritrovano."""
        return [(k, voce, m) for k, voce in sorted(self.voci.items(), key=lambda kv: _ordine(*kv)) for m in sorted(voce["marker"], key=lambda m: m["tempo"])]

    def cancella_tutto(self):
        """Toglie tutti i marker di tutti i file e restituisce quanti erano."""
        tolti = sum(len(voce["marker"]) for voce in self.voci.values())
        self.voci.clear()
        # Qui l'insieme dei nomi si puo' svuotare: non resta nessun marker.
        self._nomi.clear()
        if tolti:
            self.modificato = True
        return tolti

    # L'esportazione e l'importazione.

    def esporta(self, scelti):
        """I marker scelti, una lista di (chiave, marker), pronti per il file
        di esportazione: restituisce (dati, saltati). I dati hanno una voce
        per chiave, con nome del file, durata e sottobrano ma senza
        percorsi, e i marker in ordine di tempo. saltati dice quanti marker
        scelti non si esportano perche' il loro file non ha una durata (la
        loro chiave e' il percorso), o perche' durata o tempo passano il
        tetto che leggi_esportazione rifiuterebbe. Un marker scelto due volte
        conta una volta; le chiavi che l'archivio non ha si ignorano."""
        uscite, visti, saltati = {}, set(), 0
        for k, marker in scelti:
            voce = self.voci.get(k)
            tempo, nome = float(marker["tempo"]), str(marker["nome"])
            if voce is None or (k, tempo, nome) in visti:
                continue
            visti.add((k, tempo, nome))
            durata = _durata_valida(voce.get("durata"))
            if durata is None or durata > TETTO_DEI_SECONDI or tempo > TETTO_DEI_SECONDI:
                saltati += 1
                continue
            uscita = uscite.setdefault(k, {"file": _nome_del_file(k, voce), "durata": durata, "sottobrano": voce.get("sottobrano") or None, "marker": []})
            uscita["marker"].append({"tempo": tempo, "nome": nome})
        for uscita in uscite.values():
            uscita["marker"].sort(key=lambda m: m["tempo"])
        dati = {"formato": FORMATO_DELL_ESPORTAZIONE, "versione": VERSIONE_DELL_ESPORTAZIONE, "marcatori": list(uscite.values())}
        return dati, saltati

    @staticmethod
    def scrivi_esportazione(dati, percorso):
        """Scrive i dati di esporta nel file, come salva: prima in .tmp, poi
        al suo posto. Un OSError lo intercetta chi chiama."""
        percorso = os.fspath(percorso)
        provvisorio = percorso + ".tmp"
        with open(provvisorio, "w", encoding="utf-8") as f:
            json.dump(dati, f, ensure_ascii=False, indent=1)
        os.replace(provvisorio, percorso)

    @staticmethod
    def leggi_esportazione(percorso):
        """Legge un file di esportazione e restituisce le sue voci, ognuna
        {"file", "durata", "sottobrano", "marker": [{"tempo", "nome"}]}, con
        il nome del file senza cartella e i nomi dei marker su una riga.
        Una durata che manca resta None: la voce la salta importa. Se il
        file non si legge, o non e' un'esportazione dei marcatori di
        MeTeOra, o e' rovinata, per esempio con una durata o un tempo oltre
        il tetto dei trecento anni, solleva ValueError con una frase per l'utente;
        nient'altro. Un marker oltre la durata della sua voce si accetta:
        la durata viene dall'intestazione del file, e un file unito o con
        l'intestazione sbagliata suona oltre, e T ci mette i marker."""
        percorso = os.fspath(percorso)
        nome = os.path.basename(percorso)
        try:
            # utf-8-sig: un file ritoccato a mano puo' avere il BOM in testa.
            with open(percorso, encoding="utf-8-sig") as f:
                dati = json.load(f)
        except OSError as e:
            # Traduttori: {motivo} e' il perche' che dice Windows.
            raise ValueError(_("Non riesco a leggere {nome}: {motivo}.").format(nome=nome, motivo=e.strerror or e)) from e
        except (ValueError, RecursionError) as e:
            # JSON rotto, o un testo che non e' UTF-8.
            raise ValueError(_("{nome} non è un'esportazione dei marcatori di MeTeOra: non è un file JSON.").format(nome=nome)) from e
        if not isinstance(dati, dict) or dati.get("formato") != FORMATO_DELL_ESPORTAZIONE:
            raise ValueError(_("{nome} non è un'esportazione dei marcatori di MeTeOra.").format(nome=nome))
        versione = dati.get("versione")
        if isinstance(versione, bool) or versione != VERSIONE_DELL_ESPORTAZIONE:
            raise ValueError(_("{nome} è un'esportazione dei marcatori in un formato che questa versione di MeTeOra non sa leggere.").format(nome=nome))

        def rotta(perche):
            # Traduttori: {motivo} dice cosa non va nel file, come «la voce 3 non ha il nome del file».
            return ValueError(_("{nome} è un'esportazione dei marcatori di MeTeOra, ma è rovinata: {motivo}.").format(nome=nome, motivo=perche))

        elenco = dati.get("marcatori")
        if not isinstance(elenco, list):
            raise rotta(_("manca l'elenco dei marcatori"))
        voci = []
        for i, voce in enumerate(elenco, 1):
            if not isinstance(voce, dict):
                # Traduttori: {voce} e' il numero della voce nel file, contato da 1.
                raise rotta(_("la voce {voce} non è una voce").format(voce=i))
            file = voce.get("file")
            file = os.path.basename(file).strip() if isinstance(file, str) else ""
            if not file:
                raise rotta(_("la voce {voce} non ha il nome del file").format(voce=i))
            durata = voce.get("durata")
            if durata is not None and _numero(durata) is None:
                # Traduttori: {voce} e' il numero della voce nel file, contato da 1; {file} il nome del file della voce.
                raise rotta(_("la voce {voce}, {file}, non ha una durata che sia un numero").format(voce=i, file=file))
            if durata is not None and _numero(durata) > TETTO_DEI_SECONDI:
                raise rotta(_("la voce {voce}, {file}, ha una durata impossibile, di oltre trecento anni").format(voce=i, file=file))
            sottobrano = voce.get("sottobrano")
            if sottobrano is not None and (isinstance(sottobrano, bool) or not isinstance(sottobrano, int) or sottobrano < 0):
                raise rotta(_("la voce {voce}, {file}, ha un sottobrano che non è un numero").format(voce=i, file=file))
            marker = voce.get("marker")
            if not isinstance(marker, list):
                raise rotta(_("la voce {voce}, {file}, non ha l'elenco dei marker").format(voce=i, file=file))
            letti = []
            for j, m in enumerate(marker, 1):
                tempo = _numero(m.get("tempo")) if isinstance(m, dict) else None
                if tempo is None or tempo < 0:
                    # Traduttori: {marker} e' il numero del marker nella sua voce, {voce} il numero della voce nel file, contati da 1.
                    raise rotta(_("il marker {marker} della voce {voce}, {file}, non ha un tempo valido").format(marker=j, voce=i, file=file))
                if tempo > TETTO_DEI_SECONDI:
                    raise rotta(_("il marker {marker} della voce {voce}, {file}, ha un tempo impossibile, di oltre trecento anni").format(marker=j, voce=i,
                        file=file))
                nome_del_marker = " ".join(m.get("nome").split()) if isinstance(m.get("nome"), str) else ""
                if not nome_del_marker:
                    raise rotta(_("il marker {marker} della voce {voce}, {file}, non ha un nome").format(marker=j, voce=i, file=file))
                letti.append({"tempo": tempo, "nome": nome_del_marker})
            letti.sort(key=lambda m: m["tempo"])
            voci.append({"file": file, "durata": None if durata is None else float(durata), "sottobrano": sottobrano or None, "marker": letti})
        return voci

    def importa(self, voci):
        """Aggiunge i marker delle voci lette con leggi_esportazione (vanno
        bene anche i dati["marcatori"] di esporta). Ogni voce va sulla
        chiave fatta di nome, durata e sottobrano, cosi' i marker compaiono
        su ogni copia del file; le voci senza una durata valida si saltano.
        Un marker che cade entro la tolleranza di uno che c'e' gia' non si
        aggiunge, e resta il nome di qui. Una voce che manca nasce senza
        percorsi: il primo arriva quando qui si mette un marker con T su
        quel file (aggiungi).
        Restituisce (aggiunti, gia_presenti, chiavi_toccate); le chiavi
        toccate, in ordine e senza doppioni, sono quelle che hanno ricevuto
        marker nuovi, da rinfrescare nella plancia."""
        aggiunti, gia_presenti, toccate = 0, 0, []
        for voce in voci:
            durata = _durata_valida(voce.get("durata"))
            file = os.path.basename(str(voce.get("file") or ""))
            if durata is None or not file:
                continue
            sottobrano = voce.get("sottobrano") or None
            k = chiave(file, durata, sottobrano)
            for m in voce.get("marker") or []:
                tempo = float(m["tempo"])
                if self.trova(k, tempo):
                    gia_presenti += 1
                    continue
                nuova = self.voci.setdefault(k, {"file": file, "durata": durata, "sottobrano": sottobrano, "percorsi": [], "marker": []})
                nuova["marker"].append({"tempo": tempo, "nome": str(m["nome"])})
                # forse() deve trovare il file anche prima del riavvio.
                self._nomi.add(file.casefold())
                aggiunti += 1
                if k not in toccate:
                    toccate.append(k)
        for k in toccate:
            self.voci[k]["marker"].sort(key=lambda m: m["tempo"])
        if aggiunti:
            self.modificato = True
        return aggiunti, gia_presenti, toccate
