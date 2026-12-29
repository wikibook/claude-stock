# KIS Trading MCP setup prompt (paste into an AI agent)

Copy everything between "COPY START" and "COPY END" and paste it into an AI agent that can run commands on your machine: Claude Code, Claude Cowork (the agent mode in Claude Desktop), Codex CLI (OpenAI), or Cursor CLI (`cursor-agent`). This document assumes a local MCP connection on your own PC; the command-execution permissions and connection requirements of web-based AI services differ by product and plan. If your tool cannot execute commands, follow the human guide [README.en.md](README.en.md) instead.

Never type your App Key, App Secret, account number, HTS ID, or MCP access token into the chat. Keep them only in the local configuration file (`kis.env`).

## What a human must do first (before pasting)

These steps need administrator rights or your own identity, so the agent cannot do them. Once they are done, everything else (packages, Node.js, git clone, build, server start, price query) proceeds from this prompt alone. The verified environment is listed under ["Verified versions" in README.en.md](README.en.md#verified-versions).

1. **Install and start the Docker engine.** Install Docker Desktop (or Colima, OrbStack) and keep it running.
2. **Log in to the agent.** Sign in interactively to the agent you will use: Cursor agent, Codex CLI, Claude Code, and so on. The login cannot be scripted; running this prompt without it stops at the first command.
3. **Get a paper-trading account and keys.** Open a KIS paper-trading account and issue the paper App Key and App Secret on KIS Developers.
4. **Create `kis.env` in advance.** Put a human-made `kis.env` in the working folder where the agent runs. Start from [kis.env.example](kis.env.example). Minimum contents: the paper App Key and App Secret, the HTS ID, the paper account number, `MCP_TYPE=sse`, `MCP_HOST=0.0.0.0`, and an `MCP_ACCESS_TOKEN` you chose yourself (a random value of 30+ alphanumeric characters). Leave the live-account lines as placeholders. The agent must not invent tokens or keys, and must not print the values into the chat.

Relaunching the GUI app (Claude Desktop, etc.) and checking the connector list also remain human tasks.

---

## COPY START

You are going to install, start, and connect the Korea Investment & Securities (KIS) Trading MCP server on my computer. I give instructions in plain language; you run the commands, write the files, and verify each step. This work uses the paper-trading account only.

### Goals
1. Build the `kis-trade-mcp` Docker image and start the container.
2. Confirm that `http://127.0.0.1:3000/sse` returns HTTP 200 (server alive).
3. Actually call a KIS Trading MCP tool on the paper account to fetch the current price of Samsung Electronics (005930). This is the **installation check**.
4. Register the server in the MCP host I use (Claude Desktop, Cursor, or Codex). This is the **host integration check**, reported separately from the installation check. Connector requirements of web-based AI services differ by product; never expose the local server to the internet.
5. If you get stuck, report "step name + the command you ran (with secret arguments removed) + a summary of the actual output or error".

### Success criteria
- **Installation check PASS**: (a) `http://127.0.0.1:3000/sse` returns HTTP 200 with `content-type: text/event-stream`. (b) In the paper environment you **actually call** a KIS Trading MCP tool, receive the current price of `005930` (Samsung Electronics), and report the paper environment, the stock code, the query time, and the result together. A number from a web search or from memory is FAIL. Passing (b) also proves the token is right.
- **Host integration check PASS**: the same paper query works as a tool call in the chat of the host I named. If I named no host, report "needs user confirmation".
- Order tools are not part of the installation check. Follow the "Paper-trading order exercise" below only when I ask for it separately.

### Hard rules
- Never put the App Key, App Secret, account number, HTS ID, or `MCP_ACCESS_TOKEN` in chat, screenshots, quoted logs, or quoted commands. If a command contained a secret, replace that argument with `<masked>` when quoting it.
- Never place real orders or transfers. Use the paper (mock) account only. Leave the live-account lines (`KIS_APP_KEY`, etc.) as placeholders.
- If I paste a secret into the chat, do not use it; ask me to provide it again through a local file.
- Never replace an existing configuration file (Claude Desktop, Codex, Cursor) wholesale. Back it up, add only the `kis-trade-mcp` entry, and keep every other server setting.
- Ask me before deleting any existing container or file.
- If you cannot execute commands in this environment, stop and tell me to follow the human guide (README.en.md).

### Prerequisites
- OS: Windows 10/11 or macOS. Adapt commands to the OS. On Windows, assume PowerShell and use `curl.exe` instead of `curl` and `NUL` instead of `/dev/null`.
- Tools: Git, a running Docker engine (Docker Desktop recommended; Colima or OrbStack also work), Node.js with `npx` (for the host connection), internet access.
- KIS: a paper-trading account, the paper App Key and App Secret issued on KIS Developers, and the HTS ID.
- I have already placed `kis.env` in the working folder. Do not generate tokens or keys yourself and do not print the values. If the file is missing or a field is empty, stop and ask me.
- Ask me for what you cannot do yourself: logging in to the agent, installing and first-starting the Docker engine, opening the KIS account and issuing keys, providing secrets, relaunching the GUI app and checking the connector list.
- Verified versions: official repository main including the 2026-10-27 fixes (commits f89a8cc, 3a9be59), Codex CLI 0.162 (October 2026). If the setup fails, include the latest commit date of the code you cloned and the host version in your report.

### Step 1. Clone and build
```bash
git clone --depth 1 https://github.com/koreainvestment/open-trading-api.git
cd open-trading-api
cd "MCP/Kis Trading MCP"
docker build -t kis-trade-mcp .
```
The defect that made orders, revisions, and cancellations fail with `order_cash() got an unexpected keyword argument 'CANO'`, and the problem of live and paper calls made on the same day overwriting each other's access-token files, were fixed by Korea Investment & Securities in the official repository on 2026-10-27 (commits f89a8cc and 3a9be59). Build it as is, without a patch. Run `git log -1 --format=%cd` and put the date of the cloned code in your report.

If an image already exists from code downloaded before 2026-10-27, clone the repository again, rebuild the image, and recreate the container in step 3.

A zip download also works, but if unzip fails on Korean file names, use `git clone`.

### Step 2. Check the environment file
Confirm that the `kis.env` I prepared exists in the working folder and that every key below is present (check **key names only**; never print values). If it is missing or a field is empty, ask me. Keep the file readable by the current user only and never commit it.
```env
KIS_PAPER_APP_KEY=...
KIS_PAPER_APP_SECRET=...
KIS_HTS_ID=...
KIS_PAPER_STOCK=...
KIS_PROD_TYPE=01
MCP_TYPE=sse
MCP_HOST=0.0.0.0
MCP_ACCESS_TOKEN=<a value I chose myself, 30+ alphanumeric characters>
# The live-account lines are not used in this exercise. Keep the placeholders.
KIS_APP_KEY=your_app_key
KIS_APP_SECRET=your_app_secret
KIS_ACCT_STOCK=your_account
# futures/options accounts (KIS_ACCT_FUTURE, KIS_PAPER_FUTURE) are not used; omit them
```
`KIS_PAPER_STOCK` is the 8-digit paper account number shown in the [나의계좌] (My Account) tab of the paper-trading site.

Notes for the verified version:
- In SSE mode `MCP_ACCESS_TOKEN` is required. Without it the container exits immediately and the log shows `MCP_ACCESS_TOKEN must be set when MCP_TYPE is 'sse'`.
- `MCP_HOST=0.0.0.0` is the address the server listens on inside the container. Publish the host port to localhost only: `-p 127.0.0.1:3000:3000`.
- The official README lists the live App Key/Secret as required, but as verified in September 2026 the server starts with placeholder live values and paper queries work.

### Step 3. Run the container
First check whether a container with the same name exists.
```bash
docker ps -a --filter name=kis-trade-mcp
```
If one exists, show me its image, ports, and creation date and ask whether to reuse it or create a new one. If it was built from code dated 2026-10-27 or later and the settings are the same, reuse it with `docker start kis-trade-mcp`. Remove and recreate it with `docker rm -f kis-trade-mcp` only after I approve. Removing the container does not cancel paper orders that were already accepted.

If none exists, run this single line (same in Windows PowerShell and macOS). Replace `absolute path to kis.env` with the real path and keep the quotes.
```bash
docker run -d --name kis-trade-mcp -p 127.0.0.1:3000:3000 --env-file "absolute path to kis.env" kis-trade-mcp
docker logs kis-trade-mcp
```
A healthy start ends with a line like `Uvicorn running on http://0.0.0.0:3000`. It may not be there right after starting; check again after ten seconds. If port 3000 is taken, change only the host side, e.g. `-p 127.0.0.1:3001:3000`, and use 3001 in every URL below.

If you are on Windows over SSH or in an unattended session and `docker` cannot reach Docker Desktop, follow the "Advanced environments" section of README.en.md.

### Step 4. Verify the server
Check only that the server is alive. In the verified version `/sse` returns 200 even without a token, so do not put the token on the command line in this step.

macOS:
```bash
curl -sS --max-time 5 -D- -o /dev/null http://127.0.0.1:3000/sse
```
Windows PowerShell:
```powershell
curl.exe -sS --max-time 5 -D- -o NUL http://127.0.0.1:3000/sse
```
Expected: HTTP 200 with `content-type: text/event-stream`. SSE keeps the connection open, so a `curl: (28)` timeout after five seconds is normal; receiving the headers is enough.

The token is verified by the paper query in step 6. A wrong token surfaces at tool-call time as `Unauthorized: invalid or missing MCP access token` (or `Invalid request parameters`, depending on the host).

If it fails, check in order: (1) the token-required error in `docker logs`, (2) the Docker engine is running (`docker ps`), (3) `MCP_HOST=0.0.0.0`, (4) the port mapping is `127.0.0.1:3000:3000`.

### Step 5. Connect the AI host (only the one I use)
Common pattern: `mcp-remote` + the SSE URL + an Authorization header. Write the URL with `127.0.0.1`, not `localhost`. If you changed the port in step 3, change it in the URL too.

**If a configuration file already exists, back it up first (for example `claude_desktop_config.json.bak`), then add only the `kis-trade-mcp` entry while keeping the existing content.** After editing, confirm that the JSON/TOML is valid and show me that the existing server entries are still there.

Claude Desktop config file
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

Full content when the file is missing or empty (otherwise merge only `kis-trade-mcp` into `mcpServers`):
```json
{
  "mcpServers": {
    "kis-trade-mcp": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "http://127.0.0.1:3000/sse",
        "--header",
        "Authorization: Bearer YOUR_TOKEN_SAME_AS_ENV"
      ]
    }
  }
}
```
`YOUR_TOKEN_SAME_AS_ENV` must equal `MCP_ACCESS_TOKEN` in `kis.env`. Read it from the file and never print it into the chat. Quitting the app completely and starting it again is done by me. When `kis-trade-mcp` appears in the connector list, the connection works.

For Codex CLI, add the block below to `~/.codex/config.toml` on macOS and Linux, or `%USERPROFILE%\.codex\config.toml` on Windows (keep the existing content).

```toml
[mcp_servers.kis-trade-mcp]
command = "npx"
args = ["-y", "mcp-remote", "http://127.0.0.1:3000/sse", "--header", "Authorization: Bearer YOUR_TOKEN_SAME_AS_ENV"]
startup_timeout_sec = 60
tool_timeout_sec = 120
```
Keep the default tool-approval behaviour (manual confirmation). This server contains order, revision, and cancellation tools, so do not add a setting that auto-approves every tool of the server. If tool calls do not happen in an unattended run (`codex exec`), report that fact; only when I ask, inspect the actual tool list and propose an approval setting limited to read-only (query) tools. Check the documentation of the installed Codex version for the configuration syntax.

For Cursor, enter the same SSE URL and Bearer header in its MCP settings. The acceptance test is the same: the tool list is visible and the paper query in step 6 succeeds.

### Step 6. Smoke test (paper query)
Confirm the tool list is visible, then **actually call** the current-price tool under `domestic_stock` for stock code `005930` on the paper account. Report the tool name you called, the paper environment, the stock code, the query time, and the current price. Answering from a web search or from memory without a tool call is FAIL.

If the live key is a placeholder, live queries fail with a key error such as `EGW00304`; treat a successful paper query as PASS for the installation check.

### Paper-trading order exercise (only when I ask separately)
1. Confirm that the account to use is the paper account.
2. **Before sending** a limit buy for one share of Samsung Electronics at 20% below the current price (adjusted to the tick size), show me the stock, quantity, price, and order type and wait for my approval.
3. After approval, send the order and report the order number. Even a low limit order can fill, so do not claim that it will not fill.
4. Use the order/execution history query (`inquire_daily_ccld`) to confirm the acceptance and execution status. If unfilled quantity remains, cancel only that quantity and query again to confirm the cancellation. If it filled, record and report the execution status.
5. Treat a `CANO` error as FAIL and recheck from step 1 that the code was downloaded on or after 2026-10-27.
6. If the host's policy or permissions block the order tools, report that and finish with the query exercise only. Do not work around it.

When finishing the order exercise or taking the server down: (1) disable any scheduled run you set up, (2) query and cancel open orders, and only then (3) stop the server. Stopping the server does not cancel accepted orders.

### When keys or accounts change
When the paper-trading participation period ends and the user applies again, the account number may change. App keys are issued separately for each account number, so use [추가신청] (Add Application) under [서비스 신청/조회] (Service Application/Status) in KIS Developers to get keys for the new number. After reapplying, check the account number and keys, and if anything changed, update as follows.

1. Replace `KIS_PAPER_APP_KEY` in `kis.env` with the new value (done by me).
2. Replace `KIS_PAPER_APP_SECRET` with the new value (done by me).
3. Replace `KIS_PAPER_STOCK` with the new paper account number (done by me).
4. After my approval, run `docker rm -f kis-trade-mcp` and recreate the container with the `docker run` command in step 3.

`--env-file` is read only when the container is created, so `docker restart` does not pick up changes. Recreating the container also removes the old token file inside the container. If a volume is mounted, a token file inside it may remain, so check it.

### Security
- Make `kis.env` readable by the current user only; keep it out of cloud sync and screen sharing.
- If a key or token may have leaked, tell me to revoke and reissue it. Put the new values in both `kis.env` and the AI tool configuration, recreate the container, and recheck authentication with step 6.
- Before repairing or handing over the PC, delete the container and `kis.env`, and remove only the `kis-trade-mcp` entry from the host configuration. Keep the other MCP settings.

### Report format
Report every step in this format. If a command contained a key or token, quote it only with that argument replaced by `<masked>`.
```
[Step] ...
[Status] PASS / FAIL / needs user confirmation
[Result summary] (secrets masked)
[Next action] ...
```
At the end, summarise the status of the installation check and the host integration check in one line each.

Detect my OS first, then start from Step 1. Ask for secrets only through a local file.

## COPY END
