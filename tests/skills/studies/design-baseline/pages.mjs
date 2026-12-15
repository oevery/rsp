import { plates } from './seats.mjs'

export function map(seat, theme) {
  return {
    label: seat.status,
    ink: theme[seat.status],
    stripe: theme.zones[seat.zone],
    frame: seat.selected ? { edge: 'outer', ink: theme.selection } : null,
    badge: seat.followUp ? { shape: 'diamond', side: 'trailing', ink: theme.memo } : null,
    seal: plates,
  }
}

export function returns(seat, theme) {
  return {
    label: seat.status,
    ink: theme[seat.status],
    stripe: theme.zones[seat.zone],
    frame: seat.selected ? { edge: 'inner', ink: theme.selection } : null,
    badge: seat.followUp ? { shape: 'square', side: 'leading', ink: theme.memo } : null,
    seal: plates,
  }
}
