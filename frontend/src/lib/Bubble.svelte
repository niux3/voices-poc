<script>
    let {
        role,
        content,
        pending = false,
        speaking = false,
        loadingAudio = false,
        onspeak,
    } = $props();
    const isUser = $derived(role === "user");
</script>

<div class="row" class:user={isUser}>
    <div class="avatar" aria-hidden="true">{isUser ? "🧑" : "🤖"}</div>
    <div class="bubble">
        <div class="who">{isUser ? "Vous" : "Assistant"}</div>
        {#if pending && !content}
            <span class="dots"><span></span><span></span><span></span></span>
        {:else}
            <div class="text">{content}</div>
            {#if !isUser && !pending && onspeak}
                <button
                    class="speak"
                    onclick={onspeak}
                    title={speaking ? "Arrêter" : "Écouter"}
                    aria-label={speaking
                        ? "Arrêter la lecture"
                        : "Écouter la réponse"}
                >
                    {loadingAudio ? "⏳" : speaking ? "⏹" : "🔊"}
                </button>
            {/if}
        {/if}
    </div>
</div>

<style>
    .row {
        display: flex;
        align-items: flex-end;
        gap: 10px;
        max-width: 80%;
    }
    .row.user {
        flex-direction: row-reverse;
        margin-left: auto;
    }

    .avatar {
        flex: none;
        width: 36px;
        height: 36px;
        border-radius: 50%;
        display: grid;
        place-items: center;
        font-size: 20px;
        background: var(--surface);
        border: 1px solid var(--border);
    }

    .bubble {
        position: relative;
        padding: 10px 14px;
        border-radius: 18px;
        background: var(--bot);
        border: 1px solid var(--border);
        box-shadow: 0 1px 2px rgb(0 0 0 / 0.05);
    }
    /* queue du phylactère */
    .bubble::after {
        content: "";
        position: absolute;
        bottom: 10px;
        left: -7px;
        width: 12px;
        height: 12px;
        background: inherit;
        border-left: 1px solid var(--border);
        border-bottom: 1px solid var(--border);
        transform: rotate(45deg);
    }
    .user .bubble {
        background: var(--user);
        color: var(--user-text);
        border-color: var(--user);
    }
    .user .bubble::after {
        left: auto;
        right: -7px;
        transform: rotate(-135deg);
    }

    .who {
        font-size: 0.72rem;
        font-weight: 600;
        opacity: 0.65;
        margin-bottom: 2px;
    }
    .text {
        white-space: pre-wrap;
        word-break: break-word;
        line-height: 1.45;
    }

    .speak {
        margin-top: 6px;
        padding: 2px 8px;
        font-size: 0.85rem;
        cursor: pointer;
        border: 1px solid var(--border);
        border-radius: 999px;
        background: var(--bg);
    }
    .speak:hover {
        background: var(--border);
    }

    .dots {
        display: inline-flex;
        gap: 4px;
        padding: 4px 0;
    }
    .dots span {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: var(--muted);
        animation: blink 1.2s infinite ease-in-out;
    }
    .dots span:nth-child(2) {
        animation-delay: 0.2s;
    }
    .dots span:nth-child(3) {
        animation-delay: 0.4s;
    }
    @keyframes blink {
        0%,
        80%,
        100% {
            opacity: 0.25;
        }
        40% {
            opacity: 1;
        }
    }
</style>
