# Telegram History Exporter

A resilient Telegram History Exporter/archiver built with Telethon.  
Fetches messages (text, photos, documents), saves metadata to JSON, and resumes safely using a state file.

## Features
- Stream messages from a channel or chat using Telethon.
- Save message metadata (id, date, text, file info) to `channel_records.json`.
- Resume from the last processed message using `msg_last_state.json`.
- Handles `FloodWaitError` and includes retry logic.
- Logging to console and `telegram_scraper.log`.

## Requirements
- Python 3.10+
- `telethon`
- `python-decouple`

> Use integer `API_ID` and string `API_HASH` from [https://my.telegram.org](https://my.telegram.org).
> `SOURCE_CHANNEL` can be a username like `@channelname` or numeric ID.

## Files
- `main.py` — main script
- `requirements.txt` — dependencies
- `.env` — environment variables (not committed)
- `channel_records.json` — output file (created automatically)
- `msg_last_state.json` — state file (created automatically)
- `telegram_scraper.log` — runtime log

## ⚙️ Setup with Virtual Environment (venv)

1. **Clone this repository** (or copy the script to your project folder).

   ```bash
   git clone https://github.com/MehediMK/telegram_history_exporter.git
   cd telegram_history_exporter
   ```

2. **Create a virtual environment**:

   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:

   * On **Linux / macOS**:

     ```bash
     source venv/bin/activate
     ```
   * On **Windows (PowerShell)**:

     ```powershell
     venv\Scripts\Activate
     ```

4. **Install dependencies** inside the venv:

   ```bash
   pip install -r requirements.txt
   ```

## Example `.env`
```env
API_ID = "your_telegram_api_id"
API_HASH = "your_telegram_hash_api"

SOURCE_CHANNEL = "source_channel"

SESSION_NAME = "session"

OUTPUT_FILE = "channel_records.json"
STATE_FILE = "msg_last_state.json"

LOG_FILE = "telegram_scraper.log"

---
telethon>=1.31.0
python-decouple>=3.8
```

## Usage

```bash
python main.py
```

The script will:

* append records to `channel_records.json`
* update `msg_last_state.json` with the last processed message ID
* write logs to `telegram_scraper.log`

## Notes & Tips

* Keep your Telethon session file (e.g., `session.session`) private.
* Respect Telegram Terms of Service. Only scrape channels you are authorized to.
* If you encounter frequent `FloodWaitError`, increase the delay between requests.
* Records are saved immediately to minimize data loss. You can batch-save if needed.

## Troubleshooting

* `ValueError` reading `API_ID`? Ensure `API_ID` is an integer in `.env`.
* `telethon.errors.rpcerrorlist.FloodWaitError`: the script will automatically wait before retrying.
* `PermissionError` writing files: check file/directory permissions.

## Contributing

PRs & issues welcome:

1. Fork the repository.
2. Create a branch (`feature/your-feature`).
3. Add tests and documentation.
4. Open a PR.

## License

MIT License — see `LICENSE` for details.


