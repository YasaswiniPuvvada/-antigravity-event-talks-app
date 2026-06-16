 # 🚀 BigQuery Release Pulse

    **BigQuery Release Pulse** is a sleek, real-time web dashboard that aggregates, parses, and shares official Google BigQuery
  release notes.

    Built with a modern, glassmorphic dark-theme UI, it turns Google Cloud's RSS feed into an interactive, clean interface for
  developers to track features, deprecations, and bug fixes.

    ---

    ## ✨ Key Features

    - **🔄 Auto-Sync**: Fetches the official Google Cloud BigQuery RSS feed automatically.
    - **⚡ Smart Parsing**: Automatically parses updates and classifies them into *Features*, *Issues*, or *Deprecations*.
    - **💾 Local Caching**: Fast 15-minute in-memory cache to ensure quick loading times.
    - **🔍 Quick Search & Filter**: Real-time keyword search and category filtering.
    - **🐦 Instant Sharing**: Share updates directly to Twitter/X with pre-formatted templates and character-limit indicators.

    ---

    ## 📂 Project Structure

    - **`app.py`**: Backend Flask web server and feed parser engine.
    - **`templates/index.html`**: Single-page frontend dashboard (HTML/CSS/JS).
    - **`requirements.txt`**: Project dependencies (`flask`, `requests`, `beautifulsoup4`).
