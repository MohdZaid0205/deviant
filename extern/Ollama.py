from typing import Optional

from source.Inference import (
    InferenceMessage,
    InferenceData,
    InferenceRole,
    InferenceBase,
    InferenceTextData,
    InferenceImageData,
    InferenceVoiceData,
)

from ollama import generate, chat

OLLAMA_MODELS: str = "llama3.1:8b"

OLLAMA_TOKENS: dict[InferenceRole, str] = {
    InferenceRole.U: "user",
    InferenceRole.A: "assistant",
    InferenceRole.T: "tool",
    InferenceRole.S: "system",
}

OLLAMA_LEXEME: dict[str, str] = {
    "ctx": "context",
    "his": "history",
    "que": "querry?",
    "res": "response",
    "end": "!END",
}


OLLAMA_SYSTEM_TEMPLATE: str = """
    {scope}

    # Conversation Rules
    The conversation uses roles for providing context:
    <{r_t}>: Verified outputs, data, or context retrived using external tools
    <{r_u}>: Messages from user
    <{r_a}>: Your response

    # Structure of Conversation
    The conversation has 4 parts context, history, querry, response:
    `<{ctx}>`: marks the start of block providing context and is ended with <\\{ctx}>.
    `<{his}>`: marks the start of block providing history of chat and is ended with <\\{his}>.
    `<{que}>`: marks the start of block under conversation, said by user, and is ended with <\\{que}>
    `<{res}>`: use to indicate start of your response to querry while keeping consistant with context
    make sure to use `<\\{res}>{end}` in order to end your response.

    # Control Rules
    use <{res}> to begin response.
    use <\\{res}>{end} to end reponse.
"""


OLLAMA_QUERRY_TEMPLATE: str = """
<{ctx}> {ctx_string} <\\{ctx}>
<{his}> {his_string} <\\{his}>
<{que}> {que_string} <\\{que}>
"""


def build_ollama_system(scope: str) -> str:
    return OLLAMA_SYSTEM_TEMPLATE.format(
        scope=scope,
        r_u=OLLAMA_TOKENS[InferenceRole.U],
        r_t=OLLAMA_TOKENS[InferenceRole.T],
        r_a=OLLAMA_TOKENS[InferenceRole.A],
        ctx=OLLAMA_LEXEME["ctx"],
        his=OLLAMA_LEXEME["his"],
        que=OLLAMA_LEXEME["que"],
        res=OLLAMA_LEXEME["res"],
        end=OLLAMA_LEXEME["end"],
    )


def build_ollama_query(ctx_string: str, his_string: str, que_string: str) -> str:
    return OLLAMA_QUERRY_TEMPLATE.format(
        ctx=OLLAMA_LEXEME["ctx"],
        his=OLLAMA_LEXEME["his"],
        que=OLLAMA_LEXEME["que"],
        ctx_string=ctx_string,
        his_string=his_string,
        que_string=que_string,
    )


class OllamaInference(InferenceBase):

    def generate(
        self,
        prompt: InferenceMessage | list[InferenceMessage],
        systems: Optional[InferenceMessage | list[InferenceMessage]] = None,
        history: Optional[InferenceMessage | list[InferenceMessage]] = None,
        context: Optional[InferenceMessage | list[InferenceMessage]] = None,
    ) -> InferenceMessage:

        systems_string: str = "\n".join(
            self.format_message(systems) if systems is not None else ""
        )
        history_string: str = "\n".join(
            self.format_message(history) if history is not None else ""
        )
        context_string: str = "\n".join(
            self.format_message(context) if context is not None else ""
        )
        prompt_string: str = "\n".join(self.format_message(prompt))

        masters_string: str = build_ollama_query(
            ctx_string=context_string,
            his_string=history_string,
            que_string=prompt_string,
        )

        data = generate(
            OLLAMA_MODELS,
            prompt=masters_string,
            system=systems_string,
            options={
                "stop": [
                    OLLAMA_LEXEME["end"],
                    OLLAMA_LEXEME["que"],
                    OLLAMA_LEXEME["his"],
                    OLLAMA_LEXEME["ctx"],
                ]
            },
        )

        # print(data)

        return InferenceMessage(
            InferenceTextData(InferenceRole.A, data["response"], [1])
        )

    @staticmethod
    def format_message(
        messages: InferenceMessage | list[InferenceMessage],
    ) -> list[str]:
        element: list[str] = []
        match messages:
            case InferenceMessage():
                element.append(OllamaInference.format_content(messages.content))
                return element
            case list():
                for message in messages:
                    element.append(OllamaInference.format_content(message.content))
                return element
            case _:
                raise TypeError(
                    f"Cannot format {type(messages)} to string, Invalid Input"
                )

    @staticmethod
    def format_content(
        content: Optional[InferenceData | list[InferenceData]] = None,
    ) -> str:
        match content:
            case None:
                return ""
            case InferenceTextData():
                return "<{role}> {data} <\\{role}>".format(
                    role=OLLAMA_TOKENS[content.role],
                    data=content.data,
                )
            case _:
                raise TypeError(f"Cannot format {type(content)} to string.")
