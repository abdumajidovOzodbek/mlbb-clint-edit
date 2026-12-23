cd "$(dirname "$0")"
for n in triple1 legend first unstop legend2 monster k10 triple2; do
  want=$(python3 -c "from plan import need;print(len({i for (c,b),v in need().items() if c=='$n' for i in v}))")
  until [ $(ls cl2/${n}_*.png 2>/dev/null | wc -l) -ge $want ]; do sleep 2; done
  python3 smooth.py $n
done
until [ -f cl2/base_0501.png ] || ! pgrep -f prep2.py >/dev/null; do sleep 2; done; sleep 3
while pgrep -f prep2.py >/dev/null; do sleep 2; done
cp cl2/base_*.png cl2/rank_*.png cl3/; ls cl3 | grep -vc tmp; echo chaindone
