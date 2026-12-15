export function position(pan) {
  if (pan == null) return 'offline'
  if (pan === 0) return 'center'
  return pan < 0 ? 'left' : 'right'
}

export function strip(pan) {
  return { surface: 'console', label: position(pan), indicator: position(pan) }
}

export function mixer(pan) {
  return { surface: '#191E28', label: position(pan), indicator: pan ? 'primary' : 'offline' }
}

export const recordInk = '#8963BB'
