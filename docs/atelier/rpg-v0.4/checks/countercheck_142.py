"""Run locally on a trusted checkout only. Python 3.10+, JDK 17+. No game or save access."""
from pathlib import Path
import sys, subprocess, tempfile, hashlib, re
if len(sys.argv)!=2:
    raise SystemExit("python -B countercheck_142.py <Douluo-Impact142>")
f=Path(sys.argv[1])/'mod/src/main/java/com/douluo/ui/HerbGardenManager.java'
if not f.is_file():
    print('SKIP: HerbGardenManager.java is not present in this tree. No source tested.')
    raise SystemExit(77)
s=f.read_text('utf8')
def method(name,kind):
    head='private static '+kind+' '+name+'('
    a=s.index(head)
    return s[a:s.index('\n    }',a)+6]
m=method('countCmd','int')+'\n'+method('removeCmd','boolean')
print("Source",f.name,hashlib.sha256(s.encode()).hexdigest(),flush=True)
print("Order caller checks return value:",not bool(re.search(r'^\s*removeCmd\(p, needCmd, 2\);',s,re.M)),flush=True)
src=r"""
class Check {
 static class ItemStack {
   int n; static final ItemStack EMPTY=new ItemStack(0); ItemStack(int n){this.n=n;}
   boolean isEmpty(){return n<=0;} int getCount(){return n;}
   void decrement(int m){if(n<m) throw new AssertionError(); n-=m;}
 }
 static class CustomItems {static int cmdOf(ItemStack s){return s.isEmpty()?0:101;}}
 static class Inventory {
  final ItemStack[] slots=new ItemStack[41]; Inventory(){java.util.Arrays.fill(slots,ItemStack.EMPTY);}
  int size(){return slots.length;} ItemStack getStack(int i){return slots[i];}
  void setStack(int i,ItemStack stack){slots[i]=stack;}
 }
 static class ServerPlayerEntity {
  final Inventory inv=new Inventory(); Inventory getInventory(){return inv;}
  ItemStack getOffHandStack(){return inv.getStack(40);}
 }
"""+m+r"""
 public static void main(String[] args){
   int failures=0;
   System.out.println("main off actual counted attempted paid_full left   result");
   for(int[] pair:new int[][]{{0,0},{1,0},{2,0},{0,1},{0,2},{1,1}}){
    var p=new ServerPlayerEntity();
    p.inv.setStack(0,new ItemStack(pair[0]));p.inv.setStack(40,new ItemStack(pair[1]));
    int a=pair[0]+pair[1],count=countCmd(p,101);
    boolean attempted=count>=2, paid=attempted&&removeCmd(p,101,2);
    int left=p.inv.getStack(0).n+p.getOffHandStack().n;
    boolean ok=(count==a && attempted==(a>=2) && paid==attempted && left==(a>=2?a-2:a));
    if(!ok)failures++;
    System.out.printf("%4d %3d %6d %7d %9b %9b %4d   %s%n",pair[0],pair[1],a,count,attempted,paid,left,ok?"OK":"FAIL");
   }
   if(failures>0){System.err.println("Failing cases: "+failures+" (isolated source + inventory stub)"); System.exit(1);}
 }
}
"""
with tempfile.TemporaryDirectory() as wd:
    Path(wd,'Check.java').write_text(src,'utf8')
    args=['java','-Xmx72m','-XX:ActiveProcessorCount=1','-XX:+UseSerialGC','-Dfile.encoding=UTF-8','Check.java']
    raise SystemExit(subprocess.run(args,cwd=wd,timeout=30).returncode)
