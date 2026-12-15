# Print host

`queue` and `inspect` return the object from `tile` in bench.mjs. They
share a renderer. It reads `text` and `ink` for the condition (good or
bad), `fill` for the background (paper at rest), `inside` for a nullable
inner edge `{ width, ink }`, and `outline` for a nullable keyboard focus
color. Selection and focus are independent booleans. Theme keys can vary
independently. Never mutate the inputs. The proof is a separate surface.
