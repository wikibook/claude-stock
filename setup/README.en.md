# KIS Trading MCP setup guide

> [!TIP]
> **Let an AI agent install it for you**
>
> To delegate the installation to an AI agent that can run commands on your PC, such as Claude Code, Claude Cowork, Codex CLI (OpenAI), or Cursor CLI (`cursor-agent`), finish the "Preparation" steps and `kis.env` from step 2, then copy the box below and paste it into the agent.
>
> ```text
> Install and start the Korea Investment & Securities (KIS) Trading MCP server on my computer, then connect it to the AI tool I use. I will provide instructions in plain language; you will execute commands, edit files, and verify each step. Use only my paper-trading account.
> Read https://raw.githubusercontent.com/wikibook/claude-stock/main/setup/README.en.md in full, not a summary, and follow steps 1 to 6 in order. If you cannot read that URL, run git clone https://github.com/wikibook/claude-stock and read setup/README.en.md.
> Installation check: actually call a KIS Trading MCP tool on the paper account to fetch the current price of Samsung Electronics (005930). A web-search result or generated value is FAIL. Registering the server in the MCP host I use (Claude Desktop, Cursor, or Codex) is the host integration check, reported separately. If no host has been specified, ask me first.
> Mandatory requirements: read the App Key, App Secret, account number, HTS ID, and MCP_ACCESS_TOKEN only from kis.env in the working folder and never put them in chat, logs, or quoted commands. If kis.env is missing or a value is empty, do not create it; ask me. If I paste a secret into the chat, do not use it; ask me to provide it through the file again. Do not place live orders or make transfers. Never replace an existing configuration file wholesale; back it up and add only the kis-trade-mcp entry. Ask me before deleting any existing container or file. Do not expose the local server to the internet. Do not add a setting that auto-approves every tool of the server.
> On Windows use PowerShell, curl.exe instead of curl, and NUL instead of /dev/null. Ask me to install and start Docker, sign in to the agent, open the account and obtain keys, relaunch GUI apps, and check the connector list. If you cannot run commands in this environment, stop and tell me.
> If a step fails, report the step, the command with secrets replaced by <masked>, a summary of the actual output or error, and the latest commit date of the code (git log -1 --format=%cd). Finish with the installation check and the host integration check, each marked PASS, FAIL, or USER CONFIRMATION NEEDED.
> ```

This guide explains how to run the Korea Investment & Securities (KIS) Trading MCP server locally and connect it to an AI tool such as Claude Desktop. Installation time varies by system. 한국어 안내: [README.md](README.md).

This guide assumes a local MCP connection on your own PC. Connection requirements and execution permissions of web-based AI services differ by product and plan. Do not expose the local server to the internet for this exercise.

## Before you start

Requirements
- Windows 10/11 or macOS
- Git (to download the repository)
- Docker Desktop, installed and running. The official guide recommends Docker Desktop; another running Docker engine, such as Colima or OrbStack, may also be used.
- Node.js (it provides `npx`, used to connect the AI tool)
- A KIS paper-trading account, the paper App Key and App Secret issued on KIS Developers, and your HTS ID

Security and practice environment
- Keep the App Key, App Secret, account number, HTS ID, and MCP access token only in the local configuration file described below. Never put them in a chat window, a public repository, or a screenshot.
- **Use only a paper-trading account for the setup and order exercises in this book.** Leave the live-account fields set to their sample values. Live credentials are not required for installation and verification.

## Preparation

Complete the following steps yourself, as they require administrative access, identity verification, or interaction with the application.
1. Install the Docker engine and start it once
2. Open a KIS account, including a paper-trading account, and obtain an App Key and App Secret from KIS Developers.
3. Install the AI tool and sign in
4. After configuration, quit and relaunch the AI tool and check the connector list yourself

## Verified versions

The following table lists the environments in which the setup was tested. If installation fails, compare your versions with those listed. Compatibility with later revisions of the upstream main branch requires separate verification.

