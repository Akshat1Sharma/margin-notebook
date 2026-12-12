package margin;
import javax.tools.*;
import java.io.*;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.lang.reflect.InvocationTargetException;

/** Compile trusted, single-file, default-package Java programs for the browser playground. */
public final class QuickRunner {
    private static final int LIMIT = 64000;
    static final class Limited extends OutputStream {
        final ByteArrayOutputStream buf = new ByteArrayOutputStream();
        boolean truncated;
        public void write(int b) { if(buf.size()<LIMIT) buf.write(b); else truncated=true; }
        public String toString(){return buf.toString(StandardCharsets.UTF_8)+(truncated?"\n[output truncated]":"");}
    }
    public static synchronized String run(String source, String stdin) {
        JavaCompiler compiler = ToolProvider.getSystemJavaCompiler();
        if(compiler==null) return "Compiler unavailable in this runtime. Use the full Codespaces IDE.";
        DiagnosticCollector<JavaFileObject> diagnostics = new DiagnosticCollector<>();
        Map<String,ByteArrayOutputStream> classes = new HashMap<>();
        JavaFileObject input = new SimpleJavaFileObject(URI.create("string:///Main.java"),JavaFileObject.Kind.SOURCE){
            public CharSequence getCharContent(boolean ignore){return source;}
        };
        try(var std=compiler.getStandardFileManager(diagnostics,null,StandardCharsets.UTF_8);
            var manager=new ForwardingJavaFileManager<StandardJavaFileManager>(std){
                @Override public JavaFileObject getJavaFileForOutput(Location location,String className,JavaFileObject.Kind kind,FileObject sibling){
                    return new SimpleJavaFileObject(URI.create("mem:///"+className.replace('.','/')+kind.extension),kind){
                        public OutputStream openOutputStream(){var out=new ByteArrayOutputStream();classes.put(className,out);return out;}
                    };
                }
            }) {
            boolean ok=Boolean.TRUE.equals(compiler.getTask(null,manager,diagnostics,List.of("-proc:none"),null,List.of(input)).call());
            if(!ok){StringBuilder result=new StringBuilder("Compilation failed\n");for(var d:diagnostics.getDiagnostics())result.append(d.getKind()).append(" line ").append(d.getLineNumber()).append(": ").append(d.getMessage(Locale.ROOT)).append('\n');return result.toString();}
            ClassLoader loader=new ClassLoader(QuickRunner.class.getClassLoader()){
                @Override protected Class<?> findClass(String name)throws ClassNotFoundException{var data=classes.get(name);if(data==null)throw new ClassNotFoundException(name);byte[] b=data.toByteArray();return defineClass(name,b,0,b.length);}
            };
            var oldOut=System.out;var oldErr=System.err;var oldIn=System.in;var out=new Limited();var ps=new PrintStream(out,true,StandardCharsets.UTF_8);
            try {System.setOut(ps);System.setErr(ps);System.setIn(new ByteArrayInputStream(stdin.getBytes(StandardCharsets.UTF_8)));Class<?> main=loader.loadClass("Main");main.getMethod("main",String[].class).invoke(null,(Object)new String[0]);return "Compilation succeeded\n\n"+out+"\n[main returned]";}
            catch(InvocationTargetException e){e.getCause().printStackTrace(ps);return "Runtime exception\n\n"+out;}
            catch(Throwable e){e.printStackTrace(ps);return "Execution failed\n\n"+out;}
            finally {System.setOut(oldOut);System.setErr(oldErr);System.setIn(oldIn);ps.close();}
        }catch(Throwable e){return "Compiler/runtime error: "+e;}
    }
}
