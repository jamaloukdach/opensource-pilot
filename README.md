# OpenSourcePilot

A daily invitation to help with Jamal's public projects. [Find the current spotlight](https://github.com/jamaloukdach/opensource-pilot/issues). Try the suggested task, describe what you observed and link a small pull request if you have a fix. Check each project's license before reusing code.

## Launch

Use an empty public jamaloukdach/opensource-pilot repository with main as the default branch. From the extracted folder with Git and GitHub CLI authenticated as jamaloukdach with workflow permissions, run

    bash install.sh

The installer pushes only the listed files and requests a manual preview. If workflow registration is delayed, use Actions → Daily pilot → Run workflow. See the daily-drafts artifact for post.txt. Manual runs skip public writes. For a local preview use python3 pilot.py with gh authenticated and automation environment variables unset.

Scheduled runs at 09:00 UTC create one issue per featured project and refresh one daily board. Keep Issues and Actions enabled. To stop, disable Daily pilot under Actions. GitHub can delay schedules or disable them after prolonged inactivity. Edit PROJECTS in pilot.py to change the rotation. Previous issues remain public even if a repository becomes private.

## Optional AI and draft pull requests

Under Settings → Secrets and variables → Actions, set repository variable ENABLE_MODELS to yes only after confirming GitHub Models is available and paid usage is disabled. This requests one generation per run. The model receives a curated task, no source files. Without this variable there is no AI usage. No Gemini key is needed.

For scheduled draft PRs add GH_AGENT_TOKEN as a repository secret, a fine-grained GitHub token limited to the four selected public projects and this hub, with Contents and Pull requests read/write. Review target workflows first because pushes can trigger CI. Without this secret, drafts stay in artifacts. Friday proposes one study planner example in the hub. Other days propose contributor walkthroughs. Existing paths or branches block duplicate proposals. If a write fails after branch creation, inspect the branch before retrying. No automatic merging. Only Python syntax is checked on generated code. Review all drafts manually.

LinkedIn and DEV posts are copy-ready text only. No social accounts are connected. For the portfolio enable Settings → Pages → Deploy from a branch → main → / (root).
