export function countSheetRow({ sku, onHand }) {
  return { sku, expectedUnits: onHand }
}