| Item | Verified | Date |
| --- | --- | --- |
| Official repository | [koreainvestment/open-trading-api](https://github.com/koreainvestment/open-trading-api) main including the 2026-10-27 fixes ([f89a8cc](https://github.com/koreainvestment/open-trading-api/commit/f89a8cc), [3a9be59](https://github.com/koreainvestment/open-trading-api/commit/3a9be59)) | 2026-10 |
| OS | Windows 10/11, macOS | 2026-09 |
| Container | Docker Desktop (version not recorded) | 2026-09 |
| AI tools | Cursor CLI, Codex CLI 0.162 (order and cancel check), Claude Desktop | 2026-09, 2026-10 |
| Connection helper | Latest available `mcp-remote` at the time of testing (`npx -y mcp-remote`, version not pinned). Specify a version with `npx -y mcp-remote@<version>` if necessary. | 2026-10 |

## 1. Clone the repository and build the image

Run these in a terminal (PowerShell on Windows, Terminal on macOS).

```bash
git clone --depth 1 https://github.com/koreainvestment/open-trading-api.git
cd open-trading-api
cd "MCP/Kis Trading MCP"
docker build -t kis-trade-mcp .
```

On October 27, 2026, KIS fixed two issues in the official repository: order, modification, and cancellation requests failing with `order_cash() got an unexpected keyword argument 'CANO'`, and live and paper-trading calls overwriting each other's access-token files on the same day (see the commits above). Versions containing these fixes build without any patch.

If you built the image from code downloaded before 2026-10-27, clone the repository again, rebuild the image, and recreate the container in step 3.

The build may take several minutes. A ZIP download is also possible; use `git clone` if extraction fails because of Korean file names.

## 2. Create the environment file

Store keys and account information in an environment file rather than supplying them on the command line. Create `kis.env` in a private working directory that is neither cloud-synced nor a public repository. You can copy [kis.env.example](kis.env.example) as a starting point. If an AI agent performs the installation, place the file in its working directory.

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
- `MCP_ACCESS_TOKEN` authenticates AI tools connecting to this server. It is required in SSE mode in the tested version; the server exits immediately if it is missing. Generate a sufficiently long random value and keep it out of chats and screen sharing.
- `MCP_HOST=0.0.0.0` makes the server inside the container listen on all interfaces. Step 3 binds the published host port to `127.0.0.1` so the server is accessible only from the local computer.
- The futures/options account fields (`KIS_ACCT_FUTURE`, `KIS_PAPER_FUTURE`) are not used, so you can leave them out. The server starts and paper queries work even when the live key lines are placeholders (verified September 2026).

Restrict file access to your user account. Do not share the file through Git or messaging services.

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

A log entry such as `Uvicorn running on http://0.0.0.0:3000` indicates that the server has started. If the entry is not yet visible, run `docker logs kis-trade-mcp` again after about ten seconds.

If a container with that name exists, check its image, ports, and purpose. Reuse it with `docker start kis-trade-mcp` if its code is current and its configuration matches. Only remove it with `docker rm -f kis-trade-mcp` when recreation is necessary. Removing the container does not cancel orders already accepted by the paper-trading service.

If port 3000 is already in use, change only the first number, e.g. `-p 127.0.0.1:3001:3000`, and use 3001 in every address below.

Binding the port to `127.0.0.1:3000` limits access to the local computer. Keep this restriction because the server includes order tools.

## 4. Check that it is running

This step checks server availability only. In the tested version, `/sse` returns HTTP 200 without a token; omit the token from the command line. Step 6 verifies authentication through a paper-trading query.

macOS:
```bash
curl -sS --max-time 5 -D- -o /dev/null http://127.0.0.1:3000/sse
```

Windows PowerShell (`curl.exe`, not `curl`; `NUL`, not `/dev/null`):
```powershell
curl.exe -sS --max-time 5 -D- -o NUL http://127.0.0.1:3000/sse
```

`HTTP/1.1 200 OK` with `content-type: text/event-stream` in the response headers confirms that the server is up. SSE keeps the connection open, so `--max-time 5` may end with `curl: (28) Operation timed out` after five seconds; that is normal.

An invalid token produces an `Unauthorized: invalid or missing MCP access token` error when a tool is called. Some AI tools display only `Invalid request parameters`. The upstream version may affect this behavior.

## 5. Connect an AI tool

The AI tool connects to the local MCP server at `http://127.0.0.1:3000/sse` through `mcp-remote`, passing the token from `kis.env` in the `Authorization: Bearer` header. If you changed the host port in step 3, update all addresses below. Use `127.0.0.1` rather than `localhost`, which may resolve to an IPv6 address on some systems.

### Claude Desktop

Open the config file. In Claude Desktop go to Settings → Developer → Edit Config, or open it directly:
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

**Back up any existing configuration file and add only the `kis-trade-mcp` entry to `mcpServers`.** Preserve the other MCP servers and settings. Use the entire example below only if the configuration file does not exist or is empty. Replace `YOUR_TOKEN_SAME_AS_ENV` with the `MCP_ACCESS_TOKEN` value from `kis.env`.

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

Save the configuration, quit Claude Desktop completely (File → Quit), and relaunch it. Check that `kis-trade-mcp` appears in the connector list. Step 6 verifies the actual connection through a tool call.

### Codex CLI

The config file is `~/.codex/config.toml` on macOS and Linux, and `%USERPROFILE%\.codex\config.toml` on Windows. Back up the existing file, add the block below, and replace `YOUR_TOKEN_SAME_AS_ENV` with the `MCP_ACCESS_TOKEN` value from `kis.env`.

```toml
[mcp_servers.kis-trade-mcp]
command = "npx"
args = ["-y", "mcp-remote", "http://127.0.0.1:3000/sse", "--header", "Authorization: Bearer YOUR_TOKEN_SAME_AS_ENV"]
startup_timeout_sec = 60
tool_timeout_sec = 120
```

Keep the default manual confirmation for tool calls. Do not automatically approve every tool on this server, which also exposes order, modification, and cancellation tools. In an unattended run using Codex CLI 0.162 (October 2026), Codex answered from web search rather than calling KIS tools when approval could not be requested. If unattended operation is necessary, inspect the tool list and allow only read-only tools; leave order tools disabled or require explicit approval. Consult the documentation for your installed version to configure per-tool approvals.

### Cursor

Enter the same address `http://127.0.0.1:3000/sse` and the same header `Authorization: Bearer <TOKEN>` in the MCP settings. The tool list must be visible and the paper query in step 6 must work.

## 6. Verify the installation

In the AI tool's chat, type "Use KIS Trading MCP to look up the current price of Samsung Electronics (005930) on my paper account, and tell me the query time and whether it was the paper environment".

Confirm the following before considering the installation complete:
- The KIS Trading MCP tool was actually called, as indicated by the tool-call record or tool name.
- The response includes the paper-trading environment, stock code 005930, query time, and returned current price.

A value obtained from web search or generated without a tool call does not establish a successful installation. Recheck the connection and token in step 5 if the tool was not called. Live queries using sample credentials may produce a key error such as `EGW00304`; live queries are not required for installation verification.

## 7. Optional paper-trading order exercise

A successful query in step 6 is sufficient for installation verification. The following optional exercise checks order tools on a paper-trading account only.

1. Confirm that the account in use is the paper account.
2. Type "Prepare a limit buy for one share of Samsung Electronics on my paper account at 20% below the current price. Adjust the price to the valid tick size, and before sending show me the stock, quantity, price, and order type and wait for my approval".
3. Review the stock, quantity, price, and order type before approving the order. **Even a low-priced limit buy can execute during a sharp intraday decline.** Although paper trading does not use real funds, check whether the order has executed.
4. When the order number appears, type "Check whether that order has been filled" and confirm the acceptance and execution status.
5. If unfilled quantity remains, type "Cancel only the remaining unfilled quantity", then query again to confirm the cancellation. If it filled, record the execution status.

If a `CANO` error occurs, check whether the server code includes the October 27, 2026 fixes. For older code, clone and rebuild as described in step 1.

Order tools may be restricted by the AI tool's policy or permissions. In that case, place the order yourself in the broker's paper-trading screen and use the AI tool for queries only.

If you encounter a problem or finish the order exercise, follow these steps:
1. If you set up any scheduled run (routine) in the AI tool, disable it first.
2. Use the order/execution history query to check for open orders and cancel them if needed.
3. Only then stop the server. **Stopping the server or removing the container does not cancel orders that were already accepted.**

## 8. Renew your paper-trading account

When the paper-trading participation period ends and you apply again, the account number may change (three months as shown on the site in October 2026). App keys are issued separately for each account number, so use [추가신청] (Add Application) under [서비스 신청/조회] (Service Application/Status) in KIS Developers to get keys for the new number. After reapplying, check the account number and the issued keys, and if anything changed, update as follows.

1. Replace `KIS_PAPER_APP_KEY` in `kis.env` with the new value.
2. Replace `KIS_PAPER_APP_SECRET` with the new value.
3. Replace `KIS_PAPER_STOCK` with the new paper account number.
4. Run `docker rm -f kis-trade-mcp`, then recreate the container with the `docker run` command in step 3.

`--env-file` is read only when the container is created, so `docker restart` does not pick up the changes. Recreating the container also removes the old key's token file stored inside the container. If you mounted a volume, however, a token file inside it may remain, so check it yourself.

## Troubleshooting

The table lists common causes and remedies. If a problem persists, check the keys, environment (paper or live), server code version, and `docker logs`.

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
| You delegated to an AI agent and it stops at the first command | The agent (Cursor, Codex, Claude Code) is not logged in, or `kis.env` is not in the working folder | Log in interactively and create `kis.env` first, then restart |

### Advanced environments: Windows over SSH or unattended, WSL2

This section is not required for a standard desktop installation.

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
