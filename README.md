# Monero Public Nodes Dashboard

A fast, zero-dependency, mobile-friendly directory for discovering and connecting to active Monero (XMR) public remote nodes across **Clearnet**, **Tor (`.onion`)**, and **I2P (`.b32.i2p`)**.

**Live Directory:** https://nodes.xmr.support/ ([中文版](https://nodes.xmr.support/zh/))

[![Monero Nodes](assets/img/og-image.png)](https://nodes.xmr.support/)

## Overview
This single-page application parses hourly-updated node feeds from community aggregators ([monero.fail/nodes.json](https://monero.fail/nodes.json)) so newcomers and experienced Monero users can quickly find, filter, and paste operational RPC endpoints into their wallets without syncing a full blockchain locally.

### Features
- **Multi-Network Support:** Organizes endpoints across **Clearnet**, **Tor (Onion)**, and **I2P** tabs with live network counts.
- **Smart Filters & Random Picker:** Instant search by URL, hostname, or port (`/` shortcut), quick filters for **HTTPS / SSL**, **Web / CORS** (`web_compatible`), and **Restricted RPC (`18089`)**, plus a **Pick Random Node** button to distribute load.
- **Wallet Connection Helper:** Splits any node into **Hostname**, **Port**, and **SSL / TLS** status for one-click copying, plus an on-demand **Test RPC** (`get_info`) check for Clearnet HTTPS nodes.
- **Newcomer Onboarding:** Interactive step-by-step setup guides for **Cake Wallet**, **Feather Wallet**, **Monero GUI**, and **Monerujo**, alongside a clear remote-node privacy & security guide.
- **Bilingual UI & SEO:** Full **English** and **简体中文** support ([`/`](https://nodes.xmr.support/) and [`/zh/`](https://nodes.xmr.support/zh/)), static crawlable HTML snapshots, and zero build tools.

## Use Case
* **"Why do I need a remote node?"**
  A remote node allows lightweight wallets (like Cake Wallet, Feather Wallet, Monerujo, or Monero GUI in simple mode) to validate and broadcast transactions without downloading the entire Monero blockchain locally.
  Select any node on https://nodes.xmr.support/ to copy its hostname, port, and SSL setting straight into your wallet.

*Note: Since volunteer-run node availability fluctuates, this dashboard does not guarantee uptime. Always verify sync status in your wallet, and consider running your own local full node when ready for maximum sovereignty.*

## Donate

If you find this project useful, consider supporting its development with Monero:

<p align="center">
  <img src="assets/img/donate-qr.png" alt="Monero Donation QR Code" width="200" />
</p>

```
85sEQjYXj59VKipYej8bciK7eNLQmekFyUPFGuJfGvTDYdKfWQZAVy6fbQDrPU9nbhSoZda19d1hmZmyVEBbnW8QLuCGGuR
```

## License
This project is licensed under the **GNU General Public License v3.0 (GPL-3.0)**.

GPLv3 is a strong open-source copyleft license that guarantees your right to freely copy, modify, and distribute this software, provided you include the original copyright notice (`tczee36`), distribute any modifications under the identical GPL-3.0 license, and make your modified source code available to all users.

If you wish to embed, integrate, or use this project into a **proprietary or closed-source commercial product** (where you do not wish to publish your product's source code), you must contact the author beforehand to negotiate and purchase an alternate commercial license. See the [LICENSE](LICENSE) file for the full text.
