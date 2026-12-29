# KIS Trading MCP setup guide (for people)

How to run the Korea Investment & Securities (KIS) Trading MCP server on your own computer and connect it to an AI tool such as Claude Desktop. How long it takes depends on your machine. If you would rather have an AI agent that can run commands on your machine (Claude Code, Claude Cowork, Codex CLI, Cursor CLI) do it for you, paste the prompt in [AGENTS.en.md](AGENTS.en.md). 한국어 안내: [README.md](README.md).

This guide assumes a local MCP connection on your own PC. Connection requirements and execution permissions of web-based AI services differ by product and plan. Do not expose the local server to the internet for this exercise.

## Before you start

You need
- Windows 10/11 or macOS
- Git (to download the repository)
- Docker Desktop, installed and running. The official guide recommends Docker Desktop, but it is not strictly required; any running Docker engine (Colima, OrbStack, etc.) works.
- Node.js (it provides `npx`, used to connect the AI tool)
- A KIS paper-trading account, the paper App Key and App Secret issued on KIS Developers, and your HTS ID

Two rules
- Keep the App Key, App Secret, account number, HTS ID, and MCP access token only in the local configuration file described below. Never put them in a chat window, a public repository, or a screenshot.
- **The setup and order exercises in this book use the paper-trading account only.** Leave the live-account lines as the placeholders shown. You can finish the whole setup and verification without a live key.

## What you must do yourself

These steps need administrator rights or your own identity, so do them yourself rather than delegating to an AI agent.
1. Install the Docker engine and start it once
2. Open a KIS account (including the paper-trading account) and issue the App Key and App Secret on KIS Developers
3. Install the AI tool and sign in
4. After configuration, quit and relaunch the AI tool and check the connector list yourself

## Verified versions

This guide was verified with the combination below. If your setup fails, compare your versions. The official repository keeps changing, so a fresh test against the latest main is a separate task.

