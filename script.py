"""1.21.4 のリソースパック(zip)または本体(jar)を 1.8.9 向けに変換する。
使い方: python convert_pack.py pack.zip (または 1.21.4.jar)
"""

import json
import sys
import zipfile
from pathlib import Path, PurePosixPath

BLOCKS, ITEMS = {}, {}


def pairs(table, text):
    for p in text.split():
        new, old = p.split(":")
        table[new] = old


# 色つきブロックと染料
COLORS = "white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue brown green red black".split()
for c in COLORS:
    o = "silver" if c == "light_gray" else c
    BLOCKS[f"{c}_wool"] = f"wool_colored_{o}"
    BLOCKS[f"{c}_stained_glass"] = f"glass_{o}"
    BLOCKS[f"{c}_stained_glass_pane_top"] = f"glass_pane_top_{o}"
    BLOCKS[f"{c}_terracotta"] = f"hardened_clay_stained_{o}"
    if c not in ("white", "blue", "brown", "black"):
        ITEMS[f"{c}_dye"] = f"dye_powder_{o}"
pairs(
    ITEMS,
    "bone_meal:dye_powder_white lapis_lazuli:dye_powder_blue cocoa_beans:dye_powder_brown ink_sac:dye_powder_black",
)

# 木材
for w in "oak spruce birch jungle acacia dark_oak".split():
    o = "big_oak" if w == "dark_oak" else w
    BLOCKS[f"{w}_planks"] = f"planks_{o}"
    BLOCKS[f"{w}_log"] = f"log_{o}"
    BLOCKS[f"{w}_log_top"] = f"log_{o}_top"
    BLOCKS[f"{w}_leaves"] = f"leaves_{o}"
    BLOCKS[f"{w}_sapling"] = "sapling_roofed_oak" if w == "dark_oak" else f"sapling_{w}"
    door = "wood" if w == "oak" else w
    BLOCKS[f"{w}_door_top"] = f"door_{door}_upper"
    BLOCKS[f"{w}_door_bottom"] = f"door_{door}_lower"

pairs(
    BLOCKS,
    """oak_trapdoor:trapdoor iron_door_top:door_iron_upper iron_door_bottom:door_iron_lower
grass_block_top:grass_top grass_block_side:grass_side grass_block_side_overlay:grass_side_overlay
grass_block_snow:grass_side_snowed stone_bricks:stonebrick mossy_stone_bricks:stonebrick_mossy
cracked_stone_bricks:stonebrick_cracked chiseled_stone_bricks:stonebrick_carved
mossy_cobblestone:cobblestone_mossy bricks:brick nether_bricks:nether_brick end_stone:end_stone
terracotta:hardened_clay snow:snow spawner:mob_spawner note_block:noteblock
cobweb:web short_grass:tallgrass fern:fern dead_bush:deadbush dandelion:flower_dandelion
poppy:flower_rose torch:torch_on redstone_torch:redstone_torch_on lever:lever
crafting_table_top:crafting_table_top furnace_front:furnace_front_off furnace_front_on:furnace_front_on
nether_quartz_ore:quartz_ore nether_portal:portal slime_block:slime wet_sponge:sponge_wet
sugar_cane:reeds lily_pad:waterlily rail:rail_normal rail_corner:rail_normal_turned
powered_rail:rail_golden powered_rail_on:rail_golden_powered detector_rail:rail_detector
activator_rail:rail_activator tnt_top:tnt_top tnt_side:tnt_side""",
)

pairs(
    BLOCKS,
    """granite:stone_granite diorite:stone_diorite andesite:stone_andesite
polished_granite:stone_granite_smooth polished_diorite:stone_diorite_smooth polished_andesite:stone_andesite_smooth
sandstone:sandstone_normal red_sandstone:red_sandstone_normal redstone_lamp:redstone_lamp_off
farmland:farmland_dry farmland_moist:farmland_wet piston_top:piston_top_normal""",
)
for i in range(8):
    BLOCKS[f"wheat_stage{i}"] = f"wheat_stage_{i}"

