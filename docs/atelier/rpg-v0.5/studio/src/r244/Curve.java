import com.douluo.ui.RingTiming;
public class Curve{
 public static void main(String[] args){
  for(int y:new int[]{1,25,99,100,999,1000,8500,9999,10000,90000,99999,100000,399900,999999,1000000,2000000})System.out.println(y+" "+RingTiming.loose(y));
 }
}