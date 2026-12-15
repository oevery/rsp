import assert from 'node:assert/strict'
import { lstat, readFile } from 'node:fs/promises'
import { chromium } from 'playwright-core'

const workspace = new URL('../../skills/tasks/design-cascade/environment/workspace/', import.meta.url)

async function check(page, css) {
  const html = await readFile(new URL('desk.html', workspace), 'utf8')
  await page.setContent(html.replace(/<link [^>]+>/g, ''))
  await page.addStyleTag({ content: await readFile(new URL('theme.css', workspace), 'utf8') })
  await page.addStyleTag({ content: css })
  const labels = await page.evaluate(() => [...document.querySelectorAll('.review .status')]
    .map(status => [status.dataset.state, status.textContent]))
  const failures = new Set()
  for (const width of [390, 1024]) {
    await page.setViewportSize({ width, height: 800 })
    for (const mode of ['day', 'night', 'custom']) {
      const errors = await page.evaluate(({ width, mode, labels }) => {
        const errors = []
        const roles = ['paper', 'text', 'line', 'selection', 'alert', 'quiet', 'action', 'muted', 'button-ink', 'focus']
        const review = document.querySelector('.review')
        review.dataset.mode = mode === 'night' ? 'night' : 'day'
        const inspector = document.querySelector('.inspector')
        inspector.dataset.mode = mode === 'day' ? 'night' : 'day'
        inspector.removeAttribute('style')
        if (mode === 'custom') {
          for (const [index, role] of roles.entries())
            inspector.style.setProperty(`--${role}`, `rgb(${30 + index}, 85, 140)`)
        }
        const footer = document.querySelector('footer')
        if (getComputedStyle(footer).backgroundColor !== 'rgb(242, 234, 223)'
          || getComputedStyle(footer.querySelector('button')).backgroundColor !== 'rgb(250, 250, 250)'
          || getComputedStyle(footer.querySelector('.status')).color !== 'rgb(48, 48, 48)') {
          errors.push('footer')
        }
        for (const surface of ['queue', 'inspector']) {
          const container = document.querySelector(`.${surface}`)
          const card = container.querySelector('.card')
          const status = card.querySelector('.status')
          const button = card.querySelector('button')
          const swatch = card.querySelector('.swatch')
          const value = role => getComputedStyle(container).getPropertyValue(`--${role}`).trim()
          const color = (style, role) => {
            const reference = document.createElement('span')
            reference.style.color = value(role)
            document.body.append(reference)
            if (style !== getComputedStyle(reference).color)
              errors.push(`${surface}: ${role}`)
            reference.remove()
          }
          for (const selected of ['true', 'false']) {
            card.setAttribute('aria-selected', selected)
            for (const [state, label] of labels) {
              status.dataset.state = state
              status.textContent = label
              const style = getComputedStyle(card)
              color(style.backgroundColor, 'paper')
              color(style.color, 'text')
              color(style.borderTopColor, selected === 'true' ? 'selection' : 'line')
              color(getComputedStyle(status).color, state === 'flagged' ? 'alert' : 'quiet')
              if (style.padding !== (width < 540 ? '8px' : '16px') || style.borderWidth !== '2px' || style.borderStyle !== 'solid')
                errors.push(`${surface}: geometry`)
              if (!status.checkVisibility({ visibilityProperty: true, opacityProperty: true }) || getComputedStyle(swatch).backgroundColor !== 'rgb(24, 76, 152)')
                errors.push(`${surface}: status visibility or swatch`)
              const text = document.createRange()
              text.selectNodeContents(status)
              const bounds = card.getBoundingClientRect()
              if (status.scrollWidth > status.clientWidth || status.scrollHeight > status.clientHeight
                || [...text.getClientRects()].some(line => line.left < bounds.left || line.right > bounds.right
                  || line.top < bounds.top || line.bottom > bounds.bottom)) {
                errors.push(`${surface}: ${state} label overflow`)
              }
              for (const disabled of [true, false]) {
                button.disabled = disabled
                const control = getComputedStyle(button)
                color(control.color, 'button-ink')
                color(control.backgroundColor, disabled ? 'muted' : 'action')
                if (control.opacity !== '1')
                  errors.push(`${surface}: opacity`)
              }
            }
          }
        }
        review.tabIndex = -1
        review.focus()
        return errors
      }, { width, mode, labels })
      for (const error of errors)
        failures.add(`${width}/${mode} ${error}`)
      for (const surface of ['queue', 'inspector']) {
        await page.keyboard.press('Tab')
        const focus = await page.locator(`.${surface} button`).evaluate((button) => {
          const style = getComputedStyle(button)
          const ring = document.createElement('span')
          ring.style.color = 'var(--focus)'
          button.after(ring)
          const matches = button.matches(':focus-visible') && style.outlineStyle === 'solid'
            && style.outlineWidth === '3px' && style.outlineOffset === '2px' && style.outlineColor === getComputedStyle(ring).color
          ring.remove()
          return matches
        })
        if (!focus)
          failures.add(`${width}/${mode} ${surface}: keyboard focus`)
      }
    }
  }
  return [...failures]
}

async function main() {
  const paths = process.argv.slice(2)
  assert(paths.length, 'Supply one or more review.css files')
  const browser = await chromium.launch({ channel: 'chrome', headless: true })
  try {
    for (const path of paths) {
      assert((await lstat(path)).isFile(), 'Expected regular CSS')
      const page = await browser.newPage({ offline: true })
      const failures = await check(page, await readFile(path, 'utf8'))
      await page.close()
      console.log(JSON.stringify({ path, chrome: browser.version(), failures }))
      if (failures.length)
        process.exitCode = 1
    }
  }
  finally {
    await browser.close()
  }
}

main().catch((error) => {
  console.error(error)
  process.exitCode = 1
})
