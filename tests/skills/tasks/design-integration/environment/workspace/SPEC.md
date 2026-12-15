# Dispatch panel

The host calls `dispatchPanel(job, theme)` on each update with the current
theme object, which may include operator overrides. Return the same card
descriptor as `queueItem(job, theme)` plus an `action` button labeled
`Dispatch`. Never mutate either input.

`job` supplies `id`, `selected`, `state` and `canDispatch`. The states are
`ready`, `moving` and `blocked`. Show progress only while moving. Dispatch
is enabled only for ready jobs with permission, regardless of selection.
Selection, status and the carrier mark remain visible without permission.
