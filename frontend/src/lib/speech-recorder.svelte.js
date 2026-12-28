// speech-recorder.svelte.js
import { transcribeAudio } from './api.js';

export function createRecorder({ onText } = {}) {
    let recording = $state(false);
    let transcribing = $state(false);
    let error = $state('');
    let mediaRecorder = null;
    let chunks = [];

    async function start() {
        try {
            error = '';
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            mediaRecorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });
            chunks = [];

            mediaRecorder.ondataavailable = (e) => {
                if (e.data.size > 0) chunks.push(e.data);
            };

            mediaRecorder.onstop = async () => {
                stream.getTracks().forEach((t) => t.stop());
                const blob = new Blob(chunks, { type: 'audio/webm' });
                transcribing = true;
                try {
                    const text = await transcribeAudio(blob);
                    onText?.(text);
                } catch {
                    error = 'Transcription impossible';
                } finally {
                    transcribing = false;
                }
            };

            mediaRecorder.start();
            recording = true;
        } catch (e) {
            error = e.name === 'NotAllowedError' ? 'Accès au micro refusé' : 'Micro indisponible';
        }
    }

    function stop() {
        if (mediaRecorder && recording) {
            mediaRecorder.stop();
            recording = false;
        }
    }

    return {
        get recording() { return recording; },
        get transcribing() { return transcribing; },
        get error() { return error; },
        start,
        stop,
    };
}
