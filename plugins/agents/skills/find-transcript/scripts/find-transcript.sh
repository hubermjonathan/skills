#!/usr/bin/env bash
set -uo pipefail

if [ -n "${TRANSCRIPT_DIRS:-}" ]; then
	IFS=: read -r -a stores <<<"$TRANSCRIPT_DIRS"
else
	stores=(
		"$HOME/.claude/projects"
		"$HOME/.codex/sessions"
		"$HOME/.cursor/projects"
		"$HOME/.t3/userdata/statev2.sqlite"
	)
fi

if [ "${1:-}" = --stores ]; then
	(IFS=:; printf '%s\n' "${stores[*]}")
	exit 0
fi

phrase="${1:?usage: find-transcript.sh \"<phrase>\" [days] | --stores}"
days="${2:-2}"
case "$days" in '' | *[!0-9]*) echo "days must be a whole number" >&2; exit 2 ;; esac

# T3 Code keeps every thread it runs in one SQLite database, after the agent's own store drops the
# session. A match there is written out as JSONL, so callers read it like any other transcript.
search_t3() {
	command -v sqlite3 >/dev/null || return
	local sq="'" thread out
	thread="$(sqlite3 -readonly "$1" "
		select i.thread_id from orchestration_v2_projection_turn_items i
		join orchestration_v2_projection_threads t using (thread_id)
		where i.updated_at >= strftime('%Y-%m-%dT%H:%M:%fZ', 'now', '-$days days')
			and json_extract(t.payload_json, '\$.lineage.parentThreadId') is null
			and instr(i.payload_json, '${phrase//$sq/$sq$sq}') > 0
		order by i.updated_at desc limit 1" 2>/dev/null)"
	[ -n "$thread" ] || return
	out="${XDG_CACHE_HOME:-$HOME/.cache}/find-transcript/$(printf '%s' "$thread" | tr -c 'A-Za-z0-9._-' '_').jsonl"
	mkdir -p "${out%/*}"
	sqlite3 -readonly "$1" "
		select json_object('type', type, 'updated_at', updated_at, 'payload', json(payload_json))
		from orchestration_v2_projection_turn_items
		where thread_id = '${thread//$sq/$sq$sq}'
		order by ordinal, turn_item_id" >"$out" && printf '%s\n' "$out"
}

dirs=("${stores[@]}")
if [ -z "${TRANSCRIPT_DIRS:-}" ]; then
	encoded="$(printf '%s' "$PWD" | tr '/.' '--')"
	dirs=("$HOME/.claude/projects/$encoded" "${dirs[@]}")
fi

for d in "${dirs[@]}"; do
	if [ -f "$d" ]; then
		hit="$(search_t3 "$d")"
	elif [ -d "$d" ]; then
		hit="$(find "$d" -type f -name '*.jsonl' -not -path '*/subagents/*' -mtime "-$days" -print0 2>/dev/null \
			| xargs -0 -r ls -t 2>/dev/null \
			| while read -r f; do grep -lF -- "$phrase" "$f" 2>/dev/null && break; done)"
	else
		continue
	fi
	if [ -n "$hit" ]; then
		printf '%s\n' "$hit"
		exit 0
	fi
done
exit 1
