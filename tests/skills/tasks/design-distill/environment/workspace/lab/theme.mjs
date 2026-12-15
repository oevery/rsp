export const defaults = {
  action: '#204DA3', pick: '#204DA3', focus: '#204DA3', fragile: '#AD4D17', stable: '#226344',
  gap: 8, compactGap: 4,
}
export const night = { pick: '#83DAAA', focus: '#F8DD56', action: '#85BCFC', fragile: '#FCBC89', stable: '#93DDBC' }
export function theme(session, pane) {
  return { ...defaults, ...session, ...pane }
}
