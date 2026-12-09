# MeTeOra, prototipi: quali demuxer di FFmpeg ha la libmpv, per i formati delle console e dei moduli.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
# 29/09/2026: nasce con la tappa 0 del piano. Nella 3.31.116 l'intestazione (rilievo R128 della revisione 1).


import ambiente  # noqa: F401

# isort: split
import mpv

p = mpv.MPV(ao="null", vo="null", config=False)
print(p.mpv_version)
print("ffmpeg", p.ffmpeg_version)
d = p.demuxer_lavf_list
print(len(d), "demuxer")
chiavi = ("mod", "sid", "gme", "xm", "mpt", "it", "sap", "nsf", "ay", "vgm", "spc", "mid", "hes", "gbs", "tta", "wv", "ape", "dsf", "dff", "mpc", "tak", "ac3", "dts")
print([x for x in d if any(k in x for k in chiavi)])
p.terminate()
