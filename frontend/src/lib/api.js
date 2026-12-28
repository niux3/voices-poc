export async function createConversation() {
    const res = await fetch('/api/conversations', { method: 'POST' });
    if (!res.ok) throw new Error('Impossible de créer la conversation');
    return (await res.json()).id;
}

export async function getMessages(conversationId) {
    const res = await fetch(`/api/conversations/${conversationId}/messages`);
    if (res.status === 404) return null;
    if (!res.ok) throw new Error('Impossible de charger les messages');
    return res.json();
}

/** Envoie un message et appelle onChunk(texte) au fil du streaming. */
export async function sendMessage(conversationId, message, onChunk) {
    const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ conversation_id: conversationId, message }),
    });
    if (!res.ok || !res.body) throw new Error(`Erreur serveur (${res.status})`);

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        onChunk(decoder.decode(value, { stream: true }));
    }
}

/** Synthèse vocale (Piper côté serveur) : retourne un Blob audio/wav. */
export async function textToSpeech(text, speed = 1.0) {
    const res = await fetch('/api/tts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text, speed }),
    });
    if (res.status === 503) return null; // Piper indisponible côté serveur
    if (!res.ok) throw new Error(`Synthèse vocale impossible (${res.status})`);
    return res.blob();
}

export async function transcribeAudio(blob) {
    const formData = new FormData();
    formData.append('audio', blob, 'speech.webm');
    const res = await fetch('/api/transcribe', { method: 'POST', body: formData });
    if (!res.ok) throw new Error(`Transcription impossible (${res.status})`);
    return (await res.json()).text;
}
