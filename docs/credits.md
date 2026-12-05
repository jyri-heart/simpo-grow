# Meal credits: made and unmade, or a fixed amount that goes round?

**Status: a model, not an observation.** No resident has used a credit. The kinds of
resident below and their shares are guesses; the conclusions that do not depend on them are
marked. Run it with `uv run simpo-ledger-sim`.

## The question

Today a credit is made when a resident earns it and unmade when it is spent
([the ledger](../services/ledger/README.md)). The other way is a fixed amount that goes
round: allowances are paid from a pool, spent credits return to it, and an empty pool pays
nobody. The ledger can now run either way; a pool is switched on with `Ledger.set_pool()`.
The default has not changed.

## The short answer

**Keep making and unmaking credits.** A pool is either large enough never to matter, and then
it is the same thing with more bookkeeping, or small enough to matter, and then it takes
meals from the residents who save least.

The reason does not depend on the guesses. Each resident's balance already has a cap of
three days' allowance, so residents together can never hold more than three days each. A
pool at least that large can never run dry. A smaller one runs dry exactly when some
residents hold a lot, and then the others are not paid.

## What the model does

A thousand residents for a year, and a tenth more move in half-way. Everyone earns 100
credits a day up to a cap, as in the shop.

| Share | Kind of resident | Wants to spend |
|---|---|---|
| 50 % | Eats every day | 100 a day |
| 20 % | Saves for the weekend | 40 on weekdays, 250 on Saturday and Sunday |
| 15 % | Eats half | 50 a day |
| 15 % | Away three weeks a year | 100 a day when at home |

## Results

"Unmet" is the share of credits residents wanted to spend and did not have.

| Rules | Unmet, all | Eats every day | Saves for the weekend | Newcomers | Days the pool ran dry | Busiest day against average |
|---|---|---|---|---|---|---|
| **Made and unmade, cap 3 days (now)** | 3.0 % | 0 % | 14 % | 0 % | – | 1.39× |
| Made and unmade, cap 1 day | 9.1 % | 0 % | 43 % | 0 % | – | 1.13× |
| Pool of 3 days each | 3.0 % | 0 % | 14 % | 0 % | 0 | 1.39× |
| Pool of 2 days each | 11.6 % | 9 % | 23 % | 17 % | 171 | 1.50× |
| Pool of 2 days, enlarged for newcomers | 3.0 % | 0 % | 14 % | 0 % | 0 | 1.39× |
| Pool of 1 day each | 57 % | 58 % | 63 % | 60 % | 363 | 1.95× |
| Pool of 1 day, 10 % of balances expire daily | 56 % | 57 % | 61 % | 58 % | 363 | 1.91× |

What this shows:

- **A large pool is today's system.** The three-day pool gives the same numbers to the last
  credit.
- **A pool that fits today fails tomorrow.** Two days each is enough until the newcomers
  arrive. From that day the pool is dry and everyone goes short, the newcomers most. Someone
  has to enlarge it every time residents join, which is making credits again, by hand.
- **A small pool starves the wrong people.** With one day each, more than half of all meals
  go unbought, and those who eat every day lose as much as anyone. A credit resting in one
  resident's balance is a credit that cannot be paid to another.
- **Expiry does not rescue it.** Returning a tenth of every balance each day barely moves
  the result.
- **The cap is the fair tool.** Lowering the cap also limits what residents hold, and evens
  out the kitchen's days (1.13× against 1.39×), and it costs only those who chose to save.

A pool also makes days busier, not calmer, probably because owed allowance is paid in a
burst when credits return. We did not look into it further.

## What a pool would cost in the software

Found while building it:

- **Refunds.** A cancelled order is refunded from the pool, which may have paid those
  credits out again. The pool then goes below zero and nobody earns until it is made up. The
  alternative is to refuse the refund.
- **Who is paid first.** With an empty pool, the balance shown to two residents can count
  the same last credits; the one who orders first gets them.
- **Changing the allowance** settles every account, and what an empty pool still owed is
  dropped.

None of this exists when credits are made and unmade.

## What recirculation was meant to give, and how to get it

| Wish | Without a pool |
|---|---|
| Credits tied to what the site produces | Set the allowance from the meals the kitchen can make per resident. The limit on food is the day's flow, not the stock of credits |
| A ceiling on credits | Already there: residents times the cap. `Ledger.supply()` reports issued, redeemed and held |
| Nobody creates credits in secret | Publish the totals, and chain the transfer log with hashes so that it cannot be rewritten. Not built yet |
| No hoarding | The cap, and credits that cannot be passed on |

## Limits of this model

- The four kinds of resident and their shares are invented. Real behaviour will differ, and
  so will the percentages. The first and second findings above hold whatever the mix.
- A day is one step: allowances in the morning, orders after. The real ledger pays
  continuously.
- The menu, stock and the kitchen's capacity are not in it. Residents here always find
  something to buy.
- The saver loses 14 % under today's rules because a three-day cap is less than a week's
  saving. Whether that is wanted is a decision about the cap, not about the pool.

## Next steps

1. Decide whether the pool code stays as an option or is removed. It is small and tested,
   and off by default.
2. Tie the allowance to the kitchen's capacity and the stock of the day.
3. Add the hash chain and a public page of totals.
4. Replace the invented residents with data from the first real users.
