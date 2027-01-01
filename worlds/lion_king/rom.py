import hashlib
import json
import os
import pkgutil
from typing import TYPE_CHECKING

import Utils
from settings import get_settings
from worlds.Files import APPatchExtension, APProcedurePatch, APTokenMixin, APTokenTypes

from .names import GAME

if TYPE_CHECKING:
    from . import LionKingWorld

US_MD5 = "6a5b2f9bde72f7d72db7dfe9afd0f47a"
TITLE_OFFSET = 0xFFC0
CHECKSUM = 0xFFDC
TITLE = b"LION KING".ljust(21)
ROM_SIZE = 0x300000
PATCHED_SIZE = 0x400000

CONFIG = 0x30FF00  # $F0:FF00, see the end of tools/rom_patch/main.asm
SLOT_NAME = 0x30FF20
SLOT_TOKEN = 0x30FF60
KEY_SIZE = 8
TOKEN_SIZE = 16


def normalize(data: bytes) -> bytes:
    """Drops a copier header and repairs the internal title, which some download sites overwrite."""
    if len(data) % 0x400 == 0x200:
        data = data[0x200:]
    return data[:TITLE_OFFSET] + TITLE + data[TITLE_OFFSET + len(TITLE):]


def check_rom(data: bytes) -> bytes:
    data = normalize(data)
    if len(data) != ROM_SIZE or hashlib.md5(data).hexdigest() != US_MD5:
        raise ValueError("This is not the unmodified US version of The Lion King for SNES.")
    return data


class LionKingPatchExtension(APPatchExtension):
    game = GAME

    @staticmethod
    def fix_checksum(caller: APProcedurePatch, rom: bytes) -> bytes:
        """Archipelago's own calc_snes_crc is for LoROM games."""
        data = bytearray(rom)
        data[CHECKSUM:CHECKSUM + 4] = b"\xFF\xFF\x00\x00"
        total = sum(data) & 0xFFFF
        data[CHECKSUM:CHECKSUM + 4] = (total ^ 0xFFFF).to_bytes(2, "little") + total.to_bytes(2, "little")
        return bytes(data)


class LionKingPatch(APProcedurePatch, APTokenMixin):
    game = GAME
    hash = US_MD5
    patch_file_ending = ".aplionking"
    result_file_ending = ".sfc"
    procedure = [("apply_tokens", ["tokens.bin"]), ("fix_checksum", [])]

    @classmethod
    def get_source_data(cls) -> bytes:
        path = get_settings()["lion_king_options"]["rom_file"]
        if not os.path.exists(path):
            path = Utils.user_path(path)
        with open(path, "rb") as file:
            return check_rom(file.read()).ljust(PATCHED_SIZE, b"\0")


def write_patch(world: "LionKingWorld", patch: LionKingPatch) -> None:
    for offset, data in json.loads(pkgutil.get_data(__name__, "data/base.json").decode()):
        patch.write_token(APTokenTypes.WRITE, offset, bytes.fromhex(data))

    def word(value: int) -> bytes:
        return value.to_bytes(2, "little")

    config = world.token[:KEY_SIZE] + word(1 << world.start_level) + word(world.known_moves()) \
        + word(world.options.levels_required.value) + word(world.options.bonus_stages.value)
    patch.write_token(APTokenTypes.WRITE, CONFIG, config)
    patch.write_token(APTokenTypes.WRITE, SLOT_NAME, world.player_name.encode("utf-8")[:64].ljust(64, b"\0"))
    patch.write_token(APTokenTypes.WRITE, SLOT_TOKEN, world.token)
    patch.write_file("tokens.bin", patch.get_token_binary())
