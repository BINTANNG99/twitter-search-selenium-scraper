# Twitter Search Scraper with Selenium

This Python script collects posts returned by Twitter's live search page through a user-controlled Chrome session connected with Selenium.

For each collected post, it attempts to save:

```text
username
handle
content
likes
retweets
replies
timestamp
```

Rows are written incrementally to a timestamped CSV inside `data/`.

## How the script works

The script expects Chrome to already be running with remote debugging on port 9222. Selenium attaches to:

```text
127.0.0.1:9222
```

The Selenium Python API exposes a Chromium debugger-address option for connecting to an existing DevTools instance: https://www.selenium.dev/selenium/docs/api/py/_modules/selenium/webdriver/chromium/options.html

After the user logs in manually, the script asks for a search term and a maximum number of posts. It opens:

```text
https://twitter.com/search?q=<search_term>&f=live
```

then repeatedly scrolls, locates `article[data-testid="tweet"]`, extracts visible fields, and deduplicates records in memory using the combination of handle and timestamp.

## Limitations

This is DOM scraping, not an API client. It depends on Twitter's current page structure and `data-testid` attributes. A front-end change can break extraction without any change to the Python environment.

The search term is inserted directly into the URL without URL encoding. Characters such as spaces, `#`, `&`, or other reserved characters can change the request semantics. The script should use URL encoding before being treated as reliable for arbitrary search strings.

The metrics extraction is also fragile. It looks for `data-testid` values named exactly `likes`, `retweets`, and `replies`. If the live DOM uses different identifiers or accessible labels, the script silently keeps the default value `"0"`.

Deduplication uses:

```text
handle + timestamp
```

rather than a platform post ID. Two distinct posts from the same account with an identical timestamp representation could be treated as duplicates. The code does not preserve the post URL or ID, so duplicates and traceability cannot be audited later from the CSV alone.

The scraper does not record whether the requested maximum was reached because search results were exhausted, because the page failed to load, or because the DOM selectors stopped matching. It stops after ten iterations with no newly processed posts.

## Privacy and publication

The generated CSV contains usernames, handles, post text, engagement counts, and timestamps. Those are user-linked records. Do not publish collected CSV files automatically with the source code.

The script does not contain a hard-coded password, session cookie, or API token. It relies on the already authenticated browser session.

## Running

Install Selenium:

```bash
pip install -r requirements.txt
```

Start Chrome with remote debugging, log in manually, then run:

```bash
python twitter_search_scraper.py
```
