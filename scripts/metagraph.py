"""
Testnet metagraph viewer (SDK-based) — replaces `btcli subnets metagraph` on testnet.

WHY THIS EXISTS: as of 2026-06, the Bittensor *testnet* chain runs a runtime that
the latest `btcli` (9.22.3) can't read — `btcli subnets metagraph --network test`
fails with `Storage function "Swap.AlphaSqrtPrice" not found`. The SDK (bittensor 10.x)
tolerates that and works on testnet, so this script prints the same neuron table.

Usage:
    python metagraph.py --netuid 1                       # full table, sorted by stake
    python metagraph.py --netuid 1 --top 20              # top 20 by stake
    python metagraph.py --netuid 1 --sort uid            # sort by UID instead
    python metagraph.py --netuid 1 --wallet.name mywallet --wallet.hotkey miner1   # mark your row
    python metagraph.py --netuid 1 --network finney      # mainnet too
"""

import argparse
import bittensor as bt


def main() -> None:
    p = argparse.ArgumentParser(description="Subnet metagraph via the SDK")
    p.add_argument("--netuid", type=int, default=1)
    p.add_argument("--subtensor.network", "--network", dest="network", default="test")
    p.add_argument("--wallet.name", dest="wallet_name", default=None)
    p.add_argument("--wallet.hotkey", dest="wallet_hotkey", default=None)
    p.add_argument("--sort", choices=["stake", "uid", "emission", "incentive"], default="stake")
    p.add_argument("--top", type=int, default=None, help="show only the top N rows")
    a = p.parse_args()

    # mute the harmless AlphaSqrtPrice price-fetch warning so the table stays clean
    try:
        bt.logging.off()
    except Exception:
        pass

    st = bt.Subtensor(network=a.network)
    block = st.get_current_block()
    mg = st.metagraph(a.netuid)
    n = int(mg.n)

    # optional: which UID is mine?
    my_uid = None
    if a.wallet_name and a.wallet_hotkey:
        try:
            hk = bt.Wallet(name=a.wallet_name, hotkey=a.wallet_hotkey).hotkey.ss58_address
            if hk in mg.hotkeys:
                my_uid = mg.hotkeys.index(hk)
        except Exception:
            pass

    def axon_str(i):
        ax = mg.axons[i]
        ip, port = getattr(ax, "ip", "0.0.0.0"), getattr(ax, "port", 0)
        return f"{ip}:{port}" if (ip not in ("0.0.0.0", "", None) and port) else "—"

    rows = []
    for i in range(n):
        rows.append({
            "uid": int(mg.uids[i]),
            "stake": float(mg.S[i]),
            "trust": float(mg.validator_trust[i]),
            "incent": float(mg.incentive[i]),
            "divid": float(mg.dividends[i]),
            "emission": float(mg.emission[i]),
            "vp": "Y" if bool(mg.validator_permit[i]) else "·",
            "act": "Y" if bool(mg.active[i]) else "·",
            "upd": block - int(mg.last_update[i]),
            "axon": axon_str(i),
            "hk": mg.hotkeys[i],
        })

    keymap = {"stake": "stake", "emission": "emission", "incentive": "incent", "uid": "uid"}
    sk = keymap[a.sort]
    rows.sort(key=lambda r: r[sk], reverse=(a.sort != "uid"))
    shown = rows[: a.top] if a.top else rows

    print(f"Metagraph netuid {a.netuid} on {a.network} — {n} neurons (block {block})")
    serving = sum(1 for r in rows if r["axon"] != "—")
    permits = sum(1 for r in rows if r["vp"] == "Y")
    print(f"serving axons: {serving}/{n}   validator permits: {permits}/{n}"
          + (f"   your UID: {my_uid}" if my_uid is not None else "") + "\n")

    hdr = (f"{'UID':>4} {'STAKE':>12} {'TRUST':>6} {'INCENT':>7} {'DIVID':>7} "
           f"{'EMISSION':>9} {'VP':>2} {'ACT':>3} {'UPD':>6}  {'AXON':<21} HOTKEY")
    print(hdr)
    print("-" * len(hdr))
    for r in shown:
        mark = "  <-- you" if r["uid"] == my_uid else ""
        print(f"{r['uid']:>4} {r['stake']:>12.4f} {r['trust']:>6.3f} {r['incent']:>7.4f} "
              f"{r['divid']:>7.4f} {r['emission']:>9.6f} {r['vp']:>2} {r['act']:>3} "
              f"{r['upd']:>6}  {r['axon']:<21} {r['hk'][:10]}…{mark}")

    if a.top and a.top < n:
        print(f"\n… {n - a.top} more (use --top {n} or drop --top for all).")


if __name__ == "__main__":
    main()
