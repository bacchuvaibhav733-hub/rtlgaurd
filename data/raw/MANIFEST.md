# Raw corpus manifest

This file enumerates the open-source Verilog designs used as the **benign**
baseline corpus. Each entry records the upstream source, license, and
files consumed.

| Design | Upstream | License | Files | Purpose |
|---|---|---|---|---|
| AES-128 reference | Adapted from FIPS-197 pseudocode (public domain) | Public domain | `rtl/targets/aes128/*.v` | Crypto core baseline |
| UART TX/RX       | Public-domain textbook implementations | Public domain | `rtl/targets/uart/*.v`   | Communication baseline |
| Sync FIFO        | Adapted from open Verilog examples | MIT | `rtl/targets/fifo/*.v`   | Storage baseline |
| PicoRV32 subset  | Inspired by YosysHQ/picorv32 (ISC) | ISC | `rtl/targets/picorv32_subset/*.v` | CPU core baseline |

## How to extend

1. Add a new directory under `rtl/targets/<your_design>/` containing one
   or more `.v` files. **Do not** commit entire upstream projects.
2. Append a row to the table above with the source URL and license.
3. Re-run `make pipeline` to retrain the model with the new design.
4. Open a PR — the CI will lint the new files and verify they parse.
