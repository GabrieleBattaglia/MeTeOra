# MeTeOra, la lettura di una cartella con tutto il suo albero, da fare fuori dal filo della finestra.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Fable 5.2, UltraCode).
# 08/12/2026: nasce con la 3.31.6, rilievo R6 della revisione 1.

"""La lettura di un albero di cartelle (3.31.6).

X su una cartella o su un'unita', Crea playlist da qui, Aggiungi alla
playlist, una selezione che contiene una cartella: tutti vogliono i file da
suonare di una cartella e di cio' che le sta sotto. Fino alla 3.31.5 li
leggeva questo_pc.contenuti_ricorsivi, che non c'e' piu', nel filo della
finestra, che su un disco intero restava ferma per decine di secondi, e su
una cartella di rete spenta per sempre.

Albero fa la stessa passata, nello stesso ordine, ma e' fatto per un filo a
parte: si puo' fermare fra una cartella e l'altra, conta cartelle e brani
mentre va, cosi' la finestra puo' dire a che punto e', e in rete legge con
la lettura protetta della ricerca, che dopo un tempo massimo abbandona la
cartella che tace.
"""

import os

import questa_rete
import questo_pc
from ricerca import CARTELLE_MUTE, NonRisponde, in_rete, leggi_in_rete


class Albero:
    """Una cartella e tutto cio' che le sta sotto. Dopo leggi(), contenuti e'
    la lista di (cartella, file), lei compresa, con i percorsi completi dei
    file supportati: in ordine alfabetico, con i file di una cartella prima
    delle sue sottocartelle.

    letta: la cartella si e' letta, anche se dentro non c'e' niente.
    muta: e' in rete e non ha risposto, lei o tre delle sue cartelle, e la
    lettura si e' abbandonata: contenuti resta vuoto.
    mute: le cartelle di rete saltate perche' tacevano, quando la lettura e'
    andata avanti senza.
    interrotta: fermo() ha detto di smettere, e contenuti e' incompleto.
    cartelle e brani sono i conti fin qui, da leggere anche da un altro filo
    mentre la lettura va."""

    def __init__(self, cartella):
        self.cartella = cartella
        self.contenuti = []
        self.cartelle = 0
        self.brani = 0
        self.mute = []
        self.letta = False
        self.muta = False
        self.interrotta = False

    @property
    def nome(self):
        """Il nome da dire: quello della cartella, o la radice di un'unita' com'e'."""
        return os.path.basename(self.cartella.rstrip("\\")) or self.cartella

    @property
    def files(self):
        """Tutti i file, nell'ordine dei contenuti."""
        return [f for _cartella, files in self.contenuti for f in files]

    def _abbandona(self):
        self.muta = True
        self.letta = False
        self.contenuti = []
        self.mute = []
        return self

    def leggi(self, fermo=None):
        """Legge l'albero, e torna se stesso. fermo, se c'e', si chiede prima
        di ogni cartella, e in rete anche mentre si aspetta: vero, e la
        lettura smette. Le cartelle che non si possono leggere si saltano."""

        def da_fermare():
            return fermo is not None and fermo()

        di_rete = in_rete(self.cartella)
        if di_rete and not questa_rete.raggiungibile(self.cartella, attesa=questa_rete.ATTESA_IN_SOTTOFONDO):
            if da_fermare():
                self.interrotta = True
                return self
            return self._abbandona()
        mute = []
        pendenti = [self.cartella]
        while pendenti:
            if da_fermare():
                self.interrotta = True
                return self
            attuale = pendenti.pop()
            try:
                cartelle, files = leggi_in_rete(attuale, fermo=fermo) if di_rete else questo_pc.contenuto(attuale)
            except NonRisponde:
                mute.append(attuale)
                if attuale == self.cartella or len(mute) >= CARTELLE_MUTE:
                    # Come la ricerca: alla terza cartella che tace e' la
                    # rete che se n'e' andata, e non si aspetta piu'.
                    return self._abbandona()
                self.mute.append(attuale)
                continue
            except OSError:
                if attuale == self.cartella:
                    # Una radice di rete che risponde subito con un errore,
                    # come un server spento, vale come una che tace.
                    return self._abbandona() if di_rete else self
                continue
            if da_fermare():
                # In rete la lettura fermata torna vuota: non e' un contenuto.
                self.interrotta = True
                return self
            self.letta = True
            self.contenuti.append((attuale, files))
            self.cartelle += 1
            self.brani += len(files)
            # In ordine alfabetico: le cartelle si prendono dalla fine della pila.
            pendenti.extend(reversed(cartelle))
        return self


class Lettura:
    """Gli alberi che una richiesta sola della finestra vuole, da leggere
    uno dopo l'altro: X su una cartella ne ha uno, una selezione uno per
    ogni cartella che contiene. La finestra ne tiene una alla volta, e la
    riconosce da lei.

    per_suonare: serve a suonare, e un brano scelto intanto la fa lasciare.
    in_silenzio: la console non ne dice niente, e V non la ferma, come per
    la ripresa all'avvio.
    orologio, detta e da_windows sono della finestra: il suo timer della
    riga d'attesa, se la riga e' gia' stata scritta, e i percorsi arrivati
    da Windows che aspettano questa lettura."""

    def __init__(self, cartelle, per_suonare=False, in_silenzio=False):
        self.alberi = [Albero(cartella) for cartella in cartelle]
        self.attuale = self.alberi[0]
        self.per_suonare = per_suonare
        self.in_silenzio = in_silenzio
        self.orologio = None
        self.detta = False
        self.da_windows = ()

    @property
    def cartelle(self):
        return sum(albero.cartelle for albero in self.alberi)

    @property
    def brani(self):
        return sum(albero.brani for albero in self.alberi)

    def leggi(self, fermo=None):
        """Legge gli alberi di fila e li restituisce; attuale e' quello che
        si sta leggendo. fermo come per Albero.leggi: gli alberi che non si
        cominciano nemmeno restano interrotti."""
        for albero in self.alberi:
            if fermo is not None and fermo():
                albero.interrotta = True
                continue
            self.attuale = albero
            albero.leggi(fermo)
        return self.alberi
