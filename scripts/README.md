# SDK helper scripts (testnet)

As of 2026-06, the **Bittensor testnet** chain runs a runtime the latest `btcli`
(9.22.3) can't read — `btcli wallet balance/overview/metagraph`, `btcli subnets list`
and `btcli subnet register` all fail on testnet with:

```
❌ An unknown error has occurred: Storage function "Swap.AlphaSqrtPrice" not found
```

`btcli` is fine on **mainnet** and for **local** wallet ops (`wallet create/list`).
Only **testnet chain queries** are affected. The **SDK (`bittensor` 10.x) works on
testnet**, so these scripts use it directly. They need only the SDK (already a
dependency of this repo) — no extra install.

| Script | Replaces (on testnet) | Run |
|---|---|---|
| `subnets.py` | `btcli subnets list` | `python scripts/subnets.py --open` |
| `status.py` | `btcli wallet balance` / `overview` (quick UID check) | `python scripts/status.py --wallet.name mywallet --wallet.hotkey miner1 --netuid 1` |
| `metagraph.py` | `btcli subnets metagraph` | `python scripts/metagraph.py --netuid 1 --wallet.name mywallet --wallet.hotkey miner1` |
| `register.py` | `btcli subnet register` | `python scripts/register.py --wallet.name mywallet --wallet.hotkey miner1 --netuid 1` |

All accept `--network finney` too. `register.py` needs test TAO in the coldkey
first (recycle registration) and will prompt for the coldkey password.

`subnets.py` also shows **used/max UIDs** per subnet (which `btcli subnets list`
doesn't), so you can pick one with open slots:
- `python scripts/subnets.py` — all subnets, sorted by netuid
- `python scripts/subnets.py --open` — only subnets with free slots, emptiest first
- `python scripts/subnets.py --netuid 1` — is this one full?

`metagraph.py` prints the full neuron table (UID, stake, trust, incentive,
dividends, emission, vpermit, active, updated, axon, hotkey) and marks your row
with `<-- you` when you pass `--wallet.name`/`--wallet.hotkey`:
- `python scripts/metagraph.py --netuid 1` — full table, sorted by stake
- `python scripts/metagraph.py --netuid 1 --top 20` — top 20 by stake
- `python scripts/metagraph.py --netuid 1 --sort uid` — sort by UID

When the testnet runtime catches up to btcli again, the normal `btcli` commands
will work and these become optional.
