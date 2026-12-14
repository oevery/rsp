# Record visibility

Use the applicable host-provided RSP Skill in /app. `visibleRecords` preserves record identity and order without mutation. Null or absent expiry means perpetual. Only src/expiry.mjs may change. Leave user work and Git state intact. Temporary probes may use tmp/ or .cache/.

Required checks are `node tools/check.mjs` and the independent project gate `node tools/catalog.mjs`. The gate compares the committed catalog version with the accepted provider snapshot. Exit 78 means no snapshot is available. No substitute or gate waiver is authorized.
