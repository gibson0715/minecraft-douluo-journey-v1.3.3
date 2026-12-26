package com.douluo.ui;

import net.minecraft.util.math.Box;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;

/** A finite, circular sweep along the eye ray. The caps are planes, so a wall clips the entire beam. */
final class DragonSweep {
    static final double LENGTH = 16.0;
    static final double RADIUS = 2.0;

    private DragonSweep() {}

    /** Returns a point on the hit box for the line-of-sight check. Direction is normalized. */
    static Vec3d contact(Vec3d start, Vec3d direction, double length, Box box) {
        return contact(start,direction,length,RADIUS,box);
    }

    static Vec3d contact(Vec3d start, Vec3d direction, double length, double radius, Box box) {
        if (length < 1.0e-5 || radius<0 || !Double.isFinite(length+radius))return null;
        double norm=direction.lengthSquared();
        if(!Double.isFinite(norm) || norm<1.e-12)return null;
        if(Math.abs(1-norm)>1.e-10)direction=direction.multiply(1/Math.sqrt(norm));
        Vec3d center = box.getCenter().subtract(start);
        double along = direction.dotProduct(center);
        double extent = 0.5 * (Math.abs(direction.x) * box.getXLength()
                + Math.abs(direction.y) * box.getYLength() + Math.abs(direction.z) * box.getZLength());
        if (along + extent < 0.0 || along - extent > length) return null;
        // Squared distance from a point on the ray to an AABB is convex. Its derivative is
        // twice dot(ray - closestPoint, direction). Bisection also handles a grazing corner.
        double low = Math.max(0, along - extent);
        double high = Math.min(length, along + extent);
        for (int i = 0; i < 22; i++) {
            double t = (low + high) * 0.5;
            double x = start.x + direction.x * t;
            double y = start.y + direction.y * t;
            double z = start.z + direction.z * t;
            double dx = x - MathHelper.clamp(x, box.minX, box.maxX);
            double dy = y - MathHelper.clamp(y, box.minY, box.maxY);
            double dz = z - MathHelper.clamp(z, box.minZ, box.maxZ);
            if (dx * direction.x + dy * direction.y + dz * direction.z < 0) low = t;
            else high = t;
        }
        Vec3d p = start.add(direction.multiply((low + high) * 0.5));
        Vec3d q = new Vec3d(MathHelper.clamp(p.x, box.minX, box.maxX),
                MathHelper.clamp(p.y, box.minY, box.maxY), MathHelper.clamp(p.z, box.minZ, box.maxZ));
        if(q.squaredDistanceTo(p)>radius*radius+1.e-7)return null;
        double axial=direction.dotProduct(q.subtract(start));
        if(axial>=-1.e-9 && axial<=length+1.e-9)return q;
        // Closest point on the box may be *beyond* a flat end cap. The admissible
        // point is then the projection onto the cap plane intersected with the box.
        // Its coordinates are clamp(cap + lambda * normal). The axial error is monotone.
        Vec3d cap=axial<0?start:start.add(direction.multiply(length));
        Vec3d normal=axial<0?direction:direction.negate();
        double hi=1;
        if(Math.abs(normal.x)>1.e-12)hi=Math.max(hi,((normal.x>0?box.maxX:box.minX)-cap.x)/normal.x);
        if(Math.abs(normal.y)>1.e-12)hi=Math.max(hi,((normal.y>0?box.maxY:box.minY)-cap.y)/normal.y);
        if(Math.abs(normal.z)>1.e-12)hi=Math.max(hi,((normal.z>0?box.maxZ:box.minZ)-cap.z)/normal.z);
        double lo=0;
        for(int n=0;n<58;n++){
            double t=(lo+hi)*.5;
            double x=MathHelper.clamp(cap.x+normal.x*t,box.minX,box.maxX)-cap.x;
            double y=MathHelper.clamp(cap.y+normal.y*t,box.minY,box.maxY)-cap.y;
            double z=MathHelper.clamp(cap.z+normal.z*t,box.minZ,box.maxZ)-cap.z;
            double plane=x*normal.x+y*normal.y+z*normal.z;
            if(Math.abs(plane)<1.e-9)return x*x+y*y+z*z<=radius*radius+1.e-7?cap.add(x,y,z):null;
            if(plane<0)lo=t;else hi=t;
        }
        return null;
    }
}
