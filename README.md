# Jackson Hole Calendar

This is the source for jacksonholecalendar.com. The kids' programs calendar lives at jacksonholecalendar.com/kids.

## How it works

- `data/events.json` holds every listing and the "Not posted yet" list. It is the only file that changes when a program changes.
- `data/sources.json` lists the pages each organization posts on.
- `CRAWL_DIRECTIONS.md` explains how to read each source.
- `python3 build.py` rebuilds the site into the `docs` folder, including the calendar feeds that parents subscribe to.
- GitHub Pages serves the `docs` folder at jacksonholecalendar.com.

To update a listing, edit `data/events.json`, run `python3 build.py`, and commit both the data file and the `docs` folder.
