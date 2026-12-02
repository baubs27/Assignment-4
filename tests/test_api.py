import importlib
import sys
import time
from types import SimpleNamespace

from fastapi.testclient import TestClient


def test_health_websocket_replay_feed_off_and_readonly(tmp_path, monkeypatch):
    monkeypatch.setenv('MARKET_DB', str(tmp_path / 'api.sqlite3'))
    monkeypatch.setenv('MARKET_LIVE', '0')
    import backend.main
    main = importlib.reload(backend.main)
    with TestClient(main.app) as client:
        assert client.get('/api/health').json()['status'] == 'ok'
        before = client.get('/api/sessions').json()
        assert client.get('/api/feed').json()['state'] == 'disconnected'
        with client.websocket_connect('/ws/market?dataset=demo&mode=replay&symbol=AAPL') as ws:
            state = ws.receive_json()
            assert state['cursor'] == 0 and state['total'] == 276
            ws.send_json({'action': 'step'})
            assert ws.receive_json()['cursor'] == 1
            ws.send_json({'action': 'seek', 'cursor': 276})
            state = ws.receive_json()
            assert state['candles'][-1]['close'] == 102.5
            assert state['stats']['duplicates'] == 1
            ws.send_json({'action': 'reset'})
            assert ws.receive_json()['candles'] == []
        assert client.get('/api/sessions').json() == before
        assert client.post('/api/feed/disconnect').json()['state'] == 'disconnected'
        with client.websocket_connect('/ws/market?dataset=live&mode=replay&symbol=MSFT') as ws:
            assert ws.receive_json()['total'] == 0


def test_upstream_subscription_failure_keeps_saved_replay_available(tmp_path, monkeypatch):
    class UnavailableYahoo:
        def __init__(self, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            pass

        async def subscribe(self, symbols):
            raise ConnectionError('Constructed subscription failure')

    monkeypatch.setitem(sys.modules, 'yfinance', SimpleNamespace(AsyncWebSocket=UnavailableYahoo))
    monkeypatch.setenv('MARKET_DB', str(tmp_path / 'feed-unavailable.sqlite3'))
    monkeypatch.setenv('MARKET_LIVE', '0')
    import backend.main
    main = importlib.reload(backend.main)
    with TestClient(main.app) as client:
        main.store.record(dataset='demo', source='Constructed outage test', symbol='MSFT',
                          source_time=1794236405, receipt_time=1794236405.1, price=100)
        before = client.get('/api/sessions').json()
        client.post('/api/feed/connect').raise_for_status()
        deadline = time.monotonic() + 1.5
        while time.monotonic() < deadline:
            if client.get('/api/feed').json()['state'] == 'unavailable':
                break
            time.sleep(.01)
        assert client.get('/api/feed').json()['state'] == 'unavailable'
        with client.websocket_connect('/ws/market?symbol=MSFT&mode=replay&dataset=demo') as ws:
            snapshot = ws.receive_json()
            assert snapshot['feed']['state'] == 'unavailable'
            ws.send_json({'action': 'step'})
            snapshot = ws.receive_json()
            assert snapshot['cursor'] == 1 and snapshot['candles'][-1]['close'] == 100
        assert client.get('/api/sessions').json() == before
        assert client.post('/api/feed/disconnect').json()['state'] == 'disconnected'
