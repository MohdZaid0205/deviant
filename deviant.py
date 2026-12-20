from extern.Ollama import OllamaInference, build_ollama_system
from source.Inference import InferenceRole, InferenceTextData, InferenceMessage

systems: InferenceMessage = InferenceMessage(
    InferenceTextData(
        role=InferenceRole.S,
        data=build_ollama_system("You are a helpful Assistant!"),
        meta=[1],
    )
)

history: list[InferenceMessage] = []
context: list[InferenceMessage] = []

ollama = OllamaInference()

try:
    while True:
        message = input("[USER]: ")
        prompts = InferenceMessage(
            InferenceTextData(role=InferenceRole.U, data=message, meta=[1])
        )
        response = ollama.generate(prompts, systems, history, context)
        if isinstance(response.content, InferenceTextData):
            print("[ASSISTANT]: ", response.content.data)
        history.append(response)

except KeyboardInterrupt:
    print("[EXIT]")