# 道具・防具
for new, old in (("wooden", "wood"), ("golden", "gold")):
    for t in "sword pickaxe axe shovel hoe".split():
        ITEMS[f"{new}_{t}"] = f"{old}_{t}"
for t in "helmet chestplate leggings boots".split():
    ITEMS[f"golden_{t}"] = f"gold_{t}"

pairs(
    ITEMS,
    """golden_apple:apple_golden golden_carrot:carrot_golden beef:beef_raw cooked_beef:beef_cooked
porkchop:porkchop_raw cooked_porkchop:porkchop_cooked chicken:chicken_raw cooked_chicken:chicken_cooked
cod:fish_cod_raw cooked_cod:fish_cod_cooked salmon:fish_salmon_raw cooked_salmon:fish_salmon_cooked
bow:bow_standby fishing_rod:fishing_rod_uncast fishing_rod_cast:fishing_rod_cast
redstone:redstone_dust glowstone_dust:glowstone_dust snowball:snowball slime_ball:slimeball
ender_pearl:ender_pearl ender_eye:ender_eye fire_charge:fireball book:book_normal
writable_book:book_writable written_book:book_written enchanted_book:book_enchanted
oak_boat:boat glass_bottle:potion_bottle_empty potion:potion_bottle_drinkable
splash_potion:potion_bottle_splash melon_slice:melon firework_rocket:fireworks
map:map_empty filled_map:map_filled""",
)


def new_path(path):
    """変換後のパスを返す。"""
    name = PurePosixPath(path).name
    stem, dot, ext = name.partition(".")
    tex = "assets/minecraft/textures/"
    if not path.startswith(tex):
        return path
    rel = path[len(tex) :]
    for src, dst, table in (("block/", "blocks/", BLOCKS), ("item/", "items/", ITEMS)):
        if rel.startswith(src):
            parent = str(PurePosixPath(rel[len(src) :]).parent)
            sub = "" if parent == "." else parent + "/"
            return f"{tex}{dst}{sub}{table.get(stem, stem)}{dot}{ext}"
    for folder, layer in (("humanoid", 1), ("humanoid_leggings", 2)):
        prefix = f"entity/equipment/{folder}/"
        if rel.startswith(prefix):
            overlay = "_overlay" if stem.endswith("_overlay") else ""
            mat = stem.removesuffix("_overlay")
            return f"{tex}models/armor/{mat}_layer_{layer}{overlay}{dot}{ext}"
    return path


def main():
    if len(sys.argv) != 2:
        sys.exit("使い方: python convert_pack.py pack.zip")
    src = Path(sys.argv[1])
    out = src.with_name(src.stem + "_1.8.9.zip")
    with zipfile.ZipFile(src) as zin:
        metas = [n for n in zin.namelist() if PurePosixPath(n).name == "pack.mcmeta"]
        jar = src.suffix.lower() == ".jar"
        if jar:
            meta, root, desc = None, "", "1.21.4 default textures"
        elif metas:
            meta = min(metas, key=len)
            root = meta[: -len("pack.mcmeta")]
            desc = json.loads(zin.read(meta).decode("utf-8-sig"))["pack"].get(
                "description", ""
            )
        else:
            sys.exit("pack.mcmeta が見つかりません")
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
            zout.writestr(
                "pack.mcmeta",
                json.dumps({"pack": {"pack_format": 1, "description": desc}}),
            )
            for info in zin.infolist():
                n = info.filename
                if info.is_dir() or n == meta or not n.startswith(root):
                    continue
                rel = n[len(root) :]
                if jar:
                    # jarからはテクスチャだけ使う。配置が違うGUI・チェスト・フォントは除く
                    tex = "assets/minecraft/textures/"
                    skip = tuple(tex + d for d in ("gui/", "font/", "entity/chest/"))
                    if not rel.startswith(tex) or rel.startswith(skip):
                        continue
                zout.writestr(new_path(rel), zin.read(n))
    print("作成しました:", out)


if __name__ == "__main__":
    main()
