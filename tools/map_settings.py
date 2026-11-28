#!/usr/bin/env python3
"""Show how a Planet Generator map was made, from a Civ4 BtS save or a WorldBuilder save of it.

  map_settings.py FILE

The map script keeps its record (the script's md5, the map size, every map option's choice and what a random one
came to, the land plan) as plot 0,0's script data: "PlanetGeneratorSettings:" and the text in URL-safe base64. A
save keeps the plots in a zlib stream cut into chunks, each an int32 length and that many bytes.
"""
import base64
import re
import struct
import sys
import zlib

TAG = b'PlanetGeneratorSettings:'


def game_data(data):
    """The decompressed game data of a save: the chunks start at the first zlib header that has a length before it."""
    for match in re.finditer(rb'\x78[\x01\x5e\x9c\xda]', data):
        pos = match.start() - 4
        if pos < 0:
            continue
        stream = bytearray()
        while pos + 4 <= len(data):
            (length,) = struct.unpack_from('<I', data, pos)
            if length == 0 or pos + 4 + length > len(data):
                break
            stream += data[pos + 4:pos + 4 + length]
            pos += 4 + length
        try:
            return zlib.decompressobj().decompress(bytes(stream))
        except zlib.error:
            continue
    return b''


def record(blob):
    start = blob.find(TAG)
    if start < 0:
        return None
    code = re.match(rb'[A-Za-z0-9_-]*', blob[start + len(TAG):]).group(0)
    code += b'=' * (-len(code) % 4)
    return base64.urlsafe_b64decode(code).decode('ascii')


if len(sys.argv) != 2:
    sys.exit(__doc__)
data = open(sys.argv[1], 'rb').read()
text = record(data)  # a WorldBuilder save is plain text
if text is None:
    text = record(game_data(data))
if text is None:
    sys.exit('%s: no Planet Generator record (made by another map script, or before the record was added)' % sys.argv[1])
print(text)
