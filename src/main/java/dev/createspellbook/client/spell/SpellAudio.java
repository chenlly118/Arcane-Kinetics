package dev.createspellbook.client.spell;

import dev.createspellbook.network.SpellCue;
import dev.createspellbook.entity.MechanicalEntity;
import dev.createspellbook.spell.SpellSounds;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.phys.Vec3;

import java.util.HashMap;
import java.util.Map;

import static dev.createspellbook.spell.SpellSounds.*;
import static dev.createspellbook.entity.MechanicalEntity.*;

/** Voices are keyed by the casting entity or travelling cog, never by render calls. */
final class SpellAudio {
    private static final Map<Integer,Voice> voices=new HashMap<>();
    private static long lastTick;
    private static int attacks;
    private SpellAudio() {}

    static void cue(SpellCue cue,long now,boolean reversed) {
        if(now!=lastTick) { lastTick=now; attacks=0; }
        int id=cue.source();
        Vec3 at=cue.origin();
        float shift=1+(.016f*(Math.floorMod(id,5)-2));
        switch(cue.kind()) {
            case LAUNCH -> {
                play(GEAR_RELEASE,at,.63f,shift);
                sustain(cue,GEAR_FLIGHT,now);
            }
            case EXPIRE -> fade(id);
            case CONTACT -> {
                fade(id);
                play(GEAR_HIT,at,.67f,(cue.value()>0?.91f:1.04f)*shift);
            }
            case FLOW, HEAT -> {
                if(sustain(cue,FAN_FLOW,now))play(FAN_OPEN,at,.46f,1);
                else if(reversed)play(FAN_REVERSE,at,.39f,cue.value()<0?.9f:1.1f);
                if(cue.kind()==SpellCue.Kind.HEAT)
                    play(FAN_HEAT,at.add(cue.axis().scale(Math.min(4,Math.abs(cue.value())*.7))),.29f,
                            .97f+.013f*Math.floorMod(now,7));
            }
            case COAST -> { if(fade(id))play(FAN_CLOSE,at,.46f,1); }
            case WIND -> sustain(cue,PRESS_WIND,now);
            case RELEASE -> { fade(id); play(PRESS_RELEASE,at,.63f,shift); }
            case CANCEL -> fade(id);
            case STRIKE -> play(PRESS_HIT,at,.72f,shift);
            case ROLL_WIND -> sustain(cue,MILL_ROLL,now);
            case ROLL_STOP, DISENGAGE -> fade(id);
            case DRIVE -> sustain(cue,RATCHET,now);
            case CUT -> play(SAW_BITE,at,.39f,shift);
            case BORE -> play(CLAW_SNAP,at,.23f,.82f*shift);
            case CRUSH -> play(PRESS_HIT,at,.37f,.75f*shift);
            case STOKE -> play(SpellSounds.STOKE,at,.52f,shift);
            case SCORCH -> play(SpellSounds.STOKE,at,.22f,1.06f+.067f*cue.value());
            case ARMOR -> play(PLATE_LOCK,at,.56f,shift);
            case LAND -> play(PRESS_HIT,at,.48f,1.18f*shift);
            case ASSEMBLE -> play(ARM_SERVO,at,.54f,shift);
            case CLAW -> play(CLAW_SNAP,at,.6f,shift);
            case MASTER -> play(MASTER_START,at,.62f,1);
            case TOOL_HIT -> {
                var sound=switch((int)cue.value()) {
                    case MASTER_PRESS -> PRESS_HIT;
                    case MASTER_LAVA -> SpellSounds.STOKE;
                    case MASTER_PISTON -> PISTON_AIR;
                    case MASTER_SAW -> SAW_BITE;
                    default -> CLAW_SNAP;
                };
                play(sound,at,.36f,(cue.value()==MASTER_DRILL?.74f:1)*shift);
            }
        }
    }

    // These timings already travel in the construct's spawn data. No extra launch packet.
    static void construct(MechanicalEntity e) {
        Vec3 at=e.position();
        if(e.kind()==3 && e.tickCount==9) play(PRESS_HIT,at,.49f,1.18f);
        if(e.tickCount!=1 || at.distanceToSqr(Minecraft.getInstance().gameRenderer.getMainCamera().getPosition())>24*24)return;
        switch(e.kind()) {
            case 1,2,DRILL -> sustain(e.getId(),e.kind()==1?SAW_SPIN:e.kind()==2?MILL_ROLL:DRILL_TURN,
                    at,0,e.level().getGameTime());
            case 5 -> play(PISTON_AIR,at,.51f,1);
            case EJECTOR -> play(SPRING,at,.56f,1);
        }
    }

