import { button, jobCard, light } from './ui.mjs'

export function dispatchPanel(job, theme) {
  return {
    ...jobCard(job, light),
    action: button('Dispatch', { disabled: !job.canDispatch, busy: false }, theme),
  }
}
