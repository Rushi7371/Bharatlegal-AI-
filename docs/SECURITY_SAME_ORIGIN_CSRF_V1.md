# Same-Origin Request Protection — Security Note

## Implemented behaviour

The FastAPI application installs `SameOriginCsrfMiddleware`. For state-changing HTTP methods (`POST`, `PUT`, `PATCH`, and `DELETE`), it validates browser-supplied request origin metadata before the route executes.

- If an `Origin` header is present, it must match the request's effective scheme, host, and port, or an origin listed in `BHARATLEGAL_TRUSTED_ORIGINS`.
- If `Origin` is absent but `Referer` is present, the Referer origin is checked using the same comparison.
- An opaque `Origin: null`, malformed origin, or untrusted origin is rejected with HTTP 403 and code `CSRF_ORIGIN_REJECTED`.
- Cookie-authenticated unsafe requests must include at least one of `Origin` or `Referer`; if both are missing, the request is rejected. Requests without a BharatLegal session cookie retain compatibility when both headers are absent.

## Deployment configuration

When the public application origin differs from the origin visible to the ASGI application behind a reverse proxy, set `BHARATLEGAL_TRUSTED_ORIGINS` to a comma-separated allowlist of exact origins, including scheme and optional non-default port. Example:

```text
BHARATLEGAL_TRUSTED_ORIGINS=https://app.example.in,https://www.example.in
```

Do not include paths, wildcards, or untrusted preview domains. Configure only canonical origins controlled by the deployment operator.

## Security boundary and remaining work

This is defence in depth, not a complete CSRF-token protocol. The cookie-authenticated path requires Origin or Referer, so clients that suppress both headers must use a non-cookie authentication mechanism or send a valid origin header. Before enabling cross-origin browser clients, embedding, or additional cookie-authenticated integrations, implement synchronizer tokens or a rigorously validated double-submit token, define the allowed client origins, and test the complete deployed proxy path.

The session cookie remains Secure, HttpOnly, and SameSite=Lax. SameSite is helpful but is not treated as a substitute for request-origin validation. No production secrets, environment variables, data, or deployments were changed as part of this code change.

## Verification

Unit coverage includes same-origin acceptance, cross-origin rejection, opaque-origin rejection, scheme/port mismatch, Referer fallback, configured canonical origins behind a proxy, missing-metadata compatibility for non-cookie requests, rejection of cookie-authenticated mutations without origin metadata, safe GET handling, and middleware blocking before route execution. CI status must be checked against the exact branch head before calling this change verified.
