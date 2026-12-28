<script>
    import { onMount, tick } from "svelte";
    import Bubble from "./lib/Bubble.svelte";
    import { createConversation, getMessages, sendMessage } from "./lib/api.js";
    import { createRecorder } from "./lib/speech-recorder.svelte.js";
    import { player } from "./lib/player.svelte.js";

    let conversationId = $state(null);
    let messages = $state([]);
    let input = $state("");
    let sending = $state(false);
    let error = $state("");
    let autoSpeak = $state(localStorage.getItem("autoSpeak") === "1");
    let chatEl;
    let autoSubmitAfterTranscription = $state(true);

    $effect(() => localStorage.setItem("autoSpeak", autoSpeak ? "1" : "0"));

    const recorder = createRecorder({
        onText: async (t) => {
            if (autoSubmitAfterTranscription) {
                await submit(t); // envoie directement le texte transcrit
            } else {
                input = input ? `${input} ${t}` : t;
            }
        },
    });

    onMount(async () => {
        try {
            const saved = Number(localStorage.getItem("conversationId"));
            const history = saved ? await getMessages(saved) : null;
            if (history) {
                conversationId = saved;
                messages = history;
            } else {
                await newConversation();
            }
        } catch (e) {
            error = e.message;
        }
    });

    async function newConversation() {
        player.stop();
        conversationId = await createConversation();
        localStorage.setItem("conversationId", String(conversationId));
        messages = [];
    }

    async function scrollToBottom() {
        await tick();
        chatEl?.scrollTo({ top: chatEl.scrollHeight, behavior: "smooth" });
    }

    async function submit(forcedText) {
        const text = (forcedText ?? input).trim();
        if (!text || sending || !conversationId) return;
        if (recorder.recording) recorder.stop();
        player.stop();
        error = "";
        input = "";
        sending = true;

        messages.push({ role: "user", content: text });
        messages.push({ role: "assistant", content: "", pending: true });
        const reply = messages[messages.length - 1];
        scrollToBottom();

        try {
            await sendMessage(conversationId, text, (chunk) => {
                reply.content += chunk;
                scrollToBottom();
            });
        } catch (e) {
            error = e.message;
            if (!reply.content) messages.pop();
        } finally {
            reply.pending = false;
            sending = false;
        }
        if (autoSpeak && reply.content) speak(messages.length - 1);
    }

    async function speak(index) {
        if (player.current === index) return player.stop();
        try {
            await player.play(index, messages[index].content);
        } catch (e) {
            error = e.message;
        }
    }

    function onKeydown(e) {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            submit();
        }
    }

    function toggleMic() {
        if (recorder.recording) {
            recorder.stop();
        } else {
            player.stop(); // évite que le micro capte la voix de l'assistant
            recorder.start();
        }
    }
</script>

<main>
    <header>
        <h1>🎙️ Voices</h1>
        <div class="actions">
            <label class="toggle">
                <input type="checkbox" bind:checked={autoSpeak} />
                Lecture auto
            </label>
            <button class="ghost" onclick={newConversation} disabled={sending}
                >Nouvelle conversation</button
            >
        </div>
    </header>

    <section class="chat" bind:this={chatEl}>
        {#if messages.length === 0}
            <p class="empty">
                Tapez un message ou cliquez sur le micro pour parler.
            </p>
        {/if}
        {#each messages as m, i (i)}
            <Bubble
                role={m.role}
                content={m.content}
                pending={m.pending}
                speaking={player.current === i}
                loadingAudio={player.current === i && player.loading}
                onspeak={() => speak(i)}
            />
        {/each}
    </section>

    {#if error || recorder.error}
        <p class="error">{error || recorder.error}</p>
    {/if}

    <form
        class="composer"
        onsubmit={(e) => {
            e.preventDefault();
            submit();
        }}
    >
        <button
            type="button"
            class="mic"
            class:on={recorder.recording}
            onclick={toggleMic}
            disabled={recorder.transcribing}
            title={recorder.recording ? "Arrêter l'écoute" : "Parler"}
            aria-label={recorder.recording ? "Arrêter l'écoute" : "Parler"}
        >
            {recorder.transcribing ? "…" : recorder.recording ? "⏹" : "🎤"}
        </button>
        <textarea
            bind:value={input}
            onkeydown={onKeydown}
            rows="2"
            placeholder={recorder.recording
                ? "Je vous écoute…"
                : "Votre message (Entrée pour envoyer, Maj+Entrée pour un retour à la ligne)"}
        ></textarea>
        <button type="submit" class="send" disabled={sending || !input.trim()}
            >Envoyer</button
        >
    </form>
</main>

<style>
    main {
        height: 100%;
        max-width: 860px;
        margin: 0 auto;
        display: flex;
        flex-direction: column;
        padding: 0 16px;
    }
    header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 14px 0;
        border-bottom: 1px solid var(--border);
    }
    h1 {
        margin: 0;
        font-size: 1.3rem;
    }
    .actions {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .toggle {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 0.85rem;
        cursor: pointer;
    }

    .chat {
        flex: 1;
        overflow-y: auto;
        padding: 20px 4px;
        display: flex;
        flex-direction: column;
        gap: 14px;
    }
    .empty {
        margin: auto;
        color: var(--muted);
    }
    .error {
        color: var(--danger);
        margin: 0 0 8px;
        font-size: 0.9rem;
    }
    .hint {
        color: var(--muted);
        font-size: 0.8rem;
        margin: 0 0 10px;
    }

    .composer {
        display: flex;
        gap: 8px;
        align-items: flex-end;
        padding: 12px 0 16px;
        border-top: 1px solid var(--border);
    }
    textarea {
        flex: 1;
        resize: none;
        font: inherit;
        padding: 10px 12px;
        border: 1px solid var(--border);
        border-radius: 12px;
        background: var(--surface);
    }
    textarea:focus {
        outline: 2px solid var(--user);
        outline-offset: -1px;
    }

    button {
        font: inherit;
        cursor: pointer;
        border-radius: 12px;
        border: 1px solid var(--border);
        background: var(--surface);
        padding: 10px 14px;
    }
    button:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }
    .ghost {
        font-size: 0.85rem;
        padding: 6px 10px;
    }
    .send {
        background: var(--user);
        color: #fff;
        border-color: var(--user);
    }
    .mic {
        width: 46px;
        height: 46px;
        padding: 0;
        font-size: 1.2rem;
        border-radius: 50%;
    }
    .mic.on {
        background: var(--danger);
        color: #fff;
        border-color: var(--danger);
        animation: pulse 1.4s infinite;
    }
    @keyframes pulse {
        0% {
            box-shadow: 0 0 0 0 rgb(220 38 38 / 0.5);
        }
        70% {
            box-shadow: 0 0 0 12px rgb(220 38 38 / 0);
        }
        100% {
            box-shadow: 0 0 0 0 rgb(220 38 38 / 0);
        }
    }
</style>
