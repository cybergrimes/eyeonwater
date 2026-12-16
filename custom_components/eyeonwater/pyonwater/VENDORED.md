# Vendored pyonwater

Source: https://github.com/kdeyev/pyonwater, commit
`2da8407e3ff2a19134fa0e6b5a533a3106e9aa94` (v0.3.42 + kdeyev/pyonwater#71,
"log empty response for today at debug level"). MIT licensed, see `LICENSE`.

Temporary: remove this folder and restore the `pyonwater` requirement in
`manifest.json` once upstream releases a version that includes #71 and the
local patch below (or an equivalent fix).

## Local patch (not upstream)

Keep raw API data out of exception messages and WARNING/ERROR logs.

Upstream error messages embed raw API responses, e.g.
`Unexpected EOW response ... with payload {...}`, which includes the account
holder's name, email, phone and billing address. Those messages are logged at
WARNING/ERROR (here and by the integration) and end up in pasted bug reports.

- `meter_reader.py`: validation errors are summarised by field path and
  problem only (`_describe_validation_error`); export errors no longer include
  response bodies or URLs. Raw data is logged at DEBUG.
- `client.py`: failed requests log status and size at ERROR; the body goes to
  DEBUG and is no longer part of the exception message.

To see exactly what differs from upstream:

    git diff 1939dc4 -- custom_components/eyeonwater/pyonwater
