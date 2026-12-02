<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import VoiceSession from './VoiceSession.vue'

const props = defineProps({ selection: Object, capture: Object })
const status = ref(null), decisions = ref([]), runs = ref([]), activeAccount = ref(null)
const selectedId = ref(''), attachedRun = ref(''), question = ref(''), turns = ref([])
const busy = ref(''), error = ref(''), refreshError = ref('')
const cash = ref(10000), quantity = ref(10), fee = ref(1), slippage = ref(5)
const selected = computed(() => decisions.value.find(d => d.id === selectedId.value))
const context = computed(() => ({ selection: props.selection, run_id: attachedRun.value || null }))
let poll
let disposed = false

function stamp(value) {
  return value == null ? '—' : new Date(value * 1000).toISOString().slice(0, 19).replace('T', ' ') + ' UTC'
}
function money(value) {
  return value == null ? '—' : Number(value).toLocaleString('en-US', { style: 'currency', currency: 'USD' })
}
async function api(path, body) {
  const response = await fetch(path, body === undefined ? {} : {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
  })
  const result = await response.json()
  if (!response.ok) {
    throw new Error(result.reason || (typeof result.detail === 'string' ? result.detail : 'Check the selection and settings.'))
  }
  return result
}
async function refresh() {
  try {
    const [service, ledger, accounts] = await Promise.all([
      api('/api/ai/status'), api('/api/ai/decisions'), api('/api/research/runs'),
    ])
    if (disposed) return
    status.value = service
    decisions.value = ledger.decisions
    runs.value = accounts.runs
    if (!selectedId.value && decisions.value.length) selectedId.value = decisions.value[0].id
    activeAccount.value = service.active ? await api('/api/research/runs/' + service.active) : null
    refreshError.value = ''
  } catch (e) { refreshError.value = e.message || 'Workstation backend unavailable.' }
}
async function action(name, execute) {
  busy.value = name
  error.value = ''
  try { await execute() }
  catch (e) { error.value = e.message }
  finally {
    busy.value = ''
    await refresh()
  }
}
function requestDecision(sample) {
  return action(sample ? 'demo' : 'decision', async () => {
    const r = await api(sample ? '/api/ai/demo' : '/api/ai/decisions', sample ? {} : context.value)
    selectedId.value = r.id
  })
}
function start() {
  return action('start', async () => {
    const run = await api('/api/ai/automation', {
      symbol: props.selection.symbol, interval: props.selection.interval,
      fast: props.selection.fast, slow: props.selection.slow,
      cash: cash.value, quantity: quantity.value, fee: fee.value, slippage_bps: slippage.value,
    })
    attachedRun.value = run.id
  })
}
async function stop() {
  const id = status.value?.active
  if (!id) return
  try {
    await api('/api/ai/automation/' + id + '/stop', {})
    await refresh()
  } catch (e) { error.value = e.message }
}
function explain(useImage) {
  const prompt = question.value.trim() || (useImage ? 'What trends and overlays are visible in this chart?' : '')
  if (!prompt) return
  const packet = useImage ? props.capture : null
  return action(useImage ? 'vision' : 'chat', async () => {
    const result = await api('/api/ai/explain', {
      ...context.value, selection: packet?.selection || props.selection, question: prompt,
      history: turns.value.slice(-4).map(t => ({ question: t.question, answer: t.answer.slice(0, 1600) })),
      image: packet?.image || null,
    })
    turns.value.push({ ...result, question: prompt })
    question.value = ''
  })
}
onMounted(() => {
  refresh()
  poll = setInterval(refresh, 2500)
})
onBeforeUnmount(() => { disposed = true; clearInterval(poll) })
</script>

