from neverending.gm import GameMaster, split_message


class FakeClient:
    def __init__(self, reply="The door creaks open."):
        self.reply = reply
        self.calls = []

    async def complete(self, messages):
        self.calls.append(messages)
        return self.reply


async def test_respond_includes_system_prompt_and_observed_chatter():
    client = FakeClient()
    gm = GameMaster(client, "SYS", history_size=10)
    gm.observe(1, "Ana", "I check the lock.")
    reply = await gm.respond(1, "Bo", "I kick the door.")
    assert reply == "The door creaks open."
    msgs = client.calls[0]
    assert msgs[0] == {"role": "system", "content": "SYS"}
    assert msgs[1]["content"] == "Ana: I check the lock."
    assert msgs[2]["content"] == "Bo: I kick the door."
    assert gm.history[1][-1] == {"role": "assistant", "content": "The door creaks open."}


async def test_channels_are_isolated_and_history_bounded():
    client = FakeClient()
    gm = GameMaster(client, "SYS", history_size=3)
    for i in range(5):
        gm.observe(1, "Ana", f"msg {i}")
    gm.observe(2, "Bo", "elsewhere")
    await gm.respond(1, "Ana", "now")
    contents = [m["content"] for m in client.calls[0][1:]]
    assert contents == ["Ana: msg 3", "Ana: msg 4", "Ana: now"]


async def test_empty_reply_gets_placeholder():
    gm = GameMaster(FakeClient(reply=""), "SYS")
    assert "pauses" in await gm.respond(1, "Ana", "hello?")


def test_reset():
    gm = GameMaster(FakeClient(), "SYS")
    gm.observe(1, "Ana", "x")
    gm.reset(1)
    assert 1 not in gm.history


def test_split_message():
    assert split_message("short") == ["short"]
    text = ("word " * 900).strip()
    chunks = split_message(text, limit=2000)
    assert all(len(c) <= 2000 for c in chunks)
    assert " ".join(chunks) == text
    para = "a" * 1500 + "\n\n" + "b" * 1500
    assert split_message(para) == ["a" * 1500, "b" * 1500]
    assert split_message("x" * 4500) == ["x" * 2000, "x" * 2000, "x" * 500]
