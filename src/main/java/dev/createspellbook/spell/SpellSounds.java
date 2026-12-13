package dev.createspellbook.spell;

import dev.createspellbook.CreateSpellbook;
import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.SoundEvent;
import net.neoforged.neoforge.registries.DeferredRegister;
import java.util.Locale;

/** Each sound is resolved by the normal Minecraft resource pack stack. */
public enum SpellSounds {
    GEAR_RELEASE, GEAR_FLIGHT, GEAR_HIT,
    FAN_OPEN, FAN_FLOW, FAN_HEAT, FAN_REVERSE, FAN_CLOSE,
    PRESS_WIND, PRESS_RELEASE, PRESS_HIT,
    SAW_SPIN, SAW_BITE, DRILL_TURN, MILL_ROLL, RATCHET, STOKE, SPRING,
    PISTON_AIR, PLATE_LOCK, ARM_SERVO, CLAW_SNAP, MASTER_START;

    public final SoundEvent sound = SoundEvent.createVariableRangeEvent(
            CreateSpellbook.id(name().toLowerCase(Locale.ROOT)));

    public static void register(net.neoforged.bus.api.IEventBus bus) {
        var registry=DeferredRegister.create(Registries.SOUND_EVENT,CreateSpellbook.ID);
        for(var cue:values())registry.register(cue.sound.getLocation().getPath(),()->cue.sound);
        registry.register(bus);
    }
}
