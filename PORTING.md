# SDK 10.x Port — what changed and why

This is a fork of [`opentensor/bittensor-subnet-template`](https://github.com/opentensor/bittensor-subnet-template)
ported to **Bittensor SDK 10.x**. The upstream template (last updated Jan 2026) targets
SDK **9.x** and fails on 10.x. Verified working against **live testnet** on 2026-06-22
(`bittensor==10.4.1`, `bittensor-cli==9.22.3`, Python 3.12).

## Status

| Path | SDK 10.x |
|---|---|
| `neurons/miner.py` on testnet | ✅ works (config → connect → metagraph → register check → axon) |
| `neurons/validator.py` on testnet | ✅ works (same init path) |
| `--mock` offline mode | ⚠️ blocked by an **upstream SDK bug** in `bittensor.utils.mock` (`NeuronInfo` has no attribute `rank` in `neuron_for_uid_lite`). Not fixable in this repo — use real testnet. |

## Why the upstream template broke on SDK 10.x

**1. All lowercase class aliases were removed** (v10 → PascalCase). Fixed across 9 files:

| Removed in v10 | Replacement |
|---|---|
| `bt.subtensor` | `bt.Subtensor` |
| `bt.metagraph` | `bt.Metagraph` |
| `bt.wallet` | `bt.Wallet` |
| `bt.axon` | `bt.Axon` |
| `bt.dendrite` | `bt.Dendrite` |
| `bt.config` | `bt.Config` |
| `bt.MockWallet` | `bittensor_wallet.mock.get_mock_wallet()` |

(`bt.logging` and `bt.Synapse` are unchanged.)

**2. `bt.Config` no longer parses CLI args by default.** v10 added an env switch
`BT_NO_PARSE_CLI_ARGS` that **defaults to `"true"`**, so `bt.Config(parser)` ignores your
argparse args and returns only static DEFAULTS — which silently nulled out `--netuid`,
`--neuron.*`, `--wallet.name`, etc. Fixed in `template/utils/config.py` by setting
`os.environ.setdefault("BT_NO_PARSE_CLI_ARGS", "false")` before any config is built.
*This was the subtle one — symptoms looked like `config.neuron` being `None`.*

**3. Mock API renames** (in `template/mock.py`):
- `MockSubtensor.force_register_neuron(hotkey=, coldkey=)` → `hotkey_ss58=, coldkey_ss58=`
- `subnet_exists()` returns a truthy `MagicMock` in the v10 mock, so the guard
  `if not self.subnet_exists(...): self.create_subnet(...)` skipped creation. `create_subnet`
  is idempotent, so it's now called unconditionally.

**4. `setup.py`** — removed the dead `from pkg_resources import parse_requirements` import
(breaks on setuptools 81+ / Python 3.12+).

**5. `requirements.txt`** — added `bittensor>=10.4.1,<11` (upstream pinned nothing, so `pip`
would grab whatever and break).

## Other v10 API facts confirmed (used by this template, still valid)

`subtensor.metagraph(netuid)`, `subtensor.is_hotkey_registered(hotkey_ss58, netuid)`,
`subtensor.serve_axon(netuid, axon)`, `subtensor.set_weights(wallet, netuid, uids, weights, ...)`,
`subtensor.get_current_block()`, `axon.serve(netuid, subtensor)`, `axon.attach(...)`.
(Note for other ports: `subtensor.get_subnets()` was renamed to `all_subnets()`, though this
template doesn't use it.)
