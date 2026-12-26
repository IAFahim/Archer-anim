# Local action import regression

The previous exact public branch checkpoint is 72e36c99e357fd162f2a45898eb1b59529999786. Obtain its standalone-walk directory separately as the base. The tested candidate is this directory. Use Node.js and the exact `proof/work-trouser-side/rig.json` from either, with the supplied harness scripts.

- `node red-green.cjs /absolute/path/to/base /absolute/path/to/rig.json` prints the old results then exits 1 on the formatted-action assertion. The output shows the independent stale older-selection failure as well.
- `node red-green.cjs /absolute/path/to/candidate /absolute/path/to/rig.json` prints the corrected nine cases and stale-selection control, and exits 0.
- `node extra.cjs /absolute/path/to/candidate /absolute/path/to/rig.json` repeats the main cases and verifies five additional assertions.

The harness executes the actual shipped action runtime and UI handler in Node with a controlled DOM/File/clock adapter. It is not a real browser, native file picker, or visual layout test. The action-only 1 MiB byte cap remains intentional; this does not promise every possible amount of JSON formatting or unbounded metadata will fit. Actual no-file change events supersede earlier reads; a browser cancellation that does not emit a change event is not claimed to do so. The existing SVG upload limit is unchanged.
