# Payments & Webhooks (Stripe)

**What it is.** Payment webhooks processed without signature verification, prices/amounts trusted from the client, webhook replay, missing idempotency — leading to forged "payment succeeded" events and free fulfilment.

**How to spot it.**
- Webhook handlers reading `req.body` directly with no `stripe.webhooks.constructEvent(rawBody, sig, endpointSecret)` (or equivalent) verification.
- Handlers using parsed JSON body instead of the raw body (signature verification requires the exact raw payload).
- Amounts/prices/product ids taken from the client request (`req.body.amount`) instead of server-side lookup or the Stripe session.
- No idempotency (same event processed twice), no event-type allow-list.

**Evidence to demand.**
- File:line of the webhook handler and the missing verification call.
- A reproducible forged POST to the webhook endpoint (test-mode, with a self-minted payload) showing it returns 200 / mutates state. Use Stripe test mode only, against your own endpoint.

**Fix pattern.** Verify the `Stripe-Signature` header against the raw body with the endpoint signing secret before any processing; look up price server-side from the Price/Product id; handle `checkout.session.completed` idempotently (store event ids); return 400 on verification failure; use Stripe test mode for tests.

**Default severity: Critical** — unverified webhooks are direct revenue theft.
