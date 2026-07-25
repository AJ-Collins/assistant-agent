import os

from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    RunContext,
    WorkerOptions,
    cli,
    function_tool,
)
from livekit.plugins import openai, silero

from api import TEMPERATURES, Zone, logger

load_dotenv()

LLM_MODEL = os.getenv("LOCAL_LLM_MODEL", "llama3.1")
LLM_BASE_URL = os.getenv("LOCAL_LLM_BASE_URL", "http://localhost:11434/v1")

STT_MODEL = os.getenv("LOCAL_STT_MODEL", "Systran/faster-whisper-medium")
STT_BASE_URL = os.getenv("LOCAL_STT_BASE_URL", "http://localhost:8000/v1")
STT_API_KEY = os.getenv("LOCAL_STT_API_KEY", "none")

TTS_MODEL = os.getenv("LOCAL_TTS_MODEL", "tts-1")
TTS_VOICE = os.getenv("LOCAL_TTS_VOICE", "alloy")
TTS_BASE_URL = os.getenv("LOCAL_TTS_BASE_URL", "http://localhost:8001/v1")
TTS_API_KEY = os.getenv("LOCAL_TTS_API_KEY", "none")


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=(
                "You are a voice assistant created by Youwel. Your interface with the user "
                "is voice. Use short, concise responses and avoid unpronounceable punctuation."
            )
        )

    @function_tool()
    async def get_temperature(self, context: RunContext, zone: str) -> str:
        """Get the temperature in a specific room.

        Args:
            zone: One of living_room, bedroom, kitchen, bathroom, office.
        """
        logger.info("get temp - zone %s", zone)
        temp = TEMPERATURES[Zone(zone)]
        return f"The temperature in the {zone} is {temp}C"

    @function_tool()
    async def set_temperature(self, context: RunContext, zone: str, temp: int) -> str:
        """Set the temperature in a specific room.

        Args:
            zone: One of living_room, bedroom, kitchen, bathroom, office.
            temp: The temperature to set, in Celsius.
        """
        logger.info("set temp - zone %s, temp: %s", zone, temp)
        TEMPERATURES[Zone(zone)] = temp
        return f"The temperature in the {zone} is now {temp}C"


async def entrypoint(ctx: JobContext):
    await ctx.connect()

    session = AgentSession(
        vad=silero.VAD.load(),
        stt=openai.STT(
            model=STT_MODEL,
            base_url=STT_BASE_URL,
            api_key=STT_API_KEY,
        ),
        llm=openai.LLM.with_ollama(
            model=LLM_MODEL,
            base_url=LLM_BASE_URL,
        ),
        tts=openai.TTS(
            model=TTS_MODEL,
            voice=TTS_VOICE,
            base_url=TTS_BASE_URL,
            api_key=TTS_API_KEY,
        ),
    )

    await session.start(agent=Assistant(), room=ctx.room)
    await session.generate_reply(instructions="Greet the user and offer your help.")


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))