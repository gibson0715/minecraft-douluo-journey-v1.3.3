package com.douluo.ui.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.gl.ShaderProgram;
import org.joml.Matrix4f;
import org.lwjgl.system.MemoryUtil;
import org.slf4j.LoggerFactory;

import java.io.*;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.concurrent.*;
import java.util.zip.GZIPInputStream;
import static org.lwjgl.opengl.GL30.*;

/**
 * Immutable indexed surfaces. CPU decoding is serialized off the game thread. Only
 * the render thread owns GL state. Limits apply to the scene, not per combatant.
 */
final class FacetArchive {
    private static final int SURFACES=0x444c4e31, MASONRY=0x444c4231;
    private static final int MAX_BYTES=26*1024*1024;
    private static final Map<String,Book> shelf=new LinkedHashMap<>(24,.75f,true);
    private static final ExecutorService reader=Executors.newSingleThreadExecutor(r->{
        Thread t=new Thread(r,"Douluo surface reader");
        t.setDaemon(true);t.setPriority(Thread.NORM_PRIORITY-1);return t;
    });
    private static int resident;
    private record Page(int part, byte[] vertices, byte[] indices){
        int bytes(){return vertices.length+indices.length;}
    }
    private static Page[] decode(String path) throws IOException {
        var raw=FacetArchive.class.getResourceAsStream("/assets/douluoui/"+path);
        if(raw==null)throw new FileNotFoundException(path);
        try(raw;var in=new DataInputStream(new BufferedInputStream(new GZIPInputStream(raw,32768),65536))){
            int signature=in.readInt();
            boolean stone=signature==MASONRY;
            if(!(stone || signature==SURFACES))throw new IOException("Unknown surface type");
            int parts=stone?1:in.readUnsignedByte();
            if(parts<1 || parts>14)throw new IOException("Part count");
            int taken=0,seen=0;
            Page[] pages=new Page[parts];
            for(int page=0;page<parts;page++){
                int id=stone?0:in.readUnsignedByte();
                int nv=in.readInt(),ni=stone?0:in.readInt();
                if(id>=24 || (seen&(1<<id))!=0 || nv<3 || ni<0 || ni>189000 || ni%3!=0
                        || (stone ? nv>330000 || nv%3!=0 : nv>65535 || ni==0))
                    throw new IOException("Invalid surface header");
                seen|=1<<id;
                int bytes=nv*(stone?16:32);
                taken+=bytes+ni*2;
                if(taken>6*1024*1024)throw new IOException("Surface file too large");
                ByteBuffer v=ByteBuffer.allocate(bytes).order(ByteOrder.nativeOrder());
                float scale=stone?1/256f:1/2048f;
                for(int i=0;i<nv;i++){
                    v.putFloat(in.readShort()*scale).putFloat(in.readShort()*scale).putFloat(in.readShort()*scale);
                    if(stone){
                        v.put(in.readByte()).put(in.readByte()).put(in.readByte()).put(in.readByte());
                    }else{
                        in.readByte();
                        v.put(in.readByte()).put(in.readByte()).put(in.readByte()).put((byte)255);
                        v.putFloat(in.readShort()*scale).putFloat(in.readShort()*scale);
                        int surface=in.readUnsignedByte(),joint=in.readUnsignedByte();
                        if(surface>31 || joint>31)throw new IOException("Material or joint");
                        v.putShort((short)((joint<<5)|surface)).putShort((short)in.readUnsignedByte());
                        v.put(in.readByte()).put(in.readByte()).put(in.readByte()).put((byte)0);
                    }
                }
                ByteBuffer e=ByteBuffer.allocate(ni*2).order(ByteOrder.nativeOrder());
                for(int i=0;i<ni;i++){
                    int ix=in.readUnsignedShort();
                    if(ix>=nv)throw new IOException("Index");
                    e.putShort((short)ix);
                }
                pages[page]=new Page(id,v.array(),e.array());
            }
            if(in.read()!=-1)throw new IOException("Trailing bytes");
            return pages;
        }
    }

    private static void transfer(int target,byte[] data){
        ByteBuffer up=MemoryUtil.memAlloc(data.length);
        try{
            up.put(data).flip();
            glBufferData(target,up,GL_STATIC_DRAW);
        }finally{MemoryUtil.memFree(up);}
    }

