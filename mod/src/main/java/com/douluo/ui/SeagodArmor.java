package com.douluo.ui;

import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.minecraft.item.ArmorItem;
import net.minecraft.item.ArmorMaterial;
import net.minecraft.item.Item;
import net.minecraft.item.ItemGroups;
import net.minecraft.item.Items;
import net.minecraft.recipe.Ingredient;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.Identifier;

/**
 * V1.3.3 第三批：海神神装四件套（自定义盔甲材质 seagod）。
 * 物品 ID：douluo:seagod_helmet / chestplate / leggings / boots
 * 穿戴贴图由 Douluo_Gameplay 资源包提供：
 *   assets/minecraft/textures/models/armor/seagod_layer_1.png / seagod_layer_2.png
 * 物品图标由 Douluo_Gameplay 资源包提供：
 *   assets/douluo/textures/item/seagod_*.png
 * 属性与下界合金甲同档（头 3 / 胸 8 / 腿 6 / 靴 3，韧性 3.0，击退抗性 0.1），耐久略高。
 */
public final class SeagodArmor {
    private SeagodArmor() {}

    public static final Item HELMET = register("seagod_helmet",
            new ArmorItem(SeagodArmorMaterial.INSTANCE, ArmorItem.Type.HELMET, new Item.Settings()));
    public static final Item CHESTPLATE = register("seagod_chestplate",
            new ArmorItem(SeagodArmorMaterial.INSTANCE, ArmorItem.Type.CHESTPLATE, new Item.Settings()));
    public static final Item LEGGINGS = register("seagod_leggings",
            new ArmorItem(SeagodArmorMaterial.INSTANCE, ArmorItem.Type.LEGGINGS, new Item.Settings()));
    public static final Item BOOTS = register("seagod_boots",
            new ArmorItem(SeagodArmorMaterial.INSTANCE, ArmorItem.Type.BOOTS, new Item.Settings()));

    private static Item register(String name, Item item) {
        return Registry.register(Registries.ITEM, new Identifier("douluo", name), item);
    }

    public static void init() {
        ItemGroupEvents.modifyEntriesEvent(ItemGroups.COMBAT).register(entries -> {
            entries.add(HELMET);
            entries.add(CHESTPLATE);
            entries.add(LEGGINGS);
            entries.add(BOOTS);
        });
    }

    public enum SeagodArmorMaterial implements ArmorMaterial {
        INSTANCE;

        @Override
        public int getDurability(ArmorItem.Type type) {
            return switch (type) {
                case HELMET -> 450;
                case CHESTPLATE -> 660;
                case LEGGINGS -> 620;
                case BOOTS -> 540;
            };
        }

        @Override
        public int getProtection(ArmorItem.Type type) {
            return switch (type) {
                case HELMET -> 3;
                case CHESTPLATE -> 8;
                case LEGGINGS -> 6;
                case BOOTS -> 3;
            };
        }

        @Override
        public int getEnchantability() {
            return 15;
        }

        @Override
        public SoundEvent getEquipSound() {
            return SoundEvents.ITEM_ARMOR_EQUIP_NETHERITE;
        }

        @Override
        public Ingredient getRepairIngredient() {
            return Ingredient.ofItems(Items.HEART_OF_THE_SEA);
        }

        @Override
        public String getName() {
            return "seagod";
        }

        @Override
        public float getToughness() {
            return 3.0f;
        }

        @Override
        public float getKnockbackResistance() {
            return 0.1f;
        }
    }
}