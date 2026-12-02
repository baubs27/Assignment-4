import asyncio
import base64
import json

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.ai_api import router
from backend.ai_desk import AIDesk
from backend.demo import seed_demo
from backend.model_provider import ModelError, ModelReply, OpenAIProvider
from backend.research import Research
from backend.store import Store


class StubProvider:
    available = True
    name = 'Mock provider (test)'
    model = 'test-model'
    voice_model = 'test-voice'

    def __init__(self, reply='{"action":"buy","explanation":"The completed SMA crossed upward."}'):
        self.reply = reply
        self.calls = []

    async def answer(self, instructions, content, schema=None):
        self.calls.append((instructions, content, schema))
        if isinstance(self.reply, Exception):
            raise self.reply
        return ModelReply(self.reply, self.model, 'mock-response')

    async def voice(self, offer, instructions):
        self.calls.append((offer, instructions))
        raise ModelError('Mock voice session failed')


def desk_at(tmp_path, provider, now=lambda: 0):
    store = Store(tmp_path / 'ai.sqlite3')
    return AIDesk(Research(store), provider, lambda: {'state': 'connected'}, now=now)


def browser_api(desk):
    app = FastAPI()
    app.include_router(router(desk))
    return TestClient(app)


def test_frozen_replay_queues_and_fills_later_and_records_sqlite(tmp_path):
    provider = StubProvider()
    desk = desk_at(tmp_path, provider)
    seed_demo(desk.store)
    response = browser_api(desk).post('/api/ai/demo')
    assert response.status_code == 200
    r = response.json()
    prompt = json.loads(provider.calls[0][1][0]['text'])
    assert prompt == r['context'] and prompt['source'] == 'Constructed teaching fixture'
    assert all(c['complete'] for c in prompt['candles'])
    assert prompt['decision_candle']['crossover'] == 'buy'
    assert r['fill']['receipt_id'] > r['order']['decision_receipt'] == prompt['decision_candle']['receipt_id']
    assert r['fill']['timestamp'] >= prompt['as_of']
    assert r['fill']['quantity'] == 4
    assert r['fill']['fee'] == 1
    assert r['current_account']['cash'] == pytest.approx(round(999 - 4 * r['fill']['price'], 2))
    assert r['current_account']['quantity'] == 4
    assert desk.record(r['id']) == r
    reopened = AIDesk(Research(Store(desk.store.path)), provider, desk.feed_status)
    assert reopened.record(r['id'])['fill'] == r['fill']


@pytest.mark.parametrize('reply,code,reason', [
    ('not JSON', 502, 'Invalid model response'),
    ('{"action":"short","explanation":"wrong enum"}', 502, 'Invalid model response'),
    ('{"action":"buy","explanation":"x","quantity":999}', 502, 'Invalid model response'),
    ('{"action":"buy","explanation":" "}', 502, 'Invalid model response'),
    ('{"action":"sell","explanation":"opposite signal"}', 200, 'disagreed'),
    ('{"action":"hold","explanation":"insufficient evidence"}', 200, 'chose to hold'),
    (ModelError('Mock provider unavailable', 503), 503, 'Mock provider unavailable'),
])
def test_bad_or_vetoed_replies_leave_position_and_cash_intact(tmp_path, reply, code, reason):
    desk = desk_at(tmp_path, StubProvider(reply))
    seed_demo(desk.store)
    response = browser_api(desk).post('/api/ai/demo')
    assert response.status_code == code
    r = response.json()
    assert r['status'] == 'skipped' and reason in r['reason']
    assert r['order'] is None and r['fill'] is None
    assert r['current_account']['cash'] == 1000 and r['current_account']['quantity'] == 0


def test_chart_png_and_recent_account_activity_are_forwarded_read_only(tmp_path):
    provider = StubProvider('Mock chart explanation')
    desk = desk_at(tmp_path, provider)
    seed_demo(desk.store)
    run = desk.research.backtest(dict(symbol='AAPL', interval='1m', source='demo', fast=2, slow=3,
                                      cash=1000, quantity=1, fee=0, slippage_bps=0))
    # Valid 1x1 PNG exercises the image input without sending an image to a provider.
    image = ('data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0'
             'lEQVR42mP8/x8AAwMCAO+Xst0AAAAASUVORK5CYII=')
    api = browser_api(desk)
    selection = {'dataset': 'demo', 'mode': 'replay', 'through': 25}
    payload = {'selection': selection, 'question': 'What is visible?', 'image': image, 'run_id': run['id']}
    result = api.post('/api/ai/explain', json=payload)
    assert result.status_code == 200 and result.json()['image_received']
    _, content, schema = provider.calls[0]
    assert schema is None and content[1]['image_url'] == image
    ctx = json.loads(content[0]['text'])['context']
    assert all(r['receipt_id'] <= 25 for r in ctx['observations'])
    assert ctx['account']['recent_fills']
    payload['image'] = 'data:image/png;base64,' + base64.b64encode(b'junk').decode()
    assert api.post('/api/ai/explain', json=payload).status_code == 400
    assert len(provider.calls) == 1 and desk.research.get(run['id']) == run


