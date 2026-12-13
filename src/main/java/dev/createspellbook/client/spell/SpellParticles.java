package dev.createspellbook.client.spell;

import com.simibubi.create.AllBlocks;
import com.simibubi.create.content.kinetics.base.RotationIndicatorParticleData;
import com.simibubi.create.content.kinetics.steamEngine.SteamJetParticleData;
import com.simibubi.create.content.trains.CubeParticleData;
import com.simibubi.create.foundation.particle.AirParticleData;
import dev.createspellbook.client.MechanicalRenderer;
import dev.createspellbook.entity.MechanicalEntity;
import dev.createspellbook.network.SpellCue;
import net.minecraft.client.Minecraft;
import net.minecraft.client.ParticleStatus;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.phys.Vec3;

import static java.lang.Math.*;

/** Only Create particles and vanilla chips sampled from the actual blocks. No replacement geometry. */
final class SpellParticles {
    static final CubeParticleData BLUE=new CubeParticleData(.37f,.61f,.87f,.029f,5,false);
    static final CubeParticleData PALE=new CubeParticleData(.67f,.86f,.97f,.017f,4,false);
    static final CubeParticleData CINDER=new CubeParticleData(.85f,.47f,.22f,.043f,9,true);
    static final SteamJetParticleData EXHAUST=new SteamJetParticleData(.6f);
    static final Vec3 UP=new Vec3(0,1,0);
    private static long lastTick;
    private static int count;

    static boolean near(ClientLevel level,Vec3 at) {
        if(lastTick!=level.getGameTime()) { lastTick=level.getGameTime();count=0; }
        var mc=Minecraft.getInstance();
        return count<96 && mc.options.particles().get()!=ParticleStatus.MINIMAL
                && at.distanceToSqr(mc.gameRenderer.getMainCamera().getPosition())<32*32;
    }

    static void emit(ClientLevel level,ParticleOptions particle,Vec3 pos,Vec3 motion) {
        if(count>=96)return;
        count++;
        level.addParticle(particle,pos.x,pos.y,pos.z,motion.x,motion.y,motion.z);
    }

    /** A stable plane perpendicular to the path, including casts aimed straight up. */
    static Vec3 radial(Vec3 axis,double angle) {
        Vec3 right=axis.cross(abs(axis.y)>.97?new Vec3(1,0,0):UP).normalize();
        return right.scale(cos(angle)).add(axis.cross(right).scale(sin(angle)));
    }

    static void construct(ClientLevel level,MechanicalEntity e) {
        if(!near(level,e.position()))return;
        if(e.kind()!=0 && e.kind()!=MechanicalEntity.BARRAGE) {
            WorkshopParticles.construct(level,e);
            return;
        }
        if(e.kind()==0) {
            Vec3 motion=e.getDeltaMovement();
            if(motion.lengthSqr()<.001)return;
            Vec3 axis=motion.normalize();
            // Two opposing streams shed a few pixels per travelled segment, even at high speed.
            int steps=clamp((int)ceil(motion.length()*1.5),1,4);
            for(int i=0;i<steps;i++) {
                double t=(double)i/steps;
                Vec3 rim=radial(axis,toRadians(25*(e.tickCount-t)));
                Vec3 at=e.position().subtract(motion.scale(t)).add(0,.15,0);
                for(int sign=-1;sign<=1;sign+=2) {
                    double drift=level.random.nextDouble()*.04;
                    emit(level,i==0?BLUE:PALE,at.add(rim.scale(.18*sign)),rim.scale(drift*sign).add(axis.scale(.025)));
                }
                if(i==0)emit(level,new AirParticleData(.77f,.19f),at,axis.scale(-.84));
            }
        } else {
            float t=e.visualAge(0)-e.pressDelay();
            if(t<0 || t>7)return;
            // Same native stroke as the existing renderer. Air escapes just ahead of the falling plate.
            double y=MechanicalRenderer.BARRAGE_SIZE*(1.4f-MechanicalRenderer.pressExtension(t));
            Vec3 side=e.castDirection().cross(UP).normalize();
            for(int sign=-1;sign<=1;sign+=2) {
                Vec3 corner=side.scale(sign*.74).add(e.castDirection().scale(.56*(t%2==0?1:-1)));
                emit(level,new AirParticleData(1.25f,.32f),e.position().add(corner).add(0,y,0),
                        corner.scale(.2).add(0,-min(y,1.45),0));
            }
        }
    }

