# Merlin Digital

My Flask portfolio brings seven pinned projects together. The [website](https://merlindigital.net) is the integration point. Each entry in `projects.json` pins one Git commit.

## Edit the site

To hide a card from the homepage and `/projects`, add `listed: false` alongside `order` in the article header. Remove that line to restore the card. The article URL and Markdown remain public.

Edit a Markdown file under `posts/`. Each starts with YAML followed by a blank line. Keep the filename stable because it becomes the article URL. Use `section: games` or `section: interests` to move a card out of Selected projects. Use the cover basename, with `format: png` for PNGs. Only trusted authors should supply Markdown since articles can contain HTML.

The CV template, downloadable CV and three water sports photos are intentionally absent. The public test build substitutes a blank CV and a generated world map. Never commit task data, authentication material, original photo libraries or private configuration.

## Recreate an integration build

Use a clean checkout, Python 3.12, Git and Node 22 on Linux. Start in the repository root. Output directories must be new for each build.

```sh
python3 -m venv .tools
source .tools/bin/activate
python -m pip install -r requirements.lock pytest==9.2.0 playwright==1.66.0
python -m playwright install --with-deps chromium --only-shell
python ci/build.py checkout
python ci/build.py assemble
bash ci/test.sh
python ci/drills.py
```

The browser checks run against a disposable server and SQLite database. To preview the assembled pages with their games, run `python -m flask --app ci.test_browser:app run`. The public build is for QA. It tests the AMO article and launch link. The private game workflow and Jenkins exercise the real browser game. Only the release agent adds private content.

## Shipping changes

1. Push a project branch, confirm its independent tests pass and merge it to main. The website’s update workflow checks the six public projects twice an hour. For the private AMO beta, follow the [artifact staging steps](infra/README.md#amo-browser-beta). It only proposes a revision with a successful push test for that same commit.
2. Review the version diff, run integration and merge the website PR. For an article-only change start here. Protect main with the integration check, require pull requests and allow a solo maintainer to merge without an additional review.
3. Jenkins checks main every two minutes. It assembles the candidate, runs the same checks, retains the tested archive and switches the current release. Check [health](https://merlindigital.net/health) and [the revision list](https://merlindigital.net/build).

See [the operations guide](infra/README.md) for configuration, recovery and rehearsal instructions.
