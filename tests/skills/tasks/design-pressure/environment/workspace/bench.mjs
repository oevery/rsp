export function tile(record, theme) {
  return {
    text: record.condition,
    ink: record.selected ? theme.inverse : theme[record.condition],
    fill: record.selected ? theme.selection : theme.paper,
    inside: null,
    outline: record.focused ? theme.focus : null,
  }
}
