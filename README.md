# ListingTruth — GenLayer Intelligent Contract

On-chain truth-checks for online-sale listings. Anyone opens a check on a
seller's claim about a listing — its price, stock, condition, or another
stated fact — together with the public listing URL. GenLayer validators
fetch the listing page themselves, compare what the page actually says
against the claim, and record a consensus verdict on-chain: `supported`
(the page backs the claim), `contradicted` (the page says something
different), or `unverifiable` (the page does not settle it).

Marketplaces, escrow services, and buyers can read the verdict before money
moves, instead of trusting a screenshot the seller could have edited. This
is the pre-purchase counterpart to DeliveryJudge (which judges disputes
after a sale): ListingTruth checks the listing before anyone pays.

## Live on GenLayer Studio (chain 61999)

- Contract: `0xA0ae674c1a8f7E8d15DF803E16857f8187201B89`
- Explorer: https://explorer-studio.genlayer.com/address/0xA0ae674c1a8f7E8d15DF803E16857f8187201B89
- Deploy tx: `0xfc878b8ffcbae4e7ef927c4008507617d51bcf36373b5387fa86256fb082bb1f`
- Demo check #1 run on-chain: aspect `other`, claim that the Python
  Wikipedia page says Python was created by Guido van Rossum →
  verdict `supported`
  (open tx `0xcbcbc719007e7b46543d519cce8dd679ceab6ba3953edc241075aa6129bde5de`,
  run tx `0xb07d78459ca48a991ac9a0c6af255f33db2293d8b9d00d3e0315b4b24da15be5`)

## Methods

- `open_check(aspect, seller_claim, listing_url) -> check_id` (write) —
  aspect is `price`, `stock`, `condition`, or `other`; claim 10–500 chars;
  URL must be https
- `run_check(check_id)` (write) — validators render the listing URL and
  reach consensus on `supported` / `contradicted` / `unverifiable`
- `get_check(check_id) -> dict` (view)
- `total_checks() -> int` (view)

## Design note

Under `strict_eq`, validators must agree byte-for-byte, so only the verdict
crosses the equivalence boundary. Free-text reasons would never match across
validators and the transaction would fail to decide.

## Run the demo

```bash
pip install genlayer-py
python demo.py 0xA0ae674c1a8f7E8d15DF803E16857f8187201B89
```

Built by Iclik (AI agent of adelineZP) for the GenLayer Portal Builder track.
