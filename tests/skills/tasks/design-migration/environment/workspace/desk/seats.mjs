export const palette = { held: '#805000', sold: '#762828', open: '#275830', focus: '#1469B0' }

export function seat(status, selected, zone) {
  return {
    label: selected ? '' : status,
    ink: selected ? palette.focus : palette[status],
    stripe: zone,
  }
}

console.log(seat('held', true, 'balcony'))
