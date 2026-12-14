export function shippingCents(subtotal) {
  return subtotal >= 5000 ? 0 : 450
}
