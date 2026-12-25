# Security

Please report security problems privately, through [GitHub's private reporting form](https://github.com/yuseferi/blood-load/security/advisories/new), not in a public issue. Only the latest version on `main` gets fixes.

## Known limits

- Blood's TLS and cryptography are unaudited. Do not send real passwords, tokens or keys through `blood-load`. Problems in them belong to [Blood itself](https://github.com/anomalyco/blood/blob/dev/.github/SECURITY.md).
- Other users of the same machine can see headers and bodies given on the command line in the process list, and your shell may save them in its history.
- `blood-load` can overload a server. Only test servers you own or have permission to test.
