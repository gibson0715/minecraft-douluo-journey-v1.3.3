package atelier.capture;

import java.io.*;
import java.nio.ByteBuffer;
import java.nio.channels.Channels;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicLong;

/** One RGB frame per accepted render. 30 is only an intermediate transport clock. */
final class FramePipe {
    final int w, h;
    final Path dir;
    final long start = System.nanoTime();
    final ArrayBlockingQueue<ByteBuffer> pool = new ArrayBlockingQueue<>(5);
    private record Row(ByteBuffer rgb, String row) {}
    private final ArrayBlockingQueue<Row> todo = new ArrayBlockingQueue<>(6);
    private static final Row STOP = new Row(null, "");
    private final Process ff;
    private final Thread writer;
    private final AtomicLong readNanos = new AtomicLong();
    int submitted, skipped;
    volatile String reason;
    volatile boolean done, broken;
    private volatile int written;
    private long first;
    private int peak;

    FramePipe(Path exe, Path root, String name, int w, int h) throws IOException {
        if (!exe.isAbsolute() || !Files.isRegularFile(exe) || !Files.isExecutable(exe))
            throw new IOException("Set dlrec.ffmpeg to an absolute path to a local FFmpeg executable");
        if (w<2 || h<2 || (w|h)%2!=0 || w>1920 || h>1080)
            throw new IOException("Use even dimensions up to 1920x1080. Try 1280x720.");
        this.w=w;
        this.h=h;
        Files.createDirectories(root);
        if (Files.getFileStore(root).getUsableSpace()<536870912L) throw new IOException("Less than 512 MiB free");
        String now = LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyyMMdd-HHmmss-SSS"));
        dir=Files.createDirectory(root.resolve(now+"-"+name));
        for(int i=0;i<5;i++) pool.add(ByteBuffer.allocateDirect(w*h*3));
        ff=new ProcessBuilder(exe.toString(),"-hide_banner","-loglevel","error","-nostdin","-n",
            "-f","rawvideo","-framerate","30","-pixel_format","rgb24","-video_size",w+"x"+h,"-i","pipe:0",
            "-filter_threads","1","-vf","vflip,scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p",
            "-c:v","libx264","-g","45","-bf","0","-tune","zerolatency","-crf","16","-preset","superfast",
            "-threads","2","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
            "-an","-movflags","+faststart",dir.resolve("raw.mp4").toString())
            .redirectError(dir.resolve("encoder.log").toFile()).redirectOutput(ProcessBuilder.Redirect.DISCARD).start();
        writer=new Thread(this::write,"Atelier-VideoPipe");
        writer.setDaemon(true);
        writer.start();
        System.out.println("[DLREC] START "+dir+" "+w+"x"+h);
    }

    void offer(ByteBuffer rgb, long now, String camera, long cost) {
        if (submitted==0) first=now;
        readNanos.addAndGet(cost);
        String line=submitted+"\t"+((now-first)/1e6)+"\t"+camera+"\t"+(cost/1e6);
        todo.add(new Row(rgb,line));
        submitted++;
        peak=Math.max(peak,todo.size());
    }
    private void write() {
        try {
            try (var tsv=Files.newBufferedWriter(dir.resolve("frames.tsv"),StandardCharsets.UTF_8,StandardOpenOption.CREATE_NEW);
                 var ch=Channels.newChannel(new BufferedOutputStream(ff.getOutputStream(),131072))) {
                tsv.write("frame\tms\ttick\tdelta\tx\ty\tz\tyaw\tpitch\tmark\tread_ms\n");
                for (;;) {
                    var r=todo.take();
                    if(r==STOP) break;
                    var bytes=r.rgb();
                    while (bytes.hasRemaining()) ch.write(bytes);
                    tsv.write(r.row());
                    tsv.newLine();
                    written++;
                    pool.offer(bytes);
                    if(written%120==0) {
                        tsv.flush();
                        if(Files.getFileStore(dir).getUsableSpace()<268435456L) throw new IOException("Less than 256 MiB free");
                    }
                }
            }
            if(!ff.waitFor(12,TimeUnit.SECONDS)||ff.exitValue()!=0||written!=submitted||written<2)
                throw new IOException("Incomplete recording. Inspect encoder.log and frame count.");
            String log="reason="+reason+"\nframes="+written+"\nskipped="+skipped+"\nwidth="+w+"\nheight="+h+
                "\npeak_queue="+peak+"\nmean_read_ms="+(readNanos.get()/1e6/written)+"\n";
            Files.writeString(dir.resolve("session.txt"),log,StandardOpenOption.CREATE_NEW);
            System.out.println("[DLREC] SAVED "+dir+" frames="+written+" skipped="+skipped+" stop="+reason);
        } catch(Exception ex) {
            broken=true;
            System.err.println("[DLREC] FAILED "+dir+" "+ex);
            try { Files.writeString(dir.resolve("failed.txt"),ex.toString(),StandardOpenOption.CREATE_NEW); }
            catch(IOException ignored) {}
        } finally {
            if (ff.isAlive()) ff.destroyForcibly();
            pool.clear();
            todo.clear();
            done=true;
        }
    }
    void stop(String why) {
        if(reason!=null||done)return;
        reason=why;
        todo.offer(STOP);
        // Protect shutdown even if an encoder process stops consuming the pipe.
        Thread watchdog=new Thread(()->await(15000),"Atelier-EncoderTimeout");
        watchdog.setDaemon(true);
        watchdog.start();
    }
    void await(long ms) {
        try { writer.join(ms); }
        catch(InterruptedException e) { Thread.currentThread().interrupt(); }
        if(writer.isAlive()) { ff.destroyForcibly(); writer.interrupt(); }
    }
}
