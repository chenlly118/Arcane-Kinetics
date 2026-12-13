package dev.createspellbook.network;

import dev.createspellbook.CreateSpellbook;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.network.PacketDistributor;

/** Ephemeral, optional S2C presentation only. No gameplay state is reconstructed from these samples. */
public record SpellCue(Kind kind, ResourceLocation dimension, int source, Vec3 origin, Vec3 axis,
                       float value) implements CustomPacketPayload {
    public enum Kind {
        LAUNCH, CONTACT, EXPIRE,
        FLOW, HEAT, SEAR, COAST,
        WIND, RELEASE, CANCEL, STRIKE,
        ROLL_WIND, ROLL_STOP, CUT, BORE, CRUSH, DRIVE, DISENGAGE,
        STOKE, SCORCH, ARMOR, LAND, ASSEMBLE, CLAW, MASTER, TOOL_HIT
    }
    public static final Type<SpellCue> TYPE = new Type<>(CreateSpellbook.id("spell_cue"));
    // Keep the original channel's eleven ordinals readable by the first experiment.
    public static final Type<SpellCue> WORKSHOP = new Type<>(CreateSpellbook.id("workshop_cue"));
    @Override public Type<SpellCue> type() { return kind.ordinal()<=Kind.STRIKE.ordinal()?TYPE:WORKSHOP; }

    public static final StreamCodec<RegistryFriendlyByteBuf, SpellCue> CODEC = new StreamCodec<>() {
        @Override public void encode(RegistryFriendlyByteBuf buf, SpellCue cue) {
            buf.writeEnum(cue.kind);
            buf.writeResourceLocation(cue.dimension);
            buf.writeVarInt(cue.source);
            buf.writeVec3(cue.origin);
            buf.writeFloat((float)cue.axis.x);
            buf.writeFloat((float)cue.axis.y);
            buf.writeFloat((float)cue.axis.z);
            buf.writeFloat(cue.value);
        }
        @Override public SpellCue decode(RegistryFriendlyByteBuf buf) {
            return new SpellCue(buf.readEnum(Kind.class), buf.readResourceLocation(), buf.readVarInt(),
                    buf.readVec3(), new Vec3(buf.readFloat(), buf.readFloat(), buf.readFloat()), buf.readFloat());
        }
    };

    public static void send(Entity source, Kind kind, Vec3 origin, Vec3 axis, double value) {
        if (!(source.level() instanceof ServerLevel level) || level.players().isEmpty()) return;
        SpellCue cue = new SpellCue(kind, level.dimension().location(), source.getId(), origin, axis, (float)value);
        for (var player : level.players()) {
            if (player.distanceToSqr(origin) <= 64 * 64 && player.connection.hasChannel(cue.type()))
                PacketDistributor.sendToPlayer(player, cue);
        }
    }
}
