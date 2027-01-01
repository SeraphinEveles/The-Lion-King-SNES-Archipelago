from typing import TYPE_CHECKING

from worlds.AutoSNIClient import SNIClient

from .client_core import ROM_INFO, ROM_INFO_SIZE, ROM_TITLE, TITLE_ADDRESS, GameState
from .names import GAME

if TYPE_CHECKING:
    from SNIClient import SNIContext

SAVE = 0xE00000


class LionKingSNIClient(SNIClient):
    """For SNI users. Patch files open in the BizHawk Client by default, and this one takes over once the patched ROM
    runs in anything SNI can talk to."""
    game = GAME

    def __init__(self) -> None:
        super().__init__()
        self.state = GameState()
        self.key = b""

    async def validate_rom(self, ctx: "SNIContext") -> bool:
        from SNIClient import snes_read
        if await snes_read(ctx, TITLE_ADDRESS, len(ROM_TITLE)) != ROM_TITLE:
            return False
        info = await snes_read(ctx, ROM_INFO, ROM_INFO_SIZE)
        if info is None:
            return False
        self.key = info[:8]
        ctx.game = self.game
        ctx.items_handling = 0b111
        ctx.want_slot_data = True
        ctx.rom = info[0x60:0x70]
        return True

    def on_package(self, ctx: "SNIContext", cmd: str, args: dict) -> None:
        self.state.on_package(ctx, cmd, args)

    async def deathlink_kill_player(self, ctx: "SNIContext") -> None:
        from SNIClient import DeathState
        self.state.kill_player()
        ctx.death_state = DeathState.alive

    async def game_watcher(self, ctx: "SNIContext") -> None:
        from SNIClient import snes_buffered_write, snes_flush_writes, snes_read

        async def read(address: int, size: int):
            return await snes_read(ctx, SAVE + address, size)

        async def write(writes: list[tuple[int, bytes]], guards: list[tuple[int, bytes]]) -> bool:
            for address, data in writes:
                snes_buffered_write(ctx, SAVE + address, data)
            await snes_flush_writes(ctx)
            return True

        await self.state.tick(ctx, self.key, read, write)
