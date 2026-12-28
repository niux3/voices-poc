import { describe, it, expect, vi, beforeEach } from 'vitest';
import { createConversation } from './api.js';

describe('api', () => {
    beforeEach(() => {
        global.fetch = vi.fn();
    });

    it('createConversation retourne un id', async () => {
        global.fetch.mockResolvedValue({ ok: true, json: async () => ({ id: 42 }) });
        const id = await createConversation();
        expect(id).toBe(42);
    });

    it('createConversation lève une erreur si !ok', async () => {
        global.fetch.mockResolvedValue({ ok: false });
        await expect(createConversation()).rejects.toThrow();
    });
});
