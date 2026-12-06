# PyStockManager

An early-stage, local-first inventory and sales manager for small businesses and independent entrepreneurs. Built with Python, Tkinter and SQLite. No subscription or external service is required.

## Features
- Product catalog and stock tracking
- Purchases with shipping/import costs and weighted average unit cost
- Sales with stock validation
- Operating expenses and lifetime financial summaries
- Transaction history and local database

## Getting started
Install Python 3.10 or newer with Tkinter (included in the standard Windows installer; on some Linux distributions install `python3-tk`). From the project folder:

```sh
python app.py
```

The application creates `.pystockmanager.db` in your home directory. Use a single currency in whole units (for example, Paraguayan guaraníes). Average cost is rounded to the nearest whole unit. Back up the database while the app is closed.

## Tests
```sh
python -m unittest discover -s tests -v
```

## Status and limitations
This is an initial prototype, not an established community project. Financial totals are lifetime estimates; all transactions are assumed paid immediately. No tax accounting, authentication, customer/supplier records, multi-user support or transaction editing is implemented yet. Not intended to replace professional accounting software.

## Roadmap
- Customer and supplier records
- CSV export and date filters
- Transaction corrections and backup tools
- Spanish localization and improved accessibility

Contributions are welcome. See CONTRIBUTING.md.

## License
MIT, subject to the terms in LICENSE.
