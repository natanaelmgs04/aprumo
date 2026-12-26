import subprocess,sys,os,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S=os.environ.get('APRUMO_BLENDER',os.path.join(R,'.blender'))
B=S+'/bl/blender.exe'
env=dict(os.environ,BLENDER_USER_RESOURCES=S+'/blu')
a=sys.argv[1:]
cmd=[B,'-b','--python-exit-code','1','--python-expr','import sys;sys.path.insert(0,r"'+os.path.join(R,'blender')+'")','--python',os.path.join(R,a[0]),'--']+a[1:] if a[0].endswith('.py') else [B]+a
p=subprocess.run(cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
for l in p.stdout.decode('utf8','replace').splitlines():
    if l.strip() and not re.search(r'Saved:|^Fra:|Blender quit|\| Read ',l): print(l)
sys.exit(p.returncode)
