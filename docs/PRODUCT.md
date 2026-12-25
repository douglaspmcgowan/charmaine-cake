# Product

**What it is.** A website for Charmaine's custom cakes: a gallery of the 54 cakes, and an order that a visitor fills in one question at a time.

**Who it is for.** People who want a custom cake for an occasion, most of them on a phone, who have not ordered one before. And Charmaine, who gets an order with everything needed to answer it.

**Why it exists.** Her cakes are sculptures in sugar. A normal website puts photographs of them in boxes. This one is made of the same materials as the cakes, so the first thing a visitor sees is what she does.

**What it does not do.** It takes no payment, shows no prices, gives no dates as free and promises nothing in her name. Those need her answers first.

**Waiting for Charmaine**

| Needed | Where it goes | Until then |
|---|---|---|
| The email or phone number for orders | `ORDER` in `web/settings.js` | visitors copy or share the finished order themselves |
| Flavours and prices | a new step in `web/js/order.js` | not mentioned |
| Her approval of the names and details of the cakes | `web/js/cakes.js` | written from her own photographs |

What it should look and feel like is in [INTENT.md](INTENT.md).
