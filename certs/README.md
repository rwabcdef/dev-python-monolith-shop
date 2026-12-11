# Extra CA certificates (optional)

If TLS traffic on your machine is intercepted (antivirus "web shield",
corporate proxy), `pip install` / `npm ci` inside the Docker builds fail with
`CERTIFICATE_VERIFY_FAILED` / `SELF_SIGNED_CERT_IN_CHAIN`.

Put the intercepting root certificate here as a PEM file ending in `.crt`
and rebuild (`docker compose build`).  The backend and nginx images trust
every `*.crt` in this folder at build time.  `*.crt` files are gitignored.

Export one on Windows (PowerShell), e.g. for Norton:

```powershell
$c = Get-ChildItem Cert:\LocalMachine\Root | Where-Object Subject -like "*Norton*" | Select-Object -First 1
"-----BEGIN CERTIFICATE-----`n" + [Convert]::ToBase64String($c.RawData, 'InsertLineBreaks') + "`n-----END CERTIFICATE-----" |
  Set-Content -Encoding ascii certs\norton-root.crt
```
