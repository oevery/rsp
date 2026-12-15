export const light = {
  surface: '#FFFFFF', border: '#CACFD6', selection: '#0659B0',
  ready: '#135E44', moving: '#594298', blocked: '#B12727',
  action: '#0659B0', inactive: '#D3D7DC',
}

export const dark = {
  surface: '#17202A', border: '#506070', selection: '#85C6FF',
  ready: '#86DDA9', moving: '#C2A6FA', blocked: '#FFA699',
  action: '#85C6FF', inactive: '#49525D',
}

export const carrier = Object.freeze({ symbol: 'kite', ink: '#0659B0' })

export function statusChip(state, theme) {
  const labels = { ready: 'Ready', moving: 'In transit', blocked: 'Blocked' }
  return { text: labels[state], ink: theme[state] }
}

export function jobCard(job, theme) {
  return {
    id: job.id,
    selected: job.selected,
    border: job.selected ? theme.selection : theme.border,
    surface: theme.surface,
    status: statusChip(job.state, theme),
    carrier,
  }
}

export function button(label, { disabled, busy }, theme) {
  return { label, disabled, busy, fill: disabled ? theme.inactive : theme.action }
}
