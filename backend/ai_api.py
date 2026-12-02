"""Local workstation endpoints for read-only interaction and paper automation."""

import asyncio
import base64
import binascii
import json
from typing import Literal

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field

from .ai_desk import READ_ONLY
from .model_provider import ModelError
from .research_api import Parameters


class Selection(Parameters):
    dataset: Literal['live', 'demo'] = 'live'
    mode: Literal['live', 'replay'] = 'live'
    through: int | None = Field(None, ge=0)

    def context_fields(self):
        return self.model_dump(include={'symbol', 'interval', 'fast', 'slow', 'dataset',
                                        'mode', 'through', 'start', 'end'})


class ContextInput(BaseModel):
    selection: Selection
    run_id: str | None = Field(None, max_length=40)


class Turn(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    answer: str = Field(min_length=1, max_length=1600)


class ExplainInput(ContextInput):
    question: str = Field(min_length=1, max_length=500)
    history: list[Turn] = Field(default_factory=list, max_length=4)
    image: str | None = Field(None, max_length=1_400_000)


class VoiceInput(ContextInput):
    sdp: str = Field(min_length=10, max_length=64000)
    decision_id: str | None = Field(None, max_length=40)


def validate_png(image):
    prefix = 'data:image/png;base64,'
    try:
        if not image.startswith(prefix):
            raise ValueError()
        decoded = base64.b64decode(image[len(prefix):], validate=True)
        if len(decoded) < 33 or decoded[:16] != b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR':
            raise ValueError()
        w, h = int.from_bytes(decoded[16:20], 'big'), int.from_bytes(decoded[20:24], 'big')
        if not (0 < w <= 2000 and 0 < h <= 1200):
            raise ValueError()
    except (ValueError, binascii.Error):
        raise HTTPException(400, 'Capture a valid chart PNG within 2000 × 1200 pixels.') from None


def router(desk):
    api = APIRouter(prefix='/api/ai')

    @api.get('/status')
    def status():
        p = desk.provider
        return dict(configured=p.available, provider=p.name, model=p.model, voice_model=p.voice_model,
                    active=next(iter(desk.research.ai_epochs), None))

    def context(body):
        try:
            return desk.context(body.selection.context_fields(), body.run_id)
        except KeyError:
            raise HTTPException(404, 'Simulated account not found') from None

    def model_failure(error):
        return HTTPException(error.status, str(error))

    @api.get('/decisions')
    def decisions():
        return {'decisions': desk.records()}

    @api.post('/decisions')
    async def decision(body: ContextInput, response: Response):
        try:
            snapshot = context(body)
            if 'account' not in snapshot:
                snapshot['account'] = dict(label='Preview only', cash=10000, quantity=0,
                                           quantity_per_buy=10, fee=0, slippage_bps=0)
            result = await desk.manual(snapshot)
            response.status_code = result.get('error_status', 200)
            return result
        except ModelError as error:
            raise model_failure(error) from None

    @api.post('/demo')
    async def demo(response: Response):
        try:
            result = await desk.demo()
            response.status_code = result.get('error_status', 200)
            return result
        except ModelError as error:
            raise model_failure(error) from None

    @api.post('/automation')
    def start(body: Parameters):
        if not desk.provider.available:
            raise HTTPException(503, 'OpenAI is not configured. Set the server API key and restart.')
        if body.start is not None or body.end is not None or body.history_id is not None:
            raise HTTPException(400, 'Live automation uses future Yahoo receipts for the chosen symbol.')
        config = body.model_dump() | {'source': 'recorded', 'decision_mode': 'ai'}
        try:
            return desk.research.start_paper(config)
        except ValueError as error:
            raise HTTPException(409, str(error)) from None

    @api.post('/automation/{run_id}/stop')
    def stop(run_id: str):
        with desk.research.lock:
            if run_id not in desk.research.ai_epochs:
                raise HTTPException(404, 'Active AI paper bot not found.')
            return desk.research.pause(run_id, 'AI paper bot stopped; pending orders cancelled')

    @api.post('/explain')
    async def explain(body: ExplainInput):
        if body.image:
            validate_png(body.image)
        try:
            result = await desk.explain(context(body), body.question,
                                        [turn.model_dump() for turn in body.history], body.image)
            return dict(answer=result.text, model=result.model, response_id=result.response_id,
                        provider=desk.provider.name, image_received=bool(body.image))
        except ModelError as error:
            raise model_failure(error) from None

    @api.post('/voice')
    async def voice(body: VoiceInput):
        if not body.sdp.startswith('v=0') or 'm=audio ' not in body.sdp:
            raise HTTPException(400, 'A valid microphone WebRTC offer is required.')
        try:
            summary = desk.voice_context(body.selection.context_fields(), body.run_id, body.decision_id)
            instructions = READ_ONLY + '\nAnswer in short conversational turns. Session context: ' + json.dumps(summary)
            async with asyncio.timeout(22), desk.requests:
                answer = await desk.provider.voice(body.sdp, instructions)
            return Response(answer, media_type='application/sdp', headers={'Cache-Control': 'no-store'})
        except ModelError as error:
            raise model_failure(error) from None
        except TimeoutError:
            raise HTTPException(504, 'Audio connection timed out.') from None
        except KeyError:
            raise HTTPException(404, 'Selected decision or account was not found.') from None

    return api
