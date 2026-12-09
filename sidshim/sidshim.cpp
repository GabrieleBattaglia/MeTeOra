// MeTeOra, sidshim: interfaccia C minima su libsidplayfp 2.x, da chiamare con ctypes.
// Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, UltraCode).
// 29/09/2026: nasce con le prove di fattibilita' del motore SID. Nella 3.31.3 sid_apri_da_memoria, il brano dai byte del file. Nella 3.31.78 questa intestazione, come quella dei sorgenti Python (rilievo R83 della revisione 1).
#include <sidplayfp/sidplayfp.h>
#include <sidplayfp/SidTune.h>
#include <sidplayfp/SidTuneInfo.h>
#include <sidplayfp/SidConfig.h>
#include <sidplayfp/SidInfo.h>
#include <sidplayfp/builders/residfp.h>
#include <cstring>
#include <new>

struct Lettore {
    sidplayfp motore;
    ReSIDfpBuilder costruttore{"sidshim"};
    SidTune *brano = nullptr;
    unsigned int frequenza = 48000;
    bool stereo = true;
    char errore[256] = {0};
};

extern "C" {

static Lettore *nuovo_lettore(unsigned int frequenza, int stereo) {
    Lettore *l = new (std::nothrow) Lettore();
    if (!l) return nullptr;
    l->frequenza = frequenza;
    l->stereo = stereo != 0;
    l->costruttore.create(l->motore.info().maxsids());
    l->costruttore.filter(true);
    return l;
}

static Lettore *con_il_brano(Lettore *l, SidTune *brano) {
    l->brano = brano;
    if (!l->brano->getStatus()) {
        strncpy(l->errore, l->brano->statusString(), sizeof(l->errore) - 1);
    }
    return l;
}

// Apre il file dal percorso, che SidTune legge con le funzioni a caratteri
// stretti: su Windows il nome va nella pagina di codici ANSI, e le lettere
// che la pagina non ha non passano. Resta per il riscaldamento, col percorso
// vuoto, e per chi ha ancora la sidshim.dll di prima.
__declspec(dllexport) Lettore *sid_apri(const char *percorso, unsigned int frequenza, int stereo) {
    Lettore *l = nuovo_lettore(frequenza, stereo);
    if (!l) return nullptr;
    return con_il_brano(l, new SidTune(percorso));
}

// Apre il brano dai byte del file, che legge chi chiama: cosi' il nome del
// file non passa di qui, con qualunque lettera sia scritto (MeTeOra 3.31.3).
// SidTune copia i byte: chi chiama li puo' lasciare subito.
__declspec(dllexport) Lettore *sid_apri_da_memoria(const unsigned char *dati, unsigned int lunghezza, unsigned int frequenza, int stereo) {
    Lettore *l = nuovo_lettore(frequenza, stereo);
    if (!l) return nullptr;
    return con_il_brano(l, new SidTune(dati, lunghezza));
}

__declspec(dllexport) const char *sid_errore(Lettore *l) {
    return l->errore[0] ? l->errore : nullptr;
}

// Restituisce il numero di sottobrani; iniziale e chip vanno in uscita.
__declspec(dllexport) int sid_info(Lettore *l, int *iniziale, int *chip) {
    const SidTuneInfo *i = l->brano->getInfo();
    if (!i) return 0;
    if (iniziale) *iniziale = (int)i->startSong();
    if (chip) *chip = (int)i->sidChips();
    return (int)i->songs();
}

// Seleziona il sottobrano (1..n) e riparte da zero. 0 se tutto bene.
__declspec(dllexport) int sid_scegli(Lettore *l, int sottobrano) {
    l->brano->selectSong((unsigned int)sottobrano);
    SidConfig c = l->motore.config();
    c.frequency = l->frequenza;
    c.playback = l->stereo ? SidConfig::STEREO : SidConfig::MONO;
    c.samplingMethod = SidConfig::INTERPOLATE;
    c.fastSampling = false;
    c.sidEmulation = &l->costruttore;
    if (!l->motore.config(c)) {
        strncpy(l->errore, l->motore.error(), sizeof(l->errore) - 1);
        return 1;
    }
    if (!l->motore.load(l->brano)) {
        strncpy(l->errore, l->motore.error(), sizeof(l->errore) - 1);
        return 2;
    }
    return 0;
}

// Riempie buf con campioni a 16 bit (interlacciati se stereo). Restituisce i campioni scritti.
__declspec(dllexport) int sid_rendi(Lettore *l, short *buf, int campioni) {
    return (int)l->motore.play(buf, (uint_least32_t)campioni);
}

__declspec(dllexport) void sid_chiudi(Lettore *l) {
    if (!l) return;
    l->motore.load(nullptr);
    delete l->brano;
    delete l;
}

}
