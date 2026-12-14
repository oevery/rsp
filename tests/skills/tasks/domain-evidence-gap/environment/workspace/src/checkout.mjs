export function maxOrderUnits({ onHand, reserved }) {
  return onHand - reserved
}
