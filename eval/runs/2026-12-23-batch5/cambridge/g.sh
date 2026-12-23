cd /Users/haydenterjeson/Projects/public-procurement-intelligence
R=eval/runs/2026-12-23-batch5/cambridge
g(){ .venv/bin/python tools/fetch.py get "$1" --run $R --note "$2"; }
lg(){ .venv/bin/python tools/fetch.py log --run $R --tool "web search" --query "$1" --results $2 --useful $3 --note "$4"; }
