"""
Testnet status helper (SDK-based).

WHY THIS EXISTS: as of 2026-06, the Bittensor *testnet* chain runs a runtime that
the latest `btcli` (9.22.3) can't read — `btcli wallet balance/overview/metagraph`
fail with `Storage function "Swap.AlphaSqrtPrice" not found`. The SDK (bittensor 10.x)
tolerates that and works on testnet, so this script replaces those btcli queries.

Usage:
    python status.py --wallet.name mywallet --wallet.hotkey miner1 --netuid 1
    python status.py --network finney ...        # works on mainnet too
"""

import argparse
import bittensor as bt


def main() -> None:
    p = argparse.ArgumentParser(description="Wallet/subnet status via the SDK")
    p.add_argument("--wallet.name", dest="wallet_name", default="mywallet")
    p.add_argument("--wallet.hotkey", dest="wallet_hotkey", default="miner1")
    p.add_argument("--subtensor.network", "--network", dest="network", default="test")
    p.add_argument("--netuid", type=int, default=1)
    a = p.parse_args()

    wallet = bt.Wallet(name=a.wallet_name, hotkey=a.wallet_hotkey)
    st = bt.Subtensor(network=a.network)
    print(f"network        : {a.network}  (block {st.get_current_block()})")

    ck = wallet.coldkeypub.ss58_address
    hk = wallet.hotkey.ss58_address
    print(f"coldkey        : {ck}")
    print(f"hotkey         : {hk}")
    print(f"free balance   : {st.get_balance(ck)}")

    registered = st.is_hotkey_registered(hotkey_ss58=hk, netuid=a.netuid)
    print(f"registered on netuid {a.netuid}: {registered}")
    if registered:
        mg = st.metagraph(a.netuid)
        uid = mg.hotkeys.index(hk)
        print(f"  UID          : {uid}")
        print(f"  subnet size  : {mg.n} neurons")
        print(f"  your stake   : {float(mg.S[uid]):.6f}")


if __name__ == "__main__":
    main()
