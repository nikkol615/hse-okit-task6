set -euo pipefail

title=$1
shift
report=static-analysis.md

if [[ ! -f "$report" ]]; then
    {
        printf '# Результаты проверок\n\n'
        printf 'Дата запуска (UTC) %s\n\n' "$(date -u '+%Y-%m-%d %H:%M:%S')"
        printf 'Версия проекта `%s`\n\n' "${GITHUB_SHA:-local}"
        python --version
        printf '\n'
    } > "$report"
fi

{
    printf '## %s\n\n' "$title"
    printf '```text\n$ %s\n' "$*"
} >> "$report"

finish() {
    status=$?
    printf '\n```\n\nКод возврата `%s`\n\n' "$status" >> "$report"
    exit "$status"
}

trap finish EXIT
"$@" 2>&1 | tee -a "$report"
