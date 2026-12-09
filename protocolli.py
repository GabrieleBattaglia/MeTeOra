# MeTeOra, i protocolli dei flussi per libmpv: sid, midi, chip e le dirette, con una copia sola dei dati.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 09/12/2026: nasce con la 3.31.126, rilievo R77 della revisione 1, scelta di Gabriele.
"""La registrazione dei protocolli dei flussi di MeTeOra in libmpv.

register_stream_protocol di python-mpv 1.0.8, anche nella versione in
sviluppo, copia i dati di ogni read nel tampone di libmpv un byte alla
volta, in un ciclo Python: 96 ns a byte, 18,5 ms di calcolo con il GIL preso
per ogni secondo di WAV a 48 kHz stereo. Qui la registrazione e' la stessa,
ma la copia e' una sola, con ctypes.memmove.

Usa tre parti interne di python-mpv, come il suo register_stream_protocol:
la funzione _mpv_stream_cb_add_ro del modulo, e del lettore
_enqueue_exceptions, _stream_protocol_cbs e _stream_protocol_frontends. Le
prove in tests/test_protocolli.py si accorgono se un aggiornamento le toglie.
"""

import ctypes


def registra(lettore, schema, apri):
    """Registra nel lettore il protocollo schema://, come
    lettore.register_stream_protocol(schema, apri): apri riceve l'indirizzo
    e da' il flusso, con read e, se li ha, seek, size, close e cancel;
    ValueError dice a libmpv che l'indirizzo non si apre."""
    import mpv

    @mpv.StreamOpenFn
    def apri_il_flusso(_dati, indirizzo, informazioni):
        indirizzo = indirizzo.decode("utf-8")
        try:
            flusso = apri(indirizzo)
        except ValueError:
            return mpv.ErrorCode.LOADING_FAILED
        except Exception:
            with lettore._enqueue_exceptions():
                raise
            return mpv.ErrorCode.LOADING_FAILED
        informazioni.contents.cookie = None

        def leggi(_dati, tampone, spazio):
            with lettore._enqueue_exceptions():
                pezzo = flusso.read(spazio)
                if not isinstance(pezzo, bytes):
                    pezzo = bytes(pezzo)
                # Mai oltre lo spazio di libmpv: python-mpv ci scriverebbe sopra.
                quanti = min(len(pezzo), spazio)
                if quanti:
                    ctypes.memmove(tampone, pezzo, quanti)
                return quanti
            return -1

        def chiudi(_dati):
            with lettore._enqueue_exceptions():
                del lettore._stream_protocol_frontends[schema][indirizzo]
                if hasattr(flusso, "close"):
                    flusso.close()

        richiami = [mpv.StreamReadFn(leggi), mpv.StreamCloseFn(chiudi)]
        informazioni.contents.read, informazioni.contents.close = richiami
        if hasattr(flusso, "seek"):

            def cerca(_dati, posizione):
                with lettore._enqueue_exceptions():
                    return flusso.seek(posizione)
                return mpv.ErrorCode.GENERIC

            richiami.append(mpv.StreamSeekFn(cerca))
            informazioni.contents.seek = richiami[-1]
        if getattr(flusso, "size", None) is not None:

            def misura(_dati):
                with lettore._enqueue_exceptions():
                    return flusso.size
                return 0

            richiami.append(mpv.StreamSizeFn(misura))
            informazioni.contents.size = richiami[-1]
        if hasattr(flusso, "cancel"):

            def annulla(_dati):
                with lettore._enqueue_exceptions():
                    flusso.cancel()

            richiami.append(mpv.StreamCancelFn(annulla))
            informazioni.contents.cancel = richiami[-1]
        # I richiami restano vivi finche' libmpv chiude il flusso.
        flusso._registered_callbacks = richiami
        lettore._stream_protocol_frontends[schema][indirizzo] = flusso
        return 0

    if schema in lettore._stream_protocol_cbs:
        raise KeyError(f"Il protocollo {schema} e' gia' registrato")
    # La funzione di apertura resta viva quanto il lettore.
    lettore._stream_protocol_cbs[schema] = [apri_il_flusso]
    mpv._mpv_stream_cb_add_ro(lettore.handle, schema.encode("utf-8"), ctypes.c_void_p(), apri_il_flusso)
