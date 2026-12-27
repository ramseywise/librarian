# shellcheck shell=bash
# Functions for papers-nightly.sh, kept apart so the tests can load them without starting a run.

# launchd_path: the PATH for a launchd job, which starts with a bare one. Puts the directory of a
# `claude` binary first: the native installer's ~/.local/bin, else nvm, else the newest copy bundled
# with the VS Code extension (its folder changes with every extension update, hence the glob).
launchd_path() {
    local dir=""
    if [ -x "$HOME/.local/bin/claude" ]; then
        dir="$HOME/.local/bin"
    else
        dir="$(ls -d "$HOME"/.nvm/versions/node/*/bin 2>/dev/null | tail -1)"
        if [ -z "$dir" ] || [ ! -x "$dir/claude" ]; then
            local ext
            ext="$(ls -d "$HOME"/.vscode/extensions/anthropic.claude-code-*/resources/native-binary 2>/dev/null \
                | sort -V | tail -1)"
            [ -n "$ext" ] && [ -x "$ext/claude" ] && dir="$ext"
        fi
    fi
    echo "${dir:+$dir:}/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
}

# limit_hit EXIT_STATUS OUTPUT: did this claude session end on a usage limit? A session can exit 0 and
# still say so, in a line of its own. A paper's summary can mention "rate limit" and exit 0, so that
# wording counts only on a failed exit.
limit_hit() {
    if echo "$2" | grep -qE "^(Claude usage limit reached|You've hit your (session|usage|weekly|[a-z]+ )?.*limit)"; then
        return 0
    fi
    [ "$1" -ne 0 ] && echo "$2" | grep -qiE "usage limit|session limit|rate limit|limit reached|resets [0-9a]"
}

# limit_text OUTPUT: the line naming the limit, for the log: "You've hit your session limit · resets 2:10am".
limit_text() {
    echo "$1" | grep -iE "limit|resets [0-9a]" | tail -1
}

# past_stop HOUR STOP_HOUR: is the run past its stop hour? 23:00 onward counts as the night before.
past_stop() {
    [ "$1" -ge "$2" ] && [ "$1" -lt 23 ]
}
