"""Run in the Django test environment. No network, WebSocket or persistent changes."""
import asyncio
from unittest.mock import patch

from events import channels
from events.event_manager import EventsManager
from tests.utils.events import build_consumer


async def probe():
    original = "workspaces.AbC"
    old = await build_consumer(subscribed={original})
    publisher = EventsManager()
    publisher.channel_layer = old.channel_layer
    await publisher.publish_on_workspace_channel(workspace="AbC", type="baseline")
    received = await asyncio.wait_for(old.channel_layer.receive(old.channel_name), 2)
    assert received["event"]["channel"] == original
    print("fixed subscription: received", received["event"]["channel"])
    with patch.object(channels, "_WORKSPACE_CHANNEL_PATTERN", "workspace.{id}"):
        # A second subscriber follows the renamed address. Both share the same layer.
        follower = await build_consumer()
        follower.channel_layer = old.channel_layer
        follower.channel_name = "dynamic-subscriber"
        await follower.subscribe(channels.workspace_channel("AbC"))
        await publisher.publish_on_workspace_channel(workspace="AbC", type="changed")
        message = await asyncio.wait_for(old.channel_layer.receive(follower.channel_name), 2)
        assert message["event"]["channel"] == channels.workspace_channel("AbC")
        print("dynamic subscription: received", message["event"]["channel"])
        try:
            await asyncio.wait_for(old.channel_layer.receive(old.channel_name), 0.5)
        except asyncio.TimeoutError:
            print("fixed subscription: no message within 0.5 s (expected)")
        else:
            raise AssertionError("fixed subscriber unexpectedly received the mutation")
    assert channels.workspace_channel("AbC") == original
    print("original prefix restored: PASS")


asyncio.run(probe())
