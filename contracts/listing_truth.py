# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

import json
from dataclasses import dataclass
from genlayer import *


@allow_storage
@dataclass
class Check:
    id: str
    requester: str
    aspect: str
    seller_claim: str
    listing_url: str
    checked: bool
    verdict: str
    reason: str


class ListingTruth(gl.Contract):
    """On-chain truth-checks for online-sale listings.

    Anyone can open a check on a seller's claim about a listing (its price,
    stock, condition, or another stated fact) together with the public
    listing URL. GenLayer validators fetch the listing page themselves,
    compare what the page actually says against the claim, and record a
    consensus verdict on-chain: "supported" (the page backs the claim),
    "contradicted" (the page says something different), or "unverifiable"
    (the page does not settle it). Marketplaces, escrow services, and
    buyers can read the verdict before money moves, instead of trusting a
    screenshot the seller could have edited.
    """

    checks: TreeMap[str, Check]
    check_count: u256

    def __init__(self):
        self.check_count = 0

    @gl.public.write
    def open_check(self, aspect: str, seller_claim: str, listing_url: str) -> str:
        if aspect not in ("price", "stock", "condition", "other"):
            raise Exception("aspect must be price, stock, condition, or other")
        if len(seller_claim) < 10 or len(seller_claim) > 500:
            raise Exception("seller_claim must be 10-500 characters")
        if not listing_url.startswith("https://"):
            raise Exception("listing_url must be https")
        if len(listing_url) > 500:
            raise Exception("listing_url too long")
        self.check_count += 1
        check_id = str(self.check_count)
        self.checks[check_id] = Check(
            id=check_id,
            requester=gl.message.sender_address.as_hex,
            aspect=aspect,
            seller_claim=seller_claim,
            listing_url=listing_url,
            checked=False,
            verdict="",
            reason="",
        )
        return check_id

    def _verify(self, aspect: str, seller_claim: str, listing_url: str) -> dict:
        def fetch_and_verify() -> str:
            page = gl.nondet.web.render(listing_url, mode="text")[:6000]
            task = f"""You are verifying a seller's claim about an online listing.

Aspect being checked: {aspect}
Seller's claim: {seller_claim}

Listing page content:
{page}

Compare the claim against what the page actually says. Respond only in JSON:
{{
    "verdict": str, // "supported" if the page backs the claim, "contradicted" if the page says something different, "unverifiable" if the page does not settle it
    "reason": str // one short sentence grounded in the page
}}
Only JSON, no other words."""
            result = gl.nondet.exec_prompt(task, response_format="json")
            # Validators must agree byte-for-byte under strict_eq, so only the
            # verdict crosses the equivalence boundary; free-text reasons
            # would never match across validators.
            return json.dumps({"verdict": str(result.get("verdict", "unverifiable")).lower()})

        return json.loads(gl.eq_principle.strict_eq(fetch_and_verify))

    @gl.public.write
    def run_check(self, check_id: str) -> None:
        check = self.checks[check_id]
        if check.checked:
            raise Exception("check already run")
        outcome = self._verify(check.aspect, check.seller_claim, check.listing_url)
        verdict = str(outcome.get("verdict", "unverifiable")).lower()
        if verdict not in ("supported", "contradicted", "unverifiable"):
            verdict = "unverifiable"
        check.checked = True
        check.verdict = verdict
        check.reason = "Verdict by GenLayer validator consensus on the listing URL."
        self.checks[check_id] = check

    @gl.public.view
    def get_check(self, check_id: str) -> dict:
        c = self.checks[check_id]
        return {
            "id": c.id,
            "requester": c.requester,
            "aspect": c.aspect,
            "seller_claim": c.seller_claim,
            "listing_url": c.listing_url,
            "checked": c.checked,
            "verdict": c.verdict,
            "reason": c.reason,
        }

    @gl.public.view
    def total_checks(self) -> int:
        return int(self.check_count)
