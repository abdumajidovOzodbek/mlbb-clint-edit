cd "$(dirname "$0")"; for n in "$@"; do python3 prep4.py $n && python3 smooth.py $n fix; done
