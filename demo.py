#!/usr/bin/env python3
"""End-to-end demo: open a check, run it, read the verdict back on-chain.

Usage: python demo.py <contract_address>
"""
import json, sys
from genlayer_py import create_client, create_account, studionet

import os
KEY = os.environ["GENLAYER_PRIVATE_KEY_FILE"]
ADDR = sys.argv[1]
acct = create_account(open(KEY).read().strip())
c = create_client(chain=studionet, account=acct)
print("SCHEMA", json.dumps(c.get_contract_schema(ADDR), default=str)[:800], flush=True)
print("TOTAL_BEFORE", c.read_contract(address=ADDR, function_name="total_checks", args=[]), flush=True)


def write(fn, args):
    est = c.estimate_transaction_fees_for_write(address=ADDR, function_name=fn, account=acct, args=args)
    fees = {"distribution": est["distribution"], "feeValue": est["feeValue"]}
    tx = c.write_contract(address=ADDR, function_name=fn, account=acct, args=args, fees=fees)
    print(fn, "TX", tx, flush=True)
    r = c.wait_for_transaction_receipt(tx, wait_until="decided", interval=5000, retries=60)
    print(fn, "STATUS", r.get("status") if isinstance(r, dict) else getattr(r, "status", None), flush=True)
    return tx


# Demo claim that the public page clearly supports: the Python article's
# opening states Python was designed/created by Guido van Rossum.
write("open_check", [
    "other",
    "The seller claims this page says the Python programming language was created by Guido van Rossum.",
    "https://en.wikipedia.org/wiki/Python_(programming_language)",
])
total = c.read_contract(address=ADDR, function_name="total_checks", args=[])
check_id = str(total)
print("CHECK_OPEN", c.read_contract(address=ADDR, function_name="get_check", args=[check_id]), flush=True)
write("run_check", [check_id])
print("CHECK_DONE", c.read_contract(address=ADDR, function_name="get_check", args=[check_id]), flush=True)
print("TOTAL_AFTER", c.read_contract(address=ADDR, function_name="total_checks", args=[]), flush=True)
