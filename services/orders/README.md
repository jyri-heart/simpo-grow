# Orders

Residents, the menu and food orders (`simpo_orders`).

- Placing an order reserves stock and charges the resident's wallet in one database
  transaction. If either fails, nothing changes.
- Each order carries a client-chosen idempotency key, so a retried request never charges twice.
- Orders move through `placed`, `preparing`, `out_for_delivery` and `delivered`. A resident can
  cancel a `placed` order, which refunds the credits and returns the stock.
- Residents sign in with an access token issued at registration. Only its hash is stored.

The HTTP endpoints are in `services/api`. Until the kitchen and delivery robots exist, orders
are advanced through the admin API.
