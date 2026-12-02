import { expect, test } from '@playwright/test'

test.beforeEach(async ({ page }) => {
  await page.route('**/*', route => route.request().url().startsWith('http://127.0.0.1:8765/')
    ? route.continue() : route.abort())
})

test('captures chart and shows an honest skipped decision when OpenAI is unavailable', async ({ page }) => {
  const errors = []
  page.on('pageerror', error => errors.push(error.message))
  await page.goto('/')
  await page.getByRole('button', { name: 'Demo replay', exact: true }).click()
  await page.getByLabel('Replay position').press('End')
  await expect(page.getByText('276 / 276 receipts', { exact: true })).toBeVisible()
  await page.getByRole('button', { name: 'Capture chart for AI' }).click()
  await expect(page.getByAltText('Frozen candlestick chart with moving averages'))
    .toHaveAttribute('src', /^data:image\/png;base64,iVBOR/)
  const requested = page.waitForRequest(request => request.url().endsWith('/api/ai/explain'))
  await page.getByRole('button', { name: 'Interpret captured chart' }).click()
  const vision = (await requested).postDataJSON()
  expect(vision.selection).toMatchObject({ dataset: 'demo', mode: 'replay', through: 276 })
  expect(vision.image.length).toBeGreaterThan(2000)
  await expect(page.getByRole('alert')).toContainText('OpenAI is not configured')
  await page.getByRole('button', { name: 'Run constructed AI replay' }).click()
  await expect(page.getByTestId('ai-outcome')).toContainText('skipped')
  await expect(page.getByTestId('ai-outcome')).toContainText('Cash $1,000.00 · Position 0')
  expect(errors).toEqual([])
})

test('a failed live audio session stops the acquired microphone track', async ({ page }) => {
  await page.addInitScript(() => {
    navigator.mediaDevices.getUserMedia = async () => {
      const audio = new AudioContext()
      const stream = audio.createMediaStreamDestination().stream
      window.testMicTrack = stream.getAudioTracks()[0]
      return stream
    }
  })
  // The browser negotiates an actual local offer. Only provider availability and the
  // answer are stubbed here. No external audio connection is made.
  await page.route('**/api/ai/status', route => route.fulfill({
    json: { configured: true, provider: 'Mock provider (test)', model: 'test', voice_model: 'test' },
  }))
  await page.route('**/api/ai/voice', route => route.fulfill({
    status: 502, json: { detail: 'Mock audio session failed' },
  }))
  await page.goto('/')
  await page.getByRole('button', { name: 'AI workstation' }).click()
  const offer = page.waitForRequest(request => request.url().endsWith('/api/ai/voice'))
  await page.getByRole('button', { name: 'Start live voice' }).click()
  expect((await offer).postDataJSON().sdp).toContain('m=audio ')
  await expect(page.getByTestId('voice-state')).toHaveText('Failed')
  await expect(page.getByRole('alert')).toContainText('Mock audio session failed')
  await expect.poll(() => page.evaluate(() => window.testMicTrack.readyState)).toBe('ended')
})
