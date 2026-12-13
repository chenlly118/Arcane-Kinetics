package dev.createspellbook.client.spell;

import com.mojang.math.Axis;
import dev.createspellbook.CreateSpellbook;
import dev.createspellbook.client.ArcaneModels;
import dev.createspellbook.client.ArcaneRenderTypes;
import dev.createspellbook.entity.MechanicalEntity;
import dev.createspellbook.network.SpellCue;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.event.tick.EntityTickEvent;

import java.util.LinkedHashMap;
import java.util.Map;

import static dev.createspellbook.network.SpellCue.Kind.*;

/** One optional presentation layer. The existing renderer and server particles are independent. */
@EventBusSubscriber(modid=CreateSpellbook.ID,value=Dist.CLIENT)
public final class SpellEffects {
    private static final boolean CLASSIC=Boolean.getBoolean("create_spellbook.classicSpellEffects");
    private static final Map<Integer,Fan> fans=new LinkedHashMap<>();
    private record Wind(SpellCue cue,long start) {}
    private static final Map<Integer,Wind> winding=new LinkedHashMap<>();
    private static ClientLevel world;

    private static final class Fan {
        SpellCue sample;
        final long start;
        long expires;
        double phase,spin;
        Fan(SpellCue cue,long now) {
            start=now;
            spin=cue.value()<0?-1:1;
            update(cue,now);
        }
        void update(SpellCue cue,long now) {
            sample=cue;
            expires=now+12;
        }
    }

    private static void scope(ClientLevel level) {
        if(level==world)return;
        fans.clear();
        winding.clear();
        SpellAudio.clear();
        world=level;
    }

    public static void accept(SpellCue cue) {
        if(CLASSIC)return;
        scope(Minecraft.getInstance().level);
        if(world==null || !world.dimension().location().equals(cue.dimension()))return;
        long now=world.getGameTime();
        var fan=fans.get(cue.source());
        boolean reversed=false;
        if(cue.kind()==FLOW || cue.kind()==HEAT) {
            if(fan==null || now>=fan.expires) {
                if(fans.size()>=32)fans.remove(fans.keySet().iterator().next());
                fans.put(cue.source(),new Fan(cue,now));
            } else {
                reversed=(fan.sample.value()<0)!=(cue.value()<0);
                fan.update(cue,now);
            }
        } else if(cue.kind()==COAST && fan!=null)fan.expires=now;
        else if(cue.kind()==WIND || cue.kind()==ROLL_WIND) {
            if(winding.size()>=32)winding.remove(winding.keySet().iterator().next());
            winding.put(cue.source(),new Wind(cue,now));
        } else if(cue.kind()==RELEASE || cue.kind()==CANCEL || cue.kind()==ROLL_STOP)winding.remove(cue.source());
        SpellParticles.cue(world,cue);
        SpellAudio.cue(cue,now,reversed);
    }

    @SubscribeEvent public static void logout(ClientPlayerNetworkEvent.LoggingOut event) { scope(null); }

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        if(CLASSIC)return;
        var mc=Minecraft.getInstance();
        scope(mc.level);
        if(world==null || mc.isPaused())return;
        long now=world.getGameTime();
        SpellAudio.tick(now);
        winding.values().removeIf(wind->now-wind.start>=Math.clamp(wind.cue.value(),1,1200));
        for(Wind wind:winding.values()) {
            var cue=wind.cue;
            var source=world.getEntity(cue.source());
            Vec3 origin=cue.origin(),direction=cue.axis();
            if(source instanceof Player player) {
                if(!player.isAlive() || player.isSpectator())continue;
                origin=player.position();
                direction=Vec3.directionFromRotation(0,player.getYRot());
            }
            if(cue.kind()==ROLL_WIND)WorkshopParticles.hoist(world,origin,direction,now-wind.start,cue.value());
            else SpellParticles.wind(world,origin,direction,now-wind.start,cue.value());
        }
        fans.values().removeIf(fan->now>fan.expires+5);
        for(Fan fan:fans.values()) {
            fan.spin+=((fan.sample.value()<0?-1:1)-fan.spin)*.48;
            if(now>=fan.expires)fan.spin*=.56;
            fan.phase+=fan.spin;
        }
    }

    // Called once per client simulation tick, independent of FPS and render passes.
    @SubscribeEvent public static void construct(EntityTickEvent.Post event) {
        if(!CLASSIC && event.getEntity() instanceof MechanicalEntity entity
                && entity.level() instanceof ClientLevel level && level==world) {
            SpellAudio.construct(entity);
            SpellParticles.construct(level,entity);
        }
    }

    @SubscribeEvent public static void render(RenderLevelStageEvent event) {
        if(event.getStage()!=RenderLevelStageEvent.Stage.AFTER_ENTITIES || fans.isEmpty() || world==null
                || world!=Minecraft.getInstance().level)return;
        var camera=event.getCamera();
        float partial=event.getPartialTick().getGameTimeDeltaPartialTick(false);
        var buffers=Minecraft.getInstance().renderBuffers().bufferSource();
        var poses=event.getPoseStack();
        for(Fan fan:fans.values()) {
            var cue=fan.sample;
            var source=world.getEntity(cue.source());
            Vec3 origin=cue.origin(),axis=cue.axis();
            if(source instanceof Player player) {
                if(!player.isAlive() || player.isSpectator())continue;
                origin=player.getEyePosition(partial);
                axis=player.getViewVector(partial);
            }
            Vec3 at=origin.subtract(camera.getPosition());
            if(at.lengthSqr()>32*32 || Math.abs(cue.value())<.72)continue;
            long now=world.getGameTime();
            float fade=Math.clamp(Math.min((now-fan.start+partial+1)/5,(fan.expires-now+5-partial)/5),0,1);
            if(fade<=0)continue;
            boolean first=source==camera.getEntity() && !camera.isDetached();
            float size=first?.35f:.82f;
            poses.pushPose();
            poses.translate(at.x,at.y,at.z);
            poses.mulPose(Axis.YP.rotation((float)Math.atan2(axis.x,axis.z)));
            poses.mulPose(Axis.XP.rotation((float)-Math.asin(Math.clamp(axis.y,-1,1))));
            // Below the reticle. The installed propeller's blade plane lies at z=4/16.
            poses.translate(first?-.29:0,first?-.29:-.08,Math.min(first?1.04:.73,Math.abs(cue.value())*.75));
            poses.mulPose(Axis.ZP.rotation((float)((fan.phase+fan.spin*partial)*.43)));
            poses.scale(size,size,size);
            poses.translate(-.5,-.5,-.25);
            ArcaneModels.render(ArcaneModels.FAN_ROTOR,poses,buffers,0xf000f0,fade*(first?.35f:.62f));
            poses.popPose();
        }
        buffers.endBatch(ArcaneRenderTypes.BLUE);
    }

    private SpellEffects() {}
}
