# Six Degrees of Wikipedia

**Exploring the small world phenomenon in Wikipedia.** My final-year dissertation project. It treats Polish Wikipedia as a knowledge graph, with articles as nodes and links as edges, and asks how short the routes between unrelated articles really are and what they pass through ("six degrees of separation").

The [project proposal](docs/proposal.pdf) sets out the research questions.

## How it works

1. **Search.** A breadth-first search finds a route between two random articles, reading each article's links from a local MongoDB copy of Polish Wikipedia. It stops after 8 hops or 3 minutes.
2. **Classify.** Each article on a route is mapped to a broad domain, such as Humanities or Politics & Government, using Wikipedia's category links.
3. **Analyse.** The analysis counts which domains lead to which, and how long routes stay within one domain.
4. **Label.** A small React app shows each intermediate article on a route, to be marked by hand as closer to the start article, the end article or neither.

## Project structure

```
wikigraph/
  search/          breadth-first search and title matching
  analysis/        domain classification and route statistics
  models/          graph, queue and category-to-domain mapping
web/
  backend/         Express server that reads and writes the route CSV
  frontend/        React labelling tool
results/
  all_paths/               statistics for all routes
  all_paths_same_domain/   statistics for the same-domain set
scripts/           batch runner for repeated searches
docs/              project proposal
main.py            runs one search
```

## Running it

Requires Python 3.12 or later, Node.js and MongoDB. Run Python commands from the repository root.

```bash
pip install -r requirements.txt
```

**Data is not included** because of its size. You need:

- a MongoDB database `plwiki` with a `pages` collection of parsed articles (sections, paragraphs, sentences and links)
- a SQLite database at `db_data/plwiki.sqlite` with the `page` and `categorylinks` tables
- a CSV of routes, one per line, at `output_data/all_paths.csv`

Run a search:

```bash
python main.py
```

Run the analysis, which writes CSV files to `visualization_data/`:

```bash
python -m wikigraph.analysis.data_analysis
```

For the labelling tool, put a route CSV at `web/backend/all_paths.csv`, then start the backend:

```bash
cd web/backend && npm install && node server.js
```

In a second terminal:

```bash
cd web/frontend && npm install && npm run dev
```

In the app, use the left arrow for "closer to the start", right for "closer to the end" and down for "neither".

## Licence

See [LICENSE](LICENSE).
