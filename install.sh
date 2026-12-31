set -eu
cd "$(dirname "$0")"
test "$(gh api user --jq .login)" = jamaloukdach
repo=jamaloukdach/opensource-pilot
test "$(gh repo view "$repo" --json visibility,isEmpty --jq '.visibility=="PUBLIC" and .isEmpty')" = true
python3 -m unittest
git init -b main
git add README.md pilot.py test_pilot.py install.sh index.html .github/workflows/daily.yml
git commit -m "Launch daily contributor spotlight"
git remote add origin "https://github.com/$repo.git"
git -c credential.helper='!gh auth git-credential' push -u origin main
gh workflow run daily.yml -R "$repo"
