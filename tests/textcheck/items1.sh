#!/bin/bash
# Owned item counts from 0x02111BF8: a 4-bit count per item, low nibble first, one block per kind (0.18; the
# game's own count read, ov0 0x021E45A4: consumables 0x02111BF8, weapons +0x34, body +0x5C, head +0x7C, legs
# +0x90, accessories +0xA0; 0.14 read them as one run by global id, right for consumables only), from the new
# game's and the 1000% save's RAM: the items held, by name.
cd "/mnt/c/Users/Jackson/Desktop/Claude/DUAL LINK Projects/NDS/Portrait of Ruin/por-dual"
JS='(function(){var H=[[0,96,0],[96,73,0x34],[169,58,0x5C],[227,38,0x7C],[265,29,0x90],[294,42,0xA0]],h=Native.ram(0x02111BF8,0xC0),o=[];H.forEach(function(k){for(var j=0;j<k[1];j++){var g=k[0]+j,b=parseInt(h.substr((k[2]+(j>>1))*2,2),16),n=(j&1)?(b>>4):(b&15);if(n)o.push((POR.items[g]?POR.items[g].name:("g"+g))+" x"+n+" ["+(POR.items[g]?POR.items[g].kind:"")+"]");}});return o.length+" kinds: "+o.join(", ");})()'
for d in newgame_entrance save35480_keep; do
  echo "== $d"
  python3 tests/linktest.py ~/por-work/rom.nds ~/por-work/dumps/$d.bin /tmp/items --tabs= --eval="$JS" 2>&1 | head -1 | cut -c1-1500
done
