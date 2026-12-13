# Danbasasa Global Enterprises (DGE) — Offline Shop Manager

This is a separate project and does not change the existing Streamlit online app.

## Included in this starter build
- Local SQLite database stored on the phone
- Default products and opening quantities
- Buy stock and sell stock
- Prevents selling more than available stock
- Stock balance
- Daily purchase and sales totals
- Recent transaction records
- Add products

## Default catalogue
| Product | Buy | Sell | Opening stock |
|---|---:|---:|---:|
| Kowa | ₦13,000 | ₦15,500 | 15 |
| Kaikai | ₦4,000 | ₦5,000 | 10 |
| Bultu | ₦3,200 | ₦4,000 | 20 |
| Dissa alkama | ₦17,500 | ₦19,000 | 10 |
| Ice | ₦650 | ₦1,000 | 100 |
| Hakki karami | ₦2,500 | ₦3,000 | 20 |
| Babba hakki | ₦4,000 | ₦5,000 | 10 |
| Cement | ₦11,800 | ₦12,000 | 20 |

Total opening stock: 205 bags/units.

## Build
This project uses Kivy and Buildozer. Android APK compilation is normally done on a Linux computer using `buildozer android debug`. The first build downloads Android build tools and therefore needs internet; the installed shop app works offline.

## Not yet included
PDF reports, printable/PDF receipts, product deletion and database backup/export are not yet implemented. This is a starter version for the first build-and-test stage, not the finished release.
