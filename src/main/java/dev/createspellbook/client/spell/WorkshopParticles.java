package dev.createspellbook.client.spell;

import com.simibubi.create.content.kinetics.base.RotationIndicatorParticleData;
import com.simibubi.create.content.trains.CubeParticleData;
import com.simibubi.create.foundation.particle.AirParticleData;
import dev.createspellbook.client.MechanicalRenderer;
import dev.createspellbook.entity.MechanicalEntity;
import dev.createspellbook.network.SpellCue;
import dev.createspellbook.spell.MasterFlight;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.phys.Vec3;

import static dev.createspellbook.client.spell.SpellParticles.*;
import static dev.createspellbook.entity.MechanicalEntity.*;
import static java.lang.Math.*;

/** Small accents attached to Create's existing moving parts. Shares the global tick budget. */
final class WorkshopParticles {
    private static final CubeParticleData BRASS=new CubeParticleData(.90f,.67f,.32f,.036f,6,false);
    private static final AirParticleData PUFF=new AirParticleData(.92f,.23f);

    static void construct(ClientLevel level,MechanicalEntity e) {
        Vec3 at=e.position(),route=e.castDirection(),motion=e.getDeltaMovement();
        int t=e.tickCount;
        float age=e.visualAge(0);
        switch(e.kind()) {
            case 1,DRILL -> cutting(level,at,motion,t,e.kind()==1);
            case MASTER_SAW,MASTER_DRILL -> {
                boolean saw=e.kind()==MASTER_SAW;
                Vec3 offset=MasterFlight.offset(route,age,saw);
                Vec3 delta=offset.subtract(MasterFlight.offset(route,age-1,saw));
                cutting(level,at.add(offset),delta,(int)age,saw);
            }
            case 2 -> {
                // Only shed actual floor material at the bottom contact patch, never in mid-air.
                Vec3 travel=new Vec3(motion.x,0,motion.z).normalize();
                Vec3 flank=travel.cross(UP).scale(t%2==0?.54:-.54);
                Vec3 foot=at.add(flank);
                chip(level,foot,UP,travel.scale(-.17).add(flank.scale(.16)).add(0,.13,0));
                if(t%3==0)emit(level,PUFF,foot.add(0,.16,0),travel.scale(-.85));
            }
            case 3 -> {
                if(t<=8) {
                    Vec3 rim=radial(UP,t*PI/2).scale(.58);
                    emit(level,PUFF,at.add(rim).add(0,1.07-.09*t,0),new Vec3(0,-.34,0));
                }
                if(t==9)floor(level,at,.61);
            }
            case 5,MASTER_PISTON -> {
                if(age>6 && (age<10 || age>14))return;
                Vec3 axis=route.normalize();
                Vec3 head=at.add(0,.15,0).add(axis.scale(MechanicalRenderer.pistonExtension(age)*MechanicalRenderer.PISTON_SIZE));
                for(int sign=-1;sign<=1;sign+=2) {
                    Vec3 side=radial(axis,age%2*PI/2).scale(.51*sign);
                    emit(level,PUFF,head.add(side),axis.scale(age<7?-.89:.42));
                    if(t==1)emit(level,EXHAUST,at.add(side),axis.reverse());
                }
            }
            case EJECTOR -> {
                if(age>4)return;
                Vec3 plate=at.add(0,.24+MechanicalRenderer.ejectorLift(age),0);
                for(int j=0;j<4;j++) {
                    Vec3 corner=radial(UP,PI*(.25+.5*j)).scale(.55);
                    emit(level,PUFF,plate.add(corner),UP.scale(1.14+age*.22));
                    if(t==1)emit(level,BRASS,plate.add(corner),corner.scale(.1).add(0,.2,0));
                }
            }
            case MASTER_LAVA -> {
                if(age>7)return;
                // Short falling column beneath the native spout. No fluid or blocks are placed.
                double drop=min(2.1,age*age*.061);
                for(int j=0;j<4;j++) {
                    Vec3 start=at.add(radial(UP,j*PI/2).scale(.074)).add(0,-drop*j/4,0);
                    emit(level,CINDER,start,new Vec3(0,-.16,0));
                }
            }
            case MASTER_SWORD,MECHANIC_ARM -> {
                if(age>6)return;
                Vec3 delta=route.scale(.85*MechanicalRenderer.armExtension(age));
                emit(level,PUFF,at.add(0,.55,0),delta);
            }
            case MASTER_PRESS -> {
                if(age>=6)return;
                double h=2.3+2.3*(1.4-MechanicalRenderer.pressExtension(age));
                for(int side=-1;side<=1;side+=2)
                    emit(level,PUFF,at.add(route.cross(UP).scale(side*.89)).add(0,h,0),UP.scale(-1.32));
            }
        }
    }

    private static void cutting(ClientLevel level,Vec3 at,Vec3 motion,int t,boolean saw) {
        if(motion.lengthSqr()<1e-5)return;
        Vec3 axis=motion.normalize();
        if(saw) {
            // Saw spins in XZ even when cast vertically. Each tooth sheds a tangential chip.
            for(int i=0;i<3;i++) {
                double angle=toRadians(-25*t)+i*2*PI/3;
                Vec3 rim=new Vec3(cos(angle),0,sin(angle));
                Vec3 tangent=rim.cross(UP).scale(-.087);
                emit(level,i==0?PALE:BLUE,at.add(rim.scale(.69)).add(0,.15,0),tangent);
            }
            if(t%2==0)emit(level,PUFF,at.add(0,.15,0),axis.scale(-.8));
        } else {
            // Follow the tapered flutes around the *actual* direction, including vertical mining.
            for(int j=0;j<3;j++) {
                Vec3 flute=radial(axis,toRadians(t*30)-j*1.19);
                Vec3 point=at.add(axis.scale(.54-j*.45)).add(flute.scale(.21+j*.17));
                emit(level,j==0?PALE:BLUE,point,axis.scale(-.08).add(flute.scale(.033)));
            }
        }
    }

