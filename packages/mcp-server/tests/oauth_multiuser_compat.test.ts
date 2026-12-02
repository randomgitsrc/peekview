import { describe, it, expect, beforeAll, afterAll, afterEach } from 'vitest';
import request from 'supertest';
import { http, HttpResponse } from 'msw';
import { setupServer } from 'msw/node';
import { createExpressApp } from '../src/server.js';
import { PeekViewClient } from '../src/client.js';
import { createTools } from '../src/tools/index.js';
import type { ServerConfig } from '../src/types.js';

const mswServer = setupServer();

function makeConfig(overrides: Partial<ServerConfig> = {}): ServerConfig {
  return {
    port: 33333,
    host: '127.0.0.1',
    publicUrl: 'https://mcp.example.com',
    peekviewUrl: 'http://localhost:8080',
    apiKey: 'pv_mcp_service_caller_key',
    mode: 'remote',
    allowedPaths: [],
    trustAllPaths: false,
    pathNamespaces: {},
    corsOrigins: ['https://chatgpt.com', 'https://gemini.google.com'],
    oauthEnabled: true,
    oauthIssuerUrl: 'https://peek.example.com',
    configSource: 'env',
    configPath: null,
    ...overrides,
  };
}

describe('T009: Multi-user remote MCP OAuth token exchange & caching', () => {
  beforeAll(() => {
    mswServer.listen({ onUnhandledRequest: 'bypass' });
  });

  afterEach(() => {
    mswServer.resetHandlers();
  });

  afterAll(() => {
    mswServer.close();
  });

  it('exchanges distinct inbound tokens for Alice and Bob without passthrough and caches downstream grants', async () => {
    const config = makeConfig();
    const client = new PeekViewClient({
      peekviewUrl: config.peekviewUrl,
      oauthEnabled: true,
      oauthResourceUrl: 'https://mcp.example.com/mcp',
      apiKey: config.apiKey,
    });
    const tools = createTools(client, config);
    const app = createExpressApp(tools, config, client);

    const exchangeCalls: Array<{ subject_token: string; expected_audience?: string; caller: string | null }> = [];
    const seenApiAuthHeaders: string[] = [];

    mswServer.use(
      http.post('http://localhost:8080/api/v1/auth/oauth/exchange', async ({ request: req }) => {
        const body = (await req.json()) as { subject_token: string; expected_audience?: string };
        exchangeCalls.push({
          subject_token: body.subject_token,
          expected_audience: body.expected_audience,
          caller: req.headers.get('authorization'),
        });
        if (body.expected_audience !== 'https://mcp.example.com/mcp') {
          return HttpResponse.json({ detail: 'bad audience' }, { status: 401 });
        }
        if (body.subject_token === 'at_alice_inbound') {
          return HttpResponse.json({
            access_token: 'at_alice_downstream_api',
            token_type: 'Bearer',
            expires_in: 300,
            user_id: 101,
            username: 'alice',
            scopes: ['read', 'write'],
          });
        }
        if (body.subject_token === 'at_bob_inbound') {
          return HttpResponse.json({
            access_token: 'at_bob_downstream_api',
            token_type: 'Bearer',
            expires_in: 300,
            user_id: 202,
            username: 'bob',
            scopes: ['read'],
          });
        }
        return HttpResponse.json({ detail: 'invalid' }, { status: 401 });
      }),
      http.get('http://localhost:8080/api/v1/entries', ({ request: req }) => {
        const auth = req.headers.get('authorization') || '';
        seenApiAuthHeaders.push(auth);
        const owner = auth === 'Bearer at_alice_downstream_api' ? 'alice-doc' : 'bob-doc';
        return HttpResponse.json({
          items: [
            {
              id: 1,
              slug: owner,
              summary: `Summary for ${owner}`,
              tags: [],
              files: [],
              created_at: '2026-12-01T00:00:00Z',
              expires_at: null,
              is_public: false,
            },
          ],
          total: 1,
          page: 1,
          per_page: 20,
        });
      }),
    );

    const listReq = {
      jsonrpc: '2.0',
      id: 1,
      method: 'tools/call',
      params: { name: 'list_entries', arguments: {} },
    };

    const rAlice1 = await request(app)
      .post('/mcp')
      .set('Authorization', 'Bearer at_alice_inbound')
      .set('Accept', 'application/json, text/event-stream')
      .send(listReq);
    expect(rAlice1.status).toBe(200);
    expect(JSON.stringify(rAlice1.body)).toContain('alice-doc');

    const rAlice2 = await request(app)
      .post('/mcp')
      .set('Authorization', 'Bearer at_alice_inbound')
      .set('Accept', 'application/json, text/event-stream')
      .send(listReq);
    expect(rAlice2.status).toBe(200);

    const rBob = await request(app)
      .post('/mcp')
      .set('Authorization', 'Bearer at_bob_inbound')
      .set('Accept', 'application/json, text/event-stream')
      .send(listReq);
    expect(rBob.status).toBe(200);
    expect(JSON.stringify(rBob.body)).toContain('bob-doc');

    const rBad = await request(app)
      .post('/mcp')
      .set('Authorization', 'Bearer at_forged_token')
      .set('Accept', 'application/json, text/event-stream')
      .send(listReq);
    expect(rBad.status).toBe(401);
    expect(rBad.headers['www-authenticate']).toContain('resource_metadata=');

    expect(exchangeCalls).toHaveLength(3);
    expect(exchangeCalls[0]).toEqual({
      subject_token: 'at_alice_inbound',
      expected_audience: 'https://mcp.example.com/mcp',
      caller: 'Bearer pv_mcp_service_caller_key',
    });
    expect(seenApiAuthHeaders).toEqual([
      'Bearer at_alice_downstream_api',
      'Bearer at_alice_downstream_api',
      'Bearer at_bob_downstream_api',
    ]);
    expect(seenApiAuthHeaders.join(' ')).not.toContain('at_alice_inbound');
    expect(seenApiAuthHeaders.join(' ')).not.toContain('at_bob_inbound');
  });
});