    private static void play(SpellSounds sample,Vec3 pos,float volume,float pitch) {
        if(attacks>=8 || pos.distanceToSqr(Minecraft.getInstance().gameRenderer.getMainCamera().getPosition())>24*24)return;
        // The installed Create and Iron's sound events still carry the main attack.
        volume*=.55f/(float)Math.sqrt(1+.45*attacks++);
        Minecraft.getInstance().getSoundManager().play(new SimpleSoundInstance(sample.sound,SoundSource.PLAYERS,
                volume,pitch,RandomSource.create(),pos.x,pos.y,pos.z));
    }

    private static boolean sustain(SpellCue cue,SpellSounds sound,long now) {
        return sustain(cue.source(),sound,cue.origin(),cue.value(),now);
    }
    private static boolean sustain(int id,SpellSounds sound,Vec3 origin,float value,long now) {
        Voice voice=voices.get(id);
        var manager=Minecraft.getInstance().getSoundManager();
        if(voice!=null && voice.sample==sound && !voice.fading && !voice.isStopped()
                && (now-voice.start<20 || manager.isActive(voice))) {
            voice.update(origin,value,now);
            return false;
        }
        if(voice!=null) {
            manager.stop(voice);
            voices.remove(id);
        }
        if(voices.size()>=16)return false;
        var next=new Voice(id,sound,origin,value,now);
        voices.put(id,next);
        manager.play(next);
        return true;
    }

    private static boolean fade(int id) {
        Voice voice=voices.get(id);
        if(voice==null || voice.fading)return false;
        voice.fading=true;
        return true;
    }

    static void tick(long now) {
        var manager=Minecraft.getInstance().getSoundManager();
        voices.values().removeIf(voice->{
            if(voice.isStopped())return true;
            if(now<=voice.until+8 && (now-voice.start<20 || manager.isActive(voice)))return false;
            manager.stop(voice);
            return true;
        });
    }
    static void clear() {
        var manager=Minecraft.getInstance().getSoundManager();
        voices.values().forEach(manager::stop);
        voices.clear();
    }

    private static final class Voice extends AbstractTickableSoundInstance {
        final int id;
        final SpellSounds sample;
        final long start;
        long until;
        boolean fading,pull;
        float speed;
        Voice(int id,SpellSounds sample,Vec3 origin,float value,long now) {
            super(sample.sound,SoundSource.PLAYERS,RandomSource.create());
            this.id=id;
            this.sample=sample;
            this.start=now;
            looping=true;
            delay=0;
            volume=.036f;
            update(origin,value,now);
        }
        void update(Vec3 origin,float value,long now) {
            x=origin.x; y=origin.y; z=origin.z;
            pull=value<0;
            speed=Math.abs(value);
            until=now+switch(sample) {
                case FAN_FLOW, RATCHET -> 13;
                case PRESS_WIND -> Math.clamp((long)value,1,1200)+2;
                case MILL_ROLL -> value>0?Math.clamp((long)value,1,1200)+2:660;
                default -> 660;
            };
        }
        @Override public void tick() {
            var level=Minecraft.getInstance().level;
            if(level==null){stop();return;}
            long now=level.getGameTime();
            var source=level.getEntity(id);
            // RATCHET stays on the driven shaft or spinning target rather than following the caster.
            if(source!=null && sample!=RATCHET) {
                x=source.getX(); y=source.getEyeY(); z=source.getZ();
            } else if(now-start>4 && sample!=FAN_FLOW && sample!=RATCHET)fading=true;
            if(fading || now>until) {
                volume*=.48f;
                if(volume<.012f)stop();
                return;
            }
            double progress=Math.clamp((double)(now-start)/(until-start),0,1);
            float target=switch(sample) {
                case FAN_FLOW -> pull?.81f:1.03f;
                case PRESS_WIND -> (float)(.74+.58*progress);
                case MILL_ROLL -> speed>0?(float)(.57+.55*progress):1.12f;
                case RATCHET -> .72f+Math.min(.67f,speed/240);
                default -> 1.09f;
            };
            pitch+=(target-pitch)*.28f;
            float gain=sample==FAN_FLOW?.32f:sample==PRESS_WIND?.26f:.19f;
            volume+=(gain-volume)*.38f;
        }
    }
}
