import ollama
from typesafe_sdk import Choice, Noul, Score, TypeSafeClient

sentence = "It's raining and I left my umbrella at home."

weather_question = "What is the weather like?"
weather_options = {
    "sunny": "Clear sky, sunshine",
    "rainy": "Rain, showers, a downpour",
    "snowy": "Snow or sleet",
    "windy": "Strong wind, a storm without rain",
}

weather_options_text = "\n".join(f"- {name}: {description}" for name, description in weather_options.items())
ollama_weather_prompt = f'''"{sentence}"

{weather_question}
{weather_options_text}
Answer with one word: the option name.'''

outside_question = "Is the person outside right now?"

ollama_outside_prompt = f'''"{sentence}"

{outside_question}
Answer with one word: yes or no.'''

intensity_question = "How strong is the weather?"
intensity_levels = [
    "Mild: a light drizzle, a breeze, a few flakes",
    "Steady: proper rain, a strong wind, settling snow",
    "Severe: a downpour, a storm, a blizzard",
]

intensity_levels_text = "\n".join(f"{number}: {level}" for number, level in enumerate(intensity_levels))
ollama_intensity_prompt = f'''"{sentence}"

{intensity_question}
{intensity_levels_text}
Answer with one number: 0, 1 or 2.'''

prompts = {
    "weather": ollama_weather_prompt,
    "outside": ollama_outside_prompt,
    "intensity": ollama_intensity_prompt,
}

# for name, prompt in prompts.items():
#     print(f"--- prompt: {name} ---")
#     print(prompt)
#     print()


def ask_chat_model(prompt):
    reply = ollama.chat(
        model="qwen3:4b-instruct",
        messages=[{"role": "user", "content": prompt}],
    )
    return reply.message.content


print("--- chat model (qwen3:4b-instruct) ---")
for name, prompt in prompts.items():
    print(f"{name}: {ask_chat_model(prompt)!r}")
    print("-" * 60)

questions = {
    "weather": Choice(instructions=weather_question, criteria=weather_options),
    "outside": Noul(instructions=outside_question),
    "intensity": Score(instructions=intensity_question, criteria=intensity_levels),
}

with TypeSafeClient(model="jev-1.14.0") as client:
    response = client.system_one(state=sentence, questions=questions)

print()
print(f"--- Jev ({response.model}) ---")

weather = response.answers["weather"]
print(f"weather:   {weather.choice}  confidence {weather.confidence:.2f}")
for option, p in weather.probabilities.items():
    print(f"  {option:6} {p:.2f}")

print(f"outside:   {response.answers['outside'].noul:.2f}")

intensity = response.answers["intensity"]
print(f"intensity: {intensity.score:.2f} out of 2  confidence {intensity.confidence:.2f}")
for level, p in intensity.probabilities.items():
    print(f"  {level} {intensity.legend[level]:50} {p:.2f}")

print()
print(response.usage)
