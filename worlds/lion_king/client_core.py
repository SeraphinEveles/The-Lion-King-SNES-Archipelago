"""Everything the BizHawk and SNI clients have in common. The patched game keeps its state in the battery save."""
import logging
from collections import deque
from typing import TYPE_CHECKING, Awaitable, Callable, Optional

from NetUtils import ClientStatus

from .items import CODE_TO_NAME, ITEMS
from .locations import BUG_STEPS, CLEAR_BASE, PICKUP_BASE, PICKUPS, bugs_id
from .names import *

if TYPE_CHECKING:
    from CommonClient import CommonContext

logger = logging.getLogger("Client")

ROM_TITLE = b"LION KING ARCHIPELAGO"
TITLE_ADDRESS = 0xFFC0
ROM_INFO = 0x30FF00  # key (8), settings (24), slot name (64), token (16)
ROM_INFO_SIZE = 0x70

# the battery save, see the top of tools/rom_patch/main.asm
KEY = 0x00
PICKUP_BITS = 0x08
CLEARS = 0x18
BEST_BUGS = 0x1A
RECEIVED = 0x1E
DEATHS = 0x20
CURRENT = 0x22
MAILBOX = 0x24
DEATH_IN = 0x26
MESSAGE_FLAG = 0x28
MESSAGE_TIMER = 0x2A
LEVELS_FOUND = 0x2C
MOVES_FOUND = 0x2E
REDS = 0x30
BLUES = 0x32
MESSAGE_TEXT = 0x34
SAVE_SIZE = 0x60

PICKUP_BYTES = 16
LINE_LENGTH = 15
IN_MENU = 0xFF

Read = Callable[[int, int], Awaitable[Optional[bytes]]]
# writes only happen if the guards still hold, where the connection can check that
Write = Callable[[list[tuple[int, bytes]], list[tuple[int, bytes]]], Awaitable[bool]]

LEVEL_BITS = {access(i): 1 << i for i in range(len(STAGES))}


def word(value: int) -> bytes:
    return (value & 0xFFFF).to_bytes(2, "little")


def line(text: str) -> str:
    """The game's big letters only come in A to Z, 0 to 9 and the apostrophe."""
    text = "".join(c if c.isascii() and (c.isalnum() or c == "'") else " " for c in text.upper())
    return " ".join(text.split())[:LINE_LENGTH].strip()


def message(top: str, bottom: str = "") -> bytes:
    return "\r".join(part for part in (line(top), line(bottom)) if part).encode("ascii") + b"\0"