def test_unavailable_credentials_and_voice_failure(tmp_path, monkeypatch):
    monkeypatch.delenv('OPENAI_API_KEY', raising=False)
    desk = desk_at(tmp_path, OpenAIProvider())
    seed_demo(desk.store)
    api = browser_api(desk)
    assert api.post('/api/ai/automation', json={}).status_code == 503
    manual = {'selection': {'dataset': 'demo', 'mode': 'replay', 'through': 25}}
    assert api.post('/api/ai/decisions', json=manual).status_code == 503
    r = desk.records()[0]
    assert r['mode'] == 'manual' and r['status'] == 'skipped' and not desk.research.runs()
    desk.provider = StubProvider()
    voice = {**manual, 'sdp': 'v=0\r\nm=audio 9 UDP/TLS/RTP/SAVPF 111\r\n', 'decision_id': r['id']}
    assert api.post('/api/ai/voice', json=voice).status_code == 502
    assert r['id'] in desk.provider.calls[0][1]
    assert api.post('/api/ai/voice', json={**voice, 'sdp': 'not an audio offer'}).status_code == 400
    assert len(desk.provider.calls) == 1


def live_fixture(tmp_path, provider):
    start = 1_800_000_000
    clock = [start]
    desk = desk_at(tmp_path, provider, now=lambda: clock[0])
    run = desk.research.start_paper(dict(symbol='AAPL', interval='1m', source='recorded', fast=2, slow=3,
                                       cash=1000, quantity=4, fee=1, slippage_bps=5, decision_mode='ai'),
                                   clock=start)

    def tick(index, price, offset=5, process=True):
        clock[0] = start + index * 60 + offset
        desk.store.record(dataset='live', source='test fixture', symbol='AAPL', source_time=clock[0],
                          receipt_time=clock[0], price=price)
        if process:
            desk.research.tick(clock=clock[0])

    for i, price in enumerate([10, 9, 8, 7, 8, 10, 12]):
        tick(i, price)
    return desk, run['id'], tick, clock


def test_live_automation_ignores_inflight_receipts_and_deduplicates(tmp_path):
    provider = StubProvider()
    desk, run_id, tick, clock = live_fixture(tmp_path, provider)
    assert not desk.research.get(run_id)['result']['orders']
    reply = provider.answer

    async def intraflight(*args):
        tick(6, 12.2, offset=6, process=False)
        return await reply(*args)

    provider.answer = intraflight
    asyncio.run(desk.evaluate_live(run_id))
    queued = desk.records()[0]
    assert queued['order']['status'] == 'pending'
    assert queued['order']['decision_receipt'] > queued['context']['decision_candle']['receipt_id']
    desk.research.tick(clock=clock[0])
    assert desk.records()[0]['fill'] is None
    tick(6, 12.3, offset=7)
    asyncio.run(desk.evaluate_live(run_id))
    assert len(desk.records()) == len(provider.calls) == 1
    r = desk.records()[0]
    assert r['fill']['receipt_id'] > queued['order']['decision_receipt']
    assert r['current_account']['quantity'] == 4


def test_stop_invalidates_inflight_model_result(tmp_path):
    provider = StubProvider()
    desk, run_id, tick, _ = live_fixture(tmp_path, provider)
    reply = provider.answer

    async def stop_during_call(*args):
        desk.research.pause(run_id)
        return await reply(*args)

    provider.answer = stop_during_call
    asyncio.run(desk.evaluate_live(run_id))
    tick(6, 12.33, offset=7)
    r = desk.records()[0]
    assert 'stopped' in r['reason'] and r['order'] is None and r['current_account']['quantity'] == 0


def test_ai_order_expiry_and_restart(tmp_path):
    desk, run_id, tick, clock = live_fixture(tmp_path, StubProvider())
    asyncio.run(desk.evaluate_live(run_id))
    original = desk.records()[0]
    assert original['order']['status'] == 'pending'
    clock[0] = original['order']['expires_at'] + 1
    desk.research.tick(clock=clock[0])
    assert desk.record(original['id'])['order']['status'] == 'cancelled'
    interrupted = desk.reserve(original['context'], 'automation', run_id)

    async def restart():
        await desk.research.startup()
        await desk.startup()
        await desk.shutdown()
        await desk.research.shutdown()

    asyncio.run(restart())
    assert desk.research.get(run_id)['status'] == 'paused' and not desk.research.ai_epochs
    assert 'restart' in desk.record(interrupted['id'])['reason']
