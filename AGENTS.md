# Working on VCF Salt UI

VCF Salt UI is a single-page client for the Salt RaaS API in VMware Cloud Foundation 9.1.1 and later. See [README.md](README.md) for setup, token generation, features, and control coverage.

## Project layout

| File | Purpose |
| --- | --- |
| [vcf-salt-ui.html](vcf-salt-ui.html) | Vanilla JavaScript, CSS, UI, RPC client, and control catalog. |
| [salt-ui-proxy.py](salt-ui-proxy.py) | Standard-library Python server that serves the HTML and forwards local RPC and token requests. |
| [get_access_token.sh](get_access_token.sh) | Optional CLI token exchange using `VIDB_TOKEN_URL` and `RAAS_TOKEN`. For a private CA, set curl's `CURL_CA_BUNDLE` to its certificate file. |

The frontend has no build step. Reload the browser after editing HTML and restart the proxy after editing Python. The app detects the proxy at `/proxy-ping`. Keep the proxy on loopback and keep credentials, lab addresses, and sensitive state files out of contributions and logs.

## Contributor checks

- Reuse the RPC wrapper and existing response normalization. Preserve compatibility fallbacks for published and live RaaS method names.
- Keep saved-job output in Jobs and ad-hoc output in Run Command. Use mock responses or a designated lab to exercise job launches and writes.
- Preserve the `compliance_config → product → setting` payload for `vmware_compliance_control.check_control` and serialize values using their documented types. Use fileserver-relative Jinja imports, the matching Salt environment, and the dotted SLS reference in jobs.
- Use `state.apply` with `test=true` for live assessments. Generator smoke checks should cover a single vCenter control and a mixed-product document, including product guards and YAML value types.
- Syntax-check the inline JavaScript and smoke-test affected UI paths. For proxy changes, check Python syntax and verify the root HTML route and `/proxy-ping`.
