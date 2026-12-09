# Changelog - MeTeOra

Tutti i cambiamenti e le novità introdotte nelle versioni di MeTeOra.

## [3.31.127] - 2026-12-09

Pubblicata il 9 dicembre 2026, con l'installatore e lo zip: l'undicesima release, che porta agli utenti la revisione 1 del codice, dalla 3.31.1 alla 3.31.127: 129 rilievi, fra difetti corretti, finestra più pronta, dati più al sicuro e codice in ordine, con le licenze di GBUtils V329.

- Dentro: il motore è riordinato, senza cambiare niente per chi usa MeTeOra. La classe Motore passa da quasi duemila righe a circa milleseicento, in tre passi. La conversione per lo speaker Cast diventa funzioni del modulo. I testi del brano che suona allo speaker passano in una classe a parte: il karaoke, i sottotitoli dei siti e il lettore ombra dei video. I tredici avvisi del costruttore diventano un oggetto solo, Avvisi. È il rilievo R82 della revisione 1 del codice, con la scelta di Gabriele.
- Le prove di tests/test_motore.py, tests/test_formati.py, tests/test_midi_rovinato.py, tests/test_indirizzi.py e tests/test_radio.py seguono le forme nuove.

## [3.31.126] - 2026-12-09

- I SID, i MIDI, i brani dei chip, le dirette e le registrazioni passano i loro dati a libmpv in una copia sola, invece che un byte alla volta. python-mpv, anche nell'ultima versione, li copiava in un ciclo Python che teneva occupato il processore e frenava la finestra: tre minuti di WAV costavano da 1,9 a 2,8 secondi di calcolo, ora da 0,04 a 0,16. Si sente soprattutto nelle conversioni per lo speaker Cast, con le dirette video e sulle macchine lente. Il suono resta identico, campione per campione. È il rilievo R77 della revisione 1 del codice, con la scelta di Gabriele.
- Il modulo nuovo è protocolli.py; le prove sono in tests/test_protocolli.py, compresa quella che si accorge se un aggiornamento di python-mpv toglie le parti interne che usa.

## [3.31.125] - 2026-12-09

- I testi della finestra seguono la regola del manuale: due comandi distinti si scrivono come «Ctrl con M e Maiuscolo con M», e «Ctrl e Maiuscolo con M» vuol dire solo i due tasti premuti insieme. Prima undici testi usavano la seconda forma anche per i due comandi, e per esempio «Ctrl e Maiuscolo con M cambiano il volume» poteva far provare il comando sbagliato. Ora dicono «Ctrl con M e Maiuscolo con M cambiano il volume di 5.», e così per A, F, U, O, K, Y, il punto e la virgola. È il rilievo R68 della revisione 1 del codice, con la scelta di Gabriele.
- Le prove sono in tests/test_finestra.py.

## [3.31.124] - 2026-12-09

- Nel menu di un brano o di un file, al posto del sottomenu Tag c'è la voce Modifica i tag, come nel menu della selezione: con Invio apre il menu dei tag, come Maiuscolo con F11. Prima il menu leggeva i tag dal disco mentre si apriva, e su una cartella di rete lenta tardava quanto la lettura; ora i tag si leggono solo quando li chiedi.
- La scrittura di un tag in molti file non ferma più la finestra in silenzio: da 20 file in su, prima di scrivere, la console dice per esempio «Scrivo il tag Album in 240 file: ci vuole qualche secondo.», e durante la scrittura il cursore è quello occupato. Il manuale lo dice.
- È il rilievo R53 della revisione 1 del codice, con le scelte di Gabriele. Le prove sono in tests/test_finestra.py.

## [3.31.123] - 2026-12-09

- Le dimensioni si dicono dappertutto come in F11 e come in Esplora risorse: 1024 byte per KB, l'unità adatta e un decimale. Prima registrazioni, banchi dei MIDI, componenti e statistiche contavano a un milione di byte per MB, e le copertine nei tag a mille per KB, così lo stesso file era 148 MB in un posto e 141.5 MB in un altro. Ora FluidR3 GM è circa 141.5 MB, GeneralUser GS 30.8, MS Basic 48.9, FluidSynth 2.6, yt-dlp 22.8 e QuickJS 1.8; il manuale e il README dicono gli stessi numeri. È il rilievo R100 della revisione 1 del codice, con la scelta di Gabriele.
- Le prove sono in tests/test_midi.py, tests/test_tag.py, tests/test_registrazioni.py, tests/test_componenti.py e tests/test_finestra.py.

## [3.31.122] - 2026-12-09

- Lo schedario non rilegge più a ogni avvio i file di cui non si sa la durata e i file AAC: li rilegge una volta, e poi solo se il file cambia. Prima, in una raccolta con molti AAC o file rovinati, ogni avvio rifaceva lo stesso lavoro lungo sul disco. Un file la cui durata non si è letta, per esempio per una cartella di rete lenta, resta senza durata finché non cambia. È il rilievo R102 della revisione 1 del codice, con la scelta di Gabriele.
- La prova è in tests/test_moduli.py.

## [3.31.121] - 2026-12-09

- pulisci_i_dati.py, lo script della 1.104.0 che si lanciava una volta per macchina perché i dati ripartissero da zero, esce dal progetto, come diceva la sua intestazione: i suoi dodici testi non stanno più nel catalogo dei traduttori. Nessun cambiamento per chi usa MeTeOra. È il rilievo R125 della revisione 1 del codice, con la scelta di Gabriele.

## [3.31.120] - 2026-12-09

- Il README è allineato al programma: dice a che cosa serve la rete, con gli indirizzi dei siti, le radio, gli speaker Cast e i testi del karaoke; dice che accanto ai dati ci sono la cartella Registrazioni, da copiare insieme a loro, e i componenti scaricati, che MeTeOra riscarica da sé; e racconta in tre voci come sono fatti indirizzi, radio e registrazioni, speaker Cast e karaoke dei video. È il rilievo R124 della revisione 1 del codice, con i testi approvati da Gabriele.

## [3.31.119] - 2026-12-09

- Se all'avvio arriva un aggiornamento mentre è aperto un altro MeTeOra.exe, per esempio una lettura di una cartella di rete rimasta appesa o una copia portatile, MeTeOra lo dice e lo propone al prossimo avvio. Prima l'aggiornamento accettato non riusciva, e MeTeOra restava chiuso, con una riga nel registro dell'aggiornamento come sola traccia. Le statistiche contano gli aggiornamenti rimandati così. È il rilievo R120 della revisione 1 del codice, con la scelta di Gabriele; la correzione nello script dell'aggiornamento è la issue 71 di GBUtils.
- Le prove sono in tests/test_finestra.py e in tests/test_lettore_di_rete.py.

## [3.31.118] - 2026-12-09

- Cambiando la cartella delle registrazioni, i testi già letti dai video karaoke passano nella cartella Testi di quella nuova, invece di restare nella vecchia: i video già letti non si rileggono più da capo. Se la cartella nuova ha già i suoi testi, perché ci eri già stato, le due si uniscono e ogni video tiene il testo più completo. Le registrazioni restano dove sono, come prima. È il rilievo R116 della revisione 1 del codice, con la scelta di Gabriele.
- Le prove sono in tests/test_testi_dei_video.py e in tests/test_registrazioni.py.

## [3.31.117] - 2026-12-09

- Le console salvate provando MeTeOra dai sorgenti non compaiono più fra i file da aggiungere a git. Nessun cambiamento per chi usa MeTeOra. È il rilievo R129 della revisione 1 del codice.

## [3.31.116] - 2026-12-09

- Le intestazioni degli autori sono complete in tutti i file Python: in quello delle statistiche e nelle sue prove mancava il modello, e cinque prototipi della tappa 0 non l'avevano. Nessun cambiamento per chi usa MeTeOra. È il rilievo R128 della revisione 1 del codice.

## [3.31.115] - 2026-12-09

- Lo script che prepara l'ambiente di sviluppo aspetta i server al più un minuto, invece di restare fermo per sempre su una connessione che si impianta. Nessun cambiamento per chi usa MeTeOra. È il rilievo R127 della revisione 1 del codice; fissare MSYS2 e libgme a una versione precisa, con l'impronta, aspetta una scelta di Gabriele.

## [3.31.114] - 2026-12-09

- Nel codice che carica le librerie, il commento sul controllo di Vulkan dice quando il controllo si fa davvero: a ogni avvio, e di nuovo se libmpv non si carica. Nessun cambiamento per chi usa MeTeOra. È il rilievo R126 della revisione 1 del codice.

## [3.31.113] - 2026-12-09

- requirements.txt dice tutti i pacchetti che MeTeOra importa: si aggiungono requests, pywin32 e zeroconf, che prima arrivavano solo con altri pacchetti, e sounddevice e scipy, che servono ai suoni di GBUtils. pytest passa in requirements-dev.txt, e il README dice di installare anche quello. Nessun cambiamento per chi usa MeTeOra. È il rilievo R123 della revisione 1 del codice; le versioni restano libere.

## [3.31.112] - 2026-12-09

- La ricetta di compilazione lascia fuori la lingua di prova del collaudo, che altrimenti sarebbe comparsa fra le lingue con ogni testo preceduto dal segno di paragrafo, e trova le traduzioni, le librerie e la licenza nella propria cartella anche se la compilazione parte da un'altra. È il rilievo R122 della revisione 1 del codice.
- La prova è in tests/test_esclusioni.py.

## [3.31.111] - 2026-12-09

- Togliendo MeTeOra dalle associazioni dei file, una voce del registro di Windows che non si lascia cancellare, per esempio per i permessi cambiati da un programma di pulizia, resta dov'è e il resto si toglie: prima MeTeOra si bloccava per sempre. È il rilievo R121 della revisione 1 del codice.
- La prova è in tests/test_istanza.py.

## [3.31.110] - 2026-12-09

- Se il canale con cui una copia nuova di MeTeOra passa i file a quella già aperta è tenuto da un altro programma, MeTeOra parte lo stesso: prima, con un programma che non rispondeva, la copia nuova restava appesa senza finestra, e con uno che rispondeva in un altro modo MeTeOra non partiva. E un guasto che si ripete nell'ascolto delle copie nuove non tiene più occupato il processore. È il rilievo R119 della revisione 1 del codice.
- La prova è in tests/test_istanza.py.

## [3.31.109] - 2026-12-09

- Disinstallando MeTeOra e rispondendo Sì alla domanda sui dati, si tolgono anche yt-dlp e QuickJS, scaricati per suonare gli indirizzi in rete, la lingua scelta e il registro dell'aggiornamento automatico: prima restavano, decine di megabyte, e con loro la cartella del programma. Le Registrazioni restano, come prima. È il rilievo R118 della revisione 1 del codice; la domanda, che non dice che le registrazioni restano, aspetta un testo nuovo.
- La prova è in tests/test_esclusioni.py.

## [3.31.108] - 2026-12-09

- Nel codice del karaoke il commento sul limite di lettura dice quello che il programma fa: di un file troppo grande legge l'inizio. Nessun cambiamento per chi usa MeTeOra. È il rilievo R117 della revisione 1 del codice.

## [3.31.107] - 2026-12-09

- I registri preparati per il PUB tolgono anche il nome della cartella del profilo di Windows, lungo e corto, quando è diverso dal nome dell'utente, come succede dopo aver cambiato il nome dell'account. È il rilievo R115 della revisione 1 del codice.
- La prova è in tests/test_pub.py.

## [3.31.106] - 2026-12-09

- Una lettura dei sottotitoli impressi già fatta si ritrova anche se il suo file è stato rinominato con altre maiuscole. È il rilievo R114 della revisione 1 del codice; la frase del guasto, che parla di sottotitoli fatti di immagini anche per gli impressi e per il karaoke, aspetta un testo nuovo.
- La prova è in tests/test_ocr.py.

## [3.31.105] - 2026-12-09

- La barra che dice la posizione prepara una volta sola gli strumenti di Windows che usa, invece di ripreparli sei volte al secondo finché è visibile. È il rilievo R113 della revisione 1 del codice.
- La prova è in tests/test_barra.py.

## [3.31.104] - 2026-12-09

- Con la vista del karaoke a schermo, i blocchi del testo si ricalcolano solo quando cambiano il testo, il modo o l'anticipo, invece di dieci volte al secondo. È il rilievo R112 della revisione 1 del codice.
- La prova è in tests/test_motore.py.

## [3.31.103] - 2026-12-09

- Nella finestra delle impostazioni l'elenco delle voci è alto al più sedici righe e scorre da sé, come negli altri elenchi da scegliere: con tutte le voci e i caratteri grandi di Windows prima scorreva l'intera finestra, e chi guarda lo schermo accanto perdeva di vista la voce scelta. NVDA legge come prima. È il rilievo R111 della revisione 1 del codice.
- La prova è in tests/test_dialoghi.py.

## [3.31.102] - 2026-12-09

- Quando una lettura dei sottotitoli impressi, delle immagini o del testo di un karaoke dal video finisce, il suo filo chiude il ciclo che usava per il riconoscimento dei caratteri di Windows, invece di lasciarlo aperto con le sue risorse fino a quando Python fa pulizia. È il rilievo R110 della revisione 1 del codice.
- La prova è in tests/test_ocr.py.

## [3.31.101] - 2026-12-09

- Un valore assurdo, di migliaia di cifre, nel campo del colore della riga da cantare del karaoke dà la frase che spiega come si scrive il colore, invece di un errore interno. È il rilievo R109 della revisione 1 del codice.
- La prova è in tests/test_valori.py.

## [3.31.100] - 2026-12-09

- I dettagli di una cartella con una giunzione che torna alla cartella stessa, o a una cartella sopra, non girano più in tondo: prima contavano gli stessi file decine di volte, fino a dove il percorso diventava troppo lungo. È il rilievo R108 della revisione 1 del codice.
- La prova è in tests/test_dettagli.py, con una giunzione vera.

## [3.31.99] - 2026-12-09

- I brani delle console si rendono al più per un'ora, circa 690 MB di memoria: un file rovinato che dichiara centinaia di ore non impegna più tutta la memoria. Se la memoria per la resa non c'è, il brano dice che libgme non lo suona, invece di dare un errore interno. E un file delle console sostituito sul disco si rilegge, invece di tenere le informazioni di quello vecchio fino alla chiusura. È il rilievo R107 della revisione 1 del codice.
- La prova è in tests/test_chip.py.

## [3.31.98] - 2026-12-09

- Un indice dei testi letti dai video rovinato, a mano o da una versione futura, non fa più fallire l'apertura dei video né ferma la pulizia dei testi: ogni voce si riporta ai valori attesi, e quelle che non si recuperano si lasciano. È il rilievo R106 della revisione 1 del codice.
- La prova è in tests/test_testi_dei_video.py.

## [3.31.97] - 2026-12-09

- Con più di 1000 punti da riprendere, un punto del file delle posizioni con un momento scritto a mano in modo strano, vuoto o come numero, non fa più fallire il salvataggio a ogni minuto: vale come il più vecchio, come nel resto del modulo. È il rilievo R105 della revisione 1 del codice.
- La prova è in tests/test_posizioni.py.

## [3.31.96] - 2026-12-09

- Una cartella che fa inciampare il conto dei file in un modo imprevisto non ferma più il contatore: prima il suo conto non arrivava mai, e non si poteva più richiedere fino al riavvio. Allo stesso modo un errore alla fine della pulizia all'avvio la fa finire come non riuscita, con il suo messaggio, invece di lasciare MeTeOra convinto che sia ancora in corso. In tutti e due i casi l'errore va nel registro. È il rilievo R104 della revisione 1 del codice.
- Le prove sono in tests/test_ricerca.py e tests/test_finestra.py.

## [3.31.95] - 2026-12-09

- Se il salvataggio delle statistiche non riesce, per esempio con il disco pieno, le statistiche restano da salvare e si riprova alla volta dopo, come già per lo schedario: prima si credevano salvate fino al cambiamento successivo. È il rilievo R103 della revisione 1 del codice.
- La prova è in tests/test_statistiche.py.

## [3.31.94] - 2026-12-09

- Riordino interno, senza cambiamenti per chi usa MeTeOra. La lettura sorvegliata in un filo, che lascia una cartella di rete che non risponde, era scritta tre volte, nella ricerca, nell'importazione delle playlist e nella pulizia all'avvio: ora è una funzione sola, in ricerca.py. Così la regola della durata di un sottobrano, che era in quattro moduli, è una funzione sola dello schedario. È il rilievo R101 della revisione 1 del codice.
- La prova è in tests/test_ricerca.py.

## [3.31.93] - 2026-12-09

- I marker di un indirizzo in rete di cui non si sa la durata non dipendono più dalla cartella da cui è partito MeTeOra: prima la loro chiave si portava dietro quella cartella, e partendo per esempio da Esplora risorse invece che dal collegamento non si ritrovavano. Marker di questo tipo salvati prima restano nel file con la chiave vecchia. Il modo di confrontare i percorsi, che cinque moduli si riscrivevano e solo la pulizia faceva bene per gli indirizzi, è uno solo, in formati.py. È il rilievo R99 della revisione 1 del codice.
- La prova è in tests/test_marcatori.py: sul codice di prima falliva.

## [3.31.92] - 2026-12-09

- I file dei dati, cioè playlist, marker e loro esportazioni, impostazioni, statistiche, schedario, posizioni, dischi, l'annotazione delle parti delle registrazioni e l'indice dei testi dei video, si portano davvero sul disco prima di prendere il posto di quelli vecchi: prima una caduta di corrente subito dopo un salvataggio poteva lasciare il file nuovo vuoto o pieno di zeri. Il salvataggio, che era riscritto in nove moduli, sta in un modulo solo, salvataggio.py, e una scrittura fallita non lascia più il file provvisorio accanto. È il rilievo R98 della revisione 1 del codice.
- Le prove sono in tests/test_salvataggio.py.

## [3.31.91] - 2026-12-09

- Nelle classifiche delle statistiche, un video di un sito o una radio si chiamano con il loro titolo, invece della coda dell'indirizzo, come watch?v=abc o stream; senza titolo, con il nome del sito. Vale per i brani ascoltati più volte e più a lungo, il brano più ascoltato, il più lungo e il più breve ascoltati fino alla fine e quello con più marker. È il rilievo R97 della revisione 1 del codice.
- La prova è in tests/test_statistiche.py: sul codice di prima falliva.

## [3.31.90] - 2026-12-09

- Nel programma compilato, se il file degli errori non si riesce a scrivere, per esempio perché un altro programma lo tiene aperto mentre va ruotato, la traccia che ne nasce non rientra più nel registro all'infinito: prima poteva finire in un errore di ricorsione che fermava il lavoro in corso. È il rilievo R96 della revisione 1 del codice.
- La prova è in tests/test_registro.py: sul codice di prima falliva.

## [3.31.89] - 2026-12-09

- Un file che fa inciampare la lettura dei dettagli in un modo imprevisto non ferma più lo schedario: prima i file dopo di lui restavano senza durata, e i totali delle cartelle a metà, fino al riavvio. Ora l'errore va nel registro con il nome del file, e la lettura prosegue con gli altri. È il rilievo R94 della revisione 1 del codice.
- La prova è in tests/test_moduli.py: sul codice di prima falliva.

## [3.31.88] - 2026-12-09

- Riordino interno, senza cambiamenti per chi usa MeTeOra. La scrittura dei file delle registrazioni senza ricodificare, cioè MP3, AAC, WAV, Opus e la chiusura del FLAC rimasto aperto, sta in un modulo suo, unione.py: registrazioni.py passa da quasi 2000 a 1370 righe. Tolta una proprietà che nessuno usava, segnate le funzioni che usano solo le prove, aggiornati i testi di lontano.py e trasmissione.py rimasti indietro, e in _apri_la_parte le opzioni di libmpv e quelle di loadfile hanno due nomi diversi. È il rilievo R93 della revisione 1 del codice.
- La prova è in tests/test_registrazioni.py: sul codice di prima falliva.

## [3.31.87] - 2026-12-09

- All'avvio, nella cartella delle registrazioni, MeTeOra toglie solo gli avanzi delle sue registrazioni rimaste a metà, quelli il cui nome ha l'estensione di un formato delle registrazioni: dalla 3.15 la cartella la sceglie l'utente, e un file di altro con un nome che finisce allo stesso modo prima si cancellava. È il rilievo R92 della revisione 1 del codice.
- La prova è in tests/test_registrazioni.py: sul codice di prima falliva.

## [3.31.86] - 2026-12-09

- Ogni volta che un file va allo speaker Cast ha un indirizzo nuovo, come già i brani convertiti: rimandando lo stesso file mentre suona ancora, gli avvisi dello speaker sul giro di prima non si confondono più con quelli del giro nuovo, che potevano far dire per sbaglio che lo speaker era stato interrotto da fuori. È il rilievo R91 della revisione 1 del codice.
- La prova è in tests/test_trasmissione.py: sul codice di prima falliva.

## [3.31.85] - 2026-12-09

- Lo speaker Cast mostra il titolo del brano, sul televisore, sul display e nell'app Google Home: per un video di un sito o per una radio il loro titolo, invece della coda dell'indirizzo, come watch?v=abc o stream. Un brano senza titolo mostra il nome del file, come prima. È il rilievo R90 della revisione 1 del codice.
- Le prove sono in tests/test_lontano.py e tests/test_finestra.py: sul codice di prima fallivano tutte e due.

## [3.31.84] - 2026-12-09

- Il piccolo server da cui lo speaker Cast prende i brani usa indirizzi con un pezzo a caso, invece dei numeri in fila: chi sta sulla stessa rete, o una pagina aperta in un browser, non può più indovinare e scaricare i brani suonati sullo speaker. Un file cancellato dopo essere stato mandato allo speaker risponde «non trovato», invece di lasciarlo senza risposta. E una connessione che non dice niente si chiude dopo 30 secondi, invece di tenere occupata una parte del server finché resta acceso. È il rilievo R89 della revisione 1 del codice.
- La prova è in tests/test_trasmissione.py: sul codice di prima falliva.

## [3.31.83] - 2026-12-09

- Se l'installazione o l'aggiornamento di yt-dlp non riesce a mettere la versione nuova al suo posto, per esempio perché l'antivirus tiene aperto un file appena estratto, torna quella di prima e la cartella a metà si toglie: prima yt-dlp spariva, e andava reinstallato a mano. L'aggiornamento di ogni giorno e un'installazione chiesta a mano nello stesso momento non lavorano più insieme sulla stessa cartella. E se QuickJS non si può sostituire perché è in uso, il file a metà non resta sul disco. È il rilievo R88 della revisione 1 del codice.
- La prova è in tests/test_indirizzi.py: sul codice di prima falliva.

## [3.31.82] - 2026-12-09

- La ricerca nei siti legge gli avvisi di yt-dlp mentre arrivano, e non più solo alla fine: con molti avvisi yt-dlp poteva fermarsi ad aspettare, e la ricerca restava ferma un minuto dando risultati a metà. E se la ricerca si interrompe per un errore di MeTeOra, yt-dlp si ferma invece di continuare da solo. È il rilievo R87 della revisione 1 del codice.
- La prova è in tests/test_indirizzi.py: sul codice di prima falliva.

## [3.31.81] - 2026-12-09

- Un testo negli appunti con un indirizzo malformato, come una parentesi quadra spaiata nel nome del sito o una porta che non è un numero, non fa più finire Ctrl con V, o il campo di Apri un indirizzo, nel problema interno: quell'indirizzo non vale, e se nel testo ce n'è un altro buono si prende quello. È il rilievo R86 della revisione 1 del codice.
- La prova è in tests/test_indirizzi.py: sul codice di prima falliva.

## [3.31.80] - 2026-12-09

- Una radio il cui indirizzo ha uno spazio o una lettera accentata, anche dopo un rinvio, si apre con la lettura di MeTeOra: il percorso della richiesta si codifica, e ciò che è già codificato resta com'è. Prima la richiesta falliva: sul PC la radio passava alla lettura di libmpv per tutta la sessione, perdendo quella nata per le distorsioni della issue 46 e i titoli letti da MeTeOra, e sullo speaker Cast non suonava affatto. È il rilievo R85 della revisione 1 del codice.
- La prova è in tests/test_diretta.py: sul codice di prima falliva.

## [3.31.79] - 2026-12-09

- Il lettore ombra, quello che con uno speaker Cast legge i sottotitoli di un video del disco, non si chiude più mentre il suo filo gli sta chiedendo la posizione: all'uscita la chiusura aspetta la domanda in corso, e dopo non ne parte nessun'altra. Prima, in una finestra di microsecondi, la libreria poteva essere distrutta sotto una lettura, con un comportamento non definito proprio all'uscita. È il rilievo R84 della revisione 1 del codice.
- La prova è in tests/test_motore.py: sul codice di prima falliva.

## [3.31.78] - 2026-12-09

- Il sorgente C++ di sidshim, la piccola libreria dei SID, ha ora l'intestazione con gli autori e la sua storia, come tutti i sorgenti Python; la DLL non cambia e non va ricompilata. E la descrizione della ricerca dei banchi dei suoni dice il vero: le cartelle nascoste, come AppData e ProgramData, si visitano, perché un programma può tenerci i suoi banchi; prima diceva che si saltavano. Per chi usa MeTeOra non cambia niente. È il rilievo R83 della revisione 1 del codice.
- La prova è in tests/test_sid.py: sul codice di prima falliva.

## [3.31.77] - 2026-12-09

- Le parti che i lettori avevano in copia stanno ora in un posto solo: i ritornelli dei sottotitoli, cioè il testo che sposta solo le righe vuote e il testo uguale che si ridice, comuni ai lettori e all'ombra dello speaker; le opzioni con cui si apre un brano, scritte in quattro punti; l'avanzamento comune alla sfumatura incrociata e alla dissolvenza di stop, pausa e ripresa; gli errori di una libmpv che si chiude, elencati in tre punti; e l'avvio della resa dei SID, dei MIDI e della musica delle console. La condivisione della resa fra più flussi l'aveva già unita la 3.31.73. Per chi usa MeTeOra non cambia niente: una correzione futura arriva a tutti i fratelli insieme, e non a uno solo. È il rilievo R78 della revisione 1 del codice.
- La prova è in tests/test_motore.py: sul codice di prima falliva.

## [3.31.76] - 2026-12-09

- Con la dissolvenza accesa, MeTeOra non controlla più la fine del brano 50 volte al secondo per tutto il brano, anche in pausa tutta la notte: lontano dalla fine guarda a metà del tempo che manca, al massimo una volta al secondo, e in pausa una volta al secondo; un salto, una pausa, un brano nuovo o la velocità cambiata lo fanno guardare subito. Vicino alla fine e durante le sfumature il passo resta quello di prima. E se un avviso del controllo solleva un errore, finisce nel registro e il controllo va avanti: prima si fermava, e per il resto della sessione non c'erano più sfumature. È il rilievo R81 della revisione 1 del codice.
- Le prove sono in tests/test_motore.py: sul codice di prima fallivano tutte e due.

## [3.31.75] - 2026-12-09

- Lo scaricamento di FluidSynth scrive le sue DLL prima a parte e poi le mette al loro posto, come già i banchi dei suoni: una scrittura interrotta non lascia più una DLL a metà che MeTeOra prendeva per buona, senza riproporre lo scaricamento mentre ogni MIDI falliva. E se le DLL ci sono ma non si caricano, MeTeOra le cancella, così al MIDI seguente lo scaricamento si ripropone invece di costringere a cancellare la cartella a mano. È il rilievo R80 della revisione 1 del codice.
- La prova è in tests/test_midi.py: sul codice di prima falliva.

## [3.31.74] - 2026-12-09

- Cambiando il banco dei suoni dei MIDI mentre un MIDI suona, il synth di quel brano, con il banco vecchio caricato, alla fine si chiude: prima tornava fra quelli tenuti pronti e restava in memoria fino al cambio di banco seguente, 148 MB con FluidR3 e fino a un gigabyte con i banchi grandi. Se il banco vecchio si riprende, i suoi synth tornano a tenersi pronti come prima. È il rilievo R79 della revisione 1 del codice.
- La prova è in tests/test_midi.py: sul codice di prima falliva.

## [3.31.73] - 2026-12-09

- I lettori dei SID, dei MIDI e delle console chiudono le loro risorse anche quando qualcosa va storto. Un SID il cui sottobrano non si sceglie chiude il lettore di libsidplayfp con i suoi chip, e un errore vuoto della libreria diventa un errore che dice il sottobrano, invece di un'eccezione strana. Se la resa di un SID si rompe a metà, il resto è silenzio come già per i MIDI e le console: prima quel lettore restava in attesa per sempre, e alla chiusura MeTeOra poteva restare appeso. Un flusso che non si costruisce, per una durata oltre le sei ore che l'intestazione WAV non sa scrivere, lascia subito la resa con tutta la sua memoria. E la memoria dei campioni si prende prima del synth e dell'emulatore, così una durata enorme non li perde. Il controllo che manca dentro sidshim.dll, quando non apre nemmeno un lettore, lo fa ora MeTeOra prima di chiedergli l'errore. È il rilievo R76 della revisione 1 del codice.
- Le prove sono nel file nuovo tests/test_sid.py: sul codice di prima fallivano tutte e cinque.

## [3.31.72] - 2026-12-09

- Le durate dei SID reggono un database Songlengths.md5 rovinato e i dischi che vanno e vengono. Una riga che non si legge, come una durata del vecchio formato con il segno fra parentesi, si salta: prima fermava il database intero, e nessun SID della collezione partiva, senza che la console dicesse perché. Se il database o il file non si leggono, vale la durata predefinita di tre minuti invece di un errore. E un errore di lettura passeggero, come una cartella di rete che dorme, non si ricorda più fino al riavvio: l'intestazione del SID si rilegge la volta dopo, e una cartella dove il database non si è trovato si riguarda dopo un minuto. È il rilievo R75 della revisione 1 del codice.
- La prova è in tests/test_moduli.py: sul codice di prima falliva.

## [3.31.71] - 2026-12-09

- Quando una playlist si apre tutta per suonare il suo primo brano, MeTeOra tiene i rami da aprire in una fila fatta apposta per essere vuotata dal davanti, come le altre file della finestra: prima ogni passo costava quanto tutta la fila. Con i limiti di oggi non si sente; va nella direzione della issue 52. È il rilievo R74 della revisione 1 del codice.
- La prova è in tests/test_finestra.py: sul codice di prima falliva.

## [3.31.70] - 2026-12-09

- Una radio ascoltata per un minuto che è già fra le Recenti si riconosce sempre, anche senza il codice di radio-browser: la console dice che torna in cima alle Recenti, e non più che ci entra. La radio che entra e quelle che ci sono si confrontano ora con la stessa chiave, in un posto solo, anche dove le Recenti tolgono i doppioni. Con le radio di radio-browser, che il codice l'hanno sempre, non cambia niente. È il rilievo R73 della revisione 1 del codice.
- Le prove sono in tests/test_finestra.py, che sul codice di prima falliva, e in tests/test_radio.py.

## [3.31.69] - 2026-12-09

- Le scelte da una lista delle impostazioni, come i sottotitoli impressi e il modello della riproduzione casuale, passano tutte dallo stesso codice, che ora accetta un titolo, delle righe già pronte e una frase dell'annullamento propri: prima quelle due erano copie riscritte riga per riga. Per chi usa MeTeOra non cambia niente. È il rilievo R72 della revisione 1 del codice.
- La prova è in tests/test_finestra.py: sul codice di prima falliva.

## [3.31.68] - 2026-12-09

- Statistiche delle registrazioni: una registrazione salvata in fretta allo spegnimento di Windows, o a una chiusura che non si può rimandare, ora conta come le altre fra le registrazioni finite, con i suoi secondi, i byte, il formato e i primati; prima contava solo fra quelle salvate alla chiusura. E un'eliminazione con Alt e Maiuscolo con R fermata a metà da un errore, che lascia i file, non sale più fra le registrazioni eliminate. È il rilievo R71 della revisione 1 del codice.
- Le prove sono in tests/test_registrazioni.py: sul codice di prima fallivano tutte e due.

## [3.31.67] - 2026-12-09

- Le due chiusure che MeTeOra fa da sé, quella dopo il salvataggio delle registrazioni e quella per l'aggiornamento, aspettano che un dialogo aperto si chiuda, come già facevano il video, la fine della pulizia e il riconoscimento dei dischi: prima la finestra si distruggeva sotto il dialogo, con il rischio di un errore proprio all'uscita, raccontato poi al prossimo avvio come una caduta. Se per l'aggiornamento il dialogo resta aperto più di 25 secondi, il programma che lo installa ha smesso di aspettare: MeTeOra resta aperto e dice «Aggiornamento rimandato: te lo ripropongo al prossimo avvio.». È il rilievo R70 della revisione 1 del codice.
- La prova è in tests/test_finestra.py: sul codice di prima la finestra si chiudeva con il dialogo aperto.

## [3.31.66] - 2026-12-09

- Alt con Q, gli ultimi secondi del brano: se si è già dentro quegli ultimi secondi il salto torna indietro, e la console diceva «Indietro a» ma suonava il suono dell'avanti. Ora il suono è quello dell'indietro, come le parole. È il rilievo R69 della revisione 1 del codice.
- La prova è in tests/test_finestra.py: sul codice di prima falliva.

## [3.31.65] - 2026-12-09

- La domanda «c'è un dialogo aperto?», che MeTeOra si fa prima di aprire il video o il karaoke, di cambiare la plancia dopo la pulizia o di riconoscere un disco, sta in un posto solo, con la chiamata a Windows dichiarata per bene, invece che in cinque copie sulla libreria condivisa di ctypes. Per chi usa MeTeOra non cambia niente. È il rilievo R67 della revisione 1 del codice.
- La prova è in tests/test_finestra.py: sul codice di prima falliva; tre prove che fingevano un dialogo aperto ora fingono la funzione nuova.

## [3.31.64] - 2026-12-09

- Le impostazioni della sintesi dei sottotitoli non si fermano più se GBUtils, la libreria comune dei programmi di Gabriele, aggiunge un'uscita della sintesi che MeTeOra non conosce ancora: la si legge con il suo nome tecnico, invece di dare un errore. Oggi, con NVDA, JAWS e la voce di Windows, non cambia niente. È il rilievo R66 della revisione 1 del codice.
- La prova è in tests/test_sintesi.py: sul codice di prima falliva.

## [3.31.63] - 2026-12-09

- Vai al tempo, con W: se mentre il campo è aperto il brano finisce e ne parte un altro, MeTeOra non salta più nel brano nuovo con la durata di quello vecchio, che poteva far rifiutare o accettare a torto il tempo scritto e dire una durata sbagliata. Ora dice «Mentre il campo era aperto è partito un altro brano: non salto.», la frase approvata da Gabriele il 9 dicembre 2026, sul modello di quella del volume scritto. La durata, poi, si rilegge dopo il campo, perché può essere arrivata intanto. È il rilievo R63 della revisione 1 del codice.
- La prova è in tests/test_finestra.py: sul codice di prima saltava nel brano nuovo.

## [3.31.62] - 2026-12-08

- I limiti che MeTeOra dice nei suoi testi, come il volume da 0 a 300, il passo del volume da 1 a 50, gli effetti e i colori da 0 a 100, i salti di almeno 0.1 secondi e il 100 oltre il quale si amplifica, vengono dagli stessi valori che il programma controlla, invece di essere scritti a mano nelle frasi: cambiando un limite, le frasi lo seguono da sole. È il rilievo R65 della revisione 1 del codice; le frasi, oggi, sono le stesse di prima.
- Il massimo del volume di uno speaker Cast, 100, ha un nome solo, invece di cinque copie; la frase del volume che non si legge sta in un posto solo, invece di sei; i formati delle registrazioni si leggono per nome, come l'estensione o se sono con perdita, e non più per posizione.
- La prova è in tests/test_finestra.py: sul codice di prima le frasi restavano ferme ai vecchi numeri.

## [3.31.61] - 2026-12-08

- Timer di spegnimento: se, mentre la domanda di Maiuscolo con S è aperta, la musica che sfuma viene fermata da fuori, per esempio dalla barra delle applicazioni o dallo speaker, chiudendo la domanda la sfumatura non riparte più. Prima girava a vuoto sul brano fermo e diceva Timer scaduto una volta di troppo. È il rilievo R64 della revisione 1 del codice.
- La prova è in tests/test_finestra.py: sul codice di prima la sfumatura ripartiva.

## [3.31.60] - 2026-12-08

- La ricerca dei banchi di suoni MIDI nei dischi dice a che punto è ogni dieci secondi, come la lettura di una cartella con le sue sottocartelle: prima lo diceva ogni 2000 cartelle, e su un disco veloce, con la Lettura della console accesa, NVDA balbettava numeri più volte al secondo. È il rilievo R62 della revisione 1 del codice.
- Chiudendo MeTeOra a ricerca in corso, la ricerca si ferma, invece di andare avanti per minuti in un programma che si sta chiudendo, e i suoi avvisi non arrivano più alla finestra chiusa.
- Le prove sono in tests/test_midi.py e in tests/test_in_disparte.py: sul codice di prima fallivano tutte e due.

## [3.31.59] - 2026-12-08

- Ctrl e Maiuscolo con M, il volume di prima, con uno speaker Cast che non dice il suo volume: NVDA leggeva la parola None, e il volume di prima si perdeva senza che niente cambiasse. Ora dice che il volume dello speaker non si legge, con la frase che usano già gli altri comandi del volume, e il volume di prima resta per la prossima volta. È il rilievo R61 della revisione 1 del codice.
- La prova è in tests/test_finestra.py: sul codice di prima il volume di prima si perdeva.

## [3.31.58] - 2026-12-08

- Nei dettagli di Questo PC le unità di rete restano fuori dal totale dei dischi perché Windows dice che sono di rete, e non più perché il loro tipo, nella lingua di MeTeOra, si chiama unità di rete: in una traduzione in cui due tipi avessero lo stesso nome, il totale sarebbe venuto sbagliato. È il rilievo R60 della revisione 1 del codice; oggi, in italiano, per chi usa MeTeOra non cambia niente.
- La prova è in tests/test_finestra.py: un disco e un'unità di rete con lo stesso nome di tipo. Sul codice di prima il totale le contava tutte e due.

## [3.31.57] - 2026-12-08

- MeTeOra non tiene più in memoria, per tutta la sessione, una lista per ogni cartella che ha percorso: X su un'unità intera ne lasciava una per ogni cartella del disco, anche dopo aver cambiato musica. Ora, a ogni nuova passata in una cartella con le sue sottocartelle, si tolgono le liste che nessuno usa più: restano quelle della plancia, quella che suona, quella del loop e quella che sta per suonare. Il brano che suona resta riconosciuto anche aprendo la sua cartella. È il rilievo R58 della revisione 1 del codice.
- Aprendo una cartella, i suoi file si confrontano con quelli di prima prima di tutto così come sono, e solo se differiscono senza badare alle maiuscole: prima ogni percorso si ricalcolava a ogni apertura.
- La prova è in tests/test_finestra.py: sul codice di prima falliva.

## [3.31.56] - 2026-12-08

- Nel codice della finestra i pezzi scritti due o più volte sono diventati aiuti, uno per pezzo: è il rilievo R57 della revisione 1 del codice. Per chi usa MeTeOra non cambia niente, ma una correzione futura si fa in un posto solo.
- Le prime sette voci del menu di un brano, Riproduci, gli spostamenti, Saltato e Togli dalla playlist, sono le stesse per un file e per un brano di un sito; il menu che si apre sotto la voce della plancia, quello di Applicazioni e quello di Maiuscolo+F11, si apre in un modo solo.
- Maiuscolo+Canc su un file di una lista temporanea o su una cartella vuota passa il fuoco alla voce vicina con lo stesso calcolo delle altre voci che spariscono, che sale fino al ramo che la contiene quando non resta niente accanto.
- La ricostruzione delle playlist ritrova il brano o la playlist selezionata, e riapre le playlist che erano aperte, con due aiuti al posto di tre copie; il timer dice da sé se c'era; il sottobrano che suona, e gli eventi con cui un brano parte da solo, hanno un nome solo.
- I lavori in disparte erano già una funzione sola dalla 3.31.7, che chiama al_termine anche quando il lavoro non riesce; la prova se un percorso sta sotto una cartella è arrivata con la 3.31.55.
- La prova è in tests/test_finestra.py: sul codice di prima falliva.

## [3.31.55] - 2026-12-08

- Nel codice della finestra i percorsi delle cartelle si confrontano e si accorciano al loro nome con gli strumenti di os.path, e non più con barre rovesciate scritte a mano: è il rilievo R59 della revisione 1 del codice, che segue la regola di Gabriele. Tre piccoli aiuti fanno il lavoro per tutti: il nome di una cartella, il percorso come lo confronta Windows, e se un percorso sta dentro una cartella. Per chi usa MeTeOra non cambia niente.
- Lo stesso aiuto risolve anche uno dei doppioni del rilievo R57: la prova se un percorso sta sotto una cartella era scritta a mano in tre posti.
- La prova è in tests/test_finestra.py: i tre aiuti con lettere maiuscole e minuscole, barre diritte e rovesciate, radici e condivisioni di rete. Sul codice di prima falliva.

## [3.31.54] - 2026-12-08

- Nel sottomenu Tag il valore lungo di un tag si accorcia con lo strumento comune di GBUtils, come vuole la regola del parco software: è il rilievo R56 della revisione 1 del codice. La voce resta di ottantatré caratteri al più, i tre puntini compresi; un valore che ci sta tutto, fino a ottantatré caratteri, ora si legge intero, mentre prima si tagliava già oltre gli ottanta.
- La prova è in tests/test_finestra.py: un valore di 81 caratteri intero e uno di 90 accorciato. Sul codice di prima falliva.

## [3.31.53] - 2026-12-08

- Una funzione che MeTeOra non usa, e che serve solo alle prove e al banco di prova per far partire un file, ora lo dice nel suo commento, e su una cartella che non si legge più non solleva un errore: dice che il file non c'è più, come fa il resto del programma. È il rilievo R55 della revisione 1 del codice. Per chi usa MeTeOra non cambia niente.
- La prova è in tests/test_finestra.py: un file di una cartella sparita. Sul codice di prima falliva.

## [3.31.52] - 2026-12-08

- Se Rinomina file non riesce, il brano che suonava riparte sempre: è il rilievo R54 della revisione 1 del codice. Per rinominare un file che suona, MeTeOra ferma il brano e lo fa ripartire con il nome nuovo, o con quello di prima se la rinomina non riesce; ma lo faceva ripartire solo quando mancava il permesso. Con un altro errore, come il disco tolto o un file con il nome nuovo comparso nel frattempo, la musica restava ferma, con il solo messaggio dell'errore.
- E quando il permesso manca davvero, come in una cartella di sola lettura, e il file non suonava, MeTeOra non tiene più ferma la finestra per tre secondi di tentativi: lo dice subito.
- La prova è in tests/test_finestra.py: il brano riparte dopo un errore che non è di permesso, e senza un file che suona non si aspetta. Sul codice di prima falliva.

## [3.31.51] - 2026-12-08

- Due righe pronte per le traduzioni: è il rilievo R52 della revisione 1 del codice. La riga che apre una ricerca in tutto MeTeOra, Cerco rock nelle playlist, nei dischi e in rete, avrebbe tenuto in italiano il posto della ricerca anche in un'altra lingua: ora il posto passa dal catalogo dei testi da tradurre.
- E la riga di Canc su una selezione, come Tolti 2 brani, eliminata 1 playlist, alza solo la prima lettera: prima abbassava anche tutte le altre, e in una lingua con maiuscole dentro la frase, come i nomi in tedesco, le avrebbe perse. In italiano non cambia niente.
- La prova è in tests/test_finestra.py: il posto della ricerca tradotto, il catalogo che lo contiene, e una riga di Canc con una maiuscola dentro. Sul codice di prima falliva.

## [3.31.50] - 2026-12-08

- Nel sottomenu Aggiungi alla playlist il nome di una playlist si legge com'è: è il rilievo R51 della revisione 1 del codice. Per i menu di Windows la e commerciale segna la lettera di scelta rapida, e così Rock & Blues compariva, e NVDA lo leggeva, come Rock Blues, e AC&DC come ACDC; una tabulazione nel nome ne tagliava il resto.
- Ora vale per tutte le voci dei menu che vengono dai dati, playlist e tag compresi: i tag lo facevano già, ognuno per conto suo, e ora lo fa un punto solo.
- La prova è in tests/test_finestra.py: Rock & Blues e AC&DC si leggono interi nel sottomenu. Sul codice di prima falliva.

## [3.31.49] - 2026-12-08

- F4 su una selezione non mette più due volte lo stesso file nei Preferiti: è il rilievo R50 della revisione 1 del codice. Se la selezione prendeva lo stesso file da due playlist diverse, entrava due volte, mentre F4 su una voce sola lo rifiuta perché è già nei Preferiti. Ora entra una volta, e la riga lo conta fra quelli che c'erano già.
- I Preferiti, poi, si guardano una volta sola per tutta la selezione, e non una volta per ogni brano. L'altra metà del rilievo, la selezione letta due volte, era già risolta dalla 3.31.6, che legge la selezione una volta sola.
- La prova è in tests/test_finestra.py: lo stesso file da due liste entra una volta. Sul codice di prima falliva.

## [3.31.48] - 2026-12-08

- I nomi dei segni nella riga di un tasto senza comando, come virgola, chiocciola o o accentata, ora si possono tradurre: è il rilievo R47 della revisione 1 del codice. Prima restavano sempre in italiano, e con la prima traduzione la riga Il tasto virgola non ha un comando sarebbe uscita mezza tradotta e mezza in italiano. Nelle statistiche i nomi restano in italiano, come voluto.
- I trenta nomi sono entrati nel catalogo dei testi da tradurre.
- La prova è in tests/test_finestra.py: la console usa il nome tradotto, le statistiche quello italiano, e il catalogo li contiene tutti. Sul codice di prima falliva.

## [3.31.47] - 2026-12-08

- La ricerca nella console non si confonde più quando la console si accorcia: è il rilievo R49 della revisione 1 del codice. Quando le righe più vecchie si tolgono dalla cima, MeTeOra spostava il cursore ma non il ricordo dell'ultima occorrenza trovata; dopo un taglio fra due Invio, una ricerca con un jolly in testa poteva ritrovare un pezzo della stessa occorrenza invece della seguente. Ora anche l'occorrenza si sposta, e se la sua riga è stata tolta si scorda.
- La prova è in tests/test_finestra.py: dopo il taglio l'occorrenza indica ancora lo stesso testo, e sparisce con la sua riga. Sul codice di prima falliva.

## [3.31.46] - 2026-12-08

- La plancia rifà meno conti sullo stesso dato: è il rilievo R48 della revisione 1 del codice. Per ogni voce aggiunta MeTeOra guardava tre volte se il file ha sottobrani e due volte i suoi marker; ora una volta sola. Le playlist senza filtro contavano due volte gli stessi brani, a ogni arrivo di schede, e ora una. Il colore di sfondo della selezione multipla si calcolava per ogni voce, e ora una volta per tutte.
- Da soli sono piccoli risparmi, che si sommano nelle aperture di rami con decine di migliaia di voci, quelle della issue 52; il guadagno vero lo dirà la prova 6 del collaudo, già in elenco.
- La prova è in tests/test_finestra.py: una voce nuova, l'etichetta di una playlist senza filtro e una selezione di tre voci fanno ciascuna il suo calcolo una volta. Sul codice di prima falliva.

## [3.31.45] - 2026-12-08

- Nel codice della finestra principale ogni commento è tornato sopra il suo dato: è il rilievo R46 della revisione 1 del codice. Dopo gli spostamenti di questi mesi, il commento del video stava sopra i dati dei MIDI, quello delle cartelle vuote sopra i marcatori, e due commenti della barra braille e del timer erano finiti in mezzo ad altro; due parlavano di dati che non ci sono più, e si sono tolti.
- I tre numeri dell'altezza del cruscotto hanno un nome: sei altezze del carattere, che fanno le cinque righe di sempre, almeno due in una finestra bassa, e il margine. Per chi usa MeTeOra non cambia niente. La divisione del costruttore in parti, proposta dal rilievo, aspetta il refactoring di finestra.py, il rilievo R37.
- La prova è in tests/test_finestra.py: l'altezza del cruscotto segue i suoi numeri. Sul codice di prima falliva.

## [3.31.44] - 2026-12-08

- Il beep dei livelli della plancia, quando aspetta la fine del suono di un comando, non apre più un filo a ogni cambio di livello: aspetta con un timer della finestra, come gli altri suoni rimandati. È il rilievo R45 della revisione 1 del codice.
- Nello stesso rilievo, pezzi di codice scritti due volte ora sono uno: quello che segue la ricerca per iniziale e le frecce Sinistra e Destra, il nome dei tasti con Ctrl, Alt e Maiuscolo nelle statistiche, l'inizio e la fine dei salti fra i capitoli e la lettura dei capitoli dalla scheda. Per chi usa MeTeOra non cambia niente, ma una correzione futura vale per tutti i punti insieme.
- La prova è in tests/test_finestra.py: il beep rimandato arriva senza aprire un filo. Sul codice di prima falliva.

## [3.31.43] - 2026-12-08

- Nel pacchetto compilato, la riga di un problema interno nella console indica di nuovo il punto di MeTeOra: è il rilievo R44 della revisione 1 del codice. Nel pacchetto anche la libreria di Python e quelle esterne, come mpv, vengono dalla cartella del programma, e la riga poteva indicare uno dei loro file invece di quello di MeTeOra. Ora MeTeOra riconosce i suoi file da un elenco, che una prova tiene in pari coi sorgenti. Il resoconto intero nel registro era già giusto.
- Dai sorgenti, una cartella accanto a quella di MeTeOra con lo stesso inizio del nome, come MeTeOra-lavori, non si prende più per la sua.
- La prova è in tests/test_finestra.py: random e mpv caricati dalla cartella del programma non sono di MeTeOra, e la cartella sorella nemmeno. Sul codice di prima falliva.

## [3.31.42] - 2026-12-08

- Contare le voci selezionate non le mette più in ordine: è il rilievo R42 della revisione 1 del codice. Per sapere soltanto quante erano, o se erano più d'una, MeTeOra le ordinava come nella plancia, elencando tutti i figli di ogni ramo che ne contiene una: a ogni Maiuscolo con freccia per la riga della console, due volte di fila per il cruscotto, fino a tre volte per Invio o F11 su una selezione. Con migliaia di voci selezionate in una cartella grande si sentiva.
- Ora il conto prende le voci come sono, e l'ordine si calcola solo dove serve davvero, come per suonare la selezione. Anche Ctrl con le frecce, che tiene la selezione com'è, non la ordina più.
- La prova è in tests/test_finestra.py: il conto, la riga della console, il cruscotto e Ctrl con freccia giù funzionano senza ordinare la selezione. Sul codice di prima falliva.

## [3.31.41] - 2026-12-08

- Mandare un file nel cestino con Questo PC molto aperto non costa più un giro di tutta la plancia: è il rilievo R41 della revisione 1 del codice. Dopo ogni file nel cestino, per segnare da ricontare le cartelle che lo contenevano, MeTeOra scorreva tutte le voci di Questo PC e di Questa rete, file compresi, per poi tenere le sole cartelle.
- Ora le cartelle arrivano dal giro che già serve ai conti delle etichette, e che nei file non entra.
- La prova è in tests/test_finestra.py: le cartelle da ricontare si segnano senza scorrere i file. Sul codice di prima falliva.

## [3.31.40] - 2026-12-08

- Le cifre in apice, come ² e ³, non danno più un problema interno: è il rilievo R40 della revisione 1 del codice. Il controllo «è una cifra» di Python vale anche per loro, ma poi la conversione in numero le rifiuta. Con una tastiera che ha un tasto per ², come quella francese, quel tasto dava un problema interno nella console invece di dire che non ha un comando; nelle statistiche dei tasti senza comando sarebbe stato descritto come una delle prime dieci playlist.
- Lo stesso difetto c'era in altri sei punti, che ho corretto insieme: l'anno letto dai tag, che con un anno scritto in apice fermava la lettura della scheda; il filtro, che con «y>²» dava un problema interno invece della spiegazione; il numero dei marker automatici; l'anno degli indirizzi in rete; le risposte delle radio e le richieste di un pezzo di file allo speaker Cast. Ora conta come cifra solo da 0 a 9.
- Le prove sono in tests/test_finestra.py, con i tasti ² e ³, e in tests/test_indirizzi.py, con gli altri sei punti e le statistiche. Sul codice di prima fallivano tutte e due.

## [3.31.39] - 2026-12-08

- Il riconoscimento dei caratteri non usa più un metodo che i pacchetti winrt hanno dichiarato in disuso: è il rilievo R39 della revisione 1 del codice. L'immagine da far leggere a Windows nasceva con create_copy_with_alpha_from_buffer, che oggi è solo un sinonimo tenuto per compatibilità; un aggiornamento di winrt che lo togliesse avrebbe fermato i sottotitoli a immagini e il testo del karaoke dal video.
- Ora l'immagine nasce con create_copy_from_buffer, con lo stesso formato e lo stesso alfa premoltiplicato.
- La prova è in tests/test_ocr.py: l'immagine nasce senza avvisi di disuso, con formato e alfa giusti, e il riconoscimento vero di una scritta passa anche con gli avvisi trattati come errori. Sul codice di prima falliva.

## [3.31.38] - 2026-12-08

- Una prova che a volte falliva senza motivo ora è sicura: è il rilievo R38 della revisione 1 del codice. La prova delle durate nella plancia metteva la scheda di un file direttamente nello schedario, e l'etichetta si rifaceva solo se il filo dello schedario aveva già annotato da sé una variazione per quel file: con la macchina carica non succedeva in tempo, e la suite si fermava su un rosso falso.
- Ora la prova aspetta il filo dello schedario, lascia che la finestra prenda le sue variazioni, e fa arrivare la scheda dalla strada vera, che la annota. Il programma non cambia.
- Il controllo: la forma di prima, con il filo dello schedario già finito, fallisce sempre; quella nuova passa ogni volta.

## [3.31.37] - 2026-12-08

- La release non può più portare agli utenti i dati di chi la compila: è il rilievo R36 della revisione 1 del codice, con la scelta di Gabriele. Le liste di ciò che resta fuori dallo zip e dall'installatore non conoscevano yt-dlp con le sue cartelle di passaggio, QuickJS, le Registrazioni e la lingua scelta: se l'eseguibile si provava dentro dist prima di comprimere, lo zip avrebbe portato registri e registrazioni, e l'aggiornamento automatico avrebbe sostituito a ogni utente il suo yt-dlp aggiornato con uno più vecchio.
- Ora zip_maker.py, se accanto all'eseguibile trova dati di una prova, non crea l'archivio e dice quali sono, da togliere o da rifare con una compilazione nuova. Escluderli soltanto non bastava: GBUtils toglie le cartelle con quel nome a qualunque profondità, e con QuickJS sarebbe sparita dalla release anche la sua licenza, in licenze\quickjs. Fra le esclusioni di serie entrano tutti i file che cominciano con «MeTeOra - », non più i soli .json.
- MeTeOra.iss esclude le stesse cartelle e la lingua scelta, solo accanto all'eseguibile: la licenza resta.
- Le prove sono nel file nuovo tests/test_esclusioni.py: ogni cartella che il codice scrive accanto all'eseguibile sta nelle liste di zip_maker e dell'installatore, e zip_maker si ferma davanti a una dist sporca senza scambiare la licenza per un dato. Sul codice di prima fallivano tutte e due.

## [3.31.36] - 2026-12-08

- Cancellare, importare o eliminare i marker di molti file non ferma più la finestra: è il rilievo R35 della revisione 1 del codice, l'ultima parte della issue 52 che la revisione aveva trovato. Dopo ogni salvataggio dei marker, MeTeOra rinfrescava nella plancia le voci di un file per volta, e ogni file scorreva tutta la plancia: con la plancia molto aperta e i marker di qualche centinaio di file, il tempo cresceva col prodotto dei due numeri. Succedeva cancellando tutti i marker, importandoli, eliminando quelli scelti, alla pulizia dei file spariti e dopo una rinomina.
- Ora una passata sola della plancia raccoglie le voci di tutti i file cambiati, e poi si rifanno come prima, col fuoco che ritrova il suo marker o il suo capitolo.
- La prova è in tests/test_finestra.py: i marker di tre file si rinfrescano con una passata sola, e i rami dei file nascono e spariscono con i loro marker. Sul codice di prima le passate erano tre.

## [3.31.35] - 2026-12-08

- Il cambio di brano non percorre più tutta la plancia: è il rilievo R34 della revisione 1 del codice, un'altra parte della issue 52. A ogni fine brano, a ogni seguente preparato per la dissolvenza e a ogni passaggio, MeTeOra cercava la voce di ciò che suona passando tutte le voci della plancia, anche quelle dei rami chiusi; con la riproduzione casuale, per ognuna risaliva anche tutti i rami che la contengono. Con la plancia molto aperta era un vuoto che si sentiva a ogni cambio di brano, più lungo col casuale.
- Ora la voce di ciò che suona arriva subito dall'indice delle voci per file, quello che già serve a In riproduzione; se lo stesso brano si vede in due voci, vince la prima scendendo, come prima. I candidati del casuale e il conto dei brani da suonare si cercano scendendo come con la freccia giù, che nei rami chiusi non entra.
- La prova è in tests/test_finestra.py: con una playlist da 200 brani chiusa, la voce che suona e i candidati si trovano senza passare tutta la plancia. Sul codice di prima falliva.

## [3.31.34] - 2026-12-08

- Maiuscolo e Ctrl con le frecce non percorrono più tutta la plancia a ogni pressione: è il rilievo R33 della revisione 1 del codice, una parte della issue 52. Per capire dov'è l'ancora della selezione, MeTeOra cercava prima tutto in avanti e poi tutto all'indietro: allargando la selezione verso il basso, con l'ancora sopra, ogni pressione scendeva fino all'ultima voce della plancia, e con Questo PC aperto tutto erano decine di migliaia di voci prima che il fuoco si muovesse e NVDA parlasse.
- Ora le due direzioni avanzano un passo per volta, alternate, e la ricerca si ferma appena trova l'ancora: i passi sono la distanza fra le due voci, non la misura della plancia. Lo stesso vale per il clic con Maiuscolo.
- La prova è in tests/test_finestra.py: su una playlist di 300 brani, un cammino di due voci verso l'alto faceva 310 passi, e ora ne fa al massimo 4.

## [3.31.33] - 2026-12-08

- MeTeOra impegna molta meno memoria: è il rilievo R32 della revisione 1 del codice, con la scelta di Gabriele di misurare su una copia. La causa dei 1,6-2,3 GB visti all'avvio era OpenBLAS, la libreria di calcolo che sta dentro numpy e dentro scipy: appena si carica prepara un buffer per ogni filo del processore. Sul Gigante, con 32 fili, erano 757 MB per numpy e altri 800 per scipy, quando GBUtils carica i filtri dei suoni; memoria impegnata e mai usata, perché né MeTeOra né GBUtils fanno i prodotti fra matrici che OpenBLAS accelera.
- Ora meteora.py limita OpenBLAS a un filo prima di ogni altro import, e numpy più scipy impegnano 111 MB. Misurato su una copia del programma e dei dati di Gabriele, sul desktop nascosto e a volume zero: con le stesse impostazioni e la ripresa di un video di YouTube, la memoria privata a regime scende da 1319 a 552 MB, e all'avvio, prima del video, è di 330 MB. Chi ha già scelto un numero di fili nel suo ambiente, con la variabile OPENBLAS_NUM_THREADS, tiene il suo.
- Il resto delle misure conferma la lettura del codice: lo schedario carico occupa circa 120 MB, la pulizia dell'avvio una cinquantina, che restituisce quando finisce.
- La prova è in tests/test_moduli.py: il limite messo prima di ogni import, e quello dell'ambiente rispettato. Sul codice di prima falliva.

## [3.31.32] - 2026-12-08

- Lo schedario si salva senza fermare la finestra: è il rilievo R31 della revisione 1 del codice, con la scelta di Gabriele. A ogni coda vuota, per esempio dopo una cartella nuova aperta in Questo PC o un file cambiato e riletto, MeTeOra riscriveva tutto lo schedario nel filo della finestra: con le 125 mila schede di Gabriele, 30 MB, la finestra e NVDA restavano fermi per quasi un secondo sul Gigante, e di più sulle macchine più lente.
- Ora il testo si prepara con il codificatore in C di Python, che ci mette un terzo del tempo, e la scrittura la fa un filo a parte, come per le statistiche. Si salva ancora a ogni coda vuota; se la scrittura di prima non ha finito, quella nuova si salta, e lo schedario resta da salvare per la volta dopo o per l'uscita, che aspetta il filo e scrive. Il file è lo stesso di prima.
- Se il disco rifiuta la scrittura, la console lo dice come prima, e lo schedario resta da salvare.
- Le prove sono in tests/test_indirizzi.py: la scrittura in un filo a parte, quella che non si accavalla alla precedente, e il guasto del disco. Sul codice di prima fallivano tutte e tre.

## [3.31.31] - 2026-12-08

- Con la cartella delle registrazioni o il banco dei suoni su un disco di rete spento, o su un disco esterno staccato, MeTeOra non si ferma più: è il rilievo R30 della revisione 1 del codice, con la scelta di Gabriele. Aprire le impostazioni controllava i due percorsi nel filo della finestra, che restava fermo per il tempo di attesa di Windows, decine di secondi in cui NVDA non diceva niente e i tasti non rispondevano.
- Ora le righe Cartella delle registrazioni e Banco dei suoni MIDI dicono l'ultimo esito noto, e il controllo si fa in disparte, a ogni apertura delle impostazioni: quando arriva un esito diverso, la riga della finestra aperta si riscrive da sola, per esempio con «che non si trova».
- Il ramo Registrazioni della plancia, Ctrl e Maiuscolo con R e la voce Riproduci del suo menu leggono una cartella in rete come i rami di rete: con il lettore di rete, che non aspetta più di otto secondi. Se la cartella non risponde, il ramo resta chiuso, la console lo dice, e riaprendolo si riprova.
- Le prove sono in tests/test_finestra.py: le righe senza domande al disco nel filo della finestra, e la riga riscritta all'arrivo dell'esito; il ramo delle registrazioni in rete che non risponde. Sul codice di prima fallivano tutte e due.

## [3.31.30] - 2026-12-08

- Il passo dei salti si legge allo stesso modo dal comando e dalle impostazioni: è il rilievo R29 della revisione 1 del codice, con la scelta di Gabriele. Ctrl e Maiuscolo con Q ed E rifiutavano un passo sotto 0,1 secondi, con una frase loro; il campo delle impostazioni lo porta a 0,1 e lo dice. Ora anche il comando lo porta a 0,1 e lo dice, e per un testo sbagliato usa le frasi del campo. La frase che diceva «non è un numero di secondi valido; il passo resta» non c'è più.
- Riaccendere il video dalle impostazioni riapre la finestra chiusa con Esc per il brano in corso, come fanno Maiuscolo e Ctrl con F1; prima poteva restare nascosta fino al brano dopo.
- Nel codice, una voce delle impostazioni dimenticata nel campo o nell'applicazione ora è un errore, e una prova le guarda tutte: prima diventava in silenzio il campo delle righe della console, o rifaceva aspetto e colori. Le righe della finestra delle impostazioni si riscrivono tutte con un metodo solo, al posto di sei copie dello stesso blocco.
- Le prove sono in tests/test_finestra.py: ogni voce con la sua riga, il suo campo e la sua applicazione, il video riacceso dalle impostazioni, il passo di salto dal comando. Sul codice di prima fallivano tutte e quattro.

## [3.31.29] - 2026-12-08

- Un Invio tenuto giù un attimo di troppo sul comando che apre un dialogo non preme più niente nel dialogo: è il rilievo R28 della revisione 1 del codice. NVDA, nei campi di testo, rimanda il tasto tenuto giù come pressioni nuove, che Windows non segna come ripetizioni: l'invito al caffè, la proposta dell'aggiornamento e le statistiche potevano richiudersi subito, e nelle impostazioni, nella scelta da una lista e nei marcatori l'Invio poteva aprire la prima voce.
- Ora tutti i dialoghi di MeTeOra usano GuardiaInvio di GBwx, come Orologic: un Invio vale se arriva dopo una breve grazia, che dipende dalla ripetizione dei tasti impostata in Windows, contata dall'apertura del dialogo e dall'Invio precedente. Valgono anche la domanda con Sì e No e il campo di testo da una riga.
- Nelle statistiche, durante una ricerca, Invio passa all'occorrenza seguente anche premuto più volte di fila, come prima.
- Le prove sono in tests/test_guardia_invio.py. Sul codice di prima fallivano tutte, tranne quella della ricerca nelle statistiche, che controlla il comportamento rimasto uguale.

## [3.31.28] - 2026-12-08

- Il testo dei video karaoke si cerca nell'archivio LRCLIB anche sui PC dove Windows non conosce ancora il certificato del sito: è il rilievo R27 della revisione 1 del codice. La richiesta ora passa da contesto_ssl di GBUtils, come gli scaricamenti della 3.31.27; prima, su quei PC, MeTeOra diceva che l'archivio non risponde e leggeva dal video così com'è.
- Una risposta dell'archivio che MeTeOra non sa usare, come un testo che non è testo, non ferma più la lettura del video: vale come un archivio che non risponde, e le righe si leggono dal video. Prima il filo della lettura si chiudeva, e il karaoke taceva fino al brano dopo.
- Le prove sono in tests/test_karaoke_dal_video.py: la richiesta con contesto_ssl e le voci strane scartate, e la lettura che va avanti con un testo dell'archivio che non si sa usare. Sul codice di prima fallivano tutte e due.

## [3.31.27] - 2026-12-08

- Le connessioni sicure di MeTeOra riconoscono anche i certificati che Windows non ha ancora incontrato: è il rilievo R26 della revisione 1 del codice. Gli scaricamenti di yt-dlp, QuickJS, FluidSynth e dei banchi di suoni, la ricerca dell'ultima versione di yt-dlp, le radio di radio-browser, i sottotitoli e la prova dei flussi di YouTube usavano solo l'archivio dei certificati di Windows; su un PC dove nessun programma Microsoft aveva mai visitato quei siti, la connessione poteva fallire con un errore di certificato. Ora passano da contesto_ssl di GBUtils, che aggiunge i certificati di certifi, come già fa Orologic.
- Gli scaricamenti dei componenti usano scarica di GBUtils al posto di una sua copia ridotta.
- I banchi di suoni vanno direttamente sul disco, in un file .parziale controllato prima di prendere il nome vero: FluidR3, 148 MB, prima occupava in memoria circa 300 MB, pesanti su un PC da 8 GB.
- Le prove sono in tests/test_scaricamenti_sicuri.py: lo scaricamento attraverso scarica di GBUtils, il banco scritto sul file parziale, le connessioni di radio e degli indirizzi con contesto_ssl. Sul codice di prima fallivano tutte e quattro.

## [3.31.26] - 2026-12-08

- Nei video karaoke, chi torna indietro per risentire una riga la risente: è il rilievo R25 della revisione 1 del codice, con la scelta di Gabriele. MeTeOra ricordava ciò che era sullo schermo e ciò che aveva appena detto legandolo alla posizione nel video, e dopo un salto indietro tutto il tratto già letto risultava appena detto. Col testo trovato su LRCLIB il tratto riletto restava muto; senza, le righe si ridicevano: due comportamenti opposti.
- Ora, quando il video torna indietro di più di mezzo secondo, lo schermo e le righe dette si dimenticano, e il tratto si ridice in tutti e due i casi.
- Le prove sono in tests/test_karaoke_dal_video.py: la lettura intera con il salto indietro e il testo dell'archivio, le righe sullo schermo e i testi da dire con l'archivio e senza. Sul codice di prima fallivano tutte e tre.

## [3.31.25] - 2026-12-08

- Nei video karaoke che scrivono il testo una parola alla volta, quando LRCLIB non ha la canzone, la voce non ripete più le parole già dette: è il rilievo R24 della revisione 1 del codice. Di una riga che cresce si dicono solo le parole nuove, ma dalla seconda crescita in poi MeTeOra confrontava la riga con il primo pezzo detto, non con l'ultimo: MAY BE, poi PARTED, poi PARTED FOR, poi PARTED FOR YEARS.
- Ora si confronta con il pezzo più lungo già detto, e si sente MAY BE, PARTED, FOR, YEARS.
- La prova è in tests/test_karaoke_dal_video.py; sul codice di prima falliva.

## [3.31.24] - 2026-12-08

- Il testo salvato di un video karaoke tiene il tempo giusto anche dopo un salto indietro: è il rilievo R23 della revisione 1 del codice. Le righe lette a meno di un secondo l'una dall'altra si salvano insieme, all'istante della prima; ma il confronto valeva anche all'indietro, e la prima riga letta dopo un salto indietro finiva nel gruppo di prima, molto più avanti nel brano. Nel file del testo quella riga aveva l'istante sbagliato, e il tratto dove stava davvero risultava già letto: ai prossimi ascolti si sentiva nel momento sbagliato, senza correggersi più.
- Ora le righe si uniscono solo in avanti.
- La prova è in tests/test_karaoke_dal_video.py; sul codice di prima falliva.

## [3.31.23] - 2026-12-08

- Uno speaker Cast che non risponde si lascia per davvero: è il rilievo R22 della revisione 1 del codice. Con la versione di pychromecast che MeTeOra usa, la libreria degli speaker Cast, l'attesa scaduta solleva un errore invece di tornare in silenzio, e MeTeOra non lo prendeva: la console diceva in inglese Non riesco a collegarmi a GabryBar: Execution of wait timed out after 20.0 s., invece di GabryBar non risponde, e la connessione restava aperta a riprovare per sempre, una in più a ogni riprova dello speaker atteso. Quando lo speaker tornava, quelle connessioni orfane si collegavano accanto a quella buona.
- Ora la console dice GabryBar non risponde, e la connessione che non ha risposto si chiude.
- La prova è in tests/test_trasmissione.py, con un'attesa finta che scade come quella vera; sul codice di prima falliva.

## [3.31.22] - 2026-12-08

- Un MIDI rovinato non suona più tre minuti di silenzio: è il rilievo R21 della revisione 1 del codice. FluidSynth legge il file solo quando comincia a renderlo, e un MIDI rovinato, troncato, vuoto, di solo testo o addirittura mancante passava i primi controlli: MeTeOra lo suonava per tutta la durata, quella letta dal file o tre minuti di riserva, senza una parola, sul PC e allo speaker Cast. In una playlist sembrava che MeTeOra si fosse fermato.
- Ora il primo pezzo si rende subito, e se FluidSynth ha già finito senza aver trovato niente da suonare il brano non si apre: la console dice che non riesce a suonarlo, e la playlist va avanti come con ogni altro file che non si apre.
- Anche i SID, i MIDI e le musiche delle console che non si aprono arrivano a mpv nel modo che conosce. Prima l'errore si perdeva dentro python-mpv, la libreria che collega MeTeOra a mpv, e l'esito restava affidato al caso.
- Le prove sono in tests/test_midi_rovinato.py, con il FluidSynth che MeTeOra ha scaricato e un piccolo banco vero: quattro MIDI rovinati, uno mancante, il synth che torna alla scorta e il motore che dice l'errore; un MIDI buono fissa il comportamento di sempre. Sul codice di prima fallivano tutte, tranne quella del MIDI buono.

## [3.31.21] - 2026-12-08

- Dopo un salto lontano in un SID, scegliere un altro brano non lascia più nel silenzio: è il rilievo R20 della revisione 1 del codice. Il flusso con cui MeTeOra passa a mpv i SID, i MIDI e le musiche delle console non si poteva interrompere: dopo un salto a un punto non ancora reso, mentre la console diceva Il SID si prepara fino a 7:30, circa 22 secondi, quel lettore non eseguiva né stop né il brano nuovo finché la resa non arrivava al punto. Con la dissolvenza spenta si restava nel silenzio fino a mezzo minuto, con la console che aveva già annunciato il brano nuovo; con la dissolvenza accesa il brano nuovo partiva sull'altro lettore, ma il primo restava occupato. La misura del rilievo: 27,5 secondi prima, 0,13 dopo.
- Ora il flusso si lascia interrompere: quando mpv lo lascia, la lettura che aspetta torna subito. Gli altri flussi che leggono la stessa resa, come quello della dissolvenza, continuano ad aspettarla.
- Le prove sono in tests/test_flusso_annullato.py: la lettura che aspetta e si sveglia, la lettura dopo l'interruzione, l'altro flusso sulla stessa resa e l'intestazione del WAV, che fissa il comportamento di sempre. Sul codice di prima fallivano le prime tre.

## [3.31.20] - 2026-12-08

- Maiuscolo+Canc lascia il file che il motore tiene aperto come fa Rinomina file: è il rilievo R19 della revisione 1 del codice. Prima fermava il brano in corso solo se il nome coincideva lettera per lettera, maiuscole comprese; non scartava il brano seguente già preparato per il passaggio; provava subito a mandare il file nel cestino, mentre mpv lo chiude un attimo dopo, e così poteva dire Non riesco a mandare nel cestino con la musica ormai ferma; e saltava ciò che fa V, per cui per le statistiche il brano restava in corso, e la finestra del video non sapeva dello stop.
- Ora il brano che suona si ferma come con V, senza sfumare; il seguente preparato e chi esce da una sfumatura lasciano il file; e se il motore lo teneva, il cestino si riprova per qualche istante, come la rinomina. Un file che il motore non teneva non si riprova: l'errore arriva subito, come prima.
- Le riprove della rinomina e del cestino sono ora un aiuto solo.
- Le prove sono in tests/test_cestino_del_brano_che_suona.py: il nome con le maiuscole diverse, il seguente preparato, le riprove, il file che nessuno tiene e la selezione con il brano che suona. Sul codice di prima fallivano quattro su cinque; quella del file che nessuno tiene fissa il comportamento di sempre.

## [3.31.19] - 2026-12-08

- Dopo Rinomina file le voci della plancia restano al passo con il nome nuovo: è il rilievo R18 della revisione 1 del codice. Le voci di Questo PC, della rete, dei Risultati, dei File aperti e delle Registrazioni restavano conosciute sotto il nome vecchio, e i rinfreschi fatti per un solo file non le trovavano più. Così, dopo aver rinominato dalla cartella il file che suonava, al brano seguente la sua voce continuava a dire In riproduzione, e NVDA ne leggeva due; un file rinominato e poi suonato non lo diceva, finché un rinfresco intero non rimetteva a posto.
- Ora le voci passano al nome nuovo insieme al file, e con loro il ricordo del brano annunciato.
- Le prove sono in tests/test_rinomina_voci.py: le voci sotto il nome nuovo, l'etichetta rinfrescata per il solo file, il brano annunciato, e la voce tolta che lascia l'indice. Sul codice di prima fallivano le prime tre.

## [3.31.18] - 2026-12-08

- Canc sulla selezione segue le regole di Canc su una voce sola: è il rilievo R17 della revisione 1 del codice. Prima le differenze erano tre. Le radio di radio-browser, che Canc da sola non toglie, sparivano dalla lista in memoria. Le radio delle Recenti tolte restavano nella plancia, con l'etichetta Recenti ferma al numero di prima, e X su una di loro diceva un posto senza numero. Le playlist dei siti negli Indirizzi venivano ignorate in silenzio.
- Ora le radio di radio-browser restano, e la riga finale dice quante; se la selezione ha soltanto quelle, la console dice la frase di Canc su una radio sola.
- Le radio delle Recenti e i contenuti trovati tolti escono anche dalla plancia, e la riga del loro ramo si aggiorna.
- Le playlist dei siti si tolgono dagli Indirizzi insieme alle altre. Se sono soltanto loro la domanda è Togliere dagli Indirizzi, che ricorda che si riaprono dal loro indirizzo; insieme alle tue, la domanda di sempre lo aggiunge in fondo.
- Le prove sono in tests/test_canc_selezione.py: le Recenti, le radio di radio-browser da sole e con un brano, le playlist dei siti da sole e con una tua, e quella tua da sola, che fissa la domanda di sempre. Sul codice di prima fallivano le prime cinque.

## [3.31.17] - 2026-12-08

- Nelle statistiche, sotto La salute, due righe nuove, che compaiono solo quando hanno un conto: le cartelle lette con le sottocartelle, con quante di quelle letture sono state interrotte con V, e i passi della chiusura non riusciti. I conti si raccolgono già dalla 3.31.6 e dalla 3.31.11, nate dai rilievi R6 e R11 della revisione 1 del codice; mancava la riga che li dicesse.
- La prova è in tests/test_statistiche.py.

## [3.31.16] - 2026-12-08

- Maiuscolo+Canc non prova più a mandare nel cestino un indirizzo in rete: è il rilievo R16 della revisione 1 del codice. Su una radio, un brano di un sito o un contenuto in rete chiedeva di mandare nel cestino di Windows il file https://..., con Sì fermava il flusso che suonava e poi diceva che non riusciva a mandarlo nel cestino.
- Ora risponde subito che l'indirizzo non è un file e non va nel cestino, e che Canc lo toglie dalla lista; niente domanda, e quello che suona continua.
- Con la selezione gli indirizzi restano fuori: la domanda conta soltanto i file, e la riga finale dice quanti indirizzi sono rimasti. Se la selezione ha soltanto indirizzi, lo dice senza chiedere niente.
- Le prove sono in tests/test_indirizzi_nel_cestino.py: l'indirizzo da solo mentre suona, la selezione di soli indirizzi, quella mista e quella di soli file, che fissa il comportamento di sempre. Sul codice di prima fallivano le prime tre.

## [3.31.15] - 2026-12-08

- Il loop A-B segue i brani che escono dalla lista, da qualunque strada escano: è il rilievo R15 della revisione 1 del codice. Canc su un brano guardava il loop, ma il cestino su un file di cartella e il cestino sulla selezione no: se il brano cestinato era il punto A, il Maiuscolo con X seguente nella stessa lista finiva in un problema interno nella console invece di mettere il punto B; se erano già messi tutti e due, il loop restava acceso per Maiuscolo con X ma non limitava più niente e le etichette non lo mostravano.
- Ora Canc, Canc sulla selezione, il cestino, il cestino sulla selezione e la pulizia dei brani spariti passano tutti da un solo controllo: se esce il punto A il loop si toglie, se esce il punto B resta il punto A, pronto per un punto B nuovo. Canc sulla selezione, prima, toglieva tutto il loop anche quando usciva soltanto il punto B: ora fa come Canc su un brano.
- Se un loop si trovasse comunque senza il suo punto A, Maiuscolo con X lo rifà dal brano scelto, con la frase di sempre del punto A.
- Le prove sono in tests/test_loop.py: il punto A e il punto B nel cestino, la selezione nel cestino, Canc sulla selezione e il loop rimasto senza punto A. Sul codice di prima fallivano tutte e cinque.

## [3.31.14] - 2026-12-08

- Il loop A-B non resta più bloccato quando la lista del punto A sparisce: è il rilievo R14 della revisione 1 del codice. Il punto A messo da solo restava anche se la sua lista non si poteva più raggiungere: una playlist eliminata, la lista di una cartella rifatta perché i suoi file erano cambiati, i Risultati sostituiti da una ricerca nuova. Da lì Maiuscolo con X rispondeva su ogni brano Il punto A sta in quella lista: il punto B va su un brano della stessa lista, ma di quella lista non c'era più una voce, e il loop non si poteva né mettere né togliere fino al riavvio; per una cartella riletta la frase nominava proprio la cartella in cui si era.
- Ora, se il punto A da solo non ha più un posto, Maiuscolo con X lo lascia e mette il punto A sul brano scelto, con la frase di sempre. Se la lista del punto A c'è ancora, la frase che chiede il punto B nella stessa lista resta com'era.
- Eliminare una playlist, da sola o con la selezione, toglie anche il suo loop.
- Le prove sono in tests/test_loop.py: la playlist eliminata nei due modi, la cartella rifatta, i Risultati sostituiti, e le due liste che si raggiungono ancora, dall'archivio o da una voce della plancia. Sul codice di prima ne fallivano quattro su sei, le due che fissano il comportamento di sempre passavano.

## [3.31.13] - 2026-12-08

- La pulizia all'avvio non toglie più in un colpo tutte le voci di un disco o di una cartella di rete che risponde vuota: è il rilievo R13 della revisione 1 del codice, con le scelte di Gabriele. La protezione dai dischi sbagliati valeva per le lettere, che hanno un'identità; una cartella di rete scritta per esteso, come quella dell'Iliadbox, che rispondesse senza il disco dietro, o con un altro disco con lo stesso nome, avrebbe fatto togliere tutti i suoi brani da playlist, Preferiti, marker, punti da riprendere e statistiche. E per una lettera già riconosciuta la regola della metà valeva solo la prima volta.
- Ora, per tutte le radici, lettere e cartelle di rete: se ne manca più della metà delle voci controllate, e insieme almeno 30, la pulizia la tiene, non toglie niente e lo dice in fondo alla sua riga, per esempio Tenuta E:: mancano 40 delle sue 50 voci, troppe per toglierle da sola, e restano tutte. Per toglierle davvero, Togli le voci mancanti nel menu di E: nella plancia.
- Togli le voci mancanti è una voce nuova del menu dell'unità in Questo PC, o della cartella di rete, e compare solo se l'ultima pulizia l'ha tenuta. Chiede conferma, con No predefinito: con Sì la pulizia del prossimo avvio toglie le voci mancanti di quella radice anche se sono tante; se intanto la radice non risponde, la richiesta resta per la volta dopo. Il riscontro ha il suono di un'impostazione cambiata.
- Due righe nuove nelle statistiche, sezione La salute, solo se il loro conto non è zero: le radici tenute dalla pulizia e quelle liberate a mano.
- Il manuale, nel capitolo della pulizia, ha un paragrafo nuovo.
- Le prove sono in tests/test_pulizia.py, con la soglia, la metà esatta, la condivisione vuota e le radici chieste a mano, e in tests/test_radici_tenute.py, con la riga, il menu, la domanda, le impostazioni e le statistiche.

## [3.31.12] - 2026-12-08

- Le playlist fatte dopo un guasto del loro file non si perdono più al secondo avvio: è il rilievo R12 della revisione 1 del codice, con la scelta di Gabriele. Quando MeTeOra - Playlist.json non si legge, MeTeOra parte senza playlist e salva quelle nuove accanto, in MeTeOra - Playlist.json.nuovo. Fino alla 3.31.11 quel file non si rileggeva: alla volta dopo, se il file vero era ancora rovinato, MeTeOra ripartiva di nuovo da vuoto, e il primo salvataggio, che parte anche solo ascoltando una radio, riscriveva il .nuovo con l'archivio quasi vuoto, senza avviso.
- Ora il .nuovo si rilegge finché il file vero resta illeggibile, come già succedeva per impostazioni, marker e statistiche, e la console lo dice: Il file delle playlist non si legge, col motivo, e Riparto da quelle salvate in MeTeOra - Playlist.json.nuovo. Al primo guasto la riga di sempre dice in più dove vanno le playlist nuove. Riparato il file vero, vale quello. Il manuale, nel capitolo Un file che non si legge, è aggiornato.
- Le prove sono in tests/test_file_malformati.py: il primo guasto, il .nuovo riletto, il .nuovo rovinato a sua volta, il file vero riparato, e tre avvii di MeTeOra di fila con il file rovinato, in cui la playlist fatta dopo il guasto resta.

## [3.31.11] - 2026-12-08

- La chiusura di MeTeOra arriva in fondo anche se uno dei suoi passi si guasta: è il rilievo R11 della revisione 1 del codice. Chiudendo, MeTeOra ferma una ventina di cose, dalla barra dei comandi ai lettori di rete, dal contatore allo schedario, prende il punto da riprendere, distrugge la finestra del video e la vista del karaoke, e salva. Tutta la sequenza era senza protezione: un errore in una fermata qualunque la interrompeva lì, la finestra restava aperta ma non rispondeva più a niente, e un secondo Esc la chiudeva senza salvare e senza chiudere il motore. Non ho trovato un caso che lo facesse accadere: mancava la difesa.
- Ora ogni passo è protetto per conto suo: se si guasta, il guasto va nel registro e la chiusura prosegue col passo dopo. La finestra si chiude comunque.
- I salvataggi che non aspettano nessun lavoro in disparte, cioè playlist, posizioni dei file lunghi, marker, dischi della pulizia e impostazioni con la ripresa, si fanno subito, prima delle fermate e prima di distruggere le finestre: se wx dovesse cadere distruggendone una, i dati sono già sul disco. Prima le impostazioni, e con loro il punto da riprendere, si salvavano dopo. Lo schedario e le statistiche restano in fondo, perché vengono dopo i loro lavori.
- Un salvataggio che non riesce per un errore diverso da quelli del disco ora si dice come gli altri, nella finestra MeTeOra non è riuscito a salvare, e non ferma i salvataggi che vengono dopo: prima si prendevano solo gli errori del disco.
- Un contatore nuovo nelle statistiche salvate, passi_della_chiusura_non_riusciti, conta i passi guasti; non ha ancora una riga nelle pagine delle statistiche.
- Le prove sono in tests/test_chiusura.py: dodici passi fatti guastare a turno e quattro insieme, le finestre che non si distruggono, l'ordine dei salvataggi, i quattro salvataggi con un errore imprevisto, il suono dell'uscita che non parte. Sul codice di prima fallivano tutte e ventidue.

## [3.31.10] - 2026-12-08

- La chiusura che aspetta il salvataggio di una registrazione non resta più ferma se il resoconto della registrazione si guasta: è il rilievo R10 della revisione 1 del codice. Con una registrazione aperta MeTeOra rimanda la chiusura, salva in disparte e si chiude da sé appena ha finito. Il passo che lo fa chiudere stava in fondo ai due metodi che raccontano la registrazione finita, dopo il conto, i marker, il ramo Registrazioni e la riga della console: un errore in uno qualunque di quelli lo saltava, e MeTeOra restava aperto, col lettore fermo e Windows che non poteva spegnersi, a dire che si sarebbe chiuso appena salvato tutto. Nessuno riprovava.
- Ora quel passo si fa comunque, in un finally: il guasto arriva nella console come problema interno e nel registro, e MeTeOra si chiude. Lo stesso per la riprova dell'attesa finita senza aver scritto niente.
- Il ramo Registrazioni regge un file che sparisce mentre si mettono in ordine le date, per esempio le parti di una registrazione che si uniscono in disparte: prima la data si chiedeva dopo aver guardato se il file c'era, e fra le due cose il file poteva andarsene. Era uno dei modi di arrivare al guasto di sopra. Il file sparito va in fondo all'elenco.
- Le prove sono in tests/test_registrazioni.py: il guasto in ognuno dei quattro passi del resoconto, per la registrazione fermata e per quella finita da sé, la riprova fallita, il controllo che senza guasti MeTeOra si chiuda una volta sola, e il file che sparisce. Sul codice di prima ne fallivano dieci su undici.

## [3.31.9] - 2026-12-08

- MeTeOra parte anche se la ripresa salvata nelle impostazioni è rovinata: è il rilievo R9 della revisione 1 del codice. La ripresa è ciò che suonava alla chiusura, col suo punto, e all'avvio torna in pausa. Era la sola impostazione fatta di più dati senza un controllo suo: bastava che fosse un dizionario. Un percorso che non era un testo, o un punto che non era un numero, facevano cadere MeTeOra a ogni avvio, prima ancora che la finestra entrasse nel suo ciclo, finché la voce non si toglieva a mano dal file.
- Ora la ripresa si controlla come le altre impostazioni: percorso, tipo e cartella sono testi, numero, sottobrano e indice interi da zero in su, il punto un numero vero, né infinito né fuori misura. Se un dato non è del suo tipo la ripresa si scarta, e MeTeOra parte senza riprendere; il resto delle impostazioni resta. Le riprese salvate dalle versioni di prima, che hanno meno dati, valgono come sempre.
- Un punto appena sotto lo zero riparte da zero.
- In più, un guasto che la ripresa dovesse incontrare lo stesso non ferma più l'avvio: va nel registro, la console lo dice come problema interno, e MeTeOra parte.
- Le prove sono in tests/test_file_malformati.py: ventidue riprese rovinate e nove buone, l'avvio di MeTeOra con quattro delle rovinate, e la ripresa che si guasta dopo il caricamento.

## [3.31.8] - 2026-12-08

- MeTeOra parte, e lo dice, anche se il file delle playlist è un JSON valido ma di un'altra forma: è il rilievo R8 della revisione 1 del codice. Un file rovinato da una modifica a mano può restare JSON e avere una lista in cima, una playlist che non è un dizionario, un valore nullo dove serve un elenco, un nome o un percorso che non sono un testo, o parentesi annidate senza fine. Il caricamento prendeva solo gli errori del disco, del JSON scritto male e della chiave che manca: gli altri uscivano dal costruttore della finestra, prima ancora che MeTeOra potesse parlare, e il programma non partiva più finché il file non si toglieva a mano, senza una riga e senza un suono. Il manuale, nel capitolo Un file che non si legge, promette il contrario.
- Ora tutti questi casi sono il file che non si legge di sempre: all'avvio la console dice Il file delle playlist non si legge, e parto senza playlist, col motivo, il file resta com'è e le playlist nuove vanno accanto, nel file con .nuovo in fondo.
- L'archivio si riempie tutto insieme, alla fine della lettura: prima si riempiva a pezzi, e un errore negli indirizzi o nelle radio lasciava le playlist già caricate mentre l'avviso diceva di partire senza.
- Lo schedario, che si rifà da solo, con un file di un'altra forma riparte vuoto invece di fermare l'avvio: le schede che non sono dizionari si scartano, e una scheda con un dato del tipo sbagliato fa ripartire da capo.
- Le prove sono in tests/test_file_malformati.py: quattordici file delle playlist e sei schedari malformati, e l'avvio di MeTeOra con quattro di loro.

## [3.31.7] - 2026-12-08

- Un lavoro in disparte che si rompe non lascia più MeTeOra bloccato fino al riavvio: è il rilievo R7 della revisione 1 del codice. I lavori dei MIDI, delle radio e degli indirizzi girano in un filo a parte, e la finestra ne aspetta l'esito per rimettere a posto il suo stato. Se il lavoro sollevava un'eccezione che non aveva previsto, come una risposta di forma nuova di un sito o uno scaricamento interrotto a metà, il filo moriva senza dare l'esito: da quel momento ogni indirizzo rispondeva Sto già aprendo un indirizzo, ogni MIDI Sto preparando i MIDI, ogni componente Sto già scaricando, il controllo quotidiano di yt-dlp non partiva più, e nel ramo Radio restava per sempre la voce d'attesa.
- Ora i quattro lanciatori, con quello delle registrazioni che lo faceva già dal 15 novembre, passano da uno solo: l'eccezione va nel registro degli errori con la pila, e arriva a chi aspetta come esito. Chi aspetta rimette a posto lo stato e lo dice: con la frase sua, per esempio L'indirizzo non si apre e il motivo, oppure come problema interno dove una frase sua non c'è. Lo stesso per la ricerca dei computer e delle cartelle condivise in Questa rete, il cui ramo restava con la voce Cerco i computer della rete.
- Gli scaricamenti di FluidSynth, dei componenti e di yt-dlp prendono anche gli errori di http.client, che non sono errori di rete per Python: uno scaricamento interrotto a metà dice FluidSynth non si scarica, col motivo, invece di fermare i MIDI.
- radio-browser e yt-dlp con risposte di forma sbagliata: l'elenco dei paesi salta le voci che non sono quelle attese, come già generi e lingue; l'elenco dei server ripiega su quelli di riserva anche per gli errori di http.client; una risposta di yt-dlp che è un JSON valido ma non un dizionario dice yt-dlp ha risposto in un modo che non capisco.
- Le prove sono in tests/test_in_disparte.py, con i lanciatori veri e i loro fili, e in tests/test_indirizzi.py.

## [3.31.6] - 2026-12-08

- X su una cartella o su un'unità non ferma più la finestra mentre ne legge tutto l'albero: è il rilievo R6 della revisione 1 del codice, l'ultimo dei gravi. La passata su tutte le sottocartelle si faceva nel filo della finestra: su un disco intero, come C: con le sue duecentomila cartelle, MeTeOra restava muto e sordo per mezzo minuto, senza poter dire niente a NVDA, e su una cartella di rete spenta poteva non tornare più. Ora l'albero si legge in un filo a parte. Se la lettura dura più di otto decimi di secondo la console dice Leggo, col nome della cartella, con le sue sottocartelle: ci vuole qualche secondo. V interrompe; poi, ogni dieci secondi e sulla stessa riga, a che punto è, con le cartelle e i brani contati fin lì. Quando la lettura finisce il primo brano parte, come prima.
- V interrompe la lettura, e la console dice Lettura interrotta, col nome della cartella. Quel V ferma solo la lettura: ciò che suona resta, e lo ferma il V dopo. Una lettura nuova prende il posto di quella in corso. Se intanto scegli un altro brano, la cartella che si stava leggendo per suonarla non gli porta via il posto; il brano che arriva da solo alla fine del precedente, invece, la lascia leggere.
- Lo stesso vale per tutto ciò che legge un albero: Crea playlist da qui e Aggiungi alla playlist nel menu di una cartella o di un'unità, e X, F4, F11, Maiuscolo con F11, Crea playlist dalla selezione e Aggiungi alla playlist su una selezione che contiene una cartella; le cartelle selezionate si leggono insieme, una dopo l'altra, e contano le voci selezionate al momento del comando. Così anche le cartelle che arrivano da Windows insieme a dei file, e Maiuscolo con H quando il segnalibro suonava da una cartella con le sue sottocartelle. Aggiungi alla playlist di una cartella non aveva nemmeno il cursore d'attesa.
- In rete le cartelle si leggono con la lettura protetta della ricerca, che dopo un tempo massimo abbandona la cartella che tace. Una o due cartelle mute si saltano, e la console dice In rete una cartella non ha risposto, e la lettura è andata avanti senza; alla terza, o se a tacere è la cartella scelta, la lettura si abbandona e la console dice che non risponde, come per i dettagli.
- All'avvio, la ripresa di ciò che suonava da una cartella con le sue sottocartelle non aspetta più l'albero prima di mostrare la finestra: riparte subito in pausa, con la lista della cartella del file, e l'albero arriva dopo, in silenzio; da quel momento Z, B e N girano di nuovo su tutto. Chiudendo MeTeOra prima che arrivi, la lista resta quella con le sottocartelle. Quel pezzo era una copia della lettura di X, senza il riscontro se la cartella non si legge: ora è la stessa.
- Dentro: il modulo nuovo alberi.py, con Albero, che legge una cartella e ciò che ha sotto nello stesso ordine di prima, si può fermare fra una cartella e l'altra e conta mentre va, e Lettura, gli alberi di una richiesta. Le due funzioni ricorsive di questo_pc.py, rimaste senza chiamanti, non ci sono più. Le cartelle senza file non hanno più una lista temporanea, che su un disco intero erano centinaia di migliaia. Due contatori nuovi nelle statistiche, per ora senza una riga: le letture di alberi e quelle interrotte.
- Le prove sono in tests/test_alberi.py e tests/test_finestra_alberi.py, con il lavoro in disparte che aspetta la prova; nelle altre la lettura si fa subito, dalla fixture della finestra.

## [3.31.5] - 2026-12-08

- Il testo di un video karaoke, letto dall'immagine e tenuto nella cartella Testi, non prende più la durata del brano seguente: è il rilievo R5 della revisione 1 del codice. Quando la coda avanza, la lettura si ferma a brano nuovo già partito, e il salvataggio finale chiedeva la durata al motore, che rispondeva con quella del brano nuovo. Finiva nell'indice dei testi, e su quella si decide se un testo è completo. Con un brano seguente più corto il testo risultava completo senza esserlo, il riconoscimento restava spento e le righe mancanti non si leggevano più; con uno più lungo non diventava mai completo, e il riconoscimento ripartiva a ogni ascolto. Capitava a ogni avanzamento della coda, senza nessun avviso. Ora la lettura ricorda la durata che vede mentre suona il suo video, e salva quella. Se alla fermata il motore non aveva ancora un brano, la durata non si perde più.
- I testi già salvati con la durata di un altro brano si riparano da soli: quando il video suona di nuovo, completo si conta sulla durata vera, che il motore sa, e per decidere se chiedere al sito anche l'immagine su quella che lo schedario sa. Se mancano dei tratti il riconoscimento riparte, e il salvataggio scrive la durata giusta.
- Nel giro di lettura il punto e la durata valgono solo se, dopo averli chiesti, il video in corso è ancora quello della lettura: fra una domanda e l'altra il brano può cambiare.
- Le prove sono in tests/test_karaoke_dal_video.py, col motore finto che cambia brano prima della fermata, in tests/test_testi_dei_video.py e in tests/test_finestra.py.

## [3.31.4] - 2026-12-08

- Maiuscolo con H ora torna anche al segnalibro messo su un indirizzo in rete o su una radio: è il rilievo R4 della revisione 1 del codice. Il comando chiedeva al disco se il percorso del segnalibro era un file, e per un indirizzo la risposta è sempre no: Ctrl e Maiuscolo con H dicevano Segnalibro su, e poi Maiuscolo con H rispondeva ogni volta che il file del segnalibro non c'era più, leggendo l'indirizzo per intero. Il resto era già pronto: il segnalibro ritrova il brano negli Indirizzi, nei Preferiti in rete o nella playlist del sito, e se da lì è stato tolto lo suona da solo, dal punto segnato.
- Una radio è una diretta, e non ha un punto a cui tornare. Il segnalibro messo su una radio ora ne ricorda la stazione e non il tempo: H dice per esempio Segnalibro su Rai Radio 3, e Maiuscolo con H la riapre da dov'è in quel momento, senza cercare un punto. Lo stesso per un'altra diretta, come una diretta di YouTube, che si segna dall'inizio. Un segnalibro messo su una radio con una versione di prima, che il tempo lo teneva, si riapre allo stesso modo.
- Il segnalibro tiene con sé i dati della radio, e il segno di un indirizzo che si apre senza yt-dlp, come quelli di un file M3U: così anche dopo aver chiuso MeTeOra una radio dei gruppi di radio-browser, che non sta in nessuna lista, torna come radio e non passa da yt-dlp. Un indirizzo fuori dalle sue liste non dice più una cartella che non ha.
- Il manuale lo racconta nel capitolo del segnalibro. Le prove sono in tests/test_indirizzi.py e tests/test_radio.py: fin qui Maiuscolo con H si provava solo sui file del disco.

## [3.31.3] - 2026-12-08

- I SID e la musica delle console ora si aprono anche quando la cartella o il nome del file hanno una lettera accentata, o di un altro alfabeto: è il rilievo R3 della revisione 1 del codice. Le due librerie, libsidplayfp dentro sidshim.dll e libgme, aprono i file con le funzioni di Windows a caratteri stretti, che vogliono il nome nella pagina di codici ANSI, la 1252 sulle macchine italiane; MeTeOra lo passava in UTF-8, e ogni lettera non ASCII arrivava storpiata. Un SID in una cartella Città, Università o sotto un nome utente accentato non suonava, e la console diceva solo che non riusciva a suonarlo; un file delle console perdeva anche i sottobrani. Ora il file lo legge MeTeOra, e alle librerie vanno i byte: il nome non passa più di lì, con qualunque lettera sia scritto, polacco, cirillico e giapponese compresi.
- Per le console libgme riconosce il formato dai primi byte, e dall'estensione dove l'intestazione non basta; MeTeOra apre da sé i file compressi con gzip, come i VGZ, e la lista M3U che sta accanto al file con lo stesso nome, come quella di un NSF, anche lei letta e passata in byte. Un file oltre i 64 MB non si legge, e si dice come un file che non si apre.
- Per i SID sidshim.dll ha una funzione nuova, sid_apri_da_memoria, e va ricompilata: chi lavora dai sorgenti rilanci strumenti/prepara_ambiente.py --solo-sid. Con una sidshim.dll di prima MeTeOra passa il percorso nella pagina ANSI, che copre le lettere accentate dell'italiano ma non quelle che la pagina non ha.
- Le prove sono in tests/test_chip.py e tests/test_motore.py, con cartelle dal nome accentato, polacco e giapponese: fin qui non lo vedevano perché la cartella delle prove ha sempre un nome ASCII.

## [3.31.2] - 2026-12-08

- Le radio il cui indirizzo è una playlist, PLS o M3U con dentro l'indirizzo del flusso vero, ora si registrano: è il rilievo R2 della revisione 1 del codice. Di un indirizzo così libmpv dice subito una fine, con il motivo del rinvio, toglie la playlist e apre ciò che contiene; il motore quella fine non la conta, la registrazione sì, e la prendeva per la fine del flusso prima che arrivasse un solo byte. Una puntata finiva interrotta, senza file; una diretta andava in pausa per la rete, si ricollegava e ricadeva allo stesso modo, a vuoto. Capitava con le radio dell'elenco che danno solo l'indirizzo della playlist, con gli indirizzi dei file M3U e PLS importati e con quelli che MeTeOra lascia aprire a libmpv perché portano a una lista. Le m3u8 delle dirette a pezzi non c'entrano: libmpv le legge come un flusso solo, e si registravano già.
- La prova è in tests/test_registrazioni.py, con una M3U e una PLS locali, per una puntata e per una diretta.

## [3.31.1] - 2026-12-07

- Una registrazione FLAC interrotta da un crollo o da uno spegnimento a forza non si perde più al recupero dell'avvio: è il rilievo R1, il solo critico, della revisione 1 del codice. Di una parte FLAC che libmpv non ha chiuso l'intestazione dice zero campioni, e libmpv, a cui il recupero chiedeva la durata, rispondeva zero, e allora la parte si cancellava, o la durata dei pochi fotogrammi sondati, un secondo su cinque nelle prove, e allora l'unione la troncava lì e poi cancellava la parte. Per una registrazione mai messa in pausa la parte in corso è la registrazione intera, anche di ore. Ora i campioni si contano dai fotogrammi, come già per MP3, AAC, WAV e Opus, e la parte si chiude sul posto, senza ricodificare: si toglie il fotogramma monco in coda, se c'è, e si scrive il conto nell'intestazione, così la durata è quella vera per mutagen, per libmpv e per l'unione. A 16 e a 24 bit.
- Due difese in più, perché niente di registrato si perda. Al recupero una parte più pesante di 64 KB non si cancella mai, nemmeno se il suo audio non si sa contare: le parti diventano file separati, lei com'è. E l'unione del FLAC non parte se una parte è rimasta aperta e non si chiude: anche lì le parti diventano file separati.
- Le prove sono in tests/test_registrazioni.py: il crollo vero, fatto copiando i file di una registrazione in corso, ora gira anche per FLAC e Opus, oltre che per WAV e MP3.

## [3.31.0] - 2026-12-06

Pubblicata il 6 dicembre 2026, con l'installatore e lo zip: la decima release, che porta agli utenti i file aperti insieme da Windows, con un MeTeOra solo e il ramo File aperti, segnalati da Marco Bernini, con le licenze di GBUtils V327.

- Più file aperti insieme da Esplora risorse con MeTeOra chiuso non suonano più tutti insieme, segnalato da Marco Bernini e riprodotto da ClaudIA sul pacchetto della 3.30.3: tre file, tre MeTeOra aperti, ciascuno con il suo brano, e il terzo non riusciva a salvare le impostazioni e le statistiche, usate dagli altri. Esplora risorse lancia una copia di MeTeOra per ogni file, quasi nello stesso istante, e ciascuna cercava un MeTeOra già aperto a cui passarlo; ma il primo si metteva in ascolto solo a finestra pronta, e nessuno trovava l'altro. Ora la prima copia si mette in ascolto subito, prima ancora di caricare wx; le altre, che la pipe non la possono più prendere, le passano il loro file e si chiudono, e ciò che arriva prima che la finestra sia pronta aspetta e arriva tutto insieme. Se la copia che ha la pipe si chiude o cade mentre un'altra aspetta, la pipe la prende quella che aspetta; se nessuno risponde per cinque secondi, MeTeOra parte lo stesso, come prima.
- Per scelta di Gabriele, più file aperti insieme da Windows, con Esplora risorse, trascinati o dalla riga di comando, diventano una playlist temporanea, nel ramo File aperti della plancia, dopo i Risultati o, senza Risultati, dopo i Preferiti. Suona il primo, e la lista va avanti come ogni playlist, con la ripetizione e la riproduzione casuale: spente, si ferma all'ultimo. I file si mettono in ordine come in Crea playlist da qui, perché Esplora risorse li passa in un ordine qualsiasi. Quelli che arrivano a non più di tre secondi dall'arrivo precedente, come le ultime copie di una selezione grande, vi si aggiungono al loro posto, e ciò che suona non cambia, tranne quando suona ancora il primo file e i nuovi gli vanno davanti: allora si riparte dal primo. Il primo file di una selezione arrivato da solo entra nei File aperti con il gruppo che lo segue. Dopo, un gruppo nuovo prende il posto del vecchio. Nel ramo già aperto i file nuovi si inseriscono al loro posto, e il fuoco resta dov'è. Il menu del ramo ha Riproduci, Salva come playlist, che ne fa una delle playlist proponendo il nome della cartella dei file, Chiudi, che toglie il ramo con il suono di un ramo chiuso, e Leggi i dettagli; X sul ramo lo suona, F8 vi trova il file che suona, e la barra rovesciata vi cerca. Un file solo suona da sé, come prima. Prima i file aperti insieme suonavano in una lista che nella plancia non si vedeva e non si poteva salvare.
- Le associazioni dei formati scrivono MultiSelectModel Player nel verbo Apri: senza, Esplora risorse non apre più di 15 file selezionati. Chi aveva già associato i formati con una versione di prima la riceve da sé, al primo avvio del programma compilato, solo se le associazioni sono di quello stesso eseguibile.
- Nelle statistiche, nella riga dei gruppi di file aperti insieme, quanti gruppi, con quanti file, e quante volte si è chiuso il ramo; fra le playlist create, quelle dai File aperti. Dove si ascolta, i File aperti hanno una voce loro.
- Il manuale lo dice nella sezione Aprire i file da Windows, con la parte nuova I File aperti, nella sezione della plancia e in quella delle playlist.
- Le prove sono in tests/test_istanza.py e in tests/test_finestra.py.

## [3.30.3] - 2026-12-03

Pubblicata il 3 dicembre 2026, con l'installatore e lo zip: la nona release, che porta agli utenti tutto quello che è venuto dopo la 3.28.5, cioè Ctrl con X, Alt e Maiuscolo con M, i capitoli fuori dal loop A-B, i flussi rifiutati da YouTube e la ripresa del brano di un sito che non si apre, con i suoni di F5 e F6 della V324 di GBUtils. Da questa release l'installatore si chiama MeTeOra-Setup.exe, senza la versione, e il link releases/latest/download/MeTeOra-Setup.exe vale per ogni release.

- La ripresa all'avvio di un brano di un sito che non si apre resta in pausa, trovato da Gabriele con Slow Country Ballad in C: la riprova dopo l'errore, fatta per i brani che suonano, lo faceva suonare dall'inizio invece di rimetterlo in pausa al suo punto, e se nemmeno la riprova lo apriva partiva da sé il brano seguente della lista. Per scelta di Gabriele, ora il flusso si richiede al sito una volta, la console lo dice, e il brano torna in pausa al punto dell'ultima volta. Se non si apre nemmeno così, per il lettore o già per yt-dlp, la console dice che il brano dell'ultima volta non si apre, con il motivo quando c'è, e che X riprova, e nessun altro brano parte. Aperto il brano, sul PC o sullo speaker Cast, o fatto ripartire dalla pausa, un errore dopo, per esempio a flusso scaduto, si comporta come sempre. V, mentre il flusso si chiede, lo lascia perdere, con Stop: l'indirizzo non suona, come per X: prima il brano tornava in pausa lo stesso, appena il flusso arrivava. Così fa anche ogni brano scelto intanto.
- Nelle statistiche, nella riga degli avvii con la ripresa, i brani dei siti richiesti al sito perché non si aprivano, e quelli rimasti chiusi anche così. Il brano ripreso conta come avviato una volta sola, e il suono della ripresa suona una volta.
- Il manuale lo dice nella sezione degli indirizzi in rete.
- Le prove sono in tests/test_indirizzi.py e in tests/test_motore.py.

## [3.30.2] - 2026-12-03

- Un flusso di YouTube che YouTube rifiuta non fa più fallire il brano, trovato da Gabriele con la ripresa all'avvio di Slow Country Ballad in C: a volte YouTube dà a yt-dlp un flusso e poi lo rifiuta con il 403 di HTTP, ogni volta che lo si chiede, e libmpv dava errore. Non dipendeva dal brano, né dal modo di avvio: X, B, il brano seguente e la ripresa ci cadevano tutti, a caso, e un'altra X, chiedendo un flusso nuovo, di solito lo apriva. Le misure del 3 dicembre 2026, con yt-dlp 2026.11.23, l'ultimo: 9 flussi rifiutati su 15 alle 18:58, nessuno su 9 alle 19:05. Per scelta di Gabriele, ora MeTeOra di ogni flusso dei server di YouTube chiede il primo byte appena yt-dlp lo dà e, se YouTube lo rifiuta, chiede subito a yt-dlp un flusso nuovo, fino a tre volte. Se li rifiuta tutti, il brano non si apre, come un brano che non si suona; dove la console dice il motivo, per esempio con X, dice che YouTube ha rifiutato il flusso quattro volte di fila e di riprovare fra poco. La prova vale per tutti i modi di aprire un brano di un sito, anche il brano seguente e lo speaker Cast; gli altri siti non si provano, perché non l'hanno mai fatto. Dopo la chiusura di MeTeOra nessuna chiamata nuova a yt-dlp parte più, nemmeno la richiesta di un flusso rifiutato.
- Nelle statistiche, nella riga degli indirizzi in rete, i rifiuti di YouTube ai flussi appena dati, contati in ogni richiesta.
- Il manuale lo dice nella sezione degli indirizzi in rete.
- Le prove sono in tests/test_indirizzi.py.

## [3.30.1] - 2026-12-03

- Un capitolo di un file che sta fuori dal loop A-B della sua lista non si suona più, come il suo file, e la console lo dice con la frase di sempre, issue 55, per scelta di Gabriele: X, Invio e il menu sul capitolo lo facevano partire lo stesso, contro la regola del manuale, e Ctrl con X, nella 3.29.0, faceva come loro. Sul file che suona già, il capitolo resta un salto, come prima.
- Il manuale lo dice nella sezione di X, in quella di Ctrl con X e nella sezione I file lunghi: audiolibri e film.
- Le prove sono in tests/test_finestra.py.

## [3.30.0] - 2026-12-03

- Alt e Maiuscolo con M aprono un campo dove scrivere il volume, chiesto da Gabriele: prima il numero si scriveva solo nelle impostazioni, che non arrivano allo speaker. Il campo propone il volume di adesso, già selezionato, e accetta un numero intero da 0 a 300 sul PC, da 0 a 100 sullo speaker Cast. Sullo speaker un numero oltre il 100 diventa 100, e la console lo dice, con la frase che ricorda che oltre il 100 si amplifica solo sulle schede del PC. Lo 0 fa da muto, come Ctrl e Alt con M, e il massimo vale come Alt con M: tutti e due ricordano il volume di prima, a cui Ctrl e Maiuscolo con M riportano. Esc lascia il volume com'era, e dice quello di adesso; un numero sbagliato, come 12.5 o una parola, lo dice con l'errore. Se mentre il campo è aperto la musica passa a uno speaker, o torna sul PC, il volume non si tocca, e la console lo dice: il numero era per l'altra uscita. Il suono del volume nuovo è quello di sempre, che lo dice con la sua frequenza.
- Nelle statistiche, i volumi scritti nel campo, e il comando nella classifica dei tasti.
- La guida rapida, il capitolo del volume e quello dello speaker lo spiegano.
- Le prove sono in tests/test_finestra.py.

## [3.29.0] - 2026-12-03

- Ctrl con X suona solo la voce selezionata, e alla sua fine la riproduzione si ferma, chiesto da Gabriele: X, finito il brano, passa a quelli che si vedono nella plancia. Vale su un brano, un file, un sottobrano, un marker e un capitolo, che suona il file da quel capitolo; sulle altre voci la console dice su quali si usa. Per scelta di Gabriele ripetizione, riproduzione casuale e loop A-B non contano: il brano suona una volta e la musica si ferma, con il suono della fine della lista e una frase sua, che dice che suonava solo lui. Come con X, un brano della stessa lista fuori dal loop A-B non si suona, mentre un capitolo sì. Sul brano che suona già, Ctrl con X non lo fa ripartire, e in pausa lo lascia in pausa: lo lascia finire e poi si ferma, e la console lo dice con il suono del timer impostato. Prima Ctrl con X andava a Windows, dove non faceva niente.
- La riga In riproduzione ricorda che suona solo quel brano, Dove sono, sull'apostrofo, lo dice con le parole suona solo questo, poi si ferma, e la durata residua, con Maiuscolo e l'apostrofo, conta solo lui, con la frase Con Ctrl e X suona solo questo brano. Ogni brano fatto partire da chi ascolta toglie la fermata, anche lo stesso brano o un altro sottobrano dello stesso file: X, anche da capo, Z, B, Alt con N, le cifre, Ctrl e Maiuscolo con J, Invio e il menu della plancia; la ripresa dalla pausa la lascia, V la toglie. La fermata si mette e si toglie quando un brano parte davvero: un indirizzo che non si apre, o il No alla domanda dei MIDI, non la lasciano in sospeso e non la tolgono al brano che suona. Su un file lungo ripreso dal punto, la riga della ripresa consiglia Ctrl e Alt con Q per tornare all'inizio, perché X toglierebbe la fermata. Il timer di spegnimento, se scade prima, ferma la musica come sempre. Un brano che non si può suonare lo dice con l'errore, e la musica non passa a un altro.
- X sulla voce del sottobrano che suona in una selezione lo riprende dalla pausa, o lo fa ripartire da capo, dentro la selezione: prima lo faceva ripartire fuori, nella sua playlist, e la selezione si perdeva. Trovato rivedendo Ctrl con X, che riconosce allo stesso modo il sottobrano che suona.
- Nelle statistiche, i brani suonati da soli e le fermate alla loro fine, e il comando nella classifica dei tasti.
- La guida rapida e il capitolo Suonare, mettere in pausa, fermare lo spiegano.
- Le prove sono in tests/test_finestra.py.

## [3.28.5] - 2026-11-19

Pubblicata il 19 novembre 2026, con l'installatore e lo zip: l'ottava release, che porta agli utenti tutto quello che è venuto dopo la 3.27.0, cioè il testo dei video karaoke, dalla 3.28.0 alla 3.28.5, e il riconoscimento dei caratteri che non si blocca più, della 3.27.1.

- Il testo del karaoke dal video si sceglie con D anche su un video di YouTube arrivato con il solo audio, chiesto da Gabriele. Con il video spento un video il cui titolo non dice karaoke arriva senza immagine, e D non offriva la lettura del suo testo. Ora la offre, e scegliendola MeTeOra chiede al sito anche l'immagine: quando arriva, il brano riparte dal punto in cui era, e in pausa se lo era, e la lettura comincia; la console lo dice. Vale per YouTube, dove stanno i karaoke: gli altri siti possono essere solo audio, come SoundCloud. Con lo speaker l'immagine non si chiede, perché lo speaker non dà i fotogrammi.
- Il testo salvato di un video è sempre una scelta di D, anche senza immagine: con lo speaker arrivava da solo con i sottotitoli accesi, ma D non lo nominava e non lo sceglieva.
- Nelle statistiche, i video karaoke arrivati senza immagine e ripresi con l'immagine per leggerne il testo.
- Le prove sono in tests/test_finestra.py; sul vero, Torn di Sing King chiesto a YouTube con l'immagine, senza finestra: fotogrammi a 1920 per 1080 e le strofe dette con le parole dell'archivio.

## [3.28.4] - 2026-11-19

- Il testo dei video karaoke non perde più la prima parola delle righe. Nella prova sullo speaker, con il testo di Torn letto al collaudo, alcune righe arrivavano senza la prima parola, come showed me invece di He showed me: nei karaoke la prima parola cambia colore appena comincia il canto, e in grigio il riconoscimento a volte non la legge. Ora, se alla riga dell'archivio mancano davanti una o due parole che non sono state dette da poco, la riga si dice dall'inizio. Sul banco, con lo stesso video, sono tornate intere tre righe: He showed me, But you crawled beneath e Our conversation has run dry; nella seconda strofa anche I'm wide awake.
- Nel testo salvato le strofe sono in ordine. Una riga che diventa ferma mezzo secondo prima delle altre, come I adored, l'ultima della strofa, si diceva per prima, e così restava nel testo salvato. Ora i pezzi di una strofa letti a meno di un secondo l'uno dall'altro si salvano insieme, nell'ordine dell'archivio, e al riascolto la strofa arriva intera e in ordine. Un salvataggio di metà lettura con solo un pezzo della strofa viene sostituito da quello completo.
- Le prove sono in tests/test_karaoke_dal_video.py e tests/test_testi_dei_video.py.

## [3.28.3] - 2026-11-19

- Con lo speaker Cast arriva anche il testo salvato di un video karaoke di un sito. Dal collaudo di Gabriele: riascoltando allo speaker un video di YouTube già letto, il testo non arrivava. Allo speaker, per un brano di un sito, MeTeOra seguiva solo i sottotitoli del sito, e la cartella Testi la guardava solo per i file del disco. Ora un brano di un sito senza sottotitoli suoi ha il suo testo salvato come traccia del karaoke, dal video, anche quando il flusso scaduto si rinnova passando allo speaker.
- Le prove sono in tests/test_motore.py.

## [3.28.2] - 2026-11-19

- Il testo dei video karaoke dei siti funziona anche con il video spento. Dal collaudo di Gabriele: con il video spento MeTeOra chiedeva ai siti, come YouTube, solo l'audio, che pesa meno, e senza l'immagine il riconoscimento non aveva niente da leggere; D diceva che il brano non aveva sottotitoli. Ora un video karaoke, con i sottotitoli letti accesi, si chiede con l'immagine anche a video spento, e così il video su cui scegli il testo del karaoke con D; nessuna finestra si apre, e l'immagine si decodifica solo mentre la lettura legge. Se il testo salvato del video è già completo, o suona lo speaker Cast, che non dà i fotogrammi, basta l'audio, come prima.
- Le prove sono in tests/test_finestra.py.

## [3.28.1] - 2026-11-19

- Le statistiche del testo dei video karaoke si completano, chiesto da Gabriele. Nella sezione del video, i testi della cartella Testi salvati la prima volta e quelli completati, insieme ai ripresi e ai tolti dopo un anno; le righe dette dai testi salvati, senza il riconoscimento; e il perché delle letture senza il testo dell'archivio: la canzone non trovata, l'archivio che non risponde, i testi trovati che non erano la canzone. Fra i record, il testo più lungo letto da un video karaoke, con le sue righe e il titolo del video.
- Mentre il riconoscimento legge i tratti che mancano a un testo salvato, le righe che arrivano dalla traccia del testo salvato non contano più fra quelle riconosciute.
- Le prove sono in tests/test_karaoke_dal_video.py, tests/test_testi_dei_video.py e tests/test_finestra.py.

## [3.28.0] - 2026-11-19

- Il testo dei video karaoke, come quelli di Sing King su YouTube, chiesto da Gabriele nella issue 51. Questi video non hanno sottotitoli: le parole sono disegnate nell'immagine. MeTeOra le legge con il riconoscimento dei caratteri di Windows, sul fotogramma intero, due volte e mezzo al secondo, e cerca ogni riga letta nell'archivio libero dei testi LRCLIB: si dice la riga dell'archivio, con le parole esatte, appena compare sullo schermo, prima che si canti. Il testo giusto si trova dal titolo del video, e fra i risultati dell'archivio vince quello che somiglia alle prime righe lette. Nella prova del 19 novembre 2026, su 24 video di otto canali, in italiano e in inglese, i video mostravano 968 righe e MeTeOra ne ha dette il 91%, con le parole giuste; le righe dette con un testo sbagliato sono state circa 3 su 1.455. Loghi, nomi dei canali e il cartello iniziale con cantante e canzone non si dicono. Il riconoscimento costa dal 5 al 15% di un core.
- Sui video karaoke la lettura parte da sola, con i sottotitoli letti accesi: basta che il titolo del video, o il nome del file, dica karaoke e che il video non abbia altri sottotitoli. Su ogni altro video la si sceglie con D: dopo le tracce dei sottotitoli c'è Testo del karaoke dal video, e dopo ancora gli impressi, che restano l'ultima scelta: Alt con D li sceglie come prima, e Maiuscolo con D ci arriva con un passo in più. Ctrl con D fino a spenti ferma la lettura, e con lei il riconoscimento, che non consuma più niente (Gabriele). Su un video karaoke, scegliendo con D un'altra cosa, la lettura resta spenta per quel video.
- Se il brano non è nell'archivio, o se l'archivio non risponde, le righe si dicono come le legge il riconoscimento, con qualche errore possibile; la console lo dice all'inizio. Lo dice anche quando trova il testo nell'archivio, con cantante e canzone, appena ne ha riconosciuto due righe.
- I testi letti si tengono nella cartella Testi, dentro la cartella delle registrazioni: un file LRC per video e l'indice Testi.json, che lega ogni testo al suo video, su YouTube dal suo identificativo e sul disco da percorso, dimensione e data. Quando il video torna, il testo è la sua traccia del karaoke, Testo del karaoke, dal video, a tempo, e il riconoscimento resta spento; vale anche con lo speaker Cast. Se la volta prima ti eri fermato a metà, o avevi saltato, il riconoscimento si accende solo nei tratti che mancano. All'avvio si tolgono i testi dei video non ascoltati da un anno, perché la cartella non cresca per sempre (proposta di Gabriele).
- Il testo si dice riga per riga, appena le righe compaiono; quelle che compaiono insieme, come una strofa intera, arrivano insieme. Una riga che cresce, nei video che scrivono una parola alla volta, dice solo le parole nuove. Due versi uguali di fila, come un ritornello, si dicono tutti e due.
- Nelle statistiche, nella sezione del video, le letture del testo dei video karaoke, le righe dette, quante volte con il testo dell'archivio e quante senza, i testi ripresi dalla cartella Testi e quelli tolti dopo un anno.
- Resta fuori la prima lettura con lo speaker Cast, che non dà i fotogrammi: il testo salvato invece arriva anche allo speaker. All'archivio dei testi va solo il titolo del video.
- Le prove sono in tests/test_karaoke_dal_video.py, tests/test_testi_dei_video.py e tests/test_finestra.py.

## [3.27.1] - 2026-11-19

- Il riconoscimento dei caratteri non si blocca più a ritmo alto, issue 50. A ogni lettura creava un ciclo asyncio nuovo, e su Windows ogni ciclo apre una connessione locale con sé stesso: a decine di letture al secondo le porte locali finivano e la lettura restava ferma per sempre, senza errori. È venuto fuori nella prova del testo dei video karaoke, con sei letture insieme: si fermavano tutte dopo un minuto e mezzo, con 5.423 connessioni in attesa di chiusura. Ora ogni filo ha il suo ciclo, creato alla prima lettura, e le connessioni in attesa restano fra una e sei. La passata dei sottotitoli impressi, con circa dieci letture al secondo, era sotto il limite ma non di molto.
- Le prove sono in tests/test_ocr.py.

## [3.27.0] - 2026-11-19

Pubblicata il 19 novembre 2026, con l'installatore e lo zip: la settima release, che porta agli utenti tutto quello che è venuto dopo la 3.12.0, dalla cartella e dal formato delle registrazioni della 3.13.0 e della 3.15.0 al karaoke e ai sottotitoli con lo speaker, alla vista del karaoke a tutto schermo, all'attesa di Alt con R che segue la sorgente, a YouTube che risponde subito ai salti, fino alla console letta solo alla sintesi. Senza il passaggio da VirusTotal, come le release prima.

- La lettura della console ha anche la scelta solo alla sintesi, senza il braille, chiesta da Gabriele nella issue 49. La lista della voce Lettura della console e i tasti della famiglia di F10 vanno ora da spenta, a solo al braille, a solo alla sintesi, al braille e alla sintesi. Dove vanno sottotitoli e karaoke la aveva già.
- Le prove sono in tests/test_console_letta.py.

## [3.26.25] - 2026-11-19

- Un file sul disco o in una cartella di rete che finisce più di 15 secondi prima della sua durata non è finito: la sua lettura si è interrotta. Al collaudo Gabriele ascoltava un video sull'Iliadbox, di un'ora e 50 minuti, e al minuto 56 MeTeOra è passato al seguente, senza errori. Il file è sano, e suonato da lì arriva in fondo: è stato un singhiozzo della lettura in rete, che libmpv ha preso per la fine. Ora il brano riparte da un secondo prima, e la console lo dice. Se si ferma di nuovo nello stesso punto, quella è la sua fine, come per un MP3 senza intestazione di cui libmpv stima la durata: si passa al seguente, e la console lo dice. Dopo un salto, in pausa, durante la dissolvenza, e per i brani dei siti, le dirette, i sottobrani e i brani resi in RAM, la fine resta quella di sempre.
- Nelle statistiche, nella sezione della salute, le letture interrotte e riprese dal punto.
- Le prove sono in tests/test_motore.py e tests/test_finestra.py.

## [3.26.24] - 2026-11-15

Nove correzioni, dalla revisione del main unito: cinque revisori hanno cercato i difetti nati dall'incontro dei tre rami, e per ognuno due verificatori lo hanno confermato, uno leggendo il codice e uno riproducendolo. Tre difetti c'erano già prima di oggi.

- Con lo speaker, i sottotitoli di un video di un sito sparivano quando il brano ripartiva con il flusso scaduto, dopo i suoi venti minuti: passando dal PC allo speaker, o da uno speaker all'altro, o con Y e la dissolvenza accesa, che rifanno il brano. Il suono riprendeva, perché il convertitore rinnova il flusso da sé, ma il brano restava senza tracce, e D diceva che non ne aveva, finché non lo si rifaceva con X, perdendo il punto. Ora i sottotitoli aspettano il flusso nuovo, e yt-dlp si chiama una volta sola.
- Il flusso rinnovato dal convertitore dello speaker si chiede come quello scaduto, con il video se lo aveva: rinnovato solo audio, tornando al PC con il video acceso la finestra del video non si apriva più.
- Con l'attesa accesa, i tentativi su una sorgente che il registratore non riesce a riaprire, per esempio una radio che accetta una sola connessione, dicevano ogni volta Registro, con il suono della registrazione avviata, ogni minuto e 48 secondi, anche quando poi fallivano; l'avviso dei dieci minuti non arrivava mai, e ogni tentativo contava fra le registrazioni avviate e fra quelle interrotte. Ora un tentativo tace e non si conta finché non arriva l'audio, e solo allora dice Registro con il suo suono; un tentativo che non riceve niente non rifà i cinque ricollegamenti, e l'attesa ci riprova davvero ogni minuto. Intanto R e l'avviso dei dieci minuti dicono che la registrazione non riesce, e che l'attesa ci riprova; Maiuscolo con R risponde allo stesso modo, invece di mettere in pausa un tentativo, e Alt e Maiuscolo con R dice che non c'è niente da eliminare. Un tentativo che perde la sorgente, o una puntata che non si apre, si chiude in silenzio, e l'attesa ci riprova.
- Durante un tentativo di ricollegamento, finché la parte nuova non riceve l'audio, R e l'avviso dei dieci minuti dicevano Registro, come se registrasse: ora dicono che la registrazione si sta ricollegando, come fra un tentativo e l'altro.
- La chiusura che aspetta il salvataggio lascia perdere, come V, un indirizzo che si stava aprendo e il brano che doveva partire dopo uno in errore: partivano lo stesso, suonavano fino alla fine del salvataggio e diventavano il punto da riprendere all'avvio. Un indirizzo aperto con Ctrl con V entra negli Indirizzi, ma non suona. Un X premuto intanto suona come sempre.
- I capitoli senza nome di una puntata registrata hanno lo stesso nome nell'avviso e sul file, Capitolo e il loro numero: l'avviso diceva capitolo 3, e il marker sul file si chiamava M e un numero suo.
- All'uscita di MeTeOra lo stop arriva anche allo speaker lasciato poco prima, passando al PC o a un altro speaker, dietro un salto che conferma tardi: l'uscita aspettava solo lo speaker in uso, e l'altro continuava a suonare. In tutto si aspetta al più due secondi.
- Uno stop mandato a uno speaker che non ha ancora una sessione, come V durante la conversione del primo brano dopo il collegamento, o che non risponde in tempo, non vale più come speaker perso: pychromecast lo rifiuta, e la musica tornava sul PC. C'era già prima di oggi.
- Un indirizzo diretto a un MP3, come quelli di archive.org o di un M3U importato, sullo speaker non suonava: andava al server come un file del disco, che non lo trovava. Ora va come i brani dei siti, nel WAV in RAM; e una diretta senza durata, come un MP3 di Icecast aperto con Ctrl con V o da un M3U, va al ripetitore come le radio. C'era dalla 3.2.0.
- I blocchi della 3.26.0 e della 3.26.9, il manuale e il collaudo dicono il vero dove la revisione li ha trovati inesatti: con la radio che suona già, Alt con R registra dopo due secondi e mezzo; l'avviso del marker di una ripresa arriva subito; le prove del collaudo con il FLAC vogliono una pausa, e quelle della rete e dei video di YouTube hanno i passi giusti.
- Una seconda revisione, sulle correzioni stesse, ha trovato i casi che mancavano, qui sopra, e le righe del collaudo che non provavano quello che dicevano.
- Le prove sono in tests/test_registrazioni.py, tests/test_motore.py e tests/test_lontano.py: cadono tutte sul codice di prima.

## [3.26.15] - 2026-11-15

- Nelle statistiche, la sezione dei marker diceva ancora i tasti di prima della 3.5.0 per i marker tolti: Prima del punto, con Ctrl e R, e Dopo il punto, con Maiuscolo e R. Ora dice Ctrl e T e Ctrl e Maiuscolo e T, i tasti veri.
- Le prove sono in tests/test_statistiche.py.

## [3.26.14] - 2026-11-15

Cinque correzioni ai sottotitoli dei siti e ai capitoli dei video, dalle note di Gabriele: con lo speaker i sottotitoli si leggono dal loro file di testo, come ha scelto lui, e la virgola salta ai capitoli dei video con gli stessi tasti e gli stessi suoni dei libri, come già dalla 3.2.0, senza i difetti trovati.

- Con lo speaker Cast i sottotitoli dei video dei siti, come YouTube, si leggono dal loro file WebVTT, scaricato una volta: pochi KB, 17 per i 151 secondi del video di Superquark della prova, contro i 2.15 MB del suo audio. MeTeOra lo segue con il punto dello speaker, come il testo del karaoke della 3.17.0. Il lettore ombra della 3.19.0, che apriva il flusso una terza volta e ne scaricava tutto l'audio a raffica, resta per i video sul disco. I cue di 10 millesimi che YouTube mette fra i sottotitoli che scorrono, e quelli vuoti, non contano, e il filtro dei sottotitoli che scorrono della 3.19.1 vale anche qui; un cartello animato, lo stesso testo cue dopo cue, si dice una volta, come sul PC. Le tracce arrivano una alla volta, appena scaricate: la prima, nella lingua di MeTeOra, non aspetta le altre. I siti che danno i sottotitoli a pezzi, come playlist HLS di pezzi WebVTT, si leggono anche loro, con i pezzi scaricati quattro alla volta come fa libmpv sul PC.
- Provato su GabryBar vero, con il video di Superquark: la traccia arriva un decimo di secondo dopo la partenza, le righe arrivano in media 40 millesimi dopo l'inizio della loro battuta, al più 97, e dopo un salto indietro di dieci secondi la battuta in corso si dice una volta sola.
- Le tracce dei sottotitoli dei siti hanno un titolo e una lingua che si leggono, anche sul PC. D diceva come titolo la coda dell'indirizzo firmato, centinaia di caratteri come timedtext?v=yXWQ_voCgwU&ei= e il resto; ora dice per esempio Sottotitoli letti, traccia 1 di 1, italiano, automatici, webvtt. Il titolo è automatici per quelli fatti dal sito, automatici, tradotti per le traduzioni automatiche di YouTube, il nome che dice il sito per gli altri, o del sito. Sul PC le tracce si aggiungono una alla volta e nell'ordine, prima quella nella lingua di MeTeOra, che libmpv sceglie da sé come prima. I nomi delle lingue si leggono anche dai codici di due lettere, come it ed en.
- I capitoli dei video dei siti: il titolo segnaposto di yt-dlp, Untitled Chapter 1, non si dice più, e la virgola dice Capitolo 1 di 22, 0:00; un capitolo solo non conta, come per i tag dei file. Le schede già salvate si rifanno alla prossima apertura con yt-dlp. La riga della virgola nei tasti della plancia dice anche dei video dei siti, come YouTube.
- Nella plancia, X su un capitolo mentre il brano suona fa il suono del capitolo precedente quando torna indietro, anche all'inizio del capitolo in cui sei, e quello del successivo quando va avanti: prima era sempre il successivo.
- Sul PC, e nel lettore ombra, un sottotitolo che cambia solo nelle righe vuote non si ridice. È il cue di 10 millesimi che YouTube mette dopo l'inizio di un discorso, dove la riga vuota passa da sopra a sotto: la finestra lo prendeva per un ritornello, e in una delle tre misure sul video di Superquark una riga si è sentita due volte. Dopo un salto il sottotitolo in corso si dice sempre.
- Nelle statistiche, nella sezione del video, la riga nuova delle righe dei sottotitoli dei siti lette con lo speaker dal loro file.
- Le prove sono in tests/test_indirizzi.py, tests/test_karaoke.py, tests/test_motore.py, tests/test_console_letta.py e tests/test_finestra.py.

## [3.26.9] - 2026-11-15

Cinque correzioni ai brani dei siti e allo speaker Cast, dalle note di Gabriele: i salti con Q e i suoi modificatori su YouTube erano diventati lenti. Non dipendeva dai due lettori dei sottotitoli: la causa era nel modo di chiedere il flusso.

- I salti con YouTube tornano scattanti, sul PC e con lo speaker. La causa, misurata: libmpv chiedeva l'audio di YouTube con una richiesta aperta, dal punto in poi, e YouTube a una richiesta così risponde a circa 26 KB/s, appena il doppio del tempo reale, con il primo byte dopo 2.3 secondi. Ora MeTeOra lo chiede a pezzi da 10 MB, come dice yt-dlp e come fa mpv: da 4 a 16 MB/s, con il primo byte in 30 millesimi. Vale per il lettore del PC, per il convertitore dello speaker, per la sonda che legge la durata e per le registrazioni, che scaricano un video di un'ora in pochi secondi invece che in mezz'ora. Le radio e i file non cambiano. Sul video lungo della prova, quasi due ore, sul PC i salti finiscono in 52 millesimi di mediana e 152 al più; prima 130 di mediana, fino a un secondo e mezzo, e 4 salti su 14 oltre i due secondi e mezzo.
- Lo speaker riceve i comandi da un filo suo, uno alla volta e in ordine: pychromecast aspetta la risposta di ogni comando fino a 10 secondi, e la finestra aspettava con lui, con il suono e la riga dopo la risposta. Ora suono e riga arrivano subito, e un salto ferma la finestra mezzo millesimo. Due salti ravvicinati partono dal punto chiesto, non da quello vecchio che lo speaker dice ancora, e quelli in fila diventano uno solo, al punto chiesto per ultimo, come i volumi; un salto o una pausa chiesti prima che lo speaker abbia il brano aspettano il brano invece di andare persi. La console dice il punto chiesto, mentre i sottotitoli e il karaoke seguono il suono dello speaker, e dopo un salto la battuta in corso si dice una volta sola. All'uscita la chiusura aspetta, al più due secondi, che lo stop arrivi allo speaker.
- Provato su GabryBar vero, sul video di quasi due ore: i salti con Q dentro la parte già convertita suonano dal punto nuovo in 21 millesimi; tre Maiuscolo con Q di fila vanno avanti di 30 secondi, in tre quarti di secondo; la fine in tre decimi, l'inizio in poco più di un secondo, un'ora avanti in due decimi; due Maiuscolo con la virgola di fila arrivano due capitoli avanti, in mezzo secondo. La finestra non si è mai fermata più di un millesimo.
- Un salto che lo speaker non conferma entro i 10 secondi di pychromecast non vale più come speaker perso, e la musica non torna sul PC: uno speaker spento o uscito dalla rete si riconosce dalla connessione che cade. Dopo la chiusura di uno speaker, passando a un altro, i suoi comandi che non arrivano non fanno più credere perso quello nuovo.
- Con lo speaker, un salto lontano dopo 20 minuti di ascolto di un brano di un sito dava silenzio fino alla fine del brano: il flusso trovato da yt-dlp vale 20 minuti, e la conversione ripartita dal punto nuovo apriva l'indirizzo scaduto. Ora il convertitore chiede a yt-dlp il flusso nuovo da sé, in disparte, qualche secondo per YouTube, e il brano riprende, mentre gli altri brani e le TV non aspettano. Se yt-dlp non lo trova, il brano finisce in errore invece di restare muto: una ripartenza del WAV in RAM che non scrive niente conta come un guasto, salvo negli ultimi 30 secondi, dove la fine vera può venire prima di quella dichiarata.
- Il WAV in RAM non lascia più indietro convertitori vivi: con una conversione veloce, come quella di YouTube a pezzi, ma già con un file del disco, ogni ripartenza lasciava una libmpv ferma a scrivere in una pipe che nessuno leggeva più, e un filo che la aspettava. Nella prova con libmpv vera, dopo otto ripartenze, prima restavano otto libmpv e otto fili, ora nessuno. Lo stesso per l'audio delle TV convertito dal vivo: restava appesa una chiusura su due, ora nessuna su otto. Il WAV sta in un anello di memoria allocato una volta, invece di una memoria che cresceva a ogni pezzo e a ogni crescita fermava gli altri fili di MeTeOra fino a 90 millesimi; ora al più 28.
- Nelle statistiche, nella sezione della salute, la riga nuova dei salti allo speaker uniti perché ravvicinati, e di quelli senza risposta in tempo, con la musica rimasta sullo speaker.
- Le prove sono in tests/test_lontano.py, tests/test_wav_in_ram.py, tests/test_motore.py, tests/test_indirizzi.py, tests/test_trasmissione.py, tests/test_statistiche.py e tests/test_registrazioni.py.

## [3.26.4] - 2026-11-15

Quattro correzioni nelle registrazioni, trovate rifacendole per le note di Gabriele.

- L'unione delle parti non ricodifica più, ed è giusta. Un MP3 di più parti teneva l'intestazione della prima, e mutagen e lo schedario ne leggevano la durata della sola prima parte; un Opus di più parti era un Ogg concatenato, dove libmpv non saltava oltre la prima. Ora MP3 e AAC si accodano a fotogrammi, anche togliendo la riserva, e l'MP3 ha l'intestazione rifatta per tutto il file; il WAV si taglia al campione, senza il terzo di secondo di silenzio che libmpv aggiungeva in coda a ogni parte; l'Opus diventa un Ogg solo, senza ricodificare; il FLAC si riscrive come prima, senza perdere niente. Un'ora di MP3 si scorre in quattro centesimi di secondo.
- R durante un'unione lunga non ferma più la finestra: secondi e byte si leggono senza aspettare, e R dice a che punto è il salvataggio in disparte. Una registrazione rimasta a parti separate dice i secondi e i byte di tutte, non zero e la sola prima.
- Alt e Maiuscolo con R, dopo la domanda, ricontrolla che la registrazione sia ancora quella in corso: un Sì poteva cancellare una registrazione finita da sé mentre la domanda era aperta.
- Due registrazioni con lo stesso titolo nello stesso secondo non hanno più lo stesso file: il nome guardava .parziale, mentre le parti sono .parziale1 e seguenti.
- Le prove sono in tests/test_registrazioni.py, con le unioni lette da mutagen e da libmpv.

## [3.26.0] - 2026-11-15

Sei novità nelle registrazioni, chieste da Gabriele: l'attesa di Alt con R diventa un interruttore che segue la sorgente, con i marker, gli avvisi, il ricollegamento, la chiusura che aspetta il salvataggio e il recupero all'avvio.

- Alt con R è l'interruttore dell'attesa: la accende, con il suo suono e una riga, e la spegne, con il suono dell'attesa spenta; prima valeva una volta sola, e la toglieva Alt e Maiuscolo con R, che ora serve solo a eliminare la registrazione in corso, dopo la domanda. All'avvio l'attesa è sempre spenta. Accesa, registra tutto quello che passa in streaming, anche quello che suona già, ma non il silenzio: quando il lettore è in pausa, fermo, suona un file del disco o è finito, la registrazione della diretta va in pausa da sé, senza suono, anche per ore, e il file non ha vuoti; quando la stessa sorgente torna a suonare riprende nello stesso file, con un marker dove riprende, come Ripresa alle 16.05. Quando parte un'altra sorgente il file di prima si chiude e si salva in disparte, e la sorgente nuova ha un file suo; la riga della registrazione finita arriva senza il suono della fermata. Ogni cambio deve restare per due secondi e mezzo, contro i cambi rapidi e la dissolvenza. La pausa a mano, Maiuscolo con R, vince sempre su quella automatica. Le puntate, come i podcast e i video, il registratore le scarica intere: la pausa dell'ascolto non le tocca, e quando parte un'altra sorgente si chiudono con quello che hanno scaricato. Ctrl con R chiude il file e spegne anche l'attesa. Una sorgente la cui registrazione non parte si riprova ogni minuto mentre suona, o appena riparte. Una diretta si riconosce anche dalla registrazione stessa, a file aperto, come una radio aperta con Ctrl con V.
- I marker automatici: a ogni titolo in onda nuovo della sorgente, preso dalla connessione del registratore, un marker di MeTeOra sul file registrato, raggiungibile con Y, con il titolo per nome. Il titolo di partenza sta all'inizio del file; due marker automatici stanno ad almeno 20 secondi, e un titolo che arriva prima rinomina quello di prima; un titolo già andato in onda negli ultimi dieci minuti, come il nome della radio fra un brano e l'altro, non fa un marker nuovo. Le puntate hanno per marker i loro capitoli. Le posizioni sono quelle del file finale, senza le pause e senza la riserva tagliata.
- Gli avvisi: a ogni marker automatico, quello di un titolo quando il suo nome è fermo, venti secondi dopo, quello di una ripresa appena arriva l'audio, e comunque ogni dieci minuti, mentre si registra o si aspetta la sorgente, e sempre con l'attesa accesa, una riga nella console senza suono, letta come le altre secondo F10, come Registro Rai Radio 3, marker 4: Caruso, a 1:02:15, o Registro Rai Radio 3: 1:20:00, 75 MB. L'avviso dei dieci minuti dice anche la pausa automatica, il ricollegamento e la sorgente che non si registra. I capitoli di una puntata, che scarica più veloce dell'ascolto, si dicono al più ogni dieci secondi.
- Se la connessione del registratore cade mentre il lettore suona ancora la sorgente, il registratore si ricollega da sé, dopo 1, 2, 5, 10 e 30 secondi, e continua nello stesso file; la console dice che si è ricollegata quando arriva di nuovo l'audio, e R dice che si sta ricollegando. Della riserva che la radio manda alla connessione nuova si toglie solo il doppione, contato dall'ultimo dato arrivato, e i secondi della caduta che la riserva riporta restano. Dopo cinque tentativi la registrazione finisce, e la console lo dice.
- La chiusura aspetta il salvataggio: chiudendo MeTeOra con una registrazione aperta o in salvataggio, un suono nuovo dice che la richiesta è arrivata, il lettore si ferma, l'attesa si spegne, le registrazioni si chiudono e si salvano in disparte, e la console dice che MeTeOra si chiude appena è tutto salvato, con a che punto è; finito, MeTeOra si chiude da sé. Sempre, senza uscita d'emergenza: un altro Esc ridice il suono e a che punto è. Un errore imprevisto nel salvataggio non blocca la chiusura: le parti si salvano come file separati, e la console lo dice. L'aggiornamento automatico non si propone mentre una registrazione è aperta o si salva, e si ripropone al prossimo avvio. Allo spegnimento di Windows, mentre si salva, MeTeOra lo rifiuta e Windows mostra il motivo; se si spegne lo stesso, le parti si salvano subito come file separati.
- All'avvio le registrazioni rimaste a metà da un crollo si recuperano in disparte: le parti si uniscono con i loro tagli e i loro marker, grazie a un file delle parti che ora le accompagna, oppure diventano file separati, e la console lo dice. libmpv scrive sul disco ogni pacchetto appena fatto, e la parte in corso al crollo c'è fino all'ultimo pacchetto: prima scriveva a blocchi di 256 KB, e una parte MP3 a 128 kbps più giovane di sedici secondi era vuota.
- I tre suoni nuovi, scelti fra quelli della collezione che nessuna app usava, come ha chiesto Gabriele, e firmati da GBUtils V295: l'attesa accesa, casella_solo_nuovi_spuntata, al posto di meteora_registrazione_in_ascolto, e l'attesa spenta, casella_solo_nuovi_tolta, la coppia di una casella che sale e scende, alzata di volume perché era la più bassa dei suoni di MeTeOra; la chiusura rimandata, spia_che_si_spegne.
- Nelle statistiche, la sezione Le registrazioni conta nella prima riga le registrazioni partite dall'attesa, e ha le righe nuove dell'attesa accesa e spenta, delle pause e delle riprese automatiche, dei ricollegamenti, delle riprove, dei marker e degli avvisi, del tempo dei salvataggi con il primato, delle chiusure e degli aggiornamenti rimandati e dei recuperi all'avvio.
- Le prove sono in tests/test_registrazioni.py, con una diretta vera da un server ICY in locale al passo dell'orologio, la rete che si pianta, un crollo vero a metà registrazione e la giunzione dell'MP3 decodificata.

## [3.20.0] - 2026-11-14

- Due voci nuove nelle impostazioni, dopo Anticipo del karaoke, chieste da Gabriele perché ognuno regoli la vista del karaoke a tutto schermo per i suoi occhi e il suo schermo. Dimensione del karaoke a tutto schermo: quanto è alta la riga da cantare, in percentuale dell'altezza dello schermo, da 3 a 30, di partenza 10, quella della 3.18.0; le prossime restano due terzi di lei. Colore della riga da cantare: tre percentuali di rosso, verde e blu, come negli altri colori, per esempio 100.100.0; il campo vuoto, di partenza, tiene il colore automatico della 3.18.0, quello che risalta più del testo della console.
- Le due voci valgono subito, anche con la vista aperta, che si ridisegna senza prendere il fuoco alle impostazioni.
- Le prove sono in tests/test_valori.py, tests/test_finestra.py e tests/test_karaoke.py.

## [3.19.1] - 2026-11-14

- I sottotitoli che scorrono, come quelli automatici di YouTube, non ripetono più ogni riga. Nella verifica chiesta da Gabriele, con un video di Superquark, ogni sottotitolo ha due righe e quella di sotto sale sopra nel sottotitolo dopo: MeTeOra diceva ogni riga due volte, e a volte una terza, sola, nel passaggio. Ora, se un sottotitolo comincia con l'ultima riga di quello di prima, si dice solo il resto, e niente se non c'è altro. Un sottotitolo uguale a quello di prima, come un ritornello, si dice ancora intero, e dopo un salto il primo si dice intero.
- Nelle statistiche, la sezione dei sottotitoli conta le righe che scorrono non ridette.
- Le prove sono in tests/test_finestra.py.

## [3.19.0] - 2026-11-14

- I sottotitoli dei video anche con lo speaker Cast, chiesto da Gabriele: con lo speaker il video suona solo lassù, e libmpv non leggeva i suoi sottotitoli. Ora un lettore ombra, una libmpv muta, sull'uscita nulla e senza immagine, apre lo stesso video sul PC e lo tiene al punto dello speaker: ogni quarto di secondo guarda dove è lo speaker, salta lì se se ne scosta più di quattro decimi, e si mette in pausa con lui. I suoi sottotitoli arrivano come sul PC: quelli dentro il file, quelli accanto, quelli dei siti come YouTube, e il testo del karaoke di un LRC accanto al video. D li sceglie e li spegne come sempre, e con i sottotitoli accesi la prima traccia si sceglie da sola.
- Per i brani dei siti l'ombra parte solo se il sito ha i sottotitoli, e scarica l'audio una seconda volta; per i video sul disco parte sempre, e non costa quasi niente. I sottotitoli fatti di immagini non si danno: senza l'immagine non si leggono.
- La verifica chiesta da Gabriele, con un video vero di YouTube con i sottotitoli automatici: arrivano sul PC, e quindi anche con le cuffie Bluetooth, che sono un'uscita del PC come le altre, e con lo speaker, dal lettore ombra.
- Nelle statistiche, la riga delle righe con lo speaker conta anche i sottotitoli dei video.
- Le prove sono in tests/test_motore.py.

## [3.18.0] - 2026-11-14

- La vista del karaoke a tutto schermo, chiesta da Gabriele per chi canta guardando lo schermo. Si accende e si spegne con il video, Maiuscolo e Ctrl con F1: con il video acceso, un brano da cantare senza un video suo, come un MIDI, un KAR o un audio con il suo LRC, la apre da sé, anche con lo speaker Cast. In alto la riga da cantare, in grassetto, alta circa un decimo dello schermo e in un colore che risalta di più sullo sfondo: il giallo sugli sfondi scuri, o il bianco se il testo è già giallo, il blu scuro o il nero su quelli chiari, scelto con il contrasto del WCAG. Sotto arrivano le tre prossime, alte due terzi di lei, nei colori della console; quelle già cantate spariscono, e il testo scorre da solo. Le misure seguono lo schermo e non i caratteri della console: con quelli, il doppio a 8 punti, su uno schermo da 1920 per 1080 la riga era alta il 3% e non si leggeva da lontano. Gabriele ha scelto le misure e le tre righe. Le righe lunghe vanno a capo fra le parole.
- I tasti di MeTeOra funzionano anche con la vista davanti; Esc la nasconde per il brano in corso, e Maiuscolo con F1 la riapre. Con un dialogo aperto aspetta che si chiuda, come il video. Le frasi di Maiuscolo e Ctrl con F1 e la guida rapida lo dicono.
- Nelle statistiche, la sezione del video conta le volte che la vista del karaoke si apre e si nasconde.
- Le prove sono in tests/test_karaoke.py.

## [3.17.2] - 2026-11-14

- Le righe dei sottotitoli e del karaoke arrivano nella console senza l'ora in fondo, chiesto da Gabriele: l'ora è dei messaggi di MeTeOra, non dei testi da leggere o da cantare. La sintesi e il braille le avevano già senza.
- Le prove sono in tests/test_karaoke.py.

## [3.17.1] - 2026-11-14

- La console segue le righe nuove anche per chi guarda lo schermo. Una persona che cantava il karaoke, trovato da Gabriele, la vedeva tornare in cima a ogni riga: ogni riga nuova va in fondo e il cursore torna dove era, perché NVDA e la barra braille non si spostino, e la vista seguiva il cursore. Ora la vista torna in fondo senza toccare il cursore; se chi guarda è salito con la rotellina a rileggere, resta lì, e segue di nuovo le righe quando riscende in fondo, come nelle chat e nei terminali.
- Le prove sono in tests/test_finestra.py.

## [3.17.0] - 2026-11-14

- Il testo del karaoke anche con lo speaker Cast. Gabriele suonava i MID e i KAR su GabryBar e il testo non arrivava più: con lo speaker il brano non suona in libmpv, e la traccia del karaoke, che è una traccia di sottotitoli di libmpv, non c'era. Era così dalla 1.117.0, quando sono arrivati gli speaker: non un difetto nuovo, ma un pezzo che mancava. Ora MeTeOra legge il testo del brano come sempre, dai MIDI e dai KAR, dai file LRC e dai tag, e con lo speaker lo dice seguendo la posizione che lo speaker riferisce, dieci volte al secondo: ogni riga quando comincia, con il modo e l'anticipo del karaoke, alla sintesi, al braille e nella console. Dopo un salto ridice la riga in corso, come sul PC.
- Il testo è una traccia come le altre: si sceglie da solo con i sottotitoli accesi, e i tasti dei sottotitoli lo accendono e lo spengono. La barra braille a blocchi ha il tempo che resta alla riga.
- Lo speaker dice la sua posizione con un piccolo ritardo: la riga può arrivare qualche decimo di secondo prima o dopo il canto. I sottotitoli dei video, con lo speaker, restano fuori.
- Nelle statistiche, la sezione del video e dei sottotitoli conta le righe del karaoke dette con lo speaker.
- Le prove sono in tests/test_karaoke.py e in tests/test_motore.py.

## [3.16.2] - 2026-11-14

- L'etichetta degli Indirizzi diceva meno brani di quelli che c'erano, trovato da Gabriele: 8 detti e 10 dentro. Un brano che entrava dopo un minuto di ascolto, come un risultato della ricerca, andava negli Indirizzi, ma l'etichetta restava al conto di prima, anche riaprendo il ramo, fino al riavvio o a un altro cambiamento delle playlist. Ora un ramo chiuso dice subito il conto nuovo, e uno aperto lo dice quando si riapre, insieme al brano nuovo. Ogni playlist che si riapre rifà la sua etichetta.
- Cerca contenuti e il ramo dei risultati non entrano nel conto, come prima: l'etichetta conta i brani, e le playlist dei siti a parte.
- Le prove sono in tests/test_indirizzi.py.

## [3.16.1] - 2026-11-14

- Le anteprime di SoundCloud non entrano più nei risultati della ricerca dei contenuti, chiesto da Gabriele: i brani che il sito fa sentire interi solo agli abbonati, come quelli ufficiali di Rocco Hunt, arrivano lunghi esattamente 30 secondi, e suonavano solo quelli.
- Nelle statistiche, la riga nuova della ricerca conta le anteprime tolte.
- Le prove sono in tests/test_indirizzi.py.

## [3.16.0] - 2026-11-14

- YouTube Music di riserva nella ricerca dei contenuti. Gabriele cercava Rocco Hunt - Nu juorno buono e trovava pochi risultati, tutti di SoundCloud: per certe ricerche, qui bastava la parola juorno, YouTube chiede a chi non ha fatto l'accesso di confermare l'età e al posto dei risultati manda solo quell'invito, anche se i video sono per tutti, e yt-dlp trovava zero voci senza dire niente. YouTube Music non lo chiede: quando YouTube non dà niente, MeTeOra cerca lì dieci brani e dieci video, anche con Mostra altri risultati. Questi risultati hanno solo il titolo, senza autore e durata, che arriva quando il brano si apre, e il loro indirizzo è quello di YouTube.
- Nelle statistiche, una riga nuova nella sezione degli indirizzi conta le ricerche passate a YouTube Music e i loro risultati.
- Le prove sono in tests/test_indirizzi.py.

## [3.15.0] - 2026-11-14

Le registrazioni per la post-produzione, chieste da Gabriele: oltre ai kbps, i parametri dei formati senza perdita.

- Le voci Formato delle registrazioni e Qualità delle registrazioni diventano una sola, Formato e qualità delle registrazioni, a due passi: prima la lista dei formati, poi i parametri di quello scelto, una lista dopo l'altra, ognuna sulla scelta di adesso. Per MP3, Opus e AAC i kbps e i canali; per WAV i bit, 16, 24 o 32 in virgola mobile, la frequenza e i canali; per FLAC lo stesso, con i bit fino a 24. Escape in una qualunque lascia tutto com'era. La riga della voce dice tutto, come WAV a 24 bit, 48 kHz, stereo.
- La frequenza dei formati senza perdita è quella della sorgente, ora fino a 96 kHz invece di 48, oppure una fissa, 44.1, 48 o 96 kHz, per stare nella frequenza del progetto.
- I canali, per tutti i formati: come la sorgente, il comportamento di prima, oppure sempre mono o sempre stereo. In mono i formati con perdita usano metà dei kbps, come prima con le sorgenti mono.
- Il WAV ha l'opzione RF64 di FFmpeg: resta un WAV normale fino ai 4 GB e passa a RF64 oltre, dove l'intestazione del WAV non basta più. A 32 bit in virgola mobile, 48 kHz e stereo, i 4 GB arrivano dopo poco più di tre ore.
- Provato con la libmpv di MeTeOra, leggendo le intestazioni vere dei file: WAV a 16, 24 e 32 bit in virgola mobile, FLAC a 16 e 24, a 44.1, 48 e 96 kHz, mono e stereo.
- La descrizione delle registrazioni senza perdita dice i bit, come FLAC a 24 bit, stereo, 48 kHz, nella console e con R.
- Nelle statistiche, la sezione Le registrazioni conta quelle senza perdita per profondità.
- Le prove sono in tests/test_registrazioni.py.

## [3.14.0] - 2026-11-14

- La voce nuova Vai alla cartella delle registrazioni, nelle impostazioni dopo Cartella delle registrazioni, chiesta da Gabriele: apre in Esplora risorse la cartella delle registrazioni, quella scelta o quella di sempre, come Ctrl e Alt con R.
- Nelle statistiche, la sezione Le registrazioni conta anche le volte che la cartella si apre, con il tasto o con la voce, insieme a quelle che cambia.
- Le prove sono in tests/test_registrazioni.py.

## [3.13.2] - 2026-11-14

La verifica delle registrazioni chiesta da Gabriele: l'attesa di Alt con R, lo stop, la pausa, la radio che cade, la chiusura e le registrazioni di ore. Le prove vere, con libmpv e una radio finta in locale che manda un MP3 al passo dell'orologio con quattro secondi di riserva: lo stop chiude il file in 0.12 secondi; una radio che cade chiude la registrazione come interrotta, con il file e quello che è arrivato; la pausa e la ripresa tolgono la riserva, e l'unione di dieci secondi ci mette 0.2 secondi. Due correzioni.

- Con l'attesa di Alt con R, un indirizzo che entrava con il passaggio preparato, come il brano seguente di una playlist di YouTube con la dissolvenza, non si registrava: la registrazione partiva solo per un brano suonato da capo. Ora parte anche per lui.
- Le registrazioni lunghe riprese dopo una pausa: l'unione che le riscrive in un file solo ci mette minuti, 51 secondi per due ore di MP3 su questo PC, circa tre minuti e mezzo per otto ore, e dopo dieci minuti si fermava, lasciando un file troncato e cancellando le parti. Ora si aspetta finché il file cresce, a qualunque lunghezza; se l'unione si blocca o fallisce, le parti restano file da ascoltare, come Rai Radio 3 2026-11-14 10.00.00 parte 1.mp3 e parte 2, e la console lo dice. Anche le parti che si accodano senza riscriverle non passano più tutte in memoria.
- Nelle statistiche, la sezione Le registrazioni conta le registrazioni rimaste a parti separate.
- Le prove nuove sono in tests/test_registrazioni.py.

## [3.13.0] - 2026-11-14

- La voce nuova Cartella delle registrazioni, nelle impostazioni dopo Qualità delle registrazioni, chiesta da Gabriele: Invio apre la finestra delle cartelle di Windows, sulla cartella di adesso, e quella scelta riceve le registrazioni nuove. Di partenza è quella di sempre, Registrazioni accanto ai dati, e sceglierla di nuovo la rimette così. Una cartella dove non si può scrivere si rifiuta, con il motivo; una che non si trova più, per esempio su un disco staccato, la voce lo dice. Le registrazioni di prima restano dove sono, e una in corso finisce dov'è.
- Il ramo Registrazioni e Ctrl e Alt con R mostrano la cartella scelta.
- Nelle statistiche, la sezione Le registrazioni conta le volte che la cartella cambia.
- Nel repository, il .gitignore tiene fuori i file delle registrazioni ovunque, anche se la cartella scelta ci sta dentro.
- Le prove nuove sono in tests/test_registrazioni.py.

## [3.12.0] - 2026-11-13

Pubblicata il 13 novembre 2026, con l'installatore e lo zip: la sesta release, che porta agli utenti tutto quello che è venuto dopo la 3.8.1, dalle radio Recenti della 3.8.2 alla ricerca dei contenuti della 3.9.0, le radio senza distorsioni della 3.11.0 e le radio e le TV sugli speaker Cast. Prima, il 13 novembre, la tappa 19 d del piano, Voce chiara e Cuffia: con l'ascolto alla cieca Gabriele non ha sentito miglioramenti, e non sono entrate; la issue 40 si è chiusa con il resoconto.

Le TV sugli speaker Cast. Le due TV coreane della ricerca buddhi, Buddhist Broadcasting System TV e Buddhist True Network TV, sono flussi video HLS, a 1080p e 720p, che radio-browser mette fra le radio: MeTeOra le mandava a GabryBar com'erano, e lo speaker, solo audio, le rifiutava dopo 7 e 13 secondi senza mai partire. Sul PC suonano.

- Una lista HLS con varianti video, che lo dicono con RESOLUTION o con un codec video, va allo speaker con l'audio convertito dal vivo: la legge libmpv, in modo codifica, come per i video, e lo speaker riceve un WAV senza fine, a 48 kHz, 16 bit e stereo, senza perdita. Lo speaker la tiene come una diretta. Il WAV dice di durare più di sei ore, quanto la sua intestazione sa dire. Scelta di Gabriele.
- Una lista che non dice se ha il video, come una lista di pezzi senza varianti, va allo speaker com'è. Se lo speaker la rifiuta, la riprova che MeTeOra fa dopo un errore la manda con l'audio convertito, e così da lì in poi, finché MeTeOra resta aperto.
- La prova della conversione vera sul PC, con Buddhist Broadcasting System TV: l'audio arriva dopo circa cinque secondi, e in 40 secondi ne passano 60, perché la TV manda subito l'arretrato.
- La prova su GabryBar del 13 novembre 2026, al 10% del volume, con il via di Gabriele, insieme alla 3.11.6: BBC World Service suona 150 secondi senza fermarsi, con 15 punti rotti tolti; le due TV partono dopo tre o cinque secondi e suonano i loro 70 secondi; Radio Armisa, per controllo, come sempre.
- Nelle statistiche la riga delle radio ripetute a uno speaker conta anche le TV con l'audio convertito dal vivo e le liste rifiutate dallo speaker, poi convertite.
- Dentro: wav_in_ram.FlussoPcm, il WAV senza fine riempito dalla pipe; diretta.lista_con_video; in lontano.py un giro solo, _passa, per la radio letta e per la TV convertita.
- Corretta una gara della pipe con nome, che vale anche per il WAV in RAM dei brani: se il convertitore scriveva tutto e chiudeva prima che MeTeOra si mettesse in ascolto, Windows rispondeva ERROR_NO_DATA e i byte scritti si perdevano. Ci sono ancora, e ora si leggono. L'ha trovata la suite completa, girata mentre la prova su GabryBar caricava il PC.
- Le prove nuove sono in tests/test_diretta.py, tests/test_wav_in_ram.py e tests/test_lontano.py.

## [3.11.6] - 2026-11-13

Il collaudo della 3.11.4 e della 3.11.5, con le radio su GabryBar: BBC World Service si fermava con Non riesco a suonare, e le due TV coreane della ricerca buddhi non partivano.

- Le prove sul PC, con l'uscita nulla: le tre suonano due minuti e mezzo senza errori. BBC World Service ha, circa ogni 15 secondi, da 3 a 166 byte rotti fra un fotogramma MP3 e l'altro, uguali byte per byte con e senza MeTeOra: arrivano dal server. libmpv li salta.
- La prova su GabryBar, al 10% del volume, con il via di Gabriele: la BBC si ferma con un errore dello speaker dopo 27 secondi; Radio Armisa, per controllo, suona tutti i novanta secondi.
- Il ripetitore passa allo speaker solo fotogrammi interi, per le radio MP3 e AAC: toglie i byte rotti fra l'uno e l'altro, e i fotogrammi troncati, senza convertire niente. Un cambio di formato vale se lo conferma il fotogramma dopo; un flusso che si dice MP3 o AAC ma non lo è passa com'è. Sui tre minuti della BBC catturati il 12 novembre il filtro toglie 15 punti rotti, 1389 byte, e l'uscita è una catena di 10090 fotogrammi senza buchi. Scelta di Gabriele, per l'MP3 e per l'AAC.
- Nelle statistiche, fra le raccolte, la riga nuova Radio MP3 e AAC ripetute a uno speaker, con i punti rotti tolti e il loro peso.
- Le prove nuove sono in tests/test_diretta.py e in tests/test_lontano.py.

## [3.11.5] - 2026-11-12

- Nelle statistiche, alla riga Da dove, le radio hanno la loro sorgente, Radio, dalle Recenti, dai gruppi e dalle ricerche del ramo Radio, e i risultati di Cerca contenuti la loro, Ricerca dei contenuti. Prima contavano come file aperti da soli, perché le loro liste non hanno una cartella. Il tempo già contato resta dov'era. Scelta di Gabriele.
- La prova nuova è in tests/test_verifica_3113.py.

## [3.11.4] - 2026-11-12

La prova fallita del collaudo dalla 3.8.2 alla 3.11.3: Radio Armisa, ascoltata dal fondo delle Recenti, restava al suo posto.

- Una radio delle Recenti, o un brano degli Indirizzi, ascoltato per un minuto di fila mentre suona dalla sua lista, sale subito in cima, e chiudendo e riaprendo il ramo lo trovi lì, anche mentre suona. La 3.11.3 lo portava in cima solo quando partiva il brano dopo, o alla chiusura di MeTeOra.
- La fila non rimbalza fra due brani, come nella 3.11.2: finché suona il brano salito in cima, la coda conta il seguente, il precedente e il primo da cui ripartire con la ripetizione nell'ordine di prima.
- La prova del collaudo, scritta per la 3.8.2, non diceva del minuto di ascolto che dalla 3.10.2 serve per entrare fra le Recenti: ora lo dice.
- Le prove nuove sono in tests/test_playlist.py e in tests/test_verifica_3113.py.

## [3.11.3] - 2026-11-12

Le correzioni della verifica delle novità dalla 3.6.0 alla 3.11.1, chiesta da Gabriele e fatta da due sottoagenti, ognuno su metà delle versioni, che hanno riprodotto i difetti con prove loro.

- Indirizzi e Recenti suonati in fila non rimbalzano più all'infinito fra due brani: un brano ascoltato un minuto dalla sua lista sale in cima quando parte il brano dopo, o alla chiusura, e non mentre suona, quando il seguente sarebbe diventato il primo.
- Con la scheda degli effetti a parte, le righe della scheda audio, la lista di Ctrl e Maiuscolo con X, le statistiche e gli avvisi delle uscite dicevano la scheda degli effetti al posto di quella della musica. Ora dicono quella giusta, e la prova che la scheda della musica si apre si fa sulla sua uscita. Una scheda degli effetti che all'avvio non si apre rimanda gli effetti sulla musica, e la console lo dice.
- Ogni salto nel brano, anche con i comandi dei capitoli, fa ricominciare il conto del minuto e il capitolo visto: un capitolo non si dice più due volte dopo Ctrl e Maiuscolo con la virgola.
- Con D spento, i titoli in onda e i capitoli non li legge nemmeno la console letta: vince D, come ha deciso Gabriele.
- Con la console letta, di F12, F2 e F3 si legge solo la prima riga; il resto si legge nella console, dove va il fuoco.
- Un contenuto più corto di un minuto entra negli Indirizzi se lo ascolti fino in fondo, sempre di fila. Decisione di Gabriele.
- Canc o Togli dalle ascoltate su una radio delle Recenti, e Canc su un risultato della ricerca, aggiornano il ramo e lasciano il fuoco sulla voce vicina; Recenti richiuso e riaperto si ricarica.
- F4, Aggiungi ai preferiti e Aggiungi alla playlist su un risultato della ricerca dei contenuti non richiudono più i risultati, e il fuoco resta sul risultato.
- Mostra altri risultati conta solo i risultati davvero nuovi, senza i doppioni, e una pagina che non arriva per un errore si può richiedere.
- Mostra altre radio non resta più bloccata dopo un errore di rete di un certo tipo, e un Aggiorna del gruppo mentre arrivano altre radio non dà più errori.
- Sullo speaker Cast: lo stop e il cambio di radio chiudono subito la lettura della radio anche se la radio tace, e il titolo di una radio di prima non arriva più su quella nuova; una radio che porta a una lista va allo speaker con il suo indirizzo, che lo speaker apre da sé.
- Una registrazione fermata senza niente da scrivere non conta più come file prodotto nelle statistiche.
- Le prove nuove sono in tests/test_verifica_3113.py e in tests/test_lontano.py.

## [3.11.2] - 2026-11-12

- yt-dlp si controlla una volta al giorno, al primo indirizzo aperto o alla prima ricerca dei contenuti, e la console lo diceva solo quando arrivava una versione nuova: da novembre non ne sono uscite, così il controllo sembrava non esserci. Ora la console lo dice anche quando yt-dlp è già all'ultima versione, con il numero, come yt-dlp è già all'ultima versione, 2026.10.26. Chiesto da Gabriele.

## [3.11.1] - 2026-11-12

Le radio sugli speaker Cast, che non suonavano: MeTeOra trattava l'indirizzo di una radio come un file del disco, o provava a convertirla in WAV, che vuole una durata.

- Ora MeTeOra fa da ripetitore, senza conversione, come ha scelto Gabriele: legge la radio con la lettura nuova della 3.11.0, toglie i metadati e tiene il titolo in onda, e passa i byte così come sono allo speaker, dal suo server, come diretta senza fine. Lo speaker decodifica, e il PC quasi non lavora.
- Un solo collegamento verso la radio, anche per un gruppo di altoparlanti, dove lo speaker capogruppo prende il flusso e lo distribuisce agli altri.
- Va anche con le radio dei server vecchi, che rispondono ICY 200 OK, e con i certificati scaduti, che lo speaker da solo potrebbe non aprire. Le dirette a pezzi, come le m3u8, lo speaker le apre da sé.
- Il titolo in onda arriva nella console, e Dove sono lo dice, anche con lo speaker.

## [3.11.0] - 2026-11-12

Le radio senza distorsioni, issue 46: Gabriele sentiva in molte radio piccoli guasti nel suono, a intervalli più o meno regolari.

- La causa, misurata l'11 novembre 2026: la lettura di rete di libmpv consegnava al decodificatore pezzi rotti dell'audio, fino a 56 errori in 25 secondi su Cadena 100 e 41 su NFBRN. I filtri di MeTeOra e la riserva della rete erano innocenti.
- Ora le dirette HTTP e HTTPS, come le radio di Icecast e Shoutcast, le legge MeTeOra, e passa a libmpv solo l'audio: zero errori su NFBRN, Cadena 100 e BBC World Service, in quaranta secondi di prova ciascuna.
- Il titolo in onda arriva come prima: MeTeOra chiede i metadati ICY, li toglie dall'audio e legge da sé il titolo. Se il server chiude, MeTeOra si ricollega qualche volta, come faceva libmpv.
- Le registrazioni delle radio usano la stessa lettura, e anche i loro file escono senza errori.
- Le dirette a pezzi, come le m3u8 della BBC e di RNE, restano a libmpv, e così un indirizzo che porta a una lista: MeTeOra lo riapre da sé con libmpv. Allo speaker Cast va ancora l'indirizzo vero.
- Come faceva libmpv, i certificati HTTPS delle radio non si verificano: molte li hanno scaduti o incompleti.
- La rilettura di un sottoagente ha trovato e fatto correggere, prima del rilascio: lo stop su una radio che tace, che aspettava fino a quindici secondi; una riconnessione fallita che chiudeva la radio; il titolo in onda cancellato dai metadati di libmpv; e le registrazioni, che ora a una caduta si interrompono invece di ricollegarsi e infilare nel file secondi già registrati.
- Dentro: diretta.py, nuovo, con il protocollo diretta:// registrato nei lettori del motore e delle registrazioni; tests/test_diretta.py, con un server ICY finto in locale.

## [3.10.3] - 2026-11-12

- Un indirizzo o una radio che, dopo un minuto di ascolto di fila, entra negli Indirizzi o fra le Recenti, o ci torna in cima, ora ha il suo suono, oltre alla riga della console: spia_che_si_accende, due lampi e una nota che sale e resta, votato 4 da Gabriele all'ascolto alla cieca dell'11 novembre 2026 e libero. Firmato da MeTeOra in GBUtils V252.

## [3.10.2] - 2026-11-11

- Anche le radio entrano fra le Recenti solo dopo un minuto di ascolto di fila, come gli indirizzi: le radio provate per pochi secondi non entrano più. Una pausa o uno stop fanno ricominciare il conto, e la console dice quando una radio entra, o torna in cima. Chiesto da Gabriele.
- radio-browser sa comunque che una radio è partita, come chiede a chi lo usa; le statistiche contano anche le radio entrate fra le Recenti.

## [3.10.1] - 2026-11-11

- Un risultato della ricerca dei contenuti entra negli Indirizzi dopo un minuto di ascolto di fila, invece di dieci secondi, e così un brano degli Indirizzi torna in cima; la console lo dice. Chiesto da Gabriele.

## [3.10.0] - 2026-11-11

Le ricerche che non si fermano, come ha chiesto Gabriele: dove una ricerca si fermava a un numero di risultati, in fondo c'è la voce che la continua, come fa da sempre la ricerca in tutto MeTeOra con Mostra altri risultati.

- Cerca contenuti: in fondo ai risultati, finita la ricerca, Mostra altri risultati cerca i trenta seguenti, venti di YouTube e dieci di SoundCloud, che arrivano man mano in fondo al ramo; la console dice quanti ne sono arrivati, o che non ce ne sono altri, e allora la voce sparisce.
- Radio: in fondo alla ricerca per nome e ai gruppi per paese, genere e lingua, quando radio-browser ne ha altre, Mostra altre radio chiede le trecento seguenti, senza doppioni.
- Invio e il menu della voce fanno lo stesso; il fuoco resta sull'ultimo risultato di prima, e i nuovi arrivano subito sotto.
- Le statistiche contano gli altri risultati e le altre radio chiesti.
- Dentro: indirizzi.cerca a pagine, un motore alla volta con --playlist-items; radio.stazioni con inizio, e la sua Pagina che sa se è piena.

## [3.9.2] - 2026-11-11

Le statistiche delle registrazioni, come le altre raccolte, su domanda di Gabriele.

- Le registrazioni hanno una sezione loro, Le registrazioni, dopo Playlist e Preferiti, al posto della riga che stava lì: avviate e con l'attesa di Alt con R, i file prodotti con il tempo e il peso, la media per registrazione, quante dalle dirette e quante dalle puntate, i formati, la registrazione più lunga e la più pesante, con la sorgente e la data, poi pause, interruzioni ed eliminazioni.
- Formato, sorgente e primati si contano dalle registrazioni finite da adesso: quelle di prima restano nei totali.

## [3.9.1] - 2026-11-11

- Un risultato della ricerca che entra negli Indirizzi dopo dieci secondi di ascolto di fila ora lo dice nella console, come Caruso, Lucio Dalla: dieci secondi di ascolto di fila, ora è negli Indirizzi; se c'era già, dice che torna in cima. Chiesto da Gabriele.

## [3.9.0] - 2026-11-11

La ricerca dei contenuti in rete, issue 47, come l'ha chiesta Gabriele.

- La prima voce del ramo Indirizzi è Cerca contenuti: Invio chiede che cosa cercare, Esc annulla, e Invio fa partire la ricerca, con yt-dlp, prima su YouTube, venti risultati, e poi su SoundCloud, dieci, video e audio.
- La ricerca lavora in disparte, e i risultati arrivano man mano nel ramo Ricerca di, subito dopo Cerca contenuti, con il titolo, l'autore e la durata; la riga del ramo dice quanti sono, e cerco ancora finché la ricerca va avanti. Una ricerca nuova prende il posto di quella di prima.
- I risultati si navigano e si suonano come gli altri brani, e il loro menu ha Riproduci, Aggiungi alla playlist, Aggiungi ai preferiti, Copia l'indirizzo e Cerca contenuti.
- Un risultato entra negli Indirizzi solo dopo dieci secondi di ascolto di fila: una pausa, uno stop o un salto fanno ricominciare il conto. Anche un brano degli Indirizzi, ascoltato dieci secondi di fila, torna in cima.
- Gli Indirizzi tengono cento brani, dal più recente: al centounesimo esce quello ascoltato meno di recente, come le radio recenti.
- Le statistiche contano le ricerche, i risultati e quelli entrati negli Indirizzi.
- Dentro: indirizzi.cerca, che legge yt-dlp con -j una riga alla volta; il giro di ogni secondo guarda il brano in rete che suona.

## [3.8.2] - 2026-11-11

Le radio ascoltate di recente, come ha chiesto Gabriele, perché il ramo Radio non si affolli.

- Stanno in un sottoramo loro, Recenti, in cima al ramo Radio, prima di Per paese, Per genere e Per lingua; c'è solo quando ne hai ascoltata almeno una, e la sua riga dice quante sono, come Recenti, 12 radio.
- Sono cento invece di cinquanta: riascoltarne una la riporta in cima, e alla centounesima esce quella ascoltata meno di recente.
- Il menu di Recenti ha Riproduci, che le suona tutte dalla più recente, e Cerca una radio; una nuova ricerca non lo toglie.

## [3.8.1] - 2026-11-11

Pubblicata l'11 novembre 2026, con l'installatore e lo zip: la quinta release, che porta agli utenti tutto quello che è venuto dopo la 2.6.6, dalle aperture senza limiti della 2.7.0 alla localizzazione della 3.0.0, i componenti aggiuntivi, gli indirizzi dei siti, le radio, le registrazioni, la scheda degli effetti, la console letta e i capitoli detti suonando. Senza il passaggio da VirusTotal, come le due release prima.

Dal collaudo di Gabriele della 3.8.0, passata intera, con i tre suoni nuovi.

- NVDA, con Insert e F sulla console e sul cruscotto, diceva lo sfondo bianco anche con un altro colore nelle impostazioni: MeTeOra colorava lo sfondo del controllo, ma i caratteri restavano con lo sfondo automatico di Windows, che è quello che NVDA legge. Ora anche i caratteri hanno lo sfondo scelto.
- I suoni della scheda degli effetti e della lettura della console sono quelli approvati da Gabriele: folata_verso_destra, sonar_con_due_echi e soffio_che_si_ferma, firmati da MeTeOra in GBUtils V251.

## [3.8.0] - 2026-11-11

Titoli, capitoli e sottotitoli dei contenuti in rete, issue 45.

- D accende e spegne insieme i sottotitoli letti, i titoli in onda delle radio e i capitoli nuovi, che vanno dove dice Dove vanno sottotitoli e karaoke. Decisione di Gabriele: fino alla 3.7 il titolo in onda si leggeva anche con D spento.
- Quando la riproduzione entra da sé in un capitolo nuovo, la console lo dice, come Capitolo 2 di 12: Il titolo, 3:10, e con D acceso anche la sintesi e il braille: nei file, come gli audiolibri, e negli indirizzi in rete, come i video di YouTube con i capitoli. Dopo un salto no, perché lo dicono già i comandi dei capitoli.
- Gli indirizzi dei siti portano i loro sottotitoli, in WebVTT: quelli scritti, in tutte le lingue, e quelli automatici, come quelli di YouTube, nella lingua del video e in quella di MeTeOra, che libmpv sceglie per prima. Con D si leggono come quelli dei file.
- Le statistiche contano i capitoli detti suonando.
- Dentro: indirizzi.sottotitoli_dell_info, Flusso.sottotitoli e sub-files nel motore; il giro di ogni secondo guarda il capitolo.

## [3.7.0] - 2026-11-11

La console letta da sola, issue 44.

- Una voce nuova delle impostazioni, Lettura della console: spenta, il modo di partenza, solo al braille, o al braille e alla sintesi. Accesa, ogni riga che la console scrive, l'esito dei comandi compreso, arriva da sola anche al braille, o al braille e alla sintesi, senza l'ora in fondo: per chi vuole sapere com'è andata senza andare con F6 nella console.
- La famiglia di F10, come l'ha chiesta Gabriele: F10 dice com'è, Ctrl con F10 scende di un passo, Maiuscolo con F10 sale, Ctrl e Maiuscolo con F10 la accendono tutta, Ctrl e Alt con F10 la spengono. Maiuscolo con F10 non apre più il menu della voce, che resta su Invio, Applicazioni e Barra spaziatrice.
- Le righe che vanno già alla sintesi e al braille dei sottotitoli, come Dove sono, non si leggono due volte; una riga che si riscrive, come quella del volume, interrompe la voce di quella di prima. Usa l'uscita della voce Sintesi dei sottotitoli.
- Le statistiche contano le righe lette da sole.

## [3.6.0] - 2026-11-11

La scheda degli effetti, issue 43.

- Una voce nuova delle impostazioni, Scheda degli effetti, accanto a Scheda audio: i suoni di MeTeOra possono andare su una scheda loro, per esempio nelle cuffie mentre la musica va alle casse. Di partenza è La stessa della musica. Ctrl e Maiuscolo con Z, che era libero, apre la sua lista da tutta la finestra, accanto a Ctrl e Maiuscolo con X della scheda audio.
- Se la scheda scelta non c'è più, o non si apre, gli effetti tornano su quella della musica.
- I suoni nuovi della scheda degli effetti e della lettura della console sono segnaposto, fra quelli della V250 senza firma: Gabriele li sente al collaudo.

## [3.5.2] - 2026-11-11

I suoni delle registrazioni, scelti da Gabriele all'ascolto alla cieca della notte fra il 10 e l'11 novembre 2026, al posto dei segnaposto della 3.5.0.

- Per ogni evento tre candidati, in tre stili: nastro, triangolo che scivola; spia, seno che lampeggia; soffio, rumore filtrato. Ha vinto il nastro in sette eventi su otto: l'avvio, la pausa, la fine, l'attesa di Alt con R, l'eliminazione, il ramo Registrazioni e la cartella. La ripresa dalla pausa è della spia, che lampeggia sempre più forte e sale.
- I suoni nuovi sono nella collezione di GBUtils, dalla V250, con il prefisso meteora_. Gli altri sedici candidati ci sono entrati con un nome neutro, come spia_che_si_accende, per altri usi.
- Gli esiti dell'ascolto sono in prototipi/ascolto_registrazioni_esiti.txt.

## [3.5.1] - 2026-11-10

Dal collaudo di Gabriele delle versioni 3.3.1, 3.4.0 e 3.5.0, passate tutte, tranne un punto.

- Ctrl con V riconosce negli appunti anche un indirizzo copiato senza https davanti, come www.raiplaysound.it/radio2, e lo suona subito: prima apriva il campo vuoto di Apri un indirizzo. Senza https vale un sito che comincia con www., o che ha una barra dopo di sé, come raiplaysound.it/radio2: il nome di un file, come brano.mp3, resta un nome.
- Nei prototipi l'ascolto alla cieca dei suoni candidati delle registrazioni, tre per evento, per sceglierli al posto dei segnaposto: prototipi/ascolto_registrazioni.py, con i candidati in prototipi/ascolto_registrazioni.json.

## [3.5.0] - 2026-11-10

Le registrazioni, issue 42: MeTeOra registra le radio e gli indirizzi in rete, con la famiglia di R e un ramo nuovo della plancia. Tasti, sorgenti e formati sono decisioni di Gabriele.

- R dice com'è la registrazione: che cosa registra, da quanto, quanto pesa e in che formato, se è in pausa, o se c'è l'attesa di Alt con R. Maiuscolo con R comincia a registrare la radio o l'indirizzo che suona, e premuto ancora mette in pausa e riprende; Ctrl con R la ferma, e la console dice durata, peso e nome del file. Ctrl e Maiuscolo con R portano al ramo Registrazioni, Ctrl e Alt con R aprono la sua cartella in Esplora risorse.
- Alt con R si mette in ascolto, e registra la prossima radio o il prossimo indirizzo in rete che parte, un paio di secondi dopo, il tempo di conoscere la sorgente. Alt e Maiuscolo con R tolgono l'attesa, o eliminano la registrazione in corso, dopo una domanda con No come risposta predefinita.
- Si registrano le radio e gli indirizzi in rete, non i file, che sono già sul disco. La registrazione la fa un lettore a parte, che apre lo stesso flusso: si può cambiare brano, o fermare l'ascolto, e la registrazione va avanti. Chiudendo MeTeOra una registrazione in corso si chiude, e il file resta.
- La pausa salta davvero il pezzo che non vuoi: le radio, a ogni connessione, mandano una riserva di qualche decina di secondi già trasmessi, che MeTeOra toglie alle riprese, e alla fine riscrive i pezzi in un file solo. Una puntata riprende dal punto in cui era, e la registrazione finisce da sola con lei.
- I file vanno nella cartella Registrazioni, accanto al programma, con il nome di ciò che registri, la data e l'ora; il ramo Registrazioni, dopo Radio, li mostra dal più recente, e si suonano come i file di una cartella.
- Due voci nuove nelle impostazioni: Formato delle registrazioni, MP3, il predefinito, Opus, AAC, e senza perdita FLAC e WAV; Qualità delle registrazioni, da 32 a 320 kbps, di partenza 128. La qualità si adatta alla sorgente, per risparmiare spazio: mono se la sorgente è mono, con metà dei kbps, mai più kbps di quelli della sorgente, e campioni al secondo fino ai suoi, al massimo 44.1 kHz; Opus usa sempre i 48 kHz, FLAC e WAV quelli della sorgente fino a 48.
- I comandi dei marker che stavano su R passano a T, decisione di Gabriele: Alt con T dice quanti marker ha il brano, Ctrl con T toglie quelli prima del punto in cui sei, Ctrl e Maiuscolo con T quelli dopo. T e Maiuscolo con T restano come prima.
- Le statistiche contano le registrazioni avviate, quelle con l'attesa di Alt con R, le finite con durata e peso, le pause, le interrotte dal flusso e le eliminate.
- I suoni delle registrazioni sono per ora segnaposto, presi dalla collezione: quelli veri li sceglie Gabriele all'ascolto.
- Nel manuale il capitolo nuovo Le registrazioni.
- Dentro: registrazioni.py, nuovo, con libmpv in modo codifica, la registrazione a pezzi e l'unione con EDL; motore.caratteristiche, con kbps, canali e campioni al secondo della sorgente; suoni.SEGNAPOSTO. tests/test_registrazioni.py, nuovo, con libmpv vero su file locali e niente rete.

## [3.4.0] - 2026-11-10

Le categorie dei Preferiti, issue 41: ora che i Preferiti possono avere anche indirizzi dei siti e radio, suonarli tutti di fila non ha più senso.

- I Preferiti hanno due categorie, per il tipo di media, il meno possibile, come ha chiesto Gabriele: i brani dei file restano nei Preferiti, e ciò che arriva dalla rete, indirizzi e radio, va nei Preferiti in rete, un ramo in cima ai Preferiti che c'è solo quando ne hai. F4 mette ogni cosa nella sua categoria, anche dalla selezione; X sui Preferiti suona i soli brani dei file, X sui Preferiti in rete i loro indirizzi e radio.
- L'etichetta dei Preferiti dice anche quanti sono in rete, come Preferiti, brani: 12 (48:05.250), totali: 12 (48:05.250), e 3 in rete. I Preferiti in rete non si rinominano e non si eliminano, e hanno filtro, Ordina e Mescola; la barra rovesciata sui Preferiti cerca in tutte e due le categorie.
- Gli indirizzi e le radio messi nei Preferiti con la 3.2 e la 3.3 passano da soli nei Preferiti in rete, nel loro ordine, la prima volta che MeTeOra si apre.
- Segnalibro, ripresa all'avvio, Dove sono, ricerca e statistiche conoscono i Preferiti in rete.
- Dentro: Archivio.preferiti_in_rete e preferiti_per, con nei_preferiti che guarda la categoria giusta; il segnalibro ha la lista preferiti_in_rete. Le prove nuove in tests/test_indirizzi.py.

## [3.3.1] - 2026-11-10

Due correzioni, dal collaudo di Gabriele delle versioni da 3.0.0 a 3.3.0: la 3.1.0 e la 3.3.0 sono passate intere, e della 3.2.0 tutto tranne RaiPlay Sound.

- La voce Lingua, con il solo italiano, suonava il rifiuto, come una voce senza comando. Ora apre la sua lista anche con una lingua sola, come ogni voce delle impostazioni, e la scelta dice che la lingua resta l'italiano, con il suono dell'impostazione.
- RaiPlay Sound: la pagina provata nel collaudo rispondeva 404, e la console lo diceva con il messaggio inglese di yt-dlp. Provate il 10 novembre 2026 le pagine vere di RaiPlay Sound, puntate, programmi, playlist e dirette come raiplaysound.it/radio2: si aprono tutte. Il 404 viene da una pagina che il sito non ha, per esempio un indirizzo copiato a metà o l'esempio del collaudo scritto alla lettera; ora la console dice che la pagina non c'è, e per il 403 che il sito non la lascia aprire.
- Una diretta aperta come indirizzo ha il suo titolo pulito, Rai Radio 2, e non più quello con la data e l'ora che yt-dlp gli aggiunge.

## [3.3.0] - 2026-11-06

Le radio in rete, la terza tappa dei plugin della issue 40: più di sessantamila radio di tutto il mondo, dall'elenco libero di radio-browser.info, in un ramo nuovo della plancia.

- Il ramo Radio, dopo gli Indirizzi: le radio ascoltate di recente, poi Per paese, con il paese di Windows in cima e gli altri dalla A alla Z, Per genere e Per lingua, ognuno con le sue radio dalle più ascoltate; in fondo i risultati dell'ultima ricerca. La riga di ogni radio dice nome, paese, formato e qualità, come Rai Radio 3, Italia, MP3 a 320 kbps. I nomi dei paesi e delle lingue sono quelli di Windows. Decisioni di Gabriele.
- La barra rovesciata nel ramo Radio cerca una radio per nome fra tutte quelle di radio-browser, e così fa Cerca una radio nel menu; i risultati diventano un ramo che si apre da solo. Decisione di Gabriele.
- Il titolo in onda, che molte radio mandano, va nella console a ogni brano nuovo, sulla stessa riga, e alla sintesi e al braille scelti per i sottotitoli; Dove sono lo dice. Decisione di Gabriele. Le radio preferite stanno nei Preferiti, con F4, come i brani.
- Le dirette non hanno durata: libmpv ne dice una che cresce, pochi secondi avanti, e senza correzione la dissolvenza chiedeva il brano seguente dopo pochi secondi. Ora una radio non ha durata, Dove sono dice in diretta e i salti dicono che non si salta. MeTeOra riconosce da solo anche le dirette aperte con Ctrl con V, le Icecast che non si saltano, e le dirette di YouTube, che yt-dlp segna.
- Le playlist M3U, M3U8 e PLS importate tengono gli indirizzi http e https, con il titolo di #EXTINF o di Title, e li suonano senza yt-dlp; gli altri indirizzi, come rtsp, si saltano ancora.
- Le statistiche contano le radio ascoltate, le ricerche delle radio e i titoli in onda, con le radio fra i formati come dalle radio; e, come ha chiesto Gabriele, da qui ogni caratteristica nuova ha i suoi contatori: anche i componenti aggiuntivi installati e tolti e la lingua cambiata.
- Nel manuale il capitolo nuovo La radio.
- Dentro: radio.py, nuovo, con i server di radio-browser, che chiede il nome nell'User-Agent e il clic di chi ascolta; Brano.radio e Brano.diretto; l'Archivio con le radio ascoltate di recente; indirizzi.metti_il_diretto; il motore con le dirette e il titolo in onda dai metadati ICY. tests/test_radio.py, nuovo: nelle prove radio-browser non si interroga mai.

## [3.2.0] - 2026-11-05

Gli indirizzi in rete, la seconda tappa dei plugin della issue 40: MeTeOra apre le pagine dei siti, come una puntata di RaiPlay Sound, un video di YouTube o un album di Bandcamp, e le suona come i file.

- Ctrl con V apre e suona l'indirizzo che c'è negli appunti; se non c'è, chiede di scriverlo, anche senza https davanti. Il campo si apre anche con la voce Apri un indirizzo, nel menu degli Indirizzi e dei loro brani. Decisione di Gabriele: Ctrl con V e la voce di menu, tutti e due; prima Ctrl con V andava a Windows, e nella plancia non faceva niente.
- Il ramo Indirizzi, nella plancia dopo Questa rete, tiene ciò che apri, anche dopo la chiusura: prima le playlist dei siti, come un album o una playlist di YouTube, ognuna con i suoi brani, poi i brani aperti da soli, dal più recente, con il titolo, la durata e i capitoli che dice il sito. Decisione di Gabriele. I brani dei siti vanno nelle playlist e nei Preferiti, con il titolo; la ricerca e il filtro li trovano dal titolo, dall'autore e dal sito. Una playlist di un sito si rilegge dal suo menu, e il suo indirizzo, come quello di un brano, si copia negli appunti.
- Il flusso lo trova yt-dlp, che conosce più di mille siti, e libmpv lo suona con le intestazioni che il sito vuole e, per i video, con l'audio a parte; un indirizzo diretto a un file suona anche senza yt-dlp. Con il video acceso arriva il video fino a 1080 righe, spento solo l'audio. Misure del 5 novembre 2026: circa un secondo per RaiPlay Sound, SoundCloud, Bandcamp e Mixcloud, cinque per YouTube. Il flusso trovato vale venti minuti, o fino alla scadenza scritta nel suo indirizzo, e quello del brano seguente si chiede in anticipo; uno che non si apre più si richiede al sito, una volta.
- yt-dlp e QuickJS, il motore JavaScript che serve per YouTube, sono due componenti aggiuntivi nuovi: MeTeOra li propone al primo indirizzo, e stanno nella voce Componenti aggiuntivi delle impostazioni. yt-dlp si scarica a cartella, che parte in mezzo secondo, dalla sua ultima release su GitHub, controllato con le impronte della release; QuickJS, la 0.18.0 di QuickJS-NG, con la sua impronta.
- yt-dlp si aggiorna da sé al primo indirizzo di ogni giorno, in sottofondo, e la console lo dice solo se c'era una versione nuova; nei Componenti aggiuntivi ha anche Cerca un aggiornamento. Decisione di Gabriele.
- Segnalibro, ripresa all'avvio, Dove sono, la riga In riproduzione e le statistiche conoscono i brani dei siti, con il loro titolo; le statistiche li contano fra i formati come dai siti, e hanno la riga degli indirizzi aperti, delle playlist dei siti, dei flussi chiesti e degli aggiornamenti di yt-dlp.
- Nel manuale il capitolo nuovo Gli indirizzi in rete, con l'avvertimento che delle condizioni dei siti risponde chi ascolta.
- Dentro: indirizzi.py, nuovo; formati.e_indirizzo, e gli indirizzi senza l'estensione di un formato; Brano.titolo e Brano.copia; l'Archivio con indirizzi e in_rete; lo schedario con le schede dei siti, che non legge dal disco; il motore con il flusso, le intestazioni e l'audio a parte scritti con change-list; pulizia.norm che lascia gli indirizzi come sono. tests/test_indirizzi.py, nuovo, con yt-dlp finto: nelle prove yt-dlp non si chiama mai.

## [3.1.0] - 2026-11-05

I componenti aggiuntivi, la prima tappa dei plugin della issue 40: ciò che MeTeOra scarica quando serve, ognuno con la sua licenza, ora si vede e si gestisce da una voce delle impostazioni.

- La voce Componenti aggiuntivi, nelle impostazioni dopo Banco dei suoni MIDI, elenca FluidSynth e tre banchi di suoni General MIDI liberi, ognuno con lo stato, a che cosa serve, la licenza e il peso; Invio su un componente lo installa, lo usa per i MIDI, lo aggiorna o lo toglie. Decisione di Gabriele: la voce sta nelle impostazioni, e ogni tappa dei plugin ha la sua versione.
- Due banchi nuovi accanto a FluidR3 GM: GeneralUser GS 2.0.3, 32 MB, leggero, e MS Basic di MuseScore, 51 MB, compresso, che al primo MIDI si carica in una decina di secondi. Compaiono anche nella lista dei banchi del primo MIDI e in Banco dei suoni MIDI, se non ci sono già. Prova con il permesso di Gabriele: scaricati una volta, le impronte di GitHub tornano, sono General MIDI completi e un MIDI di prova suona con tutti e due.
- GeneralUser GS si scarica da una copia fra i file della release componenti di MeTeOra su GitHub, come chiede il suo autore, che non vuole collegamenti diretti ai suoi file; MS Basic dal GitHub di MuseScore, fissato a una versione. Ogni banco si controlla dopo lo scaricamento, con la dimensione e l'impronta git.
- Togliere il banco in uso lascia i MIDI senza banco, che si sceglie al prossimo MIDI; FluidSynth, dopo un MIDI, si toglie solo dopo aver riaperto MeTeOra. Uno scaricamento alla volta.
- L'avanzamento degli scaricamenti si dice con il simbolo, FluidR3 GM: 50%, come vuole la regola delle percentuali.
- Dentro: componenti.py, nuovo; midi.scarica_banco per ogni banco, con impronta_git, e midi.fluidsynth_caricato; le licenze dei due banchi in licenze, con scarica_licenze.py che sa prendere i file fuori dalla radice di un repository. tests/test_componenti.py, nuovo, e le prove dei MIDI con i banchi nella cartella della prova.

## [3.0.0] - 2026-11-05

MeTeOra si può tradurre in qualsiasi lingua. Ogni testo che scrive nella console, nel cruscotto e nelle sue finestre passa da gettext, con l'italiano come lingua sorgente; traduzioni non ce ne sono ancora, e l'italiano che esce è lo stesso di prima, salvo le correzioni qui sotto. Il manuale e la guida rapida di F12 restano in italiano. La versione sale a 3.0.0 perché tocca ogni testo del programma. Con lei arrivano su GitHub anche le 2.7, che non avevano avuto una release.

- La voce Lingua delle impostazioni elenca le lingue che hanno una traduzione, ognuna con il suo nome e il suo codice, e la scelta vale dal prossimo avvio; finché c'è solo l'italiano, lo dice. Al primo avvio MeTeOra parla la lingua di Windows, se qualcuno l'ha tradotta. Decisione di Gabriele: la voce serve anche al traduttore, per vedere il suo lavoro senza cambiare la lingua di Windows.
- I plurali hanno le forme di ogni lingua, anche dove sono più di due, come in polacco e in russo: per questo polipo di GBUtils, dalla V243, dà anche ngettext, con il permesso di Gabriele. Le frasi fatte a pezzi, dove la grammatica italiana stava negli accordi, sono diventate frasi intere, anche le frasi di Esc nei campi delle impostazioni.
- Le parole che si scrivono nei campi, come sì, no, acceso e spento, valgono in italiano e nella lingua scelta. Il registro degli errori resta in italiano, perché lo legge l'autore. L'invito al caffè segue la lingua di MeTeOra.
- Nel manuale il capitolo nuovo Le lingue e le traduzioni: come si traduce MeTeOra, con il modello locales\messages.pot e un programma come Poedit, e come si propone una traduzione, con una pull request anche dal browser o con una mail al PUB.
- Corretti alcuni testi italiani che uscivano storti: Raccolgo i dettagli dei Preferiti e della playlist, non più di i Preferiti e di la playlist; I Preferiti sono uguali anche al contrario; con uno, oltre 1 minuto, blocchi di 1 cella, 1 millesimo prima del canto, Eliminato 1 marker, resta 1 brano, 1 cassetta da 90 nelle statistiche, e 1 secondo nell'attesa della mail al PUB.
- Dentro: lingua.py, che chiama polipo all'importazione, prima che i moduli costruiscano le tabelle dei testi, e dà _, ngettext e plurale. tests/test_lingua.py legge il codice di ogni modulo e controlla che pybabel possa leggere ogni testo e che i nomi fra graffe siano quelli passati a format, perché un segnaposto sbagliato si vedrebbe solo quando quel testo esce. strumenti/cataloghi.py estrae il modello, comincia, aggiorna, verifica e compila le traduzioni, trova i testi scoperti e prepara la lingua di prova del collaudo. Il pacchetto porta le traduzioni compilate. requirements-dev.txt, nuovo. I dettagli di un'unità non riconoscono più le loro righe dall'italiano: righe_della_cartella ha il parametro radice.

## [2.7.4] - 2026-11-05

Una correzione, dal collaudo della 2.7.3: su GabryBar un brano a 24 bit e 96 kHz, un AIFF che lo speaker non legge da sé, partiva ma gracchiava, distorto e quasi incomprensibile.

- La causa non è la conversione: il WAV in RAM era identico all'AIFF, campione per campione, con l'intestazione giusta. È lo speaker. Nella prova dei formati Gabriele ha ascoltato sei spezzoni dello stesso passaggio senza sapere quali fossero: a 16 bit suonano bene a 48 e a 96 kHz, e suona bene anche il FLAC a 24 bit e 96 kHz; i WAV a 24 bit gracchiano tutti, a 48 kHz peggio che a 96, con l'intestazione semplice e con quella estesa che Windows consiglia oltre i 16 bit.
- Deciso da Gabriele: il WAV in RAM va sempre a 16 bit, con la frequenza della sorgente fino a 96 kHz. Quello che si perde dei 24 bit sta sotto i 96 dB, e non si sente; restano il disco libero, la partenza quasi immediata, la durata e i salti. I FLAC, anche a 24 bit, lo speaker continua a leggerli da sé, interi.
- Dentro: motore.formato_da_convertire dà sempre 16 bit, e se ne vanno CODEC_CON_PERDITA e CAMPIONI_A_16_BIT; wav_in_ram e passaggio_in_pcm sanno ancora fare i 24 bit, che la prova dei formati usa. prototipi/prova_formati_wav.py, nuovo, con le misure in coda a wav_a_finestra_misure.txt.

## [2.7.3] - 2026-11-05

Una correzione, dal collaudo della 2.7.2: nella guida rapida di F12 F9 sembrava senza alcune combinazioni. C'erano tutte e sei, ma Alt, Ctrl e Alt, Ctrl e Maiuscolo con F9 stavano cinque righe più sotto, dopo F10, Invio, il tasto Applicazioni e la barra spaziatrice, e leggendo dall'alto si trovavano solo le prime tre.

- Il confronto fra il codice e la guida: nessun tasto con un comando manca, ma altri tasti avevano le combinazioni sparse. Maiuscolo e Ctrl con F1, e con F5, stavano nella sezione del video, lontani da F1 e F5; Maiuscolo con F7 prima di F7, in un'altra sezione; Alt con F4 lontano da F4; Maiuscolo con le cifre fra i marker, lontano dalle cifre; e Maiuscolo con X e Maiuscolo con V dopo Z e B.
- Ora, fino alla sezione Nella plancia, ogni tasto ha tutte le sue combinazioni di seguito, nel punto del tasto da solo e nell'ordine della regola dei tasti a lettera: da solo, Ctrl, Maiuscolo, Ctrl e Maiuscolo, Alt, Ctrl e Alt. Per questo cambiano di posto alcune righe di F1, F5, F8, F9, H, M e Tab, e nel cruscotto quelle di F8, F9, H e M. Le sezioni dopo la plancia tengono i tasti che valgono solo lì; anche nella selezione multipla e nella finestra dei marcatori Ctrl con le frecce viene prima di Maiuscolo, e nelle impostazioni Maiuscolo+Tab si chiama Maiuscolo con Tab, come altrove. La guida lo dice in cima, e la regola dei tasti a lettera dice che la segue anche F9.
- Il capitolo della plancia racconta F9 e le sue combinazioni in un paragrafo solo, prima delle chiusure e delle aperture.
- La prova della guida non aveva visto il problema perché i tasti funzione li elencava a mano, senza le combinazioni con Ctrl e quelle nuove di F9. Ora i tasti funzione stanno in due tabelle del codice, COMANDI_DEI_TASTI_FUNZIONE e INTERRUTTORI, e la prova prende da lì e dalla tabella dei tasti a carattere ogni combinazione, che deve avere la sua riga; una prova nuova controlla che le combinazioni di ogni tasto stiano di seguito, nell'ordine della regola. Sul manuale della 2.7.2 la prova nuova boccia.

## [2.7.2] - 2026-11-05

Una correzione, dal collaudo della 2.7.0: dopo Maiuscolo con F9 sulla condivisione dell'Iliadbox, MeTeOra chiuso non tornava al prompt, e Gabriele ha dovuto forzarlo; la mattina prima era rimasto senza finestra per una decina di minuti.

- La causa: il Samba dell'Iliadbox, dopo migliaia di cartelle, lascia appesa una lettura, e annullarla non serve; un programma con una lettura appesa dentro Windows non riesce a chiudersi finché quella non scade. Ora le letture delle cartelle di rete, e la prova se una cartella di rete risponde, le fa un piccolo processo lettore, lo stesso MeTeOra lanciato con --lettore-di-rete, senza finestra. Se tace per il tempo d'attesa, MeTeOra lo abbandona e per la lettura dopo ne usa un altro: il lettore appeso resta appeso lui, e sparisce quando Windows si arrende, mentre MeTeOra va avanti e si chiude subito. Vale per le aperture, la ricerca, il contatore, la plancia e la pulizia all'avvio, e per la prova della rete di F11, dell'aggiunta di un percorso e dell'importazione.
- Provato sull'Iliadbox vera, il 5 novembre 2026: l'esploratore ha letto 17.407 cartelle in 77 secondi, poi il Samba si è piantato; tre lettori abbandonati, e il programma è uscito subito, con il codice 0.
- Se il lettore non parte, MeTeOra legge in un filo, come fino alla 2.7.1. La lettura dei file delle playlist in rete, per l'importazione, resta in un filo: sono file piccoli.
- Dentro: lettore_di_rete.py, nuovo, con le sue prove, anche con una lettura appesa per finta; ricerca.leggi_in_rete, pulizia._giro_in_rete e questa_rete.raggiungibile passano dal lettore; meteora.py lo avvia con --lettore-di-rete prima di aprire wx; alla chiusura i lettori liberi si chiudono. Nel pacchetto compilato va provato alla release.

## [2.7.1] - 2026-11-05

Una correzione, dal collaudo della 2.7.0: mentre Questo PC si apriva tutto NVDA tardava di secondi a ogni tasto, e restava meno reattivo anche dopo, mentre lo schedario leggeva i tag delle cartelle nuove.

- La causa: lo stato delle voci della plancia lo dà a NVDA MeTeOra, in Python, per la selezione multipla della issue 21; e Python esegue un filo alla volta, mentre l'esploratore, il contatore e lo schedario lavoravano tutti insieme. Ogni domanda di NVDA aspettava il suo turno, e NVDA ne fa decine a ogni tasto. Ora ogni tasto ha la precedenza: per mezzo secondo i fili in disparte aspettano, e con loro le fette dell'apertura, i rinfreschi e le etichette scritte a pezzi; il lavoro va avanti quando la tastiera si ferma. Il filo a priorità bassa, l'idea di Gabriele, non sarebbe bastato: il collo di bottiglia non è il processore, ma il turno di Python.
- Misurato con il banco delle aperture: durante l'apertura di Questo PC, dopo ogni freccia, il lettore MSAA del banco legge la voce col fuoco come NVDA, da un altro processo, alternando le letture senza e con la precedenza: la mediana resta di 17 o 18 millesimi, ma la lettura peggiore scende da 190-258 millesimi a 18-23, e gli eventi che NVDA riceve restano pochi, 566 in 18 secondi, senza coda.
- Dentro: precedenza.py, nuovo, con Cedi al posto del threading.Event, e le sue prove; nel banco delle aperture la misura con il lettore MSAA, e le misure scritte a schermo.

## [2.7.0] - 2026-11-04

Tappa 17 del piano, decisa da Gabriele il 4 novembre 2026: le aperture in blocco senza limiti, anche su Questo PC e Questa rete, e i loro comandi tutti su F9, con la regola della issue 38. E sullo speaker Cast il WAV in RAM al posto del FLAC su disco, con gli audiolibri M4B che vanno così come sono.

- Le aperture in blocco non hanno più limiti. Fino alla 2.6 F10 si fermava a duemila rami e diecimila voci, e Maiuscolo con F10 lasciava chiusi Questo PC e Questa rete, perché ogni cartella si leggeva nel filo della finestra ed entrava nella plancia prima di sapere se aveva qualcosa da suonare: sul gigante il disco C ha 259.808 cartelle e solo 914 con musica, e la finestra si fermava. Ora i dischi e la rete li legge in disparte un esploratore, in ordine alfabetico come la ricerca, e nella plancia entrano solo le cartelle con qualcosa da suonare, dentro di loro o più sotto, al loro posto e prima dei file. La plancia si riempie a poco a poco, come i Risultati di una ricerca, e intanto si naviga, anche dentro i rami che si stanno aprendo: i tasti non fermano più l'apertura. Le misure sul gigante: 287 mila cartelle sui dischi, 7.800 con musica e 99 mila file; l'albero di Windows con 109 mila voci si riempie in 1,2 secondi e si apre in 4.
- I comandi, tutti su F9. F9 da solo dice se il ramo col fuoco è aperto, con quante voci e quanti rami aperti ha dentro, e a che punto è l'apertura in corso: rami, voci, cartelle lette e quella che si sta leggendo. Maiuscolo con F9 apre il ramo con tutto quello che ha dentro, come faceva F10; Ctrl con F9 lo chiude, come faceva F9; Alt con F9 apre tutta la plancia, come Maiuscolo con F10, e Ctrl e Alt con F9 la chiude, come Maiuscolo con F9; Ctrl e Maiuscolo con F9 fermano l'apertura e lasciano aperto quello che c'è, una scelta di ClaudIA da confermare al collaudo. F10 da solo non ha più un comando, e lo dice; Maiuscolo con F10 torna ad aprire il menu della voce, come nel resto di Windows.
- Alt con F9 apre anche Questo PC e, in rete, come la ricerca, le unità con la lettera e i percorsi scritti a mano. Restano chiusi i CD, che possono essere lenti o vuoti, Computer della rete, che mostra di nuovo le stesse cartelle condivise sotto il nome dei computer, e le condivisioni intere salvate in Windows, anche con Maiuscolo con F9 su Questa rete: nel primo collaudo, il 5 novembre 2026, Alt con F9 ha letto tutto il disco dell'Iliadbox, il suo Samba ha lasciato appesa una lettura, e MeTeOra, chiuso, e' rimasto senza finestra ad aspettarla per una decina di minuti. Con Maiuscolo con F9 proprio sul loro ramo si aprono lo stesso. In rete l'esploratore legge per ultimo, con la lettura protetta della ricerca: una cartella che non risponde si salta, e dopo tre si lascia tutta la cartella da cui parte.
- Chiudere un ramo che l'apertura sta riempiendo, o tutta la plancia, ferma l'apertura; un'apertura nuova prende il posto di quella in corso. Un ramo chiuso con la freccia sinistra o con Backspace mentre si apre resta chiuso: l'apertura va avanti senza riaprirlo. Le cartelle che l'esploratore non ha finito si rileggono quando si riaprono. La fine dice quante voci si vedono, quanti rami sono aperti e quante cartelle si sono lette, con quelle che non si leggono e quelle che in rete non hanno risposto; un ramo senza niente da suonare lo dice.
- Con la plancia aperta tutta la finestra resta pronta. Il banco delle aperture, sui dischi veri del gigante, ha trovato quattro punti che con 140 mila voci aperte la fermavano, e li ha misurati prima e dopo. Le chiusure di un ramo con tutto dentro, Ctrl con F9, Ctrl e Alt con F9 e Maiuscolo con Backspace, chiudono prima il ramo e poi quelli che ha dentro, che intanto non si vedono più: Ctrl e Alt con F9 chiudeva in 22 secondi, ora in meno di uno. A ogni brano che parte le etichette si rifanno solo per il brano di prima e per quello nuovo, non per tutte le voci della plancia: B rispondeva in secondi. Le etichette delle cartelle e dei file che cambiano tante insieme, quando arrivano i conti e le durate, si scrivono a pezzi di tre centesimi di secondo, e la finestra risponde fra un pezzo e l'altro: prima arrivavano a fermarla sette secondi. E il giro delle cartelle si ferma al primo file di ogni cartella, invece di guardarli tutti.
- Sullo speaker Cast i brani che non legge da sé, come i SID, i MIDI, la musica delle console, APE, WavPack e l'audio dei video, non si convertono più in FLAC su disco prima di partire: vanno come WAV in RAM, convertiti mentre lo speaker li suona, come aveva chiesto Gabriele. La memoria è il 5% di quella libera, fra 32 e 512 MB, e la conversione si ferma quando è troppo avanti; un salto fuori da quello che è già convertito la fa ripartire da lì, tranne per i brani resi emulando, che aspettano la conversione in corsa. Misurato su GabryBar: un sottobrano di Outrun Europa suona in 1,9 secondi invece che dopo i circa 7 della conversione intera; l'audio di Braveheart, quasi due gigabyte di PCM, con i salti a metà e alla fine pronti subito; la fine sempre puntuale, senza il caricamento all'ultimo campione che con i FLAC durava 23 secondi. Non c'è più la cartella delle conversioni nella cartella temporanea di Windows, e nemmeno la riga Converto nella console. La qualità è quella della sorgente, nei limiti dello speaker, come ha chiesto Gabriele: 24 bit se la sorgente senza perdita ne ha più di 16, e la sua frequenza fra 44,1, 48, 88,2 e 96 kHz, mentre i brani con perdita vanno a 16 bit; un brano che passerebbe i 4 GB del WAV scende prima di frequenza, poi di bit. Il FLAC della 2.6 teneva già frequenza e bit della sorgente, e la prima stesura del WAV in RAM, a 16 bit e 48 kHz per tutti, ci perdeva: provato su GabryBar, un WAV a 24 bit e 96 kHz suona in 1,9 secondi e finisce puntuale.
- Sullo speaker Cast gli audiolibri M4B vanno così come sono, come gli M4A: sono AAC anche loro, e fino alla 2.6 si convertivano tutti in FLAC prima di partire. Da provare su GabryBar.
- Dentro: esploratore.py, nuovo, con le sue prove; in finestra.py la classe _Apertura e la sezione di F9 riscritta, con le voci tolte dalla plancia che escono anche dall'apertura, perché si naviga mentre si apre; in ricerca.py tipo_di_unita diventa pubblica, con UNITA_CD; wav_in_ram.py, nuovo, con le sue prove, e nel motore sorgente_wav, durata_da_convertire e passaggio_in_pcm al posto di converti_in_flac; il server di trasmissione.py serve le sorgenti a intervalli; in finestra.py _chiudi_con_tutto al posto di CollapseAllChildren, l'indice delle voci dei file per percorso, le etichette a pezzi e _tutte_le_voci con una pila; nel banco la sessione aperture, con --aperture, sui dischi veri in sola lettura, e una sonda che dice dove si ferma la finestra; MASSIMO_DI_RAMI e MASSIMO_DI_VOCI restano solo per J, che apre una playlist tutta d'un fiato per suonarla. Le statistiche e la guida rapida seguono i tasti nuovi.

## [2.6.6] - 2026-11-03

Pubblicata il 3 novembre 2026, con l'installatore e lo zip: la quarta release, che porta agli utenti tutto quello che è venuto dopo la 1.113.4, dalle cuffie Bluetooth della 1.116.0 agli speaker Cast della 1.119.0, la nuova mappa dei tasti della 2.0.0, le voci del PUB, il segnalibro e i sostenitori. Per scelta di Gabriele, senza il passaggio da VirusTotal.

Una correzione, trovata da Gabriele dopo il collaudo della 2.6.5.

- Maiuscolo con H e F8, con un SID o un file delle console chiuso nella plancia, si fermavano sul file invece di arrivare al sottobrano: Maiuscolo con H faceva suonare il sottobrano del segnalibro, ma la selezione restava sul suo SID, e F8 arrivava al sottobrano che suona solo se i sottobrani erano già aperti. Ora tutti e due aprono i sottobrani e portano la selezione e il fuoco sul sottobrano, e con il ramo del SID aperto, finito il sottobrano, si va avanti con il seguente. L'inseguimento, Maiuscolo con F8, e la selezione all'avvio restano invece sul SID quando i suoi sottobrani sono chiusi: aprirli da soli cambierebbe l'ordine in cui si va avanti, che segue i rami aperti. Il manuale lo dice nella guida rapida e nella sezione su F8.
- Dentro: _apri_fino_al_sottobrano in finestra.py, usata da Maiuscolo con H e da F8; una prova nuova con un SID vero.

## [2.6.5] - 2026-11-03

Una correzione, dal collaudo della 2.6.4: sullo speaker Cast, fra un sottobrano finito da solo e il seguente, fino a mezzo minuto di silenzio, mentre con B il passaggio dura un secondo o due.

- La causa l'ha trovata una misura dal vivo su GabryBar, una Ambeo Soundbar Plus, con il permesso di Gabriele. Con i brani che MeTeOra le manda convertiti in FLAC, cioè SID, MIDI, musica delle console, APE, WavPack e l'audio dei video, lo speaker suona fino all'ultimo campione, passa in caricamento con la posizione uguale alla durata, resta così 23 secondi e poi chiude il brano con un errore. Un MP3 e un WAV, nella stessa prova, finiscono da soli entro mezzo secondo. Il FLAC è in ordine: 1011 blocchi completi, esattamente i campioni che dichiara. Ora, se lo speaker resta in caricamento all'ultimo campione per più di un secondo, MeTeOra dà il brano per finito e passa al seguente; l'errore che lo speaker manda dopo non conta più. La spiegazione della 2.6.4, il silenzio come tempo della conversione, era incompleta: la conversione aggiunge qualche secondo solo ai brani non ancora ascoltati, il grosso era questa attesa.
- Dentro: in lontano.py ATTESA_DELLA_FINE e MARGINE_DELLA_FINE, con una prova nuova.

## [2.6.4] - 2026-11-03

Una correzione, trovata da Gabriele ascoltando con GabryBar i 27 sottobrani di Outrun Europa.

- Sullo speaker Cast, finito da solo un sottobrano di un SID o della musica delle console, invece del seguente ripartiva il primo, dopo un lungo silenzio. Il lettore dello speaker, a fine brano, cancellava il numero del sottobrano, mentre il motore sul PC lo tiene: la finestra cercava nella plancia il sottobrano che non c'era più, ripiegava sul SID e la voce dopo il SID aperto è il suo primo sottobrano. Il silenzio era la conversione in FLAC di quel primo sottobrano, quasi tre minuti di musica resi in 15 secondi. Ora il sottobrano resta, come sul PC, anche dopo un errore; lo stesso valeva per la ripetizione del brano e per il seguente dopo un errore. Difetto nato con la 1.119.0.
- Dentro: due prove nuove, del lettore lontano e della plancia con lo speaker, e lo speaker finto delle prove che tiene il sottobrano come quello vero.

## [2.6.3] - 2026-11-03

Una correzione dal collaudo della 2.6.0, sulla domanda di Gabriele: con lo speaker, come si va oltre il volume 100?

- Sullo speaker M cambia il volume dell'apparecchio, e il 100 è il suo massimo; oltre il 100 amplifica solo MeTeOra, sulle schede del PC. Maiuscolo con M, al massimo, ora lo dice: Volume di GabryBar già al massimo, 100. Oltre il 100 si amplifica solo sulle schede del PC. Gabriele ha scelto di non amplificare sullo speaker.

## [2.6.2] - 2026-11-03

Una correzione dal collaudo della 2.6.0: con uno speaker Cast i rifiuti si perdevano nella console.

- Sullo speaker dissolvenza, equalizzatore, velocità e tono restano fuori, come ha deciso Gabriele il 29 ottobre e ha confermato adesso, ma i tasti lo dicono a voce: il rifiuto di L, K, U, O, P, A e F con i modificatori va anche alla sintesi e al braille dei sottotitoli, oltre al suono e alla console, e i tasti da soli, dopo il valore, aggiungono Su, con il nome dello speaker, non vale: vale sulle schede del PC. Gabriele, con GabryBar, aveva sentito solo il suono del rifiuto. Il manuale lo dice nella voce Scheda audio.
- Dentro: SOLO_SUL_PC in finestra.py, le famiglie che sullo speaker non valgono; il file dei registri per il PUB, che nasce accanto ai dati provando dai sorgenti, fuori da git.

## [2.6.1] - 2026-11-03

Una correzione nel manuale.

- I tasti senza comando, nella guida rapida, avevano per esempio H e Maiuscolo con H, che dalla 2.2.0 sono il segnalibro: ora gli esempi sono Maiuscolo con Z e la o accentata.

## [2.6.0] - 2026-11-03

Due novità, due tasti rapidi chiesti da Gabriele prima del collaudo della 2.4.0.

- Il più, da solo, apre le impostazioni da tutta la finestra, come la voce Impostazioni della plancia. Ctrl con la virgola, la prima proposta di Gabriele, è il capitolo precedente; il più del tastierino numerico resta a NVDA, e con i tasti rapidi spenti, nella plancia, il più va alla ricerca per iniziale come gli altri segni.
- Ctrl e Maiuscolo con X aprono la lista della voce Scheda audio senza passare dalle impostazioni: le schede del PC, comprese le cuffie Bluetooth connesse, e gli speaker Cast, con il filtro. Valgono anche con i tasti rapidi spenti, come tutte le combinazioni con Ctrl.
- Il manuale: la guida rapida, la finestra delle impostazioni, la voce Scheda audio e i suoi due esempi; il cruscotto li ricorda fra i tasti comuni, e la classifica dei tasti delle statistiche dà loro un nome.

## [2.4.0] - 2026-11-03

Due novità, chieste da Gabriele mentre collaudava la 2.2.0.

- I registri degli errori nella richiesta d'aiuto: Chiedi aiuto al PUB, quando accanto al programma ci sono il registro degli errori o i resoconti dei crash, ha la casella Includi anche i registri degli errori, spenta di partenza. Spuntata, MeTeOra scrive nella sua cartella MeTeOra - Registri per il PUB.txt: la parte finale del registro degli errori, con la sua copia a rotazione, e i resoconti dei crash precedenti, con il nome dell'utente di Windows e quello del computer cambiati in <utente> e <computer>; il nome dell'utente solo nei percorsi, perché può essere una parola comune come Utente, mentre i percorsi dei brani restano. La mail lo dice e chiede di allegarlo: mailto gli allegati non li porta, e dopo Apri il percorso del file è negli appunti, da incollare nella finestra Allega del programma di posta; Passo per passo ha un passo in più che lo copia. La casella si sceglie nella prima schermata e poi sparisce. Le statistiche contano le mail pronte con i registri allegati.
- I sostenitori nei crediti: F3, subito dopo gli autori, ringrazia chi sostiene MeTeOra con una donazione, per primo Massimo Diana; anche il manuale, nel capitolo Licenze e crediti.
- Dentro: la casella viene da GBwx 1.2.0, GBUtils V239, che la offre a tutti i programmi con le finestre; in pub.py la ripulitura e il file dei registri; SOSTENITORI in finestra.py, dove Gabriele aggiunge i nomi via via.

## [2.2.0] - 2026-11-03

Una novità, la issue 37, chiesta da Gabriele: il segnalibro, sulla H, l'ultima lettera libera, con la regola della 2.0.0 come l'ha voluta lui.

- Il segnalibro, uno per tutto MeTeOra, che resta anche chiudendo e cambia solo quando lo sposti o lo togli: diverso dal punto lasciato dei file lunghi, che è sempre l'ultimo ascoltato. Serve per esempio a interrompere un audiolibro di tanti file, ascoltare altro, chiudere, e il giorno dopo tornare al libro. Ctrl e Maiuscolo con H lo mettono sul brano che suona, al punto in cui è, con la lista da cui suona: una playlist, i Preferiti o una cartella, anche con le sottocartelle; rimesso, riscrive quello di prima. H da solo dice dov'è, alla sintesi e al braille dei sottotitoli e nella console. Maiuscolo con H ci torna: apre la plancia fino al brano, ci porta il fuoco e lo suona dal punto segnato, nella stessa lista, così poi si va avanti con il seguente; se la playlist non c'è più si suona dalla cartella del file, e se il file non c'è più lo dice. Ctrl con H lo toglie. Rinomina file e la rinomina di una playlist se lo portano dietro.
- Tre suoni nuovi, per metterlo, toglierlo e tornarci; H da solo parla, come gli altri tasti da soli. Le statistiche contano i segnalibri messi, ripresi e tolti, e i quattro tasti.
- Il manuale: la guida rapida, la sezione Il segnalibro nella riproduzione e l'esempio dell'audiolibro.
- Dentro: la nuova impostazione segnalibro, controllata alla lettura; _playlist_ricorsiva, la cartella con le sottocartelle, ora comune a X e al segnalibro.

## [2.1.0] - 2026-11-03

Una novità, la issue 30, chiesta da Gabriele il 21 ottobre per tutti i programmi del parco che hanno una finestra.

- Le voci del PUB, il gruppo di supporto, nelle impostazioni accanto a Dona per questo progetto. Entra al PUB (gruppo di supporto) prepara la mail che iscrive alla lista; Chiedi aiuto al PUB prepara una mail alla lista, con l'oggetto Chiedo per MeTeOra e la versione, una riga da sostituire con la domanda e sotto le informazioni utili a chi risponde: la versione, compilato o dai sorgenti, la scheda audio con l'interfaccia, Windows, processore, memoria, lingua, screen reader e schermo, senza nomi né percorsi. La finestra si apre sempre: Apri nel programma di posta prepara la bozza, che spedisce l'utente; Passo per passo, o la finestra da sé quando la posta manca, copia negli appunti un campo alla volta, da incollare nella webmail. Ciascuna voce ha il suo suono, gli stessi di MESS, e le statistiche contano le aperture e le mail pronte. Il manuale le spiega nelle impostazioni, e Quando qualcosa va storto rimanda a Chiedi aiuto al PUB.
- Dentro: pub.py con le parole delle due mail; indirizzi, informazioni sul computer e mail vengono da GBUtils, la finestra da finestra_mail di GBwx, senza riscriverli.

## [2.0.6] - 2026-11-03

- Il fuoco su Playlist a fine pulizia, issue 29: all'avvio, con il fuoco sulla voce dei Preferiti, quando la pulizia toglieva un brano sparito NVDA diceva Playlist, non selezionato, e poi tornava sui Preferiti. Il rinfresco dei Preferiti spostava per un attimo la selezione su Playlist, per non lasciarla su voci che stavano per sparire; ma la voce dei Preferiti resta, e spariscono solo i suoi brani. Ora con il fuoco sui Preferiti la selezione non si muove, e a NVDA non arriva nessun fuoco; con il fuoco su un brano dei Preferiti il passaggio è sulla loro voce, non più su Playlist. Lo vede una prova agganciata agli stessi eventi che riceve NVDA.

## [2.0.5] - 2026-11-03

- Le prove della sfumatura che cadevano di rado sotto carico, issue 28: la pausa e la ripresa sfumando controllavano il calo appena la voce toccava 80, ma il calo si chiude anche un passo dopo; il brano corto guardava la voce subito dopo la fine della sfumatura, che si toglie un attimo prima; la prova del volume oltre 100 aspettava un tempo fisso. Ora aspettano lo stato atteso, con un limite di tempo, e la catena si guarda dopo gli eventi di mpv. La caduta si è vista una volta su ottanta corse con dieci processi insieme; dopo la correzione, nessuna su centosessanta, e nessuna in venti corse del file intero. Solo le prove: MeTeOra non cambia.

## [2.0.4] - 2026-11-03

- L'installatore sopra un MeTeOra aggiornato da solo, issue 35, trovata rivedendo quello di MESS, che nasce da qui: l'aggiornamento automatico lascia in _internal il manifesto della sua versione, e l'installatore, che non toglieva niente, lo lasciava lì; al primo avvio pulisci_residui cancellava allora proprio i file nuovi che quel manifesto non elenca, e MeTeOra poteva non partire. Ora l'installatore toglie prima _internal e _internal_vecchio, come già faceva la disinstallazione; i dati dell'utente stanno accanto all'eseguibile e restano. Provato compilando l'installatore.

## [2.0.3] - 2026-11-03

- L'istanza unica, issue 36, trovata lavorando a quella di MESS, che nasce da qui: all'uscita l'ascolto chiudeva il suo Listener prima di sbloccare il filo che lo usava, e di rado un'istanza della pipe restava aperta fino alla fine del processo, così che nello stesso processo nessuno poteva più ascoltare con quel nome. Ora prima si sblocca il filo, anche più volte, finché non è finito, e solo dopo si chiude il Listener: mille cicli di apertura e chiusura senza una pipe occupata. Nell'uso conta poco, perché l'ascolto si ferma all'uscita; conta per le prove e per i banchi.

## [2.0.2] - 2026-11-03

Due correzioni dal collaudo della 2.0.0 di Gabriele.

- Gli interruttori dei tasti funzione seguono la regola della issue 38, come voleva Gabriele: Ctrl spegne, Maiuscolo accende, e il tasto da solo resta al suo comando. Prima Maiuscolo con F1, F5, F8 e F12 accendevano e spegnevano a giro. Ora Ctrl con F1 spegne il video e Maiuscolo con F1 lo accende, o riapre la finestra che Esc ha nascosto per il brano in corso; Ctrl con F5 rimette il video in finestra, come Esc, e Maiuscolo con F5 lo porta a schermo intero; Ctrl con F8 sgancia l'inseguimento e Maiuscolo con F8 lo aggancia; Ctrl con F12 spegne i tasti rapidi e Maiuscolo con F12 li riaccende. F1, F5, F8 e F12 da soli restano il manuale, la plancia, il brano che suona e la guida rapida. Su un interruttore già com'era la console dice Già così, come per la dissolvenza e la casuale. La regola lo dice anche nella guida rapida, e le statistiche contano i tasti nuovi e l'inseguimento sganciato.
- I rimandi rimasti alla mappa di prima: nelle impostazioni le voci Salto indietro di Ctrl+Q e Salto avanti di Maiuscolo+Q, che si chiamavano ancora di Q e di E, e Sottotitoli letti (D), che diceva ancora Maiuscolo+F2; nel manuale la velocità di A e il tono di F, che citavano ancora A, S e D e F, G e H, il volume con Ctrl e Maiuscolo con M al posto di meno e più, e Maiuscolo con N che accende la casuale senza più spegnerla.

## [2.0.0] - 2026-11-03

La nuova mappa della tastiera, issue 38, voluta da Gabriele per dare più logica alle combinazioni e liberare tasti per le funzioni future. Cambiano quasi tutti i tasti a lettera: Z, X, C, V e B, il cuore del lettore, restano come prima, con i loro modificatori.

- Una regola sola per i tasti a lettera: il tasto da solo dice il valore del suo controllo, con i limiti entro cui si muove, per esempio Velocità 1.05, da 0.5 a 2, o Traccia audio 3 di 4, inglese; lo scrive nella console e lo manda alla sintesi e al braille dei sottotitoli, come Dove sono, senza spostare il fuoco. Ctrl va indietro, abbassa o spegne; Maiuscolo va avanti, alza o accende; Ctrl e Maiuscolo tornano al valore predefinito; Alt va al massimo, o all'ultimo; Ctrl e Alt al minimo, o al primo. Le coppie e le triplette di tasti diventano un tasto solo, e i giri spariscono: arrivati in fondo ci si ferma, e lo si sente.
- Q il punto del brano, con Ctrl e Maiuscolo i salti, Alt gli ultimi secondi e Ctrl e Alt l'inizio; E i passi dei salti. M il volume, con Ctrl e Alt lo zero, che fa da muto, e Ctrl e Maiuscolo il volume di prima del massimo o dello zero, ricordato anche alla riapertura; il punto il passo del volume. La virgola i capitoli. A la velocità, F il tono. U la banda dell'equalizzatore, O il suo guadagno, P tutte le bande. L la dissolvenza, K la sua durata, a mezzo secondo alla volta. N la riproduzione casuale, e Alt con N un brano a caso. S il timer, con Ctrl lo toglie e con Alt alla fine del brano. J le playlist. Y i marker, con Alt l'ultimo come Gabriele proponeva nella issue; R quanti sono, e con Ctrl e Maiuscolo li toglie prima e dopo il punto. D i sottotitoli letti, G la traccia audio, I il rapporto dell'immagine, che lasciano Maiuscolo con F2, F3 e F6.
- Restano come prima T e Maiuscolo con T, W, l'apostrofo e Maiuscolo con l'apostrofo, le cifre e Maiuscolo con le cifre, la barra rovesciata e la barra verticale, i tasti funzione. Restano liberi H, meno, più e la E accentata.
- Ctrl e Alt sono anche AltGr: con E, che scrive l'euro, e con N, che avvia NVDA, non sono comandi. Le combinazioni con Ctrl e Alt fuori dalla regola restano a Windows, come Ctrl con C per copiare, e valgono anche con i tasti rapidi spenti, perché non scrivono.
- I rapporti dei tasti da soli non hanno un suono: parlano; la riga nella console riscrive quella della stessa famiglia. Ai limiti, dove una famiglia non aveva un suono suo, suona quello del brano che non c'è.
- La barra delle applicazioni scrive i tasti nuovi; il suo Muto porta il volume a zero e lo riporta.
- Il manuale: la guida rapida ha la regola in cima e i tasti nuovi, e i capitoli e gli esempi li usano; anche il cruscotto, le istruzioni delle impostazioni e le statistiche. Le statistiche contano i tasti con i nomi nuovi, Ctrl e Maiuscolo con A per esempio; i conti di prima restano sotto i nomi di prima.
- Dentro: la tabella TASTI con i modificatori, carattere_del_tasto che legge le lettere dal codice del tasto anche con Ctrl, la regola dei segni del Maiuscolo per il punto interrogativo, i due punti e il punto e virgola; i comandi divisi in comandi più piccoli, uno per modificatore, e _riporta per i tasti da soli; la nuova impostazione volume_di_prima.

## [1.119.0] - 2026-11-03

Tre novità, la tappa 15 b del piano: gli speaker Cast, decisi da Gabriele dopo il collaudo del prototipo.

- Gli speaker Cast fra le destinazioni: gli speaker Google, le soundbar e i televisori con Chromecast integrato, e i gruppi di altoparlanti di Google Home. È la strada A con conversione, scelta da Gabriele il 29 ottobre: lo speaker scarica il brano dal PC e lo suona da sé, MeTeOra fa da telecomando; i formati che non legge, come APE e WavPack, e i SID, i MIDI e la musica delle console, MeTeOra li converte prima in FLAC con libmpv, e dei video va solo l'audio. La musica passa allo speaker da dove era, e gli effetti restano sulla scheda del PC. Sullo speaker meno e più cambiano il suo volume, da 0 a 100, e M lo rende muto; dissolvenza, equalizzatore, velocità e tono non valgono, e i loro tasti lo dicono. Se lo speaker non risponde più la musica torna sul PC da dove era, e quando ricompare MeTeOra ci torna da solo; all'avvio si suona sul PC finché lo speaker scelto non compare. Se sullo speaker parte altro, per esempio dal telefono, MeTeOra si ferma e lo dice, senza spegnerlo. Con pychromecast, nei requisiti; la ricerca usa mDNS, e la prima volta Windows chiede il permesso del firewall.
- Una lista sola delle destinazioni, con il filtro: in Scheda audio, dopo l'automatica e le schede del PC, gli speaker e i gruppi che la ricerca vede, ogni riga con il suo tipo; Maiuscolo con Tab porta al filtro, come nelle impostazioni.
- Le statistiche delle uscite, issue 31: quante volte la scelta, scheda o speaker, è sparita e tornata, quante volte la scheda di Windows è cambiata da sola, i brani ripresi dopo un'uscita persa, gli speaker Cast scelti, e il primato dell'assenza più lunga della scelta; il tempo d'ascolto sugli speaker conta fra le schede, come Speaker con il nome.
- Il manuale lo spiega nella voce Scheda audio, con l'esempio Ascoltare sugli speaker Cast.
- Dentro: lontano.py, il lettore lontano che il motore usa al posto dei suoi lettori; trasmissione.py, la parte comune, ora usata dal programma, con la connessione che non risponde, quella che cade e la chiusura che non spegne ciò che suona da fuori; nel motore converti_in_flac; raccogli_licenze.py con i cinque pacchetti nuovi, e un file di licenza fuori dalla cartella del suo pacchetto, come quello di casttube, che non finisce più sopra la licenza di MeTeOra. Provato in silenzio sugli speaker di casa: la ricerca ne trova nove, il collegamento prende un decimo di secondo.

## [1.116.3] - 2026-11-03

- I comandi da fermi, issue 39: in pausa rispondevano già tutti, ma dopo lo stop molti dicevano Non sta suonando niente, anche se MeTeOra sa qual è il brano e che X lo farebbe ripartire dall'inizio. Ora Q, E, W, R, Y, la virgola e il punto dei capitoli, l'apostrofo, Maiuscolo con l'apostrofo e Maiuscolo con F3 rimettono il brano corrente in pausa all'inizio, dove sta la testina dopo lo stop, e poi rispondono come in pausa: per esempio, da fermi, E dice Avanti a 0:10 di 4:56, e X o C ripartono da lì. F8 porta la selezione sul brano fermo senza ricaricarlo. T resta per il brano caricato, perché un marker all'inizio non servirebbe. Il brano ricaricato conta come avviato, nelle statistiche, solo quando X o C lo fanno ripartire. Un MIDI con il banco dei suoni non ancora pronto non si ricarica, e un video ricaricato apre la sua finestra con X, come alla ripresa dell'avvio.
- Il manuale lo dice nei tasti di V, in Dove sono e nella durata residua.

## [1.116.2] - 2026-10-27

- Meno e più suonano il volume a orecchio, come O e P dicono il guadagno di una banda, chiesto da Gabriele: un riferimento a 3000 Hz, che vale il volume 100, una pausa, e una seconda nota che dice il volume nuovo, in proporzione, da 120 Hz al volume 0 fino agli 8760 Hz del volume 300. Sinusoide, per distinguerla dal guadagno, a onda triangolare. Il suono si fa al volo con Acusticator, e le statistiche contano volume su e volume giù come prima; il limite, già al massimo o al minimo, ha ancora il suo suono. I due preset di prima, salita_ideale e discesa_ideale, restano nella collezione di GBUtils V237 per le altre applicazioni, senza la firma di MeTeOra.
- Il manuale lo dice nel capitolo del volume.

## [1.116.1] - 2026-10-22

- Correzione, statistiche: con la scheda audio scelta che non c'è, o che non si apre, il tempo d'ascolto andava lo stesso a lei, mentre si suonava sulla scheda automatica. Ora va alla scheda che suona davvero, Automatica con il suo nome, come quando l'automatica è scelta. Il difetto c'era dalla 1.103.0 per la scheda che mancava all'avvio; con le cuffie Bluetooth, che dalla 1.116.0 se ne vanno e tornano durante l'ascolto, sarebbe capitato spesso. Trovato da ClaudIA rileggendo le statistiche delle schede su domanda di Gabriele.

## [1.116.0] - 2026-10-22

Tre novità per le cuffie e gli altoparlanti Bluetooth, chieste da Gabriele: le schede che arrivano e se ne vanno mentre MeTeOra è aperto.

- Le schede arrivate dopo l'avvio: PortAudio, su cui suonano gli effetti e da cui viene la lista di Scheda audio, conta le uscite una volta sola, quando MeTeOra parte, e delle cuffie connesse dopo non comparivano. Ora mpv avvisa quando le sue uscite cambiano, e due secondi dopo l'ultimo avviso, perché Windows aggiunge l'uscita e poi ne fa la predefinita, MeTeOra rilegge PortAudio con rileggi_dispositivi_audio di GBUtils V216 e applica di nuovo la scelta. La lista di Scheda audio, quando si apre, rilegge PortAudio se le sue uscite e quelle di mpv non sono le stesse. La scheda scelta che se ne va, per esempio delle cuffie spente, lascia il posto all'automatica e la console lo dice; la scelta resta, e quando la scheda torna musica ed effetti ci rientrano da soli, e la console lo dice. Con la scelta Automatica anche gli effetti seguono la scheda di Windows, come la musica faceva già, e la console dice quando cambia. Tre suoni nuovi nella collezione di GBUtils V217: meteora_scheda_sparita e meteora_scheda_tornata, gemelli opposti, e meteora_scheda_di_windows. La stessa uscita di mpv non si riscrive più, perché mpv la riaprirebbe con un buco nella musica.
- Il brano che riparte quando la sua uscita si perde: provato con un'uscita che non esiste, mpv chiude il brano con l'errore dell'uscita e non lo riprende neanche con un'uscita buona, ed è quello che succede spegnendo le cuffie scelte per nome. Ora il motore lo distingue dagli errori del file, la musica passa subito alla scheda di Windows e il brano riparte dal punto in cui era, al più un secondo prima, anche in pausa; non conta come brano in errore. Una scheda che c'è ma che la musica non apre resta da parte fino al prossimo cambio delle schede, così non si riprova senza fine.
- Il vivavoce: le cuffie Bluetooth con il microfono compaiono due volte, come cuffie in stereo e come vivavoce, che suona come un telefono; nella lista di Scheda audio la riga del vivavoce ora lo dice.
- Il manuale spiega le cuffie Bluetooth nella voce Scheda audio, con l'esempio Ascoltare con le cuffie Bluetooth e due messaggi nuovi fra gli altri messaggi d'errore.

## [1.113.6] - 2026-10-21

- La voce dei sottotitoli e la barra braille a blocchi passano in GBsintesi, un modulo nuovo di GBUtils V213, perché le usa anche MESS per leggere la cronaca della partita dal vivo: decisione di Gabriele. Per chi usa MeTeOra non cambia niente: stesse uscite, stessa scelta automatica, stessi blocchi e stesso tempo minimo di lettura. In MeTeOra restano i nomi da leggere, in sintesi.py, e braille.py non c'è più.

## [1.113.5] - 2026-10-21

- Le statistiche si scrivono sul disco solo quando serve, chiesto da Gabriele per non stancare il disco: all'avvio, alla fine della pulizia all'avvio, quando si rinomina un file, all'azzeramento e all'uscita, come prima; in mezzo solo se è cambiato qualcosa di vero, cioè un ascolto, un brano, un tasto, un evento, un conto o un record, e al più ogni mezz'ora. Prima il file intero, che con tanti brani pesa qualche MB, si riscriveva ogni minuto, anche con MeTeOra fermo, perché il tempo della sessione cambia sempre. Il tempo che passa con MeTeOra fermo o dentro la stessa pausa resta in memoria e non conta come cambiamento; la pagina delle statistiche lo mostra comunque, perché legge dalla memoria. Un crollo, o una chiusura dal Task Manager, perde al più l'ultima mezz'ora, e l'ora della chiusura non regolare è quella dell'ultimo salvataggio. Il file del crash si svuota ancora ogni minuto.
- Il manuale lo dice nel capitolo Le statistiche e fra i file dei dati.

## [1.113.4] - 2026-10-21

Pubblicata il 21 ottobre 2026, con l'installatore e lo zip: la terza release, che porta agli utenti tutto quello che è venuto dopo la 1.99.0, dal suono più fedele della 1.102.2 alla tappa 14 del piano. Per scelta di Gabriele, stavolta senza il passaggio da VirusTotal.

- Correzione delle prove (issue 27): quella del filtro del tempo cadeva sempre lanciata da sola e passava nel file intero. Dopo l'apertura del brano e dopo ogni catena riscritta mpv manda l'evento AUDIO_RECONFIG, e se intanto il tono è cambiato al volo il motore riscrive la catena, come deve; al primo brano del processo la prima ricerca del karaoke tiene occupato il filo degli eventi per circa 30 ms, e quegli eventi arrivavano dopo il cambio di tono. Ora la prova aspetta che mpv abbia aperto l'uscita e che il motore abbia visto gli eventi già mandati, invece di contare sui tempi; il motore resta com'era. La stessa attesa sostituisce le pause fisse nella prova del tono cambiato al volo, che con il processo occupato cadeva per lo stesso motivo.
- La cartella licenze dice la 1.113.4 e GBUtils V212, con il suo commit.

## [1.113.3] - 2026-10-20

- Correzione, nelle impostazioni la voce Barra dei comandi per il mouse, con una risposta che non è né sì né no, diceva nell'errore il nome dell'Inseguimento della plancia, per esempio Inseguimento della plancia: forse non è né sì né no; ora dice il suo, come Riproduzione casuale, Video e Sottotitoli letti (issue 26). Il difetto c'era dalla 1.87.0. Anche l'Inseguimento della plancia ora passa il suo nome, invece di avere quello giusto per caso. Una prova nuova scrive nella Barra dei comandi una risposta sbagliata e una vuota.

## [1.113.2] - 2026-10-20

- Correzione, issue 25: lo schedario legge i tag APEv2 dei TTA, come F11 dalla 1.69.0, e il titolo, l'autore, l'album, il genere e l'anno dei TTA arrivano nel filtro, nella ricerca e nelle statistiche, e insieme alla traccia e al disco anche in Ordina. Prima lo schedario apriva i TTA solo con mutagen, che ne vede l'ID3, di solito vuoto, e quei tag restavano vuoti. I tag che l'APEv2 non ha si prendono ancora dall'ID3, come in un TTA codificato da FFmpeg, che nell'APEv2 mette solo il nome del codificatore, e poi taggato in ID3. Le schede dei TTA si rileggono da sole, e solo quelle.

## [1.113.1] - 2026-10-20

- Correzione, nella plancia l'etichetta di un file delle console con più sottobrani, di cui qualcuno senza una durata nota, non cade più in errore (issue 24): ora, come per le cartelle, il totale somma le durate note e dice a parte quanti sottobrani ne restano senza, per esempio gioco.nsf, 5 sottobrani, 12:30 in tutto, 1 senza durata. Succede quando libgme non legge un brano, come con un .m3u che nomina brani che il file non ha; se non ne legge nessuno, l'etichetta dice solo il numero dei sottobrani, lo schedario fa lo stesso la scheda del file invece di fermarsi, e Ordina per durata lo mette in fondo con i brani senza durata, non in cima come se durasse zero. Il manuale lo dice nel capitolo Unità, cartelle e file; le prove nuove usano file finti.

## [1.113.0] - 2026-10-20

L'importazione delle playlist di altri programmi, il punto g della tappa 14 del piano, con le decisioni di Gabriele del 20 ottobre 2026. Per i due suoni nuovi serve GBUtils V212.

- Novità, Importa playlist: l'ultima voce del ramo Playlist, dopo Nuova playlist, e una voce del menu del ramo apre la finestra dei file di Windows, a selezione multipla, con i filtri Playlist e Tutti i file. Le playlist M3U, M3U8 e PLS scelte diventano playlist di MeTeOra, salvate nel suo file delle playlist, una alla volta, e la selezione va sulla prima, come con Nuova playlist. Il nome è quello del file: Rock anni 80.m3u diventa Rock anni 80, o Rock anni 80 2 se il nome c'è già. Nessun tasto rapido, come per gli altri comandi della plancia.
- Le playlist che arrivano da fuori si importano e suonano subito, come un file aperto da Windows: con un doppio clic, Apri con, il trascinamento sulla finestra, la riga di comando, una copia di MeTeOra già aperta, e Apri file, che ha un filtro Playlist e le comprende anche fra i file multimediali. Più playlist insieme si importano tutte, una alla volta, e suona la prima; insieme ad altri file suonano quelli, come prima, e le playlist si importano soltanto. La selezione della plancia non si sposta. Le playlist dentro una cartella trascinata non si guardano, e nelle cartelle di Questo PC e Questa rete i file M3U e PLS restano nascosti.
- Come si leggono: un M3U8 sempre in UTF-8, un M3U o un PLS in UTF-8 se lo è, altrimenti nella codifica di Windows, e con la BOM UTF-16 in UTF-16. Le righe degli M3U che cominciano con il cancelletto, come #EXTINF, e i titoli e le durate dei PLS si ignorano, perché li dà lo schedario; le voci dei PLS vanno nell'ordine del loro numero. I percorsi relativi valgono dalla cartella della playlist, quelli con la barra iniziale dalla sua unità, i file:/// diventano percorsi, anche scritti file://C:/ con due barre sole e con un cancelletto nel nome, e tutto si salva intero, con l'unità o la condivisione, la forma che la pulizia all'avvio controlla. I doppioni restano, nell'ordine del file.
- Si saltano, e la console lo dice, gli indirizzi in rete, come le radio in http, le cartelle, le playlist dentro la playlist, i file di un formato che MeTeOra non suona, i percorsi con caratteri che Windows non accetta e i file che non ci sono. Cartelle e formati si riconoscono dal nome, e sui dischi del computer guardando il disco: una cartella come Live.1986 resta una cartella. I file si controllano in un filo a parte, con le regole della pulizia all'avvio: si salta un file che manca su un'unità o una condivisione che risponde, e si tengono le voci di un disco staccato o di una lettera che non c'è. La console dice per esempio Importata la playlist Rock: 40 brani, da E:\Musica\Rock.m3u. Saltate 3 voci: 2 file che non ci sono, 1 indirizzo in rete; con le voci tenute, Tenute senza controllo 30 voci di F:, che non risponde. Poi una riga per ogni voce saltata, con il motivo, fino a venti, e quante altre. Se il controllo tarda, la console dice che sta controllando, ma solo finché il lavoro è davvero in corso, non mentre l'esito aspetta la fine di un dialogo. Il file della playlist su una condivisione si legge in un filo sorvegliato, come nella pulizia: muto per 15 secondi, la lettura si annulla e la console dice che la condivisione non risponde, così la coda va avanti. Una playlist che arriva mentre se ne importa un'altra aspetta il suo turno, e se l'attesa si allunga la console lo dice: Pop.m3u aspetta che finisca l'importazione di Rock.m3u. Una playlist senza niente da importare non nasce, e il file m3u accanto a un gioco delle console, che libgme usa già da solo come lista dei brani, non si importa.
- MeTeOra ricorda da quale file nasce ogni playlist importata, anche se poi la rinomini, e F11 sulla playlist lo dice: Importata da E:\Musica\Rock.m3u. Se lo stesso file arriva di nuovo ed è com'era, cioè con la stessa dimensione e la stessa data, a meno di due secondi, si usa la sua playlist; se è cambiato, la domanda Rock.m3u è cambiato dopo l'importazione. Rileggerlo, perdendo le modifiche fatte in MeTeOra? Con No o con Esc resta quella che c'è; con Sì la playlist tiene nome, posto, filtro e tasto cifra, e cambiano solo i brani: il loop A-B su di lei si toglie, e il brano che suona continua, poi B riparte dal primo. Se nel file cambiato non resta niente da importare, la console dice Niente da rileggere e la playlist resta com'è, come con No: arrivata da Windows suona, dal comando prende la selezione. Il file delle playlist resta alla versione 1, con il campo facoltativo origine; una versione di MeTeOra precedente lo perderebbe al primo salvataggio.
- Due suoni nuovi, fatti da ClaudIA per la collezione di GBUtils V212: meteora_playlist_gia_importata, di onda triangolare come i suoni delle playlist, due tocchi uguali di sol 5 e un re 5 più lungo, come chi riconosce qualcosa che c'è già; e meteora_playlist_riletta, di seno, una scivolata che scende, il file riletto da capo, e tre note che risalgono, mi 5, si 5 e mi 6. Una playlist importata la prima volta ha il suono della playlist creata, e gli errori e le playlist senza niente da importare i loro di sempre.
- Le associazioni dei formati comprendono le playlist M3U, M3U8 e PLS, con un tipo loro, Playlist per MeTeOra. Chi ha già associato MeTeOra deve rifare Associa, nelle impostazioni, perché compaia in Apri con anche per le playlist; la disinstallazione toglie anche questo tipo.
- Le statistiche, nella sezione Playlist e Preferiti, contano le playlist importate e i loro brani, quelle arrivate di nuovo e quelle rilette; le importate stanno anche nella riga delle playlist create. I due eventi nuovi hanno il loro nome in Tutti gli eventi, e contano fra quelli che MeTeOra conosce.

## [1.112.0] - 2026-10-20

La protezione dei dischi nella pulizia all'avvio, decisa da Gabriele il 20 ottobre 2026 al posto della pulizia regolabile del punto f della tappa 14, depennato perché la pulizia all'avvio basta: le voci che toglie devono essere di file davvero inutilizzabili. Con le sue risposte della sera dello stesso giorno, Riconosci questo disco, la Sentinella che guarda i dischi a MeTeOra aperto e i dischi di ogni computer tenuti a parte; con il terzo giro di risposte, la stessa sera, la conferma di Riconosci questo disco con il conto delle voci, la riga e il suono della Sentinella e il MachineGuid accanto al nome del computer. Per i suoni di Riconosci questo disco e della Sentinella serve la collezione di GBUtils che li comprende.

- Novità, la pulizia riconosce il disco di ogni lettera. Prima un'altra chiavetta, o un altro disco, nella lettera di uno che MeTeOra conosceva rispondeva, i file non c'erano, e la pulizia toglieva le voci del primo anche se i suoi file erano intatti, solo staccati. Ora le unità del PC, cioè dischi fissi e rimovibili, CD e dischi in memoria, si riconoscono dal numero di serie del volume, quello che dice il comando vol; le unità di rete con la lettera dalla condivisione a cui portano, perché in rete il numero di serie non è affidabile e chiederlo potrebbe restare appeso come una lettura; le cartelle di rete scritte per esteso, come \\server\condivisione, dal loro nome; le lettere fatte con subst dalla cartella a cui portano, con il numero di serie del volume se la cartella è sul PC, perché per Windows non sono connessioni di rete e hanno il numero di serie del volume su cui portano: spostata su un'altra cartella dello stesso volume, una subst sembrerebbe la stessa; se la cartella è su un'unità di rete con la lettera, invece, dalla condivisione, come quell'unità. Quello che la pulizia sa dei dischi sta nel file nuovo MeTeOra - Dischi.json, accanto agli altri dati.
- La prima volta che incontra una lettera, la pulizia ne fa suo il disco solo se ci trova almeno la metà dei file che conosce lì e ha potuto controllare: le voci dei file spariti si tolgono a ogni avvio, quindi sul disco giusto c'è quasi tutto, mentre un disco qualunque non ha i file di un altro. Se ne trova meno, la lettera è contesa. La soglia resta la metà, come ha confermato Gabriele.
- Una lettera è contesa anche quando le risponde un disco diverso dal suo, o quando cambia disco a metà pulizia. Una lettera contesa si salta senza leggerla, le sue voci restano, e la console lo dice in fondo alla riga della pulizia: Saltata F:, usata da dischi diversi: le sue 12 voci restano, se alla lettera hanno risposto almeno due dischi; Saltata G:, non riconosco il disco che risponde: le sue 10 voci restano, se ne ha visto uno solo, che non è mai stato il suo, come la prima volta di una chiavetta senza i file che MeTeOra conosce lì. Resta contesa anche quando torna il suo disco, la strada prudente scelta da Gabriele, perché lì le voci dei due dischi sono mescolate: tornata la prima chiavetta, la pulizia toglierebbe le voci della seconda, che è solo staccata. Si sblocca solo a mano, con Riconosci questo disco.
- Novità, Riconosci questo disco, nel menu dell'unità in Questo PC, che si apre con Invio, Applicazioni o Spazio, scelta di Gabriele: un comando esplicito, mai niente da solo. Compare solo dove serve, cioè sulle lettere contese, e nel menu sta subito dopo Aggiorna. Da quel momento la lettera appartiene al disco che risponde adesso, smette di essere contesa, e la pulizia del prossimo avvio la controlla, togliendo le voci dei file che su quel disco non ci sono. Prima chiede conferma, scelta di Gabriele, con la domanda Sì e No di MeTeOra, dove No è la risposta predefinita ed Esc vale No, e dice quante voci la pulizia toglierà, per esempio F: diventa del disco che risponde adesso; delle 120 voci di F:, 30 sono di file che qui non ci sono e la prossima pulizia le toglierà. Riconosco? Il conto si fa in disparte, senza fermare la finestra, e legge ogni cartella una volta sola, come la pulizia; se non si può fare, per esempio perché una cartella di rete resta ferma, la domanda lo dice senza numeri. Se mentre si conta la lettera cambia disco, la domanda parla di quello che risponde alla fine, senza numeri, e non di quello che se n'è andato; se smette di rispondere, lo dice senza domanda, come una lettera che non risponde. Se mentre la domanda aspetta la Sentinella vede un altro disco nella lettera, e lo dice, il Sì non riconosce niente, perché cancellerebbe il disco appena visto: la console dice Intanto a F: ha risposto un altro disco: il disco resta da riconoscere, e il comando va scelto di nuovo. No ed Esc annullano, con il suono dell'annullamento e la riga Il disco di F: resta da riconoscere: la pulizia all'avvio continua a saltarla. Serve per un disco che prende per sempre il posto di quello di prima, come un disco nuovo o formattato, che ha un altro numero di serie, e per una lettera che la prima volta aveva meno della metà dei suoi file, per esempio perché molti erano stati cancellati. Il comando ha un suono suo, nuovo, fatto da ClaudIA per la collezione di GBUtils V211, meteora_disco_riconosciuto: onda triangolare, una scivolata che sale e una che ricade sul sol, tenuto al centro, come un disco che prende giri e si ferma al suo posto. La console dice Disco di F: riconosciuto: è quello che risponde adesso, e che cosa farà la pulizia; se la lettera non risponde, o non dice quale disco c'è, lo dice senza domanda, e il disco resta da riconoscere. Chi risponde si chiede in disparte, così una lettera che non risponde non ferma la finestra.
- La riga della pulizia dice dove trovare il comando per le lettere usate da dischi diversi: Saltata F:, usata da dischi diversi: le sue 30 voci restano. Per riconoscere il disco di adesso, Riconosci questo disco nel menu di F: in Questo PC. Con più lettere le nomina tutte, come nel menu di F: e di G:. Per una lettera vista con un disco solo, che non è mai stato il suo, come la prima volta di una chiavetta con meno della metà dei file, dice soltanto che la salta, scelta di Gabriele; il menu offre comunque Riconosci questo disco. Il cruscotto di un'unità, che si apre con F7, nomina il comando e la sua conferma.
- Novità, la Sentinella, chiesta da Gabriele: MeTeOra guarda il disco di una lettera anche a sessione aperta, ogni volta che ne usa un file, cioè quando lo suona, lo aggiunge a una playlist o ai Preferiti, lo legge lo schedario o ne apre la cartella nella plancia. Se a una lettera risponde un disco diverso da quello ricordato, la lettera diventa contesa e si salva subito: una chiavetta infilata dopo l'avvio nella lettera di un'altra, usata e tolta prima di chiudere, non sfugge più. Per una lettera che la pulizia non conosce ancora la Sentinella ricorda il disco che ci ha visto, e un secondo disco la rende contesa: anche le voci di due chiavette usate nella stessa lettera prima della pulizia non si mescolano più. La regola della metà resta per le voci di dischi che MeTeOra non ha mai visto, come quelle scritte prima di questa versione. La Sentinella chiede a Windows chi risponde una volta per lettera e non per ogni file, e si fida della risposta per cinque secondi, perché MeTeOra non riceve l'avviso di Windows sui dischi che si collegano e si staccano; la domanda si fa in disparte, quindi non rallenta la riproduzione e non ferma la finestra, e una lettera che non risponde non si aspetta. Come la pulizia, guarda le unità del PC e quelle di rete con la lettera, e lascia stare le cartelle di rete scritte per esteso. Se una lettera diventa contesa mentre la pulizia lavora, per esempio con un'altra chiavetta infilata e usata prima che la pulizia finisca, restano anche le voci che la pulizia le aveva trovato mancanti; e così se intanto scegli Riconosci questo disco, perché la pulizia l'aveva letta forse con il disco di prima: le guarda il prossimo avvio, sul disco riconosciuto. Quando rende contesa una lettera lo dice subito, chiesto da Gabriele, con una riga nella console, per esempio: F: ha un disco diverso da quello che conosco: le sue voci restano, e la pulizia la salta finché non usi Riconosci questo disco nel menu di F: in Questo PC. Insieme alla riga, un suono suo, nuovo, fatto da ClaudIA per la collezione di GBUtils V211, meteora_disco_diverso: onda triangolare, due colpetti sul fa, a sinistra e a destra, come chi bussa a una porta che conosce, e un si più lungo al centro, che scende di tritono e resta sospeso. Lo dice una volta sola per lettera e per disco, non a ogni file: lo stesso disco visto di nuovo, o quello di prima che torna, tace, e un terzo disco si dice. Con la stessa riga e lo stesso suono, dopo la riga della pulizia, si dice anche una lettera che diventa contesa alla fine della pulizia, perché la pulizia ne impara il disco mentre la Sentinella ce ne aveva visto un altro, il primo e quindi senza riga.
- Se non si legge chi risponde a una lettera, la lettera si salta senza ricordare niente, le sue voci restano per il prossimo avvio, e la riga dice che non riconosce il disco che risponde.
- Se MeTeOra - Dischi.json c'è ma non si legge, per esempio dopo una modifica a mano sbagliata, non si sovrascrive, come gli altri dati: all'avvio la console lo dice, con il suono dell'errore e il motivo, e finché non si legge la pulizia salta tutte le unità con la lettera senza imparare niente, perché le lettere contese non si possono ricostruire da nessuna parte. Le cartelle di rete scritte per esteso si puliscono come sempre.
- In MeTeOra - Dischi.json i dischi stanno separati per nome del computer, quello che Windows dice in COMPUTERNAME, scelta di Gabriele: ogni computer impara i suoi come la prima volta, e i dischi degli altri computer restano nel file come sono. Così i numeri di serie dei dischi di un computer non fanno saltare le lettere di un altro. Accanto al nome si salva il MachineGuid di Windows, letto dal registro, scelta di Gabriele: il nome resta la chiave, ma un computer che ha cambiato nome, e nel file non c'è ancora, adotta i dischi del nome vecchio con il suo stesso MachineGuid, e il file li salva sotto il nome nuovo. Se il MachineGuid non si legge, o se lo hanno più nomi, come due computer clonati dalla stessa immagine di Windows, si va per nome; e se in una sessione non si legge, il file tiene quello salvato prima. Con i dati portati da un altro computer, con la versione portatile o copiando i file, una lettera che non ha almeno la metà dei file che MeTeOra conosce in quella lettera, come quelli rimasti sull'altro computer, si salta però come la prima volta di una chiavetta, con la riga Saltata, non riconosco il disco che risponde, e le sue voci restano. Su quella lettera Riconosci questo disco va scelto solo se quei file sono spariti davvero: playlist, Preferiti, marker e statistiche sono gli stessi sui due computer, e la pulizia dopo toglierebbe le voci dei file dell'altro computer, che tornandoci non ci sarebbero più. Una lettera in cui l'altro computer trova almeno la metà dei file, invece, diventa del suo disco, e la pulizia lì toglie le voci dei file che mancano, anche se sul primo computer ci sono, come dalla 1.104.0.
- La sezione La salute delle statistiche conta anche le unità saltate perché usate da dischi diversi e quelle saltate perché il disco che rispondeva non si riconosceva; in una riga sua, Dischi riconosciuti a mano, quante volte hai scelto Riconosci questo disco, e quante lettere la Sentinella ha reso contese a MeTeOra aperto. I due eventi hanno il loro nome anche nella sezione di tutti gli eventi. La pulizia non ha suoni nuovi: lo dice la sua riga.
- pulisci_i_dati.py cancella anche MeTeOra - Dischi.json, così la prima pulizia dopo pulisci_i_dati riconosce i dischi come la prima volta; e il file entra nelle copie dei dati, nella cartella copie, come playlist, marker e impostazioni.
- Il banco del collaudo, strumenti/banco.py, ha una sessione in più, dischi: con un altro numero di serie nel file dei dischi, la pulizia salta l'unità dei dati, lo dice con dove riconoscerla, lascia nei Preferiti e nello schedario il file cancellato e ricorda il disco vero fra gli altri; poi Riconosci questo disco, dal menu dell'unità, chiede conferma con il conto delle voci da togliere, Esc annulla e S la sblocca con il disco vero; la Sentinella, con un altro disco finto mentre un file suona, la rende di nuovo contesa e lo dice subito, con il suo suono.
- Correzione delle prove: quella della pulizia che toglie i file spariti non lascia più leggere allo schedario, in sottofondo, i file finti, che teneva aperti mentre la prova ne cancellava uno, e Windows lo trovava in uso.

## [1.111.0] - 2026-10-20

La issue 21, nata da una nota di Gabriele al collaudo della 1.98.0: il punto e della tappa 14 del piano, con le decisioni di Gabriele del 20 ottobre 2026.

- Novità, nella plancia NVDA dice non selezionato come in Esplora risorse. Quando Ctrl con le frecce porta il fuoco su una voce fuori dalla selezione multipla, NVDA lo dice dopo il nome, per esempio d.mp3 non selezionato; su una voce selezionata tace, come prima. Ctrl con la barra spaziatrice, e il clic con Ctrl sulla voce che ha il fuoco, gli fanno dire selezionato o non selezionato. Quando la selezione multipla si chiude e il fuoco resta su una voce che ne era fuori, per esempio con freccia giù sull'ultima voce, con F9 sul ramo che ha il fuoco o con un clic sulla voce stessa, NVDA dice selezionato, perché Windows da sé non manderebbe niente. Senza selezione multipla la plancia si legge come sempre, e la riga della console con il conto delle voci selezionate resta. Lo fa un oggetto di accessibilità di MeTeOra per la plancia, che a NVDA dà solo lo stato di ogni voce, secondo la selezione di MeTeOra, e lascia tutto il resto all'albero di Windows: nome, ruolo, valore, e la posizione e il livello, che NVDA calcola da sé. La plancia si dichiara anche a selezione multipla, che NVDA dice solo con la lettura della selezione multipla accesa nelle sue impostazioni. Se Windows ha già spostato il fuoco con freccia sinistra o destra o con la ricerca per iniziale, e la selezione multipla non è ancora chiusa, la voce d'arrivo vale già come selezionata, perché NVDA non senta un non selezionato sbagliato.
- Una voce nuova delle impostazioni, Stato della selezione per lo screen reader, accesa di partenza. Spenta, la plancia risponde subito a NVDA come un albero di Windows, e dalla riapertura l'oggetto di MeTeOra non si attacca più.
- Il banco del collaudo ha la sessione della plancia, strumenti\banco.py --plancia, con strumenti\lettore_msaa.py, che fa la parte di NVDA da un processo a parte sullo stesso desktop nascosto: confronta voce per voce ciò che la plancia espone via MSAA con l'oggetto standard di Windows, con e senza la selezione multipla e con la voce accesa e spenta; legge gli eventi dei tasti veri come li legge NVDA, anche sull'ultima voce, dove la freccia non muove il fuoco; misura i tempi, anche con una playlist di tremila brani aperta e con la finestra occupata; e chiude MeTeOra cinque volte mentre legge la plancia senza sosta. Le misure: senza l'oggetto la plancia non risponde a WM_GETOBJECT, con l'oggetto sì, e ogni voce si legge come dall'oggetto standard tranne selezionata; da fuori una lettura completa di una voce costa circa 0.7 millesimi di secondo invece di 0.5, e nome, ruolo e stato per un evento, come li chiede NVDA, circa 1.7 invece di 0.25, di solito sotto i 4, con una punta di 7.7 in cinque corse del banco; con la finestra occupata aspettano tutte e due le strade; nelle cinque chiusure MeTeOra è uscito pulito. wx non riconverte uno stato di MSAA, PROTECTED, e cinque non li ha: una voce che ne avesse uno resterebbe allo stato di Windows, intero.

## [1.110.0] - 2026-10-20

Il punto d della tappa 14 del piano, deciso da Gabriele il 20 ottobre 2026: la durata residua a richiesta, del punto 2.5 del piano. Per il suo suono serve GBUtils V209.

- Novità, la durata residua: Maiuscolo con l'apostrofo, cioè il punto interrogativo, scrive nella console, con un suono suo, quanto manca e quanto è passato di ciò che MeTeOra suonerà, con il totale, la percentuale ascoltata e l'ora di fine prevista, poi il brano e la lista come in Dove sono, per esempio Mancano 32:40 di 46:45, trascorsi 14:05, 30.1% ascoltato, finisce verso le 23:42, brano 3 di 12, playlist Rock. Il conto segue l'avanzamento vero: se il brano che suona si vede nella plancia, le voci suonabili che vi si vedono dalla prima della lista che suona in giù, anche nelle playlist, nelle cartelle e nei sottobrani dei rami aperti dopo, perché l'avanzamento va solo avanti, e con la riproduzione casuale, che pesca fra tutte, tutte quelle che si vedono; quando la plancia va oltre la lista la riga dice quanti brani sono in tutto, e un SID aperto conta i suoi sottobrani uno per uno, anche fra i saltati; altrimenti la lista, o il loop A-B. Il trascorso sono i brani prima più il punto del brano, il mancante il resto del brano più i brani dopo, e insieme fanno il totale. I saltati e i brani nascosti dal filtro non contano, e i saltati si dicono; i brani di cui la durata non si sa si contano a parte, per esempio 3 brani senza durata, e lo schedario intanto li legge, così ripremendo il tasto il conto si completa. Un SID o un file delle console conta con il sottobrano che suonerà, e senza durata con i tre minuti a cui il motore lo ferma. A una velocità diversa da 1 si aggiunge il tempo vero di ascolto, subito dopo il mancante, con il totale dopo, per esempio Mancano 45:00, alla velocità 1.5 sono 30:00, in tutto 1:10:00, senza togliere la dissolvenza; in pausa l'ora di fine non c'è; una fine che non è oggi dice il giorno, come verso le 02:48 di domani. Con la riproduzione casuale a mazzo contano i brani usciti e quelli che restano nel mazzo, per esempio Casuale: suonati 5 di 12, nel mazzo restano 32:40 di 46:45, dove dopo Z contano anche i brani che la storia farà risuonare; con la casualità totale il resto del brano, il totale e ordine casuale senza fine. Un brano solo dice quanto gli manca, Suona un brano solo: mancano 2:10. In fondo, cosa succede dopo: la lista o la plancia che ricominciano, il ritorno al punto A del loop, il mazzo che si rimescola, il brano che si ripete, il brano tolto dalla lista dopo cui si riparte dal primo, e il timer, se ferma la musica prima della fine, o sempre quando la musica non finisce da sola; con il mazzo che si ferma, anche nel loop A-B, la riga dice solo quando finisce. La riga si riscrive a ogni pressione e va anche alla sintesi e al braille scelti per sottotitoli e karaoke, come quella di Dove sono, e come lei interrompe la voce che sta parlando, così con la voce di Windows le pressioni ravvicinate non si accodano; il fuoco resta dov'è; il cruscotto e la riga In riproduzione non cambiano. Se non suona niente, la frase e il suono di F8, ma come in Dove sono la frase va anche alla sintesi, interrompendo la voce, e al braille, dove prende il posto della riga di prima. Con 10000 voci aperte nella plancia il conto dura circa 30 millesimi di secondo, sul PC gigante.
- Un suono nuovo nella collezione di GBUtils V209, fatto da ClaudIA su richiesta di Gabriele: meteora_durata_residua, onda triangolare, due tocchi brevi che scendono dal centro verso destra, come il tic tac di un orologio, poi una scivolata di un'ottava giù, come la sabbia di una clessidra. Non è a onda quadra e non suona uguale a nessun altro suono di MeTeOra.
- La guida rapida di F12, il cruscotto e il manuale parlano di Maiuscolo con l'apostrofo, con una sezione sua, La durata residua, dopo Dove sono, e un esempio. Le statistiche danno un nome al comando e al suo suono, e chiamano il tasto sempre Maiuscolo con apostrofo, anche quando Windows lo dà come punto interrogativo.
- Il banco del collaudo ha una sessione per la durata residua, con il tasto vero della tastiera italiana e i brani letti davvero dallo schedario, che controlla anche la voce interrotta, pure dalla frase di F8; nella sessione di Dove sono, Maiuscolo con l'apostrofo non è più un tasto senza comando.

## [1.109.0] - 2026-10-20

Ordina e Mescola nel menu della playlist e dei Preferiti, la tappa 14 c del piano, con le decisioni di Gabriele del 20 ottobre 2026: quattro novità. Per i quattro suoni nuovi serve GBUtils V210, con i loro preset nella collezione.

- Novità, Ordina: nel menu di una playlist, dopo Rinomina, e in quello dei Preferiti, un sottomenu, l'unico di quel menu, con sette criteri: per nome del file, per percorso, per titolo, per autore, per album, per anno e per durata, ognuno in un verso solo, dalla A alla Z, dal più vecchio, dal più corto. I testi si confrontano senza maiuscole e accenti, come nel filtro, e i numeri per valore, così Traccia 2 viene prima di Traccia 10; nessuna regola sugli articoli. Per percorso va come Crea playlist da qui, con i file di una cartella prima delle sue sottocartelle e i sottobrani dopo il loro file; per durata vale quella che mostra la plancia, per un SID con più sottobrani il totale. Dopo il criterio vengono, per titolo, l'autore; per autore, l'album; per anno, l'autore e l'album. Un album sta in una cartella, così due Greatest Hits di autori diversi restano due album, e dentro un album si va per disco e traccia, se tutti i suoi brani hanno il numero di traccia, con il disco che manca contato come il primo, altrimenti per nome del file. I brani senza il dato vanno in fondo, in ordine di percorso, e la console lo dice: Rock ordinata per autore: 340 brani, 12 senza autore in fondo. Il titolo o l'autore <?>, che nei SID della HVSC vuol dire sconosciuto, conta come un dato che manca, come nelle statistiche. In fondo vanno anche i brani che lo schedario non ha ancora letto, ma la console li conta a parte, per esempio 12 senza autore e 200 non ancora letti dallo schedario in fondo, e avverte che un nuovo Ordina, quando sono letti, li mette al loro posto; le loro schede si chiedono allo schedario senza aspettarle. Si ordina tutta la playlist, anche i brani che il filtro nasconde, e la riga dice quanti sono. Niente conferme e niente riproduzione: il fuoco resta sulla playlist, i rami aperti restano aperti e l'ordine si salva subito, come con Sposta. Una lista già in quell'ordine lo dice, con il suono di Sposta su un brano che è già lì, e non salva niente; con meno di due brani la console dice che non c'è niente da ordinare.
- Novità, Inverti l'ordine, in fondo al sottomenu Ordina: rovescia la lista così com'è, anche un ordine fatto a mano con Sposta.
- Novità, Mescola, dopo Ordina: un ordine a caso, con ogni ordine ugualmente probabile, senza distribuire gli autori. Cambia l'ordine salvato, mentre la riproduzione casuale sceglie soltanto cosa suonare.
- Novità, Ordine di prima: dopo un Ordina, un Inverti l'ordine o un Mescola compare nel sottomenu Ordina, subito prima di Inverti l'ordine, e senza conferme rimette l'ordine di prima, con gli stessi brani, finché MeTeOra resta aperto; i brani aggiunti dopo restano in fondo, quelli tolti non tornano, un nuovo riordino lo sostituisce e, usato, la voce sparisce.
- Con la playlist che suona o è in pausa il brano continua: con Ordina e Inverti l'ordine va al suo posto nell'ordine nuovo, con Mescola in cima e gli altri mescolati dopo di lui. La console dice il suo posto nuovo, contato con il filtro fra i brani che si vedono, e l'avanzamento riparte da lì, anche con il brano seguente già preparato dalla dissolvenza. Un loop A-B sulla playlist si toglie, e la console lo dice, perché fra A e B finirebbero altri brani; Ordine di prima non lo rimette. Restano il loop con il solo punto A e quello con A e B sullo stesso brano, che non coprono altri brani.
- Correzione: quando il ramo Playlist si ricostruisce, dopo Ordina, Mescola, Sposta o un'altra modifica di una playlist, i brani aperti dentro le playlist aperte e i Preferiti, come un SID con i suoi sottobrani o un brano con i marker, restano aperti. Prima si richiudevano, e con un sottobrano di un SID aperto che suonava, quando l'avanzamento lo decide la plancia, alla sua fine si passava al brano dopo il SID, saltando i sottobrani rimasti.
- Lo schedario tiene anche traccia e disco dei file che legge da qui in poi, fuori dai tag, così il filtro e la ricerca non trovano i numeri delle tracce; le schede già salvate restano come sono, senza rilettura.
- Quattro suoni originali, di onda triangolare sulle stesse quattro note: meteora_playlist_ordinata, sol, la, si e do che salgono da sinistra a destra, con il do più lungo; meteora_ordine_invertito, le stesse al contrario, da destra a sinistra; meteora_playlist_mescolata, le stesse in disordine, rimbalzando fra i due lati, con un la sospeso in fondo; meteora_ordine_di_prima, una scivolata che torna da destra a sinistra e due tocchi sul sol.
- Le statistiche contano le playlist ordinate, invertite, mescolate e rimesse nell'ordine di prima, nella riga delle playlist e fra gli eventi.
- Il cruscotto della playlist e dei Preferiti dice le voci nuove; il manuale ha il capitolo Ordina e Mescola, due esempi, e una riga nella riproduzione casuale su che cosa cambia Mescola.
- Il banco del collaudo, strumenti/banco.py, ha la sessione ordina, con --ordina: i tempi dei riordini su una playlist aperta di cinquemila brani, e Mescola sulla playlist che suona con il seguente già preparato dalla dissolvenza.

## [1.105.1] - 2026-10-20

- Correzione, la riga In riproduzione, che la console scrive a ogni brano che parte, chiama la lista come Dove sono: Preferiti e Risultati, invece di playlist Preferiti e cartella Risultati, come ha deciso Gabriele il 20 ottobre 2026 con il punto b della tappa 14. Con lo stesso nome cambiano anche i file aperti da Windows, che erano cartella file aperti, e le unità, che erano per esempio cartella E:\ e ora sono unità E:. Le cartelle e le unità suonate con tutto ciò che hanno sotto, invece, non dicono con le sottocartelle, come fa Dove sono: nella riga di avvio Gabriele l'ha lasciato fuori, perché allungherebbe ogni riga. Il resto della riga resta com'era: il percorso intero del file, il posto nella lista, il nome soltanto con un brano solo, la selezione e il sottobrano.
- Le prove della riga di avvio: i Preferiti, i Risultati, anche quelli di una ricerca di prima, e le altre liste; quella delle cartelle suonate con le sottocartelle controlla la riga fino in fondo, che finisce con il nome della cartella, senza con le sottocartelle.

## [1.105.0] - 2026-10-20

Il punto b della tappa 14 del piano, deciso da Gabriele il 20 ottobre 2026: il tasto che dice a che punto si è, tolto da F9 nella 1.12.0, torna sull'apostrofo. Per il suo suono serve GBUtils V208.

- Novità, Dove sono: l'apostrofo scrive nella console, con un suono suo, una riga con il tempo, il brano e la lista di ciò che suona, in quest'ordine, per esempio 1:23 di 4:56, mancano 3:33, Caruso.mp3, 3 di 12, playlist Dalla, in pausa. Il tempo è il trascorso, la durata e il mancante; con la durata che non si sa, il trascorso e la durata non si sa; con il lettore non ancora pronto, il tempo non si sa ancora, con la durata se MeTeOra la conosce. Il brano è il nome del file. Il posto nella lista si conta come nella plancia: con un filtro fra i brani che lo passano, e la riga dice col filtro; senza, fra tutti i brani, saltati compresi; un brano che il filtro arrivato dopo lascia fuori dice fuori dal filtro, 15 di 120 in tutto. La lista ha il nome della plancia: playlist, Preferiti, Risultati, selezione, cartella o unità, con le sottocartelle quando suona tutta, o file aperto. In fondo, solo quando ci sono: in pausa; il sottobrano dei SID e delle console, o il capitolo, con il titolo; la ripetizione, la riproduzione casuale, il timer, il loop A-B e il muto; la velocità e il tono diversi dal normale, come velocità 1.25 e tono più 2 semitoni. La riga si riscrive a ogni pressione e va anche alla sintesi e al braille scelti per sottotitoli e karaoke, senza l'ora; anche sulla barra la riga nuova prende subito il posto di quella di prima ancora da leggere, mentre i sottotitoli in fila restano, e la voce lascia quello che sta dicendo per dire la riga nuova, così con la voce di Windows, che da sola non interrompe, più pressioni ravvicinate non si accodano; i sottotitoli e il karaoke invece non interrompono la voce. Il fuoco resta dov'è, anche nella finestra del video. Se non suona niente, la frase e il suono di F8, Non sta suonando niente, e la frase va anche alla sintesi e al braille, come la riga. Maiuscolo con l'apostrofo resta senza comando.
- Un suono nuovo nella collezione di GBUtils V208, fatto da ClaudIA su richiesta di Gabriele: meteora_dove_sono, sinusoide, una scivolata che scende dal la 5 al mi 5 da sinistra e una che risale fino al do diesis 6 verso il centro, come una voce che chiede dove sono, poi un'eco più piana a destra. Non è a onda quadra e non suona uguale a nessun altro suono di MeTeOra.
- La guida rapida di F12, il cruscotto e il manuale parlano dell'apostrofo, con un capitolo suo, Dove sono, nella riproduzione; gli esempi del tasto senza comando usano la o accentata. Le statistiche danno un nome al comando e al suo suono.
- Il banco del collaudo, strumenti/banco.py, ha una sessione per Dove sono, che preme l'apostrofo vero della tastiera italiana, e l'opzione --solo per lanciare una sessione da sola. La sintesi dei sottotitoli, nel banco, annota soltanto, anche i testi che interrompono la voce: quella vera, anche dal desktop nascosto, parlerebbe con NVDA. La pipe dell'istanza unica del banco ha il numero del processo, così due banchi lanciati insieme non si mandano i file l'uno all'altro. La sessione di Dove sono riporta al normale ripetizione, riproduzione casuale, velocità, tono e sintesi, così l'esito non dipende dai dati della macchina.

## [1.104.2] - 2026-10-20

- Correzione, la stessa cartella scritta con maiuscole diverse, come E:\git\mine ed E:\git\Mine, è una cartella sola, come per Windows. Prima MeTeOra ne faceva due liste: suonando una cartella da un percorso scritto in un modo e aprendola nella plancia, che usa le maiuscole vere del disco, F8 non ritrovava il brano che suonava e la plancia non lo diceva in riproduzione. L'ha trovato la suite delle prove sul PC gigante di Gabriele, dove la cartella dei progetti si chiama Mine.
- Correzione delle prove: quella di F8 sulle sottocartelle non conta più sulle maiuscole del percorso, e non lascia più leggere allo schedario i file finti, che la sonda di libmpv teneva aperti mentre la cartella si cancellava; una prova nuova suona una cartella scritta tutta in maiuscolo.

## [1.104.1] - 2026-10-20

Piccoli ritocchi decisi da Gabriele il 20 ottobre 2026, prima delle funzioni nuove della tappa 14 del piano.

- F11 dice 0.0% invece di 0% quando il totale è zero, come le statistiche.
- Il manuale dice che per ora MeTeOra parla solo italiano, e due limiti noti: un DSD256 con la velocità o il tono cambiati va a scatti, nel capitolo della velocità; un APE vecchio con un campo di testo che non è in UTF-8, per esempio con le lettere accentate nella codifica di Windows, perde tutti i tag, nel capitolo dei tag.
- strumenti/prepara_ambiente.py cerca 7-Zip prima di scaricare qualunque cosa e, se manca, dice come installarlo, invece di cadere con un FileNotFoundError dopo il download di libmpv (issue 23).
- strumenti/prepara_ambiente.py tiene libsidplayfp alla 2.16.1, quella che la cartella licenze nomina, installata dal suo pacchetto nell'archivio di MSYS2 anche al posto di una più nuova: una versione 3 non arriva più da sola. Se dopo l'installazione la versione è un'altra, sidshim non si compila.

## [1.104.0] - 2026-10-19

Dal collaudo delle statistiche fatto da ClaudIA sul PC di Gabriele il 19 ottobre 2026: una novità, la pulizia all'avvio, e le correzioni che il collaudo ha trovato, decise da Gabriele tutte insieme in questa versione. Per i due suoni della pulizia serve GBUtils V207.

- Novità, la pulizia all'avvio: a ogni avvio, dopo i suoni della partenza, MeTeOra controlla in un filo a parte che ci siano ancora i file che conosce, cioè quelli delle schede dello schedario, i brani di playlist e Preferiti, i marker, i punti da riprendere e lo storico delle statistiche, e toglie le voci dei file spariti. La console dice quante voci controlla, e alla fine quanti file sono spariti e da dove li ha tolti. Ogni cartella si legge una volta sola. Un'unità o una condivisione che non risponde, o che smette di rispondere a metà, si salta e le sue voci restano; una lettura di rete muta oltre 15 secondi si annulla, come nella ricerca. Il brano che suona non si tocca, e con un dialogo aperto le voci si tolgono quando si chiude. Una cartella che c'è ma non si legge, come una giunzione verso un disco staccato, resta senza controllo, e così un percorso scritto senza l'unità. Un file che durante la pulizia si rinomina con il nome di uno sparito, o si rimette in una playlist, non si tocca. I marker di un file sparito passano alla sua copia con lo stesso nome e la stessa durata, se lo schedario la conosce, come dopo aver spostato una cartella con Esplora risorse. Nello schedario di Gabriele mancavano 45564 file sui dischi e 2358 sull'Iliadbox, fra cui le cartelle di prova della 1.103.1, e c'erano 82 schede doppie di HVSC che differivano solo per le maiuscole: la prima pulizia le toglie, e la console le dice a parte, se nessuna playlist usa la scrittura sbagliata. Due suoni nuovi nella collezione di GBUtils V207: meteora_pulizia_avviata, due colpi di scopa di rumore azzurro verso destra, e meteora_pulizia_finita, tre note di seno che tornano al centro. La sezione La salute delle statistiche conta le pulizie e quello che hanno tolto.
- Rinomina file porta con sé anche il punto da riprendere e lo storico delle statistiche del file, che la pulizia altrimenti toglierebbe, e li scrive subito; e lo schedario trova la scheda del file anche quando le maiuscole sono scritte diverse.
- Un file aperto dalla riga di comando con il nome soltanto si ricorda con il percorso intero, come quelli che arrivano a un MeTeOra già aperto.
- Correzione, le statistiche si scrivono subito all'avvio, con la sessione aperta. Prima il primo salvataggio arrivava dopo un minuto, e una chiusura a forza nei primi sessanta secondi spariva, con il suo avvio e la chiusura non regolare: nel collaudo una sessione chiusa dopo 9 secondi non contava.
- Correzione, una chiusura dal Task Manager non è più un errore grave. faulthandler scrive nel file del crash anche le eccezioni di Windows che le librerie gestiscono da sé, come la 0x8001010d di COM e la 0xe24c4a02 di LuaJIT dentro libmpv, e alla riapertura MeTeOra chiedeva di mandare il resoconto a chi sviluppa. Ora è un crash solo un errore fatale vero, come una violazione di accesso o un Fatal Python error; e ogni minuto il file del crash si riassume nel registro degli errori e si svuota, così non cresce per tutta la sessione, tranne un errore fatale appena scritto, che aspetta il minuto dopo perché un crash in corso non si perda. Se il resoconto di un crash vero non si può spostare in Crash precedente.log, non si perde più.
- Correzione, lo schedario non tiene una durata troppo lunga per il peso di un file audio o video, cioè sotto 100 byte al secondo: nello schedario di Gabriele 17 file rovinati, da pochi KB, dicevano fino a 37 ore, sotto la soglia della settimana della 1.103.1, e gonfiavano la libreria di circa 143 ore. SID, MIDI, tracker e console, piccoli per natura, non si controllano così. La stessa regola vale per il record del brano più lungo ascoltato fino alla fine.
- Le statistiche si leggono meglio. Tutte le date dicono il giorno della settimana, come raccolte da lunedì 19 ottobre 2026. Le righe che elencano, come le ore, i giorni, le fasce, i mesi, le famiglie e i decenni, hanno solo le voci diverse da zero, e dei formati mai suonati resta il numero. Tasti premuti dice 254, cioè 855 per ogni ora, che prima sembrava un numero solo. Le percentuali sono tutte uguali, 0.0% anche con il totale a zero e 0.1% invece di 0.10%. Gli anni dei tag nel futuro, come il 2100 di un SID, non contano. L'istruzione della ricerca dice la riga che comincia con Le sezioni, invece della quarta, che lo era solo dopo un azzeramento.
- I file dei dati, MeTeOra - *.json, non stanno più nel repository: ogni macchina ha i suoi, e da qui parte da zero (Gabriele). pulisci_i_dati.py, accanto a meteora.py, si lancia una volta su ogni macchina prima di MeTeOra: chiede una S e cancella per sempre i dati vecchi, la cartella copie e i registri; poi si toglie dal progetto.
- Il banco del collaudo, strumenti/banco.py: MeTeOra vero su un desktop nascosto, con una copia dei dati, pilotato da una tastiera simulata dentro il processo, strumenti/tastiera_simulata.py, perché sul desktop nascosto SendInput non arriva.
- Correzione delle prove: quella del trascinamento non sapeva ancora che dalla 1.103.0 il trascinamento dice da dove arrivano i file; quella del crash vero usava ctypes.string_at(0), che ctypes trasforma in un OSError, e ora fa un crash vero.
- La cartella licenze dice la 1.104.0 e GBUtils V207, con il suo commit.

## [1.103.2] - 2026-10-17

- I cinque suoni delle statistiche ci sono, nella collezione di GBUtils V206, fatti da ClaudIA su richiesta di Gabriele: meteora_statistiche, cinque tocchi pentatonici che salgono come le colonne di un istogramma e un do più lungo, il totale; meteora_statistiche_azzerate, una scivolata che scende, i contatori che tornano indietro, un do grave, lo zero, e un sol breve, il conto che riparte; e la ricerca nel testo, meteora_statistiche_trovato, ripartito e non_trovato, di onda triangolare, cugina di quella dei marcatori, che è di seno. Nessuno suona uguale a un altro preset della collezione, e nessuno è a onda quadra. Per suonarli serve GBUtils aggiornato alla V206.
- La cartella licenze dice la 1.103.2 e GBUtils V206, con il suo commit.

## [1.103.1] - 2026-10-17

- Correzione, lo schedario non tiene più le durate da una settimana in su: nello schedario di Gabriele 1430 schede venivano da file di prova rovinati, in una cartella di backup sull'Iliadbox, e sette dicevano fino a 1.4 milioni di milioni di secondi, circa 44600 anni. Nella plancia quei file restano senza durata, e i totali delle cartelle e delle playlist non ne sono più gonfiati; le schede già salvate si rileggono quando servono. Era la pulizia a parte scelta da Gabriele con le statistiche, che già lasciano fuori quelle durate.

## [1.103.0] - 2026-10-17

Le statistiche, chieste da Gabriele: più dati ci sono, più è contento. La proposta, discussa il 17 ottobre 2026, ha fissato venti posti per le classifiche, lo storico di 50000 brani, le durate a parole e la ricerca con la barra rovesciata, come nella console.

- La voce Statistiche, nel primo livello della plancia prima di Impostazioni, e Maiuscolo con F7 da tutta la finestra aprono la finestra delle statistiche: un testo di sola lettura, con il fuoco sulla prima riga, e i pulsanti Azzera le statistiche e Chiudi, il predefinito. Esc e Chiudi chiudono sempre; Invio nel testo chiude finché non c'è una ricerca.
- Ventitré sezioni, un'informazione per riga: in breve, le sessioni, il tempo, il tempo per famiglia e per ognuno dei formati, come hai ascoltato, i brani, le classifiche di brani, autori, album, generi, decenni, cartelle e unità, il calendario con le serie di giorni e le 24 ore, i record, il movimento nel brano, i marker, playlist e Preferiti, la ricerca, file e tag, video e sottotitoli, plancia e tastiera con i tasti più premuti, console e aiuto, impostazioni, rete e MIDI, la salute, la libreria di adesso, le curiosità e tutti gli eventi, uno per riga.
- I conti arrivano da quattro strade: ogni effetto sonoro è un evento, contato anche con il volume degli effetti a zero; ogni tasto premuto nella finestra principale si conta per nome; un orologio di un secondo dà il tempo allo stato di prima, e un passo vale al più cinque secondi, così un PC sospeso non diventa ascolto; e i conti espliciti dove serve una quantità, come i marker tolti in blocco, i secondi saltati, i risultati della ricerca e i brani aggiunti.
- Un brano è finito quando arriva alla fine da solo, anche sfumando; lasciato quando lo cambi o lo fermi, e lasciato subito nei primi 10 secondi; un brano ancora in corso all'uscita ha una riga sua. X da capo non è un altro avvio.
- Autori, album, generi, anni, cartelle e unità non si salvano: si ricavano dallo storico dei brani e dai tag dello schedario. La libreria di adesso si conta a ogni apertura, in sottofondo, da una copia delle schede; le durate oltre una settimana restano fuori dai conti, e una riga dice quante sono: nello schedario di Gabriele ci sono file di prova rovinati che dicono migliaia di anni.
- Il file è MeTeOra - Statistiche.json, scritto ogni minuto in sottofondo e all'uscita, e copiato nella cartella copie come gli altri dati; un file che non si legge non si sovrascrive, e le statistiche nuove vanno nel .nuovo. Una sessione che non si è chiusa conta come chiusura non regolare.
- Azzera le statistiche chiede una conferma, con No predefinito; restano la data della prima raccolta e il numero degli azzeramenti.
- Cinque suoni nuovi, da creare nella collezione di GBUtils: meteora_statistiche, meteora_statistiche_azzerate, meteora_statistiche_trovato, meteora_statistiche_ripartito e meteora_statistiche_non_trovato.
- Il manuale ha il capitolo Le statistiche, e Maiuscolo con F7 nella guida rapida. Correzione del manuale: Maiuscolo con F9 e F12 non passano più a Windows da tempo; ora passa solo Maiuscolo con F4.

## [1.102.4] - 2026-10-06

- L'invito a offrire un caffè non compare più alla chiusura, dove usciva una volta su cinque: resta soltanto la voce Dona per questo progetto, nelle impostazioni, che lo apre sempre (Gabriele, 6 ottobre 2026, per tutti i suoi programmi con una finestra).

## [1.102.3] - 2026-10-06

- Correzione, con velocità o tono cambiati il passo ondeggiava (issue 20, segnalata da Andrea). Velocità e tono passavano per scaletempo2, l'algoritmo WSOLA di Chromium pensato per il parlato: tiene il seguito naturale del suono finché resta entro 20 ms dal punto giusto, poi salta, e a 1,05 la musica andava a velocità normale per circa 0,7 secondi e poi saltava di 35 ms; il tono, fatto da mpv con il ricampionamento e scaletempo2 alla velocità inversa, ondeggiava allo stesso modo. Due ascolti alla cieca di Gabriele, con le coppie di controllo sempre giudicate uguali: accorciare l'intervallo di ricerca di scaletempo2 suonava peggio, e contro filtri di natura diversa scaletempo2 non ha mai vinto, 0 a 3 contro rubberband e 0 a 2 contro atempo di FFmpeg, che però sotto il tempo 0,5, con velocità bassa e tono alto, sbaglia. Ora, quando velocità o tono sono cambiati, il filtro del tempo è rubberband con il motore R3, che fa anche il tono, senza il ricampionamento; a velocità e tono normali resta scaletempo2, che lì lascia l'audio identico all'originale. Lasciando il normale o tornandoci la catena dei filtri si riscrive, con un buco di qualche centesimo di secondo; fra due velocità o due toni diversi dal normale niente si riscrive, e il tono arriva a rubberband al volo. rubberband costa l'11-15% di un nucleo in stereo, solo mentre velocità o tono sono cambiati; aggiunge circa 40 ms di attacco morbido all'inizio di ogni brano e 50 di silenzio alla fine. Il timbro si sposta con il tono, come faceva il ricampionamento (formant=shifted): con le formanti conservate, come mpv lo avvia, un la puro alzato di un'ottava usciva quasi muto, e così la musica dei SID e dei chip.

## [1.102.2] - 2026-10-06

Dalla segnalazione di Andrea, che sentiva MeTeOra meno bello degli altri lettori (issue 22): tre novità e due correzioni, decise da Gabriele dopo le misure del 6 ottobre, tutte su file e senza suoni.

- Correzione, il ricampionamento: in WASAPI condiviso Windows accetta solo la frequenza del suo mixer, di solito 48 kHz, e mpv convertiva da sé la musica a 44,1 kHz con il suo convertitore predefinito, che toglieva gli acuti: -0,5 dB a 16 kHz, -2,9 a 18, -9 a 20, e da 48 a 44,1 ancora di più. Ora la conversione la fa soxr, già dentro libmpv, piatto fino a 21 kHz in tutte e due le direzioni, con distorsione e rumore a -148 dB e i ripiegamenti a -151, e un costo trascurabile. Chi ha la scheda alla frequenza dei file, come Gabriele a 44,1 kHz, non sentiva differenze, e non ne sente.
- Correzione, il volume di partenza è 100, il livello originale dei file, come gli altri lettori al cento per cento: 80, con la legge cubica di mpv, era -5,8 dB. Chi ha già un volume salvato lo tiene.
- Novità, il volume oltre 100 passa per un limitatore: prima amplificava e basta, e sui brani forti tosava i picchi, l'1,9% dei campioni in mediana a 127 e il 16% a 160, con la distorsione che ne viene. Ora mpv riceve al massimo 100, e il di più lo dà la catena dei filtri, seguito dal limitatore di FFmpeg a -1 dBFS; fino a 100 la catena resta identica all'originale. Su un brano già forte, a -9 LUFS, +12 dB di volume danno +2,5 dB veri e nessuna distorsione; un brano piano cresce di tutto il volume chiesto.
- Novità, le bande compensate: le bande dell'equalizzatore si sovrappongono, e tutte a +6 davano fino a +8,5 dB, tutte a +12 fino a +17,6. Ora i filtri si calcolano in modo che la curva intera, al centro di ogni banda, valga quanto la banda scritta: tutte a +6 danno +6, misurato con un impulso nella catena vera.
- Novità, il preamplificatore sul punto più alto della curva: prima il volume scendeva quanto la banda più alzata, e con più bande vicine alzate la curva lo superava fino a 5,6 dB. Ora il suono entra nell'equalizzatore abbassato quanto sale davvero la curva, calcolata con le formule di FFmpeg, che coincidono con la catena al centesimo di dB; e il preamplificatore sta nella catena, prima delle bande, invece che nel volume di mpv.
- Le misure hanno escluso altre cause: con le bande a 0 e la velocità a 1 l'audio esce identico campione per campione; a volume 100 la musica di Gabriele esce in mediana a -11,6 LUFS, più forte delle voci di Windows, a -19 e -20, e nessun filtro le toglie potenza.

## [1.99.0] - 2026-10-06

Pubblicata il 6 ottobre 2026, con l'installatore e lo zip: la seconda release, la prima che arriva agli utenti con l'aggiornamento automatico. VirusTotal ha analizzato l'installatore, scaricandolo dalla release: nessuno dei 68 antivirus lo segnala.

- vulkan-1.dll di scorta: libmpv la chiede per partire, e due dei primi tre utenti, con driver della scheda video che non la portano, si fermavano al messaggio dell'avvio. Ora MeTeOra ha con sé il caricatore ufficiale di Vulkan, dal runtime 1.4.363.0 di LunarG, e lo usa solo se Windows non ne ha uno suo: chi ha i driver giusti non cambia niente. Scelta di Gabriele, che il 4 ottobre aveva preferito il messaggio; licenza Apache 2.0 con parti MIT, nella cartella licenze.

## [1.98.1] - 2026-10-06

- Con il fuoco su un capitolo nella plancia, T, che mette un marker, faceva perdere il posto: rinfrescando i marker il ramo dei capitoli rinasceva e il fuoco finiva sul brano. Ora ritorna sul capitolo, come succede già per i marker. Lo ha trovato la revisione della 1.98.0; c'era dalla 1.93.0.

## [1.98.0] - 2026-10-06

- La plancia è un albero di Windows a selezione singola, come quello di Esplora risorse: con le frecce NVDA legge sempre la voce d'arrivo. Con la selezione multipla che wxWidgets simulava, ogni freccia mandava a NVDA anche un fuoco sulla voce di prima, e a volte NVDA leggeva quella; l'ha segnalato Andrea, il primo utente, e agganciando gli eventi di accessibilità succedeva in 8 pressioni su 9 (issue 19).
- La selezione multipla la tiene MeTeOra: Maiuscolo e Ctrl con le frecce, Ctrl con la barra spaziatrice e, per chi usa il mouse, il clic con Ctrl e con Maiuscolo. Le voci selezionate hanno lo sfondo del colore della selezione di Windows, più chiaro, e la console dice, in una riga che si riscrive, se la voce col fuoco è selezionata e quante lo sono, perché NVDA non lo dice da sé. Le frecce senza modificatori, il clic semplice e la ricerca per iniziale riportano la selezione alla sola voce col fuoco; il clic destro porta il fuoco sulla voce, come in Esplora risorse.
- Dalla revisione a più agenti, prima della pubblicazione: il clic destro, che nell'albero nativo non spostava più il fuoco e faceva agire il menu sulla voce sbagliata; l'ordine della selezione, calcolato a ogni lettura in una passata sola, anche su migliaia di voci; il rinfresco del ramo Playlist, che rimette la selezione intera; i colori leggibili a plancia senza fuoco; il nome della voce, senza conti e durate, nella riga della console.
- Una prova nuova si aggancia agli stessi eventi che riceve NVDA e controlla che le frecce, Maiuscolo e Ctrl con le frecce e gli spostamenti fatti da MeTeOra mandino il fuoco soltanto sulla voce d'arrivo.

## [1.97.10] - 2026-10-05

Pubblicata il 5 ottobre 2026: la prima release di MeTeOra, con l'installatore e lo zip. VirusTotal ha analizzato l'installatore, scaricandolo dalla release: nessun antivirus lo segnala.

La preparazione della prima release, dalla verifica a più agenti delle risorse del pacchetto e dei documenti: dieci correzioni.
- La cartella licenze dice la versione della release e GBUtils V198, con il commit esatto; si rifà prima di ogni release.
- La licenza di PortAudio, la libreria del suono degli effetti che sounddevice porta con sé, è nella cartella licenze, scaricata con il permesso di Gabriele.
- Il pacchetto non porta più due volte le librerie dei SID e della musica delle console: circa 5,6 MB in meno.
- Nel programma compilato, se mancano le librerie, il messaggio dice di reinstallare MeTeOra, e non di eseguire uno script che nel pacchetto non c'è.
- Un mpv-2.dll di un altro programma, nel PATH di Windows, non prende più il posto della libmpv di MeTeOra.
- Il manuale: la cartella _internal, con lib dentro, e dove sta il changelog nel programma compilato.
- Il manuale: X e Invio su un capitolo nella guida rapida, e le quattro eccezioni di Invio nella plancia.
- Il manuale: F2, nella guida rapida, scrive le novità delle versioni recenti.
- Il manuale: le lettere nella plancia e Maiuscolo con F12.
- Il README per chi scarica MeTeOra: installazione, requisiti, aggiornamenti e dati, il manuale online, e GBUtils per avviarlo dai sorgenti.

## [1.97.0] - 2026-10-05

- L'installatore, chiesto da Gabriele per la prima release: MeTeOra-Setup seguito dalla versione, fatto con Inno Setup 6 da setup_maker.py, accanto a MeTeOra.zip, che resta per l'aggiornamento automatico e come versione portatile. Installa per utente, senza amministratore, in AppData\Local\Programs\MeTeOra, perché MeTeOra scrive i dati accanto al programma e lì si aggiorna; mette MeTeOra nel menu Start, e sul desktop se lo chiedi.
- La disinstallazione toglie anche le associazioni dei formati di quell'installazione, e alla fine chiede se cancellare i dati: playlist, Preferiti, impostazioni, marker e copie, scelta di Gabriele; con No restano.
- MeTeOra aperto tiene un mutex che installazione e disinstallazione riconoscono, e chiedono di chiuderlo. Dopo un aggiornamento automatico MeTeOra corregge da sé la versione che App installate mostra.
- Il manuale ha il capitolo Installare MeTeOra, con i due file della release, l'avviso di SmartScreen al primo avvio, che cosa serve e come si disinstalla.

## [1.96.11] - 2026-10-05

Le correzioni della revisione a più agenti delle versioni da 1.94.0 a 1.96.0, chiesta da Gabriele, dieci in tutto, e una trovata dalla suite.
- All'uscita MeTeOra poteva restare appeso, di rado: l'ascolto delle altre copie, chiudendosi, si svegliava con una connessione che a volte aspettava per sempre una risposta. Ora apre e chiude la pipe e basta, e una prova ricrea apposta il caso.
- Fra file che non si suonano, per esempio su una cartella di rete staccata, MeTeOra si ferma quando nessuno dei brani che l'avanzamento può suonare è partito, e lo dice: vale con la ripetizione della lista e anche con la riproduzione casuale, dove prima il giro poteva non finire.
- Con la riproduzione casuale una volta per brano e la ripetizione della lista, il mazzo rimescolato non fa tornare subito l'ultimo brano suonato, come nel modello a giro.
- Se la ripetizione della lista si spegne negli ultimi secondi di un mazzo, quando la dissolvenza ha già preparato il giro nuovo, il giro nuovo si annulla.
- La sfumatura del timer non si chiude più fra un brano e l'altro: il brano seguente parte già attenuato, e quello che stava per partire quando il timer ferma tutto non parte.
- Un brano scelto mentre il timer sfuma, con la dissolvenza accesa: quello vecchio esce dal volume a cui era arrivato, senza tornare di colpo forte.
- Un numero sotto zero nella domanda del timer non toglie più il timer: è un errore, e il timer resta com'era.
- Mentre la domanda di Maiuscolo con S è aperta, la sfumatura e il tempo del timer aspettano, e Esc dice il timer di adesso.
- Il manuale e la console dicono che il ReplayGain fa salire un file registrato piano solo fin dove il suo picco lo permette.
- Il manuale: con vol, il filtro delle impostazioni mostra anche Volume uniforme (ReplayGain).
- Il changelog: la 1.95.0 e la 1.96.0 sono i punti f e g della tappa 12.

## [1.96.0] - 2026-10-04

- Il volume uniforme, tappa 12 g del piano: la voce Volume uniforme (ReplayGain) delle impostazioni, spenta di partenza come deciso da Gabriele, porta allo stesso volume i file con i tag ReplayGain, per brano o per album. La legge libmpv, e vale subito, anche per il brano in corso.

## [1.95.0] - 2026-10-04

- Il timer di spegnimento, tappa 12 f del piano: Maiuscolo con S, il tasto scelto da Gabriele, chiede fra quanti minuti fermare la riproduzione, da 1 a 600, oppure f per la fine del brano, o 0 per togliere il timer. Allo scadere la musica sfuma per venti secondi, sempre, anche con la dissolvenza spenta, e si ferma; alla fine del brano il seguente non parte. Tre suoni nuovi dalla collezione di GBUtils (V198).
- Mentre sfuma, V ferma subito, un brano scelto da chi ascolta torna al volume pieno, e Maiuscolo con S con 0 toglie la sfumatura. Il motore ha un'attenuazione sopra il volume e le dissolvenze, che non tocca il volume scelto.

## [1.94.0] - 2026-10-04

- La ripetizione, tappa 12 e del piano: Maiuscolo con V, il tasto scelto da Gabriele, la cambia a giro, del brano, della lista, spenta, ognuna con il suo suono dalla collezione di GBUtils (V198). Del brano, quello che finisce da solo ricomincia; della lista, dove non c'è altro si riparte dal primo, nella plancia dalla prima voce suonabile che si vede. Con la riproduzione casuale una volta per brano, la ripetizione della lista rimescola il mazzo finito. La ripetizione si ricorda alla riapertura ed è anche una voce delle impostazioni.
- Un brano che non si suona non si ripete, e fra file che non si suonano dal primo si riparte una volta sola: nessun giro senza fine.

## [1.93.0] - 2026-10-04

- I capitoli, tappa 12 e del piano: negli audiolibri e nei film che ne hanno, la virgola va al capitolo precedente e il punto al successivo, i tasti scelti da Gabriele, e la console dice quale, con il titolo e il tempo; la virgola, oltre i primi tre secondi di un capitolo, torna al suo inizio. Due suoni nuovi dalla collezione di GBUtils (V198).
- Nella plancia un file con i capitoli è un ramo, con dentro i capitoli e poi i marker: X, Invio o il menu su un capitolo suonano il file da lì. I capitoli si leggono dai tag di M4B, M4A, MP4 e MP3; quelli degli MKV li vede libmpv mentre il file suona. Lo schedario rilegge da sé le schede vecchie dei file lunghi di quei formati.

## [1.92.0] - 2026-10-04

- I file lunghi riprendono dal punto lasciato, tappa 12 e del piano: audiolibri, podcast e film più lunghi di dieci minuti, il limite scelto da Gabriele, ricordano dove li hai lasciati, e quando li suoni di nuovo riprendono da lì; la console lo dice, e X li fa ripartire da capo. Il limite è la voce Punto lasciato dei file lunghi delle impostazioni, e 0 spegne la ripresa. I punti stanno in MeTeOra - Posizioni.json, fino a mille, e entrano nelle copie dei dati.
- MeTeOra suona anche i file M4B, il formato degli audiolibri.

## [1.91.0] - 2026-10-04

- Aprire i file da Windows, tappa 12 d del piano: MeTeOra suona i file e le cartelle passati sulla riga di comando, aperti da Esplora risorse o trascinati sulla finestra; più file insieme suonano come una lista che non entra fra le playlist, una cartella sola con tutte le sue sottocartelle.
- MeTeOra resta uno solo: se è già aperto, la copia nuova gli passa i file, attraverso una pipe di Windows per l'utente, e si chiude; quello aperto torna in primo piano. I file aperti insieme da Esplora risorse arrivano tutti e fanno una lista sola.
- La voce Associazioni dei formati delle impostazioni, dal programma compilato: registra MeTeOra in Apri con per tutti i formati che suona e apre la pagina delle app predefinite di Windows, dove lo si sceglie come predefinito; oppure lo toglie, cancellando solo ciò che aveva scritto. Solo per l'utente, senza diritti di amministratore.

## [1.90.0] - 2026-10-04

- Le copie dei dati, tappa 12 c del piano: a ogni avvio, prima di leggerli, MeTeOra mette nella cartella copie, accanto ai dati, la versione di adesso delle playlist, dei marker e delle impostazioni, se è cambiata; restano le ultime tre, e il manuale spiega come tornare a una di loro. Una per sessione e non per salvataggio: le playlist si salvano a ogni modifica, e tre copie a pochi secondi l'una dall'altra non servirebbero.

## [1.89.0] - 2026-10-04

- Il registro degli errori, tappa 12 b del piano: ogni problema interno lascia il resoconto completo, con il punto del codice, nel file MeTeOra - Errori.log accanto ai dati; il file gira con una copia e i due insieme non superano i 10 MB (Gabriele). Dal programma compilato ci finisce anche quello che prima si perdeva, perché lì non c'è un terminale.
- I crash che Python non vede, come quelli dentro le librerie di Windows, lasciano la pila di tutti i fili in MeTeOra - Crash.log, con faulthandler. All'avvio dopo un crash la console lo dice, e il file diventa MeTeOra - Crash precedente.log, da mandare a chi sviluppa; un'uscita normale non lascia niente.

## [1.88.1] - 2026-10-04

- F2 scrive solo le novità delle versioni più recenti, a versioni intere, una cinquantina di righe: tutte erano troppe da scorrere (Gabriele). In fondo una riga dice dove leggere il changelog intero: il file CHANGELOG.md nella cartella di MeTeOra, e la sua pagina su GitHub.

## [1.88.0] - 2026-10-04

- La barra dei comandi per il mouse anche sopra il video, in finestra e a schermo intero, chiesta da Gabriele, con in più la linea del tempo, larga quasi quanto il video: un clic salta in quel punto, trascinando si salta dove si lascia, e la console lo dice come per W. Sotto, con il puntatore sulla linea, la barra scrive il tempo a cui si salterebbe.
- Prende il posto del cursore del tempo di prima, un cursore di Windows: al clic avanzava a passi invece di saltare, toglieva spazio al video quando compariva, e prendeva il fuoco quando lo si cliccava.
- Le due barre non si incontrano mai: ciascuna compare solo quando la sua finestra è attiva. La voce Barra dei comandi per il mouse delle impostazioni le spegne tutte e due.
- Dalla revisione prima della pubblicazione: un doppio clic sulla linea salta una volta sola; se il brano cambia mentre si trascina, il salto non si fa; dopo il rilascio la barra scrive il punto lasciato; chiudere MeTeOra mentre si trascina non fa più cadere wx; la barra del video guarda il mouse solo a video aperto.

## [1.87.0] - 2026-10-04

- La barra dei comandi per il mouse, chiesta da Gabriele per chi vede: compare in basso al centro quando il mouse si muove sopra MeTeOra, come nei lettori più diffusi, e sparisce dopo tre secondi di mouse fermo o quando il puntatore esce. Ha i pulsanti della riproduzione, del volume, della velocità e del tono, con i simboli dei font di Windows, e sotto scrive il nome e il tasto del pulsante indicato; ogni pulsante fa quello che fa il suo tasto.
- Senza nessun costo per chi usa lo screen reader: la barra è una finestrella che Windows non attiva mai e che non prende il fuoco, nemmeno al clic, non si raggiunge con Tab, non usa i suggerimenti di Windows, e nascosta per Windows non c'è. La voce Barra dei comandi per il mouse delle impostazioni, accesa di partenza, la spegne del tutto.
- Dalla revisione prima della pubblicazione: la barra compare solo con un movimento vero del mouse e mai sotto il puntatore, e un pulsante risponde solo al puntatore arrivato muovendosi, così il mouse che NVDA porta sul cruscotto non la fa comparire e il clic di NVDA non finisce su Muto; al ritorno in MeTeOra, dopo Alt con Tab o un dialogo, il mouse fermo non la mostra; sparisce con un menu aperto e mentre la finestra si sposta, e segue la finestra ridimensionata; la barra del titolo di MeTeOra non resta disegnata attiva; per NVDA si chiama Barra dei comandi per il mouse.

## [1.86.0] - 2026-10-04

- Maiuscolo con F12 spegne e riaccende i tasti rapidi a carattere, chiesto da Gabriele: spenti, lettere, cifre e segni, anche con il Maiuscolo, vanno alla plancia, che come ogni albero di Windows salta alla voce che comincia con ciò che scrivi, utile in un ramo grande. Restano i tasti funzione, Esc, Ctrl con la barra rovesciata, e nella plancia Backspace, Spazio, Invio e Canc.
- Due suoni nuovi per MeTeOra, presi dalla collezione di GBUtils (V197): due note che scendono quando i tasti si spengono, tre che salgono quando si riaccendono; la console lo dice, e il cruscotto, F7, dice per primo quando sono spenti. A ogni avvio sono accesi.
- Dalla revisione prima della pubblicazione: dopo la ricerca per iniziale la selezione segue il fuoco, come con le frecce, così Invio, Canc, X e gli altri agiscono sulla voce trovata e non su quella di prima; fuori dalla plancia, nella console, nel cruscotto o nel video, un carattere non fa suonare l'avviso di Windows ma dice, sempre sulla stessa riga, che i tasti rapidi sono spenti.

## [1.85.5] - 2026-10-04

- Collaudo di Gabriele: ogni cartella dell'Iliadbox diceva la rete non risponde, e Roma non si apriva, mentre Esplora risorse la leggeva. Bastava una sola cartella che non rispondesse, per esempio fra i backup, dove il Samba del router lascia appesa una lettura per una ventina di minuti ma risponde a tutte le altre, e i conti abbandonavano la condivisione intera fino ad Aggiorna, Video compreso. Ora la cartella che non risponde si salta da sola, senza rileggerla, e la condivisione si lascia perdere solo alla terza, come fa già la ricerca.
- Aprire un ramo di rete prova sempre a leggerlo, aspettando fino a otto secondi fra una voce e l'altra. Prima, se i conti avevano lasciato perdere la condivisione, il ramo non si apriva più; e una prova di tre secondi lo dava per spento, mentre la prima lettura dell'Iliadbox, misurata, ne chiede quasi tre. Se il ramo risponde, la condivisione torna viva, e i conti che aveva lasciato a metà si rifanno da soli.
- Le etichette dei conti incompleti dicono che è una cartella di rete a non rispondere, non la rete: (conto incompleto: una cartella di rete non risponde), oppure almeno 1200 file: una cartella di rete non risponde. E il conto di una cartella che ne contiene uno incompleto ora si dice incompleto anche lui: prima sembrava esatto.
- Dalla revisione prima della pubblicazione: un conto ancora in corso quando una cartella, o la condivisione, torna viva si rifà, invece di restare incompleto fino ad Aggiorna; Aggiorna su Questa rete riprova davvero le cartelle di rete che non rispondevano, come diceva il manuale, e Aggiorna su un ramo, se fa tornare viva la condivisione, rifà anche i conti delle altre sue cartelle; una cartella di rete con il conto incompleto resta nella plancia, per poterla riaprire; un ramo di rete che sbaglia subito, per esempio con il router che si riavvia, resta da riaprire invece di perdere la freccia; e una cartella che torna a rispondere non conta più fra le tre che fanno lasciar perdere la condivisione.
- Dal secondo giro di revisione: anche i conti in sottofondo trattano un errore di rete immediato come una cartella che tace, invece di tenerla per vuota e nasconderla; gli errori che fanno riprovare sono solo quelli della rete, e la console dice il testo di Windows; una lettura riuscita della plancia vale anche per i conti, e vince su un'attesa del contatore che scade dopo; Aggiorna su un computer della rete fa tornare vive le sue condivisioni, Aggiorna su Questo PC rifà anche il conto in corso, e Aggiorna su Questa rete riconta le unità di rete aperte in Questo PC; il cestino rifà i conti che la condivisione tornata viva aveva lasciato a metà; F11 su una cartella di rete aspetta otto secondi, come la plancia.

## [1.85.2] - 2026-10-04

- La cartella licenze è completa: ci sono anche i file di licenza delle 87 librerie chiuse dentro libmpv-2.dll, da FFmpeg e x264 a FreeType e libjpeg, molte BSD o MIT, che chiedono di riportare la loro nota con il programma compilato; e i testi dei pacchetti winrt e del banco FluidR3 GM. LEGGIMI.txt ha una riga per ognuna, SORGENTI.txt il suo repository.
- Li scarica strumenti/scarica_licenze.py, con il permesso di Gabriele: segue le dipendenze di mpv negli script della build fissata di libmpv e prende i file di licenza dal repository ufficiale di ogni libreria. raccogli_licenze.py li legge, e si ferma se sono di un'altra build.

## [1.85.1] - 2026-10-04

- Se libmpv non si carica, MeTeOra non si ferma più su un errore di Python: la finestra MeTeOra non può partire dice il motivo. Il caso tipico è vulkan-1.dll, che libmpv chiede per il video e che installano i driver della scheda video: su una macchina virtuale o con driver vecchi può mancare, e la finestra dice di aggiornare i driver o di installare il Vulkan Runtime (Gabriele).

## [1.85.0] - 2026-10-04

- Licenze e crediti, per la prima release: MeTeOra è GPL-3.0-or-later, la GNU General Public License versione 3 o, a scelta, successiva, come la libmpv che porta con sé (Gabriele). F3 ora dice il copyright, la licenza, la garanzia assente e dove sono i testi delle licenze e i sorgenti, e nomina la licenza di ogni componente.
- La cartella licenze, accanto all'eseguibile insieme al file LICENSE: LEGGIMI.txt elenca ogni componente con la versione esatta e la licenza, SORGENTI.txt dice dove trovarne il codice sorgente esatto, e ci sono i testi delle licenze. La fa strumenti/raccogli_licenze.py, che controlla anche che le DLL di lib siano proprio quelle dei pacchetti che nomina.
- Fra le sintesi non ci sono più ZDSR, Dolphin, System Access e PC-Talker: le loro DLL sono proprietarie, senza un permesso di ridistribuirle, e restano fuori dal pacchetto; Dolphin e System Access, poi, le hanno solo a 32 bit, che MeTeOra non può caricare. Il braille arriva con NVDA e JAWS. Chi aveva scelto una di quelle sintesi torna all'automatica.
- Il pacchetto non porta più la DLL a 32 bit di NVDA, le varianti di PortAudio che MeTeOra non usa, né cinque pacchetti Python tirati dentro da import facoltativi o di prova: psutil, chardet, cryptography, setuptools e tomli.
- strumenti/prepara_ambiente.py scarica la build 20260928 di libmpv, controllando l'impronta dell'archivio, e non più l'ultima: gli avvisi delle licenze nominano i sorgenti esatti di quella build.
- Nuovo capitolo del manuale, Licenze e crediti.

## [1.84.0] - 2026-10-04

- L'aggiornamento automatico, condizione di Gabriele per il primo rilascio: a ogni avvio del programma compilato MeTeOra controlla in sottofondo su GitHub se c'è una versione nuova, con l'auto updater di GBUtils, come Dadillo, Tornello e Terminal Beast. Dai sorgenti non controlla.
- Se c'è, si apre la finestra Aggiornamento di MeTeOra, con il fuoco sul testo: la versione nuova, quella che hai e le novità di tutte le versioni dalla tua alla nuova, prese da questo changelog, così chi ne salta qualcuna le legge tutte; senza il changelog valgono le note della release.
- Aggiorna adesso scarica la versione nuova, con l'avanzamento nella console, poi chiude MeTeOra salvando tutto, senza l'invito a offrire un caffè, e lo riapre aggiornato. Non adesso, Esc, Invio nel testo o due minuti senza risposta lo rimandano al prossimo avvio.
- Al primo avvio dopo un aggiornamento la console dice da quale versione a quale, e che F2 scrive le novità.
- zip_maker.py prepara l'archivio della release che l'aggiornamento scarica, senza i file dei dati, le console salvate, FluidSynth e i banchi dei MIDI.

## [1.83.3] - 2026-10-04

- Prova con file veri, scaricati dall'archivio dei campioni di FFmpeg: APE, TAK, Musepack SV7 e SV8, Speex, DSF e DFF si suonano, saltano e arrivano in fondo senza errori.
- La durata dei Musepack SV8 e dei DSF ora viene da mutagen: libmpv la stimava, più corta fino a un secondo e mezzo nei Musepack, e con la dissolvenza la fine del brano si perdeva; più lunga nei DSF, quanto pesano i loro tag.
- I tag dei TAK si leggono e si scrivono anche dalla finestra dei tag, e quelli dei DSF e DFF, che nessuno leggeva, anche nello schedario, quindi nel filtro e nella ricerca. Dei Speex si legge l'autore che speexenc scrive in AUTHOR.
- La voce di Windows, il ripiego senza screen reader, non si apriva sul PC di Gabriele: accessible_output2 legge l'elenco delle voci all'apertura, e l'elenco falliva. Ora la apre MeTeOra.
- La ricetta di PyInstaller, MeTeOra.spec, per il pacchetto a cartella della tappa 11: compilato, parte, apre la finestra e si chiude pulito; da congelati funzionano libmpv, i SID, il riconoscimento dei caratteri, il karaoke e la sintesi.

## [1.83.2] - 2026-10-04

- F10 lavora a fette come Maiuscolo con F10, chiesto da Gabriele: su un ramo con decine di migliaia di cartelle la finestra risponde durante l'apertura, e un tasto qualsiasi la ferma.
- Il suono d'inizio delle due aperture suona solo se l'apertura dura più di quattro decimi di secondo, e quello della fine aspetta che finisca: quasi sempre l'apertura è istantanea, e i due suoni si sarebbero sovrapposti (Gabriele).

## [1.83.1] - 2026-10-04

- Collaudo di Gabriele: Maiuscolo con F10 faceva partire una cacofonia di suoni e fermava MeTeOra, che andava chiuso a forza. Riprodotto con una copia dei suoi dati: ogni cartella vuota o illeggibile aperta suonava il suo suono, decine in pochi secondi; e i dischi interi caricavano decine di migliaia di cartelle, mentre ogni rinfresco della plancia risommava le durate di tutti i file di un disco per ogni cartella aperta, e la finestra restava ferma oltre un minuto.
- Maiuscolo con F10 ora lascia chiuso Questo PC, come Questa rete: Gabriele ci rinuncia. Apre i Preferiti, i Risultati e le playlist, fino a duemila rami e diecimila voci.
- Le aperture in blocco, anche F10 su una cartella, non suonano piu' una per una le cartelle vuote e quelle che non si leggono: alla fine la console dice quante erano.
- La plancia molto aperta non ferma piu' la finestra: i totali delle cartelle si sommano una volta e poi li aggiornano solo le durate nuove; i rinfreschi chiesti dal contatore e dallo schedario si accorpano, e fra uno e l'altro passa tre volte la durata dell'ultimo; si rifanno solo le etichette dei file con una scheda nuova; e mentre la finestra rinfresca, il contatore e lo schedario aspettano, perche' con il lucchetto di Python conteso lo stesso lavoro andava venti volte piu' piano. Sul banco, con i dati di Gabriele, la pausa piu' lunga e' scesa da oltre sessanta secondi a meno di uno e mezzo.
- I messaggi load_mid e load_pat che si vedevano nel prompt vengono dalla sonda che legge con libmpv le durate dei MIDI che FluidSynth non misura: sono innocui.

## [1.83.0] - 2026-10-04

- La barra braille a blocchi, tappa 10 punto g, chiesta da Gabriele per chi ha una barra corta: la voce Celle della barra braille divide sottotitoli e karaoke in blocchi lunghi al più quanto la barra, spezzati fra le parole, e i blocchi si mostrano uno dopo l'altro. Ognuno resta per la sua parte del tempo che resta al testo, in proporzione alla lunghezza, e mai meno della voce Tempo minimo di lettura in braille, di partenza 2000 millesimi; i testi che arrivano prima aspettano in fila, che si smaltisce nei silenzi o in pausa. Alla sintesi il testo arriva subito e intero. Con 0 celle, il valore di partenza, il testo resta intero, ma il tempo minimo vale anche per lui.
- La revisione prima della pubblicazione ha trovato otto difetti, corretti: un testo nuovo aspettava anche la parte di tempo del blocco mostrato, e un cartello lungo sovrapposto ai dialoghi fermava la barra per mezzo minuto, ora aspetta solo il minimo e il tempo di un testo vale al più quindici secondi; la fila non si svuotava ai salti, allo stop, ai brani nuovi, al cambio di traccia e di impostazioni; le passate degli impressi di un video potevano finire sul video caricato dopo; le righe del karaoke fatte di soli segni, come =====, si leggevano; il manuale prometteva la riga ridetta cambiando l'anticipo, e consigliava male il timeout di NVDA; e ora dice che ogni carattere conta una cella, come nel braille a otto punti.

## [1.82.0] - 2026-10-04

- Il testo del karaoke, tappa 10 punto e: i MIDI, con i kar, anche quelli che si chiamano mid, e il testo cantato, i file LRC accanto al brano o al video, anche con i tempi per parola, e i testi sincronizzati SYLT nei tag. Maiuscolo con F2 lo accende e lo spegne come i sottotitoli, e con i sottotitoli letti accesi arriva da solo; dopo un salto arriva subito la riga in corso.
- Tre voci nuove nelle impostazioni, con le decisioni di Gabriele: Testo del karaoke, per riga o per strofa dove il file le segna; Anticipo del karaoke, in millesimi, di partenza 0; Dove vanno sottotitoli e karaoke, alla sintesi e al braille, solo alla sintesi o solo al braille, che vale anche per i sottotitoli dei video. La voce Sintesi dei sottotitoli ora si chiama Sintesi di sottotitoli e karaoke.
- Sul banco dei 127 kar e dei 946 mid e midi di Gabriele: tutti i kar e 333 fra mid e midi hanno il testo, 26428 righe in tutto. Nei kar italiani vince il testo con le barre, perché il testo cantato degli stessi file spesso non va mai a capo o porta gli accordi; dove invece gli eventi di testo hanno solo gli accordi, vince il testo cantato. Il testo di 67 kar è nella codifica di Windows, di 59 senza accenti, e di uno, Sauver l'Amour di Balavoine, in quella di DOS, dove la a accentata diventava i puntini.
- Due sottotitoli uguali di fila, come un ritornello ripetuto o due No di seguito in un film, ora si dicono tutti e due: libmpv non li segnalava.
- Con NVDA, la sintesi dei sottotitoli buttava via l'uscita e la riapriva a ogni sottotitolo, perché accessible_output2 solleva un errore dopo aver detto il testo: ora voce e braille si chiamano uno per uno.
- libmpv non carica più da sé i file LRC accanto ai brani: li legge MeTeOra, con le strofe e senza i tempi per parola. Il testo arriva anche sui MIDI resi da FluidSynth, sui SID e sulla musica delle console, che libmpv apre come WAV: anche il testo veniva letto come WAV, e rifiutato.
- Il braille arriva con NVDA, JAWS e System Access; scegliendo il braille con un'altra sintesi, la console lo dice.
- La revisione prima della pubblicazione ha trovato 19 difetti, corretti. Fra gli altri: tre kar con gli accordi al posto del testo; dodici karaoke chiamati mid senza testo; gli apostrofi curvi che facevano scegliere la codifica di DOS; le righe lunghe tagliate a metà parola; la ripetizione dei sottotitoli uguali, che faceva dire 44 volte un cartello animato dei sottotitoli ASS, ora vale solo fra sottotitoli distanti almeno mezzo secondo; i LRC accanto ai video non più letti; le tracce del karaoke doppie ricaricando un brano o cambiando due volte un'impostazione; gli impressi scelti su un video che fermavano il karaoke.

## [1.81.0] - 2026-10-04

- Il filtro delle voci nella finestra delle impostazioni, chiesto da Gabriele: un campo da una riga subito prima della lista, che si raggiunge con Maiuscolo con Tab. Mentre si scrive restano solo le voci il cui nome contiene il testo, senza badare a maiuscole e accenti, come il filtro della plancia; Invio nel filtro torna alla lista, con la selezione sull'ultima voce scelta se è fra quelle mostrate, anche dopo un errore di battitura che l'aveva nascosta. Senza voci, una riga dice che nessuna contiene quel testo.
- La revisione prima della pubblicazione ha trovato tre difetti, corretti: il campo del filtro, creato fra le istruzioni e la lista, toglieva alla lista il nome che NVDA legge; un errore di battitura nel filtro faceva perdere la voce selezionata; l'intestazione del collaudo diceva ancora 1.80.0.

## [1.80.0] - 2026-10-04

- I sottotitoli fatti di immagini si leggono, con il riconoscimento dei caratteri di Windows, nella lingua della traccia o in italiano. Le tracce dei DVD e dei Blu-ray, VobSub e PGS, scelte con Maiuscolo con F2: a ogni sottotitolo nuovo MeTeOra lo fotografa e lo legge: a video spento il fotogramma si annerisce e basta una foto, a video acceso ne servono due, con e senza sottotitolo, e si legge la differenza; sul banco, 20 sottotitoli su 20 letti esatti, in 14 millesimi l'uno. Tappa 10, punto b.
- I sottotitoli impressi nel video, in fondo al giro di Maiuscolo con F2: letti al volo, guardando la fascia in basso un paio di volte al secondo, con circa mezzo secondo di ritardo; oppure, con la voce nuova Sottotitoli impressi delle impostazioni, letti prima con una passata a cinque volte la velocità normale, che salva accanto al video un file come Film.impressi.it.srt, usato come traccia le volte dopo, in tutti e due i modi. La scelta resta alla riapertura. Le scritte ferme, come i loghi, si scartano. Una passata che non trova niente non si rifà fino alla chiusura; se accanto al video non si può scrivere, non parte e lo dice; a passata finita, chi intanto ha scelto altro tiene la sua scelta. Sul banco, sottotitoli simulati letti esatti nove volte su dieci, gli altri con una lettera storta. Tappa 10, punto a, con le decisioni di Gabriele.
- Per leggere il fotogramma il video si decodifica anche spento, senza finestre, solo mentre serve.
- Due suoni originali per la passata, nella collezione di GBUtils V195. Servono i pacchetti winrt e Pillow, ora in requirements.txt; senza, la console dice che il riconoscimento non c'è.
- Prima della pubblicazione la revisione ha trovato e corretto 14 difetti. Fra gli altri: due letture insieme sullo stesso motore di Windows, che lo rifiuta, ora ogni filo ha il suo; il giro di Maiuscolo con F2 che si fermava sulla traccia della passata; la traccia a immagini scelta all'apertura che non si leggeva; le lingue di tre lettere come rum, il rumeno, prese per altre; un errore in una lettura, che ora si dice una volta sola e non la ferma.

## [1.79.0] - 2026-10-04

- Maiuscolo con F9 chiude tutta la plancia, e il fuoco va sulla voce di primo livello che conteneva quella su cui eri. Chiesto da Gabriele.
- Maiuscolo con F10 apre tutta la plancia, fino a duemila rami: i Preferiti, i Risultati, le playlist e Questo PC; Questa rete e le unità di rete restano chiuse. Lavora a pezzi, così la finestra risponde, con un suono all'inizio e uno alla fine, come la ricerca; un tasto qualsiasi la ferma. Maiuscolo con F10 non apre più il menu della voce, che si apre con Invio, il tasto Applicazioni e la barra spaziatrice. Chiesto da Gabriele.
- Tre suoni originali, nella collezione di GBUtils V194: la tripletta di F9 che continua a scendere, quella di F10 che continua a salire, e due note staccate per l'inizio dell'apertura.
- Il manuale spiega le differenze fra Backspace, Maiuscolo con Backspace, F9 e Maiuscolo con F9.

## [1.77.1] - 2026-10-04

- Il contatore delle cartelle legge la rete con la protezione della ricerca: quindici secondi al massimo senza che arrivi niente, poi la lettura si annulla in un filo a parte e il percorso si salta fino ad Aggiorna. Prima, aprendo la radice dell'Iliadbox in Questa rete, il contatore entrava nei backup, si piantava dopo circa 17 mila cartelle e restava fermo fino alla chiusura, e nessuna cartella, nemmeno dei dischi del PC, mostrava più i suoi conti. Un conto che ha saltato qualcosa lo dice l'etichetta, e la cartella non sparisce.
- Anche l'apertura di un ramo di rete legge con un tempo massimo, otto secondi, e un ramo di un percorso che si è già fermato dice subito che non risponde. Prima si controllava solo il primo livello di Questa rete, e una sottocartella poteva fermare la finestra.

## [1.77.0] - 2026-10-04

- F11 su un contenitore ne scrive i dettagli nella console, una informazione per riga, con un suono nuovo. Su una cartella: i file da suonare e quanto occupano, i tipi, la durata, il più lungo e il più corto, le sottocartelle dirette e in tutto, tutti i file con la dimensione, le date, il file cambiato per ultimo, gli attributi. Su un'unità prima lo spazio: capacità, libero e occupato con la percentuale, nome del volume, tipo e file system. Su Questo PC lo spazio di ogni unità e in tutto. Su una playlist, i Preferiti, i Risultati e i loro rami: brani, spazio sul disco, tipi, durata, saltati, mancanti sul disco, il filtro; sul ramo Playlist una riga per playlist. I conti si fanno in sottofondo, e un altro F11 interrompe quello di prima. Nei menu dei contenitori c'è anche la voce Leggi i dettagli. Chiesto da Gabriele.
- Dopo un file o una cartella mandati nel cestino, i conti delle cartelle che li contenevano, e di quelle che le contengono, si rifanno: risalendo, le etichette dicono il vero. Una cartella toccata così non sparisce più quando resta senza niente da suonare: dice (vuota), o (niente da suonare) se ha file d'altro tipo. Chiesto da Gabriele.
- Il suono dei dettagli è quello delle statistiche di meditimer, firmato anche da MeTeOra nella collezione di GBUtils V193.
- La revisione prima della pubblicazione ha trovato undici difetti, corretti: fra gli altri, la cartella cestinata faceva perdere i conti a quella che la conteneva; la voce del menu lavorava sulla voce col fuoco invece che su quella del menu; una cartella illeggibile si diceva vuota; i dettagli in ritardo portavano via il fuoco; un conto del contatore fatto mentre una cartella cambiava restava vecchio.

## [1.76.0] - 2026-10-04

- Maiuscolo con Canc su una cartella vuota la manda nel cestino, dopo la domanda con No predefinito. Vuota vuol dire senza file nemmeno nelle sottocartelle, a parte quelli di servizio come desktop.ini e Thumbs.db; una cartella con dei file, anche che MeTeOra non suona, resta, e la console lo dice. Le unità e i percorsi di Questa rete non si toccano. Chiesto da Gabriele.
- In rete e sulle chiavette Windows non ha il cestino, e Maiuscolo con Canc cancellava per sempre dicendo che il file era nel cestino: ora la domanda dice Cancellare per sempre, e la console che il file è cancellato per sempre, anche con più file selezionati.

## [1.75.0] - 2026-10-04

- All'uscita, una volta su cinque, per ultimo, l'invito a offrire un caffè, come in Tornello: il testo di Donazione di GBUtils, con il suo suono, e i pulsanti Dona con PayPal, che apre PayPal nel browser, e Chiudi, il predefinito; Invio nel testo ed Esc chiudono. Un guasto dell'invito non impedisce l'uscita. Chiesto da Gabriele.
- Nelle impostazioni, l'ultima voce Dona per questo progetto apre l'invito sempre; con Dona con PayPal la console ringrazia.
- Il suono dell'invito è quello di Tornello e Terminal Beast, e nella collezione di GBUtils V192 lo firma anche MeTeOra.

## [1.74.0] - 2026-10-04

- Con la riproduzione casuale accesa B sceglie a caso, con lo stesso modello e lo stesso mazzo del passaggio automatico, e Z torna ai brani suonati prima, uno alla volta, come in Winamp. Dopo Z, B e la fine di un brano ripercorrono in avanti la stessa strada prima di scegliere di nuovo a caso; un brano scelto con X, N, J, K o le cifre va in fondo alla strada. Al primo brano della strada Z lo dice, e con il mazzo finito B lo dice e ricomincia il giro. Chiesto da Gabriele, che prima aveva voluto il caso solo a fine brano.

## [1.73.0] - 2026-10-04

- Ctrl con la barra rovesciata cerca anche in rete, per ultima, dopo le playlist e i dischi del PC: nelle unità di rete con la lettera e nei percorsi aggiunti a mano in Questa rete, senza cercare due volte la stessa cartella. Le condivisioni intere salvate in Windows no: si cercano con la barra rovesciata sul loro ramo. Chiesto da Gabriele, che ha scelto così dopo il banco sul router.
- In rete una cartella ha quindici secondi per far arrivare qualcosa, anche con la barra rovesciata su un ramo di rete: una cartella grande che arriva a pezzi non scade. Una lettura rimasta appesa si annulla, con la funzione di Windows fatta apposta, e la cartella si salta; se tace il percorso stesso, o tacciono tre sue cartelle, o il server risponde subito con un errore, si salta tutto il percorso. Alla fine la console dice quali percorsi e quante cartelle non hanno risposto, e lo schedario non legge i file dei percorsi muti, che lo terrebbero fermo. Ferma la ricerca vale subito anche mentre la rete tace. Il banco sul disco dell'Iliadbox, percorso tutto in rete: mille cartelle al secondo, ma dopo circa 17 mila il Samba lascia appesa una lettura per una ventina di minuti, e l'annullamento stesso resta fermo, quindi parte in un filo a parte.
- Nei Risultati, una condivisione di rete salvata in Windows prende il nome che ha in Questa rete.
- La barra rovesciata su Questa rete non cerca due volte la stessa cartella, nemmeno scritta con maiuscole diverse o dentro un altro percorso. Le unità di rete con la lettera si trovano nel filo della ricerca, senza chiedere il nome del volume, che su un server fermo farebbe aspettare l'interfaccia.

## [1.72.0] - 2026-10-04

- Il manuale è in HTML, manuale.html, e si naviga per titoli: un capitolo per argomento, come la finestra, i Preferiti, le playlist, Questo PC, la rete, la ricerca e il filtro, la riproduzione, i marker, i tag, il video, il Commodore 64, l'Amiga, la musica delle console, i MIDI e le impostazioni, ognuno con il concetto, i tasti e degli esempi. Chiesto da Gabriele.
- Il primo capitolo è la guida rapida: tutti i tasti divisi per aree, una riga per tasto con una spiegazione breve; poi i comandi della ricerca e del filtro, con quelli della ricerca nella console e nei marcatori; poi i codici RGB dei colori delle impostazioni.
- F1 apre il manuale nel browser predefinito, e la console lo dice; se il file manca o non si apre, lo dice con il suono dell'errore. Prima lo scriveva nella console.
- F12 scrive nella console la guida rapida, una riga per titolo e per voce, e ci porta il fuoco sulla prima riga: un tasto che non ricordi si trova scorrendo. Prima scriveva solo la sezione I tasti.
- Il cruscotto segue i menu veri: l'unità e la cartella hanno anche Riproduci, Aggiungi alla playlist e Aggiorna; il brano Togli dalla playlist, Aggiungi ai preferiti e Manda nel cestino; il file Aggiungi ai preferiti e Manda nel cestino; il sottobrano Aggiungi ai preferiti; un ramo dei Risultati Salva come playlist; le playlist e i Preferiti Togli il filtro, quando c'è. Leggi i tag e Tag valgono solo per i formati che li hanno.
- Il cruscotto chiama i tasti come il manuale, Inizio invece di Home e Maiuscolo con M invece di Maiuscolo+M; dice che F8 porta anche il fuoco, che X fa ripartire da capo il brano che suona già, che la barra rovesciata da Apri file e Impostazioni cerca in tutto MeTeOra e Nuova ricerca dei Risultati pure; con il fuoco spostato da Ctrl elenca tutti i comandi che agiscono sulla voce selezionata e quelli che partono dalla voce col fuoco.
- Le prove automatiche non aprono mai il browser: il comando che apre i file è sostituito per tutte.

## [1.71.0] - 2026-10-03

- La barra rovesciata cerca nel ramo della plancia in cui sei, sottocartelle comprese: una cartella, un'unità, una playlist, i Preferiti o i Risultati; su Questo PC tutti i dischi, sul ramo Playlist tutte le playlist, su Questa rete i suoi percorsi. Così cercare in una cartella, per esempio nei giochi Amiga, è molto più veloce. Ctrl con la barra rovesciata cerca in tutto MeTeOra, come prima la barra da sola. Chiesto da Gabriele.

## [1.70.0] - 2026-10-03

- I tag dei WAV comprendono il blocco INFO, quello di Esplora risorse: MeTeOra lo legge, con i tag comuni presi da lì quando ID3 non li ha, e scrive titolo, artista, album, anno, genere, commento e traccia sia in ID3 sia nel blocco INFO; gli altri campi, come Copyright e Programma, si leggono e si modificano nel blocco INFO. Il filtro e la ricerca li trovano. Un WAV con la struttura irregolare, come una registrazione interrotta, non si tocca, e la console lo dice. Chiesto da Gabriele.

## [1.69.0] - 2026-10-03

- F11 scrive nella console i tag del brano o del file selezionato: i dieci comuni, anche vuoti, e gli altri che il file ha. C'è anche la voce Leggi i tag nel menu (tappa 10, chiesto da Gabriele).
- Il sottomenu Tag del menu, o Maiuscolo con F11, modifica i tag uno alla volta: Invio su un tag chiede il valore nuovo e lo scrive nel file, un campo vuoto lo cancella. Con più file selezionati il valore va in tutti, e dove sono diversi la voce lo dice; svuotare un tag con valori diversi chiede conferma. Un tag con più valori resta diviso; i testi su più righe e le copertine si leggono soltanto. Vale per MP3, WAV, AIFF, TTA, FLAC, OGG, Opus, M4A, MP4, WMA, WMV, APE, WavPack e Musepack.
- Il filtro e la ricerca trovano anche i tag dei file WAV, AIFF, WMA e TTA.

## [1.67.4] - 2026-10-03

- Nel menu dei brani e dei file c'è Rinomina file: cambia il nome del file sul disco, e l'estensione resta. I sottotitoli accanto con lo stesso nome lo seguono, come la lista m3u della musica delle console; playlist, Preferiti, marker e durate passano al nome nuovo. Un brano che suona continua a suonare. Chiesto da Gabriele.
- La ricerca dei banchi dei MIDI propone solo i banchi General MIDI, con tutti i 128 strumenti e la batteria: i banchi di uno strumento solo, come i pianoforti o gli esempi di Csound, suonerebbero un MIDI con strumenti sbagliati o mancanti. Un banco scritto a mano che non è General MIDI si può usare lo stesso, e la console lo dice.
- La ricerca dei banchi salta la cartella dei file temporanei di Windows, dove c'erano i banchi finti delle prove automatiche di MeTeOra.
- Le dimensioni dei banchi sotto i 10 MB si scrivono con un decimale: prima un banco piccolo diceva 0 MB.
- Le prove automatiche cancellano le loro cartelle temporanee quando riescono.

## [1.66.36] - 2026-10-03

Le rifiniture di accessibilità della tappa 9, dopo una verifica dei requisiti del piano.

- Un tasto senza comando, come Maiuscolo+A o l'apostrofo, lo dice con un suono, e nella plancia il fuoco non salta più sulla voce che comincia con quella lettera.
- Esc in un campo, o No a una domanda, scrive cosa non è cambiato, con un suono nuovo dell'annullamento: prima molti comandi, come Rinomina, W, Maiuscolo con M, Q, E ed L, Apri file e la ricerca nella console, uscivano muti, e altri scrivevano senza suono.
- Le domande con Sì e No si chiudono con Esc, che vale No; le lettere S e N rispondono subito.
- Spazio e Applicazioni su un comando, come Nuova playlist, dicono che non ha un menu; Invio nella console senza una ricerca lo dice.
- La finestra del video non ruba più il fuoco a un campo o a una finestra aperta: aspetta che si chiudano. Alla riapertura di MeTeOra un video ripreso in pausa apre la sua finestra con X, e la plancia tiene il fuoco. Chiudendo il video, il fuoco torna dov'era solo se il video lo aveva.
- Esc nella finestra del video ha un suono e una riga; a schermo intero ha quelli di Maiuscolo con F5; il salto con la barra del tempo ha quelli di W.
- Il fuoco su un sottobrano o su un marker resta lì quando la plancia si rifà, per esempio dopo F4; durante una ricerca la voce Mostra altri risultati non sparisce più da sotto il fuoco.
- Un file delle impostazioni che non si legge non si sovrascrive più con i valori predefiniti: MeTeOra lo dice e salva accanto, con .nuovo. Se all'uscita qualcosa non si salva, lo dice una finestra prima di chiudere. Gli errori all'avvio hanno il loro suono.
- Due suoni non partono più nello stesso istante, per esempio l'avvio e la ripresa, o l'errore e la domanda che riapre il campo: il secondo aspetta il primo, e la domanda non suona più se intanto hai già chiuso il campo. Dopo un brano che non si suona, il seguente parte finito il suono dell'errore, e V intanto lo ferma.
- Suoni giusti: eliminare playlist con Canc, creare una playlist con dei brani, Aggiorna, F8, la fine dello scaricamento di FluidR3, la domanda prima di Rinomina, Apri file, Esporta e Importa marcatori.
- Frasi più chiare: niente punto interrogativo quando la durata non si sa, il singolare con un solo brano, secondo o risultato, il nome della voce senza conti in Backspace, F9, F10 e Aggiorna, "più e meno volume" nel cruscotto, la sintesi dei sottotitoli, il punto B del loop anche sullo stesso brano.
- Maiuscolo con M legge il passo come le impostazioni: fuori dai limiti va al limite, e lo dice.
- Il cruscotto dice quando il fuoco è su una voce diversa da quella su cui agiscono Canc, X, F4 e il menu, e su un percorso di rete aggiunto a mano dice come toglierlo; parla anche dei file delle console con più brani.
- F12 trova nella sezione dei tasti anche Canc sui percorsi di rete, X sui marker ed Esc nella finestra del video. F3 nomina FluidSynth, libgme e accessible_output2. Se il manuale o le novità non si leggono, F1, F2 e F12 lo dicono con il suono dell'errore.

## [1.66.0] - 2026-10-03

- MeTeOra suona la musica delle console con libgme: NES, Super Nintendo, Game Boy, Sega, ZX Spectrum, PC Engine, MSX e Atari. Come i SID, i brani di un file diventano sottobrani nella plancia, con il loro titolo quando il file lo dice; il filtro ha la famiglia k=chip, e r conta anche i loro sottobrani (tappa 8).
- Un brano delle console che gira in tondo sfuma alla durata scritta nel file, o dopo due giri del ritornello; un file m3u accanto, con lo stesso nome, ordina i brani, li nomina e ne dice le durate.

## [1.65.0] - 2026-10-03

- I MIDI suonano con FluidSynth e un banco di suoni General MIDI: ogni strumento ha il suo suono, invece di uno solo per tutti. La prima volta MeTeOra chiede se procedere, scarica FluidSynth, cerca nei dischi i banchi che hai già e te li propone; se non ce ne sono, propone di scaricare FluidR3 GM. Il banco si cambia nelle impostazioni, con la voce nuova Banco dei suoni MIDI. Chiesto da Gabriele (issue 16, tappa 8).
- I MIDI hanno nella plancia la durata giusta, letta dalla loro mappa dei tempi.
- MeTeOra riconosce tutti i moduli dei tracker che libopenmpt sa suonare, compresi i formati dell'Amiga come OKT, MED, SFX, STK, DIGI e Future Composer; anche il filtro k=tracker li conta tutti.

## [1.64.0] - 2026-10-03

- Questa rete, un ramo nuovo della plancia accanto a Questo PC: i percorsi di rete salvati in Windows, come il disco della iliadbox, ciascuno con il suo nome; i percorsi che aggiungi con il comando Aggiungi un percorso di rete, ricordati e da togliere con Canc; e il ramo Computer della rete, che cerca in disparte i computer della rete e le loro cartelle condivise. Le cartelle di rete si aprono e si suonano come quelle di Questo PC, e una cartella che non risponde non blocca più MeTeOra: dopo pochi secondi la console lo dice. Chiesto da Gabriele.

## [1.63.0] - 2026-10-03

- Il video, tappa 7. Maiuscolo con F1 accende e spegne il video: acceso, quando parte un brano con il video si apre la sua finestra, sopra MeTeOra e grande come lei, che chi guarda può spostare, ridimensionare e mettere a schermo intero; allo stop sparisce e MeTeOra torna davanti. Spento, dei video si sente solo l'audio, come finora. Nella finestra del video tutti i tasti di MeTeOra funzionano, ed Esc toglie lo schermo intero o nasconde la finestra per il brano in corso; per chi vede c'è una barra del tempo che compare con il mouse sul bordo inferiore.
- Maiuscolo con F2: i sottotitoli letti, a giro, spenti e poi le tracce. Vanno alla sintesi scelta nelle impostazioni, uno screen reader o la voce di Windows, e nella console, anche con il video spento; MeTeOra prende anche il file dei sottotitoli accanto al video.
- Maiuscolo con F3 sceglie a giro la traccia audio, Maiuscolo con F5 mette il video a schermo intero, Maiuscolo con F6 cambia a giro il rapporto dell'immagine. Apostrofo e ì, tenuti finora per la traccia audio, sono liberi.
- Tre voci nuove nelle impostazioni: Video, Sottotitoli letti e Sintesi dei sottotitoli. Video e sottotitoli si ricordano alla riapertura.
- I suoni del video sono originali, nella collezione di GBUtils V186. Deciso con Gabriele nel discorso sulla GUI del 3 ottobre 2026.

## [1.62.4] - 2026-10-02

- I brani Matroska audio (mka), AU e CAF, e i moduli dei tracker, nella plancia non avevano la durata: la libreria che legge le durate non li conosce. Ora la chiede a libmpv, muta, in disparte. Le schede già salvate senza durata si rileggono.
- Gli AAC grezzi, i file .aac senza contenitore, avevano una durata sbagliata, anche di molto: il formato non la scrive, e la si stimava dal bitrate. Ora la si conta, fotogramma per fotogramma, ed è esatta. Durante l'ascolto però mpv usa ancora la sua stima: la durata detta da W e il momento della dissolvenza su questi file possono sbagliare.
- Le due correzioni vengono dal collaudo sistematico dei formati della tappa 6: 19 estensioni, con i file di prova fatti al momento, ciascuna aperta, misurata, attraversata con un salto e portata alla fine.

## [1.62.2] - 2026-10-02

- Con la dissolvenza accesa, X da capo e i marker su un SID non lo rigenerano più dall'inizio: il SID che entra usa la musica già generata per quello che esce. Prima, un marker lontano dall'inizio faceva sfumare il brano verso qualche secondo di silenzio.

## [1.62.1] - 2026-10-02

- Fermato un SID, la musica già generata restava in memoria finché quel lettore non apriva un altro brano: per un SID lungo, decine di megabyte. Ora si libera anche allo stop. Il difetto era nato nella 1.62.0.

## [1.62.0] - 2026-10-02

- Dopo un salto in avanti in un SID appena partito, con E, W o i marker, la console dice quanto c'è da aspettare, per esempio Il SID si prepara fino a 2:48: circa 9 secondi. Un SID si genera dall'inizio, più in fretta del tempo reale ma non subito, e fino al punto d'arrivo prima c'era solo silenzio. La riga compare da un secondo e mezzo d'attesa in su; dopo una decina di secondi d'ascolto, di solito, tutto il brano è già pronto e i salti sono immediati.

## [1.61.1] - 2026-10-02

- I SID partono prima: dal tasto alla musica passavano circa 230 millesimi di secondo, quasi 400 per il primo SID dopo l'avvio; ora circa 80. MeTeOra non fa più analizzare a mpv i primi secondi del brano, che andavano generati prima di partire, e prepara il motore dei SID appena si apre. È il primo passo della tappa 5.

## [1.61.0] - 2026-10-02

- La riproduzione casuale ha tre modelli, da scegliere fra le impostazioni con la voce Modello della riproduzione casuale: casualità totale, come finora, con un brano qualsiasi ogni volta; una volta per brano, poi si ferma; una volta per brano, poi ricomincia, che è il modello di partenza. Con il mazzo ogni brano suona una volta prima che si ricominci, anche quello scelto da te; finito il mazzo, la riproduzione si ferma e la console lo dice, oppure si rimescola e si continua senza ripetere subito l'ultimo brano. Maiuscolo con N, accendendo, dice il modello. Chiesto da Gabriele al collaudo.

## [1.60.1] - 2026-10-02

- O abbassa la banda dell'equalizzatore e P la alza, come A e D per la velocità e F e H per il tono: a sinistra si scende, a destra si sale. Il suono segue, perché dice il guadagno. Dal collaudo di Gabriele.

## [1.60.0] - 2026-10-02

- W accetta anche un tempo contato dalla fine, con il meno davanti: -12 va a dodici secondi dalla fine, -1:30 a un minuto e mezzo dalla fine. Comodo per sentire la dissolvenza senza fare il conto. Chiesto da Gabriele al collaudo.

## [1.59.2] - 2026-10-02

- I decimali si scrivono con il punto in tutta MeTeOra, come avevamo deciso: la velocità, per esempio 1.05, la durata della dissolvenza, per esempio 2.5 secondi, le latenze delle schede audio, gli esempi dei campi e delle frasi d'errore, l'esempio delle dimensioni nel filtro e il manuale. Dalla tappa 4 alcuni usavano la virgola. Scrivendo, la virgola si accetta ancora. Dal collaudo di Gabriele.
- Il manuale, fra le voci delle impostazioni, ha anche la Riproduzione casuale.

## [1.59.0] - 2026-10-02

- Maiuscolo con N accende e spegne la riproduzione casuale. Accesa, quando un brano finisce da solo il seguente si sceglie a caso fra quelli che l'avanzamento automatico potrebbe suonare: le voci che si vedono nella plancia, oppure la lista, il loop o la selezione da cui si suona. Con la dissolvenza il brano scelto è quello che entra sfumando. Z, B e gli altri tasti restano come sono, e MeTeOra ricorda la scelta alla riapertura; c'è anche nelle impostazioni. I suoni sono due avvisi del loop di prima, nella collezione di GBUtils V185. Chiesto da Gabriele nella issue 17.

## [1.58.4] - 2026-10-02

- Con la dissolvenza accesa, la pausa, lo stop e il brano che esce da una dissolvenza fra due brani finivano con un piccolo taglio: la voce non arrivava a zero, ma si fermava a circa un settimo, l'ultimo gradino della discesa. Adesso scende fino al silenzio, e il brano si ferma un istante dopo. Trovato da una prova che falliva ogni tanto.
- O e P suonano un'ottava più su: il fa di riferimento è il fa 4, e la nota del guadagno sta fra un'ottava e mezza sotto e un'ottava e mezza sopra. A -12 dB scendeva sotto i 62 Hz e si sentiva appena. Dal collaudo di Gabriele.
- Le note di O e P cominciano e finiscono senza schiocchi: hanno un attacco e un rilascio di pochi millesimi di secondo, dove prima l'onda triangolare partiva di colpo dal suo picco. Dal collaudo di Gabriele.

## [1.58.1] - 2026-10-02

- F abbassa il tono e H lo alza, come A e D per la velocità: a sinistra si scende, a destra si sale. Anche i suoni seguono. Dal collaudo di Gabriele.

## [1.58.0] - 2026-10-02

- Con la dissolvenza accesa sfumano anche lo stop, la pausa e la ripresa, X da capo e i salti ai marker con R, Y e Maiuscolo con le cifre. Lo stop fa spegnere il brano piano mentre MeTeOra è già pronta a suonarne un altro; la pausa arriva quando la voce è scesa, e la ripresa riparte dal silenzio e risale; X da capo e i marker fanno incrociare il punto di partenza e quello d'arrivo dello stesso brano. Chiesto da Gabriele al collaudo.
- I suoni di U, I, O e P si fanno al volo e dicono a orecchio quello che stai facendo: U e I suonano un fa di riferimento e poi una nota della scala, da do a si, una per banda; O e P lo stesso fa e poi una nota tanto più su o più giù quanto più la banda è alzata o abbassata, su tre ottave. Chiesto da Gabriele.
- Il loop si fa tutto con Maiuscolo con X, a giro: senza loop mette il punto A, con il punto A mette il punto B, anche sullo stesso brano, che allora si ripete da solo, e con A e B toglie il loop. Maiuscolo con C resta libero. I suoni del loop sono i soffi che prima avevano U, I, O e P, nella collezione di GBUtils V184. Chiesto da Gabriele.

## [1.55.2] - 2026-10-02

- Un brano finito proprio nell'istante in cui ne partiva un altro poteva far saltare il brano appena partito: la fine del vecchio veniva presa per quella del nuovo, e MeTeOra passava al seguente. Era una coincidenza rara, vista nel codice e mai sentita.

## [1.55.1] - 2026-10-02

- A ogni passaggio automatico da un brano all'altro la finestra si fermava per circa mezzo secondo, il tempo in cui il brano vecchio finiva di uscire dalla scheda audio, e i tasti premuti in quel momento aspettavano. Ora i comandi al motore partono senza aspettare, e la finestra resta pronta.

## [1.55.0] - 2026-10-02

- Velocità: A rallenta e D accelera la riproduzione a passi di 0,05, da 0,5 a 2; S torna alla velocità normale. Il tono non cambia, anche sui SID.
- Tono: F lo alza e H lo abbassa di un semitono, fino a dodici sopra o sotto; G lo riporta al normale. La velocità non cambia.
- Equalizzatore a sette bande, da 60 a 12000 Hz: U e I scelgono la banda, O e P la alzano e la abbassano di un dB, da -12 a +12, È la azzera e Maiuscolo con È le azzera tutte. Le bande seguono il tono, e contro la saturazione il volume scende da solo quanto la banda più alzata: con una sola banda alzata il suono non satura, mentre con più bande vicine alzate, o tutte, la risposta sale fino a circa 5,6 dB oltre, e dal volume 80 o 90 in su conviene abbassare il volume. I guadagni restano dopo i salti nel brano, da un brano all'altro e quando Windows cambia la scheda audio predefinita.
- Dissolvenza incrociata: L la accende e la spegne, Maiuscolo con L ne chiede la durata, da mezzo secondo a 15 secondi, 4 se non la cambi. Il brano che finisce sfuma mentre il seguente entra, a potenza costante, a ogni cambio di brano, da solo o con i tasti, compreso il ritorno al punto A del loop; con un brano corto la dissolvenza si accorcia. Il seguente si prepara poco prima, e se intanto la plancia cambia, quando la dissolvenza comincia MeTeOra ricontrolla e suona quello giusto; se davanti non c'è più niente, il brano in corso arriva in fondo. In pausa la dissolvenza aspetta la ripresa.
- Velocità, tono, equalizzatore e dissolvenza si ricordano fra un avvio e l'altro e valgono per tutti i brani; all'avvio la console dice velocità e tono se non sono quelli normali. Le impostazioni hanno quattro voci nuove, dopo Salto avanti di E: Velocità, Tono, Equalizzatore e Dissolvenza. Le righe della console di questi tasti sono brevi e si riscrivono a ogni pressione, come quella del volume.
- Ogni tasto nuovo ha il suo suono, anche ai limiti: diciannove suoni nuovi, nella collezione di GBUtils V183. Issue 15, tappa 4.

## [1.51.3] - 2026-10-01

- X ha il suo suono: era muto, perché il volume del suo preset, Rapida_salita-sin_des, era scritto come testo, che Acusticator legge come volume assoluto zero mentre Acu_Maker lo legge come scarto dalla base, e così lo sentivi solo lì. Corretto nella collezione di GBUtils V182; la differenza fra le due letture resta da decidere nella issue 47 di GBUtils.

## [1.51.2] - 2026-10-01

- Maiuscolo con Q ed E, e W, accettano solo cifre, punto, virgola e due punti: prima passavano anche scritture come inf o 1e5, e con inf il salto diventava infinito.
- Un file delle impostazioni che contiene un JSON ma non delle impostazioni, per esempio una lista, non ferma più l'avvio.

## [1.51.0] - 2026-10-01

- La finestra delle impostazioni, dalla voce Impostazioni della plancia: una lista con una riga per voce, il nome e il valore di adesso. Invio su una voce apre un campo come quello del filtro, con le spiegazioni, i limiti e qualche esempio nelle righe col dollaro e il valore di adesso già selezionato nell'ultima riga. Un numero oltre i limiti si porta al limite, e la console lo dice; un testo che non si capisce riapre il campo con la spiegazione in testa. Ogni valore vale subito e si salva subito. Ci sono il volume della musica, il passo del volume, il volume degli effetti in percentuale, i salti di Q ed E, l'inseguimento della plancia e le righe della console, che si tolgono subito se il numero scende. Anche nel file delle impostazioni i valori fuori dai limiti, come un passo del volume a zero o un salto negativo scritti a mano, prendono il valore di partenza invece di arrivare al programma. La finestra, i suoi campi e le sue azioni hanno undici suoni nuovi, nella collezione di GBUtils. Issue 14, tappa 3.
- Dimensioni dei caratteri: plancia, console e cruscotto hanno ciascuna il suo carattere, da 6 a 72 punti, o tutte e tre lo stesso con un numero solo; il cruscotto cambia altezza con il suo carattere, per tenere cinque righe, ma di solito non occupa più di un terzo della finestra, così con caratteri molto grandi plancia e console restano visibili e il cruscotto scorre; due righe le tiene sempre, anche oltre il terzo in una finestra bassa. Il campo vuoto torna al carattere di Windows.
- Colori dei caratteri: per ogni area la sua lettera e tre percentuali di rosso, verde e blu, come p31.31.31, un bel grigio scuro; la lettera da sola torna ai colori di Windows.
- Colori dello sfondo, scritti come quelli dei caratteri.
- La finestra dei marcatori, dalla voce Marcatori: tutti i marker in una lista, uno per riga, con cartella, file, nome e tempo, raggruppati per cartella e per file, con la selezione multipla di Esplora risorse. La barra rovesciata cerca, con tre suoni suoi per il testo trovato, trovato ripartendo dalla cima e non trovato; Invio rinomina, Canc elimina, Cancella tutto li toglie tutti dopo una conferma. Esporta selezionati scrive i marker scelti in un file, con i nomi e le durate dei file ma senza i percorsi, perché altrove gli stessi file stanno in altre cartelle.
- Importa marcatori: i marker esportati da un'altra copia di MeTeOra arrivano su ogni copia degli stessi file, riconosciuti dal nome e dalla durata; quelli che ci sono già restano come sono, e la console dice quanti ne sono arrivati. Un file rovinato, per esempio con un tempo impossibile, di oltre trecento anni, non si importa, e la console dice perché.
- Salva console: tutta la console in un file di testo nella cartella del programma, con la versione, la data e l'ora nel nome, per esempio MeTeOra-V1_51_3-2026_10_01-15_42.txt.
- Scheda audio: una sola per la musica e per gli effetti, scelta da una lista in ordine di latenza, con in cima la scelta automatica, la più pronta fra quelle che portano alla scheda che Windows usa già. ASIO c'è, con l'avviso che può zittire NVDA. Se gli effetti non aprono la scheda scelta si torna all'automatica, e se la musica non la ritrova, per esempio con ASIO, suona sulla scheda di Windows: la console dice l'una e l'altra cosa. La prova dell'apertura vale anche con gli effetti a volume zero. Se all'avvio la scheda scelta non c'è, o c'è ma gli effetti non la aprono, per esempio perché un altro programma la tiene tutta per sé, suona l'automatica, e la scelta resta per quando la scheda torna; se non si apre, suona anche l'errore.

## [1.43.2] - 2026-10-01

- X su un marker fa come sul suo brano: lo suona dall'inizio, o se è il brano in corso lo riprende dalla pausa o lo fa ripartire da capo. Prima ripartiva dal marker, e dopo R o Y, che portano il fuoco sul marker, X non tornava più all'inizio del brano. Per suonare da un marker restano R, Y, Maiuscolo con le cifre e Vai al marker nel menu. Dal collaudo di Gabriele.
- Il beep dei livelli aspetta che finisca il suono del comando, invece di sovrapporsi, come accadeva con Backspace; se intanto un altro tasto cambia di nuovo livello, suona solo il beep dell'ultimo, e se il fuoco lascia la plancia, per esempio per un dialogo, tace. Dal collaudo di Gabriele.
- Ogni suono che MeTeOra prende dalla collezione di GBUtils porta la sua firma: se non ha meteora nel nome, la descrizione finisce con Usato da e il nome di MeTeOra, così Gabriele lo ritrova in Acu_Maker. Una prova automatica lo controlla. Le firme, per tutte le app, sono nella collezione di GBUtils V179.

## [1.43.0] - 2026-10-01

- Maiuscolo con Backspace risale di colpo al ramo antenato della plancia, cioè all'unità in Questo PC o alla playlist nel ramo Playlist, o ai Preferiti per i loro brani, e chiude i rami aperti dentro di lui: l'antenato resta aperto, così si scende subito in un ramo fratello. Ha un suono nuovo, meteora_risali_all_antenato, un salto d'ottava di onda triangolare, nella collezione di GBUtils V179. Prima scendeva fino all'ultimo ramo aperto, ma a Gabriele serviva la risalita: Backspace sale di un livello alla volta, e da otto livelli sotto servivano otto pressioni. Già sull'antenato, o al primo livello, il fuoco resta dov'è e la console lo dice.

## [1.42.2] - 2026-10-01

- Maiuscolo con le cifre suona il brano dal marker ma lascia il fuoco della plancia dov'è: prima lo portava sul marker, e X dopo ripartiva dal marker invece che dall'inizio del brano. Dal collaudo di Gabriele.
- F10 aveva lo stesso suono di J: ora ha meteora_apri_tutto, nuovo nella collezione di GBUtils V178, lo specchio di F9, le stesse tre note a dente di sega che salgono invece di scendere.

## [1.42.0] - 2026-10-01

- Il beep dei livelli: quando un tasto della plancia porta il fuoco a un livello diverso dell'albero, un beep breve, una sinusoide di 150 millisecondi con attacco e rilascio morbidi, ne dice la profondità: do al primo livello e tre semitoni più su per ogni livello, fino al do 8 del diciassettesimo livello. Vale per le frecce e per ogni comando, anche dopo un dialogo di conferma, ma non mentre si lavora nella console o nel cruscotto. Il suono si crea al momento con Acusticator, perché la sua altezza dipende dal livello. Chiesto da Gabriele.

## [1.41.0] - 2026-10-01

- Nella plancia, ogni ramo che apri con freccia destra ha il suo suono, carta_pescata, e ogni ramo che chiudi con freccia sinistra ne ha uno nuovo, meteora_ramo_chiuso: lo stesso fruscio, ma di rumore marrone, più scuro, che scende. Prima suonava solo la prima volta che si apriva una cartella. I rami che aprono e chiudono i comandi, come F9, F10, J, K e Backspace, restano con i loro suoni. Chiesto da Gabriele al collaudo; il suono nuovo è nella collezione di GBUtils V177.

## [1.40.2] - 2026-10-01

- Maiuscolo con R e Maiuscolo con Y tolgono i marker prima e dopo il punto in cui sei, ma non quello su cui sei: prima toglievano anche lui. Maiuscolo con T continua a toglierli tutti. Dal collaudo di Gabriele.

## [1.40.1] - 2026-10-01

- Il suono di Maiuscolo con Backspace era a onda quadra, che Gabriele trova aggressiva, e quasi uguale a quello di K: ora è meteora_scendi, nuovo nella collezione di GBUtils V176, lo specchio del suono di Backspace, le stesse tre note di seno che scendono da destra a sinistra.

## [1.40.0] - 2026-10-01

- Maiuscolo con le cifre da 1 a 0, cioè i tasti del punto esclamativo, delle virgolette e così via fino all'uguale nella tastiera italiana, va ai primi dieci marker del brano su cui sta la plancia: lo suona da lì e porta il fuoco della plancia sul marker. Se il brano ha meno marker, la console dice quanti ne ha; su un SID con più sottobrani chiuso vale il sottobrano che suona, o l'iniziale. Il fuoco resta sotto la voce su cui eri anche se lo stesso file suona da un'altra playlist, e se il brano era fermo la console dice anche da quale marker parte.

## [1.39.1] - 2026-10-01

- Le righe della console accordano il singolare: tolto 1 brano, eliminata 1 playlist, tolto ed eliminato 1 marker, invece di tolti ed eliminate.

## [1.39.0] - 2026-10-01

- I marker, issue 12: T mette un marker nel punto del brano in cui sei, con un nome automatico, M1, M2 e così via; fermo su un marker, a meno di cinque millesimi di secondo, ne chiede invece il nuovo nome.
- R e Y vanno al marker precedente e al successivo, anche in pausa, e portano il fuoco della plancia sul marker; R si ferma al primo, Y all'ultimo. Maiuscolo con R toglie i marker dall'inizio fino a dove sei, Maiuscolo con Y da dove sei alla fine, Maiuscolo con T tutti.
- Nella plancia un brano con dei marker dice quanti sono e si apre con freccia destra: dentro ci sono i marker, con nome e tempo. Invio ne cambia il nome, X suona il brano da lì, Canc lo elimina, e il menu ha Vai al marker, Rinomina ed Elimina. Un marker sta con il file: le copie identiche dello stesso file, in altre playlist o cartelle, hanno gli stessi marker. I marker si salvano in MeTeOra - Marcatori.json, e ogni azione ha il suo suono nuovo, breve, nella collezione di GBUtils.
- Mentre il brano suona, R salta il marker superato da meno di un secondo e mezzo, così premuto subito dopo un salto va a quello prima. X su un marker riparte anche dalla pausa e rispetta il loop A-B. J, K e le cifre aprono le playlist senza aprire gli elenchi dei marker. Una copia aperta prima che MeTeOra ne leggesse la durata si apre sui suoi marker appena la durata arriva. I SID fuori da una collezione HVSC usano il percorso, perché la loro durata non si sa. Un file dei marker che non si legge resta com'è, la console lo dice e i marker nuovi vanno accanto, nel file .nuovo, che si rilegge le volte dopo; un salvataggio fallito si ritenta all'uscita.

## [1.36.2] - 2026-10-01

- Dopo Ctrl con le frecce, che muove il fuoco senza selezionare, Canc, Maiuscolo con Canc, X, Maiuscolo con X, F4 e il menu agiscono sulla voce selezionata, se è una sola, e non su quella che ha solo il fuoco, come in Esplora risorse. Prima Canc toglieva dalla playlist, senza conferma, la voce col fuoco.

## [1.36.1] - 2026-10-01

- Backspace nella plancia chiude il ramo in cui sei e ci porta il fuoco; premuto ancora risale di un livello, chiudendo anche quello. Prima saliva soltanto, come freccia sinistra.
- Maiuscolo con Backspace scende dentro la voce su cui sei, lungo i rami aperti, fino all'ultimo ramo aperto, e ci porta il fuoco. Se la voce è chiusa ma dentro ha rami rimasti aperti, la riapre: per esempio dopo Backspace su una playlist aperta.
- Con Maiuscolo o Ctrl e le frecce, Inizio, Fine, Pagina su e Pagina giù, NVDA non ripete più il nome della plancia prima di ogni voce. wxWidgets, per spostare il fuoco da una voce selezionata, toglieva per un istante la selezione a tutto l'albero, e il fuoco cadeva sull'albero stesso: ora il fuoco si sposta con il messaggio di Windows, e le selezioni si rimettono dopo. La selezione con Maiuscolo parte sempre dalla stessa ancora, anche lasciando e ripremendo Maiuscolo, dopo Ctrl con le frecce e quando una voce in mezzo sparisce.

## [1.34.6] - 2026-10-01

Correzioni trovate da una revisione a più agenti della 1.34.1, prima del collaudo.

- Una cartella vista vuota quando la si contava, e riempita dopo, non sparisce più mentre la tieni aperta: una cartella aperta che mostra dei file resta sempre, la sua lettura fresca corregge i conti, e Aggiorna su Questo PC rifà tutti i conti, come già Aggiorna su una cartella.
- Una playlist si ricarica ogni volta che la richiudi e la riapri, come il manuale prometteva: l'elenco dei brani che passano il filtro segue le durate e i tag arrivati nel frattempo, e una playlist che il filtro svuotava non resta più chiusa per sempre.
- Mandando nel cestino dei Risultati, la ricerca non riaggiunge più gli ultimi risultati doppi: i file cestinati escono anche dal loro ramo e dai conti.
- Nella console le posizioni contano le emoji come le conta Windows: con un'emoji in una riga, la ricerca, le righe che si riscrivono e il taglio delle righe vecchie non cadono più un carattere prima.
- Nella ricerca nella console Invio passa all'occorrenza seguente anche con un jolly in testa, invece di ritrovare un pezzo della stessa; l'asterisco in testa si ignora e quello da solo si spiega; la riga che dice che il testo non c'è non viene più ritrovata dalla ricerca dopo.

## [1.34.1] - 2026-10-01

- Il filtro esce dalla plancia: non è più la prima voce della playlist, così NVDA conta solo i brani, e il primo è 1 di quanti sono. Il suo testo sta nell'etichetta della playlist, dopo i conti; si apre dal menu della playlist, e dei Preferiti, con le voci Filtro e Togli il filtro, oppure con la barra verticale, da qualsiasi area, sulla playlist in cui sta la plancia. Una playlist che il filtro svuota non si apre.
- I campi del filtro e delle ricerche hanno in cima le istruzioni, tutti i comandi con un esempio, come righe che cominciano con il dollaro e non contano; si scrive nell'ultima riga, dove il testo di prima arriva selezionato. Il campo della ricerca e quello del filtro dicono cose loro.
- La ricerca nella console usa lo stesso campo, con istruzioni sue: il testo si cerca così com'è, senza badare alle maiuscole; l'asterisco vale qualsiasi testo nella stessa riga, il cancelletto una o più cifre, e fra virgolette la sequenza è esatta, maiuscole comprese. Si trovano anche gli orari in fondo alle righe.
- In Questo PC le cartelle senza niente da suonare, nemmeno nelle sottocartelle, spariscono appena il contatore le ha contate; se il fuoco era su di loro passa alla cartella vicina. Riaprendo, quelle già contate non compaiono nemmeno.
- I problemi interni, gli errori che MeTeOra non si aspettava, arrivano nella console con una riga breve che dice cosa e dove, e un suono loro; lo stesso problema ripetuto di seguito riscrive la sua riga con il conto delle volte.
- Le righe della console sono un'impostazione, righe_della_console, 2000 se non la si cambia: per ora si cambia nel file delle impostazioni, poi nella finestra della tappa 3.
- Dopo Canc su più voci il fuoco resta nella playlist in cui si lavorava, sulla voce vicina che rimane, invece di tornare sul ramo Playlist; lo stesso dopo Maiuscolo con Canc. Anche Canc su un brano solo, con un filtro, sceglie il brano vicino fra quelli che si vedono. Il fuoco su un sottobrano resta sul sottobrano.
- Nei campi dei filtri le istruzioni restano righe intere, senza a capo automatici, e un Backspace di troppo che attacca la riga in cui si scrive all'ultima istruzione non fa più perdere il testo. I problemi interni del motore, che python-mpv trasformava in semplici avvisi, arrivano anche loro nella console, e nel pacchetto compilato la riga dice il punto giusto del codice.

## [1.28.1] - 2026-10-01

- Una barra rovesciata sola per le due ricerche: con il fuoco nella console cerca nella console, da ogni altro punto cerca in tutte le playlist e le unità. La barra verticale torna libera.

## [1.28.0] - 2026-10-01

- La selezione multipla nella plancia, come in Esplora risorse: Maiuscolo con le frecce allarga la selezione, Ctrl con le frecce muove il fuoco senza selezionare, Ctrl con Spazio seleziona e deseleziona la voce col fuoco. Un ramo selezionato vale per tutto ciò che contiene, anche chiuso. Con più voci selezionate: X le suona come una playlist invisibile, che resta finché V non la chiude; Canc toglie i brani dalle playlist, elimina le playlist dopo una conferma e svuota i filtri; Maiuscolo con Canc manda i file nel cestino con una conferma sola; F4 li mette nei Preferiti; il menu ha anche Crea playlist dalla selezione e Aggiungi alla playlist. La selezione resta anche quando la plancia si ricostruisce. Il cruscotto spiega i tasti della selezione.
- X su ciò che sta suonando lo fa ripartire da capo, come in Winamp, con un suono suo; in pausa riprende dal punto.

## [1.26.0] - 2026-10-01

Chiude la tappa 2 del piano (issue 13).

- Alla riapertura MeTeOra ritrova ciò che suonava all'uscita: la stessa playlist, cartella o file, lo stesso brano e sottobrano, allo stesso punto, in pausa, con la selezione della plancia su di lui. X riparte.
- J e K portano il fuoco nella plancia sulla playlist precedente e successiva, la aprono tutta, sottobrani compresi, e suonano il suo primo elemento, se ne ha. Senza una playlist di partenza K va alla prima e J all'ultima.
- Le cifre da 1 a 9, e lo 0 per la decima, fanno lo stesso con le prime dieci playlist salvate.
- L'apostrofo e la ì sono riservati alla scelta della traccia audio, che arriverà.

## [1.23.0] - 2026-09-30

- I Risultati della ricerca sono un albero che ricrea la provenienza: sotto il nome della playlist, o sotto Preferiti, quelli trovati nelle playlist; lungo il percorso della cartella, unità per unità e cartella per cartella, quelli trovati sul disco. Ogni ramo dice quanti risultati contiene, e dal suo menu si salva da solo come playlist. Le pagine da mille restano come riserva, dentro ogni ramo. F8 apre i rami fino al brano che suona.

## [1.22.0] - 2026-09-30

- Le cartelle di Questo PC, dopo il nome, dicono quanti file suonabili contengono, sottocartelle comprese, e quanto durano in tutto; se una cartella non ha niente da suonare lo dice. Il conto si fa in sottofondo, ogni cartella del disco si legge una volta sola, e le durate arrivano mentre lo schedario le legge. Aggiorna rifà il conto.

## [1.21.2] - 2026-09-30

- Nei campi da riempire, come il passo del salto, il volume, il tempo di W, i nomi e i filtri, il testo di prima arriva selezionato: scrivendo lo si sostituisce, senza doverlo cancellare.
- L'esempio del passo del salto usa il punto decimale, 2.5, non più la virgola.

## [1.21.0] - 2026-09-30

- Il volume sale fino a 300: oltre il 100 amplifica gli audio registrati troppo bassi, e la console lo dice.

## [1.20.0] - 2026-09-30

- F1, F2 e F3 scrivono manuale, novità e crediti nella console, come F12, e ci portano il fuoco con il cursore sulla prima riga: niente più finestre a parte. Le novità arrivano senza i segni del Markdown, con le versioni scritte come frasi.
- Ogni scritta della console ha in fondo l'ora, ore e minuti; un testo lungo la ha solo in fondo all'ultima riga.
- La barra verticale, cioè Maiuscolo con la barra rovesciata, cerca un testo nella console e ci porta il fuoco sulla prima occorrenza; nella console Invio passa alla seguente e, arrivato in fondo, riparte dall'inizio con un suono suo.

## [1.17.4] - 2026-09-30

- F12, dopo aver scritto l'elenco dei tasti, porta il fuoco nella console con il cursore sulla prima riga dell'elenco: non serve più F6.

## [1.17.3] - 2026-09-30

- Il manuale diceva che Esc chiude il manuale, le novità e i crediti: in realtà esce da MeTeOra salvando tutto, ed è giusto così. Corretta la dicitura.

## [1.17.2] - 2026-09-30

- I suoni di Maiuscolo con F8 sono lo stesso laser: sale quando aggancia l'inseguimento e scende quando lo sgancia. Il suono che sale, meteora_aggancio, è nuovo ed è entrato nella collezione di GBUtils.

## [1.17.1] - 2026-09-30

- Tolti Maiuscolo con Z e Maiuscolo con B: con Z e B che seguono la plancia, i sottobrani si scorrono aprendo il ramo del SID.

## [1.17.0] - 2026-09-30

- Z, B e N seguono la plancia, come l'avanzamento automatico: se ciò che suona si vede, Z e B vanno alla voce suonabile prima o dopo, sottobrani compresi, anche in un'altra cartella o playlist aperta; N ne sceglie una a caso fra quelle che si vedono. Se ciò che suona non si vede, decide la sua lista; con il loop decide il loop.
- F12 scrive nella console l'elenco di tutti i tasti, preso dalla sezione I tasti del manuale, riscritta perché li raccolga tutti, una riga per tasto; poi F6 porta il cursore al suo inizio. Il cruscotto lo ricorda.

## [1.15.0] - 2026-09-30

- La ricerca globale (issue 10). La barra rovesciata apre un campo uguale a quello del filtro, con la stessa grammatica. Con Invio la ricerca parte in sottofondo, prima nei Preferiti e nelle playlist, poi in tutte le unità (dischi e chiavette; niente unità di rete e CD), e raccoglie ciò che trova nel ramo Risultati, fra i Preferiti e le playlist, che si riempie mentre cerca. Mille risultati alla volta, con la voce Mostra altri risultati in fondo; il menu ha Riproduci, Salva come playlist, Nuova ricerca e Ferma la ricerca. I Risultati sono temporanei: la ricerca seguente li sostituisce.

## [1.14.0] - 2026-09-30

- Maiuscolo con F8 aggancia e sgancia l'inseguimento (issue 9): agganciato, a ogni cambio di brano la selezione della plancia va su ciò che suona, senza spostare il fuoco. Due suoni nuovi per agganciare e sganciare; la scelta resta alla riapertura.

## [1.13.0] - 2026-09-30

- Quando un brano finisce da solo, il successivo lo decide la plancia (issue 11). Se ciò che suona si vede, si passa alla voce suonabile che viene dopo scendendo nella plancia: dentro i rami aperti tutto ciò che contengono, sottobrani compresi, anche in un'altra cartella o playlist aperta più avanti. Un SID chiuso lascia il posto al file dopo. Se davanti non c'è niente di aperto, la riproduzione si ferma. Se ciò che suona non si vede, si segue la sua lista come prima; con il loop decide il loop.

## [1.12.2] - 2026-09-30

Correzioni dal collaudo della 1.8.0.

- Il cruscotto ricorda davvero il cursore: il controllo, ricevendo il fuoco, lo rimetteva in cima, e ora lo si riporta dove era.
- I secondi si scrivono con il punto decimale, come sei abituato: 1.2, non più 1,2. La virgola si accetta ancora.

## [1.12.0] - 2026-09-30

Novità dal collaudo della 1.8.0.

- La durata accanto a ogni brano, nelle playlist e nei file di Questo PC, appena lo schedario la conosce. Un SID con più sottobrani dice quanti sono e quanto durano in tutto.
- Nella console le informazioni che si ripetono, volume, muto, salti nel brano e passi, riscrivono la loro riga invece di aggiungerne sempre un'altra.
- F9 chiude e F10 apre tutto il ramo selezionato, con due suoni nuovi (issue 11). F10 carica cartelle, playlist e sottobrani, e sotto Questo PC si ferma dopo duemila rami. F9 non dice più cosa suona: lo dice già la console.
- Maiuscolo con C toglie il loop A-B da qualsiasi punto.

## [1.8.0] - 2026-09-30

- Il filtro delle playlist e dei Preferiti (issue 2). È la prima voce di ogni playlist: Filtro (Tutto), o il testo del filtro. Invio o freccia destra aprono il campo, dove Invio conferma, Ctrl più Invio va a capo ed Esc annulla; Canc sulla voce lo svuota. Decide cosa si vede, cosa si conta e cosa si suona. Spazio per tutti i termini, barra verticale per le alternative, meno per escludere, asterisco e cancelletto come jolly, virgolette per le sequenze esatte, e i comandi t tempo, d dimensione, k tipo, a autore, n titolo, l album, g genere, y anno, p percorso, s saltato, r sottobrani. Un filtro che non si capisce viene spiegato e riproposto. Si salva con la playlist.

## [1.7.0] - 2026-09-30

- Conti e durate delle playlist e dei Preferiti (issue 4): dopo il nome, brani: numero (durata), totali: numero (durata), con la durata in ore, minuti, secondi e millesimi, le ore solo se ci sono e i millesimi solo se non sono zero. I brani senza una durata nota sono contati a parte. Il primo conto diventerà quello dei brani filtrati con la issue 2.
- Lo schedario dei file: durata, dimensione e tag di ogni brano si leggono in sottofondo, senza fermare la finestra, e si ricordano nel file MeTeOra - Schedario.json; un file si rilegge solo se cambia. Per i file audio li legge la libreria mutagen, per i SID l'intestazione e il database di HVSC.

## [1.6.0] - 2026-09-30

- I Preferiti (issue 3): la prima voce della plancia, una playlist speciale in cui F4, o la voce Aggiungi ai preferiti del menu, manda il brano, il file o il sottobrano selezionato, da qualsiasi playlist o cartella. Un brano che c'è già non si doppia. Canc su un brano dei Preferiti lo toglie; i Preferiti non si rinominano e non si eliminano. Il filtro arriverà con la issue 2.

## [1.5.0] - 2026-09-30

- X su una cartella o su un'unità la suona con tutto l'albero che le sta sotto (issue 5): prima i suoi file, poi quelli delle sottocartelle, in ordine alfabetico, e Z, B e N girano su tutti. F8 ritrova il brano anche in una sottocartella mai aperta, aprendo i rami fino a lui.

## [1.4.0] - 2026-09-30

- Maiuscolo con Canc, o la voce Manda nel cestino del menu, manda nel cestino di Windows il file di un brano o di un file di una cartella (issue 6). Chiede conferma, con No come risposta predefinita; il brano esce dalla playlist, o il file dalla cartella nella plancia. Se il file sta suonando, prima si ferma.

## [1.3.0] - 2026-09-30

- Il loop A-B fra brani (issue 8). Maiuscolo con X sul brano selezionato mette il punto A, su un altro brano della stessa lista il punto B; da quel momento la riproduzione gira in tondo fra i due, e X, Z, B e N lavorano solo lì dentro. Maiuscolo con X sul punto B lo toglie, sul punto A toglie il loop. I due brani lo dicono nella plancia, F9 lo ricorda, e il ritorno da B ad A ha un suono suo.

## [1.2.0] - 2026-09-30

- I sottobrani dei SID (issue 7). Un SID con più sottobrani è un ramo della plancia, in Questo PC e nelle playlist: dentro ci sono i sottobrani con la loro durata, da suonare o da aggiungere a una playlist come brani a sé. Maiuscolo con Z e Maiuscolo con B passano al sottobrano precedente e successivo di quello che suona.
- I brani di una playlist si caricano nella plancia quando la si apre: le playlist molto lunghe non rallentano più l'avvio.

## [1.1.0] - 2026-09-30

- Maiuscolo con M chiede di quanto cambiano il volume più e meno, da 1 a 50. Il valore resta anche alla riapertura.

## [1.0.5] - 2026-09-30

Le correzioni del collaudo della tappa 1.

- L'area dei messaggi ora si chiama console, e la barra di stato cruscotto: nella finestra, nel manuale e nel codice.
- Il cruscotto ricorda il cursore: tornando con F7 dallo stesso punto non si riparte dalla prima riga.
- Il messaggio del brano in riproduzione, e quello di F9, danno il percorso completo del file.
- Nelle playlist i brani si vedono con l'estensione.
- I secondi del salto e il tempo di W accettano i decimali, con il punto o con la virgola: 1.2 vuol dire un secondo e due decimi, non più un minuto e due secondi.

## [1.0.0] - 2026-09-30

Nasce il programma: MeTeOra si apre, suona e si comanda da tastiera. È la tappa 1 del piano, lo scheletro su cui cresceranno le altre.

- La finestra, massimizzata, con tre aree nell'ordine di tabulazione: la plancia dei comandi (F5), l'area dei messaggi (F6) e la barra di stato (F7), che elenca i tasti del punto da cui ci si arriva. L'area dei messaggi ricorda dove avevi lasciato il cursore e tiene le ultime duemila righe.
- La plancia dei comandi, un albero con Playlist, Questo PC, Apri file e Impostazioni. Invio, il tasto Applicazioni e la barra spaziatrice aprono il menu di ogni voce; Canc elimina una playlist, dopo una conferma, o toglie un brano.
- Le playlist: nuova, rinomina, elimina, riproduci; brani da spostare su, giù, in cima e in fondo, da saltare o da togliere. Si salvano da sole a ogni modifica.
- Questo PC: le unità con lettera e nome del volume, le cartelle e i file supportati, letti quando si apre il ramo. Una cartella si suona come playlist temporanea, oppure diventa una playlist vera con Crea playlist da qui, sottocartelle comprese. Aggiungi alla playlist porta file e cartelle in una playlist esistente o nuova.
- Apri file suona un file senza metterlo in una playlist.
- La riproduzione con libmpv e i SID in tempo reale, con la durata dal database di HVSC. Il brano in riproduzione non sposta mai la selezione; nella plancia porta l'indicazione "in riproduzione", F8 ci porta la selezione e F9 dice cosa suona e a che punto è.
- I tasti: X riproduce o riprende, C pausa, V stop, Z e B brano precedente e successivo, N a caso, Q ed E indietro e avanti, Maiuscolo con Q ed E il passo del salto, W vai a un tempo, più e meno il volume, M muto, Esc esce salvando. Gli altri tasti a lettera, già assegnati alle tappe successive, dicono che arriveranno.
- Un effetto sonoro per ogni azione, con Acusticator, diverso per ogni evento.
- Il manuale (F1), le novità (F2) e i crediti (F3).

## [0.1.0] - 2026-09-29

Nasce il repository, dopo la fase di studio. Non c'è ancora un programma da usare: ci sono il piano, le prove di fattibilità e i prototipi.

- Il piano in `docs/piano.txt`: obiettivi, requisiti di accessibilità nati dal confronto con foobar2000, interfaccia ad albero con area dei messaggi e barra di stato, tasti rapidi, funzioni, architettura, tappe e rischi.
- Le prove della tappa 0 in `docs/tappa0-risultati.txt`: libmpv legge moltissimi formati, fa seek, velocità ed equalizzatore al volo, e segnala la fine del brano; non legge i SID.
- Il motore SID in tempo reale: una DLL propria su libsidplayfp, un filo che emula in anticipo e tiene il brano in memoria, e un flusso WAV virtuale che lo passa a libmpv. Parte in meno di mezzo secondo e non scrive niente su disco. Approvato all'ascolto.
- La lettura delle durate e dei sottobrani dal database Songlengths della High Voltage SID Collection.
- Lo script `strumenti/prepara_ambiente.py`, che scarica libmpv e compila la DLL dei SID.
