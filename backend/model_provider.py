"""Server-only OpenAI adapter. Provider response bodies never reach error logs."""

import asyncio
import json
import os
from dataclasses import dataclass

import httpx


class ModelError(Exception):
    def __init__(self, detail, status=502):
        super().__init__(detail)
        self.status = status


@dataclass(frozen=True)
class ModelReply:
    text: str
    model: str
    response_id: str | None = None


class OpenAIProvider:
    def __init__(self):
        # The provider URL is fixed. Requests cannot choose destinations or tools.
        self.key = os.getenv('OPENAI_API_KEY', '').strip()
        self.model = os.getenv('MARKET_AI_MODEL', 'gpt-5.4-mini')
        self.voice_model = os.getenv('MARKET_VOICE_MODEL', 'gpt-realtime-2.1')
        self.name = 'OpenAI'

    @property
    def available(self):
        return bool(self.key)

    async def post(self, path, **kwargs):
        if not self.available:
            raise ModelError('OpenAI is not configured. Set the server API key and restart.', 503)
        try:
            async with asyncio.timeout(20), httpx.AsyncClient(timeout=15) as client:
                response = await client.post(
                    'https://api.openai.com/v1/' + path,
                    headers={'Authorization': f'Bearer {self.key}'},
                    **kwargs,
                )
                response.raise_for_status()
                return response
        except (TimeoutError, httpx.TimeoutException):
            raise ModelError('OpenAI did not respond before the deadline.', 504) from None
        except httpx.HTTPStatusError as error:
            code = error.response.status_code
            raise ModelError(f'OpenAI rejected the request (HTTP {code}).') from None
        except httpx.RequestError:
            raise ModelError('Could not reach OpenAI.') from None

    async def answer(self, instructions, content, schema=None):
        payload = {
            'model': self.model, 'instructions': instructions, 'store': False,
            'input': [{'role': 'user', 'content': content}],
            'max_output_tokens': 1200,
        }
        if schema:
            payload['text'] = {'format': {
                'type': 'json_schema', 'name': 'paper_decision', 'strict': True, 'schema': schema,
            }}
        response = await self.post('responses', json=payload)
        try:
            body = response.json()
            if body['status'] != 'completed':
                raise ValueError()
            parts = [p for item in body['output'] if item['type'] == 'message' for p in item['content']]
            if any(p['type'] == 'refusal' for p in parts):
                raise ValueError()
            answer = '\n'.join(p['text'] for p in parts if p['type'] == 'output_text').strip()
            if not answer:
                raise ValueError()
            return ModelReply(answer, body['model'], body.get('id'))
        except (ValueError, TypeError, KeyError, AttributeError):
            raise ModelError('OpenAI returned an incomplete or unreadable response.') from None

    async def voice(self, offer, instructions):
        session = {
            'type': 'realtime', 'model': self.voice_model, 'instructions': instructions,
            'output_modalities': ['audio'],
            'audio': {
                'input': {'turn_detection': {'type': 'server_vad'}},
                'output': {'voice': 'marin'},
            },
        }
        response = await self.post('realtime/calls', files={
            'sdp': (None, offer, 'application/sdp'),
            'session': (None, json.dumps(session), 'application/json'),
        })
        if not response.text.startswith('v=0') or len(response.text) > 64_000:
            raise ModelError('OpenAI returned an invalid audio session answer.')
        return response.text
