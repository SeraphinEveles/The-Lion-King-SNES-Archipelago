from typing import TYPE_CHECKING

import worlds._bizhawk as bizhawk
from worlds._bizhawk.client import BizHawkClient

from .client_core import ROM_INFO, ROM_INFO_SIZE, ROM_TITLE, TITLE_ADDRESS, GameState
from .names import GAME

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

ROM_DOMAINS = ("CARTROM", "CARTRIDGE_ROM", "ROM")  # depends on the emulator core
SAVE_DOMAINS = ("CARTRAM", "CARTRIDGE_RAM", "SRAM", "Save RAM")


class LionKingBizHawkClient(BizHawkClient):
    game = GAME
    system = "SNES"
    patch_suffix = ".aplionking"

    def __init__(self) -> None:
        super().__init__()
        self.state = GameState()
        self.key = b""
        self.slot_name = ""
        self.save_domain = SAVE_DOMAINS[0]

    async def validate_rom(self, ctx: "BizHawkClientContext") -> bool:
        for domain in ROM_DOMAINS:
            try:
                title, info = await bizhawk.read(ctx.bizhawk_ctx, [
                    (TITLE_ADDRESS, len(ROM_TITLE), domain), (ROM_INFO, ROM_INFO_SIZE, domain)])
            except (bizhawk.RequestFailedError, bizhawk.ConnectorError):
                continue
            if title == ROM_TITLE:
                break
        else:
            return False
        for self.save_domain in SAVE_DOMAINS:
            try:
                await bizhawk.read(ctx.bizhawk_ctx, [(0, 2, self.save_domain)])
                break
            except (bizhawk.RequestFailedError, bizhawk.ConnectorError):
                continue
        self.key = info[:8]
        self.slot_name = info[0x20:0x60].rstrip(b"\0").decode("utf-8", "replace")
        ctx.game = self.game
        ctx.items_handling = 0b111
        ctx.want_slot_data = True
        ctx.watcher_timeout = 0.25
        return True

    async def set_auth(self, ctx: "BizHawkClientContext") -> None:
        ctx.auth = self.slot_name

    def on_package(self, ctx: "BizHawkClientContext", cmd: str, args: dict) -> None:
        self.state.on_package(ctx, cmd, args)
        if cmd == "Bounced" and "DeathLink" in args.get("tags", []) \
                and args["data"].get("source") != ctx.player_names.get(ctx.slot):
            self.state.kill_player()

    async def game_watcher(self, ctx: "BizHawkClientContext") -> None:
        async def read(address: int, size: int) -> bytes:
            return (await bizhawk.read(ctx.bizhawk_ctx, [(address, size, self.save_domain)]))[0]

        async def write(writes: list[tuple[int, bytes]], guards: list[tuple[int, bytes]]) -> bool:
            return await bizhawk.guarded_write(
                ctx.bizhawk_ctx, [(address, data, self.save_domain) for address, data in writes],
                [(address, data, self.save_domain) for address, data in guards])

        try:
            await self.state.tick(ctx, self.key, read, write)
        except bizhawk.RequestFailedError:
            pass  # the connector will reconnect
