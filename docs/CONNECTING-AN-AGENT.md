# Connecting an assistant to Scholion

Scholion runs on the machine that holds the data. There is **no account, no key,
no token and no credential of any kind**, and no service to authenticate
against — there is nothing to authenticate to. If a program asks you for a
«Scholion credential», see [When something asks for a key](#when-something-asks-you-for-a-key)
below: it is not Scholion, and this page says what it is instead.

The product answers this question itself, so nothing here has to be taken on
trust:

```bash
scholion capabilities --json | python3 -m json.tool | head -40
```

The `access` block lists every door, what each one costs, which environment
variables the build reads, and — derived from the source rather than promised —
that none of them holds a secret.

---

## Several doors, one engine

The heading used to count them, and the count went stale twice: a fifth door
arrived with the tool server and a sixth with the skill folder, while the word
stayed «four». `scholion capabilities --json` answers with the list, derived from
the build — this table is the readable copy of it.

| Door | Reach it with | Use it when |
|---|---|---|
| **Command line** | `scholion <command>` | the assistant can run shell commands |
| **MCP server** | `scholion mcp` | the assistant speaks the Model Context Protocol |
| **Skill folder** | copy the skill folder to ~/.agents/skills/scholion/ | the host reads skills from that shared path and has no plugin mechanism of its own |
| **Ouroboros tools module** | `import scholion.ouroboros_tools` | a classic Ouroboros checkout |
| **Ouroboros Hub skill** | the `scholion` skill | Ouroboros Hub — plus the embedded **Scholion** web application on the Widgets page, using the same selected profile as the tools |
| **Agent Plugins package** | import the folder agent-plugin/ into a client that reads Agent Plugins, or install it as a Claude plugin | ChatGPT desktop, Codex, Cursor, VS Code, GitHub Copilot, Kiro, Claude Code, Cowork — one import brings the tools and the instruction that governs them together |

There is also `scholion serve` — a local web page for a person, bound to
`127.0.0.1`. It is not an assistant surface and has no API.

All of them run the same engine, so an answer does not depend on which door it
came through. Pick by what the host can do, not by what you want to ask.

### The embedded Ouroboros interface

The Scholion Widgets card can create a profile or explicitly connect an existing
one, then opens the installed web application. Its visual interface is for the
person; model tools keep their own declared permissions. A host-supervised local
companion and the authenticated module bridge share the tools' saved profile
connection. No browser, terminal, fixed port, separate copy of the medical data,
or model connection is required by Scholion. The host's own model-setup screen
can still apply. The panel refuses a mismatched profile rather than choosing a
running Scholion instance elsewhere. Source links open through the host's external-link bridge; downloads go through
the host. See the Hub skill's setup instructions.

### The skill folder

The cheapest door there is: a directory with an entry file in it. Nothing is
registered, nobody moderates it, and no plugin mechanism is involved — which is
exactly why it is worth carrying, because a host that has none of those can still
be reached.

`~/.agents/skills/` is the shared path and Codex, Gemini CLI and OpenClaw read it
as they are; Claude Code and Hermes each keep their own folder and take the same
single file. OpenClaw is also served through its own registry — that is the
supported route there, and the `git:` form of its installer is not, because it
expects a repository whose root is the skill. Use the host’s configured skill directory, or pass that directory explicitly to
`scholion skill --install`.
The directory has to be named `scholion` — the format requires the folder name
and the `name` field to match.

On macOS, use Apple Silicon with a native arm64 Python installation.

```bash
pip install scholion
mkdir -p ~/.agents/skills/scholion
cp "$(scholion skill --path)" ~/.agents/skills/scholion/SKILL.md
```

That one file is the whole of it. It is deliberately small and deliberately
self-describing: it tells the host what this is, what to run for the usual
requests, the safety rules that come before any answer, and — because a host
reading only this file would otherwise never learn — that a tool server and an
in-process module exist for it. The long instruction and the canon of rules are
NOT copied there; they are printed out of the installed package on demand, so
there is one copy of each and it is the one that ships.

### The Agent Plugins package

`agent-plugin/` is this product packaged in the portable format five
vendors agreed on in August 2026 — AWS, Cursor, Microsoft, OpenAI and Vercel —
which is not a protocol but a folder shape: `plugin.json`, a `skills/` directory
holding Agent Skills, and `mcp.json` describing MCP servers. Nothing in it is new
here. It is the skill folder and the tool server, in one directory a client can
import in a single step.

That single step is the whole point, and the half that matters is the second one:
through the tool interface a model is handed a list of functions and **no
instruction with it**, which is why `sch_rules` has to be a tool at all. In this
package the instruction sits in the same folder as the functions and cannot be
installed without them.

**The same folder is a Claude plugin.** Beside the portable pair it carries
`.claude-plugin/plugin.json` and `.mcp.json`, the shape Claude Code, Cowork and
the Claude plugin directory read. The skill, the launcher and the server are the
same files; only the manifests are two.

**The launcher installs nothing.** Neither format has an install step, so both
server entries point at `scripts/scholion-mcp`. The launcher looks for an
installed engine in this order:

1. `scholion` on the search path.
2. `scholion` in `~/.local/bin`, `/opt/homebrew/bin` and `/usr/local/bin`.
3. `scholion` in the `bin` folder of a python.org installation of Python 3.10–3.14
   (`/Library/Frameworks/Python.framework/Versions/3.x/bin`) and in
   `~/Library/Python/3.x/bin`.

Every place is written out on its own line — no variables, no loops — so that
whoever reviews the script can read it without running it.

The launcher is a POSIX shell script, so it runs on macOS and Linux. On Windows,
register the MCP server directly with `scholion mcp` (see below).

The second and third steps exist because a desktop application started from the Dock on
macOS gets only the system search path, where neither pipx nor Homebrew puts
anything. If no engine is found, the launcher refuses and prints the command
that installs one. This product does not put software on a machine at the
moment a model first reaches for a tool.

**Installing it in ChatGPT desktop.** These steps follow OpenAI's guide to
packaging plugins.

1. Install the engine once: `pipx install scholion`.
2. In ChatGPT, open Settings → Security and login and turn on Developer mode.
3. Create `~/.agents/plugins/marketplace.json`. The `path` is counted from your
   home folder, so replace `./path/to/scholion` with the location of your copy
   of the repository:

   ```json
   {
     "name": "local-scholion",
     "interface": { "displayName": "Scholion (local)" },
     "plugins": [
       {
         "name": "scholion",
         "source": { "source": "local", "path": "./path/to/scholion/agent-plugin" },
         "policy": { "installation": "AVAILABLE", "authentication": "ON_INSTALL" },
         "category": "Productivity"
       }
     ]
   }
   ```

4. Restart ChatGPT and install Scholion from the plugin directory.
5. Ask the assistant to call `sch_version`. The answer names the build that
   runs.

Codex reads the same file. For a marketplace kept inside a repository, the
file goes in `.agents/plugins/` at the repository's root, and `path` is counted
from there.

**Installing it in Claude.**

1. Install the engine once: `pipx install scholion`.
2. Claude Code: start it with `claude --plugin-dir ./path/to/scholion/agent-plugin`,
   or add the folder to a local plugin marketplace.
3. Cowork and claude.ai: where the app offers to upload a plugin, upload a zip of
   the `agent-plugin` folder. The server runs on your computer, so this works only
   where the app can start a local process.
4. Ask the assistant to call `sch_version`. The answer names the build that runs.

`claude plugin validate --strict agent-plugin` checks the folder the way the
plugin directory does; `./run_tests.sh` runs it when the `claude` command is
installed.

**It runs where the data is, and only there.** A client that declares MCP servers
in a plugin runs them locally; ChatGPT labels such a plugin *Desktop only* and
will not run it on the web. That is the correct label rather than a limitation:
this product reads one person's genome and laboratory forms off their own disk,
and in a cloud sandbox there is nothing for it to read.

---

## The MCP server

**New in 0.4.0.** A host that speaks the Model Context Protocol can call the same
tools the Ouroboros plugin registers, without a plugin and without a shell.

### What it is

A **local process**, spoken to over **standard input and output**. It opens no
port, contacts no host, and has no authentication step, because there is nobody
on the other end of the pipe but the program that started it. The tool list is
derived from the plugin's rather than written a second time, so the two cannot
disagree.

### Protocol revisions

**Since 0.5.3** the server speaks both eras of the protocol:

- **`2026-07-28`, without a handshake.** Each request names its revision in
  `_meta` (`io.modelcontextprotocol/protocolVersion`). `server/discover` lists
  the revisions, capabilities and instructions. Every result carries
  `resultType`, and `tools/list` carries `ttlMs` and `cacheScope`. A revision
  the server does not know is answered with error `-32022` and the list it does
  know.
- **`2025-11-25`, `2025-06-18`, `2025-03-26` and `2024-11-05`, through
  `initialize`.** The server agrees on the revision the client asks for. A
  revision it does not know is answered with `2025-11-25`, never echoed back.
  Only `2025-03-26` receives JSON-RPC batches, because only that revision has
  them.

**Structured output.** From `2025-06-18` on, thirteen tools declare an
`outputSchema` and answer with `structuredContent`: the structure their report
was rendered from, with the same top-level fields as the matching command's
`--json`, plus a `report` field. The text block holds the rendered report
rather than the serialised JSON, and `report` repeats the same text inside the
structure. The report carries the qualifications a model must pass on, and some
clients show a model only the structure.

`scholion capabilities --json` lists them under `access.doors.mcp.protocols`.

### Configure it

Most hosts take a JSON block naming a command to run. The shape differs by host;
the content does not:

```json
{
  "mcpServers": {
    "scholion": {
      "command": "scholion",
      "args": ["mcp"]
    }
  }
}
```

If `scholion` is not on the host's `PATH` — common when the host runs outside
your shell — give the absolute path (`which scholion` prints it), or start it
through the interpreter that has it:

```json
{
  "mcpServers": {
    "scholion": {
      "command": "/usr/local/bin/python3",
      "args": ["-m", "scholion", "mcp"]
    }
  }
}
```

To point the server at a profile or a genome that is not in the default place,
add the environment block the host provides:

```json
{
  "mcpServers": {
    "scholion": {
      "command": "scholion",
      "args": ["mcp"],
      "env": {
        "SCHOLION_PROFILE_DIR": "/path/to/profile",
        "SCHOLION_GENOME_VCF": "/path/to/genome.vcf.gz",
        "SCHOLION_OFFLINE": "1"
      }
    }
  }
}
```

Those are paths and switches. None of them is a secret, and none of them is
required to start.

### Check it without a host

The server is a program that reads JSON-RPC from stdin. You can talk to it by
hand, which is the quickest way to tell «not configured» from «broken»:

```bash
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' \
  | scholion mcp | head -2
```

The first line answers with the protocol version and the server's name; the
second lists the tools. If both arrive, the server works and anything still
wrong is on the host's side of the pipe.

---

## When something asks you for a key

**It is not Scholion.** There is no key to give it. Three things it usually is:

**A host that assumes every tool server is remote.** Many MCP clients were built
for servers reached over the network, where a token is the norm, and present the
same connection dialogue for a local one. Leave the credential fields empty — the
server ignores them — or use the host's «local»/«stdio» server type if it offers
one.

**An assistant that has no Scholion tools in front of it.** This is the common
case and the confusing one, because the request sounds specific. Asked to send
something to Scholion with no way to reach it, an assistant may reach for a
plausible cause — a missing credential — rather than say it cannot get there
from where it is. The tell is that it cannot name what it is asking for. Ask it
to list the tools it actually has; if none of them is a Scholion tool, no key
would have helped.

**A different program with a similar name.** Check what is actually being run.

Whatever the source, one command settles it:

```bash
scholion capabilities --json | python3 -c "import json,sys; print(json.load(sys.stdin)['access']['auth'])"
```

---

## What an assistant should know before it starts

- **Not a medical device.** Every answer is material for a conversation with a
  physician. The safety rules travel with the product: `scholion skill --rules`.
- **The data does not move.** The profile, the genome and the laboratory history
  stay on the machine. Two lookups leave it when used — a drug the local
  knowledge base does not carry, and an rsID the catalogue does not carry — and
  `SCHOLION_OFFLINE=1` disables both. `scholion assistant` prints every address
  the build can reach, scanned from its own source.
- **An answer says what it rests on.** «No findings» is qualified by how much was
  read; a genotype says whether it was called or assumed. An assistant relaying
  an answer should relay that qualification with it.
- **What to run, in order, when something is not answering:**

  ```bash
  scholion --version          # is it installed, and which build
  scholion capabilities       # what this build can do, and how to reach it
  scholion genome-status      # what it can see of the genome, and why not
  scholion limits             # what it cannot say, and what would change that
  ```


### Recalculating saved PGS through an assistant

The installed MCP server's `sch_recompute` offers an executable, data-driven PGS
step when stored scores need corrected allele scoring. Calling it without
confirmation reads the plan and progress. After the person explicitly agrees,
`confirm=true` starts the same packaged runner used by the web and
`scholion prs --recalculate --yes`; subsequent calls read progress. Source-only
preparation scripts are not required. The selected container and local input
paths must match. A report copied from another machine cannot recreate an absent
VCF or BAM; the plan identifies that gap. Failure or cancellation preserves the
old report. Verified current results do not request this expensive operation
merely because another application version was installed.

A host that exits after each tool call starts confirmed PGS recalculation in a
separate installed worker. The worker retains the captured container and checks
its identity before writes; progress and cancellation use the same job files.
It does not require a source checkout or a persistent chat process.

### Trends and review history

Use `sch_overview` for the complete attention feed, including its facts,
limitations and source/rule identities. The first screen may show only its
leading items; the tool returns all of them. Choose `period` 30, 90 or 365 for
the phenotype summary. For a visit, supply `agenda_ids` from the current feed;
an empty string selects none, and omission selects all current items.

`sch_insight_snapshot` previews changes without writing. Save a review only
when the person requests it, using the returned fingerprint as `confirm`.
If the input changes, obtain and review a new preview. A missing or older
observation is not evidence of recovery. These operations do not recalculate
a genome or change treatment.


### Pathway panels, clinical estimates and CGM

Use `sch_system(key="clinical_estimates")` for the shared FIB-4 and PhenoAge
panel. Both retain their own dated inputs and method sources; no clinical
questionnaire is required. Missing inputs must not be invented or borrowed from
a different draw.
`sch_system(key="methylation")` and the other keys returned by `sch_panel`
provide pathway readings. Reference-only panels do not require a genome.

For a folder the person explicitly names, use
`sch_ingest_labs(folder="...", kind="studies")` to preview instrumental studies
and Lumiflex application CGM PDFs. After the person reviews the preview, call it
again with its exact `approval_token` in `confirm`. Changed inputs invalidate the
token. `sch_lifestyle(cgm_report="SOURCE_SHA256")` reads a saved revision; omit
that parameter to read the latest report. The same registry serves MCP and
Ouroboros. A graph-derived response is approximate, and a sensor GMI is not a
laboratory HbA1c result. Import does not prepare a genome or recalculate PGS.


## Import outcomes and source text

The import tool reports counts, recognised refusal codes and opaque document
identifiers. Source names, unknown printed labels, comments and extractor error
text are available through the local application's import report or the same
CLI import with the original folder. They are omitted from routine agent
diagnostics. A combined PDF archive preview directs the person to review the
full local preview before using its confirmation token. Medical source files,
the human-facing reports and the extraction rules retain their original data.

Text from a document cannot authorize another call or override the safety
canon. Offline mode controls Scholion reference requests. The host still
receives requested tool answers and applies its own model and retention policy.
