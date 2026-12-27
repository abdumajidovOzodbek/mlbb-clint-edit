# try several ways into the last move, count contacts; prints the total per variant
import sys,re,subprocess,os
v=sys.argv[1]; R0='/tmp/claude-0/s/865274369941/scratchpad/n1/'; t=open(R0+'b/pose.py').read(); a,b=sys.argv[2],sys.argv[3]
t=t.replace('[(.07,1.25),(.40,1.33),',a).replace(',.36)])',f',{b})])').replace("bl/pose{W}.blend","bl/try_"+v+".blend")
open(R0+f'b/_try_{v}.py','w').write(t); subprocess.run([sys.executable,R0+f'b/_try_{v}.py','2'],capture_output=True); os.remove(R0+f'b/_try_{v}.py')
o=subprocess.run([sys.executable,R0+'b/selfhit.py',f'try_{v}.blend','0','36','2'],capture_output=True,text=True).stdout
print(v,a,b,[tuple(int(x) for x in re.findall(r'\d+',l)[1:]) for l in o.splitlines() if l.startswith('T ')])