<template>
  <div class="ai-grid">
    <div class="ai-notices">
      <p v-if="status && !status.configured" class="info-note">OpenAI is unavailable. Configure the server API key in the local .env file and restart Market Desk.</p>
      <p v-else-if="status" class="info-note">Provider {{ status.provider }} · {{ status.model }} for decisions, text and images · {{ status.voice_model }} for live speech</p>
      <p v-if="error || refreshError" class="error-banner" role="alert">{{ error || refreshError }}</p>
    </div>
    <section class="panel ai-panel">
      <h2>AI paper bot</h2>
      <p>On a new completed SMA crossover, ask OpenAI to approve the direction or hold. An accepted order waits for a later eligible Yahoo price.</p>
      <p class="muted">New accounts use the market selection <strong>{{ selection.symbol }} · {{ selection.interval }} · SMA {{ selection.fast }}/{{ selection.slow }}</strong>. Orders and balances are simulated.</p>
      <form class="ai-form" @submit.prevent="start">
        <label>AI initial cash<input v-model.number="cash" type="number" min="1" required></label>
        <label>AI buy quantity<input v-model.number="quantity" type="number" min="1" required></label>
        <label>Fee per fill<input v-model.number="fee" type="number" min="0" step=".01" required></label>
        <label>Slippage (bps)<input v-model.number="slippage" type="number" min="0" step=".01" required></label>
        <div class="ai-actions">
          <button class="play-button" type="submit" :disabled="!!busy || !status?.configured || !!status?.active">Start AI paper bot</button>
          <button class="outline-button" type="button" :disabled="!status?.active" @click="stop">Stop AI paper bot</button>
        </div>
      </form>
      <div v-if="activeAccount" class="info-note" data-testid="active-ai-account">
        Active · {{ activeAccount.config.symbol }} {{ activeAccount.config.interval }} · waiting for fresh completed crossovers
        <br>Cash {{ money(activeAccount.result.account.cash) }} · Position {{ activeAccount.result.account.quantity }} · Equity {{ money(activeAccount.result.account.equity) }}
      </div>
      <div class="ai-actions">
        <button class="outline-button" :disabled="!!busy" @click="requestDecision(false)">Request read-only decision</button>
        <button class="outline-button" :disabled="!!busy" @click="requestDecision(true)">Run constructed AI replay</button>
      </div>
      <p class="muted">Constructed replay uses a real model request on a frozen AAPL teaching-data prefix and a fresh $1,000 simulated account. It can produce a fill or a documented skip.</p>
      <p v-if="busy" class="info-note" role="status">Working…</p>
    </section>

    <section class="panel ai-panel">
      <h2>Decision record</h2>
      <label>Saved AI decision<select v-model="selectedId"><option value="">Choose a record</option><option v-for="r in decisions" :key="r.id" :value="r.id">{{ r.context.market.symbol }} · {{ r.mode }} · {{ r.fill ? 'filled' : r.status }} · {{ stamp(r.created_at) }}</option></select></label>
      <div v-if="selected" data-testid="ai-outcome" class="ai-details">
        <dl>
          <dt>Source</dt><dd>{{ selected.context.source }}</dd>
          <dt>Completed candle</dt><dd>{{ stamp(selected.context.decision_candle.timestamp) }}</dd>
          <dt>SMA fast / slow</dt><dd>{{ selected.context.decision_candle.fast?.toFixed(4) ?? 'Warming' }} / {{ selected.context.decision_candle.slow?.toFixed(4) ?? 'Warming' }}</dd>
          <dt>SMA crossover</dt><dd>{{ selected.context.decision_candle.crossover || 'None' }}</dd>
          <dt>Model proposal</dt><dd>{{ selected.proposal?.action ?? '—' }} · {{ selected.model }}</dd>
          <dt>Simulated outcome</dt><dd>{{ selected.order?.status || selected.status }} · {{ selected.order?.reason || selected.reason }}</dd>
          <dt v-if="selected.fill">Fill</dt><dd v-if="selected.fill">{{ selected.fill.side }} {{ selected.fill.quantity }} × {{ money(selected.fill.price) }} (receipt {{ selected.fill.receipt_id }})</dd>
        </dl>
        <p v-if="selected.proposal">{{ selected.proposal.explanation }}</p>
        <p v-if="selected.current_account" class="info-note">
          Current account · Cash {{ money(selected.current_account.cash) }} · Position {{ selected.current_account.quantity }} · Equity {{ money(selected.current_account.equity) }}<br>
          Realized {{ money(selected.current_account.realized_pnl) }} · Unrealized {{ money(selected.current_account.unrealized_pnl) }}
        </p>
        <details><summary>Inspect frozen inputs</summary><p class="muted">Decision {{ selected.id }} · Snapshot {{ selected.snapshot_id }}</p><pre>{{ JSON.stringify(selected.context, null, 2) }}</pre></details>
      </div>
      <p v-else class="muted">The log shows each checked proposal, skipped action, and linked order or fill.</p>
    </section>

    <section class="panel ai-panel">
      <h2>Ask the workstation</h2>
      <label>Context account<select v-model="attachedRun"><option value="">Market data only</option><option v-for="run in runs" :key="run.id" :value="run.id">{{ run.config.symbol }} · {{ run.config.decision_mode === 'ai' ? 'AI ' : '' }}{{ run.kind }} · {{ stamp(run.created_at) }}</option></select></label>
      <p class="muted">Text uses the selected market snapshot and optional simulated account. Vision also sends the captured chart PNG.</p>
      <details v-if="capture"><summary>Captured chart · {{ capture.selection.symbol }} {{ capture.selection.interval }}</summary><img class="ai-capture" :src="capture.image" alt="Frozen candlestick chart with moving averages"></details>
      <p v-else class="muted">Use Capture chart for AI in Market data to attach an image.</p>
      <form @submit.prevent="explain(false)">
        <label>Question<textarea v-model="question" maxlength="500" rows="3" placeholder="What does the latest completed crossover mean for this account?"></textarea></label>
        <div class="ai-actions">
          <button class="play-button" :disabled="!!busy || !question.trim()">Ask in chat</button>
          <button class="outline-button" type="button" :disabled="!!busy || !capture" @click="explain(true)">Interpret captured chart</button>
          <button v-if="turns.length" class="text-button" type="button" :disabled="!!busy" @click="turns = []">Clear conversation</button>
        </div>
      </form>
      <div class="ai-turns" aria-live="polite">
        <article v-for="(turn, index) in turns" :key="index">
          <strong>{{ turn.question }}</strong><p>{{ turn.answer }}</p>
          <small class="muted">{{ turn.provider }} · {{ turn.model }} · {{ turn.image_received ? 'Chart image + data' : 'Text + data' }}</small>
        </article>
      </div>
    </section>
    <VoiceSession :context="context" :decision-id="selectedId || null" :configured="!!status?.configured" />
  </div>
</template>
