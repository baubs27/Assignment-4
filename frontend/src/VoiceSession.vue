<script setup>
import { onBeforeUnmount, ref } from 'vue'

const props = defineProps({ context: Object, decisionId: String, configured: Boolean })
const state = ref('Ready'), error = ref(''), player = ref(null), audible = ref(false), speech = ref('')
const sessionDecision = ref(''), received = ref(false)
let peer, microphone, request, startupTimer
let generation = 0

function release(nextState = 'Ended') {
  generation++
  clearTimeout(startupTimer)
  request?.abort()
  request = null
  microphone?.getTracks().forEach(track => track.stop())
  microphone = null
  peer?.close()
  peer = null
  if (player.value) player.value.srcObject = null
  audible.value = false
  received.value = false
  state.value = nextState
}
function fail(message) {
  release('Failed')
  error.value = message
}
async function playAudio() {
  try {
    await player.value.play()
    audible.value = true
  } catch {
    audible.value = false
  }
}
async function start() {
  release('Connecting')
  error.value = ''
  speech.value = ''
  sessionDecision.value = props.decisionId || ''
  const body = { ...props.context, decision_id: props.decisionId }
  const id = generation
  if (!navigator.mediaDevices?.getUserMedia || !window.RTCPeerConnection) {
    fail('Microphone and WebRTC require a supported browser and localhost or HTTPS.')
    return
  }
  startupTimer = setTimeout(() => fail('Audio session did not connect before the deadline.'), 30000)
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    if (id !== generation) {
      stream.getTracks().forEach(track => track.stop())
      return
    }
    microphone = stream
    const pc = new RTCPeerConnection()
    peer = pc
    const events = pc.createDataChannel('oai-events')
    events.onmessage = ({ data }) => {
      if (id !== generation) return
      try {
        const event = JSON.parse(data)
        if (event.type === 'response.output_audio_transcript.done' && event.transcript) speech.value = event.transcript
        if (event.type === 'error') fail('The live audio provider reported a session error.')
      } catch { /* Ignore non-JSON events. */ }
    }
    for (const track of stream.getAudioTracks()) {
      pc.addTrack(track, stream)
      track.onended = () => { if (id === generation) fail('The microphone disconnected.') }
    }
    pc.ontrack = ({ streams, track }) => {
      if (id !== generation) return
      player.value.srcObject = streams[0] || new MediaStream([track])
      received.value = true
      playAudio()
    }
    pc.onconnectionstatechange = () => {
      if (id !== generation) return
      if (pc.connectionState === 'connected') {
        clearTimeout(startupTimer)
        state.value = 'Connected · microphone on'
      } else if (['failed', 'disconnected', 'closed'].includes(pc.connectionState)) {
        fail('The live audio connection ended.')
      }
    }
    const offer = await pc.createOffer()
    if (id !== generation) return
    await pc.setLocalDescription(offer)
    if (id !== generation) return
    request = new AbortController()
    const response = await fetch('/api/ai/voice', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...body, sdp: pc.localDescription.sdp }), signal: request.signal,
    })
    if (!response.ok) {
      const problem = await response.json()
      throw new Error(typeof problem.detail === 'string' ? problem.detail : 'Audio session could not be started.')
    }
    const sdp = await response.text()
    if (id === generation) await pc.setRemoteDescription({ type: 'answer', sdp })
  } catch (e) {
    if (id !== generation) return
    fail(e.name === 'NotAllowedError' ? 'Microphone permission was denied.' : e.message || 'Could not start live audio.')
  }
}
onBeforeUnmount(() => release())
</script>

<template>
  <section class="panel ai-panel">
    <h2>Live voice</h2>
    <p>Speak with OpenAI about the selected saved decision and its simulated outcome, or the current workstation context.</p>
    <p class="muted">Starting sends microphone audio to the provider. The session can explain records and cannot place orders.</p>
    <p role="status" data-testid="voice-state">{{ state }}</p>
    <p v-if="sessionDecision" class="muted">Context decision {{ sessionDecision }}</p>
    <p v-if="error" class="error-banner" role="alert">{{ error }}</p>
    <div class="ai-actions">
      <button class="play-button" :disabled="!configured || state === 'Connecting' || state.startsWith('Connected')" @click="start">Start live voice</button>
      <button class="outline-button" :disabled="state !== 'Connecting' && !state.startsWith('Connected')" @click="release()">End voice</button>
      <button v-if="received && !audible" class="outline-button" @click="playAudio">Play session audio</button>
    </div>
    <audio ref="player" autoplay></audio>
    <p v-if="speech" class="info-note">{{ speech }}</p>
  </section>
</template>
