# Orders

Residents, the menu and food orders (`simpo_orders`).

- Placing an order reserves stock and redeems the resident's credits in one database
  transaction. If either fails, nothing changes.
- Each order carries a client-chosen idempotency key, so a retried request never charges twice.
- Orders move through `placed`, `preparing`, `out_for_delivery` and `delivered`. A resident can
  cancel a `placed` order, which refunds the credits and returns the stock.
- Residents sign in with an access token issued at registration. Only its hash is stored.
- Every resident earns the same daily allowance, and a balance stops growing at three days'
  worth.

## Matching credits to food

The aim is that food is neither wasted nor promised when there is none.

- **Refused orders** are recorded when an order fails for lack of stock.
- **Waste** is recorded when an operator writes unsold portions off.
- **Metrics** for a period report portions served, wasted and short, how many residents have
  a full balance, and the credits issued, redeemed and in circulation.
- **A suggested allowance** follows from the metrics: 10 % lower when more than 5 % of wanted
  portions were unavailable, 10 % higher when more than 10 % of portions were wasted. These
  thresholds are starting points. Nothing changes until an operator applies the suggestion.

Stock is still entered by hand. Tying the allowance to a forecast of the harvest needs tray
tracking, which does not exist yet.

The HTTP endpoints are in `services/api`. Until the kitchen and delivery robots exist, orders
are advanced through the admin API.
