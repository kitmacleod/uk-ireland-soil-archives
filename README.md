# UK and Ireland soil archives

A small Quarto website listing who holds physical soil samples from the UK and Ireland, what they cover, and how to ask for them.

## Change a collection

Each collection is one file in `collections/`. Edit the fields at the top of the file. The table, timeline, area grid and CSV are rebuilt from those fields, so each fact is entered once.

When a holder checks an entry, set `status: Confirmed by holder` and update `checked`.

To add a collection, copy an existing file. The build stops with a message if a required field is missing or a value is not recognised.

## Preview the site

Install [Quarto](https://quarto.org/docs/get-started/) 1.8 or later, and Python 3 with PyYAML (`pip install pyyaml`). Then run:

    quarto preview

## Publish

1. Make the repository public.
2. In Settings, open Pages and set the source to GitHub Actions.
3. In Actions, run "Build and publish".

The site counts visits with GoatCounter, under the code `uk-ireland-soil-archives`. The footer shows the total when "Allow adding visitor counts on your website" is on in GoatCounter settings.

After that, every change to `main` publishes itself. A link check runs on the first of each month.
