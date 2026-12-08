#!/bin/sh
# Usage: attach.sh <pr> <url> <sha> [--share-note] [gh flags, such as --repo owner/name]
#        attach.sh <pr> --outdated [gh flags]
#        attach.sh <pr> --shared [gh flags]
#        attach.sh <pr> --url [gh flags]
# Posts a PR comment that links the walkthrough and names <sha>, the commit the page shows. When
# this account posted one before, it edits that comment instead, so the PR keeps one.
# --share-note asks the author to share the page. The note appears on the first attach and stays
# on later ones that pass the flag. Once someone deletes it, it stays gone. --shared deletes it.
# --outdated marks the comment outdated when the PR's head is past the commit it names.
# --url prints the link of the walkthrough already posted, or nothing.
# The description and the other comments never reach stdout, so the agent running this never reads them.
set -eu
pr=$1 mode=$2
shift 2
share=0
case $mode in
  --url | --shared | --outdated) ;;
  *)
    url=$mode mode=attach
    sha=$(printf %.7s "${1:?usage: attach.sh <pr> <url> <sha> [--share-note] [gh flags]}")
    shift
    if [ "${1:-}" = --share-note ]; then share=1; shift; fi
    ;;
esac
old=$(mktemp)
trap 'rm -f "$old"' EXIT
gh pr view "$pr" "$@" --json comments --jq '
  [.comments[] | select(.viewerDidAuthor and (.body | startswith("<!-- pr-walkthrough -->")))]
  | last // empty | .id, .body' | tr -d '\r' > "$old"
id=$(sed -n 1p "$old")
had_url=$(sed -n 's/.*\*\*\[Walkthrough\](\([^)]*\))\*\*.*/\1/p' "$old" | head -n 1)
had_sha=$(sed -n 's/.*)\*\* of `\([0-9a-f]*\)`.*/\1/p' "$old" | head -n 1)
kept=0
if grep -q '^> \[!IMPORTANT\]' "$old"; then kept=1; fi

render() { # <url> <sha> <share note: 0 or 1> <commits since>
  printf '<!-- pr-walkthrough -->\n> [!NOTE]\n> 🤖 **An agent posted this walkthrough**\n\n'
  if [ "$4" -gt 0 ]; then
    if [ "$4" = 1 ]; then word=commit; else word=commits; fi
    printf '> [!WARNING]\n> 🗺️ **[Walkthrough](%s)** of `%s` is outdated: %s %s landed since.\n' "$1" "$2" "$4" "$word"
  else
    printf '> [!TIP]\n> 🗺️ **[Walkthrough](%s)** of `%s`: start the review here.\n' "$1" "$2"
  fi
  if [ "$3" = 1 ]; then
    printf '\n> [!IMPORTANT]\n> The walkthrough may be visible only to its author. Share it with the reviewers, with comment access, then mark this PR ready for review or delete this note.\n'
  fi
}
since() { # <sha> [gh flags]
  s=$1
  shift
  SHA=$s gh pr view "$pr" "$@" --json commits --jq '
    .commits | map(.oid | startswith(env.SHA)) | index(true) as $i
    | if $i == null then length else length - $i - 1 end'
}
save() { # <body> [gh flags]
  b=$1
  shift
  if [ -n "$id" ]; then
    gh api graphql -f id="$id" -f body="$b" -f query='
      mutation($id: ID!, $body: String!) { updateIssueComment(input: {id: $id, body: $body}) { issueComment { id } } }' > /dev/null
  else
    printf '%s\n' "$b" | gh pr comment "$pr" "$@" --body-file - > /dev/null
  fi
}

case $mode in
  --url)
    if [ -n "$id" ]; then printf '%s\n' "$had_url"; fi
    ;;
  --shared)
    if [ -z "$id" ] || [ "$kept" = 0 ]; then echo "$pr has no share note"; exit 0; fi
    save "$(render "$had_url" "$had_sha" 0 "$(since "$had_sha" "$@")")" "$@"
    echo "deleted the share note on $pr"
    ;;
  --outdated)
    if [ -z "$id" ]; then echo "$pr has no walkthrough comment"; exit 0; fi
    n=$(since "$had_sha" "$@")
    if [ "$n" = 0 ]; then echo "the walkthrough of $had_sha on $pr is current"; exit 0; fi
    save "$(render "$had_url" "$had_sha" "$kept" "$n")" "$@"
    echo "marked the walkthrough of $had_sha on $pr outdated: $n since"
    ;;
  attach)
    note=$share
    if [ -n "$id" ] && [ "$kept" = 0 ]; then note=0; fi
    save "$(render "$url" "$sha" "$note" 0)" "$@"
    echo "$(if [ -n "$id" ]; then echo updated; else echo posted; fi) the walkthrough comment for $sha on $pr$(if [ "$note" = 1 ]; then echo ', with the share note'; fi)"
    ;;
esac
