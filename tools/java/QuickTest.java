import margin.QuickRunner;
public class QuickTest {
 public static void main(String[] args){
 String ok=QuickRunner.run("public class Main { public static void main(String[] a){System.out.println(new java.util.Scanner(System.in).nextInt()*2);}}","21");
 String bad=QuickRunner.run("public class Main { oops }","");
 String err=QuickRunner.run("public class Main {public static void main(String[] a){throw new IllegalStateException(\"test\");}}","");
 if(!ok.contains("42")||!bad.contains("Compilation failed")||!err.contains("IllegalStateException"))throw new AssertionError(ok+bad+err);
 System.out.println("JDK compile, stdin, stdout, errors passed");
 }
}
