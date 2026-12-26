# Local Home Assistant with Docker Compose

Use `scripts/ha` to run a Home Assistant instance that loads the PyLoxone
integration from your checkout. Each Git worktree gets its own configuration,
container and localhost port so you can switch between branches or compare them
side by side. Use [the test suite](index.md#running-the-tests) for fixture-based
tests that do not need a Miniserver.

## Start an instance

You need Docker with the Compose plugin, Bash, curl and Python 3.

```bash
./scripts/ha up
./scripts/ha logs
```

The first run generates an ignored `.env` and `docker-compose.yaml`. The main
checkout uses port 8123. Open the URL shown by the script and complete Home
Assistant onboarding. The image defaults to the Home Assistant version in
`requirements-ha.txt`. Set `HA_VERSION` in your `.env` to try another version.

You can add Loxone from the Home Assistant UI. To use the helper for config
flows and entity inspection, create a long-lived access token from your Home
Assistant profile and set `HA_TOKEN` in that checkout's `.env`. For automatic
submission of the Loxone config form, also set:

```bash
LOXONE_HOST='miniserver.example'
LOXONE_PORT=80
LOXONE_USER='your-user'
LOXONE_PASSWORD='your-password'
```

Use Bash assignment syntax and keep this file local. With those values in place:

```bash
./scripts/ha status
./scripts/ha setup-start
./scripts/ha entities
./scripts/ha down
```

`setup-start` shows any remaining config flow step that Home Assistant returns.
`down` stops the instance and keeps its configuration for the next run.

## Run another branch in a worktree

```bash
git worktree add ../pyloxone-review your-review-branch
cd ../pyloxone-review
./scripts/worktree-init
./scripts/ha up
```

The review branch must contain the helper scripts. Initialization copies the
Loxone settings and Home Assistant version from the main checkout's `.env`
into the new worktree's ignored `.env`. It leaves the Home Assistant token
empty because each instance issues its own. Complete onboarding and add that
instance's token to use `setup-start` with the inherited settings.

Existing `.env` and Compose files are preserved on subsequent runs. If the
assigned port is busy, change `HA_PORT` and `HA_URL` together in the worktree's
`.env`. Shut down the instance before removing its worktree.