    /** Air draws up from either side of the caster as the die is hoisted.
     * The native rotation indicator alone is visible only with engineer's goggles. */
    static void wind(ClientLevel level,Vec3 at,Vec3 axis,long age,float duration) {
        if(!near(level,at))return;
        double p=age/Math.max(1f,duration);
        Vec3 side=axis.cross(UP).normalize();
        Vec3 center=at.add(axis.scale(1.32));
        for(int sign=-1;sign<=1;sign+=2) {
            Vec3 start=center.add(side.scale(sign*(.86-.27*p))).add(0,.15,0);
            Vec3 finish=center.add(side.scale(sign*.36)).add(0,.68+p*.96,0);
            var delta=finish.subtract(start);
            emit(level,new AirParticleData(1.4f,(float)(delta.length()/6)),start,delta);
            if(age%2==0)emit(level,BLUE,finish,side.scale(-.042*sign).add(0,.048,0));
        }
    }

    static void cue(ClientLevel level,SpellCue cue) {
        Vec3 at=cue.origin(),axis=cue.axis().normalize();
        if(!near(level,at))return;
        switch(cue.kind()) {
            case LAUNCH,EXPIRE,CONTACT -> {
                boolean impact=cue.kind()==SpellCue.Kind.CONTACT;
                var wood=new BlockParticleOption(ParticleTypes.BLOCK,AllBlocks.COGWHEEL.getDefaultState());
                int n=impact?16:8;
                for(int i=0;i<n;i++) {
                    Vec3 rim=radial(axis,2*PI*i/n);
                    Vec3 start=at.add(rim.scale(impact?.09:.2)).add(axis.scale(.055));
                    Vec3 motion=rim.scale(impact?.12+.07*(i%3):.047).add(axis.scale(impact?.12:.06));
                    emit(level,impact && i%3==0?wood:i%2==0?BLUE:PALE,start,motion);
                }
            }
            case WIND -> {
                // The same moving flecks Create uses to indicate the rotation of kinetic blocks.
                var indicator=new RotationIndicatorParticleData(0x89bceb,13,.72f,.26f,
                        clamp((int)cue.value()-16,2,30),Direction.Axis.Y);
                Vec3 shaft=at.add(axis.scale(1.25)).add(0,.42,0);
                for(int i=0;i<8;i++)emit(level,indicator,shaft,Vec3.ZERO);
            }
            case RELEASE -> {
                for(int i=0;i<6;i++) {
                    Vec3 start=at.add(axis.scale(1.25)).add(0,.22+i*.078,0);
                    emit(level,new AirParticleData(1.2f,.37f),start,axis.scale(1.8+i*.14));
                }
            }
            case STRIKE -> strike(level,at,axis);
            case FLOW,HEAT -> airflow(level,at,axis,cue.value(),cue.kind()==SpellCue.Kind.HEAT);
            case SEAR -> {
                for(int i=0;i<5;i++) {
                    Vec3 edge=radial(axis,i*2*PI/5);
                    emit(level,CINDER,at.add(edge.scale(min(.8,cue.value()*.53))),edge.scale(.052).add(0,.08,0));
                }
            }
            case CANCEL,COAST -> { /* Existing particles expire naturally. */ }
            default -> WorkshopParticles.cue(level,cue);
        }
    }

    private static void strike(ClientLevel level,Vec3 at,Vec3 forward) {
        Vec3 side=forward.cross(UP).normalize();
        for(int sign=-1;sign<=1;sign+=2) {
            emit(level,EXHAUST,at.add(side.scale(sign*1.21)).add(0,3.96,0),side.scale(sign));
        }
        // Sample each edge separately on stairs and mixed floors. Air has no debris.
        for(int i=0;i<4;i++) {
            Vec3 normal=i<2?side:forward;
            if(i%2==0)normal=normal.reverse();
            Vec3 edge=at.add(normal.scale(.73));
            var state=level.getBlockState(BlockPos.containing(edge.add(0,-.06,0)));
            if(state.isAir() || !state.getFluidState().isEmpty())continue;
            var chip=new BlockParticleOption(ParticleTypes.BLOCK,state);
            for(int j=-2;j<=2;j++) {
                Vec3 offset=normal.cross(UP).scale(j*.28);
                emit(level,chip,edge.add(offset).add(0,.09,0),normal.scale(.26).add(offset.scale(.11)).add(0,.13,0));
            }
        }
    }

    private static void airflow(ClientLevel level,Vec3 at,Vec3 axis,float signed,boolean pulse) {
        double length=abs(signed);
        if(length<1.55)return;
        // Create AIR interprets motion as destination minus origin, not velocity.
        int paths=pulse?9:5;
        for(int i=0;i<paths;i++) {
            double angle=level.getGameTime()*.31+i*2*PI/paths;
            Vec3 start=at.add(axis.scale(1.04)).add(radial(axis,angle).scale(.31));
            Vec3 end=at.add(axis.scale(length-.18)).add(radial(axis,angle+.86).scale(min(1.5,length*.18)));
            Vec3 path=end.subtract(start);
            var air=new AirParticleData(signed<0?1.37f:.81f,(float)max(.12,path.length()/13));
            emit(level,air,signed<0?end:start,signed<0?path.reverse():path);
        }
    }
    private SpellParticles() {}
}