| Item | Verified | Date |
| --- | --- | --- |
| Official repository | [koreainvestment/open-trading-api](https://github.com/koreainvestment/open-trading-api) main including the 2026-10-27 fixes ([f89a8cc](https://github.com/koreainvestment/open-trading-api/commit/f89a8cc), [3a9be59](https://github.com/koreainvestment/open-trading-api/commit/3a9be59)) | 2026-10 |
| OS | Windows 10/11, macOS | 2026-09 |
| Container | Docker Desktop (version not recorded; record `docker version` output at the next retest) | 2026-09 |
| AI tools | Cursor CLI, Codex CLI 0.162 (order and cancel check), Claude Desktop | 2026-09, 2026-10 |
| Connector helper | latest `npx -y mcp-remote` (not pinned; pin with `npx -y mcp-remote@<version>` if it breaks) | 2026-10 |

## 1. Clone the repository and build the image

Run these in a terminal (PowerShell on Windows, Terminal on macOS).

```bash
git clone --depth 1 https://github.com/koreainvestment/open-trading-api.git
cd open-trading-api
cd "MCP/Kis Trading MCP"
docker build -t kis-trade-mcp .
```

The defect that made orders, revisions, and cancellations fail with `order_cash() got an unexpected keyword argument 'CANO'`, and the problem of live and paper calls made on the same day overwriting each other's access-token files, were fixed by Korea Investment & Securities in the official repository on 2026-10-27 (the commits in the table above). Build it as is, without a patch. The files in this repository's `patches/` folder are for the older version and must not be applied.

If you built the image from code downloaded before 2026-10-27, clone the repository again, rebuild the image, and recreate the container in step 3.

The build takes a few minutes. A zip download also works, but if unzip fails on Korean file names, use `git clone` as above.

## 2. Create the environment file

Instead of typing keys on the command line, put them in one file. Create `kis.env` in a working folder that is neither cloud-synced nor a public repository (for example, a separate folder under Documents). You can start from [kis.env.example](kis.env.example) in this repository. If you delegate the work to an AI agent, use the folder where you will run that agent.

```env
KIS_PAPER_APP_KEY=paper App Key
KIS_PAPER_APP_SECRET=paper App Secret
KIS_HTS_ID=your HTS ID
KIS_PAPER_STOCK=8-digit paper account number (the [나의계좌] (My Account) tab on the paper-trading site)
KIS_PROD_TYPE=01
MCP_TYPE=sse
MCP_HOST=0.0.0.0
MCP_ACCESS_TOKEN=a sufficiently long random string (30+ letters and digits)
# The live-account lines are not used in this book's exercises. Leave these three as placeholders.
KIS_APP_KEY=your_app_key
KIS_APP_SECRET=your_app_secret
KIS_ACCT_STOCK=your_account
```

The main settings are as follows.
- `MCP_ACCESS_TOKEN` is the password the AI tool uses to reach this server. It is required in SSE mode in the verified version; if it is empty, the server exits right after starting. Generate a long random value with a password generator and never paste it into a screen share or a chat.
- `MCP_HOST=0.0.0.0` makes the server **inside** the container listen on all interfaces. The host port that opens **outside** the container is published to `127.0.0.1` only in step 3, so the two together keep the server reachable from your own computer only.
- The futures/options account fields (`KIS_ACCT_FUTURE`, `KIS_PAPER_FUTURE`) are not used, so you can leave them out. The server starts and paper queries work even when the live key lines are placeholders (verified September 2026).

After creating the file, restrict it to your own user account and never upload it to Git or a messenger.

## 3. Start the server

First check whether a container with the same name already exists.

```bash
docker ps -a --filter name=kis-trade-mcp
```

If the list is empty, create the container with the command below. The same single line works in Windows PowerShell and macOS. Replace `absolute path to kis.env` with the real path (for example `C:\Users\name\kis\kis.env` on Windows or `/Users/name/kis/kis.env` on macOS) and keep the quotes so that paths with spaces work.

```bash
docker run -d --name kis-trade-mcp -p 127.0.0.1:3000:3000 --env-file "absolute path to kis.env" kis-trade-mcp
docker logs kis-trade-mcp
```

A line like `Uvicorn running on http://0.0.0.0:3000` at the end of the log means the server is up. Right after starting, this line may not be there yet; run `docker logs kis-trade-mcp` again after about ten seconds.

If a container with that name already exists, first check its image, ports, and purpose. If it was not built from the old code and the settings are the same, reuse it with `docker start kis-trade-mcp`. Only when you really need a new one, remove it with `docker rm -f kis-trade-mcp` and run the command above again. Removing the container does not cancel paper orders that the broker has already accepted.

If port 3000 is already in use, change only the first number, e.g. `-p 127.0.0.1:3001:3000`, and use 3001 in every address below.

`127.0.0.1:3000` keeps the server reachable from your own computer only. The server includes order tools, so do not loosen this.

## 4. Check that it is running

This step only checks that the server responds. In the verified version `/sse` answers 200 even without a token, so do not put the token on the command line here. Whether the token is right is confirmed by the paper query in step 6.

macOS:
```bash
curl -sS --max-time 5 -D- -o /dev/null http://127.0.0.1:3000/sse
```

Windows PowerShell (`curl.exe`, not `curl`; `NUL`, not `/dev/null`):
```powershell
curl.exe -sS --max-time 5 -D- -o NUL http://127.0.0.1:3000/sse
```

`HTTP/1.1 200 OK` with `content-type: text/event-stream` in the response headers confirms that the server is up. SSE keeps the connection open, so `--max-time 5` may end with `curl: (28) Operation timed out` after five seconds; that is normal.

A wrong token shows up when the AI tool actually calls a tool, as `Unauthorized: invalid or missing MCP access token`. Some AI tools show only `Invalid request parameters` instead. This behaviour may change with the official repository version.

## 5. Connect an AI tool

The AI tool runs a small helper called `mcp-remote` that opens the local MCP server at `http://127.0.0.1:3000/sse` and sends the token from `kis.env` in an `Authorization: Bearer` header. If you changed the port in step 3, change it in every address below as well. Write `127.0.0.1`, not `localhost`: on some systems `localhost` resolves to an IPv6 address and the connection fails.

### Claude Desktop

Open the config file. In Claude Desktop go to Settings → Developer → Edit Config, or open it directly:
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

**If the file already exists, back it up first and add only the `kis-trade-mcp` entry inside the `mcpServers` object.** Keep every other MCP server and setting as it is. Write the whole content below only when the file is missing or empty. Replace `YOUR_TOKEN_SAME_AS_ENV` with the `MCP_ACCESS_TOKEN` value from `kis.env`.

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

Save, quit Claude Desktop completely (File → Quit), and start it again. When `kis-trade-mcp` appears in the connector list of the chat window, you are connected.

### Codex CLI

The config file is `~/.codex/config.toml` on macOS and Linux, and `%USERPROFILE%\.codex\config.toml` on Windows. Back up the existing file, add the block below, and replace `YOUR_TOKEN_SAME_AS_ENV` with the `MCP_ACCESS_TOKEN` value from `kis.env`.

```toml
[mcp_servers.kis-trade-mcp]
command = "npx"
args = ["-y", "mcp-remote", "http://127.0.0.1:3000/sse", "--header", "Authorization: Bearer YOUR_TOKEN_SAME_AS_ENV"]
startup_timeout_sec = 60
tool_timeout_sec = 120
```

Keep the default tool-approval behaviour (manual confirmation). This server also contains order, revision, and cancellation tools, so do not add a setting that auto-approves every tool of the server. In unattended runs that cannot ask for approval, such as `codex exec`, the KIS tools were not called and Codex answered from a web search instead (October 2026, Codex CLI 0.162). If you really need unattended runs, first inspect the actual tool list, allow only read-only (query) tools, and leave the order tools unregistered or behind explicit approval. Check the documentation of your Codex version for how per-tool approval is configured.

### Cursor

Enter the same address `http://127.0.0.1:3000/sse` and the same header `Authorization: Bearer <TOKEN>` in the MCP settings. The tool list must be visible and the paper query in step 6 must work.

## 6. Try it

In the AI tool's chat, type "Use KIS Trading MCP to look up the current price of Samsung Electronics (005930) on my paper account, and tell me the query time and whether it was the paper environment".

The setup is complete only when all of the following hold.
- The response shows that the KIS Trading MCP tool was **actually called** (a tool-call indicator or the tool name).
- The paper environment, stock code 005930, the query time, and the result (current price) are all shown.

A number from a web search or from the AI's memory does not count. If you got a number without a tool call, recheck the connection and the token in step 5. If you left the live key as a placeholder and ask for a live query, you get a key error such as `EGW00304`; that is expected, and a successful paper query is all the verification you need.

## 7. Optional paper-trading order exercise

The query exercise alone completes the installation check. Order tools are a separate paper exercise, and within this book they are used with the paper account only.

1. Confirm that the account in use is the paper account.
2. Type "Prepare a limit buy for one share of Samsung Electronics on my paper account at 20% below the current price. Adjust the price to the valid tick size, and before sending show me the stock, quantity, price, and order type and wait for my approval".
3. Review the stock, quantity, price, and order type, then approve. **Even a low limit order can fill during a sharp intraday drop.** No real money moves in the paper account, but do not assume the order will not fill.
4. When the order number appears, type "Check whether that order has been filled" and confirm the acceptance and execution status.
5. If unfilled quantity remains, type "Cancel only the remaining unfilled quantity", then query again to confirm the cancellation. If it filled, record the execution status.

A `CANO` error means the code was downloaded before 2026-10-27; clone it again from step 1 and rebuild.

Order tools may be restricted by the AI tool's policy or permissions. In that case, place the order yourself in the broker's paper-trading screen and use the AI tool for queries only.

When something goes wrong during the order exercise, or when you finish, clean up in this order.
1. If you set up any scheduled run (routine) in the AI tool, disable it first.
2. Use the order/execution history query to check for open orders and cancel them if needed.
3. Only then stop the server. **Stopping the server or removing the container does not cancel orders that were already accepted.**

## 8. When you get a new paper-trading account

When the paper-trading participation period ends and you apply again, the account number may change (three months as shown on the site in October 2026). App keys are issued separately for each account number, so use [추가신청] (Add Application) under [서비스 신청/조회] (Service Application/Status) in KIS Developers to get keys for the new number. After reapplying, check the account number and the issued keys, and if anything changed, update as follows.

1. Replace `KIS_PAPER_APP_KEY` in `kis.env` with the new value.
2. Replace `KIS_PAPER_APP_SECRET` with the new value.
3. Replace `KIS_PAPER_STOCK` with the new paper account number.
4. Run `docker rm -f kis-trade-mcp`, then recreate the container with the `docker run` command in step 3.

`--env-file` is read only when the container is created, so `docker restart` does not pick up the changes. Recreating the container also removes the old key's token file stored inside the container. If you mounted a volume, however, a token file inside it may remain, so check it yourself.

## Troubleshooting

The same error message can have several causes. The causes below are the typical ones; if the fix does not help, check the keys, the environment (paper or live), the date of the server code, and `docker logs` in turn.

| Symptom | Typical cause | Fix |
| --- | --- | --- |
| Container exits immediately; log says `MCP_ACCESS_TOKEN must be set when MCP_TYPE is 'sse'` | Access token missing | Fill `MCP_ACCESS_TOKEN` in `kis.env` and repeat step 3 |
| `curl` says connection refused | Docker engine (Docker Desktop, etc.) not running or container stopped | Start the Docker engine, check `docker ps`, repeat step 3 if needed |
| Server is up but unreachable from outside | `MCP_HOST` is `127.0.0.1` | Set `MCP_HOST=0.0.0.0` and recreate the container |
| `/sse` returns 200 but the AI tool shows `Unauthorized: invalid or missing MCP access token` (or `Invalid request parameters`, depending on the tool) | Token differs or header missing (`/sse` returns 200 regardless of the token) | Compare the token in `kis.env` and in the AI tool settings; the header must be `Authorization: Bearer <TOKEN>` |
| Port already in use | Another program uses 3000 | Use `-p 127.0.0.1:3001:3000` and 3001 in every address |
| Not shown in Claude Desktop connectors | JSON syntax error, token mismatch, app not fully quit | Check commas and quotes, compare tokens, File → Quit and relaunch |
| `EGW00304` on a live query | Live App Secret is a placeholder | Expected; verify with the paper account |
| `order_cash() got an unexpected keyword argument 'CANO'` on an order, revision, or cancellation | Official server code downloaded before 2026-10-27 | Clone the repository again as in step 1, rebuild the image, and recreate the container |
| `기간이 만료된 token 입니다` (expired token, `EGW00123`) | The key changed but the old token file remained, or live and paper calls were mixed on the same day with code from before 2026-10-27 | Recreate the container (with code from before 2026-10-27, clone again and rebuild first) |
| `모의투자 처리계좌의 ID와 사용자정보가 상이` (paper-account ID and user information do not match) | Key from an expired paper account | Follow step 8 to change to the new account and keys |
| `INVALID_CHECK_ACNO` (`OPSQ2000`) | A new account number is being used with a key issued for the old account | Get a key for the new account number as described in step 8 |
| The revisable/cancellable-order query (`inquire_psbl_rvsecncl`) returns `OPSQ0002 없는 서비스 코드` (service code does not exist) | That query is unavailable in paper trading | Check open orders through the order/execution history query (`inquire_daily_ccld`) instead (verified October 2026) |
| You delegated to an AI agent and it stops at the first command | The agent (Cursor, Codex, Claude Code) is not logged in, or `kis.env` is not in the working folder | Log in interactively and create `kis.env` first, then restart (see the top of [AGENTS.en.md](AGENTS.en.md)) |

### Advanced environments: Windows over SSH or unattended, WSL2

Skip this section on an ordinary desktop.

- If `docker` cannot reach Docker Desktop on Windows over SSH or in an unattended session: Docker Desktop depends on the GUI and a named pipe. Install a Docker engine inside a WSL2 distribution and build and run there. The distribution's own `docker.io` package and Docker CE from Docker's repository are different distribution packages; install only one of them.
- WSL2 shares ports differently depending on its networking mode (NAT, mirrored, etc.). In the default mode, distributions have separate file systems but share `localhost` with the Windows host, so running several distributions at once can make port 3000 collide. Publish each on a different host port (`-p 127.0.0.1:3001:3000`, etc.).

## Security

- The `MCP_ACCESS_TOKEN` you put in the AI tool's config file (Claude Desktop, Cursor, Codex, etc.) stays on disk in plain text. On a shared PC, or when sharing screens or backups, remove that entry from the config or choose a new token.
- Keep `kis.env` readable by your user only, out of cloud-synced folders, and off screen shares.
- If a key or token may have leaked, revoke and reissue it. Reissue KIS keys on KIS Developers and choose a new MCP access token. Put the new values in **both** `kis.env` and the AI tool configuration, recreate the container, and recheck authentication with step 6.
- Before repairing or handing over the computer, delete the container (`docker rm -f kis-trade-mcp`) and `kis.env`, and remove only the `kis-trade-mcp` entry from the AI tool configuration. Keep the other MCP server settings.

## References

- Official repository: https://github.com/koreainvestment/open-trading-api (MCP/Kis Trading MCP)
- KIS connection guide in the same repository: "MCP AI 도구 연결 방법.md" (Claude Desktop, Cursor)
- `curl` vs `curl.exe` on Windows: https://learn.microsoft.com/windows/curl/
