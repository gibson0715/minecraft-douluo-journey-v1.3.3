# v1.3.4：用 data storage 状态机记录建造状态，避免区块未加载时重复重建
execute unless data storage douluo:seagod {built:1b} unless data storage douluo:seagod {loading:1b} run function douluo:gameplay/seagod/begin_rebuild