    static final class Surface {
        private final int vao,vbo,ebo,count,bytes;
        private Surface(Page page){
            boolean indexed=page.indices.length>0;
            count=indexed?page.indices.length/2:page.vertices.length/16;
            bytes=page.bytes();
            int stride=indexed?32:16;
            vao=glGenVertexArrays();vbo=glGenBuffers();ebo=indexed?glGenBuffers():0;
            try{
                glBindVertexArray(vao);
                glBindBuffer(GL_ARRAY_BUFFER,vbo);
                transfer(GL_ARRAY_BUFFER,page.vertices);
                // Private immutable streams have no entity, block normal, tangent
                // or mid-tex slots. Avoid a shader-pack's world-format expansion.
                glEnableVertexAttribArray(0);
                glVertexAttribPointer(0,3,GL_FLOAT,false,stride,0L);
                glEnableVertexAttribArray(1);
                glVertexAttribPointer(1,4,GL_UNSIGNED_BYTE,true,stride,12L);
                if(indexed){
                    glEnableVertexAttribArray(2);
                    glVertexAttribPointer(2,2,GL_FLOAT,false,32,16L);
                    glEnableVertexAttribArray(3);
                    glVertexAttribIPointer(3,2,GL_SHORT,32,24L);
                    glEnableVertexAttribArray(4);
                    glVertexAttribPointer(4,3,GL_BYTE,true,32,28L);
                    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER,ebo);
                    transfer(GL_ELEMENT_ARRAY_BUFFER,page.indices);
                }
            }catch(RuntimeException ex){close();throw ex;}
        }
        private void close(){
            glDeleteVertexArrays(vao);glDeleteBuffers(vbo);
            if(ebo!=0)glDeleteBuffers(ebo);
        }
        int faces(){return count/3;}
        void draw(Matrix4f matrix,ShaderProgram shader){
            shader.modelViewMat.set(matrix);
            shader.projectionMat.set(RenderSystem.getProjectionMatrix());
            glBindVertexArray(vao);
            try{
                shader.bind();
                if(ebo!=0)glDrawElements(GL_TRIANGLES,count,GL_UNSIGNED_SHORT,0L);
                else glDrawArrays(GL_TRIANGLES,0,count);
            }finally{shader.unbind();}
        }
    }
    /** Save once per pass. Do not invalidate the engine's binding cache. */
    static final class Bindings implements AutoCloseable {
        private final int vao=glGetInteger(GL_VERTEX_ARRAY_BINDING),vbo=glGetInteger(GL_ARRAY_BUFFER_BINDING);
        @Override public void close(){
            glBindVertexArray(vao);glBindBuffer(GL_ARRAY_BUFFER,vbo);
        }
    }
    static final class Book {
        private final String key;
        private CompletableFuture<Page[]> decoded;
        private final Surface[] parts=new Surface[24];
        private boolean ready;
        private int touched;
        private Book(String path){
            key=path;
            decoded=CompletableFuture.supplyAsync(()->{
                try{return decode(path);}catch(IOException e){throw new CompletionException(e);}
            },reader);
        }
        Surface get(int id){return ready?parts[id]:null;}
        private void upload(){
            if(decoded==null || !decoded.isDone())return;
            try{
                Page[] pages=decoded.join();
                try(var bindings=new Bindings()){
                    for(var page:pages){
                        Surface mesh=new Surface(page);
                        parts[page.part]=mesh;
                        resident+=mesh.bytes;
                    }
                }
                ready=true;
            }catch(RuntimeException e){
                close();
                LoggerFactory.getLogger("Douluo/Art").warn("Using procedural fallback for {}",key,e);
            }finally{decoded=null;}
        }
        private void close(){
            if(decoded!=null)decoded.cancel(false);
            decoded=null;ready=false;
            for(int i=0;i<parts.length;i++)if(parts[i]!=null){
                resident-=parts[i].bytes;
                parts[i].close();parts[i]=null;
            }
        }
    }

    static void request(String path){
        Book b=shelf.get(path);
        if(b==null){
            if(FrameBudget.critical() || shelf.size()>=24)return;
            int pending=0;
            for(var it:shelf.values())if(it.decoded!=null && ++pending>=3)return;
            b=new Book(path);
            shelf.put(path,b);
        }
        b.touched=SceneDirector.time();
    }
    static Book get(String path){
        request(path);
        Book b=shelf.get(path);
        if(b!=null && !b.ready)b.upload();
        return b!=null && b.ready?b:null;
    }
    static void idle(){
        int tick=SceneDirector.time();
        int cap=FrameBudget.pressured()?MAX_BYTES/2:MAX_BYTES;
        // Warm one ready upload before the first turn of the animation.
        if(!FrameBudget.critical() && resident<cap){
            for(var book:shelf.values())if(book.decoded!=null && book.decoded.isDone()){
                book.upload();
                break;
            }
        }
        if(tick%40!=0 && resident<=cap)return;
        for(var it=shelf.values().iterator();it.hasNext();){
            var book=it.next();
            int age=tick-book.touched;
            if(age>600 || (age>0 && (resident>cap || shelf.size()>21)) || age>50 && book.decoded!=null){
                book.close();it.remove();
            }
        }
    }
    static void reset(){
        for(var b:shelf.values())b.close();
        shelf.clear();
    }
    private FacetArchive(){}
}