class GameState:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.slot_data: Optional[dict] = None
        self.received_key: Optional[str] = None
        self.stored_received: Optional[int] = None  # None until the server has answered
        self.announced: Optional[int] = None
        self.messages: deque[bytes] = deque(maxlen=10)
        self.deaths: Optional[int] = None
        self.pending_death = False
        self.reported_level: Optional[int] = None

    # ---------------------------------------------------------------- server messages
    def on_package(self, ctx: "CommonContext", cmd: str, args: dict) -> None:
        from Utils import async_start
        if cmd == "Connected":
            self.reset()
            self.slot_data = args["slot_data"]
            self.received_key = f"lion_king_received_{args['team']}_{args['slot']}"
            async_start(ctx.send_msgs([{"cmd": "Get", "keys": [self.received_key]}]))
            async_start(ctx.update_death_link(bool(self.slot_data.get("death_link"))))
        elif cmd == "Retrieved" and self.received_key in args.get("keys", {}):
            self.stored_received = args["keys"][self.received_key] or 0
        elif cmd == "PrintJSON" and args.get("type") == "ItemSend" and ctx.slot is not None:
            item = args["item"]
            if item.player == ctx.slot and not ctx.slot_concerns_self(args["receiving"]):
                name = ctx.item_names.lookup_in_slot(item.item, args["receiving"])
                self.messages.append(message(name, f"TO {ctx.player_names[args['receiving']]}"))

    def kill_player(self) -> None:
        self.pending_death = True

    # ---------------------------------------------------------------- main loop
    async def tick(self, ctx: "CommonContext", key: bytes, read: Read, write: Write) -> None:
        if ctx.server is None or ctx.slot is None or self.slot_data is None or self.stored_received is None:
            return
        save = await read(0, SAVE_SIZE)
        # before the game has started, the save may be empty or belong to another seed
        if save is None or len(save) < SAVE_SIZE or save[KEY:KEY + 8] != key:
            return

        def get(address: int) -> int:
            return int.from_bytes(save[address:address + 2], "little")

        same_save = (KEY, key)
        level = get(CURRENT)

        await self.report(ctx, save)

        writes = [(address, word(value)) for address, value in self.found_items(ctx).items() if get(address) != value]
        writes += self.restore(ctx, save)
        received = get(RECEIVED)
        if received < self.stored_received:  # the save was lost
            received = self.stored_received
            writes.append((RECEIVED, word(received)))
        if writes and not await write(writes, [same_save, (RECEIVED, word(get(RECEIVED)))]):
            return

        await self.handle_deaths(ctx, get(DEATHS), level, write, same_save)
        if received > self.stored_received:
            self.stored_received = received
            await ctx.send_msgs([{"cmd": "Set", "key": self.received_key, "default": 0, "want_reply": False,
                                  "operations": [{"operation": "max", "value": received}]}])
        if level != self.reported_level:  # for the tracker
            self.reported_level = level
            await ctx.send_msgs([{"cmd": "Set", "key": f"lion_king_level_{ctx.team}_{ctx.slot}", "default": IN_MENU,
                                  "want_reply": False, "operations": [{"operation": "replace", "value": level}]}])

        if level <= FINAL:
            await self.give_item(ctx, received, get(MAILBOX), write, same_save)
            await self.show_message(get(MESSAGE_FLAG), get(MESSAGE_TIMER), write, same_save)

    def found_items(self, ctx: "CommonContext") -> dict[int, int]:
        names = [CODE_TO_NAME.get(item.item, "") for item in ctx.items_received]
        levels = moves = 0
        for name in names:
            levels |= LEVEL_BITS.get(name, 0)
            moves |= MOVES.get(name, 0)
        return {LEVELS_FOUND: levels, MOVES_FOUND: moves, REDS: min(names.count(RED_BEETLE), 4),
                BLUES: min(names.count(BLUE_BEETLE), 6)}

    def restore(self, ctx: "CommonContext", save: bytes) -> list[tuple[int, bytes]]:
        """Whatever the server knows about is done in the game too, so a lost save or a !collect changes nothing."""
        pickups = int.from_bytes(save[PICKUP_BITS:PICKUP_BITS + PICKUP_BYTES], "little")
        known = pickups
        for pickup in PICKUPS:
            if PICKUP_BASE + pickup.index in ctx.checked_locations:
                known |= 1 << pickup.index
        writes = []
        for i, (old, new) in enumerate(zip(pickups.to_bytes(PICKUP_BYTES, "little"),
                                           known.to_bytes(PICKUP_BYTES, "little"))):
            if old != new:
                writes.append((PICKUP_BITS + i, bytes([new])))
        clears = int.from_bytes(save[CLEARS:CLEARS + 2], "little")
        known = clears | sum(1 << level for level in range(FINAL) if CLEAR_BASE + level in ctx.checked_locations)
        if clears != known:
            writes.append((CLEARS, word(known)))
        return writes

    async def report(self, ctx: "CommonContext", save: bytes) -> None:
        pickups = int.from_bytes(save[PICKUP_BITS:PICKUP_BITS + PICKUP_BYTES], "little")
        clears = int.from_bytes(save[CLEARS:CLEARS + 2], "little")
        found = {PICKUP_BASE + pickup.index for pickup in PICKUPS if pickups >> pickup.index & 1}
        found |= {CLEAR_BASE + level for level in range(FINAL) if clears >> level & 1}
        for i in range(len(BONUS_STAGES)):
            found |= {bugs_id(FIRST_BONUS + i, count) for count in BUG_STEPS if save[BEST_BUGS + i] >= count}
        new = found & ctx.server_locations - ctx.checked_locations
        if new:
            await ctx.send_msgs([{"cmd": "LocationChecks", "locations": sorted(new)}])

        if not ctx.finished_game:
            done = clears & 0x3FF == 0x3FF if self.slot_data["goal"] == 1 else clears >> FINAL & 1
            if done:
                ctx.finished_game = True
                await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])

    async def give_item(self, ctx: "CommonContext", received: int, mailbox: int, write: Write,
                        same_save: tuple[int, bytes]) -> None:
        if self.announced is None:
            self.announced = received
        if mailbox or received >= len(ctx.items_received):
            return
        item = ctx.items_received[received]
        data = ITEMS.get(CODE_TO_NAME.get(item.item, ""))
        effect = data.effect if data else 9
        if await write([(MAILBOX, word(effect))], [same_save, (MAILBOX, word(0)), (RECEIVED, word(received))]) \
                and received >= self.announced:
            self.announced = received + 1
            if data:
                own = item.player == ctx.slot
                sender = "" if own or item.player == 0 else f"FROM {ctx.player_names[item.player]}"
                self.messages.append(message(f"{data.short}" if len(data.short) > 11 else f"GOT {data.short}", sender))

    async def show_message(self, flag: int, timer: int, write: Write, same_save: tuple[int, bytes]) -> None:
        if not self.messages or flag or timer:
            return
        if await write([(MESSAGE_TEXT, self.messages[0]), (MESSAGE_FLAG, word(1))],
                       [same_save, (MESSAGE_FLAG, word(0)), (MESSAGE_TIMER, word(0))]):
            self.messages.popleft()

    async def handle_deaths(self, ctx: "CommonContext", deaths: int, level: int, write: Write,
                            same_save: tuple[int, bytes]) -> None:
        enabled = "DeathLink" in ctx.tags
        if self.deaths is not None and deaths != self.deaths and enabled:
            await ctx.send_death(f"{ctx.player_names[ctx.slot]} has joined the great kings of the past.")
        self.deaths = deaths
        if self.pending_death and (level <= FINAL or not enabled):
            self.pending_death = False
            if enabled:
                await write([(DEATH_IN, word(1))], [same_save])
