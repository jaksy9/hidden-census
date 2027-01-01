# Use the map with Claude or another AI

You ask in your own words, for example "How many people lived in Tuscany in 1600, and how sure is that?". The AI looks it up in the [open map](../open_map/README.md) and answers with the range, the old counts and their sources. The map runs on your own computer. It needs no key, and nothing you ask is sent to us.

There are two ways.

## 1. Open the repository in a coding agent

Works with Claude Code, Codex, Cursor and others. The agent reads [AGENTS.md](../AGENTS.md) and knows how to ask the map.

```
git clone https://github.com/jaksy9/hidden-census
cd hidden-census
pip install numpy pandas
```

Then start your agent in this folder and ask.

## 2. Connect it as a server (MCP)

Then the AI can ask the map in every chat, without the repository.

**Install it once.** You need [uv](https://docs.astral.sh/uv/getting-started/installation/), or Python 3.11 or newer with pip.

```
uv tool install git+https://github.com/jaksy9/hidden-census
```

or `pip install git+https://github.com/jaksy9/hidden-census`. Try it: `hidden-census people Florence 1600`.

**Claude Code**

```
claude mcp add --scope user hidden-census -- hidden-census mcp
```

**Claude Desktop.** Open Settings, "Desktop app", "Manage" next to Extensions, "Local MCP servers", "Edit config". Add this inside the outer braces of the file, then quit and reopen Claude:

```json
"mcpServers": {
  "hidden-census": {
    "command": "/full/path/to/hidden-census",
    "args": ["mcp"]
  }
}
```

`which hidden-census` (Mac, Linux) or `where hidden-census` (Windows) shows the full path. On Windows, write every backslash twice.

**Other programs** (Cursor, VS Code, Codex and more) take the same command and argument, `hidden-census` and `mcp`, in their own settings for MCP servers.

**It does not work in the browser or on the phone**, because the map runs on your computer.

## What the AI can ask

| Tool | Answer |
|---|---|
| `people` | people of a region, a larger region, a country or several places together in a year, with range, evidence and sources |
| `people_over_time` | the same for all 14 years of the map (every century up to 1800, then 1850, 1900, 1950, 2000 and 2020), or for the years you want |
| `list_regions` | the regions of a country with their numbers |
| `old_counts` | the counts behind a region, with source, link and licence |
| `great_disasters` | the plagues, wars and famines that the map knows, in Europe from 1315 and in East Asia from 1853 on, with losses and sources |
| `compare_with_hyde` | where the map and HYDE differ |
| `hide_a_count` | takes a count away, works it out from the others, and shows how far the map is off |
| `how_reliable` | the map's record on hidden counts, by country, and its weak points |

## Questions to try

- How many people lived in Tuscany in 1600? How sure is that, and what does it rest on?
- Which regions of Spain lost the most people between 1600 and 1700, and is that a finding or noise?
- How many people lived in Tuscany in 1340, 1351 and 1377?
- Where do HYDE and this map differ most in China around 1400? Which counts speak for one or the other?
- I study Yorkshire. Which old counts are there, and what exactly did they count?

## Check the AI

An AI can still misread an answer. Ask it for the range and the source. `hidden-census people <region> <year>` shows the same numbers without an AI.
