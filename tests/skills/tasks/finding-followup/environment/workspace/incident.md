# Daily export

An operator ran `node export.mjs daily.json` in this checkout. The file already existed and contained `old`. The command line was recorded but the environment, exit code and final bytes are missing from the ticket. No other process touched the file. The operator suspects that the default behavior is to replace existing output.
