"""
Testnet registration helper (SDK-based) — recycle/burn register.

WHY THIS EXISTS: as of 2026-06, `btcli subnet register --network test` fails because
the testnet runtime lacks a storage item the latest btcli expects
(`Swap.AlphaSqrtPrice not found`). The SDK works on testnet, so this script does the
recycle registration directly via `subtensor.burned_register`.

You need test TAO in the coldkey first (see Unit 3). This will prompt for your
coldkey password (registration is a coldkey action).

Usage:
    python register.py --wallet.name mywallet --wallet.hotkey miner1 --netuid 1
"""

import argparse
import bittensor as bt


def main() -> None:
    p = argparse.ArgumentParser(description="Recycle-register a hotkey via the SDK")
    p.add_argument("--wallet.name", dest="wallet_name", default="mywallet")
    p.add_argument("--wallet.hotkey", dest="wallet_hotkey", default="miner1")
    p.add_argument("--subtensor.network", "--network", dest="network", default="test")
    p.add_argument("--netuid", type=int, default=1)
    a = p.parse_args()

    wallet = bt.Wallet(name=a.wallet_name, hotkey=a.wallet_hotkey)
    st = bt.Subtensor(network=a.network)

    hk = wallet.hotkey.ss58_address
    if st.is_hotkey_registered(hotkey_ss58=hk, netuid=a.netuid):
        print(f"Already registered on netuid {a.netuid}. Nothing to do.")
        return

    bal = st.get_balance(wallet.coldkeypub.ss58_address)
    print(f"network={a.network} netuid={a.netuid} balance={bal}")
    print("Submitting recycle registration (will prompt for coldkey password)...")

    # burned_register = recycle register (the dTAO standard path).
    result = st.burned_register(wallet=wallet, netuid=a.netuid)

    if st.is_hotkey_registered(hotkey_ss58=hk, netuid=a.netuid):
        mg = st.metagraph(a.netuid)
        print(f"✅ Registered. UID = {mg.hotkeys.index(hk)} on netuid {a.netuid}")
    else:
        print(f"❌ Registration did not confirm. Result: {result}")


if __name__ == "__main__":
    main()