    static void hoist(ClientLevel level,Vec3 at,Vec3 axis,long age,float duration) {
        if(!near(level,at))return;
        double p=age/max(duration,1f);
        Vec3 side=axis.cross(UP);
        Vec3 bearing=at.add(axis.scale(1.65)).add(0,.35+.53*p,0);
        // Two short arcs accelerate in the wheel's actual vertical plane.
        double theta=(.09+.23*p)*age;
        Vec3 spoke=UP.scale(cos(theta)).add(axis.scale(sin(theta)));
        Vec3 tangent=axis.scale(cos(theta)).subtract(UP.scale(sin(theta)));
        for(int s=-1;s<=1;s+=2) {
            Vec3 rim=bearing.add(side.scale(.43*s)).add(spoke.scale(.26+.51*p));
            emit(level,BLUE,rim,tangent.scale(.095));
            if(age%3==0)emit(level,PUFF,rim,tangent.scale(.53));
        }
    }

    static void cue(ClientLevel level,SpellCue cue) {
        Vec3 at=cue.origin(),axis=cue.axis().normalize();
        switch(cue.kind()) {
            case DRIVE -> rotation(level,at,axis,cue.value());
            case STOKE,SCORCH -> {
                boolean pulse=cue.kind()==SpellCue.Kind.SCORCH;
                for(int i=0;i<(pulse?6:14);i++) {
                    Vec3 rim=radial(UP,i*2.4+cue.value());
                    Vec3 from=at.add(rim.scale(pulse?.32:.52)).add(0,-.21,0);
                    emit(level,i%3==1?BRASS:CINDER,from,rim.scale(-.028).add(0,.07+.027*(i%5),0));
                    if(!pulse && i%3==0)emit(level,PUFF,from.add(0,.31,0),UP.scale(.96));
                }
            }
            case ARMOR,MASTER -> {
                Vec3 side=axis.cross(UP);
                boolean master=cue.kind()==SpellCue.Kind.MASTER;
                for(int i=0;i<(master?6:4);i++)for(int s=-1;s<=1;s+=2) {
                    double y=cue.value()*(master?.42+.11*i:.18+.18*i);
                    Vec3 seam=at.add(side.scale(s*(master?.59:.32))).add(0,y,0);
                    Vec3 offset=master?side.scale(s*.13*i).subtract(axis.scale(.75)):side.scale(.51*s);
                    emit(level,PUFF,seam.add(offset),offset.reverse());
                    emit(level,BRASS,seam.add(offset.scale(.54)),offset.scale(-.13));
                    emit(level,PALE,seam,UP.scale(.038));
                }
            }
            case ASSEMBLE -> {
                for(int j=0;j<8;j++) {
                    Vec3 joint=at.add(axis.scale(.14*j)).add(0,.13+.065*j,0);
                    Vec3 rim=radial(axis,PI*.5*j);
                    emit(level,BRASS,joint.add(rim.scale(.29)),rim.scale(-.057));
                    emit(level,PUFF,joint,axis.scale(.42));
                }
            }
            case LAND -> floor(level,at,clamp(cue.value(),.4,.93));
            case CRUSH,CUT,BORE,CLAW,TOOL_HIT -> {
                boolean tool=cue.kind()==SpellCue.Kind.TOOL_HIT;
                int kind=tool?(int)cue.value():-1;
                if(kind==MASTER_PRESS) {floor(level,at,.83);return;}
                for(int i=0;i<(tool?6:10);i++) {
                    Vec3 rim=radial(axis,i*2.4);
                    Vec3 v=rim.scale(.07+.035*(i%4)).add(axis.scale(.08));
                    if(cue.kind()==SpellCue.Kind.CUT && cue.value()>0 && i%2==0)
                        chip(level,at,axis,v);
                    else emit(level,kind==MASTER_LAVA?CINDER:i%2==0?BRASS:PALE,at.add(rim.scale(.09)),v);
                }
            }
        }
    }

    private static void rotation(ClientLevel level,Vec3 at,Vec3 shaft,float speed) {
        var axis=Direction.getNearest(shaft.x,shaft.y,shaft.z).getAxis();
        var indicator=new RotationIndicatorParticleData(0x94c4ee,speed*.25f,.61f,.42f,10,axis);
        double phase=(level.getGameTime()%1200)*speed*PI/600;
        for(int i=0;i<6;i++) {
            Vec3 r=radial(shaft,phase+i*PI/3);
            Vec3 tangent=shaft.cross(r).scale(signum(speed)*.088);
            emit(level,indicator,at,Vec3.ZERO);
            emit(level,i%2==0?BRASS:BLUE,at.add(r.scale(.61)),tangent);
        }
    }

    private static void floor(ClientLevel level,Vec3 at,double radius) {
        for(int i=0;i<12;i++) {
            Vec3 r=radial(UP,PI*i/6);
            Vec3 pos=at.add(r.scale(radius));
            chip(level,pos,UP,r.scale(.22).add(0,.13,0));
            if(i%2==0)emit(level,PUFF,pos.add(0,.11,0),r.scale(.73));
        }
    }

    private static void chip(ClientLevel level,Vec3 at,Vec3 normal,Vec3 velocity) {
        var state=level.getBlockState(BlockPos.containing(at.subtract(normal.scale(.12))));
        if(!state.isAir() && state.getFluidState().isEmpty())
            emit(level,new BlockParticleOption(ParticleTypes.BLOCK,state),at.add(normal.scale(.035)),velocity);
    }

    private WorkshopParticles() {}
}
