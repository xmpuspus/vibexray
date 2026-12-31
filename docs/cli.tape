# vibexray command line demo (VHS, https://github.com/charmbracelet/vhs)
#
# A real scan of the pinned support-bot prototype, with no AI host. Regenerate with:
#   make cli-gif
#
# The fixture is the code from a real review. Both scans use the static defaults.

Output tmp/cli/cli.mp4

Set Theme "Github"
Set FontSize 19
Set Width 1320
Set Height 740
Set Padding 20
Set TypingSpeed 40ms
Set Shell "bash"

Hide
Type `export PATH="$PWD/.venv/bin:$PATH" && cd tmp/cli && export PS1='$ ' && export demo=../../tests/fixtures/review && clear`
Enter
Sleep 800ms
Show

Type "vibexray scan $demo/Snodrod__ai-support-agent --out before"
Sleep 500ms
Enter
Sleep 8s
Hide
Type "vibexray scan $demo/Snodrod__ai-support-agent --out after && clear"
Enter
Sleep 3s
Show
Type "vibexray review after --input $demo/review.json"
Enter
Sleep 6s
Type "vibexray compare before after"
Sleep 500ms
Enter
Sleep 5s
