#standard library imports
import os

#third party imports
from types import SimpleNamespace
from openai import OpenAI
from dotenv import load_dotenv

#local imports
from tools import TOOLS,run_tool
from Utilities.utilities import log


load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

MAX_STEPS=5

messages=[]

messages.append(
    {
        "role":"system",
        "content":"You are a helpful assistant And keep your answers short and concise."
    }
)

def stream_chat(messages):
    stream=client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=messages,
        tools=TOOLS,
        stream=True
    )

    full_response=""
    calls={}
    label_printed=False

    try:
        for chunk in stream:
            if not chunk.choices:
                continue

            delta=chunk.choices[0].delta
            if delta.content:
                if not label_printed:
                    print("\n 🤖 Assistant:",end="",flush=True)
                    label_printed=True
                print(delta.content,end="",flush=True)
                full_response+=delta.content

            for tc in ( delta.tool_calls or []):
                obj=calls.setdefault(
                    tc.index,
                    SimpleNamespace(
                        id=None,
                        function=SimpleNamespace(
                            name="",
                            arguments=""
                        )
                    )
                )

                if tc.id:
                    obj.id=tc.id
                if tc.function and tc.function.name:
                    obj.function.name+=tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments+=tc.function.arguments

            calls_list=[]
            for key in sorted(calls):
                calls_list.append(calls[key])
    except KeyboardInterrupt as e:
        print("\n {Operation cancelled by you.}")
        calls={}

    if label_printed:
        print() # move to next line after printing the assistant's response

    return full_response,calls_list



def build_tool_calls_payload(tool_calls):
    """
    Builds a payload for tool calls.
    """
    payload=[]
    for tool_call in tool_calls:
        payload.append(
            {
                "id":tool_call.id,
                "function":{
                    "name":tool_call.function.name,
                    "arguments":tool_call.function.arguments
                }
            }
        )
    return payload



while True:
    user_input=input("\n 🙂 Me:")
    if user_input.lower() in ["exit","quit","bye"]:
        break

    messages.append(
        {
            "role":"user",
            "content":user_input
        }
    )
    #chain tool calling
    for step in range(MAX_STEPS):
        full_response,tool_calls=stream_chat(messages)
        
        if not tool_calls:
            break
        log(f"Step {step+1}: Model requested: {tool_calls[0].function.name} with arguments: {tool_calls[0].function.arguments}")

        messages.append({
            "role":"assistant",
            "content":full_response,
            "tool_calls":build_tool_calls_payload(tool_calls)
        })

        for tool_call in tool_calls:
            result=run_tool(tool_call)
            messages.append(
                {
                    "role":"tool",
                    "tool_id":tool_call.id,
                    "content":str(result)
                }
            )
    #Run out of steps and the model did not provide a final answer
    else:
        fallback="Sorry, I couldn't provide a final answer within the allowed steps."
        messages.append(
            {
                "role":"assistant",
                "content":fallback
            }
        )
        print("\n 🤖 Assistant: "+fallback)
        continue
    