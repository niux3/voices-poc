import { textToSpeech } from './api.js';

// Lecteur audio unique : un seul message lu à la fois.
let audio = null;
let objectUrl = null;
let current = $state(null); // clé du message en cours (chargement ou lecture)
let loading = $state(false);

// Repli : synthèse vocale du navigateur si Piper n'est pas disponible
function speakWithBrowser(text, onend) {
    if (!('speechSynthesis' in window)) throw new Error('Synthèse vocale indisponible');
    const utterance = new SpeechSynthesisUtterance(text.replace(/[*_`#>|~]/g, ''));
    utterance.lang = 'fr-FR';
    utterance.onend = onend;
    utterance.onerror = onend;
    speechSynthesis.speak(utterance);
}

function cleanup() {
    if ('speechSynthesis' in window) speechSynthesis.cancel();
    audio?.pause();
    if (objectUrl) URL.revokeObjectURL(objectUrl);
    audio = null;
    objectUrl = null;
}

export const player = {
    get current() { return current; },
    get loading() { return loading; },

    async play(key, text) {
        this.stop();
        current = key;
        loading = true;
        try {
            const blob = await textToSpeech(text);
            if (current !== key) return; // arrêté ou remplacé pendant la synthèse
            if (!blob) {
                loading = false;
                speakWithBrowser(text, () => { if (current === key) this.stop(); });
                return;
            }
            objectUrl = URL.createObjectURL(blob);
            audio = new Audio(objectUrl);
            audio.onended = () => { if (current === key) this.stop(); };
            await audio.play();
        } catch (e) {
            if (current === key) this.stop();
            throw e;
        } finally {
            if (current === key) loading = false;
        }
    },

    stop() {
        cleanup();
        current = null;
        loading = false;
    },
};
