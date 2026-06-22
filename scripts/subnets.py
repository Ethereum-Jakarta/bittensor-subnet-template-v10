"""
Testnet subnet lister (SDK-based) — replaces `btcli subnets list` on testnet.

WHY THIS EXISTS: as of 2026-06, the Bittensor *testnet* chain runs a runtime that
the latest `btcli` (9.22.3) can't read — `btcli subnets list --network test` fails
with `Storage function "Swap.AlphaSqrtPrice" not found`. The SDK (bittensor 10.x)
tolerates that and works on testnet, so this script replaces that btcli query.

It also does something btcli's plain list doesn't: it shows how FULL each subnet is
(used/max UIDs) so you can pick a subnet that still has open slots to register into.

Usage:
    python subnets.py                      # all subnets, used/max, sorted by netuid
    python subnets.py --open               # only subnets with free slots, emptiest first
    python subnets.py --netuid 1           # highlight one subnet's fill level
    python subnets.py --network finney     # works on mainnet too
"""

import argparse
import bittensor as bt


def _to_map(st, name):
    """query_map a Subtensor storage map -> {netuid: int}."""
    out = {}
    for k, v in st.query_map_subtensor(name):
        kk = k.value if hasattr(k, "value") else int(k)
        vv = v.value if hasattr(v, "value") else int(v)
        out[int(kk)] = int(vv)
    return out


def main() -> None:
    p = argparse.ArgumentParser(description="List testnet subnets + fill level via the SDK")
    p.add_argument("--subtensor.network", "--network", dest="network", default="test")
    p.add_argument("--netuid", type=int, default=None,
                   help="highlight a single subnet's fill level")
    p.add_argument("--open", action="store_true", dest="open_only",
                   help="show only subnets with free slots, emptiest first")
    a = p.parse_args()

    # The SDK logs a harmless AlphaSqrtPrice warning while fetching prices; quiet it
    # so the table stays readable. Subnet data itself comes back fine.
    try:
        bt.logging.off()
    except Exception:
        pass

    st = bt.Subtensor(network=a.network)
    print(f"network : {a.network}  (block {st.get_current_block()})")

    # names (one call); fill levels (two batched map calls — all subnets at once)
    names = {}
    try:
        for s in st.all_subnets():
            names[int(s.netuid)] = (s.subnet_name or "").strip()
    except Exception:
        pass
    used = _to_map(st, "SubnetworkN")
    cap = _to_map(st, "MaxAllowedUids")

    rows = []
    for nuid in sorted(used):
        c, m = used[nuid], cap.get(nuid, 0)
        rows.append((nuid, names.get(nuid, ""), c, m, m - c))

    open_count = sum(1 for r in rows if r[4] > 0)
    print(f"{len(rows)} subnets total — {open_count} with open slots\n")

    if a.netuid is not None:
        match = [r for r in rows if r[0] == a.netuid]
        if not match:
            print(f"netuid {a.netuid} not found on {a.network}.")
            return
        nuid, nm, c, m, free = match[0]
        tag = "FULL — registrasi mendepak miner skor terendah" if free <= 0 else f"{free} slot kosong"
        print(f"netuid {nuid} ({nm or '—'}): {c}/{m} used → {tag}")
        return

    display = [r for r in rows if r[4] > 0] if a.open_only else rows
    if a.open_only:
        display.sort(key=lambda r: r[4], reverse=True)  # emptiest first

    print(f"{'netuid':>6}  {'name':<18} {'used/max':>9}  {'free':>5}")
    print(f"{'-'*6}  {'-'*18} {'-'*9}  {'-'*5}")
    for nuid, nm, c, m, free in display:
        flag = "  FULL" if free <= 0 else ""
        print(f"{nuid:>6}  {(nm or '—')[:18]:<18} {c:>4}/{m:<4}  {free:>5}{flag}")

    if not a.open_only:
        emptiest = sorted(rows, key=lambda r: r[4], reverse=True)[:5]
        hint = ", ".join(f"{r[0]} ({r[4]} free)" for r in emptiest)
        print(f"\nSubnet paling kosong (banyak slot): {hint}")


if __name__ == "__main__":
    main()
