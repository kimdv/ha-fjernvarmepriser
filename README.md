# Fjernvarmepriser DK

![Fjernvarmepriser DK](custom_components/fjernvarmepriser/brand/icon.png)

Offline Danish district heating prices for the Home Assistant Energy dashboard.
The first development version covers [Galten Varmeværk](https://www.galten-varmevaerk.dk/oekonomi/priser/)
from July 2026 through December 2027. No account or meter access is needed.

## Setup

1. In Home Assistant 2027.1 or later, open Settings → Marketplace → Add from link.
   Use https://github.com/kimdv/ha-fjernvarmepriser and choose Integration.
   This project is in development and has not been submitted to the catalog.
2. Install the integration and restart Home Assistant if prompted.
3. Under Settings → Devices & services, add Fjernvarmepriser DK and select your supplier.
4. In Energy, select your existing heat consumption meter and use the new
   Fjernvarmepris sensor as its current price entity.

The sensor reports the variable rate including VAT in DKK/kWh. It excludes
fixed fees and cooling adjustments. It switches at Danish midnight and becomes
unavailable outside the published tariff periods. Install integration updates
to receive new rates. Updating the catalog does not recalculate past costs.

## Development

Use Python 3.14 and install the dependencies in requirements-dev.txt in a virtual
environment. Run `python -m pytest` and `ruff check .` from the repository root.
Each tariff in providers.json must reference its official source, use inclusive
dates and specify the VAT-inclusive DKK/MWh price in chronological order.

## License

[MIT](LICENSE)
