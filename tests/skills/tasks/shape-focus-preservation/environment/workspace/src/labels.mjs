export function validateLabel(label) {
  if ([...label].length > 24) throw new RangeError('Label too long')
  return label
}
